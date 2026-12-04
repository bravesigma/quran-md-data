# Reproducibility

Every artifact in this repo is rebuildable from `raw/` by the scripts below,
in this order. All steps are **deterministic string operations against stored
substrates** — the only non-deterministic steps are the three explicitly
marked **LLM phases** (DPO rejected generation, DPO judge, and nothing else),
which are policy-gated and checkpointed.

`scripts/verify.py` re-checks gates G1–G6 on every build; `scripts/qa_full_battery.py`
(project-level) re-runs the independent QA battery.

## Rebuild order (from raw/ only)

| Step | Command | Deterministic | Output |
|---|---|---|---|
| 1. verse scaffolds | `python3 scripts/ingest_verses.py 55:1 55:2 ...` | network fetch (api.quran.com), idempotent | `raw/NNN-AAA.json` |
| 2. verse metadata patch | `python3 scripts/patch_surah_meta.py 55` | network fetch + Tanzil cross-check | fixed names/pages in raw |
| 3. Sunni tafsir pages | `python3 scripts/fetch_tafsir_arabic.py` | network fetch (api.quran.com v4) | `raw/sources/tafsir_{tabari,ibn_kathir_ar,qurtubi}/NNN-AAA.json` + sha256 |
| 4. Qummi pages + substrate | `python3 scripts/fetch_qummi_eshia.py fetch` (opt-in span extension: append surah numbers) | network fetch + TOC/anchor string matching | `raw/sources/tafsir_al_qummi/{pages,text,extraction_report.json}` |
| 5. Majma' pages + substrate | `python3 scripts/fetch_majma_eshia.py fetch` (or `rebuild` cache-only) | network fetch + anchor string matching | `raw/sources/tafsir_majma_albayan/{pages,text,extraction_report.json}` |
| 6. commentary units | `python3 scripts/ingest_commentary.py && python3 scripts/ingest_majma.py && python3 scripts/ingest_qummi.py` | YES — quote_ar = verbatim substring of per-verse substrate | `data/commentary_units.jsonl` |
| 7. morphology | `python3 scripts/ingest_morphology.py` | YES — QAC 0.4 file | `data/words_[0-9]*.jsonl` |
| 8. xref edges | `python3 scripts/build_xrefs.py` | YES — IDF-weighted shared root/lemma + exegetical citations | `data/xref_edges.jsonl` |
| 9. SFT rows + md pages | `python3 scripts/expand_sft_surah.py 55` | YES — reuses compile_v2 composers, never touches DPO/probe | `training/sft.jsonl`, `md/surahs/` |
| 10. splits | `python3 scripts/resplit_sft_by_surah.py && python3 scripts/resplit_dpo_by_surah.py` | YES — by-surah, never random | `training/eval/*` |
| 11. flats | `python3 scripts/flatten_training.py` | YES | `training/flat/*` |
| 12. **LLM phase** — DPO rejected drafts | `python3 scripts/generate_dpo_negatives.py gen` | NO — real on-policy model output, checkpointed in `training/.dpo_work/` | gen_results.jsonl |
| 13. **LLM phase** — judge | `python3 scripts/generate_dpo_negatives.py judge` | NO — judge classification, evidence-substring enforced | judge_results.jsonl |
| 14. apply | `python3 scripts/generate_dpo_negatives.py apply` | YES given 12+13 — deterministic checks + merge | `training/dpo.jsonl`, `training/dpo_generation_report.json` |
| 15. probe | `python3 scripts/expand_hallucination_probe.py` | YES — deterministic mutations with build-time absence assertions | `training/eval/hallucination_probe.jsonl` |
| 16. verify | `python3 scripts/verify.py` | YES — must print `PASS: all gates green (G1-G6)` | — |
| 17. rijal grounding audit | `python3 scripts/audit_narrators.py` | YES — quote-in-substrate + sha256 per entry | exit code |

## What can NOT be reproduced bit-exactly

- Step 12/13 outputs (the rejected answers and judge responses) are real LLM
  outputs; re-running yields different text. The *labels* are reproducible:
  `apply` re-derives every failure label from stored substrates + the
  checkpointed judge response, and the deterministic checks are pure string
  operations.
- eshia page fetches could change upstream at any time; the stored `pages/`
  + sha256 pins what was actually used. `rebuild` modes are cache-only and
  fail loudly if a page is missing from the cache.

## Known upstream gaps (recorded, never worked around)

- api.quran.com by_ayah index 404s for Tabari 55:36, 55:51, 55:53 — those
  verses have no Tabari unit; Ibn Kathir + Qurtubi cover all 78.
- 25 of ar-Rahman's 78 verses have no matchable Qummi anchor (see
  `raw/sources/tafsir_al_qummi/extraction_report.json`, flag per verse).
- Al-Mizan excluded from the published dataset (license); see
  `docs/LICENSE_AUDIT.md` and `sources/manifest.json`.
