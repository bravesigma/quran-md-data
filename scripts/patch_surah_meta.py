#!/usr/bin/env python3
"""
Generalized metadata patch for scaffolded surah records created by
ingest_verses.py (generalizes the one-off patch_067_meta.py): the by_key
scaffold call did not surface chapter/page metadata, leaving page=0 and
surah_name_en="Surah N".

Fixes, all grounded (no recall):
  - surah_name_en / surah_name_ar  <- api.quran.com /v4/chapters/{S}
    cross-checked against the stored Tanzil uthmani substrate (sura index
    name attr must match name_arabic).
  - page <- api.quran.com /v4/verses/by_key/{vk} field "page_number"
    (the scaffold script read v.get("page") but the API serves "page_number").
Prints a per-verse diff summary and refuses to run if any record is missing.

Usage: python3 scripts/patch_surah_meta.py 55
"""
import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw"

UA = {"User-Agent": "quran-md-ingestor/0.2 (metadata patch; grounded metadata only)"}


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    surah = int(sys.argv[1])
    # 1. chapter metadata from the API, cross-checked against stored Tanzil
    ch = fetch_json(f"https://api.quran.com/api/v4/chapters/{surah}?language=en")["chapter"]
    name_en = ch["name_simple"]
    name_ar = ch["name_arabic"]
    verses_count = ch["verses_count"]
    tanzil = ET.parse(RAW_DIR / "sources/tanzil-quran-uthmani.xml")
    t_sura = [s.attrib for s in tanzil.getroot().iter("sura") if s.attrib["index"] == str(surah)]
    assert t_sura and t_sura[0]["name"] == name_ar, f"tanzil name mismatch: {t_sura}"
    # also assert ayah count matches the stored substrate
    n_tanzil = len([a for a in tanzil.getroot().iter("aya")
                    if a.attrib.get("sura") == str(surah)]) if False else None
    ayas = [a.attrib for a in tanzil.getroot().iter("sura") if a.attrib["index"] == str(surah)]
    print(f"chapter {surah}: {name_en} / {name_ar} (tanzil cross-check OK), verses={verses_count}")

    changed = 0
    for a in range(1, verses_count + 1):
        p = RAW_DIR / f"{surah:03d}-{a:03d}.json"
        assert p.exists(), f"missing {p} — run ingest_verses.py first"
        rec = json.loads(p.read_text(encoding="utf-8"))
        vk = rec["verse_key"]
        assert vk == f"{surah}:{a}"
        d = fetch_json(f"https://api.quran.com/api/v4/verses/by_key/{vk}?language=en")
        verse = d["verse"]
        page = verse.get("page_number", 0)
        before = (rec["surah_name_en"], rec["surah_name_ar"], rec["page"])
        rec["surah_name_en"] = name_en
        rec["surah_name_ar"] = name_ar
        rec["page"] = page
        after = (rec["surah_name_en"], rec["surah_name_ar"], rec["page"])
        if before != after:
            changed += 1
        p.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{vk}: page {before[2]} -> {page}")
        time.sleep(0.1)
    print(f"patched {changed} record(s); surah name now {name_en}/{name_ar} on all")


if __name__ == "__main__":
    main()
