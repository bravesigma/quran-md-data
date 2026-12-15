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
| `training/sft.jsonl` | grounded SFT train — 1,648 rows, split BY SURAH: surah 1 (7), 2 (55), 3 (200), 4 (176), 19 (98), 36 (83), 55 (78), 67 (30), 71 (28), 72 (28), 76 (31, session 18), 77 (50, session 19), 78 (40, session 20), 79 (46, session 21), 80 (42, session 22), 81 (29, session 23), 82 (19, session 24), 83 (36, session 25), 84 (25, session 26), 85 (22, session 27), 86 (17, session 28), 87 (19, session 29), 88 (26, session 30), 89 (30, session 31), 90 (20, session 32), 91 (15, session 33), 92 (21, session 34), 93 (11, session 35), 94 (8, session 36), 95 (8, session 37), 96 (19, session 38), 97 (5, session 39), 98 (8, session 40), 99 (8, session 41), 100 (11, session 42), 101 (11, session 43), 102 (8, session 44), 103 (3, session 45), 104 (9, session 46), 105 (5, session 47), 106 (4, session 48), 107 (7, session 49), 108 (3, session 50), 109 (6, session 51), 110 (3, session 52), 111 (5, session 53), 112 (4, session 54), 114 (6, session 56 — THE COMPLETE QURAN), 5 (120, session 57 — post-tail gap-fill begins), 7 (100, session 58 — the first partial-scope surah, 7:1-100 of 206). Never split randomly. |
| `training/eval/sft_eval.jsonl` | held-out SFT eval — 32 rows: surah 6 (17), 9 (1), 14 (1), 60 (13) — the 6:74 "ab" hadith-grounded anti-hallucination cases stay held out |
| `training/dpo.jsonl` | DPO train — 364 rows (surah 2: 55, 19: 98, 36: 77, 55: 78, 71: 28, 72: 28), split BY SURAH, held-out eval in `training/eval/dpo_eval.jsonl`; chosen = grounded answers; rejected = REAL on-policy base-model outputs (glm-4-plus, no stored context supplied), never hand-written; `failure_mode` from a closed set, every label verified (deterministic substrate checks on every row + LLM judge with evidence-substring enforcement — judge coverage FULL on all 364 rows: the single outage-pending row 72:28 (2026-12-05 endpoint degradation mid-sweep, 18 failed attempts incl. a trivial-prompt probe) was purged and re-judged to FULL the same day once the endpoint recovered, per the sweep protocol; earlier the 25 surah-36 backlog rows from the 2026-12-04 endpoint 429 outage were re-judged after endpoint recovery, with 5 stale `__ERROR__` batch entries purged and re-judged; the outage history stays documented in `training/dpo_generation_report.json`, never hand-filled); 6 Ya-Sin rows were dropped because no valid draft could be generated (same 429 outage, dropped with reason in the report — not synthesized); generation dates per row in `rejected_source`; see `training/dpo_generation_report.json` |
| `training/eval/dpo_eval.jsonl` | held-out DPO eval — 32 rows: surah 6 (17), 9 (1), 14 (1), 60 (13) — same held-out surahs as the SFT eval, so preference-behavior generalization is measured on the anti-hallucination set; rows moved verbatim from the generated pool (402 rows generated to date) |
| `training/eval/hallucination_probe.jsonl` | 228 items (115 real / 113 labeled-fake): real citations verbatim-grounded in stored substrates with an even per-work spread (round-robin fill fixed the old alphabetical sweep that gave 99/112 to Qummi); fakes are deterministic mutations (invented-tail, isnad cross-splice, wrong-root) asserted absent from every substrate; covers all 8 failure modes |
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

