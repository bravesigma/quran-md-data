#!/usr/bin/env python3
"""Locate the Majma' al-Bayan pericope span for surah 71 (an-Nuh) on eshia.

Mirrors scripts/locate_majma_67.py: stride-probe pages, bisect by max_ref,
walk-forward until the NEXT surah head is seen (span end evidence). Prints a
grounded span proposal (vol, lo, hi) for manual SPANS entry — never edits
fetch_majma_eshia.py itself.

Usage: python3 scripts/locate_majma_71.py [start_vol] [start_page]
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "majma", HERE / "fetch_majma_eshia.py")
majma = importlib.util.module_from_spec(spec)
sys.modules["majma"] = majma
spec.loader.exec_module(majma)

tz = majma.tanzil_index()


def heads(v, p):
    r = majma.probe(v, p, tz)
    return r


def main():
    vol = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    page = int(sys.argv[2]) if len(sys.argv) > 2 else 492
    print(f"scanning vol {vol} from page {page} for surah 71 (an-Nuh) head")
    seen_71 = None
    seen_72 = None
    cur = page
    for _ in range(80):
        r = heads(vol, cur)
        shs = {s for (s, _name) in r["surah_heads"]}
        mx = r["max_ref"]
        tag = ""
        if 71 in shs and seen_71 is None:
            seen_71 = cur
            tag += " <-- surah 71 head"
        if 72 in shs and seen_71 is not None:
            seen_72 = cur
            print(f"vol {vol} p{cur}: heads={sorted(shs)} max_ref={mx}{tag}"
                  " <-- surah 72 head (span end evidence)")
            break
        print(f"vol {vol} p{cur}: heads={sorted(shs)} max_ref={mx}{tag}")
        if seen_71 is not None and cur - seen_71 > 12:
            print("walked 12 pages past the 71 head without a 72 head; "
                  "stopping (likely end-of-volume)")
            break
        cur += 1
        time.sleep(majma.SLEEP)
    print(json.dumps({"vol": vol, "first_71_page": seen_71,
                      "first_72_page": seen_72}, ensure_ascii=False))
    if seen_71 is None:
        print("NOT FOUND in scanned range; try vol 11 (start ~page 10)")
        sys.exit(2)


if __name__ == "__main__":
    main()
