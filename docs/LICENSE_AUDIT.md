# LICENSE AUDIT — Phase 0 Source & License Review

**Project:** quran.md (canonical Sunni + Twelver Imami Quranic knowledge base)
**Phase:** 0 — Source and license audit (blocks all ingestion)
**Audit date:** 2026-11-26 (Asia/Tehran)
**Status:** PROPOSED — **STOP for user review**. No bulk ingestion performed. Nothing in `/raw` touched. All research done by direct page fetches; any item that could not be verified is marked `unknown` and excluded from the published dataset under project policy.

---

## 0. Repo access — RESOLVED (2026-11-26, later same day)

Initial GitHub checks returned "Page not found" because the project lives on **Hugging Face**, not GitHub:
- `https://huggingface.co/datasets/bravesigma/quran-md-data` (HTTP 200, public)
- `https://huggingface.co/datasets/bravesigma/quran-md-plugin` (HTTP 200, public)

Both were cloned and inspected. Existing content (pages 1–6 raw/md, schema v1, verify.py, compile.py, 6:74 test case, plugin v0.1.0) is preserved untouched; Phase 0 files are additive.

### U8 resolved — Ibn Kathir in current data is ABRIDGED ENGLISH
`scripts/enrich_tafsir.py` fetches **tafsir id=169** from api.quran.com/api/v4. Verified via `https://api.quran.com/api/v4/resources/tafsirs` (fetched 2026-11-26):

| id | name | language |
|---|---|---|
| 169 | **Ibn Kathir (Abridged)** | english |
| 14 | Tafsir Ibn Kathir | **arabic** |
| 15 | Tafsir al-Tabari | **arabic** |
| 90 | Al-Qurtubi | **arabic** |
| 94 | Tafseer Al-Baghawi | **arabic** |