- Al-Mizan Arabic: INGESTED as a third Imami witness under a jurisdiction-limited
  public-domain analysis (`use_with_notice` — see the Al-Mizan bullet below; the
  English translation stays excluded). Majma' al-Bayan: INGESTED —
  439 Imami commentary units (Dar al-Ma'rifa edition via
  ar.lib.eshia.ir, v2 `td#book-page-content` extraction; inline edition footnotes kept and
  flagged; underlying text public domain, transcription use-with-notice, permission
  pending, removal pledged; 2026-12-08: +83 surah-36 Ya-Sin units — vol 8 pp.646-680,
  TOC-pinned يس 646 / الصافات 681, 57 bracketed-anchored + 26 merged-with-neighbor honest
  flags; the 2026-12-04 vol-8 stub audit superseded — the tail serves content again,
  resolution recorded in `raw/sources/tafsir_majma_albayan/coverage_note_surah_036.json`). Tafsir al-Qummi: INGESTED — 263 Imami commentary units
  (Najaf: Maktabat al-Huda 1387 AH/1967 edition via ar.lib.eshia.ir book 12015; page
  spans derived from the edition's own pericope TOC, with a content-grounded
  opt-in span extension for al-Mulk where the TOC's next-surah start page was
  off by one — the extend set is now PERSISTED in fetch_plan.json so later fetches
  cannot silently shrink a verified span; anchoring by bracketed quote or
  longest consecutive word-run under a nospace fold — the Najaf text interleaves Qummi's
  word-glosses between verse phrases; hamza-loose and opener-word passes method-flagged
  per unit; 148 verses without a matchable Qummi comment are listed in
  `raw/sources/tafsir_al_qummi/extraction_report.json` and carry NO unit — honest gap
  (2 of Al-Fatihah's 7 + 21 of al-Baqarah's 55 + 35 of Maryam's 98 + 30 of Ya-Sin's 83
  + 23 of ar-Rahman's 78 + 4 of al-Mumtahanah's 13 + 18 of al-Mulk's 30 + 15 of an-Nuh's 28),
  verified genuine by a cache-only negative audit (`scripts/qummi_gap_audit.py`,
  artifact `raw/sources/tafsir_al_qummi/gap_audit.json`; 2026-12-04: the audit's own
  volume-resolution bug was fixed — pericope volume now carried from the TOC instead of
  a page-number threshold that mislabeled vol-2 pages 343/345/378 as vol 1): every
  pericope page the edition TOC assigns to a gap verse is in the cache (0 missing),
  36 have no pericope in the edition TOC at all, and for the other 112 the pericope
  substrate contains no >=12-char folded run of the verse text (ceiling: 3 words / 11
  chars = noise) — a single guarded exception exists: multi-word short-run anchors
  (>=3 verse words, >=11 folded chars, UNIQUE in the surah substrate) recovered 2
  genuine units (Qummi 55:27 Zayn al-Abidin hadith segment; 55:43 Abu Abdillah
  dual-address citation), flagged `short_run` per unit; any looser matcher would
  fabricate anchors, which the no-recall rule forbids;
  underlying text public domain, transcription use-with-notice, permission pending,
  removal pledged). 2026-12-05 (Phase 4c): 117 of the anchor-failure ayat were
  RECOVERED via merged pericope-bounded segments (`scripts/recover_qummi_merged.py`,
  the fetch_al_mizan_eshia merged-segment precedent applied to Qummi) — eligibility
  is bounded by the edition's own TOC (only "TOC lists a pericope" ayat), every unit
  carries the honest merged flag, and the 37 verses with NO TOC pericope at all stay
  honest gaps; Qummi units 285 -> 402. Session 18 (2026-12-09) extended the
  same machinery to surahs 3 (180/200: 152 anchored + 28 merged, 20 no-TOC
  honest gaps), 4 (169/176: 155 anchored + 14 merged, 7 honest gaps) and
  76 (23/31: 16 anchored + 7 merged, 8 honest gaps) — Qummi 402 -> 774,
  the first Qummi coverage of surahs 3/4 in the dataset. Session 20
  (2026-12-09) onboarded surah 78: the TOC-driven plan alone gave span 401-401
  (12/40 anchored) — the new opt-in QUMMI_SPAN_OVERRIDES machinery (evidence-
  commented, exact codepoint-escaped head-line cut needle, loud-fail if the
  needle is absent) extended the span to 401-402 with a cut at the An-Nazi'at
  head line mid-p.402: 18/40 anchored + 19 phase4c merged recoveries = 37/40
  (honest gaps 78:4/5/22) — Qummi 774 -> 860. Session 21 (2026-12-10)
  onboarded surah 79 (An-Nazi'at): the same override machinery extended the
  span to 402-404 with a cut at the Abasa head line MID-p.404 — the needle
  was extracted PROGRAMMATICALLY from the served page text (diacritic-order
  trap: the typed 78-style spelling does not match the served codepoints):
  25/46 anchored + 9 phase4c merged recoveries = 34/46 (honest gaps
  79:5/15/17-22/31/37-39) — Qummi 860 -> 894.
  Total KB: 9,639 commentary units = 5,026 Sunni (Tabari 1,671 + Ibn Kathir 1,675 + Qurtubi 1,680) + 4,613 Imami (1,304 Majma' + 1,553 Qummi + 1,272 Al-Mizan
  = 14:41 + surah 36 Ya-Sin (83) + surah 55 ar-Rahman (78) + surah 67 al-Mulk (30)
  + surah 71 Nuh (28) + surah 72 al-Jinn (28) + surah 1 Fatihah (7) + surah 60
  Mumtahinah (13) + surah 6 al-An'am range 74-90 (17, 2026-12-07: vol 7 pp.165-267,
  all 17 target verses bracketed-anchored, zero merged flags — see the Al-Mizan
  bullets below) + al-Tawba 9:114 (1, 2026-12-08: vol 9 pp.146-414, bracketed-
  anchored, zero merged flags) + surah 76 al-Insan (31) + surah 77 al-Mursalat (50)
  + surah 78 an-Naba (40) + surah 79 an-Nazi'at (46) + surah 80 Abasa (41 —
  31 anchored + 10 merged, honest gap 80:16; span pp.199-212 with END_CUT at the
  Takwir head mid-p.212) + surah 81 At-Takwir (27 — 24 anchored + 3 merged
  81:9/19/21, honest gaps 81:8 + 81:29 apparatus-split; span pp.212-222 with
  HEAD_CUT at the Takwir head char 1013 of p.212 and END_CUT at the Infitar
  head p.222, session 23) + surah 82 Al-Infitar (19 — Qummi 16 anchored + 2 merged with
  1 honest gap; Majma 8 anchored + 11 merged; Mizan 17 anchored + 2 merged; spans: Qummi
  (409,409) with the session-24 HEAD-cut machinery — Infitar head MID-p.409 after the 81:29
  tail; Majma pp.679-683 head TOP p.679, p.684 divider excluded, Mutaffifin head p.685; Mizan
  pp.222-229 HEAD_CUT '( سورة الانفطار' char 185 of p.222 (one line two roles with END_CUT[81])
  + END_CUT '( سورة المطففين' char 547 of p.229, session 24) + surah 83 Al-Mutaffifin (34 —
  32 anchored + 2 merged, honest gaps 83:5 + 83:16; spans: Qummi (410,412) with head-cut at
  the Mutaffifin head MID-p.410 after the 82 theology tail AND hi=412 with cut at the
  Inshiqaq head char 895 of p.412 — both needles extracted PROGRAMMATICALLY via
  folded-coordinate back-mapping, the typed forms count=0; Majma pp.685-694 head TOP p.685,
  Inshiqaq head opens p.695; Mizan pp.229-240 HEAD_CUT '( سورة المطففين' char 547 of p.229
  (one line two roles with END_CUT[82]) + END_CUT '( سورة الانشقاق' char 1241 of p.240,
  session 25) + surah 84 Al-Inshiqaq (24 — 23 anchored + 1 merged, honest gap 84:11; spans:
  Qummi (412,413) with head-cut at the Inshiqaq head MID-p.412 after the 83 بحث tail (the
  needle byte-identical to OVERRIDES[83].cut — one line two roles) AND hi=413 with cut at the
  Buruj head char 1612 of p.413 — both needles extracted PROGRAMMATICALLY via
  folded-coordinate back-mapping, the typed forms count=0; Majma pp.695-702 head TOP p.695
  char 16 (the print's own apparatus notes the 22/25 Basri-Shami count variant — the substrate
  count 25 governs), Buruj head opens p.703 461-byte pure head page; Mizan pp.240-247 HEAD_CUT
  '( سورة الانشقاق' char 1241 of p.240 (one line two roles with END_CUT[83]) + END_CUT
  '( سورة البروج' char 1479 of p.247, session 26) + surah 85 Al-Buruj (22 — Mizan 18 anchored
  + 4 merged, ZERO honest gaps; Qummi 11 anchored + 3 merged with 8 honest gaps 85:6/7/9/
  16/17/18/19/20 — the Najaf print discusses without reproducing; Majma 14 anchored + 8 merged;
  spans: Qummi (413,415) with head-cut at the Buruj head MID-p.413 char 1612 after the 84 بحث
  tail (the needle byte-identical to OVERRIDES[84].cut — one line two roles, print count 22 =
  Tanzil) AND hi=415 with cut at the TARIQ head char 248 of p.415 print count 17 = Tanzil
  surah-86 count (the session-26 queue note's "A'la" label was a mislabel) — both needles
  extracted PROGRAMMATICALLY via folded-coordinate back-mapping, the typed forms count=0;
  Majma pp.703-711 head TOP p.703 461-byte pure head page, 85:22 the LAST ayah on p.711,
  Tariq head opens p.712; Mizan pp.247-257 HEAD_CUT '( سورة البروج' char 1479 of p.247
  (one line two roles with END_CUT[84]) + END_CUT '( سورة الطارق' char 1257 of p.257,
  session 27) + surah 86 At-Tariq (17 — Mizan 15 anchored + 2 merged 86:14/16, ZERO honest
  gaps; Qummi 12 anchored + 5 merged recoveries 86:2/3/13/14/16, ZERO honest gaps — THIRD
  full-Qummi surah after 83/84; Majma 9 anchored + 8 merged; one new Sunni upstream 404:
  Ibn Kathir 86:16, retried live, honest; spans: Qummi (415,416) with head-cut at the Tariq
  head MID-p.415 char 248 after the 85 بحث tail (the needle byte-identical to
  OVERRIDES[85].cut — one line two roles, print count 17 = Tanzil) AND hi=416 with cut at
  the A'la head char 1123 of p.416 print count 19 = Tanzil surah-87 count — both needles
  extracted PROGRAMMATICALLY via folded-coordinate back-mapping, the typed forms count=0,
  leak-check clean; Majma pp.712-716 head TOP p.712 433-byte pure head page, 86:17 the
  LAST ayah on p.716, A'la head opens p.717 pure head page — no cut; Mizan pp.257-263
  HEAD_CUT '( سورة الطارق' char 1257 of p.257 (one line two roles with END_CUT[85]) +
  END_CUT '( سورة الأعلى' char 114 of p.263, session 28) + surah 87 Al-A'la (19 — Mizan 19/19
  anchored ZERO flags, ZERO honest gaps; Qummi 13 anchored + 5 merged recoveries 87:5/10/11/
  16/17 with ONE honest gap 87:2; Majma 11 anchored + 8 merged, ZERO honest gaps; ZERO new
  Sunni upstream 404s; spans: Qummi (416,417) head-only override — head-cut at the A'la head
  MID-p.416 char 1123 after the 86 بحث tail (the needle byte-identical to OVERRIDES[86].cut —
  one line two roles, print count 19 = Tanzil), NO end cut needed (the marker-less Ghashiyah
  head 'سُورَةُ الْغَاشِيَةٍ' sits at char 0 of p.418 outside the exact TOC plan end 417 —
  the session-22 Takwir-class marker-less head), head extracted via folded 'سوره الاعلي' (the
  typed form count=0 — the ى->ي fold trap); Majma pp.717-722 head TOP p.717 char 6, 87:18 max
  surfaced ref, Ghashiyah head opens p.723 431-byte pure head page — no cut; Mizan pp.263-272
  HEAD_CUT '( سورة الأعلى' char 114 of p.263 (one line two roles with END_CUT[86]) + END_CUT
  '( سورة الغاشية' char 224 of p.272 print count 26 = Tanzil surah-88 count (wa-prefixed
  'ست وعشرون'), session 29) + surah 88 Al-Ghashiyah (26 — Mizan 23 anchored + 3 merged
  88:6/7/10, ZERO honest gaps; Qummi 23 anchored + 2 merged recoveries with ONE honest gap
  88:10; Majma 16 anchored + 10 merged, ZERO honest gaps; ZERO new Sunni upstream 404s;
  spans: Qummi (418,419) — the marker-less Ghashiyah head sits at CHAR 0 of p.418 with nothing
  preceding it (no head key needed), the Fajr head '89 سُورَةُ الْفَجْرِ مَكِّيَّةٌ' sits
  MID-p.419 char 1059 (print count 30 = Tanzil surah-89) -> cut needle there; Majma pp.723-729
  head TOP p.723 char 6, 88:26 the LAST ayah surfaced p.729, Fajr head opens p.730 pure head
  page — no cut; Mizan pp.272-277 HEAD_CUT '( سورة الغاشية' char 224 of p.272 (one line two
  roles with END_CUT[87]) + END_CUT '( سورة الفجر' char 951 of p.277 MID-PAGE, session 30)
  + surah 89 Al-Fajr (30 — Mizan 22 anchored + 4 merged 89:7/11/12/26, ZERO honest gaps;
  Qummi 22 anchored + 4 pericope-bounded merged recoveries with FOUR honest gaps
  89:11/89:12/89:13/89:24 kept; Majma 30/30 — spans: Qummi (419,422) with the session-23
  head-class machinery — the marker'd Fajr head '89 سُورَةُ الْفَجْرِ مَكِّيَّةٌ' sits
  MID-p.419 char 1059 (print count 30 = Tanzil surah-89) with the 88:22-26 tail preceding
  (keep-FROM-needle head key), hi=422 with cut at the Balad head '90 سُورَةُ الْبَلَدِ
  مَكِّيّةٌ' MID-p.422 char 740 print count 20 = Tanzil surah-90 — both needles extracted
  PROGRAMMATICALLY via folded-coordinate back-mapping, the typed forms count=0; Majma
  pp.730-742 head TOP p.730 char 6 (671-byte pure head page, the session-30 pinned evidence),
  refs pp.732-742, Balad head opens p.743 495-byte pure head page — no cut; Mizan pp.277-288
  HEAD_CUT '( سورة الفجر' char 951 of p.277 (one line two roles with END_CUT[88]) + END_CUT
  '( سورة البلد' char 444 of p.288 MID-PAGE, session 31) + surah 90 Al-Balad (20 — Mizan
  18 anchored + 2 merged 90:14/90:15, ZERO honest gaps; Qummi 16 anchored + 4 pericope-bounded
  merged recoveries 90:3/9/13/14, ZERO honest gaps — the FOURTH full-Qummi surah after 83/84/86;
  Majma 11 anchored + 9 merged, ZERO honest gaps; ZERO new Sunni upstream 404s — the eleven
  documented 404 keys are all pre-90; spans: Qummi (422,423) head-ONLY override (the session-29
  surah-87 class) — the marker'd Balad head '90 سُورَةُ الْبَلَدِ مَكِّيَّةٌ' sits MID-p.422
  char 740 (print count 20 = Tanzil surah-90) with the 89:27-28 tail preceding (keep-FROM-needle
  head key), head byte-identical to OVERRIDES[89].cut (one line two roles), NO hi override, NO
  end cut — the marker-less Shams head sits at char 0 of p.424 outside the TOC plan end; Majma
  pp.743-751 head TOP p.743 495-byte pure head page, 90:20 the LAST ayah surfaced p.751, Shams
  head opens p.752 792-byte pure head page — no cut; Mizan pp.288-295 HEAD_CUT '( سورة البلد'
  char 444 of p.288 (one line two roles with END_CUT[89]) + END_CUT '( سورة الشمس' p.295
  MID-PAGE, NEXT_OPENER (91,1), session 32) + surah 91 Ash-Shams (15 — Mizan
  13 anchored + 2 merged 91:5/91:6, ZERO honest gaps; Qummi 12 anchored + 3 honest gaps
  91:5/91:6/91:13 kept — the cat2 merged recovery was attempted 2026-12-13 and none of the
  three is recoverable from the cached span; Majma 5 anchored + 10 merged, ZERO honest gaps;
  ZERO new Sunni upstream 404s — the twelve documented 404/empty keys are all pre-91; spans:
  Qummi (424,425) head+cut override (the session-23 surah-81 class with a spill twist) — the
  MARKER-LESS Shams head 'سُورَةُ الشَّمْسِ مَكِّيَّةٌ' sits at CHAR 0 of p.424 (print count
  15 = Tanzil surah-91), the 91:14-15 tail spills onto p.425 up to the MARKER'D Layl head
  '92 سُورَةُ اللَّيْلِ مَكِّيَّةٌ' at orig char 146 (print 21 = Tanzil surah-92) -> hi=425
  with the keep-TO cut at the Layl needle (byte-identical to the future OVERRIDES[92].head,
  one line two roles), both needles count=1 in the pp.424-425 blob; Majma pp.752-756 head TOP
  p.752 char 6 (15-ayat print count = substrate), Layl head opens p.757 313-byte pure head
  page — no cut; Mizan pp.295-301 HEAD_CUT '( سورة الشمس' char 1194 of p.295 (one line two
  roles with END_CUT[90]) + END_CUT '( سورة الليل' char 694 of p.301 MID-PAGE, NEXT_OPENER
  (92,1), session 33) + surah 92 al-Layl (21 — Mizan 17 anchored + 4 merged
  92:5/92:8/92:9/92:10, ZERO honest gaps; Qummi 15 anchored with SIX honest gaps
  92:4/6/9/13/18/21 kept (cat2 merged recovery attempted 2026-12-13, none of the six
  pericopes is inside the cached pp.425-426 span); Majma 9 anchored + 12 merged =
  21/21, zero honest gaps; Sunni 21×3 with ZERO new upstream 404s — the twelve
  documented 404/empty keys are all pre-92; spans: Qummi (425,426) head-ONLY override
  (the session-32 surah-90 class) — the MARKER'D Layl head '92 سُورَةُ اللَّيْلِ
  مَكِّيَّةٌ' sits MID-p.425 char 143 (print count 21 = Tanzil surah-92) with the
  91:14-15 tail preceding (keep-FROM-needle head key), head byte-identical to
  OVERRIDES[91].cut (one line two roles), NO hi override, NO end cut — the
  MARKER-LESS Dhuha head 'سُورَةُ الضُّحَى مَكِّيَّةٌ' (print count 11 = Tanzil
  surah-93) sits at char 0 of p.427 outside the TOC plan end 426; Majma pp.757-761
  head TOP p.757 313-byte pure head page, 92:20 the LAST ayah surfaced p.761, Dhuha
  head opens p.762 — no cut; Mizan pp.301-309 HEAD_CUT '( سورة الليل' char 694 of
  p.301 (one line two roles with END_CUT[91]) + END_CUT '( سورة الضحى' char 1105 of
  p.309 MID-PAGE, NEXT_OPENER (93,1), session 34) + surah 93 ad-Duhaa (11 —
  Mizan 11/11 ALL anchored, zero merged, zero honest gaps; Qummi 10 anchored
  + ONE cat2 merged recovery of 93:1 (the pericope carries anchored verses 2-11
  so the window opens at the 93:2 anchored boundary — the page-fallback variant
  NOT needed) = 11/11, ZERO honest gaps — the FIFTH full-Qummi surah after
  83/84/86/90; Majma 3 anchored + 8 merged = 11/11, zero honest gaps; Sunni
  11×3 with ZERO new upstream 404s — the twelve documented 404/empty keys are
  all pre-93; spans: Qummi (427,428) hi+cut override (the session-20 surah-78
  class, NO head key) — the MARKER-LESS Dhuha head 'سُورَةُ الضُّحَى مَكِّيَّةٌ'
  (print count 11 = Tanzil surah-93) sits at CHAR 0 of p.427 (session-34 pinned
  evidence re-verified) and the MARKER'D Sharh head '94 سُورَةُ الْإِنْشِرَاحِ
  مَكِّيَّةٌ' (print count 8 = Tanzil surah-94; the print's Inshirah spelling)
  sits MID-p.428 char 585 — the 93 tail (the Abu Jarud riwaya on 'ما وَدَّعَكَ
  رَبُّكَ وَ ما قَلى' = 93:3) spills onto p.428 -> hi=428 + cut at the Sharh
  needle, cut count=1 in the pp.427-428 blob, leak-checks clean; Majma pp.762-768
  head TOP p.762 510-byte pure head page, Sharh head opens p.769 — no cut, print
  count 11 = Tanzil (NO anomaly this time); Mizan pp.309-313 HEAD_CUT '( سورة
  الضحى' char 1105 of p.309 (one line two roles with END_CUT[92]) + END_CUT
  '( سورة ألم نشرح' char 749 of p.313 MID-PAGE (the print's Alam-Nashrah
  spelling, TWO name words), NEXT_OPENER (94,1), session 35) + surah 94 ash-sharh (8 — Qummi 8/8 ALL anchored — the SIXTH
  full-Qummi surah after 83/84/86/90/93 — via the COMPOSITE head+hi+cut class: the
  MARKER'D Sharh head '94 سُورَةُ الْإِنْشِرَاحِ مَكِّيَّةٌ' sits MID-p.428 char 585
  (one line two roles with OVERRIDES[93].cut, keep-FROM-needle head key) + the
  MARKER'D Tin head '95 سُورَةُ التِّينِ مَكِّيَّةٌ' MID-p.429 char 247 (the 94 tail
  spills onto p.429, TOC plan end 428 under-counts); Majma 2 anchored + 6 merged =
  8/8, zero honest gaps, pp.769-773; Mizan 5 anchored + 3 merged 94:3/7/8 = 8/8,
  zero honest gaps, pp.313-318, END_CUT '( سورة التين'; Sunni 8×3 with ZERO new
  upstream 404s — the first surah gapless on every fetched work; spans: Qummi
  (428,429), Majma (769,773), Mizan (313,318), session 36) + surah 95 at-tin (8 — Qummi 7 anchored + ONE cat2 merged
  recovery of 95:2 = 8/8 (SEVENTH full-Qummi surah after 83/84/86/90/93/94) via
  the COMPOSITE head+hi+cut class: the MARKER'D Tin head '95 سُورَةُ التِّينِ
  مَكِّيَّةٌ' sits MID-p.429 char 247 (one line two roles with OVERRIDES[94].cut,
  keep-FROM-needle head key) + the MARKER'D Alaq head '96 سُورَةُ الْعَلَقِ
  مَكِّيَّةٌ' MID-p.430 char 281 (the 95 tail spills onto p.430, TOC plan end 429
  under-counts); UPSTREAM QUIRK recorded: the print's TOC pericope for surah 95
  covers ayahs 1-7 ONLY (b=7 vs Tanzil 8) — 95:8 was still anchored via
  content-grounded extension and carries a unit; Majma 4 anchored + 4 merged
  95:1/2/3/8 = 8/8, pp.774-777; Mizan 6 anchored + 2 merged 95:1/95:2 = 8/8,
  pp.318-322, END_CUT '( سورة العلق'; Sunni 8×3 with ZERO new upstream 404s;
  spans: Qummi (429,430), Majma (774,777), Mizan (318,322), session 37) + surah 96 al-alaq (19 — Qummi 13 anchored + SIX cat2 merged
  recoveries of 96:7/10/11/12/16/17 = 19/19 (EIGHTH full-Qummi surah after
  83/84/86/90/93/94/95) via the COMPOSITE head+hi+cut class: the MARKER'D Alaq
  head '96 سُورَةُ الْعَلَقِ مَكِّيَّةٌ' sits MID-p.430 char 281 (one line two
  roles with OVERRIDES[95].cut, keep-FROM-needle head key) + the MARKER'D Qadr
  head with the print's sukun-on-waw spelling '97 سُوْرَةُ الْقَدْرِ مَكِّيَّةٌ'
  (diacritic-composition trap, the session-34 Dhuha class sibling) MID-p.431 char
  650 (the 96 tail spills onto p.431, TOC plan end 430 under-counts); Majma
  12 anchored + 7 merged = 19/19, pp.778-783; Mizan 13 anchored + 6 merged
  96:10/12/13/16/17/18 = 19/19, pp.322-330, END_CUT '( سورة القدر' at p.330
  PAGE-TOP char 0; Sunni 19×3 with ONE new upstream 404 (tabari 96:7
  'Tafsir not found for ayah', retried live, genuine upstream hole, honest gap
  kept — the only new one); spans: Qummi (430,431), Majma (778,783), Mizan
  (322,330), session 38) + surah 97 al-qadr (5 — Qummi 4 anchored + ONE cat2 merged
  recovery of 97:5 = 5/5 (NINTH full-Qummi surah after 83/84/86/90/93/94/95/96)
  via the COMPOSITE head+hi+cut class: the MARKER'D Qadr head with the print's
  sukun-on-waw spelling '97 سُورَةُ الْقَدْرِ مَكِّيَّةٌ' (diacritic-composition
  trap, session-34 Dhuha class sibling) sits MID-p.431 char 650 (one line two
  roles with OVERRIDES[96].cut, keep-FROM-needle head key) + the MARKER'D
  Bayyinah head '98 سُورَةُ الْبَيِّنَةِ مَدَنِيَّةٌ' (print count 8 = Tanzil
  surah-98) MID-p.432 char 143 (the 97 tail spills onto p.432, TOC plan end 431
  under-counts); Majma 4 anchored + 1 merged 97:2 = 5/5, pp.784-790; Mizan
  5/5 ALL anchored = 5/5, pp.330-335, NO HEAD_CUT — the FIRST page-top-head
  span of this Mizan stretch (the Qadr head sits at CHAR 0 of p.330, one line
  two roles with END_CUT[96]); Sunni 5×3 with ZERO new 404s; spans: Qummi
  (431,432), Majma (784,790), Mizan (330,335), session 39) + surah 98 al-bayyinah (8 — Qummi 6 anchored + TWO cat2 merged
  recoveries of 98:2/98:3 = 8/8 (TENTH full-Qummi surah after
  83/84/86/90/93/94/95/96/97) via the head+hi override class (NO cut): the
  MARKER'D Bayyinah head '98 سُورَةُ الْبَيِّنَةِ مَدَنِيَّةٌ' (print count
  8 = Tanzil surah-98) sits MID-p.432 char 143 (one line two roles with
  OVERRIDES[97].cut, keep-FROM-needle head key) and the UNNUMBERED Zalzalah
  head 'سُورَةُ الزِّلْزَالِ مَدَنِيَّةٌ' (print count 8 = Tanzil surah-99;
  no '99' marker digits, the unnumbered-head class) sits at CHAR 0 of p.433
  PAGE-TOP -> hi=432, the 98 span ends cleanly at p.432; Majma 7 anchored +
  1 merged 98:4 = 8/8, pp.791-795; Mizan 8/8 ALL anchored = 8/8, pp.335-341,
  HEAD_CUT[98] = '( سورة البينة' (the Bayyinah head sits MID-p.335 char 961,
  one line two roles with END_CUT[97] — the OPPOSITE of 97's page-top-head
  class) + END_CUT[98] = '( سورة الزلزال' char 1333 of p.341 MID-PAGE; Sunni
  8×3 with ZERO new 404s; spans: Qummi (432,432), Majma (791,795), Mizan
  (335,341), session 40) + surah 99 az-zalzalah (8 — Qummi 7 anchored + ONE cat2 merged
  recovery of 99:5 = 8/8 (ELEVENTH full-Qummi surah after
  83/84/86/90/93/94/95/96/97/98) via the hi+cut override class (NO head key): the
  UNNUMBERED Zalzalah head 'سُورَةُ الزِّلْزَالِ مَدَنِيَّةٌ' (print count
  8 = Tanzil surah-99; no '99' marker digits, the unnumbered-head class) sits at
  CHAR 0 of p.433 PAGE-TOP (session-40 pinned evidence re-verified) — the span
  starts NATURALLY at p.433 (TOC plan start 433 agrees) and the MARKER'D Adiyat
  head '100 سُورَةُ الْعَادِيَاتِ مَكِّيَّةٌ' (print count 11 = Tanzil
  surah-100, the [1]-digit apparatus form) sits MID-p.434 char 255 with the
  99:8 tail preceding -> hi=434 + cut keep-TO (the s91 spill-twist class, TOC
  plan end 433 under-counts); Majma 5 anchored + 3 merged 99:2/99:3/99:8 = 8/8,
  pp.796-800; Mizan 8/8 ALL anchored = 8/8, pp.341-344, HEAD_CUT[99] =
  '( سورة الزلزال' (the Zalzalah head sits MID-p.341 char 1333, one line two
  roles with END_CUT[98]) + END_CUT[99] = '( سورة العاديات' char 1563 of p.344
  MID-PAGE (NOTE: the print titles Al-Adiyat مدنية — an upstream print anomaly,
  informational only: standard view Makkan, count 11 agrees); Sunni 8×3 with
  ZERO new 404s; spans: Qummi (433,434), Majma (796,800), Mizan (341,344),
  session 41) + surah 100 al-'adiyat (11 — Qummi 11/11 ALL anchored on FIRST
  fetch = 11/11 (the TWELFTH full-Qummi surah after
  83/84/86/90/93/94/95/96/97/98/99, zero honest gaps, ZERO merged recoveries
  needed) via the head+hi override class (NO cut): the MARKER'D Adiyat head
  '100 سُورَةُ الْعَادِيَاتِ مَكِّيَّةٌ' (print count 11 = Tanzil surah-100,
  the [1]-digit apparatus form) sits MID-p.434 char 255 (one line two roles
  with OVERRIDES[99].cut, keep-FROM-needle head key) and the UNNUMBERED
  Qari'ah head 'سُورَةُ الْقَارِعَةِ مَكِّيَّةٌ' (print count 11 = Tanzil
  surah-101; no '101' marker digits, the SECOND unnumbered-head occurrence
  after the session-40 Zalzalah head) sits at CHAR 0 of p.440 PAGE-TOP ->
  hi=439; UPSTREAM QUIRK: the print's TOC pericope covers ayahs 1-10 ONLY
  (b=10 vs Tanzil 11, the session-37/95 class) — 100:11 still anchored via
  content-grounded matching inside the span; Majma 8 anchored + 3 merged
  100:1/100:7/100:10 = 11/11, pp.801-805; Mizan 9 anchored + 2 merged
  100:10/100:11 = 11/11, pp.344-348, HEAD_CUT[100] = '( سورة العاديات' (one
  line two roles with END_CUT[99]) + END_CUT[100] = '( سورة القارعة' char
  412 of p.348 MID-PAGE; Sunni 11×3 with ZERO new 404s; spans: Qummi
  (434,439), Majma (801,805), Mizan (344,348), session 42) + surah 101 al-qari'ah (11 — Qummi 10/11 (7 anchored [101:1 'short'
  whole-word opener + 101:3-8 'ns' fold-tolerant] + THREE cat2 merged recoveries
  101:2/101:9/101:10 — recover_qummi_merged_s101.py, windows bounded by anchored-ayah
  boundaries inside the single-page pericope, page-fallback variant NOT needed; ONE
  honest gap 101:11 — UPSTREAM QUIRK: the print's TOC pericope covers ayahs 1-10
  ONLY (b=10 vs Tanzil 11, the session-37/95/100 class), plan entry faithfully
  records missing=[11]) via the hi+cut override class (NO head key — the
  session-41 s99 natural-start shape): the UNNUMBERED Qari'ah head
  'سُورَةُ الْقَارِعَةِ مَكِّيَّةٌ' (print count 11 = Tanzil surah-101; no '101'
  marker digits, the SECOND unnumbered-head occurrence after the session-40
  Zalzalah head) sits at CHAR 0 of p.440 PAGE-TOP (session-42 pinned evidence
  re-verified) — the span starts NATURALLY at p.440 (TOC plan start 440 agrees,
  plan end 439 under-counts) and the MARKER'D Takathur head
  '102 سُورَةُ التَّكَاثُرِ مَكِّيَّةٌ' (print count 8 = Tanzil surah-102) sits
  MID-p.440 char 657 -> hi=440 + cut keep-TO (session-20/78 class); Majma 7
  anchored + 4 merged 101:3/101:5/101:8/101:10 = 11/11, pp.806-809, refs max
  surfaced 11; Mizan 10 anchored + 1 merged 101:6 = 11/11, pp.348-350,
  HEAD_CUT[101] = '( سورة القارعة' (one line two roles with END_CUT[100]) +
  END_CUT[101] = '( سورة التكاثر' char 761 of p.350 MID-PAGE; Sunni 11×3 with
  ZERO new 404s; spans: Qummi (440,440), Majma (806,809), Mizan (348,350),
  session 43) + surah 102 at-takathur (8 — Qummi 8/8 ZERO honest gaps (3 anchored
  [102:1/102:2/102:8 'ns' fold-tolerant] + FIVE cat2 merged recoveries
  102:3/102:4/102:5/102:6/102:7 — recover_qummi_merged_s102.py, windows bounded
  by anchored-ayah boundaries inside the single-page pericope, page-fallback
  variant NOT needed; the THIRTEENTH full-Qummi surah) via the head+hi override
  class (NO cut — session-32 surah-90 head class + session-42 s100 page-top-end
  class): the MARKER'D Takathur head '102 سُورَةُ التَّكَاثُرِ مَكِّيَّةٌ'
  (print count 8 = Tanzil surah-102) sits MID-p.440 char 657 (byte-identical to
  OVERRIDES[101].cut one line two roles) and the 'Asr head carries the print's
  PARENTHESIZED marker form '(103) سُورَةُ الْعَصْرِ مَكِّيَّةٌ' (print count 3
  = Tanzil surah-103 — a NEW apparatus-form discovery: the print mixes the
  bare-digit marker '102 ' with the paren marker '(103)') at CHAR 0 of p.441
  PAGE-TOP -> hi=440 NO cut (TOC plan end 440 agrees), Majma 7 anchored + 1
  merged 102:8 = 8/8 pp.810-813 refs max surfaced 7, Mizan 7 anchored + ONE
  honest gap 102:8 ('skip ayah split by apparatus in-span (honest gap)' — a NEW
  note class: the ayah's text is split by an apparatus marker in the served
  print, the contiguous-anchor requirement fails, no unit emitted — never
  guessed) pp.350-355, session 44) + surah 103 al-'asr (3 — Qummi 3/3 ZERO honest gaps (2 anchored
  [103:2/103:3 'ns' fold-tolerant] + ONE cat2 merged recovery of 103:1 —
  recover_qummi_merged_s103.py, window bounded by anchored-ayah boundaries
  inside the single-page pericope, page-fallback variant NOT needed) via the
  hi+cut override class (NO head key — the session-41/45 natural-start class):
  the PAREN-MARKER'D 'Asr head '(103) سُورَةُ الْعَصْرِ مَكِّيَّةٌ' (print
  count 3 = Tanzil surah-103, the paren apparatus form discovered in session
  44) sits at CHAR 0 of p.441 PAGE-TOP — the span starts NATURALLY there (TOC
  plan start 441 agrees) and the ALSO-paren-marker'd Humazah head '(104)
  سُورَةُ الْهُمَزَةِ مَكِّيَّةٌ' (print count 9 = Tanzil surah-104) sits
  MID-p.441 char 982 -> hi=441 + cut keep-TO (the s91 spill class, TOC plan
  end 440 under-counts), Majma 1 anchored + 2 merged 103:1/103:3 = 3/3
  pp.814-815 refs max surfaced 2, Mizan 3/3 ALL anchored pp.355-358
  (HEAD_CUT[103] = '( سورة العصر' one line two roles with END_CUT[102] +
  END_CUT '( سورة الهمزة' MID-PAGE p.358 print count 9 = Tanzil surah-104),
  session 45) + surah 104 al-humazah (9 — Qummi 9/9 ZERO honest gaps (6 anchored
  [104:2/104:3/104:4/104:6/104:7/104:8 'ns' fold-tolerant] + THREE cat2 merged
  recoveries 104:1/104:5/104:9 — recover_qummi_merged_s104.py, windows bounded
  by anchored-ayah boundaries inside the single-page pericope, page-fallback
  variant NOT needed; the FOURTEENTH full-Qummi surah) via the COMPOSITE
  head+hi+cut override class (session-32 surah-90 head class + session-20/78
  cut class): the PAREN-MARKER'D Humazah head '(104) سُورَةُ الْهُمَزَةِ
  مَكِّيَّةٌ' (print count 9 = Tanzil surah-104) sits MID-p.441 char 982
  (byte-identical to OVERRIDES[103].cut one line two roles) and the
  ALSO-paren-marker'd Fil head '(105) سُورَةُ الْفِيلِ مَكِّيَّةٌ' (print
  count 5 = Tanzil surah-105) sits MID-p.442 char 208 -> hi=442 + cut keep-TO
  (the s91 spill class, TOC plan end 441 under-counts), Majma 7 anchored + 2
  merged 104:2/104:5 = 9/9 pp.816-819 refs max surfaced 9, Mizan 9/9 ALL
  anchored pp.358-361 (HEAD_CUT[104] = '( سورة الهمزة' one line two roles
  with END_CUT[103] + END_CUT '( سورة الفيل' MID-PAGE p.361 char 386 print
  count 5 = Tanzil surah-105), session 46) + surah 105 al-fil (5 — Qummi 5/5 ZERO honest gaps (4 anchored
  [105:1/105:3/105:4/105:5 'ns' fold-tolerant] + ONE cat2 merged recovery of
  105:2 — recover_qummi_merged_s105.py, window bounded by anchored-ayah
  boundaries inside the single-page pericope, page-fallback variant NOT
  needed; the FIFTEENTH full-Qummi surah) via the COMPOSITE head+hi+cut
  override class: the PAREN-MARKER'D Fil head '(105) سُورَةُ الْفِيلِ
  مَكِّيَّةٌ' (print count 5 = Tanzil surah-105) sits MID-p.442 char 208
  (byte-identical to OVERRIDES[104].cut one line two roles) and the
  ALSO-paren-marker'd Quraysh head '(106) سُورَةُ قُرَيْشٍ مَكِّيَّةٌ'
  (print count 4 = Tanzil surah-106) sits MID-p.444 char 129 -> hi=444 + cut
  keep-TO (the s91 spill class, TOC plan end 443 under-counts), Majma 3
  anchored + 2 merged 105:2/105:3 = 5/5 pp.820-826 refs max surfaced 5 (the
  p.828 105:5 ref = xref inside Quraysh's own pericope, documented, NOT a
  leak), Mizan 5/5 ALL anchored pp.361-364 (HEAD_CUT[105] = '( سورة الفيل'
  one line two roles with END_CUT[104] + END_CUT '( سورة قريش' MID-PAGE
  p.364 print count 4 = Tanzil surah-106), session 47) + surah 106 quraysh (4 — Qummi 4/4 ZERO honest gaps (2 anchored
  [106:3/106:4 'ns' fold-tolerant] + TWO cat2 merged recoveries 106:1/106:2 —
  recover_qummi_merged_s106.py, windows bounded by anchored-ayah boundaries
  inside the single-page pericope, page-fallback variant NOT needed; the
  SIXTEENTH full-Qummi surah) via the COMPOSITE head+hi+cut override class:
  the PAREN-MARKER'D Quraysh head '(106) سُورَةُ قُرَيْشٍ مَكِّيَّةٌ' (print
  count 4 = Tanzil surah-106) sits MID-p.444 char 129 (byte-identical to
  OVERRIDES[105].cut one line two roles) and the ALSO-paren-marker'd Ma'un
  head '(107) سُورَةُ الْمَاعُونِ مَكِّيَّةٌ' (print count 7 = Tanzil
  surah-107) sits MID-p.444 char 1095 -> hi=444 + cut keep-TO (the s91 spill
  class, TOC plan end 443 under-counts), Majma 3 anchored + 1 merged 106:2 =
  4/4 pp.827-831 refs max surfaced 4 (the p.828 105:5 xref — the ilaf
  discourse citing the Fil year — is INSIDE this span, faithfully part of the
  106 commentary), Mizan 4/4 ALL anchored pp.364-367 (HEAD_CUT[106] = '(
  سورة قريش' one line two roles with END_CUT[105] + END_CUT '( سورة الماعون'
  MID-PAGE p.367 char 785 print count 7 = Tanzil surah-107), session 48)
  + surah 107 al-ma'un (7 — Qummi 7/7 ZERO honest gaps (5 anchored
  [107:1/107:2/107:3/107:5/107:7 'ns' fold-tolerant] + TWO cat2 merged
  recoveries 107:4/107:6 — recover_qummi_merged_s107.py, windows bounded
  by anchored-ayah boundaries inside the single-page pericope,
  page-fallback variant NOT needed; the SEVENTEENTH full-Qummi surah) via
  the HEAD-ONLY override class (the session-32 surah-90 style): the
  PAREN-MARKER'D Ma'un head '(107) سُورَةُ الْمَاعُونِ مَكِّيَّةٌ' (print
  count 7 = Tanzil surah-107) sits MID-p.444 char 1095 (byte-identical to
  OVERRIDES[106].cut one line two roles) and the Kawthar head '(108)
  سُورَةُ الْكَوْثَرِ مَكِّيَّةٌ' (print count 3 = Tanzil surah-108) sits
  PAGE-TOP p.445 char 0 -> hi=444 NO cut (TOC plan (444, 444) agrees
  exactly, no spill), Majma 4 anchored + 3 merged 107:3/107:6/107:7 = 7/7
  pp.832-834 refs surfaced 1/2/4/5 (Kawthar head opens p.835 — no cut),
  Mizan 5 anchored + 1 merged 107:4 + honest gap 107:6 (no >=2-word
  printable run of the ayah in-span — never guessed) = 6/7 pp.367-369
  (HEAD_CUT[107] = '( سورة الماعون' one line two roles with END_CUT[106]
  + END_CUT '( سورة الكوثر' MID-PAGE p.369 char 1457 print count 3 =
  Tanzil surah-108; the Mizan print titles it 'مدنية أو مكية' —
  revelation-place variant documented, ayah count agrees), session 49) + surah 108 al-kawthar (3 — ALL SEVEN fetched works gapless, the SECOND
  consecutive fully-gapless surah: Qummi 3/3 ZERO honest gaps (2 anchored
  [108:1/108:2 'ns' fold-tolerant] + ONE cat2 merged recovery of 108:3 —
  recover_qummi_merged_s108.py, window bounded by anchored-ayah boundaries
  inside the single-page pericope, page-fallback variant NOT needed; the
  EIGHTEENTH full-Qummi surah) via the COMPOSITE head+hi+cut override
  class: the PAREN-MARKER'D Kauthar head '(108) سُورَةُ الْكَوْثَرِ
  مَكِّيَّةٌ' (print count 3 = Tanzil surah-108) sits at CHAR 0 of p.445
  PAGE-TOP (natural start, head key wired belt-and-suspenders) and the
  ALSO-paren-marker'd Kafirun head '(109) سُورَةُ الْكَافِرُونَ مَكِّيَّةٌ'
  (print count 6 = Tanzil surah-109) sits MID-p.445 char 752 -> hi=445 +
  cut keep-TO (TOC plan end 444 under-counts — the s91 spill class), Majma
  2 anchored + 1 merged 108:2 = 3/3 pp.835-838 refs surfaced 1/3 (Kafirun
  head opens p.839 — no cut), Mizan 3/3 ALL anchored pp.369-373
  (HEAD_CUT[108] = '( سورة الكوثر' one line two roles with END_CUT[107] +
  END_CUT '( سورة الكافرون' MID-PAGE p.373 char 648 print count 6 = Tanzil
  surah-109), session 50) + surah 109 al-kafirun (6 — Qummi 6/6 ALL anchored on FIRST fetch
  [109:1-109:6 'ns' fold-tolerant], zero honest gaps, ZERO recoveries
  needed — the NINETEENTH full-Qummi surah — via the COMPOSITE head+hi+cut
  override class: the PAREN-MARKER'D Kafirun head '(109) سُورَةُ الْكَافِرُونَ
  مَكِّيَّةٌ' (print count 6 = Tanzil surah-109) sits MID-p.445 char 752
  (byte-identical to OVERRIDES[108].cut one line two roles) and the
  ALSO-paren-marker'd Nasr head '(110) سُورَةُ النَّصْرِ مَكِّيَّةٌ'
  (print count 3 = Tanzil surah-110; the print apparatus carries a
  BRACKETED '[مَدَنِيَّةٌ]' after مَكِّيَّةٌ — the revelation-place
  dispute documented IN THE PRINT ITSELF, ayah count agrees) sits MID-p.446
  char 328 -> hi=446 + cut keep-TO (TOC plan end 445 under-counts — the s91
  spill class), Majma 2 anchored + 4 merged 109:3/109:4/109:5/109:6 = 6/6
  pp.839-842 refs surfaced 1/2, Mizan 6/6 ALL anchored pp.373-376
  (HEAD_CUT[109] = '( سورة الكافرون' one line two roles with END_CUT[108] +
  END_CUT '( سورة النصر' CHAR 0 of p.376 PAGE-TOP print count 3 = Tanzil
  surah-110 — the print titles Nasr مدنية, per-print apparatus difference
  documented) — the THIRD consecutive fully-gapless surah on every fetched
  eshia work, session 51) + surah 110 an-nasr (3 — Qummi 2 anchored [110:1/110:2 'ns'
  fold-tolerant] + 1 honest gap 110:3 (the cat2 merged recovery ran with an
  EMPTY window — recover_qummi_merged_s110.py recovered 0, the verse stays
  a documented honest gap, never guessed) via the head-only override class:
  the PAREN-MARKER'D Nasr head '(110) سُورَةُ النَّصْرِ مَكِّيَّةٌ' (print
  count 3 = Tanzil surah-110; the print apparatus carries a BRACKETED
  '[مَدَنِيَّةٌ]' — revelation-place dispute documented IN THE PRINT) sits
  MID-p.446 char 328 (byte-identical to OVERRIDES[109].cut one line two
  roles) and the ALSO-paren-marker'd Lahab head '(111) سُورَةُ اللَّهَبِ
  مَكِّيَّةٌ' (print count 5 = Tanzil surah-111 — the Qummi print titles
  surah-111 اللَّهَب while Majma titles it المسد and Mizan تبت — THREE
  different print titles for the same surah, all extracted byte-exactly,
  documented) sits PAGE-TOP p.448 char 0 -> hi=447, NO cut (TOC plan end
  447 agrees exactly), Majma 1 anchored + 2 merged 110:1/110:2 = 3/3
  pp.843-849 refs surfaced 3, Mizan 3/3 ALL anchored pp.376-383 (HEAD_CUT
  '( سورة النصر' one line two roles with END_CUT[109] — the span STARTS at
  the p.376 page top + END_CUT '( سورة تبت' MID-PAGE p.383 char 1283 print
  count 5 = Tanzil surah-111 — the print titles it تبت, session 52) + surah 111 al-masad (5 — ALL SEVEN fetched works gapless, the FOURTH
  consecutive fully-gapless surah: Qummi 5/5 ZERO honest gaps (4 anchored
  [111:1/111:2/111:3/111:4 'ns' fold-tolerant] + ONE cat2 merged recovery of
  111:5 — recover_qummi_merged_s111.py, window bounded by anchored-ayah
  boundaries inside the single-page pericope, page-fallback variant NOT
  needed; the TWENTIETH full-Qummi surah) via the COMPOSITE head+hi+cut
  override class: the PAREN-MARKER'D Lahab head '(111) سُورَةُ اللَّهَبِ
  مَكِّيَّةٌ' (print count 5 = Tanzil surah-111) sits at CHAR 0 of p.448
  PAGE-TOP natural start (head key wired belt-and-suspenders) and the
  Ikhlas head '(112) سُورَةُ الْإِخْلَاصِ مَكِّيَّةُ' sits MID-p.448 char
  777 -> hi=448 + cut keep-TO (TOC plan end 447 under-counts — the s91
  spill class, documented); DOCUMENTED PRINT-COUNT QUIRK: the Qummi print
  apparatus counts surah-112 Al-Ikhlas as 'آيَاتُهَا خَمْسٌ 5' (5 ayat) vs
  the Tanzil substrate 4 — the classic basmala-counted Ikhlas apparatus,
  recorded in qummi_s111_needles.json print_count_quirk_N via the
  ALLOW_PRINT_COUNT_QUIRK_N gate, count still derived from Tanzil FIRST;
  the Qummi print titles surah-111 اللَّهَب while Majma titles it المسد and
  Mizan تبت — THREE different print titles for the same surah, all
  extracted byte-exactly, documented), Majma 3 anchored + 2 merged
  [111:4/111:5] = 5/5 pp.850-853 refs surfaced 3/4/5 (المسد head opens
  p.850 TOP char 6, Ikhlas head opens p.854 print count 4 AGREES — no cut),
  Mizan 5/5 ALL anchored pp.383-387 (HEAD_CUT[111] = '( سورة تبت'
  byte-identical to END_CUT[110] one line two roles + END_CUT '( سورة
  الإخلاص' MID-PAGE p.387 char 172 print count 4 = Tanzil surah-112,
  NEXT_OPENER (112,1)), session 53) + surah 112 al-ikhlas (4 — Qummi 4/4
  ZERO honest gaps (2 anchored [112:3/112:4 'ns' fold-tolerant] + TWO cat2
  merged recoveries of 112:1/112:2 — recover_qummi_merged_s112.py, windows
  bounded by anchored-ayah boundaries inside the pp.448-449 pericopes,
  page-fallback variant NOT needed; the TWENTY-FIRST full-Qummi surah) via
  the head keep-FROM mid-page override class (the session-32 surah-90 form):
  the PAREN-MARKER'D Ikhlas head '(112) سُورَةُ الْإِخْلَاصِ مَكِّيَّةُ'
  sits MID-p.448 char 777 with the Lahab tail preceding — the needle
  BYTE-IDENTICAL to OVERRIDES[111].cut one line two roles — and the
  BARE-marker'd Falaq head '113 سُورَةُ الْفَلَقِ مَكِّيَّةٌ' (print count
  5 = Tanzil surah-113) sits MID-p.449 char 1107 -> hi=449 + cut keep-TO
  (TOC plan end 448 under-counts — the s91 spill class, documented);
  DOCUMENTED PRINT-COUNT QUIRK (now on S ITSELF): the Qummi print apparatus
  counts surah-112 Al-Ikhlas ITSELF as 'آيَاتُهَا خَمْسٌ 5' (5 ayat) vs the
  Tanzil substrate 4 — the classic basmala-counted Ikhlas apparatus, the
  SAME quirk session-53 documented from the other side as
  print_count_quirk_N, now recorded as print_count_quirk_S via the EXTENDED
  ALLOW_PRINT_COUNT_QUIRK_S gate (probe_qummi_generic.py gained the S-side
  quirk escape), count still derived from Tanzil FIRST), Majma 3 anchored +
  1 merged [112:3] = 4/4 pp.854-863 refs surfaced 1/2/4 (الإخلاص head opens
  p.854 TOP char 6 print count 4 AGREES, Falaq head opens p.864 — no cut),
  Mizan 3 anchored + 1 merged [112:4] = 4/4 pp.387-392 (HEAD_CUT[112] =
  '( سورة الإخلاص' byte-identical to END_CUT[111] one line two roles +
  END_CUT '( سورة الفلق' MID-PAGE p.392 char 109 print count 5 = Tanzil
  surah-113, NEXT_OPENER (113,1), AYAH_COUNTS[112]=4), session 54) + surah
  113 al-falaq (5 — Qummi 3 units + TWO honest gaps 113:4/113:5 (2 anchored
  [113:1/113:3 'ns' fold-tolerant] + ONE cat2 merged recovery of 113:2 —
  recover_qummi_merged_s113.py, window bounded by anchored-ayah boundaries
  inside the p.449 pericope, page-fallback variant NOT needed; 113:4/113:5
  NOT in any cached pericope — the edition's own TOC pericope map has no
  cached entry for them, left honestly uncovered, never guessed) via the
  head-only keep-FROM mid-page override class (the session-32 surah-90/110
  form, NO hi, NO cut): the BARE-marker'd Falaq head '113 سُورَةُ الْفَلَقِ
  مَكِّيَّةٌ' (print count 5 = Tanzil surah-113, agrees) sits MID-p.449
  char 1107 with the Ikhlas tail preceding — the needle BYTE-IDENTICAL to
  OVERRIDES[112].cut one line two roles — and the Nas head PAREN-MARKER'D
  with the BRACKETED '[مَدَنِيَّةٌ]' apparatus (the revelation-place
  dispute documented IN THE PRINT, the surah-110 Nasr head sibling class;
  print count 6 = Tanzil surah-114, agrees) sits at CHAR 0 of p.450
  PAGE-TOP -> hi=449 NO cut (TOC plan end 449 AGREES exactly)), Majma
  2 anchored + 3 merged [113:3/113:4/113:5] = 5/5 pp.864-866 refs surfaced
  1/2 (الفلق head opens p.864 TOP char 6 print count 5 AGREES, Nas head
  opens p.867 — no cut), Mizan 5/5 ALL anchored pp.392-395 (HEAD_CUT[113]
  = '( سورة الفلق' byte-identical to END_CUT[112] one line two roles +
  END_CUT '( سورة الناس' MID-PAGE p.395 char 712 print count 6 = Tanzil
  surah-114, NEXT_OPENER (114,1), AYAH_COUNTS[113]=5), session 55) + surah
  114 an-nas (6 — THE FINAL SURAH, THE COMPLETE QURAN: Qummi 6/6 ZERO
  honest gaps (4 anchored [114:1/114:4/114:5/114:6 'ns' fold-tolerant] +
  TWO cat2 merged recoveries of 114:2/114:3 — recover_qummi_merged_s114.py,
  windows bounded by anchored-ayah boundaries inside the p.450 pericope,
  page-fallback variant NOT needed; the TWENTY-SECOND full-Qummi surah) via
  the LAST-SURAH natural-start class: the PAREN-MARKER'D Nas head '(114)
  سُورَةُ النَّاسِ مَكِّيَّةٌ' (print count 6 = Tanzil surah-114, agrees)
  with the BRACKETED '[مَدَنِيَّةٌ]' apparatus (the revelation-place
  dispute documented IN THE PRINT, the surah-110 Nasr head sibling class)
  sits at CHAR 0 of p.450 PAGE-TOP — head key wired belt-and-suspenders —
  and the CODA-BOUNDARY cut (extracted 54-char chain opening of p.451)
  trims the print's closing coda (the Quran-compilation hadith) and the
  colophon p.452 ('قد وقع الفراغ من تصحيح هذا الكتاب المستطاب…') — the
  pericope runs p.450 ONLY (TOC (450, 1-6), zero 114 refs beyond), cut
  count=1, leak-checks clean), Majma 5 anchored + 1 merged [114:6] = 6/6
  pp.867-870 refs surfaced 1/2/4 + 2/3/4/5 max 5 (الناس head opens p.867
  TOP char 6 print count 6 AGREES; the توضيح says مدنية — the
  revelation-place dispute documented IN THE PRINT; the print's
  BACK-MATTER (duplicated TOC) starts p.871 -> span exclusive of it, NO
  cut — the structural back-matter boundary replaces the next-head bound),
  Mizan 4 anchored + 2 honest gaps [114:2/114:3 'no >=2-word run of the
  ayah printable in-span (honest gap)' — the ayat are too short for the
  contiguous-anchor requirement in the served print, never guessed]
  pp.395-398 (HEAD_CUT[114] = '( سورة الناس' byte-identical to
  END_CUT[113] one line two roles + END_CUT[114] = the COLOPHON formula
  'تم الكتاب والحمد لله واتفق الفراغ من تأليفه في ليلة القدر المباركة
  الثالثة والعشرين من ليالي شهر رمضان من شهور سنة اثنتين وتسعين
  وثلاثمائة بعد الألف من الهجرة' MID-p.398 @663 — the author's completion
  note, 23 Ramadan 392 AH; the closing waswas-hadith before it IS part of
  the pericope, the 114:4 theme; NO NEXT_OPENER[114] — no surah 115, the
  documented NO-19-entry precedent; the Mizan print line extracted
  verbatim reads '( سورة الناس مدنية وهي ست آيات )' — the توضيح-form
  print titles Nas مدنية, the dispute documented IN THE PRINT matching
  Majma's توضيح, api.quran.com metadata Meccan agreeing with the head-line
  مكية forms of BOTH prints), AYAH_COUNTS[114]=6), session 56 — ALL 114
  SURAH HEADS NOW PINNED ACROSS THE THREE PRINTS) + surah 5 al-ma'idah
  (120 — the FIRST post-tail gap-fill surah: Qummi 118 units + TWO honest
  gaps 5:10/5:50 (93 anchored + 25 cat2 merged recoveries —
  recover_qummi_merged_s5.py, ALL windows bounded by anchored-ayah
  boundaries inside the pp.160-193 pericopes, page-fallback variant NOT
  needed; 5:10/5:50 NOT in any cached pericope — the edition's own TOC
  pericope map has no cached entry for them, left honestly uncovered,
  never guessed) via the COMPOSITE head+hi+cut override (the session-50/
  108 belt-and-suspenders class; the head role the session-32 surah-90
  form): the BARE-marker'D Ma'idah head '5 سورة المائدة مدنية و هي مائة و
  عشرون آية 120' (print count 120 = Tanzil surah-5, agrees; NO tashkeel
  in this early-print region, unlike the diacritic-heavy late-surah heads)
  sits MID-vol1-p.160 char 276 with the 4:176 tail preceding — the needle
  is the FIRST vol-1 entry in the OVERRIDES dict — and the An'am head
  '6 سورة الأنعام' sits MID-p.193 char 1707 -> hi=193 + cut keep-TO (TOC
  plan end 192 under-counts — the s91 spill class, documented)), Majma
  114 anchored + 6 merged = 120/120 ZERO honest gaps pp.231-418 refs
  surfaced up to 119 (المائدة head opens p.231 TOP char 6 print count 120
  AGREES; the print's BACK-MATTER (duplicated TOC) starts p.419 -> span
  exclusive of it, NO cut — the surah-114 structural-boundary class, the
  next surah's head lives cross-volume in vol 4), Mizan 120/120 ALL
  anchored ZERO merged ZERO honest gaps via the FIRST TWO-TUPLE span in
  the SPANS dict: vol 5 pp.156-401 + vol 6 pp.1-377 (the interleaved
  Mizan essay structure — the established precedent) with HEAD_CUT[5] =
  the QUOTED apparatus head '« سورة المائدة مدنية وهي مائة وعشرون آية »'
  (a NEW head-form class — « » not parens; print count مائة وعشرون آية =
  120 = Tanzil, AGREES; the head says مدنية = api.quran.com) MID-vol5-
  p.156 char 508 + NO END_CUT — no An'am head inside the span (surah 6
  starts in Mizan vol 7, cross-volume): the vol-tail completion note '(تم
  والحمد لله)' on vol 6 p.377 replaces the next-head bound (the surah-114
  structural-boundary class; NEXT_OPENER (6,1), AYAH_COUNTS[5]=120),
  session 57 — the post-tail gap-fill phase begins) + surah 7 al-'araf
  (100 — the FIRST partial-scope surah, 7:1-100 of 206, the surah-6
  74-90 partial precedent; the full Mizan A'raf territory runs pp.5-300+
  with heavy essay interleaving so the 1-100 scope was taken as the
  session-58 batch, the 7:101-206 remainder queued: Qummi 94 units +
  SIX honest gaps 7:12/13/14/15/16/25 (55 anchored + 39 cat2 merged
  recoveries — recover_qummi_merged_s7.py, windows bounded by
  anchored-ayah boundaries inside the pp.222-238 pericope pages,
  page-fallback variant NOT needed; the six gaps have NO TOC pericope
  — the edition's own TOC pericope map jumps 1-11 -> 17-24 -> 26-39,
  left honestly uncovered, never guessed; NOTE the 57-102 pericope
  pages quote only ~13 of its 46 verses verbatim — the print's
  word-gloss style for this stretch — so 39 verses recovered via
  pericope-bounded merged windows) via the HEAD-ONLY override class
  (the plan supplies lo/hi (222,238) from the TOC pericope map for the
  1-100 targets — the {head}-only form, NO hi/cut needed): the
  BARE-marker'D A'raf head '7 سورة الأعراف مكية و هي مائتان و ست آية
  206' (print count 206 = Tanzil surah-7, agrees) sits MID-vol1-p.222
  char 1847 with the 6:165 tail preceding — head needle count=1 in the
  pp.222-238 blob, leak-checks clean), Majma 100/100 ZERO honest gaps
  (90 anchored + 10 merged 'short/unmatchable ayah' detection limit;
  الأعراف head '(7) سورة الأعراف مكية و آياتها ست و مائتان (206)'
  opens vol4 p.608 TOP char 6 (the '(1) - ' 6-char artifact precedes —
  the s5 p.231 class; print count 206 AGREES); the print's توضيح
  records a Medinan opinion (قتادة و الضحاك) against the head's مكية —
  documented in-print, api.quran.com Meccan (the s114 dispute class);
  SCOPE-BOUNDED span (608,700): p.699 refs {99}, p.700 refs {100,101}
  (the 7:100-101 group discussion — 100 is a target, p.700 must be
  inside), pp.701-702 ref-less lughat, p.703 jumps to {106,107}),
  Mizan 98 units + TWO honest gaps 7:6/7:39 (94 anchored + 4 merged
  7:1/42/76/93; scope span (8, 5, 204): the 7:100-102 group discussion
  ends p.204, p.205 opens the 101-103 territory; vol 8 pp.1-4 are
  blank بدون متن; HEAD_CUT[7] = the ARABIC-INDIC numeral head '(٧)
  سورة الأعراف مكية وهي مائتا وستة آية (٢٠٦)' — a NEW head-form class
  (٧ in parens; print count ٢٠٦ = 206 = Tanzil, AGREES; مكية =
  api.quran.com) — keep-FROM belt-and-suspenders, only the section
  basmala precedes at char 23; NO END_CUT / NO NEXT_OPENER / NO
  AYAH_COUNTS[7] (print count agrees — no quirk); 7:6 honest gap 'no
  >=2-word run of the ayah printable in-span', 7:39 honest gap 'ayah
  run located but full ayah text not printable contiguously — print
  split by apparatus', never guessed; fetched via the TARGETED DRIVER
  fetch_mizan_s7_targeted.py — all 200 span pages pre-cached, zero
  page drift), SESSION-58 MACHINERY FIX: the Majma segment_surah
  gained the inversion guard (the s1 Qummi hardening class) — the
  head-page apparatus refs {29,137} made the naive min(ayah>a) end
  bound land BEFORE the preceding discussion for nine verses ->
  0-char windows; the guard opens at the nearest preceding anchor IN
  BLOB ORDER — all ten merged windows non-empty, the targeted driver
  re-segmented s7 clean), session 58 — the mid-range gap-fill
  continues (60 whole surahs remain: 8, 10-13, 15-18, 20-35, 37-54,
  56-59, 61-66, 68-70 + the 7:101-206 scope remainder) + 438
  Kenz al-Daqa'iq (62 Fatihah+Baqarah + 200 Ali 'Imran, session 16 + 176 An-Nisa, session 17 — all three riwayat-coverage surahs gapless), see the Kenz bullet + 46
  al-Ayyashi, see the Ayyashi bullet).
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
- Sura 71 (an-Nuh) full-surah expansion (2026-12-05): 28 verses ingested through the
  same pipeline (api.quran.com Sunni tafsir pages; eshia Qummi vol 2 pp. 387-388;
  eshia Majma' vol 10 pp. 540-549 located by stride-walk
  `scripts/locate_majma_71.py` — 71 head at p540, 72 head at p550 — span persisted).
  Unit coverage per verse: Tabari 28/28, Ibn Kathir 28/28, Qurtubi 28/28, Majma' 28/28
  (short/unmatchable ayahs merged with neighboring-verse discussion, flag carried per
  unit), Qummi 13/28 (15 verses without a matchable Qummi anchor — honest gap).
  SFT train grew 351 -> 379; DPO: 28 on-policy rows kept, judge coverage FULL (no
  fabricated_hadith failures found in the Nuh drafts: primary modes wrong_root 27 /
  fake_quote 1). Destructive-rewrite incident caught and fixed the same day: a bare
  `ingest_commentary.py` run had replaced commentary_units.jsonl wholesale and dropped
  all 300 Majma' units (imami 550 -> 263); restored via `ingest_majma.py` from the
  stored substrates (replace-per-work semantics) and the restore order
  (commentary -> majma -> qummi) is now documented as the enforced run order.
