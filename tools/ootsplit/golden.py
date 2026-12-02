"""Golden vectors (TASK-004 checkpoint 2): language-neutral legacy -> split pairs and refusal cases.

The C++ codec (later task) must reproduce these byte-for-byte. Files are canonical JSON
(`rfc_layout.canonical_bytes`: sorted keys, compact, UTF-8, no trailing newline). Vectors are
float-free so no number-formatting rule is needed. Real saves are never read here; real-derived
vectors come from `sanitize()` output only and are built by make_golden.py into a directory the
owner reviews first.
"""
import copy
import hashlib
import json
import os

from . import fixtures as F
from . import rfc_layout as R
from . import splitlib as S
from .masks import MaskTable, DEFAULT_MASK_PATH, DEFAULT_CLAIM_PATH

HERE = os.path.dirname(os.path.abspath(__file__))
GOLDEN_DIR = os.path.normpath(os.path.join(HERE, "..", "golden"))
FORMAT = 1


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def table_sha256():
    h = hashlib.sha256()
    for p in (DEFAULT_MASK_PATH, DEFAULT_CLAIM_PATH):
        with open(p, "rb") as f:
            h.update(sha256(f.read()).encode())
    return h.hexdigest()


def hex_id(n):
    return "%032x" % n


def params_for(tag, n, mode="individual"):
    return dict(campaign_id=hex_id(0xC0FFEE00 + n), created_at=1700000000000, player_id=hex_id(0xA11CE000 + n),
                updated_at=1700000100000, source_player_id=hex_id(0xA11CE000 + n), skulltula_mode=mode,
                last_campaign_id=None)


def refusal_code(ex):
    """Stable, language-neutral name of an expected refusal."""
    for cls, code in ((S.UnsupportedFileTypeError, "unsupported_file_type"), (S.QuestMismatchError, "quest_mismatch"),
                      (S.InconsistentError, "inconsistent"), (S.VersionError, "version"),
                      (S.DamagedError, "damaged"), (R.InvalidIdError, "invalid_id"), (R.MapperError, "damaged"),
                      (S.OwnershipError, "ownership"), (S.SplitError, "split_error")):
        if isinstance(ex, cls):
            return code
    raise ex


