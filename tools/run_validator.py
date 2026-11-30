#!/usr/bin/env python3
"""Run the RFC-001 P1-P10 validator. See tools/README.md.

  python3 tools/run_validator.py                 # synthetic fixtures only
  python3 tools/run_validator.py --saves DIR     # also real vanilla saves (copies are used)
  python3 tools/run_validator.py --json out.json
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ootsplit.masks import MaskTable          # noqa: E402
from ootsplit import validator as V           # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--saves", help="directory containing real vanilla save copies (read only; never modified)")
    ap.add_argument("--json", help="write the full result table as JSON to this path")
    args = ap.parse_args(argv)

    mt = MaskTable.load()
    rows = []   # (scope, prop, subject, status, detail)
    for prop, lst in V.run_synthetic(mt).items():
        for subj, st, det in lst:
            rows.append(("synthetic", prop, subj, st, det))
    for name, (st, det) in V.extra_checks(mt):
        rows.append(("synthetic", "P1+", name, st, det))

    unchanged = None
    if args.saves:
        files = sorted(glob.glob(os.path.join(args.saves, "*.sav")) + glob.glob(os.path.join(args.saves, "*.json")))
        if not files:
            rows.append(("real", "ALL", args.saves, V.NOT_RUN, "no *.sav / *.json files found"))
        else:
            real, unchanged = V.run_real(mt, files)
            for prop, lst in real.items():
                for subj, st, det in lst:
                    rows.append(("real", prop, subj, st, det))
    for prop in V.PROPS:
        if not any(r[0] == "real" and r[1] == prop for r in rows):
            rows.append(("real", prop, "real saves", V.NOT_RUN, "no real saves supplied" if not args.saves else "not run"))

    for scope in ("synthetic", "real"):
        print("\n== %s ==" % scope.upper() + ("  (synthetic fixtures do NOT count as real-save P2/P8 evidence)" if scope == "synthetic" else ""))
        for prop in list(V.PROPS) + ["P1+", "ALL"]:
            for r in [x for x in rows if x[0] == scope and x[1] == prop]:
                print("%-4s %-8s %-34s %s" % (r[1], r[3], r[2][:34], r[4][:110]))
    if unchanged is not None:
        print("\noriginal save files unchanged: %s" % unchanged)
    fails = [r for r in rows if r[3] == V.FAIL]
    notrun = [r for r in rows if r[3] == V.NOT_RUN]
    print("\nPASS %d  FAIL %d  NOT RUN %d" % (sum(1 for r in rows if r[3] == V.PASS), len(fails), len(notrun)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump([dict(zip(("scope", "property", "subject", "status", "detail"), r)) for r in rows], f, indent=1)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