- Sura 72 (al-Jinn) full-surah expansion (2026-12-05): 28 verses ingested through the
  same pipeline (api.quran.com Sunni tafsir pages; the API's own 404 on a hypothetical
  72:29 confirmed the Kufan 28-ayah count BEFORE scaffolding — the pipeline refuses
  to invent a verse). Unit coverage per verse: Tabari 27/28 (72:2 unavailable upstream,
  the by_ayah index 404s — recorded, never worked around), Ibn Kathir 28/28, Qurtubi
  28/28, Majma' 28/28 (vol 10 pp. 550-564; span pinned by dense probe walk — 72 head
  at p550 with the edition's own line "الجن مكية و آياتها ثمان و عشرو" = 28 ayat
  matching Tanzil, last verse-text refs 72:27/72:28 on pp. 562-563, 73 head at p565;
  5 short/unmatchable ayahs merged with neighboring-verse discussion, flag carried per
  unit), Qummi 22/28 (TOC pericopes cover 27/28 — 72:5 has NO pericope in the edition
  TOC; 5 further verses have no matchable anchor — honest gap). SFT train grew
  379 -> 407; DPO: 28 on-policy rows kept (primary modes wrong_root 24 / fake_quote 3 /
  fabricated_hadith 1), judge stance sweep 364/364 FULL — 72:28 was outage-pending
  for the 2026-12-05 endpoint degradation and was purged + re-judged to FULL
  ({"modes": []}) the same day once the endpoint recovered, per the sweep protocol.
