#!/usr/bin/env python3
"""Session-19 diagnostic: bounded probe walk to pin the surah-77 (Al-Mursalat)
span ends for BOTH eshia hosts, reusing each fetcher's own probe() + page
cache. Evidence for wiring SPANS[77]:

  - Majma (eshia 86854): session 18 pinned 77 opens vol 10 p.628 (p.627 =
    divider). Walk forward until the An-Naziat (78) head appears.
  - Al-Mizan (eshia 12016): session 18 pinned the Mursalat head at vol 20
    p.144 (it pins 76's end). Walk forward until the An-Naba (78) head.

Usage: diag_walk_s77.py majma|MIZAN START END
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

ROOT = pathlib.Path(__file__).resolve().parent.parent


def walk(which, start, end):
    if which == "majma":
        import fetch_majma_eshia as M
        tz = M.tanzil_index()
        probe, vol = M.probe, 10
    else:
        import fetch_al_mizan_eshia as A
        tz = A.tanzil_index()
        probe, vol = A.probe, 20
    for p in range(start, end + 1):
        try:
            r = probe(vol, p, tz)
        except Exception as e:
            print(f"p{p}: ERROR {e}")
            continue
        refs = r.get("refs", [])
        mx = r.get("max_ref", [0, 0])
        heads = r.get("surah_heads", [])
        # compressed ref summary: first 6 + last 2
        rs = ",".join(f"{s}:{a}" for s, a in refs[:6])
        if len(refs) > 8:
            rs += "..." + ",".join(f"{s}:{a}" for s, a in refs[-2:])
        print(f"p{p}: bytes={r['bytes']} heads={heads} nrefs={len(refs)} refs=[{rs}] max={mx}")


if __name__ == "__main__":
    which = sys.argv[1].lower()
    walk(which, int(sys.argv[2]), int(sys.argv[3]))
