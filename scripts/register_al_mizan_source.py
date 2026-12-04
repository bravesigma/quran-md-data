#!/usr/bin/env python3
"""
Register the acquired state of tafsir_al_mizan in sources/manifest.json
(replace the pre-acquisition stub in place by id) and append the audit
addendum + permission-request note.

License chain established 2026-12-05 (jurisdiction-limited public domain):
  - Author died 15 November 1981, Qom, Iran (Wikipedia, quoted at audit time).
  - Iran Copyright Act 1970 Art. 12 (WIPO Lex official translation): 30 years
    post-mortem; REFORMED 22 Aug 2010 to life + 50 (Commons territory rules
    citing the reformation; transitional saving only for authors who died
    before 22 Aug 1980 - Tabataba'i died 15 Nov 1981, so NOT saved)
    -> protected in Iran until 15 Nov 2031.
  - United States: Iran is NOT a Berne/UCC member and has NO URAA restoration
    (Commons Iran rules: "WTO member: none", "URAA restoration date: none";
    U.S. Circ. 38a lists Iran among countries whose nationals' works "are
    usually not subject to copyright protection outside of these countries")
    -> the Arabic original (Iranian author, published in Iran 1954-1972,
    Ismailian print) is public domain in the United States, which is where
    the dataset is hosted and served (HF + GitHub).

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
REPORT = ROOT / "raw" / "sources" / "tafsir_al_mizan" / "extraction_report.json"

AUDIT_MARK = "<!-- al-mizan-addendum-2026-12-05 -->"
REQ_MARK = "<!-- al-mizan-permission-2026-12-05 -->"

ENTRY = {
    "id": "tafsir_al_mizan",
    "category": "tafsir",
    "traditions": ["imami"],
    "title_ar": "الميزان في تفسير القرآن",
    "title_en": "Al-Mizan fi Tafsir al-Qur'an (Arabic original)",
    "author": "Sayyid Muhammad Husayn Tabataba'i",
    "author_death": "15 November 1981, Qom, Iran (Wikipedia, verified 2026-12-05)",
    "work_class": "modern",
    "license": {
        "value": "public_domain_us_no_restoration_origin_iran_protected_in_iran_until_2031",
        "verified": "legal_analysis",
        "evidence_urls": [
            "https://www.wipo.int/wipolex/en/text/495363",
            "https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/Iran",
            "https://en.wikipedia.org/wiki/Muhammad_Husayn_Tabataba%27i",
            "https://ar.lib.eshia.ir/12016",
        ],
        "summary": (
            "JURISDICTION-LIMITED PUBLIC DOMAIN. (1) Author: Allamah Sayyid Muhammad Husayn "
            "Tabataba'i died 15 November 1981 in Qom, Iran (Wikipedia, checked 2026-12-05); work "
            "produced 1954-1972 (same source). (2) Iran: Copyright Act 1970 Art. 12 (WIPO Lex "
            "official English translation) originally granted 30 years post-mortem; the term was "
            "reformed to life + 50 years on 22 August 2010 (Commons territory-rules page citing the "
            "reformation; its transitional clause saves only authors who died before 22 Aug 1980 — "
            "Tabataba'i died 15 Nov 1981, so he is NOT saved) -> the Arabic original remains "
            "protected in Iran until 15 November 2031. NOT public domain in Iran. (3) United States "
            "(the jurisdiction that hosts and serves this dataset): Iran is not a Berne Convention "
            "member and not a WTO member; URAA does not restore rights for Iranian works (Commons "
            "Iran rules table: 'WTO member: none', 'URAA restoration date: none'; U.S. Circ. 38a "
            "lists Iran among countries whose nationals' works 'are usually not subject to copyright "
            "protection outside of these countries'); the Arabic original was published in Iran by "
            "an Iranian author without US copyright notice or registration -> public domain in the "
            "United States. (4) Caveats recorded honestly: Germany caveat (1930 bilateral per the "
            "Commons page) not cleared; the English translation (Tawheed Institute Australia, "
            "almizan.org) remains EXCLUDED unchanged; the eshia transcription is flagged نسخة غير "
            "صححة (uncorrected) — a data-quality flag, not a license matter; removal pledged if any "
            "analysis above is challenged by a verified rights-holder claim. (5) Digital "
            "transcription acquired from ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah, book 12016, "
            "منشورات اسماعيليان print) — the same free-access host already classified use_with_notice "
            "for books 86854, 12015, 11005 and 71429; pages inspected 2026-12-05: no terms forbidding "
            "scholarly extraction, no explicit license granted -> use_with_notice with attribution, "
            "permission request (docs/PERMISSION_REQUESTS.md) and removal pledge. The host's "
            "AI-assist features (auto-i'rab, translation widgets) were NOT used; only the page text "
            "itself was stored."
        ),
    },
    "redistribution": {
        "huggingface": "allowed_with_attribution",
        "basis": (
            "Arabic original public domain in the United States (no-restoration analysis; dataset "
            "hosted on HF/GitHub, US); attribution to the work, author, print and host in every "
            "unit's provenance; removal on rights-holder request. The work is NOT claimed to be "
            "public domain in Iran (protected there until 2031)."
        ),
    },
    "access": {
        "method": "programmatic_page_fetch",
        "urls": [
            "https://ar.lib.eshia.ir/12016",
            "https://ar.lib.eshia.ir/12016/12/5",
            "https://ar.lib.eshia.ir/12016/17/62",
            "https://ar.lib.eshia.ir/12016/17/700",
        ],
        "terms_verified": False,
        "rate_or_key": "0.65 s per page, UA quran-md-research/0.1, no key required",
        "notes": (
            "Surah 14 (Ibrahim) opens at vol 12 p.5 (surah head verified on the served page); "
            "surah 36 (Ya-Sin) tafsir starts at vol 17 p.~62 (p.60 = Fatir end, p.62 = بيان opener, "
            "p.64+ = 36:8..36:22 discussions). Volume فهرست pages are served by eshia at "
            "out-of-range page ids (vol 14 -> p.700; vol 17 -> p.700) and were used to map volumes "
            "to surahs (v11=12-13, v12=14-16, v13=17-18, v14=19-21+, v15=23-27, v16=28-32, "
            "v17=35-40, v18=46-51+, v19=54-63+, v20=72-79+). Pages stored per page with sha256 "
            "(raw/sources/tafsir_al_mizan/extraction_report.json). Substrate normalization: bidi/"
            "ZWNJ control chars removed, whitespace collapsed; diacritics kept verbatim. Anchoring: "
            "paren/«» quote spans matched against stored Tanzil text (>=0.55 containment or >=10-"
            "char fragment); multi-ayah group quotes emit one anchor per contained ayah; the blob is "
            "hard-cut at the next surah's opener anchor (15:1 for the 14 span, 37:1 for the 36 "
            "span) so no next-surah text leaks in. 5 of 83 Ya-Sin ayahs could not be individually "
            "anchored (36:1, 36:2, 36:21, 36:56, 36:78 - short/grouped ayahs) and carry the merged-"
            "segment flag, never guessed content. The Ismailian print is marked نسخة غير مصححة "
            "(uncorrected transcription) in the eshia شناسنامه - recorded per unit."
        ),
    },
    "format": "print 20-volume Ismailian Publications edition; digital text served by ar.lib.eshia.ir book 12016 (uncorrected transcription)",
    "provenance_plan": {
        "recorded_fields": [
            "source_id",
            "edition",
            "volume",
            "page",
            "sha256",
            "char_offsets",
            "retrieval_url",
            "retrieval_date",
        ],
        "retrieval_date": "2026-12-05",
        "sha256": sha256(REPORT.read_bytes()).hexdigest() if REPORT.exists() else None,
    },
    "planned_use": [
        "Phase 4c Imami gap closure: surah 36 (Ya-Sin) all 83 ingested verses — closes the 30-verse "
        "Imami hole (36:11,15-17,19,21-26,28,30-31,33-35,43,44,45,46,47,54,57,60,61,63,64,72,82)",
        "third Imami witness alongside Majma' al-Bayan and Tafsir al-Qummi (surah 14 currently only 14:41)",
        "further surahs as spans are located and verified (rolling workflow)",
    ],
    "proposed_state": "use_with_notice",
    "flags": [
        "Jurisdiction-limited PD: public domain in the US (host jurisdiction); protected in Iran "
        "until 2031 — both facts stated in DATASET_CARD and unit provenance.",
        "English translation (Tawheed Institute Australia) remains excluded — unchanged.",
        "Uncorrected transcription (نسخة غير مصححة) — data-quality flag on every Al-Mizan unit.",
        "Grouped-ayah tafsil structure: one quote can cover several consecutive ayahs; per-verse "
        "segments may therefore share the group discussion text (recorded in extraction_report.json).",
        "Germany redistribution caveat (1930 bilateral agreement per Commons page) — not cleared; "
        "dataset served from US hosts.",
    ],
}

AUDIT_ADDENDUM = f"""{AUDIT_MARK}
## Al-Mizan (tafsir_al_mizan) — acquisition addendum 2026-12-05

