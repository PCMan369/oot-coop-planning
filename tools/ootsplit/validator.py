"""RFC-001 s6 acceptance properties P1-P10. Each check returns (status, detail).

Status is PASS, FAIL or NOT RUN. A check never edits its input; anything touching
disk uses a scratch directory it creates itself.
"""
import copy
import hashlib
import itertools
import json
import os
import shutil
import tempfile

from . import fixtures as F
from . import splitlib as S
from . import store as ST
from .masks import check_table, _isint

PASS, FAIL, NOT_RUN = "PASS", "FAIL", "NOT RUN"


def _res(ok, detail=""):
    return (PASS if ok else FAIL, detail)


def _get(tree, addr):
    node = tree
    for k in addr:
        try:
            node = node[k]
        except (KeyError, IndexError, TypeError):
            return None
    return node


def word_locs_of(data, mt):
    """Word locations present in a base.data image -> list of (addr, loc)."""
    out = []
    if type(data) is not dict:
        return out
    for name, f in mt.fields.items():
        if f["layout"] == "list":
            v = data.get(name)
            if type(v) is list:
                out += [((name, i), (name, i)) for i in range(len(v))]
        elif f["layout"] == "scalar":
            inv = data.get("inventory")
            if type(inv) is dict and "questItems" in inv:
                out.append((("inventory", "questItems"), ("questItems", 0)))
        else:
            v = data.get(name)
            if type(v) is list:
                for i, sc in enumerate(v):
                    if type(sc) is dict:
                        out += [((name, i, k), (name, i, k)) for k in f["keys"] if k in sc]
    return out


# ------------------------------------------------------------------ P1
def p1_table(mt):
    fails = check_table(mt)
    return _res(not fails, "%d word locations; %d W/P/T masks" % (sum(1 for _ in mt.all_word_locs()), len(mt.masks))
                if not fails else "; ".join(fails[:5]))


# ------------------------------------------------------------------ P2
def p2_roundtrip(mt, c, params):
    s = S.Split(c, mt, **params)
    r = S.Recombine(s, mt)
    return _res(S.canon(r) == S.canon(c), "Recombine(Split(x)) == x on the whole container")


# ------------------------------------------------------------------ P3
def p3_idempotence(mt, c, params):
    s = S.Split(c, mt, **params)
    r = S.Recombine(s, mt)
    s2 = S.Split(r, mt, **S.params_of(s))
    ok = S.canon(s2) == S.canon(s) and S.canon(S.Recombine(s2, mt)) == S.canon(r)
    return _res(ok, "Split(Recombine(Split(x))) == Split(x)")


# ------------------------------------------------------------------ P4
def p4_preservation(mt, c, params):
    s = S.Split(c, mt, **params)
    data = c["sections"]["base"]["data"]
    W = s["sections"]["world"]["data"]["data"]
    pl = s["sections"]["player"]["data"]
    P, T, U = pl["data"], pl["local"]["transient"], pl["local"]["unresolved"]
    problems = []
    for addr, loc in word_locs_of(data, mt):
        v = _get(data, addr)
        w, p, t = mt.class_masks(loc)
        if _isint(v) and v >= 0:
            exp = {"W": v & w if w else None, "P": v & p if p else None,
                   "T": v & t if t else None, "U": v & ~(w | p | t)}
            for cls, tree in (("W", W), ("P", P), ("T", T), ("U", U)):
                if _get(tree, addr) != exp[cls]:
                    problems.append("%s %s: got %r want %r" % (cls, addr, _get(tree, addr), exp[cls]))
        else:   # non-word value at a word location: verbatim U, nothing elsewhere
            if S.canon(_get(U, addr)) != S.canon(v) or any(_get(t_, addr) is not None for t_ in (W, P, T)):
                problems.append("non-word value at %s not preserved verbatim in U" % (addr,))
    # unknown keys preserved verbatim; no U/T/P content in world
    classified_roots = {path[0] for path in mt.whole} | {path[0] for path in mt.path_to_field}
    for k, v in data.items():
        if k not in classified_roots and S.canon(U.get(k)) != S.canon(v):
            problems.append("unclassified key %r not verbatim in U" % k)
    try:
        for cls, tree in (("W", W), ("P", P), ("T", T), ("U", U)):
            S.validate_component(tree, cls, mt)
    except S.OwnershipError as ex:
        problems.append(str(ex))
    if S.canon(S.Recombine(s, mt)) != S.canon(c):
        problems.append("recombine mismatch")
    return _res(not problems, "; ".join(problems[:4]) or "every non-W/P bit is in local and recombines; world holds only W")


