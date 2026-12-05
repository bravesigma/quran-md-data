#!/usr/bin/env python3
"""
Register the acquired state of tafsir_kenz_al_daqaiq in sources/manifest.json
(new source entry) and append the audit addendum + permission-request draft.

Idempotent: markers prevent duplicate appends; manifest replacement is
in-place by source id.
"""
import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "sources" / "manifest.json"
AUDIT = ROOT / "docs" / "LICENSE_AUDIT.md"
REQ = ROOT / "docs" / "PERMISSION_REQUESTS.md"
REPORT = ROOT / "raw" / "sources" / "tafsir_kenz_al_daqaiq" / "extraction_report.json"

AUDIT_MARK = "<!-- kenz-addendum-2026-12-05 -->"
REQ_MARK = "<!-- kenz-permission-2026-12-05 -->"

ENTRY = {
    "id": "tafsir_kenz_al_daqaiq",
    "category": "tafsir",
    "traditions": ["imami"],
    "title_ar": "تفسير كنز الدقائق و بحر الغرائب",
    "title_en": "Tafsir Kenz al-Daqa'iq wa-Bahr al-Ghara'ib",
    "author": "Mirza Muhammad ibn Muhammad Rida al-Mashhadi al-Qummi (d. 1125 AH)",
    "author_death": "1125 AH / 1713 CE",
    "work_class": "classical",
    "license": {
        "value": "public_domain_underlying_text_transcription_hosted",
        "verified": "legal_analysis",
        "evidence_urls": [
            "https://ar.lib.eshia.ir/12022",
            "https://noorlib.ir/book/info/1912",
            "https://fa.wikishia.net/view/تفسیر_کنز_الدقائق_و_بحر_الغرائب_(کتاب)",
        ],
        "summary": (
            "Underlying classical text is public domain by duration everywhere (author d. 1125 AH / "
            "1713 CE — nearly three centuries old). Digital transcription acquired from "
            "ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah, book 12022: Qom, Mu'assasat al-Nashr "
            "al-Islami tabe Jama'at-e Modarresin, 1407 AH print, ed. Haj Aqa Mojtaba al-Iraqi), a "
            "free-access Islamic digital library already classified use_with_notice for the two works "
            "previously acquired from it (Majma' al-Bayan, Tafsir al-Qummi). Pages inspected "
            "2026-12-05 show NO terms forbidding scholarly extraction, but no explicit license is "
            "granted either, so the modern digital transcription is taken as use_with_notice with "
            "attribution, a permission request (docs/PERMISSION_REQUESTS.md) and a removal pledge. "
            "The host's AI-assist features (auto-i'rab, translation widgets) were NOT used; only the "
            "page text itself was stored. The edition's editor footnotes are not quoted as the "
            "author's words (attribution_flags on every unit)."
        ),
    },
    "redistribution": {
        "huggingface": "allowed_with_attribution",
        "basis": (
            "Public-domain classical Arabic text (author d. 1125 AH) as transcribed on "
            "ar.lib.eshia.ir; host credited in every unit's provenance and in DATASET_CARD; removal "
            "on rights-holder request."
        ),
    },
    "access": {
        "method": "programmatic_page_fetch",
        "urls": [
            "https://ar.lib.eshia.ir/12022/1/23",
            "https://ar.lib.eshia.ir/12022/1/71",
            "https://ar.lib.eshia.ir/12022/1/130",
            "https://ar.lib.eshia.ir/12022/1/700",
        ],
        "terms_verified": False,
        "rate_or_key": "0.65 s per page, UA quran-md-research/0.1, no key required",
        "notes": (
            "The 1407 AH print on eshia spans 2 volumes (vol 1: 701 pages = Fatiha + Baqarah; vol 2: "
            "703 pages = Ali-Imran + An-Nisa) — early volumes of a multi-volume print; only surahs "
            "1-4 of the whole Quran are hosted. eshia serves NO out-of-range TOC for this book (unlike "
            "book 12015), so surah spans were located by a full linear probe walk over all 1,404 pages "
            "(raw/sources/tafsir_kenz_al_daqaiq/coverage_walk.json) plus surah-head-marker checks "
            "('[سورة الفاتحة]' on vol1 p23, '[سورة البقرة]' on vol1 p71, 'سورة آل عمران' on vol2 p8; the "
            "edition's editor introduction occupies vol1 pp.1-22 and is excluded). Pages stored per "
            "page with sha256 (extraction_report.json). Substrate normalization: bidi/ZWNJ control "
            "chars removed, whitespace collapsed; diacritics kept verbatim. Anchoring: longest "
            "consecutive word-run under a nospace fold (the print quotes verses with straight double "
            "quotes, not «»); windows are page-grain cut (anchor page end caps the window) with a "
            "progressive min-window fallback; twin-text verses (identical folded text, e.g. "
            "2:134/2:141) carry an explicit ambiguity flag. Verses with no anchor are NOT ingested "
            "(honest gap). Source identified via the Quran Noor portal (quran.inoor.ir), whose "
            "verse-commentary entries carry noorlib.ir book/page anchors for this work; the same work "
            "was located on the already-classified eshia host."
        ),
    },
    "format": ("Qom: Mu'assasat al-Nashr al-Islami, 1407 AH (digital transcription on eshia), 2 vols "
               "(Fatiha-Baqarah / Ali-Imran-An-Nisa); per-page HTML files + per-surah/per-verse text "
               "substrates"),
    "provenance_plan": {
        "recorded_fields": [
            "source_id", "edition", "volume", "page", "sha256", "char_offsets", "retrieval_url",
            "retrieval_date",
        ],
        "retrieval_url": "https://ar.lib.eshia.ir/12022",
        "retrieval_date": "2026-12-05",
        "sha256": None,
    },
    "planned_use": [
        "second hadith-based (riwayat-class) Imami tafsir beside Tafsir al-Qummi — the tradition's "
        "riwayat layer gains a 12th-century-AH compiler witness",
        "compare_traditions plugin output",
        "exegetical xref edges with citing_mufassir=tafsir_kenz_al_daqaiq",
    ],
    "flags": [
        "use_with_notice: host (ar.lib.eshia.ir) grants no explicit license; permission requested, "
        "removal pledged (NOTICE.md 3b)",
        "the author compiles riwayat from prior tafsirs (Majma' al-Bayan among them) — quotes inside "
        "Kenz are Kenz's own compilation text, attributed to Kenz, never re-attributed to the inner "
        "source",
        "editor footnote text/markers of the 1407 edition are not separable in the eshia HTML; they "
        "remain in flagged segments (attribution_flags on every unit) and are never presented as the "
        "author's words",
        "coverage limited to what the host hosts (surahs 1-4 of the print; ingested set touches "
        "surahs 1 and 2)",
    ],
    "proposed_state": "use_with_notice",
    "blocking_issues": [
        "eshia explicit permission pending (letter drafted in docs/PERMISSION_REQUESTS.md)",
        "editor footnotes not separable in the eshia HTML; flagged per commentary unit "
        "(attribution_flags)",
        "twin-text verse pairs (e.g. 2:134/2:141 identical folded text) cannot be disambiguated by "
        "text alone; units carry the ambiguity flag",
        "citations of short ayahs (< 12 folded chars) are undetectable in plain text (same documented "
        "detection limit as the other works)",
    ],
}