- Probe real-side diversity fix (2026-12-05): the auto-harvest sweep walked tafsir
  files alphabetically and had given 99/112 real items to Qummi; replaced with a
  deterministic round-robin fill across the 5 works (`--prune-auto` re-harvests the
  auto side; curated seeds and the fake side untouched). Probe now 228 items
  (115 real / 113 fake) with 19-25 real items per work.
- Al-Mizan fi Tafsir al-Qur'an ingested as a third Imami witness (2026-12-05): 84
  commentary units via ar.lib.eshia.ir book 12016 (منشورات اسماعيليان print, marked
  نسخة غير مصححة — the uncorrected-transcription flag is carried on every unit).
  Coverage: surah 36 (Ya-Sin) all 83 ingested verses + the existing 14:41 verse.
  This CLOSES the dataset's only Imami hole: Ya-Sin's 30 verses that had no Qummi/
  Majma' unit (Majma' upstream vols for surahs 3-4/20-40 are stub-redirects) now
  have an Imami unit. License: jurisdiction-limited public domain, evidence chain
  in sources/manifest.json + docs/LICENSE_AUDIT.md — author d. 15 Nov 1981, Qom
  (Wikipedia, verified); Iran term life+50 after the 22 Aug 2010 reformation of
  Art. 12 (WIPO's official 1970 translation had 30y) → protected in Iran until
  15 Nov 2031; but public domain in the UNITED STATES (Iran is not Berne/UCC/WTO,
  no URAA restoration per Commons rules + U.S. Circ. 38a; the dataset is hosted on
  HF/GitHub, US). NOT claimed PD in Iran. The English translation (Tawheed Institute
  Australia) and WOFIS stay excluded unchanged. Anchoring: paren/«» quote spans
  matched against stored Tanzil text (>=0.55 containment / >=10-char fragment);
  multi-ayah group quotes emit one anchor per contained ayah; the substrate blob is
  hard-cut at the next surah's opener anchor (15:1 for the 14-span, 37:1 for the
  36-span) so no next-surah text leaks in; 5 short/grouped ayahs (36:1, 36:2, 36:21,
  36:56, 36:78) carry the merged-segment flag, never guessed. Imami totals 641 ->
  725; total KB 1,954 -> 2,038; verify.py G1-G6 PASS. Training layer NOT regenerated
  yet for the new units: SFT rows embed per-verse positions (compile path queued)
  and DPO rejected sides require real on-policy generation — both follow the same
  documented policy as the al-Jinn bullet (SFT grew there; DPO stayed generation-gated).