# ------------------------------------------------------------------ P5
def p5_world_replace(mt, a, b, pa, pb):
    sa, sb = S.Split(a, mt, **pa), S.Split(b, mt, **pb)
    snap_a, snap_b = S.canon(sa), S.canon(sb)
    r = S.ReplaceWorld(sa, sb, mt, join=True)
    problems = []
    if S.exact(r["sections"]["player"]) != S.exact(sa["sections"]["player"]):
        problems.append("player section changed")
    if S.exact(r["sections"]["world"]) != S.exact(sb["sections"]["world"]):
        problems.append("world is not B's")
    for n in sa["sections"]:
        if n not in ("world",) and S.exact(r["sections"][n]) != S.exact(sa["sections"][n]):
            problems.append("section %s changed" % n)
    ia = S.Recombine(sa, mt)["sections"]["base"]["data"]
    ib = S.Recombine(sb, mt)["sections"]["base"]["data"]
    ir = S.Recombine(r, mt)["sections"]["base"]["data"]
    for addr, loc in word_locs_of(ia, mt):
        va, vb, vr = _get(ia, addr), _get(ib, addr), _get(ir, addr)
        if not all(_isint(x) and x >= 0 for x in (va, vb, vr)):
            continue
        w, p, t = mt.class_masks(loc)
        if (vr & w) != (vb & w) or (vr & ~w) != (va & ~w):
            problems.append("word %s: W bits not B's or non-W bits not A's" % (addr,))
    for path, (cls, _) in mt.whole.items():
        got, wa, wb = _get(ir, path), _get(ia, path), _get(ib, path)
        if S.canon(got) != S.canon(wb if cls == "W" else wa):
            problems.append("whole field %s has wrong owner after replace" % ".".join(path))
    if S.canon(sa) != snap_a or S.canon(sb) != snap_b:
        problems.append("input mutated")
    r["sections"]["player"]["data"]["data"]["rupees"] = -1     # aliasing check
    r["sections"]["world"]["data"]["campaign"]["id"] = "mutated"
    if S.canon(sa) != snap_a or S.canon(sb) != snap_b:
        problems.append("result aliases an input")
    # ownership enforcement on incoming worlds
    bad = copy.deepcopy(sb)
    bad["sections"]["world"]["data"]["data"]["rupees"] = 99          # P field smuggled in
    bad2 = copy.deepcopy(sb)
    bad2["sections"]["world"]["data"]["data"]["eventChkInf"][0] = 0xFFFF   # U bits smuggled in
    for label, tampered in (("P field", bad), ("U bits", bad2)):
        try:
            S.ReplaceWorld(sa, tampered, mt, join=True)
            problems.append("world carrying %s was accepted" % label)
        except S.OwnershipError:
            pass
    try:
        S.ReplaceWorld(sa, sb, mt)
        problems.append("campaign change without join was accepted")
    except S.JoinRequired:
        pass
    same = S.ReplaceWorld(sa, sa, mt)
    if S.canon(same) != snap_a:
        problems.append("same-revision replace was not a no-op")
    return _res(not problems, "; ".join(problems[:4]) or "player/local byte-identical; W bits from B; P/T/U from A; world-only inputs rejected")


def p5_quest_mismatch(mt, a, b, pa, pb, qa, qb):
    """Mixed-quest pair: NOT RUN only if ReplaceWorld() itself raises QuestMismatchError.

    Both Split() inputs are built OUTSIDE the try, so a Split failure (or any other
    error) is a FAIL and can never be mistaken for a verified quest-mismatch refusal.
    """
    try:
        sa, sb = S.Split(a, mt, **pa), S.Split(b, mt, **pb)
    except Exception as ex:
        return FAIL, "could not build split inputs for quest-mismatch check: %s: %s" % (type(ex).__name__, ex)
    try:
        S.ReplaceWorld(sa, sb, mt, join=True)
    except S.QuestMismatchError:
        return NOT_RUN, "quests differ (%s vs %s): refusal verified; world replace not exercised" % (qa, qb)
    except Exception as ex:
        return FAIL, "ReplaceWorld failed for a reason other than quest mismatch: %s: %s" % (type(ex).__name__, ex)
    return FAIL, "quest mismatch (%s vs %s) was NOT refused" % (qa, qb)


