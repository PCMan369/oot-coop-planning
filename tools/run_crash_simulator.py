#!/usr/bin/env python3
"""Run the RFC-004 §10/§13 host-only deterministic crash-state matrix."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crashsim import run_matrix  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", help="write detailed actor/trace reports to this path")
    parser.add_argument("--quiet", action="store_true", help="print only totals and failures")
    args = parser.parse_args(argv)
    results = run_matrix()
    if not args.quiet:
        for result in results:
            print("%-4s %-4s %s" % ("PASS" if result.passed else "FAIL", result.case_id, result.description))
            if not result.passed:
                print("     " + result.error)
                print("     state=" + json.dumps(result.report.get("state", {}), sort_keys=True))
                print("     trace=" + " | ".join(result.report.get("trace", [])))
    failed = [r for r in results if not r.passed]
    print("\nSIMULATOR: %d cases, %d PASS, %d FAIL" %
          (len(results), len(results) - len(failed), len(failed)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump([{"case_id": r.case_id, "description": r.description,
                        "status": "PASS" if r.passed else "FAIL", "error": r.error,
                        **r.report} for r in results], f, indent=2, sort_keys=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
