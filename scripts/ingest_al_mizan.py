#!/usr/bin/env python3
"""
Phase 4c (Imami gap closure, source 3): build commentary_unit records for
Al-Mizan fi Tafsir al-Qur'an (Allamah Tabataba'i, d. 15 Nov 1981) from the
stored eshia per-verse substrate files produced by fetch_al_mizan_eshia.py.

Mirrors the Majma units' contract exactly:
  quote_ar  = verbatim substring (first 4000 chars) of the per-verse text file
              raw/sources/tafsir_al_mizan/text/{s}-{a:03d}.txt  (G2-checked)
  citations = deterministic quote matching against stored Tanzil text only
  status    = appended to data/commentary_units.jsonl (dedup by id), never
              touches Sunni, Majma, or Qummi units.

Al-Mizan-specific:
  - verses whose ayah text could not be anchored (short/grouped ayahs in the
    Ismailian print's trailing-(N) marker style) still get the merged
    neighboring segment with the extraction flag carried into
    attribution_flags - the quote stays verbatim from the substrate.
  - per-verse unit flags record the anchor situation, the uncorrected
    transcription (نسخة غير مصححة) and the grouped-ayah structure.

Run AFTER fetch_al_mizan_eshia.py. Idempotent (replace semantics per work).
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_commentary import load_tanzil_folded, detect_citations, fold  # noqa: E402
from fetch_al_mizan_eshia import SPANS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WORK = "tafsir_al_mizan"
RAW_TEXT = ROOT / "raw" / "sources" / WORK / "text"
REPORT = ROOT / "raw" / "sources" / WORK / "extraction_report.json"

META = {
    "id": WORK,
    "title_ar": "الميزان في تفسير القرآن",
    "author": "Allamah Sayyid Muhammad Husayn Tabataba'i (d. 15 November 1981, Qom)",
    "tradition": "imami",
}
QUOTE_MAX = 4000
RETRIEVAL_DATE = "2026-12-05"


def surah_page_keys(s: int, report: dict) -> list:
    keys = []
    for (v, lo, hi) in SPANS[s]:
        for p in range(lo, hi + 1):
            k = f"{v}:{p}"
            if k in report["pages"]:
                keys.append(k)
    return keys


def main():
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    tanzil_fold = load_tanzil_folded(ROOT / "raw" / "sources" / "tanzil-quran-simple.xml")
    tanzil_uth = load_tanzil_folded(ROOT / "raw" / "sources" / "tanzil-quran-uthmani.xml")

    by_ref = {}
    for s, rep in report["surahs"].items():
        for v in rep["verses"]:
            by_ref[v["ref"]] = v

    existing = [json.loads(l) for l in (DATA_DIR / "commentary_units.jsonl").open(encoding="utf-8")]
    existing = [u for u in existing if u.get("work") != WORK]
    have: set = set()
    added = 0
    for ref in sorted(by_ref, key=lambda r: (int(r.split(":")[0]), int(r.split(":")[1]))):
        info = by_ref[ref]
        if info.get("skipped"):
            continue
        s, a = ref.split(":")
        s_i = int(s)
        unit_id = f"cu_{WORK}_{s}_{a}"
        if unit_id in have:
            continue
        txt_file = RAW_TEXT / f"{s_i}-{int(a):03d}.txt"
        plain = txt_file.read_text(encoding="utf-8")
        quote = plain[:QUOTE_MAX]
        folded_unit = fold(plain)
        cited = sorted(detect_citations(folded_unit, tanzil_fold, tanzil_uth))
        flags = ["citation_detection: short-ayah (letter-opener) citations undetectable in plain text"]
        if info.get("flag"):
            flags.append(info["flag"])
        if info.get("locus_level") == "nospace":
            flags.append(
                "merged locus + containment proven under the whitespace-free fold: the "
                "uncorrected transcription splits words with spacing divergence, so the "
                "spaced matcher missed the ayah; the ayah text is verbatim in the "
                "substrate and the stored quote is the raw substring (G2-checked)"
            )
        flags.append(
            "Ismailian print transcription is marked نسخة غير مصححة (uncorrected) by the eshia "
            "شناسنامه; ayah quotes in this print use trailing (N) number markers and group blocks, "
            "so tafsil sections may discuss several consecutive ayahs under one quote"
        )
        pages = surah_page_keys(s_i, report)
        vols = sorted({v for (v, _lo, _hi) in SPANS[s_i]})
        unit = {
            "id": unit_id,
            "work": WORK,
            "work_title_ar": META["title_ar"],
            "author": META["author"],
            "tradition": META["tradition"],
            "span": {"start": f"{s}:{a}", "end": f"{s}:{a}"},
            "span_roles": {f"{s}:{a}": "primary"},
            "section_type": "general_exegesis",
            "quote_ar": quote,
            "quote_location": {
                "volume": f"{'/'.join(str(v) for v in vols)} (Isma'iliyan print via ar.lib.eshia.ir book 12016)",
                "page": "; ".join(pages),
                "char_start": 0,
                "char_end": min(QUOTE_MAX, len(plain)),
                "source_id": f"raw/sources/{WORK}/text/{txt_file.name}",
                "source_sha256": sha256(txt_file.read_bytes()).hexdigest(),
            },
            "attribution_flags": flags,
            "ayah_citations": cited,
            "provenance": {
                "work": META["title_ar"],
                "author": META["author"],
                "edition": "الميزان في تفسير القرآن، منشورات اسماعيليان; digital transcription served by ar.lib.eshia.ir (book 12016), نسخة غير مصححة",
                "extraction": "v2: eshia td#book-page-content fenced; sticky-menue tool chrome + page footer removed; paren-(N) ayah markers handled by the anchor matcher; inline edition apparatus kept (flagged)",
                "license": (
                    "Arabic original public domain in the United States (Iranian origin; Iran is not "
                    "a Berne/UCC/WTO member; no URAA restoration - U.S. Circ. 38a); protected in Iran "
                    "until ~2031 (reformed Art. 12, life+50, 22 Aug 2010) - jurisdiction-limited PD, "
                    "full analysis in sources/manifest.json; hosted by ar.lib.eshia.ir - use_with_notice, "
                    "permission pending, removal pledged"
                ),
                "retrieval_url": "https://ar.lib.eshia.ir/12016",
                "retrieval_date": RETRIEVAL_DATE,
                "source_sha256": sha256(REPORT.read_bytes()).hexdigest(),
                "raw_response_file": f"raw/sources/{WORK}/extraction_report.json",
            },
        }
        existing.append(unit)
        added += 1
    with (DATA_DIR / "commentary_units.jsonl").open("w", encoding="utf-8") as f:
        for u in existing:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    from collections import Counter
    c = Counter(u["tradition"] for u in existing)
    print(f"units added: {added}; commentary_units by tradition: {dict(c)} (total {len(existing)})")


if __name__ == "__main__":
    main()
