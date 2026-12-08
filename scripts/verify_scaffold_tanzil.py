#!/usr/bin/env python3
"""Fold-verify scaffolded verse records against the sha256-anchored Tanzil
uthmani substrate (the surah-3 onboarding gate, generalized to any surah).

For every raw/<S>-<A>.json record of the given surah: fold(record.arabic_text)
must equal fold(Tanzil uthmani text for that ayah). Zero mismatches required
before any downstream rebuild runs. Exits non-zero on any mismatch.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locate_folded import fold_with_map  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TANZIL = ROOT / "raw" / "sources" / "tanzil-quran-uthmani.xml"


def tanzil_surah(s: int):
    root = ET.parse(TANZIL).getroot()
    for sura in root.iter("sura"):
        if int(sura.get("index")) == s:
            return {int(a.get("index")): a.get("text") for a in sura.iter("aya")}
    raise SystemExit(f"surah {s} not found in Tanzil substrate")


def main():
    s = int(sys.argv[1])
    want = tanzil_surah(s)
    raws = sorted((ROOT / "raw").glob(f"{s:03d}-*.json"))
    if len(raws) != len(want):
        print(f"WARNING: {len(raws)} raw records vs {len(want)} Tanzil ayahs")
    ok = bad = missing = 0
    for a, ttext in sorted(want.items()):
        p = ROOT / "raw" / f"{s:03d}-{a:03d}.json"
        if not p.exists():
            missing += 1
            print(f"{s}:{a}: MISSING raw record")
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        got = fold_with_map(rec.get("arabic_text", ""))[0]
        exp = fold_with_map(ttext or "")[0]
        if got == exp:
            ok += 1
        else:
            bad += 1
            print(f"{s}:{a}: FOLD MISMATCH")
            print(f"  quran.com: {got[:90]}")
            print(f"  tanzil   : {exp[:90]}")
    print(f"RESULT surah {s}: {ok} OK, {bad} mismatch, {missing} missing "
          f"(of {len(want)} Tanzil ayahs)")
    sys.exit(1 if (bad or missing) else 0)


if __name__ == "__main__":
    main()