**Decision: exclude_until_resolved → use_with_notice (jurisdiction-limited public domain).**

Findings chain (all quoted at audit time):

1. **Author death**: "Died | 15 November 1981 (1981-11-15) (aged 78) [Qom], [Iran]"
   (en.wikipedia.org/wiki/Muhammad_Husayn_Tabataba%27i). Work "produced between 1954 and 1972".
2. **Iran term**: Copyright Act 1970 Art. 12 (WIPO Lex text/495363, official UNESCO translation):
   "The financial rights of the author … are transferred to his heirs … for a period of thirty
   years after his death." Reformed to **life + 50** on **22 August 2010** (Commons territory
   rules: "The creator(s) died more than 50 years ago. (Reformation of article 12 - 22 August
   2010)"). Transitional saving covers only authors who died **before 22 August 1980**; Tabataba'i
   died 15 Nov 1981 → **protected in Iran until 15 November 2031**.
3. **United States** (host jurisdiction of HF + GitHub): Commons Iran rules table —
   "WTO member | none", "URAA restoration date | none"; copyright-notes row (U.S. Circ. 38a):
   Iran is among countries "not participants in the Berne Convention or Universal Copyright
   Convention and there is no presidential proclamation restoring U.S. copyright"; "works
   published by citizens of these countries in these countries are usually not subject to
   copyright protection outside of these countries". The Arabic original (Iranian author,
   published in Iran 1954-1972, no US notice/registration) → **public domain in the US**.