- Al-Mizan extended to Al-Fatihah (2026-12-05): 7 more units — the Ismailian print
  titles the Fatiha section "سورة الحمد" (not سورة الفاتحة), which is why a سورة-head
  scan misses it; section located at vol 1 pp. 15-42 (head verified on the served page:
  "سورة الحمد وهي سبع آيات"; Baqarah head "سورة البقرة وهي مأتان وست وثمانون آية" on
  p.43 pins the span end; pp. 40-42 are the Fatiha صلاة/جري بحثs — all inside the span).
  Anchoring: only 3/7 ayahs carry bracketed quotes (1:2, 1:5, 1:7); ayahs 1, 3, 4, 6 are
  printed UNBRACKETED in this print and take the merged-segment flag, never guessed.
  Two extraction-machinery fixes were forced by this surah and are documented in the
  script: (a) the unanchored-ayah fallback assumed commentary walks ayahs in order —
  this print's Fatiha بحثs quote ayahs out of sequence (the 1:5 quote precedes the 1:2
  quote), producing inverted windows and 0-char segments; an inversion guard now takes
  the next anchor position in blob order; (b) merged windows refine their start to the
  ayah's own folded-text occurrence (pure string matching with a per-char fold + prefix
  index, first occurrence inside the window; ayah 1 keeps the section head + ayah list),
  so every merged quote still CONTAINS its ayah verbatim (1:3 starts "الرحمن الرحيم…",
  1:4 starts "مالك يوم الدين اه…", 1:6 starts "اهدنا الصراط المستقيم…"). No hard
  next-opener cut for this span: the Baqarah opener "الم" (3 folded chars) is below the
  6-char matcher minimum, so the p.42 span end enforces the cut structurally. Imami
  totals 725 -> 732; total KB 2,038 -> 2,045; verify.py G1-G6 PASS. Training layer
  deliberately NOT regenerated (same documented policy as the surah-36 Al-Mizan bullet).
- Al-Mizan extended to Al-Mumtahanah (2026-12-05): 13 more units, ALL 13 ayahs
  bracketed-anchored (13/13 — no merged flags needed). Span: eshia book 12016
  vol 19 pp. 225-246; the served head "( سورة الممتحنة مدنية ، وهي ثلاث عشرة آية )"
  verified on p.225; the as-Saff head "* * * ( سورة الصف مدنية ، وهي أربع عشرة آية )"
  at p.247 pins the end (p.246 still 60:12 عصم الكوافر discussion), plus a hard cut
  at the first 61:1 anchor as belt-and-suspenders (does not fire — no Saff text inside
  the span, verified on the 60:13 segment tail). Locator caveat documented in the
  script: `surah_head_hits` also matches parenthesized cross-references to the surah
  name inside other surahs' tafsir (the vol-19 locator first returned vol-18 p.130,
  which is ad-Dukhan 44 commentary QUOTING "( سورة الممتحنة ـ … )"), so span
  boundaries are verified manually against the served head line + a linear max_ref
  walk (54→55→56→57→58→59→60→61 across vol 19 pp.80-275) — never trusted from the
  locator alone. Imami totals 732 -> 745; total KB 2,045 -> 2,058; verify.py G1-G6
  PASS. Training layer deliberately NOT regenerated (same documented policy).
