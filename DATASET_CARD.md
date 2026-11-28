---
license: mit
task_categories:
- text-generation
- question-answering
language:
- ara
- eng
tags:
- quran
- tafsir
- hadith
- isnad
- morphology
- islamic-studies
- llm-training
- sft
- dpo
size_categories:
- 1K<n<10K
---

# quran.md dataset card

Canonical, cross-sectarian (Sunni canonical + Twelver Imami canonical) Quranic knowledge
base: **no recall, only extraction** — every quoted Arabic string is a verbatim substring
of a stored source file with sha256 provenance (`scripts/verify.py` fails the build on
any violation).

## Contents

| Path | What |
|---|---|
| `raw/*.json` | per-verse canonical records (schema v2) |
| `raw/sources/` | verbatim upstream texts + sha256 (Tanzil XML, QAC v0.4, Arabic tafsir API responses + plain-text substrates) |
| `data/words_[0-9]*.jsonl` | 77,429 word records: form/lemma/root/POS per `s:a:w` (Quranic Arabic Corpus 0.4, deterministic ingest) |
| `data/roots.json`, `data/lemma_index.json` | root/lemma indexes over the whole corpus |
| `data/commentary_units.jsonl` | tafsir commentary units (verbatim `quote_ar`, span, ayah citations, provenance) |
| `data/xref_edges.jsonl` | cross-reference graph: lexical (IDF-weighted shared root/lemma), exegetical (mufassir-cited), parallel-phrase; `relation` from a closed set; `review_status` exposed |
| `data/hadith.jsonl`, `data/narrators.jsonl`, `data/audits.jsonl` | rijal/audit MVP — per-criteria-set checks, no numeric trust score, `unresolved` is a valid state |
| `training/sft.jsonl`, `training/eval/*` | grounded SFT (split **by surah**), hallucination probe (real + labeled-fake citations) |
| `training/dpo.jsonl` | chosen = grounded answers; rejected side gated on real on-policy model outputs |
| `schema/*.json` | JSON Schema v2.0.0 (verse, word, commentary_unit, xref_edge, hadith, narrator, audit, sources) |
| `sources/manifest.json` | 28-source license/access audit — license-unknown sources are excluded from published data |
| `NOTICE.md` | attribution notices required by upstream licenses |
| `docs/LICENSE_AUDIT.md` | full license audit with verbatim license quotes and unresolved items |

## Grounding guarantees

1. `quote_ar` fields are verbatim substrings of stored substrates (gate G2).
2. `corpus_verified` morphology claims must match `data/words_*.jsonl` (gate G3/G4).
3. Lexical edges may only use `same_usage | different_usage` once accepted (gate G5).
4. Cross-sectarian disagreement is stored as `positions[]` with per-citation verification
   states — never adjudicated.
5. Hadith audits never collapse evaluations into one score; ghayb/eschatological claims
   are audited for transmission and internal coherence only. Composite isnaad
   determinations conclude ONLY on stored hadith-specific takhrij (phase5-takhrij:
   Bukhari #3350 sunni_classical 'passes' on compiler-condition admission + Ibn Hajar's
   Fath al-Bari defense; Al-Kafi al-Rawda 558 imami_classical 'passes' on al-Majlisi's
   Mir'at j26 grading 'حسن' + grounded biographical layer — identity candidates stay
   unmerged; qualifications recorded in the audits).

## Known gaps (see LICENSE_AUDIT.md §5)

- Al-Mizan Arabic: license-blocked (`exclude_until_resolved`). Majma' al-Bayan: INGESTED —
  192 Imami commentary units over the 192-verse KB (Dar al-Ma'rifa edition via
  ar.lib.eshia.ir, v2 `td#book-page-content` extraction; inline edition footnotes kept and
  flagged; underlying text public domain, transcription use-with-notice, permission
  pending, removal pledged). Tafsir al-Qummi: INGESTED — 130 Imami commentary units
  (Najaf: Maktabat al-Huda 1387 AH/1967 edition via ar.lib.eshia.ir book 12015; page
  spans derived from the edition's own pericope TOC; anchoring by bracketed quote or
  longest consecutive word-run under a nospace fold — the Najaf text interleaves Qummi's
  word-glosses between verse phrases; hamza-loose and opener-word passes method-flagged
  per unit; 62 verses without a matchable Qummi comment are listed in
  `raw/sources/tafsir_al_qummi/extraction_report.json` and carry NO unit — honest gap;
  underlying text public domain, transcription use-with-notice, permission pending,
  removal pledged). Total KB: 898 commentary units = 576 Sunni + 322 Imami (192 Majma'
  + 130 Qummi).
- Kutub al-Sittah / Kutub al-Arba'a base texts pending sanctioned ingestion (only
  individual hadith pages + targeted commentary windows are stored, per-license-route).
- phase5-takhrij (2026-11-29): hadith-specific classical takhrij STORED for the two
  6:74-linked hadiths — Fath al-Bari (Ibn Hajar d. 852 AH, shamela.ws book 1673,
  windows j6 386-391 + j8 499-503) and Mir'at al-'Uqul (al-Majlisi d. 1110 AH,
  ar.lib.eshia.ir book 71429 j26 548-551); plus Bukhari #4768/#4769 individual pages.
  Legacy 'hyena-like creature' element resolved to Ibn Hajar's quoted variant routes
  ('فيَمسخُ اللهُ أباهُ ضَبعًا' / 'صُورةِ ضِبعانَ') + the lexical note 'ذَكرُ الضِّباعِ';
  the Ghaffari footnote[8] remark traced to Majlisi's own words. al-Khoei's Mu'jam
  Rijal al-Hadith remains manifest-blocked (in-copyright).
- DPO negative responses pending real on-policy base-model generation.

## Attribution

See `NOTICE.md` (Tanzil, Quranic Arabic Corpus notices are mandatory in redistribution).
