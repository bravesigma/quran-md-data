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
- hallucination-probe
size_categories:
- 1K<n<10K
configs:
- config_name: sft
  data_files:
  - split: train
    path: training/sft.jsonl
- config_name: sft_eval
  data_files:
  - split: test
    path: training/eval/sft_eval.jsonl
- config_name: dpo
  data_files:
  - split: train
    path: training/dpo.jsonl
- config_name: dpo_eval
  data_files:
  - split: test
    path: training/eval/dpo_eval.jsonl
- config_name: hallucination_probe
  data_files:
  - split: test
    path: training/eval/hallucination_probe.jsonl
- config_name: sft_flat
  data_files:
  - split: train
    path: training/flat/sft_flat.jsonl
- config_name: sft_eval_flat
  data_files:
  - split: test
    path: training/flat/sft_eval_flat.jsonl
- config_name: dpo_flat
  data_files:
  - split: train
    path: training/flat/dpo_flat.jsonl
- config_name: dpo_eval_flat
  data_files:
  - split: test
    path: training/flat/dpo_eval_flat.jsonl
---

# quran.md dataset card

Canonical, cross-sectarian (Sunni canonical + Twelver Imami canonical) Quranic knowledge
base: **no recall, only extraction** — every quoted Arabic string is a verbatim substring
of a stored source file with sha256 provenance (`scripts/verify.py` fails the build on
any violation).

## Why explicit configs

The Hugging Face viewer guesses splits from folder names; that previously lumped
`training/eval/sft_eval.jsonl` and `training/eval/hallucination_probe.jsonl` into one
`test` split even though they have different row shapes, and it mis-read the flat
variants. The `configs` block above pins every training file to its own config so each
is read on its own schema. Defining `configs` also disables automatic data-file
detection for the rest of the repo (the `data/*.jsonl` shards are corpus plumbing, not
training splits).

## Contents

| Path | What |
|---|---|
| `raw/*.json` | per-verse canonical records (schema v2) |
| `raw/sources/` | verbatim upstream texts + sha256 (Tanzil XML, QAC v0.4, Arabic tafsir API responses + plain-text substrates, hadith/rijal page captures) |
| `data/words_[0-9]*.jsonl` | 77,429 word records: form/lemma/root/POS per `s:a:w` (Quranic Arabic Corpus 0.4, deterministic ingest) |
| `data/roots.json`, `data/lemma_index.json` | root/lemma indexes over the whole corpus |
| `data/commentary_units.jsonl` | tafsir commentary units (verbatim `quote_ar`, span, ayah citations, provenance) |
| `data/xref_edges.jsonl` | cross-reference graph: lexical (IDF-weighted shared root/lemma), exegetical (mufassir-cited), parallel-phrase; `relation` from a closed set; `review_status` exposed |
| `data/hadith.jsonl`, `data/narrators.jsonl`, `data/audits.jsonl` | rijal/audit MVP — per-criteria-set checks, no numeric trust score, `unresolved` is a valid state |
| `training/sft.jsonl` | grounded SFT train — 351 rows, split BY SURAH: surah 1 (7), 2 (55), 19 (98), 36 (83), 55 (78), 67 (30). Never split randomly. |
| `training/eval/sft_eval.jsonl` | held-out SFT eval — 32 rows: surah 6 (17), 9 (1), 14 (1), 60 (13) — the 6:74 "ab" hadith-grounded anti-hallucination cases stay held out |
| `training/dpo.jsonl` | DPO train — 308 rows (surah 2: 55, 19: 98, 36: 77, 55: 78), split BY SURAH, held-out eval in `training/eval/dpo_eval.jsonl`; chosen = grounded answers; rejected = REAL on-policy base-model outputs (glm-4-plus, no stored context supplied), never hand-written; `failure_mode` from a closed set, every label verified (deterministic substrate checks on every row + LLM judge with evidence-substring enforcement — judge coverage full on 283 rows; 25 surah-36 rows carry deterministic labels only, judge pending: the generation endpoint rate-limited hard during the 2026-12-04 Ya-Sin run — documented in `training/dpo_generation_report.json`, never hand-filled); 6 further Ya-Sin rows were dropped because no valid draft could be generated (same 429 outage, dropped with reason in the report — not synthesized); generation dates per row in `rejected_source`; see `training/dpo_generation_report.json` |
| `training/eval/dpo_eval.jsonl` | held-out DPO eval — 32 rows: surah 6 (17), 9 (1), 14 (1), 60 (13) — same held-out surahs as the SFT eval, so preference-behavior generalization is measured on the anti-hallucination set; rows moved verbatim from the generated 185 |
| `training/eval/hallucination_probe.jsonl` | 165 items (82 real / 83 labeled-fake): real citations verbatim-grounded in stored substrates; fakes are deterministic mutations (invented-tail, isnad cross-splice, wrong-root) asserted absent from every substrate; covers all 8 failure modes |
| `training/flat/*.jsonl` | derived flat variants (prompt/response as strings, JSON-stringified objects) for trainers that expect strings; regenerate with `scripts/flatten_training.py` |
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
6. DPO rejected answers are on-policy model outputs, not curated text; their content is
   NOT grounded by design (that is the point of the preference pair) — every claim of a
   failure mode is verified, but the rejected text itself must never be cited as data.