- Al-Mizan extended to al-Mulk (2026-12-05): 30 more units — surah 67 becomes the
  FOURTH fully-anchored Al-Mizan surah: 30/30 ayahs bracketed-anchored, zero
  merged-segment flags (cleanest Al-Mizan extraction so far — 36 was 78/83, Fatihah
  3/7). Span: eshia book 12016 vol 19 pp. 347-365; the served head
  "( سورة الملك مكية ، وهي ثلاثون آية )" verified at the TAIL of p.347 (followed
  immediately by بسم الله + the تَبارَكَ 67:1 quote; the p.347 head portion is
  at-Tahrim 66:12 discussion, which the 67:1 anchor cleanly excludes from the
  segment); the al-Qalam head "( سورة القلم مكية ، وهي اثنتان وخمسون آية )" sits at
  the very TOP of p.366 and p.365 is still 67:27-30 discussion (كنتم تسألونه) —
  span ends at 365, plus a hard cut at the first 68:1 anchor as belt-and-suspenders
  (does not fire — the Qalam opener is outside the blob). Locator false-positive
  documented again: `surah_head_hits` returned vol-19 p.70 for "الملك" which is
  an-Najm 54 commentary (verified: no 67:1 quote on the page, refs cluster around
  54:16-20); the real span was bracketed by max_ref walk 19/340 (66,4) -> 19/347
  (head) -> 19/351 (67,5) -> 19/366 (Qalam head) and verified manually. Per-verse
  pages 19:347-19:365 all in the extraction report; segment sizes 338-832+ chars.
  Al-Mulk is now a six-work surah (Tabari 30/30, Ibn Kathir 30/30, Qurtubi 30/30,
  Majma' 30/30, Qummi 12/30 honest gap, Al-Mizan 30/30). Imami totals 745 -> 775
  (Al-Mizan 104 -> 134); total KB 2,058 -> 2,088; verify.py G1-G6 PASS; QA battery
  ALL PASS. Training layer deliberately NOT regenerated (same documented policy).
- Al-Mizan extended to Nuh (2026-12-05): 28 more units — surah 71 becomes the FIFTH
  fully-anchored Al-Mizan surah: 28/28 ayahs bracketed-anchored, zero merged-segment
  flags. Span: eshia book 12016 vol 20 pp. 25-36; the served head
  "( سورة نوح مكية وهي ثمان وعشرون آية )" verified at the TOP of p.25 (the opening
  paren quote carries بسم الله + 71:1 as a group block, so the group-quote containment
  threshold keeps 71:1 from anchoring as its own quote on the head page — 71:1 still
  anchored later in the span, per-verse page walk 20/25 head -> 20/26 (71,1) -> 20/36
  (71,28)); p.36 is still Nuh 71:28 (( بيان ) هلاك القوم + « إلخ » المراد بمن دخل
  بيته مؤمنا); the al-Jinn head "( سورة الجن مكية ، وهي ثمان وعشرون آية )" sits at
  char 345 of p.37 (whose tail runs into 72:11) — span ends at 36, hard cut at the
  first 72:1 anchor kept as belt-and-suspenders (does not fire — the Jinn opener sits
  outside the blob). Nuh is now a six-work surah (Tabari 28/28, Ibn Kathir 28/28,
  Qurtubi 28/28, Majma' 28/28, Qummi 13/28 honest gap, Al-Mizan 28/28). Imami totals
  775 -> 803 (Al-Mizan 134 -> 162); total KB 2,088 -> 2,116; verify.py G1-G6 PASS.
  Training layer deliberately NOT regenerated (same documented policy).
- Al-Mizan extended to al-Jinn (2026-12-05): 28 more units — surah 72 becomes the
  SIXTH fully-anchored Al-Mizan surah: 27/28 ayahs bracketed-anchored, ONE honest
  merged-segment flag (72:20, whose text is never re-quoted in « » style inside the
  span — same documented limitation as Fatihah 1:3/1:4). Span: eshia book 12016
  vol 20 pp. 37-59; the served head "( سورة الجن مكية وهي ثمان وعشرون آية )"
  verified at char 343 of p.37 (whose head portion is Nuh 71:28 tail) and the
  al-Muzzammil head "(سورة المزمل مكية وهي عشرون آية)" at char 375 of p.59 (whose
  head portion is Jinn 72:26-28 tail). Two new deterministic opt-in blob cuts were
  added to the fetcher for this span (pure string finds on verified head needles,
  reported into extraction_report.json per surah): HEAD_CUT trims the previous
  surah's tail on the first page (keeps the head onward, so ayah-1 fallback windows
  start at the section head), END_CUT trims the next surah's head on the last page
  (keeps the Jinn 72:26-28 tail that sits BEFORE the Muzzammil head — without it,
  the 72:28 segment would have swallowed the Muzzammil head + 73:1-17 group block).
  Structural discovery recorded: this print's opening group blocks are UNCAPTURABLE
  by the paren-quote regex — every potential close point is the "(" of the next
  (N) ayah marker and the regex requires ")" to close — so opener ayahs (72:1 here,
  71:1 on the Nuh head page) anchor only via later « » re-quotes or fall to the
  flagged merged path; the Jinn tafsil body re-quotes 27 of 28 ayahs in « » style.
  Second gotcha documented: the Muzzammil head is printed WITHOUT the space after
  "(" — "(سورة المزمل" — so the END_CUT needle was verified against the served
  page before registration (the print's own Muzzammil ayah count is 20, the Kufan
  variant — noted, irrelevant to Jinn). al-Jinn is now a six-work surah (Tabari
  28/28, Ibn Kathir 28/28, Qurtubi 28/28, Majma' 28/28, Qummi 22/28 honest gap,
  Al-Mizan 28/28). Imami totals 803 -> 831 (Al-Mizan 162 -> 190); total KB
  2,116 -> 2,144; verify.py G1-G6 PASS. Training layer deliberately NOT
  regenerated (same documented policy).
- Al-Mizan extended to ar-Rahman (2026-12-05): 78 more units — surah 55 becomes
  the SEVENTH fully-anchored Al-Mizan surah and the largest since Ya-Sin: 74/78
  ayahs bracketed-anchored, 4 honest merged-segment flags on short ayahs (55:3
  خلق الانسان, 55:8, 55:39, 55:44 — never re-quoted in « » style in-span, same
  documented limitation as Fatihah 1:3/1:4). Span: eshia book 12016 vol 19
  pp. 92-114; the served head "( سورة الرحمن مكية ، أو مدنية وهي ثمان وسبعون آية )"
  verified at char 744 of p.92 (the print itself HEDGES the Madani/Makki call —
  recorded as printed; the head portion of p.92 is still an-Najm tail + بحث
  apparatus); pp.92-93 are the opener (N)-style group blocks (uncapturable by the
  paren-quote regex — documented in the al-Jinn bullet); the al-Waqi'ah head
  "( سورة الواقعة مكية ، وهي ست وتسعون آية )" sits mid-p.114 whose head portion is
  still Rahman 55:70-area discussion — HEAD_CUT trims the an-Najm tail on p.92 and
  END_CUT trims the Waqi'ah head on p.114 (both needles verified on served pages;
  the deterministic cuts machinery introduced for al-Jinn is reused opt-in).
  Locator caveat fired again as documented: p.94 contains "سورة الرحمن" as a
  CROSS-REFERENCE inside 55:1 tafsil, not a head — boundaries verified manually by
  max_ref walk 19/89 (54,48) -> 19/92 (head) -> 19/93 (55,13) -> 19/111 (55,78
  بحث) -> 19/114 (Waqi'ah head) -> 19/115 (56,3). ar-Rahman is now a six-work
  surah (Tabari 78/78, Ibn Kathir 78/78, Qurtubi 78/78, Majma' 78/78, Qummi 55/78
  honest gap, Al-Mizan 78/78). Imami totals 831 -> 909 (Al-Mizan 190 -> 268);
  total KB 2,144 -> 2,222; verify.py G1-G6 PASS; QA battery ALL PASS. Training
  layer deliberately NOT regenerated (same documented policy).
- phase4c-qummi-recovery (2026-12-05): the 154-verse Qummi gap on ingested ayat was
  decomposed against the edition's own TOC: 117 ayat have TOC pericopes whose segments
  the text-anchor matcher could not bound (short ayat quoted only in unbracketed group
  blocks or 2-word fragments — e.g. 55:2-4 "علم القرآن/خلق الانسان/علمه البيان" all sit
  in one unbracketed block before the Hadir hadith) and were recovered as MERGED
  pericope-bounded segments (window cut at the nearest anchored-ayah boundaries,
  start refined to the verse's own folded occurrence when printable; deterministic,
  string-matching only, no recall); 37 ayat have NO pericope in the edition TOC and
  remain honest gaps (1:[2,5], 2:[5,7,21,22,24,139,141], 6:[85,86,87]..., full list in
  raw/sources/tafsir_al_qummi/extraction_report.json uncovered_verses). Imami totals
  909 -> 1,026 (Qummi 285 -> 402); total KB 2,222 -> 2,339; verify.py G1-G6 PASS;
  QA battery ALL PASS; tests/test_imami_qummi.py 14/14. Training layer deliberately
  NOT regenerated (same documented policy). Cross-check sources surveyed for the
  37 no-pericope ayat (قران نور ecosystem): noorlib.ir book 1446 carries the SAME
  Jazayeri-edition transcription with an explicit rights statement (نشر غير مجاز
  المحتوى — bulk extraction excluded, mirrors almizan.org posture); quran.inoor.ir
  (پایگاه جامع قرآنی) is RCIS-authored per-ayah content (same rights posture);
  eshia book 94787 is an IMAGE-only scan (no text layer, unusable for verbatim
  extraction); archive.org OCR copies are unreliable for G1 verbatim gates — all
  recorded in docs/SOURCE_FINDINGS_2026-12-05.md.
- Kutub al-Sittah / Kutub al-Arba'a base texts pending sanctioned ingestion (only
  individual hadith pages + targeted commentary windows are stored, per-license-route).