def _defloat(x):
    """Golden vectors are float-free (no number-formatting rule needed): floats -> ints."""
    if isinstance(x, float):
        return int(round(x * 4))
    if isinstance(x, dict):
        return {k: _defloat(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_defloat(v) for v in x]
    return x


def _strip(c):
    c = copy.deepcopy(c)
    c.pop("_synthetic", None)
    return _defloat(c)


def accepted_vector(vid, origin, container, params, mt):
    legacy = _strip(container)
    p = dict(params)
    if "quest" not in p:
        p["quest"] = S.derive_quest(legacy)
    split = R.split_rfc(legacy, mt, **p)
    R.check_ids(split)
    back = R.recombine_rfc(split, mt)
    assert R.canonical_bytes(back) == R.canonical_bytes(legacy), vid
    assert not R.contains_float(legacy) and not R.contains_float(split), vid + ": float in vector"
    try:
        meta = S.meta_from_base(legacy)
    except S.MetaError as ex:
        meta = {"invalid": str(ex)}
    return {"id": vid, "kind": "accepted", "origin": origin, "operation": "split", "params": p,
            "expectedMeta": meta}, R.canonical_bytes(legacy), R.canonical_bytes(split)


def synthetic_accepted(mt):
    out = []
    n = 0
    for name, kw in F.FIXTURES:
        n += 1
        if name == "synthetic:adversarial":
            continue                       # contains floats/odd types on purpose (validator-only)
        c = F.build((name, kw))
        out.append(accepted_vector(name.replace(":", "-"), "synthetic", c, params_for(name, n), mt))
    # master quest, vanilla file type: quest derived from isMasterQuest
    c = F.build(("mq", dict(seed=21, density=0.5)))
    c["sections"]["base"]["data"]["isMasterQuest"] = True
    out.append(accepted_vector("synthetic-mq", "synthetic", c, params_for("mq", 21), mt))
    # shared skulltula mode seeds gsConsumed from the founding save (D-029)
    c = F.build(("shared", dict(seed=22, density=0.5)))
    out.append(accepted_vector("synthetic-shared-gs", "synthetic", c, params_for("shared", 22, "shared"), mt))
    # missing fileType means vanilla (pinned loader default)
    c = F.build(("nofiletype", dict(seed=23, density=0.5)))
    c.pop("fileType")
    out.append(accepted_vector("synthetic-no-filetype", "synthetic", c, params_for("nft", 23), mt))
    return out


def _base_legacy(seed=31):
    c = _strip(F.build(("r", dict(seed=seed, density=0.5))))
    c["sections"]["base"]["data"]["sceneFlags"] = c["sections"]["base"]["data"]["sceneFlags"][:6]   # keep refusal inputs small
    return c


def refusal_vectors(mt):
    """-> list of (meta dict, input bytes). operation split|recombine; result is always a refusal."""
    out = []
    P = params_for("r", 31)

    def split_case(vid, container, note):
        try:
            R.split_rfc(container, mt, **dict(P, quest="vanilla"))
        except (S.SaveToolError,) as ex:
            out.append(({"id": vid, "kind": "refusal", "origin": "synthetic", "operation": "split", "params": dict(P, quest="vanilla"),
                         "expect": refusal_code(ex), "note": note}, R.canonical_bytes(container)))
            return
        raise AssertionError("expected refusal: " + vid)

    for ft, name in ((4, "speedrun"), (1, "rando"), (2, "preset"), (3, "spoiler")):
        c = _base_legacy(); c["fileType"] = ft
        split_case("refuse-split-filetype-%d-%s" % (ft, name), c, "fileType %d (%s) is not split" % (ft, name))
    c = _base_legacy(); c["fileType"] = 4; c["sections"]["base"]["data"]["isMasterQuest"] = True
    split_case("refuse-split-speedrun-master", c, "speedrun-master also writes isMasterQuest=true; never inferred as MQ")
    c = _base_legacy(); c["fileType"] = "vanilla"
    split_case("refuse-split-filetype-string", c, "fileType must be an integer")
    c = _base_legacy(); c["fileType"] = True
    split_case("refuse-split-filetype-bool", c, "a boolean is not an integer fileType")
    c = _base_legacy(); c.pop("fileType"); c["sections"]["randomizer"] = {"version": 1, "data": {}}
    split_case("refuse-split-no-filetype-with-randomizer", c, "missing fileType + randomizer section is ambiguous")
    c = _base_legacy(); c["sections"]["base"]["version"] = 3
    split_case("refuse-split-base-v3", c, "only base v4 is split")
    c = _base_legacy(); del c["sections"]["base"]["version"]
    split_case("refuse-split-base-no-version", c, "base.version missing")
    c = _base_legacy(); c["sections"]["world"] = {"version": 1, "data": {}}
    split_case("refuse-split-world-beside-base", c, "inconsistent: base beside world")

    good_legacy = _base_legacy()
    good = R.split_rfc(good_legacy, mt, **dict(P, quest="vanilla"))

    def recombine_case(vid, rfc, note):
        try:
            R.recombine_rfc(rfc, mt)
        except S.SaveToolError as ex:
            out.append(({"id": vid, "kind": "refusal", "origin": "synthetic", "operation": "recombine",
                         "expect": refusal_code(ex), "note": note}, R.canonical_bytes(rfc)))
            return
        raise AssertionError("expected refusal: " + vid)

    def mut(fn):
        x = copy.deepcopy(good); fn(x); return x

    def secs(x):
        return x["sections"]
    recombine_case("refuse-recombine-base-beside-split", mut(lambda x: secs(x).__setitem__("base", {"version": 4, "data": {}})),
                   "A5: base beside world and player")
    recombine_case("refuse-recombine-base-beside-player", mut(lambda x: (secs(x).pop("world"), secs(x).__setitem__("base", {"version": 4, "data": {}}))),
                   "A5: base beside player only")
    recombine_case("refuse-recombine-only-world", mut(lambda x: secs(x).pop("player")), "exactly one of world/player")
    recombine_case("refuse-recombine-only-player", mut(lambda x: secs(x).pop("world")), "exactly one of world/player")
    recombine_case("refuse-recombine-schema-2", mut(lambda x: secs(x)["world"]["data"].__setitem__("schemaVersion", 2)), "unknown schemaVersion")
    recombine_case("refuse-recombine-section-version-2", mut(lambda x: secs(x)["player"].__setitem__("version", 2)), "unknown section version")
    recombine_case("refuse-recombine-mask-2", mut(lambda x: (secs(x)["world"]["data"].__setitem__("maskVersion", 2), secs(x)["player"]["data"].__setitem__("maskVersion", 2))), "unknown maskVersion")
    recombine_case("refuse-recombine-mask-mismatch", mut(lambda x: secs(x)["player"]["data"].__setitem__("maskVersion", 2)), "world/player maskVersion differ")
    recombine_case("refuse-recombine-index-wrong", mut(lambda x: secs(x)["player"]["data"]["baseSection"].__setitem__("index", 3)), "A1: index != canonical position")
    recombine_case("refuse-recombine-index-bool", mut(lambda x: secs(x)["player"]["data"]["baseSection"].__setitem__("index", True)), "A1: index must be an integer, not a bool")
    recombine_case("refuse-recombine-index-negative", mut(lambda x: secs(x)["player"]["data"]["baseSection"].__setitem__("index", -1)), "A1: negative index")
    recombine_case("refuse-recombine-meta-has-data", mut(lambda x: secs(x)["player"]["data"]["baseSection"]["meta"].__setitem__("data", {})), "A1: meta must not contain data")
    recombine_case("refuse-recombine-meta-no-version", mut(lambda x: secs(x)["player"]["data"]["baseSection"]["meta"].pop("version")), "A1: meta.version required")
    recombine_case("refuse-recombine-meta-version-9", mut(lambda x: secs(x)["player"]["data"]["baseSection"]["meta"].__setitem__("version", 9)), "A1: no registered base loader")
    recombine_case("refuse-recombine-no-basesection", mut(lambda x: secs(x)["player"]["data"].pop("baseSection")), "A1: baseSection required")
    # A3/A4: ids and timestamps are checked on the real recombine path
    W = lambda x: secs(x)["world"]["data"]
    Pl = lambda x: secs(x)["player"]["data"]
    recombine_case("refuse-recombine-campaign-id-bad", mut(lambda x: W(x)["campaign"].__setitem__("id", "camp-A")), "A4: campaign.id not 128-bit lowercase hex")
    recombine_case("refuse-recombine-campaign-id-upper", mut(lambda x: W(x)["campaign"].__setitem__("id", "A" * 32)), "A4: uppercase hex is not canonical")
    recombine_case("refuse-recombine-player-id-short", mut(lambda x: Pl(x).__setitem__("playerId", "a" * 31)), "A4: playerId must be 32 hex")
    recombine_case("refuse-recombine-player-id-null", mut(lambda x: Pl(x).__setitem__("playerId", None)), "A4: playerId must be a string")
    recombine_case("refuse-recombine-created-at-negative", mut(lambda x: W(x)["campaign"].__setitem__("createdAt", -1)), "A3: createdAt must be >= 0")
    recombine_case("refuse-recombine-created-at-string", mut(lambda x: W(x)["campaign"].__setitem__("createdAt", "1")), "A3: createdAt must be an integer")
    recombine_case("refuse-recombine-updated-at-bool", mut(lambda x: W(x).__setitem__("updatedAt", True)), "A3: a boolean is not a timestamp")
    recombine_case("refuse-recombine-updated-at-negative", mut(lambda x: W(x).__setitem__("updatedAt", -5)), "A3: updatedAt must be >= 0")
    recombine_case("refuse-recombine-campaign-id-trailing-newline", mut(lambda x: W(x)["campaign"].__setitem__("id", W(x)["campaign"]["id"] + "\n")), "A4: 32 hex plus a newline is not an id (fullmatch)")
    recombine_case("refuse-recombine-player-id-trailing-newline", mut(lambda x: Pl(x).__setitem__("playerId", Pl(x)["playerId"] + "\n")), "A4: 32 hex plus a newline is not an id (fullmatch)")
    recombine_case("refuse-recombine-source-player-id-null", mut(lambda x: W(x).__setitem__("sourcePlayerId", None)), "RFC s2: sourcePlayerId must be a string")
    recombine_case("refuse-recombine-source-player-id-int", mut(lambda x: W(x).__setitem__("sourcePlayerId", 5)), "RFC s2: sourcePlayerId must be a string")
    recombine_case("refuse-recombine-last-campaign-id-int", mut(lambda x: Pl(x).__setitem__("lastCampaignId", 5)), "RFC s2: lastCampaignId must be a string or null")
    recombine_case("refuse-recombine-last-campaign-id-list", mut(lambda x: Pl(x).__setitem__("lastCampaignId", [])), "RFC s2: lastCampaignId must be a string or null")
    # malformed objects fail in a controlled way
    recombine_case("refuse-recombine-world-flags-list", mut(lambda x: W(x).__setitem__("flags", [])), "world.flags must be an object")
    recombine_case("refuse-recombine-world-flags-null", mut(lambda x: W(x).__setitem__("flags", None)), "world.flags must be an object")
    recombine_case("refuse-recombine-claims-flags-int", mut(lambda x: Pl(x)["claims"].__setitem__("flags", 1)), "player.claims.flags must be an object")
    recombine_case("refuse-recombine-claims-string", mut(lambda x: Pl(x).__setitem__("claims", "x")), "player.claims must be an object")
    # an unknown top-level key in a world/player section is refused, not dropped
    recombine_case("refuse-recombine-unknown-world-key", mut(lambda x: secs(x)["world"]["data"].__setitem__("surprise", 1)), "mapper is fail-closed")
    # world may not carry personal bits
    def own(x):
        w = secs(x)["world"]["data"]
        w["flags"]["itemGetInf"] = [0xFFFF] * 4
    recombine_case("refuse-recombine-world-has-p-bits", mut(own), "ownership: W section carries non-W bits")
    return out


# Owner-reviewed, SANITIZED real-derived fixtures (owner approval 2026-12-01). The legacy files are
# fixed inputs committed in tools/golden/; their SHA-256 is pinned here so any edit is refused rather
# than regenerated. The split files, params and expectedMeta are always regenerated from the legacy.
REAL_FIXTURES = (
    ("real-a", 101, "a21ac05217108c3d0e7baecaaa1c773107510e40abe49b2c3670fcbbf6422503"),
    ("real-b", 102, "ca6e0c46dca8751e65193daaa288b822bcc9c148d215f32c7d7340bfbb975eb8"),
)


class RealFixtureError(S.SaveToolError):
    pass


def real_accepted(mt, source_dir=None):
    """Accepted vectors from the committed sanitized-real legacy files -> list of (meta, legacy, split)."""
    source_dir = source_dir or GOLDEN_DIR
    out = []
    for vid, tag_n, pinned in REAL_FIXTURES:
        try:
            raw = _read(source_dir, vid + ".legacy.json")
        except OSError as ex:
            raise RealFixtureError("%s.legacy.json missing: %s" % (vid, ex))
        if sha256(raw) != pinned:
            raise RealFixtureError("%s.legacy.json differs from the owner-approved bytes (sha256 %s); refusing to regenerate" % (vid, sha256(raw)))
        meta, lb, sb = real_derived(json.loads(raw.decode("utf-8")), vid, mt, tag_n)
        if lb != raw:
            raise RealFixtureError("%s.legacy.json is not canonical" % vid)
        out.append((meta, lb, sb))
    return out


def build_all(mt=None, source_dir=None):
    """-> dict filename -> bytes (includes manifest.json). Deterministic."""
    mt = mt or MaskTable.load()
    files = {}
    vectors = []
    for meta, lb, sb in synthetic_accepted(mt) + real_accepted(mt, source_dir):
        files[meta["id"] + ".legacy.json"] = lb
        files[meta["id"] + ".split.json"] = sb
        meta = dict(meta, legacy={"file": meta["id"] + ".legacy.json", "sha256": sha256(lb)},
                    split={"file": meta["id"] + ".split.json", "sha256": sha256(sb)})
        vectors.append(meta)
    for meta, ib in refusal_vectors(mt):
        files[meta["id"] + ".input.json"] = ib
        vectors.append(dict(meta, input={"file": meta["id"] + ".input.json", "sha256": sha256(ib)}))
    manifest = {"format": FORMAT, "maskVersion": mt.version, "schemaVersion": mt.schema_version,
                "tableSha256": table_sha256(),
                "encoding": "canonical JSON: sorted keys, separators , and :, UTF-8, ensure_ascii false, no trailing newline",
                "vectors": vectors}
    files["manifest.json"] = json.dumps(manifest, sort_keys=True, indent=1, ensure_ascii=False).encode("utf-8") + b"\n"
    return files


def real_derived(container, vid, mt, tag_n):
    """One accepted vector from an already-SANITIZED real container -> (meta, legacy bytes, split bytes)."""
    meta, lb, sb = accepted_vector(vid, "sanitized-real", container, params_for(vid, tag_n), mt)
    meta = dict(meta, legacy={"file": vid + ".legacy.json", "sha256": sha256(lb)},
                split={"file": vid + ".split.json", "sha256": sha256(sb)})
    return meta, lb, sb


def _read(d, name):
    with open(os.path.join(d, name), "rb") as f:
        return f.read()


def verify_dir(d, mt=None):
    """Independent re-check of a golden directory against the library. -> list of problems (empty = OK).

    Accepted vectors: legacy -> split reproduces the committed bytes exactly, split -> legacy
    reproduces the legacy bytes, hashes match, vectors are float-free. Refusal vectors: the
    operation raises exactly the recorded refusal code. Also: no stray files, table hash current.
    """
    mt = mt or MaskTable.load()
    problems = []
    try:
        man = json.loads(_read(d, "manifest.json").decode("utf-8"))
    except (OSError, ValueError) as ex:
        return ["manifest.json unreadable: %s" % ex]
    if man.get("format") != FORMAT:
        problems.append("manifest format %r != %r" % (man.get("format"), FORMAT))
    if man.get("tableSha256") != table_sha256():
        problems.append("tableSha256 is stale (mask table or claim list changed)")
    if man.get("maskVersion") != mt.version or man.get("schemaVersion") != mt.schema_version:
        problems.append("mask/schema version differs from the table")
    listed = {"manifest.json"}
    seen = set()
    for v in man.get("vectors", []):
        vid = v.get("id")
        if vid in seen:
            problems.append("duplicate id " + str(vid))
        seen.add(vid)
        try:
            if v["kind"] == "accepted":
                for key in ("legacy", "split"):
                    listed.add(v[key]["file"])
                    if sha256(_read(d, v[key]["file"])) != v[key]["sha256"]:
                        problems.append("%s: %s hash mismatch" % (vid, key))
                lb, sb = _read(d, v["legacy"]["file"]), _read(d, v["split"]["file"])
                legacy = json.loads(lb.decode("utf-8"))
                if R.contains_float(legacy) or R.contains_float(json.loads(sb.decode("utf-8"))):
                    problems.append("%s: contains a float" % vid)
                got = R.split_rfc(legacy, mt, **v["params"])
                if R.canonical_bytes(got) != sb:
                    problems.append("%s: split bytes differ from a fresh split" % vid)
                if R.canonical_bytes(legacy) != lb or R.canonical_bytes(json.loads(sb.decode("utf-8"))) != sb:
                    problems.append("%s: file is not canonical" % vid)
                back = R.recombine_rfc(json.loads(sb.decode("utf-8")), mt)
                if R.canonical_bytes(back) != lb:
                    problems.append("%s: recombine != legacy" % vid)
                try:
                    meta = S.meta_from_base(legacy)
                except S.MetaError as ex:
                    meta = {"invalid": str(ex)}
                if S.canon(meta) != S.canon(v["expectedMeta"]):
                    problems.append("%s: expectedMeta differs" % vid)
            elif v["kind"] == "refusal":
                listed.add(v["input"]["file"])
                ib = _read(d, v["input"]["file"])
                if sha256(ib) != v["input"]["sha256"]:
                    problems.append("%s: input hash mismatch" % vid)
                x = json.loads(ib.decode("utf-8"))
                try:
                    if v["operation"] == "split":
                        R.split_rfc(x, mt, **v["params"])
                    else:
                        R.recombine_rfc(x, mt)
                    problems.append("%s: expected refusal %s but the operation succeeded" % (vid, v["expect"]))
                except S.SaveToolError as ex:
                    if refusal_code(ex) != v["expect"]:
                        problems.append("%s: refused as %s, expected %s" % (vid, refusal_code(ex), v["expect"]))
            else:
                problems.append("%s: unknown kind %r" % (vid, v.get("kind")))
        except (OSError, KeyError, ValueError, TypeError, AttributeError, S.SaveToolError) as ex:
            problems.append("%s: %s: %s" % (vid, type(ex).__name__, ex))
    # Owner-approved real-derived fixtures: enforce the pinned legacy hashes independently of the
    # manifest, so a legacy file edited together with its split, manifest hashes and expectedMeta is rejected.
    pinned = {vid: h for vid, _n, h in REAL_FIXTURES}
    real_ids = {v.get("id") for v in man.get("vectors", []) if v.get("origin") == "sanitized-real"}
    for vid in sorted(set(pinned) - seen):
        problems.append("%s: approved sanitized-real vector missing from the manifest" % vid)
    for vid in sorted(real_ids - set(pinned)):
        problems.append("%s: sanitized-real vector is not an owner-approved fixture (not in REAL_FIXTURES)" % vid)
    for vid, tag_n, h in REAL_FIXTURES:
        try:
            raw = _read(d, vid + ".legacy.json")
        except OSError as ex:
            problems.append("%s: approved legacy file unreadable: %s" % (vid, ex))
            raw = None
        if raw is not None and sha256(raw) != h:
            problems.append("%s: legacy file differs from the owner-approved bytes (pinned sha256 %s, found %s)" % (vid, h, sha256(raw)))
            raw = None
        # exactly one entry, accepted, sanitized-real, pointing at this id's own files, with the deterministic params
        entries = [v for v in man.get("vectors", []) if v.get("id") == vid]
        if len(entries) != 1:
            if entries:
                problems.append("%s: expected exactly one manifest entry, found %d" % (vid, len(entries)))
            continue
        e = entries[0]
        if e.get("kind") != "accepted" or e.get("origin") != "sanitized-real" or e.get("operation") != "split":
            problems.append("%s: approved fixture must be an accepted sanitized-real split vector" % vid)
        for key, want in (("legacy", vid + ".legacy.json"), ("split", vid + ".split.json")):
            ref = e.get(key)
            if type(ref) is not dict or ref.get("file") != want:
                problems.append("%s: %s.file must be %r, found %r" % (vid, key, want, ref.get("file") if type(ref) is dict else ref))
        if raw is not None:
            try:
                want_params = dict(params_for(vid, tag_n), quest=S.derive_quest(json.loads(raw.decode("utf-8"))))
            except (ValueError, S.SaveToolError) as ex:
                problems.append("%s: cannot derive approved params: %s" % (vid, ex))
            else:
                if e.get("params") != want_params:
                    problems.append("%s: params differ from the approved deterministic params" % vid)
    on_disk = {n for n in os.listdir(d) if n.endswith(".json")}
    for n in sorted(on_disk - listed):
        problems.append("stray file " + n)
    for n in sorted(listed - on_disk):
        problems.append("missing file " + n)
    return problems