## Known gaps (see LICENSE_AUDIT.md §5)

- Al-Mizan Arabic: license-blocked (`exclude_until_resolved`). Majma' al-Bayan: INGESTED —
  300 Imami commentary units (Dar al-Ma'rifa edition via
  ar.lib.eshia.ir, v2 `td#book-page-content` extraction; inline edition footnotes kept and
  flagged; underlying text public domain, transcription use-with-notice, permission
  pending, removal pledged). Tafsir al-Qummi: INGESTED — 250 Imami commentary units
  (Najaf: Maktabat al-Huda 1387 AH/1967 edition via ar.lib.eshia.ir book 12015; page
  spans derived from the edition's own pericope TOC, with a content-grounded
  opt-in span extension for al-Mulk where the TOC's next-surah start page was
  off by one — the extend set is now PERSISTED in fetch_plan.json so later fetches
  cannot silently shrink a verified span; anchoring by bracketed quote or
  longest consecutive word-run under a nospace fold — the Najaf text interleaves Qummi's
  word-glosses between verse phrases; hamza-loose and opener-word passes method-flagged
  per unit; 103 verses without a matchable Qummi comment are listed in
  `raw/sources/tafsir_al_qummi/extraction_report.json` and carry NO unit — honest gap
  (2 of Al-Fatihah + 21 of al-Baqarah's 55 + 35 of Maryam's 98 + 23 of ar-Rahman's 78
  + 4 of al-Mumtahanah's 13 + 18 of al-Mulk's 30),
  verified genuine by a cache-only negative audit (`scripts/qummi_gap_audit.py`,
  artifact `raw/sources/tafsir_al_qummi/gap_audit.json`; 2026-12-04: the audit's own
  volume-resolution bug was fixed — pericope volume now carried from the TOC instead of
  a page-number threshold that mislabeled vol-2 pages 343/345/378 as vol 1): every
  pericope page the edition TOC assigns to a gap verse is in the cache (0 missing),
  25 have no pericope in the edition TOC at all, and for the other 78 the pericope
  substrate contains no >=12-char folded run of the verse text (ceiling: 3 words / 11
  chars = noise) — a single guarded exception exists: multi-word short-run anchors
  (>=3 verse words, >=11 folded chars, UNIQUE in the surah substrate) recovered 2
  genuine units (Qummi 55:27 Zayn al-Abidin hadith segment; 55:43 Abu Abdillah
  dual-address citation), flagged `short_run` per unit; any looser matcher would
  fabricate anchors, which the no-recall rule forbids;
  underlying text public domain, transcription use-with-notice, permission pending,
  removal pledged). Total KB: 1,696 commentary units = 1,146 Sunni (Tabari 380 +
  Ibn Kathir 383 + Qurtubi 383) + 550 Imami (300 Majma' + 250 Qummi).
- Sura 67 (al-Mulk) full-surah expansion (2026-12-04): 30 verses ingested through the
  same pipeline (api.quran.com Sunni tafsir pages; eshia Majma' vol 10 pp. 486-491
  located by ref-bisect `scripts/locate_majma_67.py`; eshia Qummi vol 2 pp. 378-379
  with content-grounded span extension). Unit coverage per verse: Tabari 30/30,
  Ibn Kathir 30/30, Qurtubi 30/30, Majma' 30/30, Qummi 12/30 (18 verses without a
  matchable Qummi anchor — honest gap, same reporting as above). SFT train grew
  160 -> 190; DPO NOT regenerated for the new verses (rejected sides require real
  on-policy base-model generation — a deliberate gap, not silently synthesized).