4. **Source**: ar.lib.eshia.ir book 12016 (منشورات اسماعيليان print, marked نسخة غير مصححة) —
   same host/precedent as books 86854 (Majma), 12015 (Qummi), 11005 (al-Kafi), 71429 (Mirat).
   Pages inspected 2026-12-05: no terms forbidding scholarly extraction, no explicit license
   granted → use_with_notice + permission request + removal pledge.
5. **Unchanged**: the English translation (Tawheed Institute Australia, almizan.org/copyright —
   "© 2013-2026 … Prohibited … 'use it to build or train software, databases or
   artificial-intelligence models'") stays excluded; WOFIS translation stays excluded.

Honest limits recorded: not PD in Iran until 2031; Germany caveat not cleared; transcription
uncorrected; removal pledged if any finding is challenged.
"""

REQ_ADDENDUM = f"""{REQ_MARK}
### Al-Mizan (tafsir_al_mizan) — permission request note 2026-12-05

- Host: ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah), book 12016 — added to the existing
  permission chain for books 86854/12015/11005/71429.
- Request: confirm that scholarly verbatim extraction with attribution and a removal pledge is
  acceptable for the digital transcription of the Ismailian print (marked نسخة غير مصححة).
- Rights-holder track (unchanged): publisher/heirs of the Arabic original may be contacted for
  an explicit blessing; until then the US no-restoration PD analysis (see LICENSE_AUDIT
  al-mizan addendum) carries the use, and removal is pledged on a verified claim.
"""


def main():
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    replaced = False
    for i, s in enumerate(m["sources"]):
        if s["id"] == "tafsir_al_mizan":
            m["sources"][i] = ENTRY
            replaced = True
            break
    if not replaced:
        m["sources"].append(ENTRY)
    # refresh summary counts from per-source proposed_state
    counts = {"proposed_use": 0, "proposed_use_with_notice": 0,
              "exclude_until_resolved": 0, "exclude_entirely": 0}
    for s in m["sources"]:
        st = s.get("proposed_state", "")
        if st == "use":
            counts["proposed_use"] += 1
        elif st == "use_with_notice":
            counts["proposed_use_with_notice"] += 1
        elif st == "exclude_until_resolved":
            counts["exclude_until_resolved"] += 1
        elif st == "exclude_entirely":
            counts["exclude_entirely"] += 1
    m["summary_counts"].update(counts)
    m["summary_counts"]["total_sources"] = len(m["sources"])
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    audit = AUDIT.read_text(encoding="utf-8")
    if AUDIT_MARK not in audit:
        AUDIT.write_text(audit.rstrip() + "\n\n" + AUDIT_ADDENDUM + "\n", encoding="utf-8")
        print("audit addendum appended")
    else:
        print("audit addendum already present")
    req = REQ.read_text(encoding="utf-8")
    if REQ_MARK not in req:
        REQ.write_text(req.rstrip() + "\n\n" + REQ_ADDENDUM + "\n", encoding="utf-8")
        print("permission-request note appended")
    else:
        print("permission-request note already present")
    print("manifest: tafsir_al_mizan ->", ENTRY["proposed_state"],
          "| summary_counts:", m["summary_counts"])


if __name__ == "__main__":
    main()
