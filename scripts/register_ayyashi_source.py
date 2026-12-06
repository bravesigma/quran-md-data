#!/usr/bin/env python3
"""
Register the acquired state of tafsir_al_ayyashi in sources/manifest.json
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
REPORT = ROOT / "raw" / "sources" / "tafsir_al_ayyashi" / "extraction_report.json"

AUDIT_MARK = "<!-- ayyashi-addendum-2026-12-06 -->"
REQ_MARK = "<!-- ayyashi-permission-2026-12-06 -->"

ENTRY = {
    "id": "tafsir_al_ayyashi",
    "category": "tafsir",
    "traditions": ["imami"],
    "title_ar": "تفسير العياشي",
    "title_en": "Tafsir al-Ayyashi",
    "author": "Muhammad ibn Mas'ud al-Ayyashi al-Sulami al-Samarqandi (d. ~320 AH)",
    "author_death": "~320 AH / ~932 CE",
    "work_class": "classical",
    "license": {
        "value": "public_domain_underlying_text_transcription_hosted",
        "verified": "legal_analysis",
        "evidence_urls": [
            "https://ar.lib.eshia.ir/12013/0/1",
            "https://fa.wikishia.net/view/تفسیر_عیاشی",
            "https://lib.eshia.ir/12013/1/19",
        ],
        "summary": (
            "Underlying classical text is public domain by duration everywhere (author d. ~320 AH / "
            "~932 CE — over ten centuries old; one of the two extant early Imami hadith-tafsirs). "
            "Digital transcription acquired from ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah, book "
            "12013: Tehran, al-Matba'a al-Ilmiyya, 1380 AH print, ed. Sayyid Hashim Rasuli Mahallati), "
            "a free-access Islamic digital library already classified use_with_notice for the three "
            "works previously acquired from it (Majma' al-Bayan, Tafsir al-Qummi, Kenz al-Daqa'iq). Pages "
            "inspected 2026-12-06 show NO terms forbidding scholarly extraction, but no explicit license "
            "is granted either, so the modern digital transcription is taken as use_with_notice with "
            "attribution, a permission request (docs/PERMISSION_REQUESTS.md) and a removal pledge. "
            "The host's AI-assist features (auto-i'rab, translation widgets) were NOT used; only the "
            "page text itself was stored. The edition's editor footnotes are not quoted as the "
            "author's words (attribution_flags on every unit)."
        ),
    },
    "redistribution": {
        "huggingface": "allowed_with_attribution",
        "basis": (
            "Public-domain classical Arabic text (author d. ~320 AH) as transcribed on "
            "ar.lib.eshia.ir; host credited in every unit's provenance and in DATASET_CARD; removal "
            "on rights-holder request."
        ),
    },
    "access": {
        "method": "programmatic_page_fetch",
        "urls": [
            "https://ar.lib.eshia.ir/12013/1/19",
            "https://ar.lib.eshia.ir/12013/1/25",
            "https://ar.lib.eshia.ir/12013/1/353",
            "https://ar.lib.eshia.ir/12013/2/222",
        ],
        "terms_verified": False,
        "rate_or_key": "0.65 s per page, UA quran-md-research/0.1, no key required",
        "notes": (
            "The 1380 AH print on eshia spans 2 volumes (vol 1: 404 pages = front matter + surahs "
            "1-6; vol 2: 369 pages = surahs 7-18 + فهرس) — and the print is INCOMPLETE: the editor's "
            "own closing statement (vol2 p354, signed Rasuli Mahallati 5 Jumada I 1381) says 'به تمّ "
            "ما ظفرنا عليه من هذا الكتاب' (with it ends what we were able to obtain of this book); "
            "the received text of al-Ayyashi is extant for surahs 1-18, and surahs 19-114 of the "
            "ingested set (19/36/55/60/67/71/72) are genuine WORK gaps, never guessed. Surah spans "
            "were located by a full linear probe walk over all 773 pages "
            "(raw/sources/tafsir_al_ayyashi/coverage_walk.json) plus surah-head-marker checks "
            "('(1) من سورة أم الكتاب' vol1 p19, '(2) من سورة البقرة' vol1 p25, '(3) من سورة آل عمران' "
            "vol1 p162, '(6) من سورة الأنعام' vol1 p353, 'من سورة البراءة' vol2 p73, '(10) من سورة "
            "يونس' vol2 p119, '(14) من سورة إبراهيم' vol2 p222, '(15) من سورة الحجر' vol2 p239; the "
            "edition's front matter (مقدمات + في فضل القرآن + الناسخ والمنسوخ chapters) occupies vol1 "
            "pp.1-18 and is excluded; vol2 p1 is the شناسنامه header page, excluded; print page "
            "numbers = served digital page ids (verified: index (14) -> p222 = served 2:222). Pages "
            "stored per page with sha256 (extraction_report.json). Substrate normalization: bidi/ZWNJ "
            "control chars removed, whitespace collapsed; diacritics kept verbatim. Anchoring: longest "
            "consecutive word-run under a nospace fold ladder; windows are page-grain cut (anchor "
            "page end caps the window) with a progressive min-window fallback; twin-text verses "
            "(identical folded text) carry an explicit ambiguity flag. Verses with no anchor are NOT "
            "ingested (honest gap). Source identified via web search for the work on the "
            "already-classified eshia host family; noorlib/hodaalquran candidates were screened and "
            "deferred/rejected per docs/SOURCE_FINDINGS_2026-12-05.md."
        ),
    },
    "format": ("Tehran: al-Matba'a al-Ilmiyya, 1380 AH (digital transcription on eshia), 2 vols "
               "(surahs 1-6 / surahs 7-18, incomplete print); per-page HTML files + per-surah/per-verse "
               "substrates"),
    "provenance_plan": {
        "recorded_fields": [
            "source_id", "edition", "volume", "page", "sha256", "char_offsets", "retrieval_url",
            "retrieval_date",
        ],
        "retrieval_url": "https://ar.lib.eshia.ir/12013",
        "retrieval_date": "2026-12-06",
        "sha256": None,
    },
    "planned_use": [
        "second hadith-based (riwayat-class) Imami tafsir beside Tafsir al-Qummi — the tradition's "
        "riwayat layer gains a 12th-century-AH compiler witness",
        "compare_traditions plugin output",
        "exegetical xref edges with citing_mufassir=tafsir_al_ayyashi",
    ],
    "flags": [
        "use_with_notice: host (ar.lib.eshia.ir) grants no explicit license; permission requested, "
        "removal pledged (NOTICE.md 3b)",
        "the author compiles riwayat from prior tafsirs and companions' narrations — quotes inside "
        "Ayyashi are the work's own compilation text, attributed to al-Ayyashi, never "
        "re-attributed to the inner source",
        "editor footnote text/markers of the 1380 AH Rasuli edition are not separable in the eshia HTML; they "
        "remain in flagged segments (attribution_flags on every unit) and are never presented as the "
        "author's words",
        "coverage limited to what the edition itself contains (the print covers surahs 1-18 only, "
        "incomplete by the editor's own statement; ingested set touches surahs 1, 2, 6, 9, 14)",
    ],
    "proposed_state": "use_with_notice",
    "blocking_issues": [
        "eshia explicit permission pending (letter drafted in docs/PERMISSION_REQUESTS.md)",
        "editor footnotes not separable in the eshia HTML; flagged per commentary unit "
        "(attribution_flags)",
        "twin-text verse pairs (e.g. 2:134/2:141 identical folded text) cannot be disambiguated by "
        "text alone; units carry the ambiguity flag",
        "citations of short ayahs (< 12 folded chars) are undetectable in plain text (same documented "
        "detection limit as the other works); the Ayyashi print often discusses verse RANGES without "
        "reproducing the verse text, so several target verses have no anchor (honest gaps)",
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

## Addendum 2026-12-06 — Tafsir al-Ayyashi (early Imami riwayat) acquisition

- Work: Tafsir al-Ayyashi, by Muhammad ibn Mas'ud al-Ayyashi al-Sulami al-Samarqandi (d. ~320 AH /
  ~932 CE). The classical Arabic original is public domain by duration everywhere (author dead over
  ten centuries); one of the two extant early Imami hadith-tafsirs (the other being al-Qummi), the
  earliest hadith-based witness class in this dataset so far.
- Acquisition channel: ar.lib.eshia.ir book 12013 (Tehran: al-Matba'a al-Ilmiyya, 1380 AH print, ed.
  Sayyid Hashim Rasuli Mahallati), free-access library — same host already use_with_notice for
  Majma' al-Bayan, Tafsir al-Qummi and Kenz al-Daqa'iq. Pages inspected 2026-12-06: no terms
  forbidding scholarly extraction, no explicit license granted. Classification: use_with_notice;
  permission letter drafted; removal pledge recorded.
- Host coverage: the complete 2-volume print (vol 1: 404 pages = front matter + surahs 1-6; vol 2:
  369 pages = surahs 7-18 + فهرس). The print is INCOMPLETE by the editor's own closing statement
  (vol2 p354): 'به تمّ ما ظفرنا عليه من هذا الكتاب' — the received text is extant for surahs 1-18;
  surahs 19-114 of the ingested set (19/36/55/60/67/71/72) are genuine WORK gaps, never guessed.
- Text integrity: per-page HTML stored with sha256; substrate = normalized page text (bidi/ZWNJ
  removed, whitespace collapsed; diacritics kept); every commentary quote must be a verbatim substring
  of its stored per-verse file (G2). The host's AI widgets were not used.
- Span location (no recall): full linear probe walk over all 773 pages (coverage_walk.json) + served
  surah-head markers; print page numbers = served digital page ids (verified: index (14) -> p222 =
  served 2:222 carrying the head). Front matter vol1 pp.1-18 and the vol2 شناسنامه header page p1
  excluded from all spans.
- Anchoring: longest consecutive word-run under a nospace fold ladder; windows cut at page grain
  (anchor page end caps the window; progressive min-window fallback). Twin-text pairs carry an
  explicit ambiguity flag. Verses with no anchor are NOT ingested.
- Coverage outcome on the ingested verse set: 46 anchored units (Fatiha 7/7; Baqarah range 26/55;
  al-An'am 74-90 11/17; al-Tawba 9:114 1/1; Ibrahim 14:41 1/1); 242 pages sha-pinned.
"""
    if AUDIT_MARK not in AUDIT.read_text(encoding="utf-8"):
        AUDIT.write_text(AUDIT.read_text(encoding="utf-8") + audit_add, encoding="utf-8")
        print("LICENSE_AUDIT.md: addendum appended")
    else:
        print("LICENSE_AUDIT.md: already appended")

    req_add = REQ_MARK + """

### ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah) — Tafsir al-Ayyashi, Tehran: al-Matba'a al-Ilmiyya 1380 AH edition (book 12013)

To: the Madrasat al-Fiqahah library team (contact via eshia.ir) — extends the request above to a
fourth work hosted in the same library.

We (the quran.md project) have stored per-page Arabic text of Tafsir al-Ayyashi (Muhammad ibn Mas'ud
al-Ayyashi, d. ~320 AH / ~932 CE), Tehran: al-Matba'a al-Ilmiyya 1380 AH edition (ed. Sayyid Hashim
Rasuli Mahallati), as served by your library at ar.lib.eshia.ir/12013, for a non-profit scholarly
dataset whose every quote is verified verbatim against the stored substrate and attributed to your
library in every record (source field `retrieval_url`).

The underlying work is a public-domain classical text (author dead over ten centuries). We found no
terms on your site forbidding such extraction, but since no explicit license is stated either, we
are asking for your explicit permission to keep and redistribute this transcription within an openly
licensed research dataset. We commit to remove it promptly on your request and to keep your
attribution regardless.

Fetch profile: 773 pages on 2026-12-06 (both volumes, full linear probe walk for span location),
0.65 s between requests, generic research user-agent, no account/key bypass, no AI-derived
paraphrase of your text (verbatim storage only).
"""
    if REQ_MARK not in REQ.read_text(encoding="utf-8"):
        REQ.write_text(REQ.read_text(encoding="utf-8") + req_add, encoding="utf-8")
        print("PERMISSION_REQUESTS.md: draft appended")
    else:
        print("PERMISSION_REQUESTS.md: already appended")


if __name__ == "__main__":
    main()
