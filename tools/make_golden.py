#!/usr/bin/env python3
"""Golden vectors (TASK-004 checkpoint 2).

  python3 tools/make_golden.py                 write synthetic vectors to tools/golden/
  python3 tools/make_golden.py --check         fail if tools/golden/ differs from a fresh build
  python3 tools/make_golden.py --real DIR --out OUT
        sanitize the real legacy saves in DIR (read-only; copies are never made inside the repo),
        leak-check them, and write REAL-DERIVED vectors into OUT (outside the repo). Nothing is
        committed automatically: the owner must review OUT first (D-036).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ootsplit import golden as G  # noqa: E402
from ootsplit import sanitize as Z  # noqa: E402
from ootsplit.masks import MaskTable  # noqa: E402


def write_dir(files, d):
    os.makedirs(d, exist_ok=True)
    for name in os.listdir(d):
        if name.endswith(".json") and name not in files and not os.path.isdir(os.path.join(d, name)):
            os.remove(os.path.join(d, name))
    for name, data in files.items():
        with open(os.path.join(d, name), "wb") as f:
            f.write(data)


def check(files, d):
    problems = []
    have = {n for n in os.listdir(d)} if os.path.isdir(d) else set()
    have = {n for n in have if n.endswith(".json") or n == "README.md"} - {"README.md"}
    for n in sorted(set(files) - have):
        problems.append("missing " + n)
    for n in sorted(have - set(files)):
        problems.append("stray " + n)
    for n, b in files.items():
        p = os.path.join(d, n)
        if os.path.exists(p):
            with open(p, "rb") as f:
                if f.read() != b:
                    problems.append("stale " + n)
    return problems


def real_vectors(saves_dir, out_dir, mt):
    names = sorted(n for n in os.listdir(saves_dir) if n.lower().endswith((".sav", ".json")))
    vectors, files, report = [], {}, []
    for i, n in enumerate(names, 1):
        with open(os.path.join(saves_dir, n), "rb") as f:
            raw = f.read()
        original = json.loads(raw.decode("utf-8"))
        san = Z.sanitize(original)
        problems = Z.leaks(original, san)
        if problems:
            raise SystemExit("LEAK in %s: %s" % (n, "; ".join(problems)))
        vid = "real-%s" % chr(ord("a") + i - 1)
        meta, lb, sb = G.real_derived(san, vid, mt, 100 + i)
        files[vid + ".legacy.json"], files[vid + ".split.json"] = lb, sb
        vectors.append(meta)
        report.append((n, vid, len(lb), len(sb)))
    os.makedirs(out_dir, exist_ok=True)
    for n, b in files.items():
        with open(os.path.join(out_dir, n), "wb") as f:
            f.write(b)
    with open(os.path.join(out_dir, "real_manifest_fragment.json"), "w", encoding="utf-8") as f:
        json.dump(vectors, f, sort_keys=True, indent=1)
    return report


def main(argv):
    mt = MaskTable.load()
    if "--real" in argv:
        saves = argv[argv.index("--real") + 1]
        out = argv[argv.index("--out") + 1]
        rep = real_vectors(saves, out, mt)
        for r in rep:
            print("%s -> %s  legacy %d B, split %d B" % r)
        print("wrote sanitized real-derived vectors to %s (NOT committed; owner review required)" % out)
        return 0
    files = G.build_all(mt)
    if "--check" in argv:
        problems = check(files, G.GOLDEN_DIR)
        if problems:
            print("golden vectors out of date: " + "; ".join(problems[:8]))
            return 1
        print("golden vectors up to date (%d files)" % len(files))
        return 0
    write_dir(files, G.GOLDEN_DIR)
    print("wrote %d files to %s" % (len(files), G.GOLDEN_DIR))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
