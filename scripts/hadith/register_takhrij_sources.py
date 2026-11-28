#!/usr/bin/env python3
"""
Register the two phase5-takhrij sources in sources/manifest.json
(proposed_state: use_with_notice) and append the LICENSE_AUDIT.md addendum +
NOTICE.md attribution sections:

  hadith_fath_al_bari  — Fath al-Bari bi-Sharh Sahih al-Bukhari (Ibn Hajar,
                         d. 852 AH / 1449 CE), al-Salafiyya ed., served by
                         shamela.ws book 1673.
  hadith_mirat_al_uqul — Mir'at al-'Uqul fi Sharh Akhbar Al al-Rasul (al-Majlisi,
                         d. 1110 AH / 1699 CE), Dar al-Kutub al-Islamiyya ed.,
                         served by ar.lib.eshia.ir book 71429.

License basis for both: classical authorship, PD by duration (same posture as
Tahdhib al-Kamal/Tahdhib al-Tahdhib/Taqrib for shamela, and Al-Kafi/Najashi/Tusi
for eshia). Editions' tahqiq/footnote apparatus is NEVER presented as the
classical author's words; editorial apparatus inside slices is flagged per
quote (the Fath al-Bari cross-ref bracket 'طرفاه في: ٤٧٦٨، ٤٧٦٩' is editorial;
eshia's inline footnote markers are retained verbatim and flagged).
al-Khoei's Mu'jam Rijal al-Hadith remains manifest-blocked (in-copyright) and
is NOT touched by this phase.

Pipeline order: fetch_takhrij_6_74.py -> fetch_sunnah_bukhari_4768_4769.py
              -> ground_takhrij_6_74.py -> THIS -> verify.py

Idempotent: skips if the source ids are already present / markers appended.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "sources" / "manifest.json"
AUDIT = ROOT / "docs" / "LICENSE_AUDIT.md"
NOTICE = ROOT / "NOTICE.md"

AUDIT_MARK = "<!-- takhrij-addendum-2026-11-29 -->"
NOTICE_MARK = "<!-- takhrij-notice-2026-11-29 -->"

FATH_ENTRY = {
    "id": "hadith_fath_al_bari",
    "category": "hadith",
    "traditions": ["sunni"],
    "title_ar": "فتح الباري بشرح صحيح البخاري",
    "title_en": "Fath al-Bari bi-Sharh Sahih al-Bukhari",
    "author": "Ahmad ibn 'Ali Ibn Hajar al-'Asqalani",
    "author_death": "852 AH / 1449 CE",
    "work_class": "classical",
    "license": {
        "value": "public_domain_base_text",
        "verified": "legal_analysis",
        "evidence_urls": ["https://shamela.ws/book/1673"],
        "summary": "Base classical Arabic text is public domain by duration (author "
                   "d. 852 AH / 1449 CE). Digital transcription hosted by al-Maktaba "
                   "al-Shamela (shamela.ws book 1673, al-Maktaba al-Salafiyya print, "
                   "tahqiq numbering by Muhammad Fu'ad Abd al-Baqi [d. 1388 AH] — the "
                   "print's cross-reference apparatus is MODERN editorial material and "
                   "is flagged per quote, never presented as Ibn Hajar's words). Host "
                   "terms posture: same use_with_notice precedent recorded for books "
                   "8609/3722/1293 (footer has no terms page; the site offers the full "
                   "library for free download; no terms forbidding scholarly "
                   "extraction, no explicit license grant).",
    },
    "redistribution": {
        "huggingface": "allowed_with_attribution",
        "basis": "PD base Arabic text (classical author) via targeted per-chapter "
                 "page retrieval with full attribution (retrieval_url, retrieval_date, "
                 "sha256); three page-window captures (9 pages), not a collection "
                 "snapshot; editorial apparatus flagged per quote.",
    },
    "access": {
        "method": "programmatic_page_fetch",
        "urls": [
            "https://shamela.ws/book/1673/3580",
            "https://shamela.ws/book/1673/4845",
        ],
        "terms_verified": True,
        "rate_or_key": "none needed for targeted page fetches; shamela ajax search "
                       "used only to LOCATE the commentary pages (search evidence "
                       "stored in extraction_report.json)",
        "notes": "Host terms inspection 2026-11-28/29 recorded in "
                 "raw/sources/hadith_fath_al_bari/extraction_report.json; retrieval "
                 "windows: j6 pp 386-391 (Kitab Ahadith al-Anbiya, bab {وَاتَّخَذَ "
                 "اللهُ إِبْرَاهِيمَ خَلِيلاً}) and j8 pp 499-503 (Kitab al-Tafsir, "
                 "bab {وَلا تُخْزِنِي يَوْمَ يُبْعَثُونَ}).",
    },
    "format": "HTML page captures + anchor-cut G2-discipline slices "
              "(takhrij_slices_hadith_fath_al_bari.txt) with sha256 sidecars",
    "provenance_plan": {
        "recorded_fields": ["source_id", "edition", "volume", "page", "sha256",
                            "retrieval_url", "retrieval_date"],
        "retrieval_date": None,
        "sha256": None,
    },
    "planned_use": [
        "Hadith-specific takhrij for h_006-074_sunni (Bukhari #3350, linked to 6:74): "
        "variant apparatus across the three Sa'id routes, al-Isma'ili/al-Kirmani "
        "objections and Ibn Hajar's replies, closing ruling",
    ],
    "proposed_state": "use_with_notice",
    "blocking_phases": [],
    "flags": [
        "One work per identity: per-work source entry.",
        "Editorial apparatus (print cross-ref brackets, shamela serving notes) "
        "flagged per quote — never cited as Ibn Hajar's words.",
    ],
}

MIRAT_ENTRY = {
    "id": "hadith_mirat_al_uqul",
    "category": "hadith",
    "traditions": ["imami"],
    "title_ar": "مرآة العقول في شرح أخبار آل الرسول",
    "title_en": "Mir'at al-'Uqul fi Sharh Akhbar Al al-Rasul",
    "author": "Muhammad Baqir al-Majlisi",
    "author_death": "1110 AH / 1699 CE",
    "work_class": "classical",
    "license": {
        "value": "public_domain_base_text",
        "verified": "legal_analysis",
        "evidence_urls": ["https://ar.lib.eshia.ir/71429/26/548"],
        "summary": "Base classical Arabic text is public domain by duration (author "
                   "d. 1110 AH / 1699 CE). Served by ar.lib.eshia.ir book 71429 (Dar "
                   "al-Kutub al-Islamiyya, Qom, Marwiyya, 2nd printing) — same host "
                   "and edition family as the ingested Al-Kafi (book 11005) with the "
                   "recorded use_with_notice precedent; the serving's tahqiq/inline "
                   "footnote apparatus is MODERN editorial material — inline footnote "
                   "markers inside slices are retained verbatim and flagged, apparatus "
                   "text never presented as al-Majlisi's words.",
    },
    "redistribution": {
        "huggingface": "allowed_with_attribution",
        "basis": "PD base Arabic text (classical author, d. 1699 CE) via targeted "
                 "per-hadith page retrieval with full attribution; one page-window "
                 "capture (4 pages), not a collection snapshot; apparatus flagged "
                 "per quote.",
    },
    "access": {
        "method": "programmatic_page_fetch",
        "urls": ["https://ar.lib.eshia.ir/71429/26/548",
                 "https://ar.lib.eshia.ir/71429/26/551"],
        "terms_verified": True,
        "rate_or_key": "none needed for targeted page fetches",
        "notes": "Host terms inspection 2026-11-28/29 recorded in "
                 "raw/sources/hadith_mirat_al_uqul/extraction_report.json; host AI "
                 "widgets (translation/summary/i'rab) not used; retrieval window: "
                 "j26 pp 548-551 (commentary on al-Rawda hadith 558).",
    },
    "format": "HTML page captures + anchor-cut G2-discipline slices "
              "(takhrij_slices_hadith_mirat_al_uqul.txt) with sha256 sidecars",
    "provenance_plan": {
        "recorded_fields": ["source_id", "edition", "volume", "page", "sha256",
                            "retrieval_url", "retrieval_date"],
        "retrieval_date": None,
        "sha256": None,
    },
    "planned_use": [
        "Hadith-specific classical Imami evaluation for h_006-074_imami (Al-Kafi "
        "al-Rawda hadith 558, linked to 6:74): al-Majlisi's grading 'حسن' + matn "
        "commentary (Azar father-vs-uncle divergence, taqiyya note, Bihar pointer)",
    ],
    "proposed_state": "use_with_notice",
    "blocking_phases": [],
    "flags": [
        "One work per identity: per-work source entry.",
        "DISTINCT from the manifest-blocked rijal_mujam_al_khoei (al-Khoei's Mu'jam "
        "Rijal al-Hadith, in-copyright) — different work, different author; the "
        "block on al-Khoei is untouched.",
    ],
}

AUDIT_ADDENDUM = """
## Addendum 2026-11-29 — phase5-takhrij: hadith-specific commentaries (Fath al-Bari + Mir'at al-'Uqul)