# ------------------------------------------------------------------ P6
def p6_order(mt, c, params):
    s = S.Split(c, mt, **params)
    data = c["sections"]["base"]["data"]
    W = s["sections"]["world"]["data"]["data"]
    pl = s["sections"]["player"]["data"]
    trees = [W, pl["data"], pl["local"]["transient"], pl["local"]["unresolved"]]
    want = S.canon(data)
    for perm in itertools.permutations(range(4)):
        acc = None
        for i in perm:
            acc = S._merge(acc if acc is not None else {}, trees[i]) if acc is not None else copy.deepcopy(trees[i])
        if S.canon(acc) != want:
            return (FAIL, "order %s differs" % (perm,))
    return (PASS, "all 24 application orders give the same image")


# ------------------------------------------------------------------ P7
def p7_sections(mt, c, params):
    s = S.Split(c, mt, **params)
    r = S.Recombine(s, mt)
    problems = []
    for n in c["sections"]:
        if n == "base":
            continue
        if S.exact(s["sections"].get(n)) != S.exact(c["sections"][n]):
            problems.append("split changed %s" % n)
        if S.exact(r["sections"].get(n)) != S.exact(c["sections"][n]):
            problems.append("recombine changed %s" % n)
    if "base" in s["sections"]:
        problems.append("base still present after split")
    for k in c:
        if k != "sections" and S.exact(s.get(k)) != S.exact(c[k]):
            problems.append("container key %s changed" % k)
    return _res(not problems, "; ".join(problems) or "all non-base sections identical incl. key order")


# ------------------------------------------------------------------ P9
def p9_meta(mt, c, params):
    """Startup metadata (the pinned StartupCheckAndInitMeta read set, vanilla path): split == original.

    Checked two ways: read straight from the split sections (independent path) and from the in-memory
    recombined base block (the path the planned loader uses). Every field in S.META_KEYS is compared.
    """
    s = S.Split(c, mt, **params)
    try:
        a = S.meta_from_base(c)
    except S.MetaError as ex:        # the pinned scan would mark the slot invalid; the split path must too
        errs = []
        for fn in (lambda: S.meta_from_sections(s), lambda: S.meta_from_base(S.Recombine(s, mt))):
            try:
                fn()
                errs.append(None)
            except S.MetaError as ex2:
                errs.append(str(ex2))
        return _res(errs == [str(ex)] * 2, "slot invalid in the original (%s); the split path fails identically" % ex
                    if errs == [str(ex)] * 2 else "original invalid (%s) but split path gave %r" % (ex, errs))
    try:
        direct = S.meta_from_sections(s)
        via = S.meta_from_base(S.Recombine(s, mt))
    except S.SaveToolError as ex:
        return (FAIL, "split path raised %s: %s" % (type(ex).__name__, ex))
    bad = ["%s (direct)" % k for k in S.META_KEYS if S.canon(a.get(k)) != S.canon(direct.get(k))]
    bad += ["%s (recombined)" % k for k in S.META_KEYS if S.canon(a.get(k)) != S.canon(via.get(k))]
    missing = [k for k in S.META_KEYS if k not in a]
    ok = not bad and not missing and set(a) == set(S.META_KEYS)
    return _res(ok, "all %d metadata fields equal, direct and via recombine" % len(S.META_KEYS)
                if ok else "mismatch: " + ", ".join((bad + ["no field " + k for k in missing])[:6]))


# ------------------------------------------------------------------ P8
def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _snapshot_dir(d):
    return {n: _sha(os.path.join(d, n)) for n in sorted(os.listdir(d))}


