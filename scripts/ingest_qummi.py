#!/usr/bin/env python3
"""
Phase 4b (Imami gap closure, source 2): build commentary_unit records for
Tafsir al-Qummi from the stored eshia per-verse substrate files produced by
fetch_qummi_eshia.py.

Mirrors the Majma units' contract exactly:
  quote_ar  = verbatim substring (first 4000 chars) of the per-verse text file
              raw/sources/tafsir_al_qummi/text/{s}-{a:03d}.txt  (G2-checked)
  citations = deterministic quote matching against stored Tanzil text only
  status    = appended to data/commentary_units.jsonl (dedup by id), never
              touches Sunni or Majma units.

Qummi-specific differences vs ingest_majma:
  - ONLY verses with a real substrate anchor are ingested (emit=True in the
    extraction report). Qummi is an early hadith-based tafsir with genuine
    coverage gaps; verses it does not comment on get NO unit, and the skip
    list is preserved in the extraction report (honest gap, never guessed).
  - per-verse unit flags carry the anchor method (ns/loose/short) so the
    edition-orthography divergence is visible downstream.

Run AFTER ingest_majma.py. Idempotent (replace semantics per work).
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_commentary import load_tanzil_folded, detect_citations, fold  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WORK = "tafsir_al_qummi"
RAW_TEXT = ROOT / "raw" / "sources" / WORK / "text"
REPORT = ROOT / "raw" / "sources" / WORK / "extraction_report.json"

META = {
    "id": WORK,
    "title_ar": "تفسير القمي",
    "author": "Ali ibn Ibrahim al-Qummi (d. 307 AH / 919-920 CE; 329 AH per some biographers)",
    "tradition": "imami",
}
QUOTE_MAX = 4000

METHOD_FLAG = {
    "ns": ("anchor matched ignoring intra-word spacing and inline footnote "
           "markers (Najaf edition orthography; quote verbatim from substrate)"),
    "loose": ("anchor matched with hamza-loose folding (Najaf edition "
              "orthography divergence; quote verbatim from substrate)"),
    "short": ("tiny opener verse anchored by whole-word match (muqatta'ah-"
              "class opener; quote verbatim from substrate)"),
    "short_run": ("multi-word short-run anchor: 11+ folded chars, >=3 verse "
                  "words, single occurrence in the surah substrate; quote "
                  "verbatim from substrate"),
    "merged": ("short/unmatchable ayah; segment merged with neighboring verse "
               "discussion (detection limit); attribution rides on the "
               "edition's own TOC pericope apparatus (deterministic, "
               "string-matching only); quote verbatim from substrate"),
}


def surah_page_keys(s: int, report: dict) -> list:
    sp = report.get("_plan", {}).get(str(s))
    if not sp:
        return []
    return [f"{sp['vol']}:{p}" for p in range(sp["lo"], sp["hi"] + 1)
            if f"{sp['vol']}:{p}" in report["pages"]]


def main():
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    plan = json.loads((ROOT / "raw" / "sources" / WORK / "fetch_plan.json")
                      .read_text(encoding="utf-8"))
    report["_plan"] = plan

    tanzil_fold = load_tanzil_folded(ROOT / "raw" / "sources" / "tanzil-quran-simple.xml")
    tanzil_uth = load_tanzil_folded(ROOT / "raw" / "sources" / "tanzil-quran-uthmani.xml")

    # emitted (anchored) verses only, ordered
    emitted = []
    for s, rep in report["surahs"].items():
        for v in rep["verses"]:
            if v.get("emit"):
                emitted.append(v)
    emitted.sort(key=lambda v: (int(v["ref"].split(":")[0]), int(v["ref"].split(":")[1])))

    existing = [json.loads(l) for l in (DATA_DIR / "commentary_units.jsonl").open(encoding="utf-8")]
    # replace semantics: regenerate ALL units of this work (idempotent)
    existing = [u for u in existing if u.get("work") != WORK]
    have: set = set()
    added = 0
    for info in emitted:
        s, a = info["ref"].split(":")
        s_i = int(s)
        unit_id = f"cu_{WORK}_{s}_{a}"
        if unit_id in have:
            continue
        have.add(unit_id)
        txt_file = RAW_TEXT / f"{s}-{int(a):03d}.txt"
        plain = txt_file.read_text(encoding="utf-8")
        quote = plain[:QUOTE_MAX]
        folded_unit = fold(plain)
        cited = sorted(detect_citations(folded_unit, tanzil_fold, tanzil_uth))
        flags = ["citation_detection: short-ayah (letter-opener) citations undetectable in plain text"]
        m = info.get("method")
        if m and m in METHOD_FLAG:
            flags.append(METHOD_FLAG[m])
        flags.append(
            "substrate may include Najaf edition inline footnote text/markers "
            "(not separable in the eshia HTML)"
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
                "edition": ("Najaf: Maktabat al-Huda, 1387 AH / 1967, ed. Sayyid Tayyib "
                            "al-Musawi al-Jaza'iri; digital transcription served by "
                            "ar.lib.eshia.ir (book 12015)"),
                "extraction": ("TOC-planned page spans (eshia serves the edition's complete "
                               "pericope TOC); td#book-page-content fenced; sticky-menue chrome "
                               "+ page footer removed; anchoring by bracketed quote or longest "
                               "consecutive word-run (nospace fold) — never full-text recall"),
                "license": ("public_domain underlying text (author d. 307/329 AH); transcription "
                            "hosted by ar.lib.eshia.ir - use_with_notice, permission pending, "
                            "removal pledged"),
                "retrieval_url": "https://ar.lib.eshia.ir/12015",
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
    cw = Counter(u["work"] for u in existing if u["tradition"] == "imami")
    print(f"units added: {added}; commentary_units by tradition: {dict(c)} (total {len(existing)})")
    print(f"imami by work: {dict(cw)}")


if __name__ == "__main__":
    main()