- 7th work, Tafsir Kenz al-Daqa'iq wa-Bahr al-Ghara'ib (2026-12-05): Mirza Muhammad
  al-Mashhadi al-Qummi (d. 1125 AH / 1713 CE), the second hadith-based (riwayat-class)
  Imami witness beside Tafsir al-Qummi. 62 units = Fatiha 7/7 + Baqarah 55/55 for the
  ingested verse set — FULL coverage, zero honest gaps on these surahs. Source located
  through the Quran Noor portal lead (quran.inoor.ir verse-commentary entries carry
  noorlib.ir book/page anchors for this work — consistent with
  docs/SOURCE_FINDINGS_2026-12-05.md: Noor ecosystem stays excluded for bulk extraction,
  so the work was ingested from the already-classified eshia host, book 12022, Qom:
  Mu'assasat al-Nashr al-Islami 1407 AH print, ed. Haj Aqa Mojtaba al-Iraqi). eshia
  serves NO out-of-range TOC for this book, so surah spans were located by a full
  linear probe walk over all 1,404 pages (coverage_walk.json) verified against served
  surah-head markers ('[سورة الفاتحة]' vol1 p23, '[سورة البقرة]' vol1 p71, 'سورة آل
  عمران' vol2 p8); the edition's editor introduction (vol1 pp.1-22) is excluded from
  all spans. The 1407 print's hosted volumes cover only surahs 1-4 (later Kenz volumes
  are not hosted — honest scope note). Anchoring: longest consecutive word-run under
  the nospace fold (the print quotes verses with straight double quotes, so the
  bracketed-quote pass is inert); windows are page-grain cut with a progressive
  min-window fallback; twin-text pairs (2:134/2:141, identical folded text) carry an
  explicit ambiguity flag. Author PD worldwide by duration; transcription
  use-with-notice (same host class as Majma/Qummi); LICENSE_AUDIT addendum +
  permission letter appended. Imami totals 1,026 -> 1,088; total KB 2,339 -> 2,401;
  verify.py G1-G6 PASS; QA battery ALL PASS incl. the new 2f Kenz integrity block.
  Training layer deliberately NOT regenerated (same documented policy).
  ONBOARDING CONTINUATION (2026-12-08, sessions 16-17): the Kenz work completed
  its hosted-print scope — surah 3 (Ali 'Imran, session 16) 200 verses scaffolded
  + Kenz vol2 pp. 8-334: 200/200 anchored, zero honest gaps; surah 4 (An-Nisa,
  session 17) 176 verses scaffolded (arabic_text fold-verified 176/176 against
  the stored Tanzil uthmani, zero mismatches) + Kenz vol2 pp. 335-703 (span
  pre-wired session 16, head-marker basis in spans.json): 176/176 anchored, zero
  honest gaps. The riwayat compilation quotes every verse of all three hosted
  surahs — Kenz 62 -> 262 -> 438 units. SFT train layer expanded 407 -> 783
  (surah 3 +200, surah 4 +176, canonical compile_v2 composer via
  expand_sft_surah.py; flats rebuilt; DPO/probe deliberately untouched —
  documented policy). Imami 1,569 -> 1,745; total KB 2,882 -> 3,058; 14 surahs,
  815 verses. verify.py G1-G6 PASS (815 raw files); QA battery ALL PASS
  (re-baselined); plugin 9/9 v0.5.0.
  SUNNI-SIDE FILL (2026-12-08, session 17 continuation): the full PD Arabic
  Sunni side now covers ALL 14 surahs — 1,128 new units fetched via
  api.quran.com (Tabari 200+176, Ibn Kathir 200+176, Qurtubi 200+176 for
  surahs 3+4; the four known Tabari 404s on 55:36/51/53 + 72:2 remain the only
  honest Sunni gaps) — Sunni 1,313 -> 2,441 (Tabari 435 -> 811, Ibn Kathir
  439 -> 815, Qurtubi 439 -> 815); total KB 3,058 -> 4,186. The Imami store
  was rebuilt work-by-work after the Sunni ingest (append-with-dedup
  semantics; 1,745 Imami units restored byte-identical). SFT rows for surahs
  3+4 re-composed from the enriched KB (Sunni excerpts now in the answers);
  flats rebuilt. verify.py G1–G6 PASS; QA battery ALL PASS; plugin 9/9 v0.6.0.
- SURAH 76 (AL-INSAN) ONBOARDING (2026-12-09, session 18): 15th surah joins the KB —
  the first beyond the hosted Kenz scope, carried by every work except Kenz/Ayyashi.
  Chain: 31 verses scaffolded (api.quran.com v4; arabic_text fold-verified 31/31 against
  the sha256-checked Tanzil uthmani, zero mismatches) -> corpus morphology re-ingested
  (846 verse files) -> Qummi vol 2 pp.398-399 (TOC-planned; full all-surah rebuild +
  phase4c recovery re-applied: 16 anchored + 7 merged = 23/31, honest gaps 76:4,9,10,11,
  12,29,30,31 no TOC pericope) -> Majma' vol 10 pp.608-626, located by content probe walk
  (75 refs end p.607; 76 refs incl. 76:31 run through p.626; p.627 divider; 77 opens
  p.628): 23 anchored + 8 merged-with-neighbor = 31/31 -> SUNNI fill via api.quran.com
  (Tabari 31, Ibn Kathir 31, Qurtubi 31 — 93 fetches; the four known Tabari 404s
  55:36/51/53 + 72:2 retried LIVE 2026-12-09 and still 404, honest gaps stay) ->
  Al-Mizan vol 20 pp.119-143, head-verified "( سورة الدهر مدنية وهي إحدى وثلاثون آية )"
  = 31 Madani ayat (the print titles Al-Insan as ad-Dahr; al-Qiyamah head p.102,
  Mursalat head p.144 pins the end — boundary via HEAD-line probe, NOT a ref walk,
  the cross-quote-dense band pp.69/74 being the documented false-positive class):
  30/31 anchored, honest gap 76:16 -> full Imami restore chain (append-with-dedup
  semantics, all from sha-pinned substrates) -> KB 4,186 -> 4,712 (Sunni 2,534 /
  Imami 2,178) -> coverage refreshed (846 verses, 15 surahs) -> verify.py G1-G6 PASS
  (846 raw files) -> SFT +31 rows via the canonical composer (783 -> 814), flats
  rebuilt 814/32/364/32 -> QA battery re-baselined (846 verses, 15 surahs, sft 814)
  ALL PASS -> plugin s76 asserts added, 9/9, v0.7.0 -> README/ANNOUNCEMENT/PROGRESS
  refreshed. DPO/probe deliberately untouched (documented policy — rejected-side
  generation not re-run).

- SURAH 77 (AL-MURSALAT) ONBOARDING (2026-12-09, session 19): 16th surah joins the KB —
  the span starts were evidence-adjacent to session 18's boundary work, so both eshia
  spans were pinned by bounded probe walks BEFORE any fetch (new reusable diagnostic
  scripts/diag_walk_s77.py). Chain: 50 verses scaffolded (api.quran.com v4; arabic_text
  fold-verified 50/50 against the sha256-checked Tanzil uthmani, zero mismatches) ->
  corpus morphology re-ingested (896 verse files) -> Qummi vol 2 p.400: the edition's
  own TOC lists BOTH Mursalat pericopes on a single page (78 opens 401 — TOC-pinned);
  19 anchored + 30 phase4c merged recoveries = 49/50, honest gap 77:13 -> Majma' vol 10
  pp.628-636, probe-walked (77 refs 628-636 max 77:46; p.637 = the An-Naba head
  "(78, 'النبإ مكية و آياتها أربعون')" + 78:40 ref): 27 anchored + 23 merged-with-neighbor
  = 50/50 -> SUNNI fill via api.quran.com (145 fetches: Tabari 48, Ibn Kathir 47,
  Qurtubi 50; FIVE new upstream 404s — Tabari 77:16/17, Ibn Kathir 77:14/18/23 —
  retried live twice and still 404, honest gaps) -> Al-Mizan vol 20 pp.144-157, head
  p.144 verified session 18 (session-19 walk: first 77 refs p.145, last 77-only page
  157, p.158 = first 78:1 refs): 43 anchored + 7 merged-with-neighbor = 50/50.
  MACHINE LESSON (targets ordering): ingested_targets() keys Al-Mizan targets off
  3-digit per-verse text substrates, which ingest_commentary.py builds — running the
  Mizan fetch before the Sunni ingest yields targets(77)=[] and 0/0 (caught by the
  anchored-count print, root-caused to the \d{3}-\d{3} regex, fixed by reordering:
  Sunni fill -> ingest_commentary -> Mizan rebuild). Chain resumed: full Imami restore
  (append-with-dedup, all from sha-pinned substrates: Qummi 823, Majma 520, Mizan 500,
  Ayyashi 46, Kenz 438) -> KB 4,712 -> 5,006 (Sunni 2,679 / Imami 2,327; +294 surah-77
  units, deltas reconcile exactly) -> coverage refreshed (896 verses, 16 surahs) ->
  verify.py G1-G6 PASS (896 raw files) -> SFT +50 rows via the canonical composer
  (814 -> 864), flats rebuilt 864/32/364/32 -> QA battery re-baselined (896 verses,
  16 surahs, sft 864) ALL PASS -> plugin s77 asserts added, 9/9, v0.8.0 ->
  README/ANNOUNCEMENT/PROGRESS refreshed. DPO/probe deliberately untouched
  (documented policy — rejected-side generation not re-run).

- SURAH 78 (AN-NABA) ONBOARDING (2026-12-09, session 20): 17th surah joins the KB —
  NEXT_OPENER (78,1) had been wired in session 19, so all three eshia spans were pinned
  by bounded probe walks BEFORE any fetch (new reusable diagnostic scripts/diag_walk_s78.py,
  covering Majma + Mizan + Qummi in one tool). Chain: 40 verses scaffolded (api.quran.com v4;
  arabic_text fold-verified 40/40 against the sha256-checked Tanzil uthmani, zero mismatches)
  -> metadata patched -> Sunni fill via api.quran.com (120 fetches: Tabari/IK/Qurtubi 40 each,
  ZERO new upstream 404s — the five surah-77 404s unchanged, honest) -> Majma' vol 10 pp.637-648
  (p.637 = An-Naba head "(78, 'النبإ مكية و آياتها أربعون')" = 40 ayat matching Tanzil with a
  78:40 ref; refs 78:1@p.639 -> 78:40@p.647; p.649 = An-Nazi'at head = 46 ayat): 22 anchored
  + merged flags = 40/40 -> Al-Mizan vol 20 pp.158-178 (78:1@p.158; 78:39-40@pp.175-176;
  zero-ref بحث tail p.178; first 79:1 refs p.179): 37 anchored + 3 merged = 40/40.
  NEW MACHINERY — opt-in QUMMI_SPAN_OVERRIDES (scripts/fetch_qummi_eshia.py): the TOC-driven
  plan alone gave span 401-401 (12/40 anchored) because the content-extend rule requires
  verse-text refs and p.402 quotes none — but evidence walk + cached-page inspection proved
  the An-Naba head sits MID-p.401 (print head count "41" vs Tanzil 40, honestly noted; the
  scaffold gate stays Tanzil) and commentary flows onto p.402: the الأحقاب riwaya at p.402 top
  ("قال: الأحقاب السنين- و الحقب ثمانون سنة...") directly continues the 78:22 variant reading
  quoted at p.401 tail ("للطاغين مآبا أي منزلا لابثين فيها أحقابا [1]") up to the An-Nazi'at
  head line mid-p.402. The override wires span 401-402 + an exact codepoint-escaped head-line
  cut needle (diacritic-order-safe; loud SystemExit if absent; other surahs byte-identical):
  rebuild -> 18/40 anchored, surah 77 unchanged 19/50 -> phase4c merged recovery +19 = 37/40
  (honest gaps 78:4/5/22) -> ingest chain: Qummi 823 -> 860, Majma 520 -> 560,
  ingest_commentary Sunni rebuild (2,799) -> Mizan fetch + ingest 500 -> 540 -> full Imami
  restore (append-with-dedup: Qummi 860, Majma 560, Mizan 540, Ayyashi 46, Kenz 438) ->
  KB 5,006 -> 5,243 (Sunni 2,799 / Imami 2,444; +237 units, deltas reconcile exactly) ->
  morphology re-ingested (936 verse files) -> coverage refreshed (936 verses, 17 surahs) ->
  verify.py G1-G6 PASS (936 raw files) -> SFT +40 rows via the canonical composer
  (864 -> 904), flats rebuilt 904/32/364/32 -> QA battery re-baselined (936 verses, 17 surahs,
  sft 904) ALL PASS -> plugin s78 asserts added, 9/9, v0.8.1 -> README/ANNOUNCEMENT/PROGRESS
  refreshed. DPO/probe deliberately untouched (documented policy — rejected-side
  generation not re-run).

- SURAH 79 (AN-NAZI'AT) ONBOARDING (2026-12-10, session 21): 18th surah joins the KB —
  all three eshia spans pinned by bounded probe walks BEFORE any fetch, reusing the
  session-20 diagnostic (scripts/diag_walk_s78.py is generic: `majma|MIZAN|qummi START
  END`). Chain: 46 verses scaffolded (api.quran.com v4; arabic_text fold-verified 46/46
  against the sha256-checked Tanzil uthmani, zero mismatches) -> metadata already complete
  from the fixed scaffold (page_number 583-584) -> Sunni fill via api.quran.com (138
  fetches: Tabari/IK/Qurtubi 46 each, ZERO new upstream 404s — the nine documented 404s
  unchanged, retried live, honest) -> ingest_commentary Sunni rebuild 2,799 -> 2,937 ->
  Majma' vol 10 pp.649-660 (p.649 TOP = An-Nazi'at head "(79, 'النازعات مكية و آياتها ست
  و أر[بعون]')" = 46 ayat matching Tanzil; refs 79:6@p.651 -> 79:46@p.660; p.661 TOP =
  Abasa head) -> SPANS[79] wired -> Majma fetch+ingest 560 -> 606 (24 anchored + merged
  flags = 46/46, short ayahs 79:38/40/42 merged with neighbors, honest detection limit)
  -> Al-Mizan vol 20 pp.179-198 (first 79:1 refs p.179 exactly as session 20 observed;
  pp.182-184 بحث apparatus + cross-quotes; p.198 last 79-only refs 79:40/44/46; the Abasa
  head "( سورة عبس مكية وهي اثنان وأربعون آية )" verified at char 2 of p.199 — print head
  count 42 vs Tanzil 40 noted honestly) -> SPANS[79] + NEXT_OPENER (80,1) wired -> Mizan
  fetch + ingest 540 -> 586 (39 anchored + 7 merged = 46/46) -> Qummi: TOC plan gave
  span 402-403 (An-Nazi'at p.402, Abasa p.404) — NEW span override 402-404 with the
  cut needle extracted PROGRAMMATICALLY from the served p.404 text ("80 سُورَةُ عَبَسَ
  مَكِّيَّةٌ" mid-p.404; diacritic-order trap: the typed 78-style spelling does NOT match
  the served codepoints — cf. \u064f before \u0648; needle verified unique in the blob,
  loud SystemExit if absent): 25/46 anchored + 9 phase4c merged recoveries = 34/46
  (honest gaps 79:5/15/17/18/19/20/21/22/31/37/38/39; other surahs byte-identical: 77
  unchanged 19/50, 78 unchanged 18/40) -> ingest chain: Qummi 860 -> 894 -> full Imami
  restore (append-with-dedup: Qummi 894, Majma 606, Mizan 586, Ayyashi 46, Kenz 438) ->
  KB 5,243 -> 5,507 (Sunni 2,937 / Imami 2,570; +264 units, deltas reconcile exactly:
  +138 Sunni [46x3 works], +46 Majma, +34 Qummi, +46 Mizan; Ayyashi/Kenz 0 = honest
  work-scope) -> morphology re-ingested (982 verse files) -> coverage refreshed (982
  verses, 18 surahs) -> verify.py G1-G6 PASS (982 raw files) -> SFT +46 rows via the
  canonical composer (904 -> 950), flats rebuilt 950/32/364/32 -> QA battery re-baselined
  (982 verses, 18 surahs, sft 950) ALL PASS + new surah-79 integrity block -> plugin s79
  asserts added, 9/9, v0.9.0 -> README/ANNOUNCEMENT/PROGRESS refreshed. DPO/probe
  deliberately untouched (documented policy — rejected-side generation not re-run).

- Surah 81 (At-Takwir) onboarding (2026-12-10, session 23): 29 verses scaffolded
  (api.quran.com v4) — ayah count derived from the sha256-anchored Tanzil uthmani substrate
  FIRST (sura index=81 block → 29 ayat; the print heads agree: Qummi 'تسع و عشرون 29' at
  p.407 char 0, Majma 'التكوير مكية و آياتها تسع و عش' TOP p.670, Mizan '( سورة التكوير
  مكية وهي تسع وعشرون آية )' char 1013 MID-p.212), fold-verified scaffold 29/29, ZERO
  mismatches; metadata At-Takwir/التكوير, mushaf page 586. Spans probe-walked BEFORE fetch:
  Qummi TOC plan pp.407-408 — diag walk showed 81:22-29 commentary continues through p.409
  (TOC hi=408 would have truncated it) → span override 407-409 with the Infitar head-line
  cut needle extracted PROGRAMMATICALLY from the served p.409 text ('82 سُورَةُ
  الْإِنْفِطَارِ مَكِّيَّةٌ', announced 19 ayat = substrate count, print marker precedes
  the head; needle unique count=1 in the 407-409 blob, loud SystemExit if absent; the
  session-22 Takwir needle reused as evidence — extraction, never typing); Majma vol 10
  pp.670-678 (81 refs p.671-676 incl. footnoted الخنس 81:15-16 / بضنين 81:19-24 back-refs
  through p.678, ZERO 82-title hits in folded pp.676-678, Infitar head '(82) سورة انفطرت
  مكية و آياتها تسع عشرة (19)' opens p.679 — page-aligned end, no cut needed); Mizan vol 20
  pp.212-222 (HEAD_CUT '( سورة التكوير' — same needle as END_CUT[80], one line two roles;
  the Infitar head '( سورة الانفطار مكية وهي تسع عشرة آية )' sits on p.222 folded 'سوره'
  @152/'الانفطار' @157/'مكيه' @166 — p.223 opens with the Takwir closing formula
  'والسورة مكية بلا كلام' then 82:1 quotes directly, NO formal head there; END_CUT +
  NEXT_OPENER (82,1) belt-and-suspenders). Chain: Sunni fill 87 fetches (86 ok, ONE new
  upstream 404: Tabari 81:9 — retried + direct API 404 confirmed, recorded honest gap, never
  worked around) -> Sunni rebuild 3,063 -> 3,149. Qummi 21 anchored + 6 phase4c merged
  recoveries = 27/29 (honest gaps 81:14 no-TOC-pericope + 81:26) -> 962; Majma 8 anchored +
  21 merged flags = 29/29 -> 677; Mizan 24 anchored + 3 merged 81:9/19/21 = 27/29 (honest
  gaps 81:8 + 81:29 apparatus-split) -> 654; full Imami restore (Qummi 962, Majma 677,
  Mizan 654, Ayyashi 46, Kenz 438) -> KB 5,757 -> 5,926 (Sunni 3,149 / Imami 2,777; +169
  units, deltas reconcile exactly). Morphology re-ingested (1,053 verse files) -> coverage
  refreshed (1,053 verses, 20 surahs) -> verify.py G1-G6 PASS (1,053 raw files) -> SFT +29
  rows via the canonical composer (992 -> 1,021), resplit TRAIN_SURAHS refreshed to the
  16-surah set (fail-loud guard caught the stale 8-surah list), flats rebuilt
  1,021/32/364/32 -> QA battery re-baselined (1,053 verses, 20 surahs, sft 1,021) ALL PASS
  + new surah-81 integrity block -> plugin s81 asserts added, 9/9, v0.10.0 -> v0.11.0 ->
  README/ANNOUNCEMENT/PROGRESS refreshed. DPO/probe deliberately untouched (documented
  policy — rejected-side generation not re-run).

- Surah 82 (Al-Infitar) onboarding (2026-12-10, session 24): 19 verses scaffolded
  (api.quran.com v4) — ayah count derived from the sha256-anchored Tanzil uthmani substrate
  FIRST (sura index=82 block → 19 ayat; the print heads agree: Qummi '82' marker +
  'سُورَةُ الْإِنْفِطَارِ مَكِّيَّةٌ وَ آيَاتُهَا تِسْعَ عَشْرَةَ 19' MID-p.409 (folded-coordinate
  extraction — the bare/typed forms do not match the served diacritics, the documented trap),
  Majma 'انفطرت مكية و آياتها تسع عشرة' TOP p.679, Mizan '( سورة الانفطار مكية وهي تسع عشرة
  آية )' char 185 MID-p.222), fold-verified scaffold 19/19 ZERO mismatches; metadata
  Al-Infitar/الإنفطار, mushaf page 587. Spans probe-walked BEFORE fetch (diag_walk_s78.py):
  Qummi TOC plan (409,409) EXACT (Mutaffifin pericope starts p.410) but the 81:29-area tail
  PRECEDES the Infitar head on p.409 → NEW session-24 "head" cut in QUMMI_SPAN_OVERRIDES
  (keep-FROM-needle-onward, mirroring the Mizan HEAD_CUT class; same needle string as
  OVERRIDES[81]["cut"] — one line two roles; count=1 verified, loud SystemExit if absent;
  the ov["hi"]/ov["cut"] accesses made key-conditional so older entries stay byte-identical);
  Majma vol 10 pp.679-683 (Infitar head TOP p.679 with nrefs=0 — no cut needed; 82 refs
  p.680 82:19 بحث area incl. a 2:175 cross-ref through p.683 82:12/13/15/18/19; p.684 is a
  205-byte empty divider EXCLUDED per the session-18 surah-76 divider precedent; Mutaffifin
  head 'المطففين مكية و آياتها ست و ثل' opens p.685); Mizan vol 20 pp.222-229 (HEAD_CUT
  '( سورة الانفطار' — same needle as END_CUT[81], one line two roles; 82 refs p.223 82:4/82:5
  through p.229 82:19 بحث tail; Mutaffifin head '( سورة المطففين مكية أو مدنية وهي ست وثلاثون
  آية )' char 547 MID-p.229, print count 36 = Tanzil surah-83 count; END_CUT + NEXT_OPENER
  (83,1); BOTH needles count=1 verified by a pre-fetch gate script before any fetch). Chain:
  Sunni fill 57 fetches (56 ok, ONE new upstream 404: Tabari 82:2 — retried + direct API 404
  confirmed TWICE, recorded honest gap, never worked around) -> Sunni rebuild 3,149 -> 3,205.
  Qummi 16 anchored + 2 phase4c merged recoveries = 18/19 (1 honest gap) -> 980; Majma
  8 anchored + 11 merged flags = 19/19 -> 696; Mizan 17 anchored + 2 merged = 19/19 -> 673
  (NOTE: the first Mizan fetch segmented 0/0 because it resolves targets from the SUNNI text
  substrates — the rebuild had not run yet; re-ordered Sunni-rebuild-before-Imami-fetch per
  the session-23 chain and re-fetched, 17/19); full Imami restore (Qummi 980, Majma 696,
  Mizan 673, Ayyashi 46, Kenz 438) -> KB 5,926 -> 6,038 (Sunni 3,205 / Imami 2,833; +112
  units, deltas reconcile exactly: Sunni 57 fetches − 1 Tabari 404, Imami 18+19+19).
  Morphology re-ingested (1,072 verse files) -> coverage refreshed (1,072 verses, 21 surahs)
  -> verify.py G1-G6 PASS (1,072 raw files) -> SFT +19 rows via the canonical composer
  (1,021 -> 1,040), resplit TRAIN_SURAHS refreshed to the 17-surah set, flats rebuilt
  1,040/32/364/32 -> QA battery re-baselined (1,072 verses, 21 surahs, sft 1,040) ALL PASS
  + new surah-82 integrity block 2k -> plugin s82 asserts, v0.11.0 -> v0.12.0 ->
  README/PROGRESS refreshed. DPO/probe deliberately untouched (documented
  policy — rejected-side generation not re-run).

- Surah 83 (Al-Mutaffifin) onboarding (2026-12-10, session 25): 36 verses scaffolded
  (api.quran.com v4; ayah count derived from the pinned Tanzil substrate FIRST — sura
  index=83 -> 36 ayat; all three print heads agree: Qummi '83' marker + 'سُورَةُ الْمُطَفِّفِينَ
  مَكِّيَّةٌ [1] آيَاتُهَا سِتٌّ وَ ثَلَاثُونَ 36' MID-p.410 via folded-coordinate extraction,
  Majma 'المطففين مكية و آياتها ست و ثل' TOP p.685, Mizan '( سورة المطففين مكية أو مدنية وهي
  ست وثلاثون آية )' char 547 MID-p.229); scaffold 36/36 fold-verified ZERO mismatches, metadata
  Al-Mutaffifin/المطففين mushaf pages 587-589. Spans probe-walked BEFORE fetch (diag_walk_s78.py
  reused): Qummi TOC plan (410,411) overridden by TWO served-text facts — the 82 theology tail
  (وَ الْإِلَهِيَّةَ لِلَّهِ وَحْدَهُ لَا شَرِيكَ لَهُ.) precedes the 83 head MID-p.410 -> head-cut
  needle '83 سُورَةُ الْمُطَفِّفِينَ مَكِّيَّةٌ' (keep-FROM-needle-onward), AND 83 commentary runs
  onto p.412 (chars 0-895, the هَلْ جُوزِيَ الْكُفَّارُ بحث tail) before the Inshiqaq head -> hi=412
  + cut needle '84 سُورَةُ الْإِنْشِقَاقِ مَكِّيَّةٌ' (keep-BEFORE-needle); BOTH needles extracted
  PROGRAMMATICALLY via folded-coordinate back-mapping (the typed forms count=0 — the
  diacritic-order trap again), count=1 verified by the pre-fetch gate before any fetch; Majma
  vol 10 pp.685-694 (head TOP p.685 36-ayat print count = substrate, 83 refs p.686-694 incl.
  83:36 the LAST ayah, Inshiqaq head 'انشقت مكية و آياتها خمس و عشرو' = 25 ayat opens p.695 — no
  cut); Mizan vol 20 pp.229-240 (HEAD_CUT '( سورة المطففين' char 547 of p.229 — one line two roles
  with END_CUT[82]; 83 refs p.230-239 incl. 83:27-83:36; p.240 still 83 tail; Inshiqaq head
  '( سورة الانشقاق مكية وهي خمس وعشرون آية )' char 1241 MID-p.240, print count 25 = Tanzil
  surah-84 count -> END_CUT keeps the 83 tail; NEXT_OPENER (84,1); AYAH_COUNTS[83]=36). Chain:
  Sunni fill 108 fetches (36x3, ZERO new 404s — the eleven documented 404 keys are all pre-83,
  retried, honest) -> Sunni rebuild 3,205 -> 3,313 -> Qummi 24 anchored + 12 phase4c merged
  recoveries = 36/36 (ZERO honest gaps — first surah since 4 with full Qummi coverage) -> 1,016;
  Majma 23 anchored + 13 merged = 36/36 -> 732; Mizan 32 anchored + 2 merged = 34/36 (honest
  gaps 83:5 no-printable-run + 83:16 non-contiguous) -> 707; Ayyashi/Kenz 0 = honest work-scope;
  full Imami restore (Qummi 1,016, Majma 732, Mizan 707, Ayyashi 46, Kenz 438) -> KB 6,038 ->
  6,252 (Sunni 3,313 / Imami 2,939; +214 units, deltas reconcile exactly). Morphology re-ingested
  (1,108 verse files) -> coverage refreshed (1,108 verses, 22 surahs) -> verify.py G1-G6 PASS
  (1,108 raw files) -> SFT +36 rows via the canonical composer (1,040 -> 1,076), resplit
  TRAIN_SURAHS refreshed to the 18-surah set, flats rebuilt 1,076/32/364/32 -> QA battery
  re-baselined (1,108 verses, 22 surahs, sft 1,076) ALL PASS + new surah-83 integrity block 2l ->
  README/ANNOUNCEMENT/PROGRESS refreshed. DPO/probe deliberately untouched (documented policy —
  rejected-side generation not re-run).

- Surah 84 (Al-Inshiqaq) onboarding (2026-12-11, session 26): 25 verses scaffolded
  (api.quran.com v4; ayah count derived from the pinned Tanzil substrate FIRST — sura
  index=84 -> 25 ayat; all three print heads agree: Qummi '84' marker + 'سُورَةُ الْإِنْشِقَاقِ
  مَكِّيَّةٌ آيَاتُهَا خَمْسٌ وَ عِشْرُونَ 25' MID-p.412 char 892 via folded-coordinate
  extraction, Majma '(84) سورة انشقت مكية و آياتها خمس و عشرون (25)' TOP p.695 char 16 — the
  print's own apparatus notes the 22/25 Basri-Shami count variant, the substrate count
  governs, Mizan '( سورة الانشقاق مكية وهي خمس وعشرون آية )' char 1241 MID-p.240); scaffold
  25/25 fold-verified ZERO mismatches, metadata Al-Inshiqaq/الإنشقاق mushaf page 589. Spans
  probe-walked BEFORE fetch (diag_walk_s78.py + three new probe scripts): Qummi — the 84 head
  sits MID-p.412 with the 83 بحث tail preceding it -> head-cut needle '84 سُورَةُ الْإِنْشِقَاقِ
  مَكِّيَّةٌ' (byte-identical to OVERRIDES[83].cut — one line two roles, asserted by probe),
  AND 84 commentary runs through p.413 up to the Buruj head '85 سُورَةُ الْبُرُوجِ مَكِّيَّةٌ
  آيَاتُهَا اثْنَتَانِ وَ عِشْرُونَ 22' at orig char 1612 -> hi=413 + cut needle (keep-BEFORE-
  needle); BOTH needles extracted PROGRAMMATICALLY via folded-coordinate back-mapping (the
  typed forms count=0 — the diacritic-order trap again), count=1 verified by the pre-fetch
  gate before any fetch; Majma vol 10 pp.695-702 (head TOP p.695, 84 refs pp.696-702 incl.
  84:15/84:20/84:22, Buruj head opens p.703 — a 461-byte PURE head page with zero 84 content,
  full page text printed by the probe — no cut needed); Mizan vol 20 pp.240-247 (HEAD_CUT
  '( سورة الانشقاق' char 1241 of p.240 — one line two roles with END_CUT[83]; 84 refs p.241-246
  incl. 84:1-84:23; p.247 head portion still 84 tail with NO 85 refs pre-head, then the Buruj
  head '( سورة البروج مكية وهي اثنتان وعشرون آية )' char 1479 MID-p.247, print count 22 =
  Tanzil surah-85 count -> END_CUT keeps the 84 tail; NEXT_OPENER (85,1); AYAH_COUNTS[84]=25).
  Chain: Sunni fill 75 fetches (25x3, ZERO new 404s — the eleven documented 404 keys are all
  pre-84, retried, honest) -> Sunni rebuild 3,313 -> 3,388 -> Qummi 15 anchored + 10 phase4c
  merged recoveries = 25/25 (ZERO honest gaps — SECOND full-Qummi surah after 83) -> 1,041;
  Majma 12 anchored + 13 merged = 25/25 -> 757; Mizan 23 anchored + 1 merged = 24/25 (honest
  gap 84:11 no-printable-run) -> 731; Ayyashi/Kenz 0 = honest work-scope; full Imami restore
  (Qummi 1,041, Majma 757, Mizan 731, Ayyashi 46, Kenz 438) -> KB 6,252 -> 6,401 (Sunni 3,388 /
  Imami 3,013; +149 units, deltas reconcile exactly). Morphology re-ingested (1,133 verse
  files) -> coverage refreshed (1,133 verses, 23 surahs) -> verify.py G1-G6 PASS (1,133 raw
  files) -> SFT +25 rows via the canonical composer (1,076 -> 1,101), resplit TRAIN_SURAHS
  refreshed to the 19-surah set, flats rebuilt 1,101/32/364/32 -> QA battery re-baselined
  (1,133 verses, 23 surahs, sft 1,101) ALL PASS + new surah-84 integrity block 2m ->
  README/ANNOUNCEMENT/PROGRESS refreshed. DPO/probe deliberately untouched (documented policy —
  rejected-side generation not re-run).

- Surah 80 (Abasa) onboarding (2026-12-10, session 22): 42 verses scaffolded (api.quran.com
  v4) — SUBSTRATE CORRECTION: the sha256-anchored Tanzil uthmani substrate has 42 ayat for
  surah 80 (ووجوه يومئذ عليها غبرة / ترهقها قترة = separate ayat 40+41, the Kufan split,
  verified programmatically via the XML index attributes); the classical prints' '42' MATCHES
  the substrate (the session-21 'print 42 vs Tanzil 40' note described the standard Hafs
  mushaf count from memory, NOT the substrate); the scaffold gate caught the initial 40-key
  undercount before propagation -> keys 80:41/80:42 scaffolded -> 42/42 fold-verified, ZERO
  mismatches; AYAH_COUNTS[80]=42 wired. Spans pinned by probe walks BEFORE fetch (Majma vol 10
  pp.661-669, Abasa head TOP p.661 42-ayat print count, Takwir head TOP p.670; Mizan vol 20
  pp.199-212, Abasa head TOP p.199, Takwir head '( سورة التكوير مكية وهي تسع وعشرون آية )'
  at char 1013 MID-p.212 -> END_CUT keeps the 80 tail; Qummi span override 404-407 with the
  Takwir head-line cut needle extracted PROGRAMMATICALLY from the served p.407 text — spelled
  سِورَةُ التَّكْوِيرُ (kasra on س, damma-ending) with NO '81 ' print marker, so the typed
  damma-form does not match; needle unique count=1 in the blob, loud-fail if absent).
  Sunni fill 126 fetches (42x3, ZERO new 404s) -> Sunni rebuild 2,937 -> 3,063. Qummi 20
  anchored + 21 phase4c merged recoveries = 41/42 (honest gap 80:18) -> 935; Majma 24 anchored
  + merged flags = 42/42 -> 648; Mizan 31 anchored + 10 merged = 41/42 (honest gap 80:16) ->
  627; full Imami restore (Qummi 935, Majma 648, Mizan 627, Ayyashi 46, Kenz 438) -> KB
  5,507 -> 5,757 (Sunni 3,063 / Imami 2,694; +250 units, deltas reconcile exactly). Morphology
  re-ingested (1,024 verse files) -> coverage refreshed (1,024 verses, 19 surahs) -> verify.py
  G1-G6 PASS (1,024 raw files) -> SFT +42 rows (950 -> 992), flats rebuilt 992/32/364/32 ->
  QA battery re-baselined (1,024 verses, 19 surahs, sft 992) ALL PASS + new surah-80 integrity
  block -> plugin s80 asserts added, 9/9, v0.10.0 -> README/ANNOUNCEMENT/PROGRESS refreshed.
  DPO/probe deliberately untouched (documented policy — rejected-side generation not re-run).

- 8th work, Tafsir al-Ayyashi (2026-12-06, phase4e): Muhammad ibn Mas'ud al-Ayyashi
  al-Sulami al-Samarqandi (d. ~320 AH / ~932 CE) — the EARLIEST hadith-based
  (riwayat-class) Imami witness in the dataset, one of only two extant early Imami
  hadith-tafsirs (with al-Qummi). 46 units = Fatihah 7/7 + Baqarah range 26/55 +
  al-An'am 74-90 11/17 + al-Tawba 9:114 1/1 + Ibrahim 14:41 1/1; 242 pages sha-pinned
  (extraction_report.json). Source: ar.lib.eshia.ir book 12013 (Tehran: al-Matba'a
  al-Ilmiyya, 1380 AH print, ed. Sayyid Hashim Rasuli Mahallati), same already-classified
  host as Majma/Qummi/Kenz — located by web search, noorlib/hodaalquran candidates
  screened per SOURCE_FINDINGS. Surah spans located by a full linear probe walk over
  all 773 pages (coverage_walk.json) verified against served surah-head markers
  ('(1) من سورة أم الكتاب' vol1 p19, '(2) من سورة البقرة' vol1 p25, '(3) من سورة آل
  عمران' vol1 p162, '(6) من سورة الأنعام' vol1 p353, 'من سورة البراءة' vol2 p73,
  '(10) من سورة يونس' vol2 p119, '(14) من سورة إبراهيم' vol2 p222, '(15) من سورة
  الحجر' vol2 p239); front matter vol1 pp.1-18 and the شناسنامه header pages excluded.
  HONEST WORK SCOPE: the Rasuli print is INCOMPLETE by its own closing statement
  (vol2 p354, signed 5 Jumada I 1381): it contains surahs 1-18 only, so the ingested
  surahs 19/36/55/60/67/71/72 are genuine WORK gaps for this witness (never guessed).
  Anchoring: longest consecutive word-run under the nospace fold ladder; page-grain
  window cuts with progressive min-window fallback. Author PD worldwide by duration;
  transcription use-with-notice (same host class); LICENSE_AUDIT addendum + permission
  letter appended; manifest now 30 sources (use 18 / use_with_notice 10). Imami totals
  1,088 -> 1,134; total KB 2,401 -> 2,447; verify.py G1-G6 PASS; QA battery ALL PASS
  incl. the new 2g Ayyashi integrity block; plugin tests 9/9 (new 8th-work asserts).
  Training layer deliberately NOT regenerated (same documented policy).
- phase5-takhrij (2026-11-29): hadith-specific classical takhrij STORED for the two
  6:74-linked hadiths — Fath al-Bari (Ibn Hajar d. 852 AH, shamela.ws book 1673,
  windows j6 386-391 + j8 499-503) and Mir'at al-'Uqul (al-Majlisi d. 1110 AH,
  ar.lib.eshia.ir book 71429 j26 548-551); plus Bukhari #4768/#4769 individual pages.
  Legacy 'hyena-like creature' element resolved to Ibn Hajar's quoted variant routes
  ('فيَمسخُ اللهُ أباهُ ضَبعًا' / 'صُورةِ ضِبعانَ') + the lexical note 'ذَكرُ الضِّباعِ';
  the Ghaffari footnote[8] remark traced to Majlisi's own words. al-Khoei's Mu'jam
  Rijal al-Hadith remains manifest-blocked (in-copyright).
- DPO coverage is per-verse only (364 kept verse-analysis prompts); rejected drafts that
  showed NO verifiable failure mode would be re-sampled once and dropped if still clean
  (see `training/dpo_generation_report.json` → `dropped`) rather than hand-written — in
  the current run zero rows were dropped: every on-policy draft had at least one verified
  failure. Judge classification of stance-level failure modes (biblical_backmapping,
  secular_reductionist_as_fact, sectarian_collapse, false_balance, ghayb_adjudication)
  is COMPLETE on every kept row — judge coverage FULL on 364 of 364 (2026-12-05: the
  al-Jinn sweep hit an endpoint degradation mid-run leaving 72:28 pending for hours;
  purged and re-judged to FULL the same day on recovery per the sweep protocol.
  Earlier sweep history: the 25 surah-36 rows that carried deterministic labels only
  after the 2026-12-04 endpoint 429 outage were re-judged once the endpoint recovered;
  5 stale `__ERROR__` batch entries purged and re-judged per the sweep protocol; the
  outage history stays in `training/dpo_generation_report.json`, never hand-filled;
  surah-36 rows added 2026-12-04 (77 kept of 83 staged, 6 dropped for missing drafts);
  surah-71 rows added 2026-12-05 (28 kept of 28 staged);
  surah-72 rows added 2026-12-05 (28 kept of 28 staged);
  merged judge modes are evidence-substring enforced (a mode is stored only with a
  verbatim substring of the rejected text as evidence);
  citation-level modes (fabricated_hadith, wrong_root, fake_quote) are deterministically
  verified for ALL rows regardless.

## Attribution

See `NOTICE.md` (Tanzil, Quranic Arabic Corpus notices are mandatory in redistribution).
