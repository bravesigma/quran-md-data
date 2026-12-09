#!/usr/bin/env python3
"""Session-20 diagnostic: bounded probe walk to pin the surah-78 (An-Naba)
span ends for ALL THREE eshia hosts, reusing each fetcher's own probe() +
page cache. Evidence for wiring SPANS[78]:

  - Majma (eshia 86854): session 19 saw the An-Naba head at vol 10 p.637
    ('النبإ مكية و آياتها أربعون' = 40 ayat, matching Tanzil) with a 78:40
    ref. Walk forward until the An-Nazi'at (79) head appears.
  - Al-Mizan (eshia 12016): session 19 saw first 78:1 refs at vol 20 p.158
    (p.157 = last 77-only page). Walk forward until the An-Nazi'at (79) head.
  - Qummi (eshia 12015): session 19 TOC-pinned 78 opening at vol 2 p.401
    (TOC lists both Mursalat pericopes on p.400). Walk forward until the
    An-Nazi'at (79) pericope opens.

Usage: diag_walk_s78.py majma|MIZAN|qummi START END
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))


def walk(which, start, end):
    if which == "majma":
        import fetch_majma_eshia as M
        tz = M.tanzil_index()
        probe, vol = M.probe, 10
    elif which == "qummi":
        import fetch_qummi_eshia as Q
        tz = Q.tanzil_index()
        probe, vol = Q.probe, 2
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
        rs = ",".join(f"{s}:{a}" for s, a in refs[:6])
        if len(refs) > 8:
            rs += "..." + ",".join(f"{s}:{a}" for s, a in refs[-2:])
        print(f"p{p}: bytes={r['bytes']} heads={heads} nrefs={len(refs)} refs=[{rs}] max={mx}")


if __name__ == "__main__":
    which = sys.argv[1].lower()
    walk(which, int(sys.argv[2]), int(sys.argv[3]))