def main():
    report_sha = sha256(REPORT.read_bytes()).hexdigest()
    ENTRY["provenance_plan"]["sha256"] = report_sha

    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    idx = next((i for i, x in enumerate(m["sources"]) if x["id"] == ENTRY["id"]), None)
    if idx is None:
        m["sources"].append(ENTRY)
        print(f"manifest: {ENTRY['id']} added (total sources {len(m['sources'])})")
    else:
        old_state = m["sources"][idx].get("proposed_state")
        m["sources"][idx] = ENTRY
        print(f"manifest: {ENTRY['id']} replaced in place "
              f"(proposed_state {old_state!r} -> {ENTRY['proposed_state']!r}; "
              f"total sources {len(m['sources'])})")
    counts = {"use": 0, "use_with_notice": 0, "exclude_until_resolved": 0, "exclude_entirely": 0}
    for s in m["sources"]:
        counts[s["proposed_state"]] += 1
    m["summary_counts"] = {
        "total_sources": len(m["sources"]),
        "proposed_use": counts["use"],
        "proposed_use_with_notice": counts["use_with_notice"],
        "exclude_until_resolved": counts["exclude_until_resolved"],
        "exclude_entirely": counts["exclude_entirely"],
        "note": ("proposed_use counts plain 'use' only; 'use_with_notice' is counted "
                 "separately (see per-source proposed_state)"),
    }
    print(f"manifest: summary_counts reconciled -> use={counts['use']}, "
          f"use_with_notice={counts['use_with_notice']}, "
          f"exclude_until_resolved={counts['exclude_until_resolved']}, "
          f"exclude_entirely={counts['exclude_entirely']}")
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    audit_add = AUDIT_MARK + """

## Addendum 2026-12-05 — Tafsir Kenz al-Daqa'iq (Imami riwayat) acquisition

- Work: Tafsir Kenz al-Daqa'iq wa-Bahr al-Ghara'ib, by Mirza Muhammad ibn Muhammad Rida al-Mashhadi
  al-Qummi (d. 1125 AH / 1713 CE). The classical Arabic original is public domain by duration
  everywhere (author dead nearly three centuries). Source identified through the Quran Noor portal
  (quran.inoor.ir), whose verse-commentary entries carry noorlib.ir book/page anchors for this work;
  the same work is hosted on the already-classified eshia library as book 12022.
- Acquisition channel: ar.lib.eshia.ir book 12022 (Qom: Mu'assasat al-Nashr al-Islami, 1407 AH print,
  ed. Haj Aqa Mojtaba al-Iraqi), free-access library — same host already use_with_notice for Majma'
  al-Bayan and Tafsir al-Qummi. Pages inspected 2026-12-05: no terms forbidding scholarly extraction,
  no explicit license granted. Classification: use_with_notice; permission letter drafted; removal
  pledge recorded.
- Host coverage: the 1407 print's first two volumes only (vol 1: Fatiha + Baqarah; vol 2: Ali-Imran +
  An-Nisa) — surahs 1-4 of the Quran. The ingested set touches surahs 1 and 2; later Kenz volumes are
  not hosted (honest scope note, never guessed).
- Text integrity: per-page HTML stored with sha256; substrate = normalized page text (bidi/ZWNJ
  removed, whitespace collapsed; diacritics kept); every commentary quote must be a verbatim substring
  of its stored per-verse file (G2). The host's AI widgets were not used.
- Span location (no recall): eshia serves NO out-of-range TOC for this book, so surah spans were
  located by a full linear probe walk over all 1,404 pages recording verse-text refs per page
  (coverage_walk.json), then verified against served surah-head markers ([سورة الفاتحة] vol1 p23,
  [سورة البقرة] vol1 p71, 'سورة آل عمران' vol2 p8). The edition's editor introduction (vol1 pp.1-22)
  is excluded from all spans.
- Anchoring: longest consecutive word-run under a nospace fold; windows cut at page grain (anchor
  page end caps the window; progressive min-window fallback); the print quotes verses with straight
  double quotes so the bracketed-quote pass is inert here. Twin-text pairs (2:134/2:141, identical
  folded text) carry an explicit ambiguity flag. Verses with no anchor are NOT ingested.
- Coverage outcome on the ingested verse set: 62/62 anchored units (Fatiha 7/7, Baqarah 55/55 for the
  ingested verse set) — full coverage, no honest gaps on these surahs for this work.
"""
    if AUDIT_MARK not in AUDIT.read_text(encoding="utf-8"):
        AUDIT.write_text(AUDIT.read_text(encoding="utf-8") + audit_add, encoding="utf-8")
        print("LICENSE_AUDIT.md: addendum appended")
    else:
        print("LICENSE_AUDIT.md: already appended")

    req_add = REQ_MARK + """

### ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah) — Tafsir Kenz al-Daqa'iq, Qom: Mu'assasat al-Nashr al-Islami 1407 AH edition (book 12022)

To: the Madrasat al-Fiqahah library team (contact via eshia.ir) — extends the request above to a
third work hosted in the same library.

We (the quran.md project) have stored per-page Arabic text of Tafsir Kenz al-Daqa'iq wa-Bahr
al-Ghara'ib (Mirza Muhammad al-Mashhadi al-Qummi, d. 1125 AH / 1713 CE), Qom: Mu'assasat al-Nashr
al-Islami 1407 AH edition, as served by your library at ar.lib.eshia.ir/12022, for a non-profit
scholarly dataset whose every quote is verified verbatim against the stored substrate and attributed
to your library in every record (source field `retrieval_url`).

The underlying work is a public-domain classical text (author dead 1713). We found no terms on your
site forbidding such extraction, but since no explicit license is stated either, we are asking for
your explicit permission to keep and redistribute this transcription within an openly licensed
research dataset. We commit to remove it promptly on your request and to keep your attribution
regardless.

Fetch profile: 1,404 pages on 2026-12-05 (both hosted volumes, full linear probe walk for span
location), 0.65 s between requests, generic research user-agent, no account/key bypass, no
AI-derived paraphrase of your text (verbatim storage only).
"""
    if REQ_MARK not in REQ.read_text(encoding="utf-8"):
        REQ.write_text(REQ.read_text(encoding="utf-8") + req_add, encoding="utf-8")
        print("PERMISSION_REQUESTS.md: draft appended")
    else:
        print("PERMISSION_REQUESTS.md: already appended")


if __name__ == "__main__":
    main()
