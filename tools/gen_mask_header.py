#!/usr/bin/env python3
"""Generate (or --check) tools/generated/ootsplit_mask_table_v1.h from the mask-table JSON."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ootsplit import maskheader  # noqa: E402

OUT = os.path.join(HERE, "generated", "ootsplit_mask_table_v1.h")


def main(argv):
    text = maskheader.generate()
    if "--check" in argv:
        try:
            with open(OUT, "r", encoding="utf-8", newline="") as f:
                cur = f.read()
        except OSError:
            print("MISSING: %s" % OUT)
            return 1
        if cur != text:
            print("STALE: %s differs from the mask-table JSON; run tools/gen_mask_header.py" % OUT)
            return 1
        print("up to date: %s" % OUT)
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("wrote %s (%d bytes)" % (OUT, len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