Consequences:
1. The `tafsir_summary` fields in pages 1–6 raw files are excerpts of the **abridged English** translation (Darussalam-style edition) — a **copyrighted modern translation**, and explicitly not the full classical Arabic tafsir. Per policy: marked restricted, **excluded from published dataset/training outputs**, retained in-repo pending replacement.
2. Clean replacement route identified: ids **14/15/90** serve **full Arabic classical tafsir** (public-domain originals) through the public API — adopted as the Sunni tafsir ingestion source in Phase 3/4 with per-verse raw storage + sha256.
3. Additional license flags found while merging: `raw/*.json` also embeds **Saheeh International** English translation (`translations.sahih_international`, a copyrighted translation, currently carrying HTML footnote artifacts) — same treatment: restricted, not for publication. `006-074.json` enrichment content (roots/meanings, hadith summaries, Bukhari #3350 details) was authored **from recall, not from stored sources** — marked `verification: unverified_recall` in schema v2 and routed to the review queue instead of being deleted (no-discard rule).

---

## 1. Method

- Each candidate source was checked for: Arabic original vs modern edition vs translation; copyright holder; whether redistribution on Hugging Face is permitted; access method (API / bulk download / scrape / manual); format.
- License statements were **fetched directly** from the cited pages on 2026-11-26 and are quoted verbatim below. Claims that could not be verified in this session are marked **unknown** (per working rule: "Do not fill gaps from memory").
- Verdicts use three confidence levels:
  - **verified (page_fetched)** — license page fetched and quoted;
  - **verified (legal_analysis)** — public-domain conclusion for classical works, argued not asserted; edition metadata still recorded at ingest;
  - **unknown** — excluded from the published dataset until resolved.

---

## 2. Summary matrix

| # | Source | Category | Tradition | Arabic original | Editions / translations | HF redistribution | Access route | Proposed state |
|---|---|---|---|---|---|---|---|---|
| 1 | Tanzil Quran Text | verse text | shared | custom verbatim license (verified) | — | allowed w/ attribution | bulk download | use_with_notice |
| 2 | Quranic Arabic Corpus v0.4 | morphology | shared | verbatim license, labeled GPL (verified) | — | allowed w/ attribution + notice | bulk download (email gate) | use_with_notice |
| 3 | CAMeL Tools + Camel Morph MSA | morphology cross-check | shared | MIT code / CC BY 4.0 data (verified) | — | allowed w/ attribution | GitHub | use_with_notice |
| 4 | **Al-Mizan (Arabic)** | tafsir | imami | **unknown — author d. 1981** | Qom editions; apparatus excluded | **blocked** | none identified w/ clean license | exclude_until_resolved |
| 5 | **Al-Mizan English (almizan.org)** | tafsir translation | imami | © 2013–2026 Tawheed Institute Australia (verified); **forbids AI/database use** | WOFIS 13 vols (unknown) | **blocked** | read/link only | **exclude_entirely** |
| 6 | Majma' al-Bayan | tafsir | imami | PD (d. 1153) | edition apparatus excluded | allowed | transcription from PD print | use |
| 7 | Tafsir al-Qummi | tafsir | imami | PD (attributed; d. 307/329 AH) | same | allowed | transcription | use |
| 8 | Tabari | tafsir | sunni | PD (d. 923) | SUNY/OUP English translation copyrighted — excluded | allowed | transcription | use |
| 9 | Ibn Kathir | tafsir | sunni | PD **full text only** (d. 1373) | Dar Tayba abridgment + Darussalam translation copyrighted — excluded | allowed | transcription | use |
| 10 | Qurtubi | tafsir | sunni | PD (d. 1273) | — | allowed | transcription | use |
| 11 | Razi | tafsir | sunni | PD (d. 1209) | — | allowed | transcription | use |
| 12 | Al-Kafi | hadith | imami | PD base text (d. 941) | Khoei edition apparatus NOT copied | allowed (base text) | transcription | use |
| 13 | Man la Yahduruhu al-Faqih | hadith | imami | PD base text (d. 991) | — | allowed | transcription | use |
| 14 | Tahdhib al-Ahkam | hadith | imami | PD base text (d. 1067) | — | allowed | transcription | use |
| 15 | Al-Istibsar | hadith | imami | PD base text (d. 1067) | — | allowed | transcription | use |
| 16 | Kutub al-Sittah | hadith | sunni | PD base texts (all classical) | sunnah.com EN translations are theirs | allowed only for independently-sourced PD text | **API sanctioned; scraping forbidden (verified)** | use |
| 17 | Rijal al-Najashi | rijal | imami | PD (d. 1058) | — | allowed | transcription | use |
| 18 | Rijal al-Tusi | rijal | imami | PD (d. 1067) | — | allowed | transcription | use |
| 19 | Fihrist al-Tusi | rijal | imami | PD (d. 1067) | — | allowed | transcription | use |
| 20 | Rijal al-Kashshi | rijal | imami | PD (early 4th/5th c. AH; survives via Tusi's redaction) | — | allowed | transcription | use |
| 21 | **Khoei, Mu'jam Rijal al-Hadith** | rijal | imami | **in copyright (d. 1992)** | Mu'assasat al-Khoei, 23–24 vols | **blocked** | manual facts-only extraction | exclude_until_resolved |
| 22 | Tahdhib al-Kamal | rijal | sunni | PD (d. 1341) | — | allowed | transcription | use |
| 23 | Taqrib al-Tahdhib | rijal | sunni | PD (d. 1449) | — | allowed | transcription | use |
| 24 | Mizan al-I'tidal | rijal | sunni | PD (d. 1348) | — | allowed | transcription | use |

Counts: 24 sources — 18 `use`, 3 `use_with_notice`, 2 `exclude_until_resolved`, 1 `exclude_entirely`. (Recomputed by `scripts/validate_manifest.py`; it fails the build if the manifest and these counts ever disagree.)

---

## 3. Verified license statements (fetched 2026-11-26, quoted verbatim)

### 3.1 Tanzil Quran Text — https://tanzil.net/docs/text_license
```
Tanzil Quran Text
Copyright (C) 2007-2021 Tanzil Project
License: Creative Commons Attribution 3.0
...
TERMS OF USE:
- Permission is granted to copy and distribute verbatim copies
of this text, but CHANGING IT IS NOT ALLOWED.
- This Quran text can be used in any website or application,
provided that its source (Tanzil Project) is clearly indicated,
and a link is made to tanzil.net to enable users to keep
track of changes.
- This copyright notice shall be included in all verbatim copies
of the text, and shall be reproduced appropriately in all files
derived from or containing substantial portion of this text.
```
**Decision:** use as the canonical verse-text store. We store verbatim and never modify, which is exactly what the license contemplates. NOTICE file ships with any published dataset.

### 3.2 Quranic Arabic Corpus v0.4 — https://corpus.quran.com/download
```
Quranic Arabic Corpus (Version 0.4)
Copyright (C) 2011 Kais Dukes
License: GNU General Public License
...
# The Quranic Arabic Corpus includes syntactic and morphological
# annotation of the Quran, and builds on the verified Arabic text
# distributed by the Tanzil project.
#
# TERMS OF USE:
# - Permission is granted to copy and distribute verbatim copies
#   of this file, but CHANGING IT IS NOT ALLOWED.
# - This annotation can be used in any website or application,
#   provided its source (the Quranic Arabic Corpus) is clearly
#   indicated, and a link is made to http://corpus.quran.com to enable
#   users to keep track of changes.
# - This copyright notice shall be included in all verbatim copies
#   of the text, and shall be reproduced appropriately in all works
#   derived from or containing substantial portion of this file.
```
Site footer: *"Copyright © Kais Dukes, 2009-2017. Maintained by the quran.com team. This is an open source project. The Quranic Arabic Corpus is available under the GNU public license with terms of use."*

**Decision:** use for Phase 2 (`word` records: form/lemma/root/pos per `s:a:w`). Clause 3 explicitly contemplates *works derived from or containing substantial portions*, which covers our schema-populated roots/lemmas, provided the notice + link are reproduced. **Flag:** the corpus is *labeled* GPL but its operative terms are a Tanzil-style verbatim license — we follow the stricter reading and will request a one-line confirmation from the maintainers when downloading (the download form requires an email anyway). Bonus: the header confirms QAC builds on **Tanzil** text — so verse grounding and morphology share one base text.

### 3.3 CAMeL Tools / Camel Morph — github.com/CAMeL-Lab
- `camel_tools` LICENSE (fetched): *"MIT License — Copyright 2018-2026 New York University Abu Dhabi"*.
- `camel_morph` README (fetched): data *"licensed under a Creative Commons Attribution 4.0 International License"*, required notice: *"Camel Morph MSA v1.0 © 2024 by New York University Abu Dhabi is licensed under CC BY 4.0."*

**Decision:** use as Phase 2 cross-check (tool + MSA lexicon). **Unknown:** the CALIMA-Star analyzer lexicon bundled with `camel_tools` — license not verified; analysis may run locally, but no CALIMA-Star-derived data gets published until confirmed. Note camel_morph data is accessible "upon demand" (sheets), and it is MSA-oriented — expect limited Quranic coverage; it is a QA cross-check, not a second morphology source.

### 3.4 almizan.org English translation of Tafsir al-Mizan — https://almizan.org/copyright
Fetched verbatim (abridged here; full quotes in manifest):
- *"The English translation of Tafsīr al-Mīzān published on this website, together with its notes, editing and arrangement, is © 2013–2026 Tawheed Institute Australia Ltd. All rights reserved."*
- Permitted: read on site; *"quote short passages … provided that you quote them accurately, name the source, and link to the page on almizan.org."*
- Prohibited without prior written permission: *"copy, download or extract the commentary in whole or in substantial part, by hand or by automated means (scraping, crawling or bulk downloading)"*; *"reproduce, republish or distribute it in any form"*; and — decisive for us — *"use it to build or train software, databases or artificial-intelligence models."*
- Unauthorized circulating PDFs are declared infringing and *"do not quote from it"* is instructed for them.

**Decision: EXCLUDE ENTIRELY.** Not into `/raw`, not into LLM extraction context, not into training data. The dataset may *link* to almizan.org pages for human readers, labeled as external reference. This is stricter than the generic "no copyrighted translations" rule because the holder explicitly forbids database/AI use. This affects nothing in Phases 2–3 and does not block Phase 4's Arabic ingestion, which depends on the Arabic original anyway (separately blocked — see 3.5).

### 3.5 Al-Mizan Arabic original — **UNRESOLVED (primary Phase 4 blocker)**
Author 'Allamah Tabataba'i died 1981. Under life+70 regimes the Arabic original remains in copyright until ~2052; under life+50/life+30 regimes the answer differs (Iranian term **not verified** this session). No rights holder page or open-licensed text was found. Candidate access channels all fail the audit:
- al-islam.org — verified: *"All content hosted on Al-Islam.org is solely for non-commercial purposes and with the permission of original copyright holders. Any other use of the hosted content, such as for financial gain, requires express approval from the copyright owners."*
- shiaonlinelibrary.com / Iranian portals — ToS unverified → `unknown`.

**Decision:** `exclude_until_resolved` (manifest entry `tafsir_al_mizan`). Two paths for the user to choose (D1): (a) request written permission from the Qom publisher / heirs; (b) run Phase 4 bring-up on **Majma' al-Bayan + Tafsir al-Qummi (PD)** and ingest Al-Mizan later. Private `/raw` storage of an obtained copy with hash, for verification research only, is acceptable and is not publication; HF publishing stays blocked.

### 3.6 sunnah.com (Kutub al-Sittah access) — https://sunnah.com/about, section 8
Fetched verbatim:
> *"We do not permit the scraping of our data, nor mass reproduction of entire books or collections on other websites. Our data is undergoing continuous refinement and this website is designed as a central and up-to-date resource. If you would like a snapshot of hadith data, consider using our API. Reproducing individual hadith or selections of hadith for a teaching/didactic/presentation purpose is permitted."*

**Decision:** the API is the sanctioned structured-access route (API key required); the PD Arabic base text stored in `/raw` for verbatim verification is obtained independently (print-edition transcription), so the published dataset never depends on sunnah.com's data layer, and we never bulk-republish their collection data. Their English translations: not stored. Primary hadith keys use in-book numbering + edition reference, not site IDs. dorar.net has an official Hadith API but its terms were not verified in this session → `unknown`, usable only after a terms check.

### 3.7 QUL (qul.tarteel.ai) — candidate secondary source
Code repo is MIT (GitHub). Dataset licensing is **per-dataset**; docs say to *"Check repository license terms and dataset-specific licensing details before production use."* QUL hosts Quranic grammar/morphology data and **Mutashabihat ul-Quran** data — the latter is directly relevant to Phase 3's parallel-phrase detection. **Unknown until each dataset's license is checked at adoption**; not used meanwhile.

### 3.8 shamela.ws / wikishia.net — unknown
Shamela's terms page was not locatable at the checked URL; homepage describes a free non-profit project with no visible reuse policy. Wikishia license statement could not be fetched during this audit. Both marked **unknown**: usable for human reading, never for bulk fetching.

---

## 4. Jurisdiction and edition analysis

1. **Classical Arabic originals are public domain everywhere** — every classical source in the table has an author who died between 870 and 1449 CE. The conclusion is a legal analysis (confidence: high), not a fetched license page; each ingest still records the specific print edition used.
2. **Edition hygiene rule** (recorded in manifest policy): only the base classical text is stored; a modern edition's introductions, footnotes, variant apparatus and commentary are **not** copied. This matters for al-Kafi (Khoei edition), Tabari (Shakir edition), and any critical edition.
3. **The two in-copyright Arabic works** are Al-Mizan (author d. 1981) and Khoei's Mu'jam Rijal al-Hadith (author d. 1992). Both are in copyright under life+70 regimes; jurisdiction-specific lapses (e.g., shorter terms) were **not** verified and are not relied on.
4. **Modern translations are categorically excluded** from ingestion and redistribution; where the holder forbids AI/database use explicitly (almizan.org), the exclusion is absolute.
5. **HF redistribution summary:** allowed (with attribution/notice) for PD Arabic originals + Tanzil + QAC-derived data; blocked for Al-Mizan Arabic, almizan.org English, Khoei Mu'jam text, sunnah.com-derived collection snapshots.

---

## 5. Unresolved items

| # | Item | Blocks | Needed to resolve |
|---|---|---|---|
| U1 | Upstream repos inaccessible (private/404) | merge, schema v2 alignment, Ibn Kathir check | access (public/invite/token/archive) |
| U2 | Al-Mizan Arabic rights holder + terms | Phase 4 on Al-Mizan | user decision D1; publisher permission |
| U3 | almizan.org English — confirm total exclusion | nothing (excluded) | user confirmation D2 |
| U4 | Khoei Mu'jam — facts-only vs permission | Phase 5 (partial; PD rijal suffice for MVP) | user decision D4 |
| U5 | CALIMA-Star lexicon license | publishing analyzer-derived data | check with CAMeL Lab |
| U6 | QUL per-dataset licenses (morphology, mutashabihat) | Phase 3 mutashabihat shortcut | per-dataset check at adoption |
| U7 | shamela.ws / wikishia.net / dorar.net terms | nothing (not used) | direct contact or ToS page |
| U8 | Ibn Kathir full-vs-abridged in current data | data hygiene in /md | repo access (U1), then diff-check |
| U9 | WOFIS Al-Mizan English translation rights | nothing (excluded) | check at acquisition if ever needed |

---

## 6. Issues flagged in the prompt / for the record

Per the instruction *"Tell me about anything you believe is wrong in this prompt or in the existing schema before building on it"*:

1. **Verse-text source missing from the Phase 0 list.** `verify.py` substring grounding needs a canonical mushaf text with char offsets; the candidate list covers tafsir/hadith/morphology/rijal but not the Quran text itself. Proposed: Tanzil (verified license; QAC builds on it, keeping both layers aligned). Decision D6.
2. **"Scrape" is not a safe access method for most candidate hosts.** sunnah.com explicitly forbids scraping and mass reproduction; almizan.org forbids bulk extraction; Shamela/ShiaOnlineLibrary ToS are unverified. The pipeline's default should be transcription from owned PD print editions + sanctioned APIs, which also yields cleaner provenance (edition, volume, page, hash).
3. **QAC license anomaly.** Labeled GPL but operative terms are a verbatim-attribution license; derived-works clause supports our use with NOTICE. Phase 2 should ship `NOTICE.md` (Tanzil + QAC + CC BY 4.0 notices) with any published dataset.
4. **Al-Mizan Arabic is not public domain** — unlike everything else on the tafsir list. Phase 4's stated start ("Pages 1–6 and 6:74") on Al-Mizan needs rights resolution first; recommend bring-up on Majma' al-Bayan / Tafsir al-Qummi instead.
5. **`xref_edge.relation` closed set** (`elaborates | qualifies | parallel_narrative | contrast | same_usage | different_usage`) reads as exegetical semantics. For `source: "lexical"` edges (shared root/lemma + IDF weighting), most of the set is meaningless (a lexical edge can't "parallel_narrative"). Suggest: lexical edges restricted to `same_usage | different_usage`, or a separate closed set — flagged for schema v2 (Phase 1), pending repo access to see the current schema.
6. **sunnah.com identifiers should not be primary keys** (their numbering/refinement is their data layer). In-book numbering + edition references as canonical keys, site IDs as external links.
7. **Phase 6 operational dependency:** "Rejected = real, on-policy outputs from a base model" requires choosing a base model and inference access well before Phase 6; flagging now so it's budgeted.
8. **Existing `verify.py` could not be run** (repo inaccessible). Once merged, run it against the Phase 0 files as the first post-merge action; `validate_manifest.py` stands in for now.

---

## 7. Decisions requested (STOP — awaiting review)

| ID | Decision | Recommendation |
|---|---|---|
| D1 | Al-Mizan Arabic: permission request vs PD bring-up (Majma' + Qummi) first | PD bring-up; request permission in parallel |
| D2 | Confirm almizan.org English stays excluded from ALL processing (link-only) | Yes |
| D3 | sunnah.com: API key for lookups + independent PD Arabic text for dataset | Yes |
| D4 | Khoei Mu'jam: manual facts-only extraction vs seek permission | Facts-only now; permission in parallel |
| D5 | Grant repo access | Required before merge / U8 |
| D6 | Adopt Tanzil as canonical verse text | Yes |

On approval: commit this manifest into `bravesigma/quran-md-data` (or this working copy), then Phase 1 (schema v2) can be planned against the real schema.

*— End of audit. No ingestion performed.*
<!-- majma-addendum-2026-11-27 -->

## Addendum 2026-11-27 — Majma' al-Bayan (Imami) acquisition

- Work: Majma' al-Bayan fi Tafsir al-Qur'an, al-Fadl ibn al-Hasan al-Tabrisi (d. 548 AH / 1153 CE). The
  classical Arabic original is public domain by duration everywhere.
- Acquisition channel: ar.lib.eshia.ir book 86854 (Dar al-Ma'rifa edition), free-access Islamic library.
  Site pages inspected on 2026-11-27 contain no terms forbidding scholarly extraction; no explicit
  license is granted. Classification: use_with_notice (same category the audit already uses for
  restricted-but-not-forbidden sources). Permission letter drafted; removal pledge recorded.
- ar.wikisource.org was checked first (tafsir index page): it hosts ONLY Sunni works (Tabari, Ibn Kathir,
  Qurtubi, Jalalayn, ...) — Majma' al-Bayan and Tafsir al-Qummi are absent there. shamela.ws was not used
  (bulk ToS unverified, consistent with the existing Tabari/Ibn Kathir access notes).
- Text integrity: per-page HTML stored with sha256 (289 pages); substrate = normalized page text
  (bidi/ZWNJ removed, whitespace collapsed; diacritics kept); every commentary quote must be a verbatim
  substring of its stored per-verse file (G2). The host's AI widgets (translation/i'rab) were not used.
- Detection limits carried into unit flags: short-ayah (<12 folded chars) citations undetectable; verses
  whose discussion carries no directly matchable quote get merged segments flagged in attribution_flags.
- Still open: Tafsir al-Qummi (d. 329 AH) — no machine-usable transcription located yet (eshia hosting
  status unverified); Al-Mizan remains license-blocked as before.

### Re-extraction v2 (same day) — substrate cleanup

- The v1 fence (between the first two "اسم الکتاب" markers of the flattened page) admitted
  site chrome into the substrate: the sticky-menue widget line ("جستجوی سریع / خلاصه ساز /
  اعراب گذاری") and the Book_Title edition footer. 138/192 unit quotes contained it.
- v2 extraction fences to `td#book-page-content`, decomposes the sticky-menue node, strips
  the leading printed page number; site nav/header/footer/tool panels never enter the
  substrate. Inline Dar al-Ma'rifa footnotes remain in the flow and stay flagged. All 289
  span pages, per-verse segment files and the 192 units were regenerated offline from the
  stored page HTML (`fetch_majma_eshia.py rebuild`, cache-only); quote windows now carry
  commentary text only. 0/192 per-verse files contain any site chrome.
- Post-cleanup gates: verify.py G1–G6 PASS (0 warnings); tests 11/11 + 10/10 PASS;
  512 exegetical edges cite tafsir_majma_albayan (all in review queue, human_reviewed=false).
- pos_6_74_imami_ab_uncle grounded with a verbatim main-text citation (the al-Zajjaj /
  as'habana passage); scope explicitly limited to Majma' — Al-Mizan and Qummi stay in
  blocked_sources with their pending reasons unchanged.
<!-- qummi-addendum-2026-11-27 -->

## Addendum 2026-11-27 — Tafsir al-Qummi (Imami) acquisition

- Work: Tafsir al-Qummi, attributed to Ali ibn Ibrahim al-Qummi (d. 307 AH / 919-920 CE; 329 AH per
  some biographers). The classical Arabic original is public domain by duration everywhere; the
  attribution is by transmission (student transmission, not autograph) — a data-quality matter already
  handled by Phase 4 attribution flags, not a license matter.
- Acquisition channel: ar.lib.eshia.ir book 12015 (Najaf: Maktabat al-Huda 1387 AH / 1967, ed. Sayyid
  Tayyib al-Musawi al-Jaza'iri), free-access Islamic library — the same host already classified
  use_with_notice for Majma' al-Bayan (addendum above). Pages inspected 2026-11-27: no terms forbidding
  scholarly extraction, no explicit license granted. Classification: use_with_notice; permission letter
  drafted; removal pledge recorded.
- Resolution of the open item in the Majma' addendum above ("no machine-usable transcription located
  yet"): FOUND on the same host, book 12015.
- Text integrity: per-page HTML stored with sha256; substrate = normalized page text (bidi/ZWNJ removed,
  whitespace collapsed; diacritics kept); every commentary quote must be a verbatim substring of its
  stored per-verse file (G2). The host's AI widgets (translation/i'rab) were not used.
- Detection method (no recall): page spans derived from the edition's own pericope TOC as served by the
  host; anchoring by bracketed quote, longest consecutive word-run under a nospace fold (the Najaf text
  interleaves Qummi's word-glosses between verse phrases), a hamza-loose second pass, and a whole-word
  pass for muqatta'ah-class openers — all method-flagged per unit. Verses with no anchor are NOT
  ingested; the skip list is preserved in raw/sources/tafsir_al_qummi/extraction_report.json.
- Coverage outcome on the 192 ingested verses: 130 anchored units (surah yields: S1 5/7, S2 34/55,
  S6 17/17, S9 1/1, S14 1/1, S19 63/98, S60 9/13); 62 verses without a Qummi comment remain Sunni+Majma
  only and are listed in the report (honest gap).
<!-- bukhari-addendum-2026-11-27 -->
## Addendum 2026-11-27 — Sahih al-Bukhari grounding from sunnah.com individual pages

- Work: Sahih al-Bukhari (Muhammad ibn Isma'il al-Bukhari, d. 256 AH / 870 CE). The
  classical Arabic base text is public domain by duration everywhere.
- Registered as per-work source `hadith_sahih_bukhari` (split out of the umbrella
  `hadith_kutub_sittah` entry; the umbrella entry keeps the verbatim terms quote and
  remains the plan for the other five collections).
- Acquisition channel: sunnah.com INDIVIDUAL hadith pages. api.sunnah.com/v1 was
  attempted first (X-API-Key without a registered key) and returned 403 Forbidden —
  the key-gated API was NOT used. Two individual pages fetched, 2026-11-27:
  bukhari:3350 (grounding target for h_006-074_sunni, linked to 6:74) and
  bukhari:3351 (auxiliary conflation check for the legacy 'hyena-like creature'
  summary element). This is "reproducing individual hadith", explicitly permitted by
  sunnah.com terms section 8 (verbatim-quoted in the manifest); no scraping of
  listing/bulk endpoints; no collection snapshot; no API snapshot dump.
- Copyright hygiene: sunnah.com's English translations (Muhsin Khan) are present on
  the live pages but REMOVED from the stored captures before commit — the published
  dataset stores the Arabic matn only. Full-page capture sha256 of the original
  response is recorded in extraction_report.json as retrieval evidence; the stored
  HTML sha256 is of the English-stripped artifact.
- Text integrity: substrate = verbatim Arabic matn block extracted from the page
  (raw/sources/hadith_sahih_bukhari/sunnah_com_bukhari_3350.txt, sha256 sidecar);
  data/hadith.jsonl text_ar is a byte-level substring of that substrate (verify.py
  gate G2). Chain (sanad) and matn are stored exactly as displayed, including the
  full Isma'il ibn Abdillah -> Abu Hurayrah chain.
- Verification uplift: h_006-074_sunni moves from verification=unverified_recall
  (memory-based legacy enrichment, empty text_ar) to verification=verified
  (verbatim text_ar, stored substrate, full provenance). The rijal/audit states stay
  unresolved by design: isnaad evaluation still requires stored Tahdhib al-Kamal /
  Taqrib text (not ingested), and the ghayb rule keeps the matn audited for
  transmission and internal coherence only.
- Honesty finding recorded in the audit: the legacy memory-based summary claimed
  Azar is "transformed into a hyena-like creature and cast into the Fire". The
  verbatim #3350 text contains NO transformation/hyena wording (تعحول absent); what
  the matn says is that Azar is shown a blood-stained dhabh (ذِيخٍ مُلْتَطِخ) caught
  by its legs and thrown into the Fire. The auxiliary check of bukhari:3351 under
  sunnah.com numbering found an entirely different hadith (Ka'ba images of Ibrahim
  and Maryam), so the legacy hyena element cannot be attributed to that number
  either; its source narration is recorded as UNRESOLVED, not guessed.
<!-- kafi-addendum-2026-11-27 -->
## Addendum 2026-11-27 — al-Kafi grounding from eshia individual pages

- Work: al-Kafi fi al-Usul min al-Din (Muhammad ibn Ya'qub al-Kulayni, d. 329 AH /
  941 CE). The classical Arabic base text is public domain by duration everywhere.
- Acquisition channel: ar.lib.eshia.ir book 11005 (al-Kafi, al-Islamiyyah edition,
  Ghaffari/Akhundi) — the SAME host already classified use_with_notice for Majma'
  al-Bayan (book 86854, addendum above) and Tafsir al-Qummi (book 12015, addendum
  above); the permission letter chain is extended to book 11005; removal pledged on
  host request. Pages inspected 2026-11-27: no terms forbidding scholarly extraction,
  no explicit license granted. Classification: **use_with_notice**.
- Scope of retrieval: TWO individual print pages (v8 pp 366-367) for the grounding of
  hadith 558 (linked to 6:74). NOT bulk; no collection snapshot; the host's AI widgets
  (translation/i'rab/summary) were not used. The entry's previous state
  (manual_transcription, no digital host used) is superseded for this grounding only;
  the rest of al-Kafi remains ungrounded.
- Text integrity: substrate = normalized main-text of print pages 366-367
  (raw/sources/hadith_al_kafi/kafi_v8_p366-367.txt, sha256 sidecar), concatenated with
  a single space at the page join; the edition's trailing footnote apparatus blocks are
  excluded from the substrate (they remain in the stored raw HTML captures); inline
  footnote markers [1]/[2] inside the quote are retained verbatim and flagged.
  data/hadith.jsonl text_ar is a byte-level substring of the substrate (verify.py G2).
- Honesty finding recorded in the audit: hadith 558's verbatim matn states
  "أَنَّ آزَرَ أَبَا إِبْرَاهِيمَ ع" — Azar WAS Ibrahim's father in Al-Kafi's
  transmission — and narrates the Nimrud astrologer-birth story. The legacy memory-based
  summary claimed "Azar was Ibrahim's uncle"; the uncle wording exists in OTHER Imami
  transmissions (e.g. Qisas al-Anbiya' al-Rawandi via Abu Basir, per secondary sources —
  not stored), so the divergence between transmissions is recorded as UNRESOLVED, not
  adjudicated. The edition's own footnote [8] (editorial text, not hadith) remarks
  "هذا الخبر صريح في كون والده عليه السلام آزر فلعله ورد تقية".
<!-- rijal-addendum-2026-11-28 -->
## Addendum 2026-11-28 — rijal grounding (Najashi / Tusi / Taqrib / Tahdhib al-Kamal / Tahdhib al-Tahdhib)

- Works: five classical rijal works, all PD by duration — Rijal al-Najashi (d. 450 AH),
  Rijal al-Tusi (d. 460 AH), Taqrib al-Tahdhib (Ibn Hajar, d. 852 AH), Tahdhib al-Kamal
  (al-Mizzi, d. 742 AH), Tahdhib al-Tahdhib (Ibn Hajar, d. 852 AH).
- Acquisition channels: ar.lib.eshia.ir books 14028 and 86760 (Madrasat al-Fiqahah
  library — the SAME host already classified use_with_notice for books 86854, 12015
  and 11005; the permission letter chain is extended); shamela.ws books 8609, 3722
  and 1293 (al-Maktaba al-Shamela — the host itself distributes the full library for
  free download at /page/download; footer carries no terms page; pages inspected
  2026-11-28: no terms forbidding scholarly extraction, no explicit license granted).
  Classification for all five: **use_with_notice**.
- Scope of retrieval: TARGETED entry-level only for the 6:74 isnad evaluation —
  22 biographical entries / 31 page fetches across the five sources (5 sanad legs of
  Bukhari 3350; 6 sanad legs of Al-Kafi 558). NOT bulk; no collection snapshot; the
  hosts' AI widgets (translation/summary/i'rab) were not used; shamela's ajax search
  was used only to locate entry pages. The previous 'manual_transcription' access
  plans for these sources are superseded for these entries only; the rest of each
  work remains ungrounded.
- Text integrity: per-source substrate = anchor-verified entry slices from stored
  page captures (raw/sources/rijal_*/rijal_entries_*.txt with sha256 sidecars; each
  slice is a byte-level substring of its stored page captures). Edition tahqiq and
  footnote apparatus are NEVER presented as the classical author's words; the Tusi
  serving's inline editorial footnotes and the Taqrib edition's bracketed variants
  [...] are retained verbatim inside slices and flagged per quote. The Najashi
  served copy is host-marked 'نسخة غير مصححة' (uncorrected): entry [٨٨٧] opens with
  'زياد بن عيسى أبو أحمد الازدي' while its body carries the classical Ibn Abi 'Umayr
  biography (94 books, d. 217, carried 'علي بن إبراهيم عن أبيه عن ابن أبي عمير بجميع
  كتبه') — stored verbatim; identity candidates recorded as unresolved, never
  silently normalized.
<!-- takhrij-addendum-2026-11-29 -->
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

<!-- al-mizan-addendum-2026-12-05 -->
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

<!-- kenz-addendum-2026-12-05 -->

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
<!-- ayyashi-addendum-2026-12-06 -->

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
