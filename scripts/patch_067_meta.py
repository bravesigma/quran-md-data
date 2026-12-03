#!/usr/bin/env python3
"""
One-off metadata patch for the sura 67 (al-Mulk) scaffolds created by
ingest_verses.py: the by_key scaffold call did not surface chapter/page
metadata, leaving page=0 and surah_name_en="Surah 67".

Fixes, all grounded (no recall):
  - surah_name_en / surah_name_ar  <- api.quran.com /v4/chapters/67
    (name_simple "Al-Mulk", name_arabic "الملك"), cross-checked against the
    stored Tanzil uthmani substrate (sura index 67 name attr "الملك").
  - page <- api.quran.com /v4/verses/by_key/{vk} field "page_number"
    (the scaffold script read v.get("page") but the API serves "page_number").
Prints a per-verse diff summary and refuses to run if any record is missing.
"""
import json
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
    # 1. chapter metadata from the API, cross-checked against stored Tanzil
    ch = fetch_json("https://api.quran.com/api/v4/chapters/67?language=en")["chapter"]
    name_en = ch["name_simple"]
    name_ar = ch["name_arabic"]
    verses_count = ch["verses_count"]
    tanzil = ET.parse(RAW_DIR / "sources/tanzil-quran-uthmani.xml")
    t67 = [s.attrib for s in tanzil.getroot().iter("sura") if s.attrib["index"] == "67"]
    assert t67 and t67[0]["name"] == name_ar, f"tanzil name mismatch: {t67}"
    print(f"chapter 67: {name_en} / {name_ar} (tanzil cross-check OK), verses={verses_count}")

    changed = 0
    for a in range(1, verses_count + 1):
        p = RAW_DIR / f"067-{a:03d}.json"
        assert p.exists(), f"missing {p} — run ingest_verses.py first"
        rec = json.loads(p.read_text(encoding="utf-8"))
        vk = rec["verse_key"]
        assert vk == f"67:{a}"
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
