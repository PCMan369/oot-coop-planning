"""Ownership-mask table loader (RFC-001 s1, s3).

The table is an ALLOW-LIST. A word bit or field that is not classified W, P
or T is U by construction (U = ~(W|P|T)). Nothing here ever defaults to W.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
DEFAULT_MASK_PATH = os.path.join(DATA_DIR, "mask_table_v1.json")
DEFAULT_CLAIM_PATH = os.path.join(DATA_DIR, "claim_list_v1.json")

CLASSES = ("W", "P", "T", "U")
W_OK_STATUS = ("Traced", "Named", "Approved")
ALL_STATUS = W_OK_STATUS + ("Provisional",)
CLAIM_CLASS = {"A": "P", "B": "W"}   # D-031; C is Skulltula, U is unsynchronized


class MaskError(Exception):
    pass


def _isint(x):
    return type(x) is int


def parse_bits(spec, limit):
    """'0x05', '0x90-0x93', '1,3,5-7' -> list of ints; every value < limit."""
    out = []
    for tok in str(spec).split(","):
        tok = tok.strip()
        if not tok:
            raise MaskError("empty bit token in %r" % (spec,))
        if "-" in tok:
            a, b = tok.split("-", 1)
            lo, hi = int(a, 0), int(b, 0)
        else:
            lo = hi = int(tok, 0)
        if lo < 0 or lo > hi or hi >= limit:
            raise MaskError("bit range %r out of bounds (limit %d)" % (tok, limit))
        out.extend(range(lo, hi + 1))
    return out


class MaskTable:
    """Immutable-by-convention view of one maskVersion."""

    def __init__(self):
        self.version = None
        self.schema_version = None
        self.fields = {}        # name -> spec dict
        self.path_to_field = {}  # tuple(path) -> name
        self.whole = {}         # tuple(path) -> (class, entry)
        self.masks = {}         # loc -> {"W":int,"P":int,"T":int}
        self.entries = []       # normalized entries (bits + scalar/scene entries)
        self.problems = []      # structural problems found at load (P1 input)
        self.claim_scene_entries = []

    # ---- construction -------------------------------------------------
    @classmethod
    def from_dict(cls, d, claims=None, strict=True):
        mt = cls()
        mt.version = d.get("maskVersion")
        mt.schema_version = d.get("schemaVersion")
        if not _isint(mt.version) or not _isint(mt.schema_version):
            raise MaskError("maskVersion/schemaVersion must be ints")
        for wf in d.get("wordFields", []):
            mt.fields[wf["name"]] = wf
            mt.path_to_field[tuple(wf["path"].split("."))] = wf["name"]
        mt._load_whole(d.get("wholeFields", []))
        owned = {}  # loc -> {"W":bits,...,"U":bits} from raw entries, for overlap checks
        for e in d.get("bits", []):
            mt._load_bit_entry(e, owned, source="mask")
        if claims is not None:
            mt._load_claims(claims, owned)
        # Merge into masks
        for loc, per in owned.items():
            mt.masks[loc] = {"W": per.get("W", 0), "P": per.get("P", 0), "T": per.get("T", 0)}
        mt.finish_claim_checks()
        if strict and mt.problems:
            raise MaskError("mask table invalid:\n  " + "\n  ".join(mt.problems))
        return mt

    @classmethod
    def load(cls, mask_path=DEFAULT_MASK_PATH, claim_path=DEFAULT_CLAIM_PATH, strict=True):
        with open(mask_path, "r", encoding="utf-8") as f:
            d = json.load(f)
        claims = None
        if claim_path is not None and os.path.exists(claim_path):
            with open(claim_path, "r", encoding="utf-8") as f:
                claims = json.load(f)
        mt = cls.from_dict(d, claims=claims, strict=strict)
        mt.claims = claims
        return mt

    def _problem(self, msg):
        self.problems.append(msg)

    def _load_whole(self, entries):
        for e in entries:
            path = tuple(e["path"].split("."))
            c = e.get("class")
            if c not in ("W", "P"):
                self._problem("whole field %s: class must be W or P, got %r" % (e["path"], c))
                continue
            self._check_meta(e, "whole field " + e["path"], c)
            if path in self.whole:
                self._problem("whole field %s listed twice" % e["path"])
            self.whole[path] = (c, e)
        paths = list(self.whole) + list(self.path_to_field)
        for i, a in enumerate(paths):
            for b in paths[i + 1:]:
                n = min(len(a), len(b))
                if a[:n] == b[:n]:
                    self._problem("path overlap between %s and %s" % (".".join(a), ".".join(b)))

    def _check_meta(self, e, what, cls_):
        st = e.get("status")
        if st not in ALL_STATUS:
            self._problem("%s: unknown status %r" % (what, st))
        if cls_ == "W" and st not in W_OK_STATUS:
            self._problem("%s: W requires Traced/Named/Approved, got %r (Provisional W is U)" % (what, st))
        if not e.get("evidence"):
            self._problem("%s: missing evidence" % what)

    def _loc_bits(self, e):
        """-> list of (loc, bitmask_in_word) for a bit entry."""
        f = self.fields.get(e.get("field"))
        if f is None:
            raise MaskError("unknown field %r" % (e.get("field"),))
        w, words = f["width"], f["words"]
        if f["layout"] == "list":
            per = {}
            for n in parse_bits(e["bits"], w * words):
                per[n // w] = per.get(n // w, 0) | (1 << (n % w))
            return [((f["name"], i), m) for i, m in per.items()]
        if f["layout"] == "scalar":
            m = 0
            for b in parse_bits(e["bits"], w):
                m |= 1 << b
            return [((f["name"], 0), m)]
        if f["layout"] == "scenes":
            key = e.get("key")
            if key not in f["keys"]:
                raise MaskError("unknown scene key %r" % (key,))
            sc = e.get("scene")
            scenes = range(words) if sc == "all" else [sc]
            m = 0
            for b in parse_bits(e["bits"], w):
                m |= 1 << b
            out = []
            for s in scenes:
                if not _isint(s) or not 0 <= s < words:
                    raise MaskError("scene index %r out of range" % (s,))
                out.append(((f["name"], s, key), m))
            return out
        raise MaskError("unknown layout %r" % f["layout"])

    def _load_bit_entry(self, e, owned, source):
        c = e.get("class")
        what = "%s entry %s %s" % (source, e.get("field"), e.get("bits"))
        if c not in CLASSES:
            self._problem("%s: bad class %r" % (what, c))
            return
        self._check_meta(e, what, c)
        try:
            locs = self._loc_bits(e)
        except (MaskError, KeyError, ValueError) as ex:
            self._problem("%s: %s" % (what, ex))
            return
        for loc, m in locs:
            per = owned.setdefault(loc, {})
            for other, om in per.items():
                if other != c and (om & m):
                    self._problem("%s: bits %#x of %s overlap class %s" % (what, om & m, loc, other))
            per[c] = per.get(c, 0) | m
        self.entries.append(dict(e, source=source))

    def _load_claims(self, claims, owned):
        for e in claims.get("entries", []):
            if not e.get("active"):
                continue
            what = "claim %s" % e.get("id")
            if e.get("category") not in CLAIM_CLASS:
                self._problem("%s: active claims must be category A or B, got %r" % (what, e.get("category")))
                continue
            if e.get("mechanismCoupled"):
                self._problem("%s: mechanism-coupled entries must stay U (D-031)" % what)
                continue
            if e.get("status") != "Approved":
                self._problem("%s: active claim must be status Approved" % what)
                continue
            if e.get("class") != CLAIM_CLASS[e["category"]]:
                self._problem("%s: class %r does not match category %s" % (what, e.get("class"), e["category"]))
                continue
            for s in e.get("storage", []):
                if s.get("kind") == "scene":
                    be = {"field": "sceneFlags", "scene": s["scene"], "key": s["key"], "bits": s["bits"],
                          "class": e["class"], "status": "Approved", "evidence": e.get("evidence", ""),
                          "claim": e["id"]}
                    self._load_bit_entry(be, owned, source="claim")
                    self.claim_scene_entries.append(e)
                elif s.get("kind") == "flag":
                    self._check_flag_claim(e, s, owned)
                else:
                    self._problem("%s: unknown storage kind %r" % (what, s.get("kind")))

    def _check_flag_claim(self, e, s, owned):
        """kind 'flag' claims are applied by the mask table; verify they agree."""
        what = "claim %s" % e["id"]
        try:
            locs = self._loc_bits({"field": s["field"], "bits": s["bits"]})
        except (MaskError, KeyError, ValueError) as ex:
            self._problem("%s: %s" % (what, ex))
            return
        self._flag_claim_checks = getattr(self, "_flag_claim_checks", [])
        self._flag_claim_checks.append((e, locs))

    def finish_claim_checks(self):
        """Run after masks are built: flag claims must match mask classes."""
        checks, self._flag_claim_checks = getattr(self, "_flag_claim_checks", []), []
        for e, locs in checks:
            for loc, m in locs:
                got = self.masks.get(loc, {"W": 0, "P": 0, "T": 0})[e["class"]]
                if (got & m) != m:
                    self._problem("claim %s: bits %#x at %s are not %s in the mask table" % (e["id"], m & ~got, loc, e["class"]))

    # ---- lookup -------------------------------------------------------
    def locate(self, addr):
        """addr tuple -> loc if it is a word location, else None."""
        n = len(addr)
        if n == 2 and addr[0] in self.fields and self.fields[addr[0]]["layout"] == "list" \
                and _isint(addr[1]):
            return (addr[0], addr[1])
        if n == 2 and addr == ("inventory", "questItems"):
            return ("questItems", 0)
        if n == 3 and addr[0] == "sceneFlags" and _isint(addr[1]) and addr[2] in self.fields["sceneFlags"]["keys"]:
            return ("sceneFlags", addr[1], addr[2])
        return None

    def class_masks(self, loc):
        m = self.masks.get(loc)
        if m is None:
            return 0, 0, 0
        return m["W"], m["P"], m["T"]

    def whole_class(self, addr):
        hit = self.whole.get(tuple(addr))
        return hit[0] if hit else None

    def all_word_locs(self):
        """Every word location the table declares (for P1 totality)."""
        for name, f in self.fields.items():
            if f["layout"] in ("list", "scalar"):
                for i in range(f["words"]):
                    yield (name, i)
            else:
                for s in range(f["words"]):
                    for k in f["keys"]:
                        yield (name, s, k)

    def width_of(self, loc):
        return self.fields[loc[0]]["width"]


def check_table(mt):
    """P1: table totality and disjointness. Returns a list of failure strings."""
    mt.finish_claim_checks()
    fails = list(mt.problems)
    for loc in mt.all_word_locs():
        full = (1 << mt.width_of(loc)) - 1
        w, p, t = mt.class_masks(loc)
        for a, b, n in ((w, p, "W&P"), (w, t, "W&T"), (p, t, "P&T")):
            if a & b:
                fails.append("%s: %s overlap %#x" % (loc, n, a & b))
        if (w | p | t) & ~full:
            fails.append("%s: classified bits outside the word width" % (loc,))
        u = full & ~(w | p | t)
        if (w | p | t | u) != full or (u & (w | p | t)):
            fails.append("%s: W|P|T|U is not total/disjoint" % (loc,))
    return fails