- Purpose: close the two composite isnaad blockers named by the phase5-rijal
  audits ("hadith-specific takhrij not stored" for h_006-074_sunni; "Mir'at
  al-'Uqul et al. not ingested" for h_006-074_imami).
- hadith_fath_al_bari (Ibn Hajar, d. 852 AH / 1449 CE): classical PD base text;
  al-Salafiyya print hosted by shamela.ws book 1673 (use_with_notice, same
  host precedent as 8609/3722/1293). Targeted windows only — j6 pp 386-391
  (bab {وَاتَّخَذَ اللهُ إِبْرَاهِيمَ خَلِيلاً}) and j8 pp 499-503 (bab {وَلا
  تُخْزِنِي يَوْمَ يُبْعَثُونَ}), 9 page captures, located via the shamela ajax
  search (search evidence stored). The print's cross-reference apparatus
  ('طرفاه في: ٤٧٦٨، ٤٧٦٩') is MODERN editorial material — flagged per quote,
  and independently confirmed against the two live sunnah.com pages
  (bukhari:4768 / bukhari:4769, captured as individual pages under the
  sunnah.com terms section 8 route, English stripped).
- hadith_mirat_al_uqul (al-Majlisi, d. 1110 AH / 1699 CE): classical PD base
  text; Dar al-Kutub al-Islamiyya ed. served by ar.lib.eshia.ir book 71429
  (same host/edition family and use_with_notice precedent as the ingested
  Al-Kafi book 11005). One window: j26 pp 548-551 (commentary on al-Rawda
  hadith 558). Inline footnote markers retained verbatim, apparatus excluded
  from citation. DISTINCT from the manifest-blocked rijal_mujam_al_khoei
  (al-Khoei's Mu'jam Rijal al-Hadith, in-copyright) — that block is untouched.
- Verification uplift: h_006-074_sunni sunni_classical composite -> 'passes'
  (compiler-condition admission x3 + Ibn Hajar's hadith-specific defense + Ibn
  Ma'in leg ranking; ikhlat-timing qualification recorded); h_006-074_imami
  imami_classical composite -> 'passes' (al-Majlisi's hadith-specific grading
  'حسن' + grounded 5/6-leg biographical layer; identity candidates stay
  unmerged). Legacy 'hyena' element resolved to Ibn Hajar's quoted variant
  routes ('فَيَمْسَخُ اللَّهُ أَبَاهُ ضَبُعًا' / 'صُورَةِ ضِبْعَانَ') plus his lexical
  note ('ذَكَرُ الضِّبَاعِ'); the Ghaffari Al-Kafi footnote[8] remark is traced
  to Majlisi's own words (footnote = editorial apparatus quoting him).
- Editorial-apparatus discipline unchanged: edition tahqiq/footnote apparatus
  is NEVER presented as the classical author's words; every quoted passage was
  anchor-checked against the stored substrates before grounding.
"""

NOTICE_SECTION = """
## 3d. phase5-takhrij — Fath al-Bari and Mir'at al-'Uqul (classical commentaries)

Two classical hadith commentaries were used, in targeted per-chapter /
per-hadith windows only, to conclude the composite isnaad evaluations of the
6:74-linked hadith records:

- Fath al-Bari bi-Sharh Sahih al-Bukhari (Ibn Hajar al-'Asqalani, d. 852 AH /
  1449 CE) — public domain by duration. al-Salafiyya print as served by
  shamela.ws book 1673; windows j6 pp 386-391 and j8 pp 499-503 captured
  2026-11-29 (sha256 sidecars in `raw/sources/hadith_fath_al_bari/`). The
  print's cross-reference apparatus is modern editorial material, flagged per
  quote.
- Mir'at al-'Uqul fi Sharh Akhbar Al al-Rasul (al-Majlisi, d. 1110 AH /
  1699 CE) — public domain by duration. Dar al-Kutub al-Islamiyya ed. as
  served by ar.lib.eshia.ir book 71429; window j26 pp 548-551 captured
  2026-11-29 (sha256 sidecars in `raw/sources/hadith_mirat_al_uqul/`). The
  serving's tahqiq/inline footnote apparatus is modern editorial material,
  retained verbatim in captures but never cited as al-Majlisi's words.

Both retrievals are targeted page windows (no bulk retrieval, no collection
snapshot, host AI widgets not used), attributed per retrieval with URL, date
and sha256. Attribution: shamela.ws (al-Maktaba al-Shamela) and
ar.lib.eshia.ir (Madrasat al-Fiqahah library).
"""


def main() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for entry in (FATH_ENTRY, MIRAT_ENTRY):
        if not any(s["id"] == entry["id"] for s in m["sources"]):
            m["sources"].append(entry)
            sc = m.setdefault("summary_counts", {})
            sc["total_sources"] = len(m["sources"])
            key = {"use": "proposed_use", "use_with_notice": "proposed_use_with_notice",
                   "blocked": "proposed_blocked"}.get(entry["proposed_state"])
            if key:
                sc[key] = sc.get(key, 0) + 1
            print(f"manifest: registered {entry['id']}")
        else:
            print(f"manifest: {entry['id']} already present — skipped")
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8")

    if AUDIT_MARK not in AUDIT.read_text(encoding="utf-8"):
        with AUDIT.open("a", encoding="utf-8") as f:
            f.write(AUDIT_MARK + AUDIT_ADDENDUM)
        print("LICENSE_AUDIT.md: addendum appended")
    else:
        print("LICENSE_AUDIT.md: addendum marker present — skipped")

    if NOTICE_MARK not in NOTICE.read_text(encoding="utf-8"):
        with NOTICE.open("a", encoding="utf-8") as f:
            f.write(NOTICE_MARK + NOTICE_SECTION)
        print("NOTICE.md: section 3d appended")
    else:
        print("NOTICE.md: notice marker present — skipped")


if __name__ == "__main__":
    main()