def p8_crash(mt, a, b, pa, pb):
    """Crash/recovery model on scratch dirs. Synthetic input => not real-save evidence."""
    problems, cases = [], 0
    legacy_a = a
    s0, s1 = S.Split(a, mt, **pa), S.Split(b, mt, **pb)
    b0, b1 = ST.to_bytes(s0), ST.to_bytes(s1)
    root = tempfile.mkdtemp(prefix="p8-")
    try:
        def fresh(initial):
            d = tempfile.mkdtemp(dir=root)
            if initial == "legacy":
                with open(os.path.join(d, "f.sav"), "wb") as f:
                    f.write(ST.to_bytes(legacy_a))
            else:
                ST.write_safely(d, "f.sav", b0)
            with open(os.path.join(d, "f.pre-split.bak"), "wb") as f:
                f.write(ST.to_bytes(legacy_a))
            return d

        n = len(b1)
        steps = [("tmp_partial", k) for k in (0, 1, n // 4, n // 2, n - 1, n)] + [("after_tmp", None)] + \
                [("prev_partial", k) for k in (0, 1, len(b0) // 2, len(b0) - 1)] + [("after_prev", None), ("after_rename", None)]
        for initial in ("split", "legacy"):
            for step in steps:
                d = fresh(initial)
                old = legacy_a if initial == "legacy" else s0
                try:
                    ST.write_safely(d, "f.sav", b1, crash=step)
                except ST.SimulatedCrash:
                    pass
                cases += 1
                res = ST.load(d, "f.sav", mt)
                want_new = step[0] == "after_rename"
                if res.status != "ok":
                    problems.append("%s/%s: load %s" % (initial, step, res.status))
                    continue
                allowed = S.canon(s1) if want_new else S.canon(old)
                if S.canon(res.container) != allowed:
                    problems.append("%s/%s: loaded image is neither old nor new (or wrong one)" % (initial, step))
        # truncated/corrupt current file (non-atomic outcome): recover from .prev, never partial
        for k in (0, 1, n // 3, n // 2, n - 1):
            d = fresh("split")
            ST.write_safely(d, "f.sav", b1)                       # .prev now holds s0
            with open(os.path.join(d, "f.sav"), "r+b") as f:
                f.truncate(k)
            cases += 1
            res = ST.load(d, "f.sav", mt)
            if not (res.status == "ok" and res.source == "prev" and S.canon(res.container) == S.canon(s0)):
                problems.append("truncated current at %d: %r" % (k, res))
        # current + .prev corrupt -> .pre-split.bak (legacy), then unrecoverable
        d = fresh("split")
        ST.write_safely(d, "f.sav", b1)
        for fn in ("f.sav", "f.sav.prev"):
            with open(os.path.join(d, fn), "r+b") as f:
                f.truncate(10)
        res = ST.load(d, "f.sav", mt)
        cases += 1
        if not (res.status == "ok" and res.source == "pre-split.bak" and S.canon(res.container) == S.canon(legacy_a)):
            problems.append("bak recovery: %r" % res)
        os.remove(os.path.join(d, "f.pre-split.bak"))
        res = ST.load(d, "f.sav", mt)
        cases += 1
        if res.status != "unrecoverable" or res.container is not None:
            problems.append("all-corrupt did not report unrecoverable: %r" % res)
        # damaged-but-parseable current (one section lost) -> .prev
        d = fresh("split")
        ST.write_safely(d, "f.sav", b1)
        dam = copy.deepcopy(s1)
        del dam["sections"]["player"]
        with open(os.path.join(d, "f.sav"), "wb") as f:
            f.write(ST.to_bytes(dam))
        res = ST.load(d, "f.sav", mt)
        cases += 1
        if not (res.status == "ok" and res.source == "prev"):
            problems.append("damaged current: %r" % res)
        # verify-before-rename: a mismatching image writes nothing
        d = fresh("split")
        before = _snapshot_dir(d)
        try:
            ST.commit(d, "f.sav", s1, mt, expected_legacy=a)     # s1 recombines to b, not a
            problems.append("verify step accepted a mismatching image")
        except ST.VerifyError:
            pass
        cases += 1
        if _snapshot_dir(d) != before:
            problems.append("failed verification still wrote files")
        ST.commit(d, "f.sav", s1, mt, expected_legacy=b)
        if S.canon(ST.load(d, "f.sav", mt).container) != S.canon(s1):
            problems.append("good commit not loadable")
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return _res(not problems, ("%d crash/corruption cases (scratch-dir model; no power-loss durability proof). " % cases)
                + ("; ".join(problems[:4]) if problems else "all load old-or-new, never partial"))


# ------------------------------------------------------------------ P10
def _variants(s):
    def mut(fn):
        x = copy.deepcopy(s)
        fn(x)
        return x
    W = lambda x: x["sections"]["world"]["data"]
    P = lambda x: x["sections"]["player"]["data"]
    return [
        ("world maskVersion 2", mut(lambda x: W(x).update(maskVersion=2))),
        ("player maskVersion 2", mut(lambda x: P(x).update(maskVersion=2))),
        ("both maskVersion 0", mut(lambda x: (W(x).update(maskVersion=0), P(x).update(maskVersion=0)))),
        ("world maskVersion True", mut(lambda x: W(x).update(maskVersion=True))),
        ("world maskVersion '1'", mut(lambda x: W(x).update(maskVersion="1"))),
        ("world schemaVersion 2", mut(lambda x: W(x).update(schemaVersion=2))),
        ("player schemaVersion 9", mut(lambda x: P(x).update(schemaVersion=9))),
        ("player section version 2", mut(lambda x: x["sections"]["player"].update(version=2))),
    ]


def p10_versions(mt, a, b, pa, pb):
    problems = []
    s, sb = S.Split(a, mt, **pa), S.Split(b, mt, **pb)
    root = tempfile.mkdtemp(prefix="p10-")
    try:
        for label, bad in _variants(s):
            d = tempfile.mkdtemp(dir=root)
            ST.write_safely(d, "f.sav", ST.to_bytes(s))         # a valid .prev/current pair
            with open(os.path.join(d, "f.sav"), "wb") as f:
                f.write(ST.to_bytes(bad))
            before = _snapshot_dir(d)
            res = ST.load(d, "f.sav", mt)
            if res.status != "refused" or res.container is not None:
                problems.append("%s: load did not refuse (%s)" % (label, res.status))
            if _snapshot_dir(d) != before:
                problems.append("%s: file(s) modified" % label)
            for fn in (lambda: S.Recombine(bad, mt), lambda: S.ReplaceWorld(bad, sb, mt, join=True),
                       lambda: S.ReplaceWorld(s, bad, mt, join=True)):
                try:
                    fn()
                    problems.append("%s: library call did not refuse" % label)
                except S.VersionError:
                    pass
            # a valid .prev must NOT be used as a silent fallback
            if res.status == "ok":
                problems.append("%s: fell back to another file" % label)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return _res(not problems, "; ".join(problems[:4]) or "8 version-mismatch variants refused; files bit-identical; no .prev fallback")


# ------------------------------------------------------------------ extras (reported with P1)
def extra_checks(mt):
    """Decision-specific golden checks (D-030..D-032, D-031) and claim-list safety. -> list of (name,(status,detail))."""
    out = []
    sw = lambda s: mt.class_masks(("sceneFlags", s, "swch"))
    ok = sw(5) == (0x70000000, 0, 0) and sw(3) == (0, 0, 0x08000000) and all(
        sw(s) == (0, 0, 0) for s in range(124) if s not in (3, 5))
    out.append(("D-030 swch: only Water 0x1C-0x1E=W, Forest 0x1B=T", _res(ok)))
    out.append(("D-030 clear: all U", _res(all(mt.class_masks(("sceneFlags", s, "clear")) == (0, 0, 0) for s in range(124)))))
    out.append(("D-032 infTable[26] = W (all 16 bits)", _res(mt.class_masks(("infTable", 26)) == (0xFFFF, 0, 0))))
    out.append(("claim-less: chest/collect/unk U everywhere",
                _res(all(mt.class_masks(("sceneFlags", s, k)) == (0, 0, 0) for s in range(124) for k in ("chest", "collect", "unk")))))
    w0, p0, t0 = mt.class_masks(("eventChkInf", 0))
    out.append(("randomizerInf / unnamed flags not classified",
                _res("randomizerInf" not in {p[0] for p in mt.whole} and not ((w0 | p0 | t0) & 1)
                     and mt.class_masks(("eventChkInf", 7)) == (0, 0, 0))))
    out.append(("no Provisional W in table",
                _res(not any(e["class"] == "W" and e["status"] == "Provisional" for e in mt.entries))))
    return out


# ------------------------------------------------------------------ runner
PROPS = ("P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10")


def run_synthetic(mt):
    """-> {prop: [(fixture, status, detail)]} using only synthetic fixtures."""
    results = {p: [] for p in PROPS}
    results["P1"].append(("table", *p1_table(mt)))
    pa, pb = F.default_params("A"), F.default_params("B")
    for name, c in F.all_fixtures():
        for prop, fn in (("P2", p2_roundtrip), ("P3", p3_idempotence), ("P4", p4_preservation),
                         ("P6", p6_order), ("P7", p7_sections), ("P9", p9_meta)):
            try:
                st, det = fn(mt, c, pa)
            except Exception as ex:      # a crash is a failure, never a pass
                st, det = FAIL, "%s: %s" % (type(ex).__name__, ex)
            results[prop].append((name, st, det))
    a, b = F.pair_for_replace()
    for prop, fn in (("P5", p5_world_replace), ("P8", p8_crash), ("P10", p10_versions)):
        try:
            st, det = fn(mt, a, b, pa, pb)
        except Exception as ex:
            st, det = FAIL, "%s: %s" % (type(ex).__name__, ex)
        results[prop].append(("synthetic:pair", st, det))
    return results


def run_real(mt, save_paths):
    """Run the properties on real saves. Reads copies only; originals are hashed before and after."""
    results = {p: [] for p in PROPS}
    before = {p: _sha(p) for p in save_paths}
    scratch = tempfile.mkdtemp(prefix="real-saves-")
    containers = []
    try:
        for p in save_paths:
            dst = os.path.join(scratch, os.path.basename(p))
            shutil.copyfile(p, dst)          # originals opened read-only; work on copies
            try:
                with open(dst, "r", encoding="utf-8") as f:
                    containers.append((os.path.basename(p), json.load(f)))
            except (ValueError, UnicodeDecodeError) as ex:
                for prop in ("P2", "P3", "P4", "P6", "P7", "P9"):
                    results[prop].append((os.path.basename(p), NOT_RUN, "not valid JSON: %s" % ex))
        pa = F.real_params("A")        # no explicit quest: exercises Split()'s isMasterQuest detection
        for name, c in containers:
            if S.split_state(c) != "legacy":
                for prop in ("P2", "P3", "P4", "P6", "P7", "P9"):
                    results[prop].append((name, NOT_RUN, "not a legacy single-base save (state %s)" % S.split_state(c)))
                continue
            reason = S.unsupported_reason(c)
            if reason:      # rando/speedrun/etc.: the tool must REFUSE. Verify the refusal; anything else is a FAIL.
                try:
                    S.Split(c, mt, **pa)
                    st, det = FAIL, "unsupported save was split instead of refused (%s)" % reason
                except S.UnsupportedFileTypeError:
                    st, det = NOT_RUN, "unsupported: %s; refusal verified" % reason
                except Exception as ex:
                    st, det = FAIL, "refusal check raised %s: %s" % (type(ex).__name__, ex)
                for prop in ("P2", "P3", "P4", "P6", "P7", "P9"):
                    results[prop].append((name, st, det))
                continue
            for prop, fn in (("P2", p2_roundtrip), ("P3", p3_idempotence), ("P4", p4_preservation),
                             ("P6", p6_order), ("P7", p7_sections), ("P9", p9_meta)):
                try:
                    st, det = fn(mt, c, pa)
                except Exception as ex:
                    st, det = FAIL, "%s: %s" % (type(ex).__name__, ex)
                results[prop].append((name, st, det))
        ok = [(n, c) for n, c in containers if S.split_state(c) == "legacy" and not S.unsupported_reason(c)]
        pb = F.real_params("B")
        for i, (name, c) in enumerate(ok):
            for prop, fn in (("P8", p8_crash), ("P10", p10_versions)):
                other = ok[(i + 1) % len(ok)][1] if len(ok) > 1 else c
                try:
                    st, det = fn(mt, c, other, pa, pb)
                except Exception as ex:
                    st, det = FAIL, "%s: %s" % (type(ex).__name__, ex)
                results[prop].append((name, st, det))
        if len(ok) >= 2:
            for i, (name, c) in enumerate(ok):
                other = ok[(i + 1) % len(ok)]
                label = "%s <- world of %s" % (name, other[0])
                qa, qb = S.derive_quest(c), S.derive_quest(other[1])
                if qa != qb:       # RFC s2.2: quest must match on join. Verify the refusal; replace itself is not exercised.
                    results["P5"].append((label, *p5_quest_mismatch(mt, c, other[1], pa, pb, qa, qb)))
                    continue
                try:
                    st, det = p5_world_replace(mt, c, other[1], pa, pb)
                except Exception as ex:
                    st, det = FAIL, "%s: %s" % (type(ex).__name__, ex)
                results["P5"].append((label, st, det))
        else:
            results["P5"].append(("real saves", NOT_RUN, "needs at least two real saves"))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    after = {p: _sha(p) for p in save_paths}
    if before != after:
        results["P2"].append(("ORIGINAL SAVES", FAIL, "an original file changed during the run"))
    return results, before == after
