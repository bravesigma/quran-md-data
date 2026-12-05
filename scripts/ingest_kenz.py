#!/usr/bin/env python3
"""
Phase 4d (Imami riwayat witness 3): build commentary_unit records for
Tafsir Kenz al-Daqa'iq from the stored eshia per-verse substrate files
produced by fetch_kenz_eshia.py.

Mirrors the Qummi units' contract exactly:
  quote_ar  = verbatim substring (first 4000 chars) of the per-verse text file
              raw/sources/tafsir_kenz_al_daqaiq/text/{s}-{a:03d}.txt (G2-checked)
  citations = deterministic quote matching against stored Tanzil text only
  status    = appended to data/commentary_units.jsonl (replace semantics per
              work), never touches other works' units.

Kenz-specific differences vs ingest_qummi:
  - page keys come from spans.json (head-marker-verified surah spans), not a
    fetch_plan.json
  - twin-text verse pairs (identical folded text, e.g. 2:134/2:141) carry an
    explicit ambiguity flag from the extraction report
  - the 1407 edition's editor footnotes are not separable in the eshia HTML;
    flagged per unit, never presented as the author's words

Run AFTER ingest_qummi.py / ingest_al_mizan.py. Idempotent (replace semantics
per work).
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ingest_commentary import load_tanzil_folded, detect_citations, fold  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WORK = "tafsir_kenz_al_daqaiq"
RAW_TEXT = ROOT / "raw" / "sources" / WORK / "text"
REPORT = ROOT / "raw" / "sources" / WORK / "extraction_report.json"
SPANS = ROOT / "raw" / "sources" / WORK / "spans.json"

META = {
    "id": WORK,
    "title_ar": "تفسير كنز الدقائق و بحر الغرائب",
    "author": "Mirza Muhammad ibn Muhammad Rida al-Mashhadi al-Qummi (d. 1125 AH / 1713 CE)",
    "tradition": "imami",
}
QUOTE_MAX = 4000

METHOD_FLAG = {
    "ns": ("anchor matched ignoring intra-word spacing and inline footnote "
           "markers (1407 edition orthography; quote verbatim from substrate)"),
    "loose": ("anchor matched with hamza-loose folding (1407 edition "
              "orthography divergence; quote verbatim from substrate)"),
    "short": ("tiny opener verse anchored by whole-word match (muqatta'ah-"
              "class opener; quote verbatim from substrate)"),
    "short_run": ("multi-word short-run anchor: 11+ folded chars, >=3 verse "
                  "words, single occurrence in the surah substrate; quote "
                  "verbatim from substrate"),
    "bracket": ("anchor matched inside a quoted verse restatement; quote "
                "verbatim from substrate"),
}

TWIN_FLAG = ("verse text is textually identical to another verse of this "
             "surah (twin pair; anchor matches the shared text; print "
             "discusses the pair together) — quote verbatim from substrate")


def surah_page_keys(s: int, report: dict, spans: dict) -> list:
    keys = []
    for (v1, p1, v2, p2) in spans.get(str(s), []):
        for p in range(int(p1), int(p2) + 1):
            k = f"{v1}:{p}"
            if k in report["pages"]:
                keys.append(k)
    return keys


def main():
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    spans = json.loads(SPANS.read_text(encoding="utf-8"))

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
    existing = [u for u in existing if u.get("work") != WORK]
    have: set = set()
    added = 0
    for info in emitted:
        s, a = info["ref"].split(":")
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
        if info.get("flag"):
            flags.append(info["flag"])
        flags.append(
            "substrate may include 1407 edition editor footnote text/markers "
            "(not separable in the eshia HTML; never presented as the author's words)"
        )
        pages = surah_page_keys(int(s), report, spans)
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
                "edition": ("Qom: Mu'assasat al-Nashr al-Islami tabe Jama'at-e Modarresin, "
                            "1407 AH, ed. Haj Aqa Mojtaba al-Iraqi; digital transcription served "
                            "by ar.lib.eshia.ir (book 12022)"),
                "extraction": ("surah spans located by full linear probe walk + served surah-head "
                               "markers ([سورة الفاتحة] vol1 p23, [سورة البقرة] vol1 p71; editor "
                               "introduction excluded); td#book-page-content fenced; page-grain "
                               "window cuts; anchoring by longest consecutive word-run (nospace "
                               "fold, the print quotes verses with straight quotes) — never "
                               "full-text recall"),
                "license": ("public_domain underlying text (author d. 1125 AH / 1713 CE); "
                            "transcription hosted by ar.lib.eshia.ir - use_with_notice, "
                            "permission pending, removal pledged"),
                "retrieval_url": "https://ar.lib.eshia.ir/12022",
                "retrieval_date": "2026-12-05",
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
