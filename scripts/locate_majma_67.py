#!/usr/bin/env python3
"""
One-off span locator for Majma' al-Bayan, sura 67 (al-Mulk), Dar al-Ma'rifah
edition on ar.lib.eshia.ir (v2 — bisect by max_ref).

The edition's pericope-numbered pages rarely carry the "(N) سورة NAME" header
this script greps for, so a header stride-scan misses. The verse-ref brackets
from the v1 scan are reliable though:
  vol 10 p450 -> max_ref (64,10)   (before al-Mulk)
  vol 10 p490 -> max_ref (67,15)   (inside al-Mulk)
  vol 10 p530 -> max_ref (70,4)    (after al-Mulk)
This driver bisects [450,490] for the first page whose max_ref enters surah 67
(page quoting 67:1..n), then walks forward while refs stay <= (67,30) to find
the last al-Mulk page. Same grounding class as the fetcher: page text +
Tanzil string matching, no recall. Prints the SPANS entry to add.
"""
import time
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fm", HERE / "fetch_majma_eshia.py")
fm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fm)

SURAH = 67
V = 10
LO_BRACKET, HI_BRACKET = 450, 490  # v1 evidence: max_ref below / above (67,1)


def ref_key(ref):
    if isinstance(ref, tuple):
        return (int(ref[0]), int(ref[1]))
    s, a = str(ref).split(":")
    return (int(s), int(a))


def main():
    tz = fm.tanzil_index()
    target = (SURAH, 1)
    lo, hi = LO_BRACKET, HI_BRACKET
    first = None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        r = fm.probe(V, mid, tz)
        mr = r["max_ref"]
        time.sleep(fm.SLEEP)
        print(f"bisect p{mid}: max_ref {mr}")
        if mr is None or ref_key(mr) < target:
            lo = mid
        else:
            hi = mid
            first = mid
    print(f"first al-Mulk page (by refs): vol {V} p{hi}")
    # walk forward while the page still quotes surah-67 (or unref'd) content
    last = hi
    p = hi
    while p < hi + 60:
        r = fm.probe(V, p, tz)
        mr = r["max_ref"]
        time.sleep(fm.SLEEP)
        print(f"walk p{p}: max_ref {mr}")
        if mr is None:
            # no refs on page (footnote/gloss page): keep it if inside the span
            p += 1
            continue
        if ref_key(mr)[0] > SURAH:
            break
        last = p
        if ref_key(mr) >= (SURAH, 30):
            # could still be the tail page; peek next before stopping
            p += 1
            continue
        p += 1
    print(f"SPAN for surah {SURAH}: ({V}, {hi}, {last})")
    print("add to fetch_majma_eshia.py SPANS:  %d: [(%d, %d, %d)]," % (SURAH, V, hi, last))


if __name__ == "__main__":
    main()
