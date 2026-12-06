#!/usr/bin/env python3
"""
make_coverage_summary.py — build data/coverage_summary.json from raw/ verse
records + data/commentary_units.jsonl + extraction reports.

Deterministic (pure file reads, no network). Purpose: machine-readable honest
coverage disclosure — which verses are ingested, which sources carry a unit
for which verse, and which verses have NO unit from a source that was fetched
for their surah (honest gaps, never guessed).

Schema:
{
  "generated_on": "YYYY-MM-DD",
  "verse_count": N,
  "surahs": {
    "55": {
      "name_en": "Ar-Rahman", "name_ar": "الرحمن",
      "ayahs": [1..78],
      "mushaf_pages": [531..534],
      "units_per_work": {"tafsir_tabari": 75, ...},
      "verses_without_unit": {"tafsir_tabari": [36, 51, 53], "tafsir_al_qummi": [...]},
      "known_upstream_gaps": ["tafsir_tabari 55:36/51/53: by_ayah index 404s upstream"]
    },
    ...
  }
}
"""
import json
import time
import collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
UNITS = ROOT / "data/commentary_units.jsonl"

WORKS = ["tafsir_tabari", "tafsir_ibn_kathir_ar", "tafsir_qurtubi",
         "tafsir_majma_albayan", "tafsir_al_qummi", "tafsir_al_mizan",
         "tafsir_kenz_al_daqaiq",
         "tafsir_al_ayyashi"]

UPSTREAM_GAPS = {
    "55": ["tafsir_tabari 55:36, 55:51, 55:53: unavailable upstream "
           "(api.quran.com by_ayah index 404s for these keys; recorded, never worked around)"],
}


def main():
    verses = collections.defaultdict(list)
    names = {}
    pages = collections.defaultdict(set)
    for jf in sorted(RAW.glob("*.json")):
        d = json.loads(jf.read_text(encoding="utf-8"))
        s = str(d["surah_number"])
        verses[s].append(d["ayah_number"])
        names[s] = (d.get("surah_name_en", ""), d.get("surah_name_ar", ""))
        pages[s].add(d.get("page", 0))

    unit_works = collections.defaultdict(lambda: collections.defaultdict(set))
    for line in UNITS.open(encoding="utf-8"):
        u = json.loads(line)
        vk = u["span"]["start"]
        s, a = vk.split(":")
        unit_works[s][u["work"]].add(int(a))

    out = {"generated_on": time.strftime("%Y-%m-%d"), "verse_count": 0, "surahs": {}}
    for s in sorted(verses, key=int):
        ayahs = sorted(verses[s])
        name_en, name_ar = names.get(s, ("", ""))
        per_work = {}
        without = {}
        for w in WORKS:
            have = sorted(unit_works[s].get(w, set()))
            per_work[w] = len(have)
            missing = sorted(set(ayahs) - set(have))
            if missing:
                without[w] = missing
        out["surahs"][s] = {
            "name_en": name_en, "name_ar": name_ar,
            "ayahs": ayahs,
            "mushaf_pages": sorted(pages[s]),
            "units_per_work": per_work,
            "verses_without_unit": without,
        }
        if s in UPSTREAM_GAPS:
            out["surahs"][s]["known_upstream_gaps"] = UPSTREAM_GAPS[s]
        out["verse_count"] += len(ayahs)

    dst = ROOT / "data/coverage_summary.json"
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                   encoding="utf-8")
    print(f"coverage_summary.json: {out['verse_count']} verses, "
          f"{len(out['surahs'])} surahs; honest gaps recorded per source")


if __name__ == "__main__":
    main()