- Sura 55 (ar-Rahman) full-surah expansion (2026-12-04): 78 verses ingested through the
  same pipeline (api.quran.com Sunni tafsir pages; eshia Majma' vol 9 pp. 296-320,
  span pinned by page-header evidence p.296 "(55) سورة الرحمن" / p.321 "(56) سورة الواقعة";
  eshia Qummi vol 2 pp. 343-346 with content-grounded span extension). Unit coverage per
  verse: Ibn Kathir 78/78, Qurtubi 78/78, Tabari 75/78 (55:36, 55:51, 55:53 unavailable
  upstream — the by_ayah API index itself 404s for those keys; recorded, never worked
  around), Majma' 78/78 (unmatched short refrains merged with neighboring-verse
  discussion, flag carried per unit), Qummi 53/78 (25 verses without a matchable anchor
  — honest gap). SFT train grew 190 -> 268; DPO NOT regenerated for the new verses yet
  (rejected sides require real on-policy base-model generation).
- Sura 36 (Ya-Sin) full-surah expansion (2026-12-04): 83 verses ingested through the
  same pipeline (api.quran.com Sunni tafsir pages; eshia Qummi vol 2 pp. 211-218).
  Unit coverage per verse: Tabari 83/83, Ibn Kathir 83/83, Qurtubi 83/83, Qummi 53/83
  (30 verses without a matchable Qummi anchor — honest gap), Majma' 0/83 — the hosted
  edition does not carry vols 2/3/7/8 (verified 2026-12-04: every page under
  /86854/{2,3,7,8}/ is a redirect stub; see
  `raw/sources/tafsir_majma_albayan/coverage_note_surah_036.json`), so Ya-Sin's Majma'
  commentary is NOT retrievable from the registered source and was not worked around.
  SFT train grew 268 -> 351; DPO: 77 Ya-Sin rows kept on-policy + 25 rows with
  deterministic-only labels (judge pending, endpoint 429 outage) + 6 rows dropped
  (no valid draft) — all documented in `training/dpo_generation_report.json`.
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
- DPO coverage is per-verse only (308 kept verse-analysis prompts); rejected drafts that
  showed NO verifiable failure mode would be re-sampled once and dropped if still clean
  (see `training/dpo_generation_report.json` → `dropped`) rather than hand-written — in
  the current run zero rows were dropped: every on-policy draft had at least one verified
  failure. Judge classification of stance-level failure modes (biblical_backmapping,
  secular_reductionist_as_fact, sectarian_collapse, false_balance, ghayb_adjudication)
  is COMPLETE on every row whose draft was generated while the endpoint was healthy —
  judge coverage full on 283 of 308 kept rows; 25 surah-36 rows carry deterministic
  labels only (judge pending — 2026-12-04 endpoint 429 outage, honest state in
  `training/dpo_generation_report.json`, never hand-filled);
  surah-36 rows added 2026-12-04 (77 kept of 83 staged, 6 dropped for missing drafts);
  merged judge modes are evidence-substring enforced (a mode is stored only with a
  verbatim substring of the rejected text as evidence);
  citation-level modes (fabricated_hadith, wrong_root, fake_quote) are deterministically
  verified for ALL rows regardless.

## Attribution

See `NOTICE.md` (Tanzil, Quranic Arabic Corpus notices are mandatory in redistribution).
