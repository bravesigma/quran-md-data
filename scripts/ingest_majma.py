#!/usr/bin/env python3
"""
Phase 4 (Imami gap closure): build commentary_unit records for Majma' al-Bayan
from the stored eshia per-verse substrate files produced by fetch_majma_eshia.py.

Mirrors the Sunni units' contract exactly:
  quote_ar  = verbatim substring (first 4000 chars) of the per-verse text file
              raw/sources/tafsir_majma_albayan/text/{s}-{a:03d}.txt  (G2-checked)
  citations = deterministic quote matching against stored Tanzil text only
  status    = appended to data/commentary_units.jsonl (dedup by id), never
              replaces the Sunni units.

Run AFTER ingest_commentary.py. Idempotent.
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_commentary import load_tanzil_folded, detect_citations, fold  # noqa: E402
from fetch_majma_eshia import SPANS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WORK = "tafsir_majma_albayan"
RAW_TEXT = ROOT / "raw" / "sources" / WORK / "text"
REPORT = ROOT / "raw" / "sources" / WORK / "extraction_report.json"

META = {
    "id": WORK,
    "title_ar": "مجمع البيان في تفسير القرآن",
    "author": "al-Fadl ibn al-Hasan al-Tabrisi (d. 548 AH)",
    "tradition": "imami",
}
QUOTE_MAX = 4000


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
    # replace semantics: regenerate ALL units of this work from the current
    # substrate (idempotent re-ingest after extraction changes)
    existing = [u for u in existing if u.get("work") != WORK]
    have: set = set()
    added = 0
    for ref in sorted(by_ref, key=lambda r: (int(r.split(":")[0]), int(r.split(":")[1]))):
        info = by_ref[ref]
        s, a = ref.split(":")
        s_i = int(s)
        unit_id = f"cu_{WORK}_{s}_{a}"
        if unit_id in have:
            continue
        txt_file = RAW_TEXT / f"{s}-{int(a):03d}.txt"
        plain = txt_file.read_text(encoding="utf-8")
        quote = plain[:QUOTE_MAX]
        folded_unit = fold(plain)
        cited = sorted(detect_citations(folded_unit, tanzil_fold, tanzil_uth))
        flags = ["citation_detection: short-ayah (letter-opener) citations undetectable in plain text"]
        if info.get("flag"):
            flags.append(info["flag"])
        flags.append(
            "substrate may include Dar al-Ma'rifa edition footnote text (not separable in the eshia HTML)"
        )
        pages = surah_page_keys(s_i, report)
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
                "volume": "", "page": "; ".join(pages),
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
                "edition": "Dar al-Ma'rifa, Beirut; digital transcription served by ar.lib.eshia.ir (book 86854)",
                "extraction": "v2: eshia td#book-page-content fenced; sticky-menue tool chrome + page footer removed; inline Dar al-Ma'rifa footnotes kept (flagged)",
                "license": "public_domain underlying text (author d. 548 AH); transcription hosted by ar.lib.eshia.ir - use_with_notice, permission pending, removal pledged",
                "retrieval_url": "https://ar.lib.eshia.ir/86854",
                "retrieval_date": "2026-11-27",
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
