# PROGRESS.md — quran.md project status report

**This file is the persistent progress report.** Until 2026-12-07 all status
reports were delivered only in chat replies; this page is now the canonical,
versioned record. It is committed with every push. Companion pages:
[docs/ANNOUNCEMENT.md](docs/ANNOUNCEMENT.md) (what is verified-great and what
is not), [docs/SOURCE_FINDINGS_2026-12-05.md](docs/SOURCE_FINDINGS_2026-12-05.md)
(source research ledger), [docs/LICENSE_AUDIT.md](docs/LICENSE_AUDIT.md).

- **Where to find this report:**
  - GitHub: `https://github.com/bravesigma/quran-md-data/blob/main/PROGRESS.md`
  - Hugging Face dataset page: `https://huggingface.co/datasets/bravesigma/quran-md-data`
- **Report date:** 2026-12-10 (session 21: An-Nazi'at onboarding — 18 surahs, 982 verses, KB 5,507)
- **Data repo head:** session-21 commit (see session log)
- **Plugin repo head:** v0.9.0 — s79 asserts cover An-Nazi'at across 6 works

---

## 1. One-line project statement

A canonical, cross-sectarian Quranic knowledge base (Sunni + Twelver Imami
tafsir stored side by side as `positions[]`, never merged, never adjudicated),
built under a **no-recall / extraction-only rule**: every Arabic quote is a
verbatim, offset-checked substring of a sha256-pinned source file, enforced by
gates G1–G6 on every build.

## 2. Verified state at this report date

All numbers below come from the committed artifacts themselves
(`data/coverage_summary.json`, `sources/manifest.json`, `training/*.jsonl`,
`verify.py`, project QA battery) — not from memory.

### Corpus

| Metric | Value |
| --- | --- |
| Surahs ingested (partial per-surah scopes) | 18 — 1, 2, 3, 4, 6, 9, 14, 19, 36, 55, 60, 67, 71, 72, 76, 77, 78, 79 |
| Verses covered | **982** |
| Commentary units (all works) | **5,507** |
| — Sunni works | **2,937** (Tabari 976, Qurtubi 982, Ibn Kathir 979) |
| — Imami works | **2,570** (Qummi 894, Majma' al-Bayan 606, Al-Mizan 586, Kenz al-Daqa'iq 438, al-Ayyashi 46) |
| Works (8) | 3 Sunni + 5 Imami |
| Registered sources | **30** (license-classed; Al-Mizan resolved as jurisdiction-limited PD `public_domain_us_no_restoration_origin_iran_protected_in_iran_until_2031`) |
| Raw pinned source files | 982 verified substrates, 77,429 word records |

### Verification (must be green before every push)

| Gate / suite | Status at this report |
| --- | --- |
| `scripts/verify.py` G1–G6 (verbatim substring + sha256 offsets, morphology, manifest) | **PASS — all gates green** |
| Project QA battery (`scripts/qa_full_battery.py`, 8 sections) | **ALL CHECKS PASS** |
| Plugin test suite (`coverage.test.mjs`, `mcp_smoke.test.mjs`, `plugin.test.mjs`) | **9/9 PASS** |
| `tests/test_imami_qummi.py`, `test_imami_majma.py`, `test_6_74.py` | committed, green |

### Training datasets

| Dataset | Train | Eval | Notes |
| --- | --- | --- | --- |
| SFT | 950 | 32 | surah-wise split: train = 1, 2, 3, 4, 19, 36, 55, 67, 71, 72, 76, 77, 78, 79; eval = 6, 9, 14, 60 — **zero surah leakage** |
| DPO | 364 | 32 | on-policy negatives (real base-model outputs, never hand-written); judge coverage **364/364 FULL**; failure modes: wrong_root 312, fabricated_hadith 30, fake_quote 22 |
| Hallucination probe | 228 | — | real/fake quote discrimination; every fake carries its failure mode + note |
| Flat variants | 4 | — | `sft_flat`, `sft_eval_flat`, `dpo_flat`, `dpo_eval_flat` — verbatim-identical to canonical (QA-asserted) |

### HF dataset

9 indexed configs (`sft`, `sft_eval`, `dpo`, `dpo_eval`, `hallucination_probe`,
`sft_flat`, `sft_eval_flat`, `dpo_flat`, `dpo_eval_flat`) — all render in the
HF viewer (CastError fixed in an earlier session).

### Plugin

v0.9.0, MCP server exposing the verbatim contract as a live API:
`verify_quote` re-checks any citation (verbatim substring + sha256 stamp
match) with the same gates as the build.

## 3. Honest gaps (nothing hidden)

1. **Per-work gaps remain** (from `data/coverage_summary.json`
   `verses_without_unit`, asserted as honest):
   - Al-Mizan: surah-2 (the ingested Baqarah range 2:1-141)
     — 9:114 was FILLED 2026-12-08 (1/1 bracketed-anchored, vol 9 pp.146-414
     of eshia 12016, zero merged flags); surah-6 range 74-90 was FILLED
     2026-12-07 (17/17, vol 7 pp.165-267, zero merged flags); **surah 19
     Maryam was FILLED 2026-12-08 (98/98 units — 92 bracketed-anchored + 6
     honest merged flags, vol 14 pp.5-117, the largest single-surah
     Al-Mizan fill to date)**
   - Kenz al-Daqa'iq: everything except Fatihah + Baqarah range (the hosted
     1407 print volumes cover only surahs 1–4)
   - Tabari: 55:36, 55:51, 55:53, 72:2 — plus surah-77 upstream 404s (Tabari 77:16/17,
     Ibn Kathir 77:14/18/23, retried live twice 2026-12-09, honest)
   - Qummi: **76 honest verses without units** across the 17 ingested surahs
     (machine-audited per `data/coverage_summary.json`), in two classes: verses
     the Najaf print's own TOC does NOT list (1:2/1:5, 2:5/7/21/22/24/139/141,
     19:9, 36:10, 55:14/15, 60:2/5/6/9, 67:9, 71:16, 72:5, 76:4/9-12/29-31,
     refs inside 3/4, …) and verses the TOC DOES list whose substrate the
     print never reproduces (77:13; 78:4/5/22 — the span override still
     recovered 78:22's continuation context into neighboring windows without
     fabricating a 22-window)
2. **Coverage is still small**: 17 surahs of 114. Every expansion is gated by
   real source access + license classification, so scale grows slowly by
   design.
3. **Quran Noor ecosystem (قران نور)**: researched and mapped
   (`quran.inoor.ir` = Noor CRCIS hub; noormags / noorlib / noor hadith / wiki
   noor). **Bulk extraction excluded** — rights posture documented in
   SOURCE_FINDINGS; value = locator metadata (this lead located Kenz al-Daqa'iq,
   eshia book 12022, in phase4d).
4. **Image-only scans rejected**: hodaalquran.com Qummi PDFs and eshia 94787
   have no text layer — OCR can never pass G1/G2 under the no-recall rule.
5. DPO judge depends on an external LLM endpoint; two past outages were
   handled by the documented purge-and-re-judge protocol (all rows now FULL).

## 4. Research ledger highlights (قران نور + specific sites)

Recorded in `docs/SOURCE_FINDINGS_2026-12-05.md` (addendum 2026-12-06):

- TOC-page **drift** root cause diagnosed with concrete evidence for the
  original Qummi gap; drift-aware span tool retained
  (`scripts/fetch_qummi_gap2.py`); phase4c merged-pericope recovery superseded
  the design (+117 units).
- **noorlib.ir book 143433** = second Qummi edition (Al-A'lami print) —
  candidate for a future second-witness cross-check, not bulk extraction.
- Expansion candidates: ~~Tafsir al-Ayyashi~~ **DONE 2026-12-06 (phase4e)** — 46 units
  from eshia book 12013 (Tehran 1380 AH print, ed. Rasuli Mahallati); the print is
  INCOMPLETE by its own closing statement (vol2 p354): surahs 1-18 only, so ingested
  surahs 19/36/55/60/67/71/72 are genuine work gaps for this witness. Remaining:
  **Noor al-Thaqalayn** (needs license pass), **Tafsir al-Sadi / Fath al-Rahman**
  (Sunni-side fills).

## 5. Session log (recent, newest first)

| Date | Session | Result |
| --- | --- | --- |
| 2026-12-10 | 21 | **An-Nazi'at (79) onboarding (queue item 6 CONTINUED): 18 surahs, 982 verses, KB 5,243 → 5,507 (Sunni 2,799 → 2,937 / Imami 2,444 → 2,570; +264 units, deltas reconcile exactly: +138 Sunni [46×3 works], +46 Majma, +34 Qummi, +46 Mizan; Ayyashi/Kenz 0 = honest work-scope).** All three eshia spans pinned by bounded probe walks BEFORE any fetch, reusing the session-20 generic diagnostic (scripts/diag_walk_s78.py majma|MIZAN|qummi START END): Majma' vol 10 pp.649-660 (p.649 TOP = An-Nazi'at head 'النازعات مكية و آياتها ست و أر' = 46 ayat matching Tanzil; refs 79:6@p.651 → 79:46@p.660; p.661 TOP = Abasa head) → SPANS[79] wired; Al-Mizan vol 20 pp.179-198 (first 79:1 refs p.179 exactly as session 20 observed; last 79-only refs 79:40/44/46 on p.198; Abasa head '( سورة عبس مكية وهي اثنان وأربعون آية )' verified at char 2 of p.199, print head count 42 vs Tanzil 40 noted honestly) → SPANS[79] + NEXT_OPENER (80,1) wired. Chain: 46 verses scaffolded (api.quran.com v4; fold-verified 46/46 vs Tanzil zero mismatches; metadata complete from the fixed scaffold) → Sunni fill 138 fetches (Tabari/IK/Qurtubi 46 each, ZERO new 404s — the nine documented 404s retried live, honest) → ingest_commentary Sunni rebuild 2,799 → 2,937 → Qummi: TOC plan gave span 402-403 — NEW span override 402-404 with the cut needle extracted PROGRAMMATICALLY from the served p.404 text ('80 سُورَةُ عَبَسَ مَكِّيَّةٌ' mid-p.404; MACHINE LESSON: the typed session-20-style spelling does NOT match the served codepoints — diacritic order differs (\u064f before \u0648) — extract, never type; needle verified unique in the blob, loud SystemExit if absent) → rebuild 25/46 anchored, other surahs byte-identical (77 unchanged 19/50, 78 unchanged 18/40) → phase4c merged recovery +9 = 34/46, honest gaps 79:5/15/17/18/19/20/21/22/31/37/38/39 → ingest → Majma fetch+ingest 560 → 606 (24 anchored + merged flags 46/46; short ayahs 79:38/40/42 merged with neighbors, honest detection limit) → Mizan fetch + ingest 540 → 586 (39 anchored + 7 merged = 46/46) → full Imami restore (append-with-dedup: Qummi 894, Majma 606, Mizan 586, Ayyashi 46, Kenz 438) → morphology re-ingested (982 verse files) → coverage refreshed (982 verses, 18 surahs) → verify.py G1–G6 PASS (982 raw files) → SFT 904 → 950 (canonical composer), flats rebuilt 950/32/364/32 → QA battery re-baselined (982/950/18) ALL PASS + new surah-79 integrity block (2h) → plugin s79 asserts, 9/9, v0.9.0 → README/ANNOUNCEMENT/PROGRESS refreshed → pushed + HF mirror re-synced. DPO/probe deliberately untouched (documented policy). Workspace note: session started recycle-stale behind the session-20 heads (local data snapshot 439 verses / 2,058 units); documented reset-to-remote protocol applied to BOTH repos (data → 86c8c735, plugin → ad9d7a5) before the new-surah chain began; tokens re-validated LIVE (GitHub PAT push-capable; HF token valid only with the documented trailing-pipe trimmed — 37 chars — the verbatim with-pipe copy preserved outside the repo, chmod 600, never committed) |
| 2026-12-09 | 20 | **An-Naba (78) onboarding (queue item 6 CONTINUED): 17 surahs, 936 verses, KB 5,006 → 5,243 (Sunni 2,679 → 2,799 / Imami 2,327 → 2,444; +237 units, deltas reconcile exactly: +120 Sunni [40×3 works], +40 Majma, +37 Qummi, +40 Mizan; Ayyashi/Kenz 0 = honest work-scope).** Spans pinned by bounded probe walks BEFORE any fetch (new reusable diagnostic scripts/diag_walk_s78.py): Majma' vol 10 pp.637-648 (p.637 = An-Naba head 'النبإ مكية و آياتها أربعون' = 40 ayat matching Tanzil, refs 78:1@p.639 → 78:40@p.647, p.649 = An-Nazi'at head = 46 ayat) → SPANS[78] wired; Al-Mizan vol 20 pp.158-178 (78:1@p.158, 78:39-40@pp.175-176, zero-ref بحث tail p.178, first 79:1 refs p.179) → SPANS[78] wired + NEXT_OPENER (79,1) + AYAH_COUNTS 78:40. Chain: 40 verses scaffolded (api.quran.com v4; fold-verified 40/40 vs Tanzil, zero mismatches) → metadata patched → Sunni fill 120 fetches (Tabari/IK/Qurtubi 40 each, ZERO new 404s — the five surah-77 upstream 404s unchanged) → Qummi: TOC-driven plan gave span 401-401 and anchored only 12/40 — **NEW MACHINERY: opt-in QUMMI_SPAN_OVERRIDES** — evidence walk + cached-page inspection proved the An-Naba head sits MID-p.401 (print head count '41' honestly noted vs Tanzil 40) and commentary continues onto p.402 (the الأحقاب riwaya at p.402 top continues the 78:22 variant 'لابثين فيها أحقابا' quoted at p.401 tail) up to the An-Nazi'at head line mid-p.402 → override wired (span 401-402 + exact codepoint-escaped head-line cut needle, loud-fail if absent) → rebuild: 18/40 anchored, ALL other surahs byte-identical (77 unchanged 19/50) → phase4c merged recovery: +19 = 37/40, honest gaps 78:4/5/22 → ingest → Majma fetch+ingest 40/40 (22 anchored + merged flags) → ingest_commentary Sunni rebuild (2,799) → Mizan fetch 37 anchored + 3 merged = 40/40 → full Imami restore (append-with-dedup: Qummi 860, Majma 560, Mizan 540, Ayyashi 46, Kenz 438) → morphology re-ingested (936 verse files) → coverage refreshed (936 verses, 17 surahs) → verify.py G1–G6 PASS (936 raw files) → SFT 864 → 904 (canonical composer), flats rebuilt 904/32/364/32 → QA battery re-baselined (936/904/17) ALL PASS → plugin s78 asserts, 9/9, v0.8.1 → docs refreshed → pushed + HF mirror re-synced. DPO/probe deliberately untouched (documented policy) |
| 2026-12-09 | 19 | **Al-Mursalat (77) onboarding (queue item 6 CONTINUED): 16 surahs, 896 verses, KB 4,712 → 5,006 (Sunni 2,679 / Imami 2,327).** Span starts evidence-adjacent to session-18 boundaries; both eshia spans pinned by bounded probe walks BEFORE any fetch (new reusable diagnostic scripts/diag_walk_s77.py): Majma' vol 10 pp.628-636 (77 refs to p.636; p.637 = An-Naba head + 78:40 ref) → SPANS[77] wired; Al-Mizan vol 20 pp.144-157 (Mursalat head p.144 verified session 18; first 77 refs p.145, last 77-only page 157, first 78:1 refs p.158) → SPANS[77] wired + NEXT_OPENER (78,1) + AYAH_COUNTS 77:50. Chain: 50 verses scaffolded (api.quran.com v4; fold-verified 50/50 vs Tanzil, zero mismatches) → morphology re-ingested (896 verse files) → Qummi: TOC lists BOTH Mursalat pericopes on the single page vol 2 p.400 (78 opens 401, TOC-pinned) → 19 anchored + 30 phase4c merged recoveries = 49/50, honest gap 77:13 (pericope LISTED, substrate never reproduces it) → Majma 27 anchored + 23 merged = 50/50 → Sunni fill 145 fetches (Tabari 48, IK 47, Qurtubi 50; FIVE new upstream 404s — Tabari 77:16/17, IK 77:14/18/23 — retried live twice, honest) → MACHINE LESSON root-caused + documented: ingested_targets() keys Al-Mizan targets off the 3-digit text substrates ingest_commentary builds, so Mizan fetch before Sunni ingest yields targets=[] and 0/0 (caught by the anchored-count print; fixed by reordering: Sunni fill → ingest_commentary → Mizan rebuild → 43 anchored + 7 merged = 50/50) → full Imami restore (append-with-dedup: Qummi 823, Majma 520, Mizan 500, Ayyashi 46, Kenz 438) → +294 surah-77 units, deltas reconcile exactly → coverage refreshed (896 verses, 16 surahs) → verify.py G1–G6 PASS (896 raw files) → SFT 814 → 864 (canonical composer), flats rebuilt 864/32/364/32 → QA battery re-baselined (896/864/16) ALL PASS → plugin s77 asserts, 9/9, v0.8.0 → docs refreshed → pushed + HF mirror re-synced. DPO/probe deliberately untouched (documented policy)
| 2026-12-09 | 18 | **Al-Insan (76) onboarding + Qummi surah-3/4 extension (queue item 6 OPENED AND EXECUTED): 15 surahs, 846 verses, KB 4,186 → 4,712 (Sunni 2,534 / Imami 2,178).** Chain: 31 verses scaffolded (api.quran.com v4; fold-verified 31/31 vs Tanzil uthmani, zero mismatches) → morphology re-ingested (846 verse files) → Qummi vol 2 pp.398-399 + full all-surah rebuild + phase4c recovery re-applied → **Qummi extended to surahs 3 (180/200) and 4 (169/176) for the first time** (Qummi 402 → 774; 72 no-TOC-pericope honest gaps dataset-wide, machine-audited) → Majma' 76 located by content probe walk (vol 10 pp.608-626; 75 ends 607, divider 627, 77 opens 628): 23 anchored + 8 merged = 31/31 (Majma 439 → 470) → Sunni fill 93 fetches (Tabari 842 / IK 846 / Qurtubi 846; the four Tabari 404s 55:36/51/53 + 72:2 retried LIVE 2026-12-09, still 404, honest) → Al-Mizan 76 located via HEAD-line probe (print titles it سورة الدهر = 31 Madani ayat; head vol 20 p.119, Mursalat p.144 pins end; ref-walk rejected in the cross-quote-dense band): 30/31 anchored, honest gap 76:16 (Al-Mizan 420 → 450) → full Imami restore chain (append-with-dedup, sha-pinned substrates) → coverage refreshed → verify.py G1–G6 PASS (846 raw files) → SFT 783 → 814 (canonical composer, flats rebuilt 814/32/364/32) → QA battery re-baselined (846 verses / 15 surahs / sft 814) ALL PASS → plugin s76 asserts, 9/9, v0.7.0 → docs refreshed → pushed + HF mirror re-synced. DPO/probe deliberately untouched (documented policy). Workspace note: session started recycle-stale behind the session-17 heads; local duplicate recovery work was discarded via documented reset-to-remote protocol before the new-surah chain began |
| 2026-12-08 | 17 | **An-Nisa onboarding (queue item 4 CLOSED): surah 4 joins the KB — 176 verses scaffolded, 176/176 Kenz units anchored, ZERO honest gaps.** Chain: local repos recovered stale-behind-remote (data 16 commits, plugin 1) and fast-forwarded to the pushed heads (d82ce7a / c154206); tokens re-validated LIVE (GitHub PAT push-capable as bravesigma; HF token OK — both stores byte-identical, the HF trailing-pipe variant preserved as a second copy outside the repo, chmod 600, never committed; `secrets/` gitignored after discovery that the workspace root itself is a git work tree). SURAH-4 CHAIN: 176 verse records scaffolded via api.quran.com v4 (ingest_verses.py with the fixed chapters-table/page_number scaffold) → arabic_text fold-verified 176/176 against the sha256-checked Tanzil uthmani substrate, ZERO mismatches (new reusable gate tool scripts/verify_scaffold_tanzil.py, generalized to any surah; Tanzil XML uses index= attributes) → corpus morphology re-ingested (815 verse files, 77,429 word records) → Kenz vol2 pp. 335-703 rebuild cache-only over ALL wired spans (session-16 pages had been pre-fetched; all-surah rebuild avoids the only-surah report-rewrite hazard; surahs 1/2/3 unchanged 7/55/200) → ingest_kenz (Kenz 262 → 438, imami 1,569 → 1,745, total 2,882 → 3,058; 14 surahs, 815 verses) → verify.py G1–G6 PASS (815 raw files) → coverage refreshed → md rendering via the CANONICAL composer (legacy compile.py run detected — rewrote all md pages + sft.jsonl in the legacy schema — reverted wholesale, then expand_sft_surah.py used: surah 4 +176 rows AND surah 3 backfilled +200 rows for consistency with the per-surah SFT pattern; sft.jsonl 407 → 783; flats rebuilt 783/32/364/32; DPO/probe untouched — documented policy) → QA battery re-baselined (815 verses, 14 surahs, sft 783, Kenz 438, 1375 pages) ALL PASS → plugin s4 asserts added, 9/9, v0.5.0 → README/ANNOUNCEMENT/PROGRESS refreshed. SUNNI-SIDE FILL (same session): discovered surahs 3+4 had ZERO Sunni units (both onboardings were Kenz-only) → fetch_tafsir_arabic.py over all raw verse files: 1,128 new units (Tabari 200+176, Ibn Kathir 200+176, Qurtubi 200+176; the four known Tabari 404s 55:36/51/53, 72:2 remain the only Sunni honest gaps) → ingest_commentary.py REBUILT the store Sunni-only (2,441) — the 1,745 Imami units were re-restored by running every Imami ingest in sequence (append-with-dedup semantics, all from sha-pinned substrates: Qummi 402 + Majma 439 + Al-Mizan 420 + Ayyashi 46 + Kenz 438) — total KB 3,058 → 4,186 → coverage refreshed → verify.py G1–G6 PASS → s3/s4 SFT rows re-composed from the enriched KB (rows dropped and re-expanded; answers now carry the Sunni excerpts; flats rebuilt 783/32/364/32) → QA battery ALL PASS (placeholder scan refined: the bare `____` pattern removed — Arabic prints carry footnote-separator rules inside verbatim quotes, G1/G2 guarantee they are source chrome; TODO/FIXME/XXX/【 still scanned) → plugin s3/s4 asserts extended to the Sunni works, 9/9, v0.6.0 → docs refreshed → pushed 4443bcb + Sunni-fill commit → HF mirror re-synced |
| 2026-12-08 | 16 | **Al-Mizan 2:135 nospace-locus recovery + honest-gap evidence audit (queue item 3 CLOSED with machine evidence).** (a) EVIDENCE AUDIT: every remaining recoverable-class gap diagnosed with the longest-contiguous-run probe (workspace scripts diag_ayyashi_gaps / diag_qummi_gaps / diag_remaining_gaps / diag_mizan_ns_presence): Ayyashi Baqarah 29 verses + surah-6 six verses FINAL (best runs 4-11 nospace chars, 1 word — far below the 11+/>=3-word guarded floor; the print discusses without reproducing); Qummi 37 verses FINAL (best runs 3-10 chars, 1 word; the Najaf print does not reproduce these texts; the single 1:5 'RECOVER?' (11-char verse-final 2-word run, unique) declined — recovery would weaken the >=3-word anti-fabrication guard for all future extractions); Al-Mizan 19/20 residual gaps FINAL even under nospace matching (verse text split by apparatus everywhere). (b) RECOVERY: 2:135 found verbatim contiguous (nospace) exactly once — in the 2:133-141 group block p.309 all along, missed because the uncorrected transcription writes 'تهتد وا'. segment_surah hardened: multi-occurrence candidate loci (every occurrence of the first productive needle length evaluated under the SAME containment contract; spaced candidates preferred; nospace fold consulted only when no spaced candidate passes) — contract unchanged, stored quote still a raw verbatim substring (G2-checked); provenance fields locus_level/locus_occurrence recorded in the report and carried into attribution_flags. Chain: rebuild all-surah cache-only (2:135 recovered, all other surahs' emit/skip counts IDENTICAL, exactly 1 nospace-level unit) → ingest (Al-Mizan 419 → 420, imami 1,368 → 1,369, total 2,681 → 2,682) → verify.py G1-G6 PASS → coverage refreshed → md/surahs layer refreshed to canonical units (439 pages — the committed pages predated phase4c-4e and lacked Qummi/Kenz/Ayyashi/Al-Mizan sections) → training layer restored untouched (compile_v2 legacy-composer run detected and reverted — documented policy stands) → QA battery ALL PASS → plugin 9/9 v0.3.9 (s2 asserts re-baselined 42/55, gap 13) → README/ANNOUNCEMENT/PROGRESS refreshed. (c) ALI 'IMRAN ONBOARDING (queue item 4, surah 3 of 3+4): 200 verse records scaffolded (api.quran.com v4; scaffold FIXED for the by_key chapter-object removal — page_number field + one-time /chapters fetch for names/places; arabic_text fold-verified 200/200 against the stored Tanzil uthmani, zero mismatches); corpus morphology re-ingested (639 verse files updated, words shards 77,429 records); Kenz vol2 section boundaries located from cached page-chrome headers (al-Imran p8-334 continuous, an-Nisa p335-703, boundary verified p334/p335; spans.json basis addendum) → full cache-only rebuild (surah 3: 200/200 anchored, ZERO honest gaps — the riwayat compilation quotes every verse; surahs 1/2 unchanged 7/55) → report-rewrite hazard caught on the only-surah rebuild and redone all-surah (session-16 lesson #2) → ingest_kenz (Kenz 62 → 262, imami 1,369 → 1,569, total 2,682 → 2,882; 13 surahs, 639 verses) → verify.py G1-G6 PASS (639 raw files) → coverage refreshed → battery re-baselined (639 verses, 13 surahs, Kenz 262, 1006 pages) ALL PASS → md/surahs/003-ali-imran rendered (training layer restored untouched) → plugin 9/9 v0.4.0 (s3 asserts) → README/ANNOUNCEMENT/PROGRESS refreshed |
| 2026-12-08 | 15 | **Majma' al-Bayan surah-36 fill (queue item 2 COMPLETED): Ya-Sin's Imami side now carried by BOTH witnesses — 83/83 units (57 bracketed-anchored + 26 merged-with-neighbor honest flags), via eshia book 86854 vol 8 pp.646-680.** The 2026-12-04 availability audit (coverage_note_surah_036.json: vols 2/3/7/8 serving 91-byte stubs) is superseded by a fresh probe: the vol-8 TAIL now serves content (p500 = Luqman refs, p680 = 36:83, p740 = 38:31) while pp.1-400 still stub; the volume TOC served at out-of-range p860 pins BOTH span ends — يس 646 / الصافات 681 — before ingest. Chain: SPANS[36] wired → fetch (35 pages cached; report 380 pages) → ingest_majma rebuild (2,598 → 2,681, imami 1,285 → 1,368, Majma 356 → 439) → verify.py G1–G6 PASS → coverage refreshed → battery 36-block re-baselined (83 units) → plugin s36 asserts added → README/ANNOUNCEMENT/PROGRESS refreshed; training layer deliberately not regenerated (documented policy — surah 36 is a train-side surah) |
| 2026-12-08 | 14 | **Workspace recovery + fresh gate evidence + HF mirror re-sync.** The local workspace had gone stale behind the pushed GitHub heads (recycle-after-push sessions): the data repo was 16 commits behind (phase4c Qummi recovery, phase4d Kenz, phase4e Ayyashi, all Al-Mizan surah fills through al-Baqarah) and the plugin 5 behind; both were reset to the GitHub heads (the local one-commit PROGRESS.md draft was a subset of the remote page and was dropped). Both tokens re-validated LIVE against their APIs (GitHub PAT push-capable as bravesigma; HF token confirmed valid only with the documented trailing-pipe trimmed — 37 chars — matching the session-11 finding) and re-persisted outside the repo (chmod 600, never committed). Fresh gate re-runs on the synced tree: verify.py G1–G6 PASS (439 raw files), QA battery ALL CHECKS PASS (incl. the 2e surah-72, 2f Kenz and 2g Ayyashi blocks), plugin 9/9 (v0.3.7). HF mirror snapshot re-synced from canonical HEAD (xref_edges.jsonl + commentary_units.jsonl sharded for the 10 MiB pre-receive limit; MIRROR_NOTE.md documents the reconstruction). No data changes; queue items 2–5 unchanged |
| 2026-12-08 | 13 | **Al-Mizan al-Baqarah fill (queue item 1 COMPLETED) + extraction hardening: 41/55 of the ingested 2:1-141 target set (20 bracketed-anchored + 21 merged-with-ayah, 14 honest gaps [5,13,14,16,20,27,33,125,126,127,129,133,135,140]), via eshia book 12016 vol 1 pp.43-314.** Span: head verified at the top of p.43 (2026-12-05); ayah walk 2:134/2:141 @ p.298, 2:133-141 group block @ p.309, 2:139-140 @ p.313; 2:142 «سيقول السفهاء» FIRST needle hit @ p.315 pins the end — span ends 314 mid-volume, no cuts. VOLUME MAP CORRECTED: vols 1-2 carry all of Baqarah (v2 p.5 = 2:183-185 fasting, v2 p.405 = 2:269-273); the session-10 side-note "vol 6 = Baqarah 2:120-242" was a misread of cross-quote-dense Ma'idah pages (al-An'am fill unaffected — vol 7 verified). TWO machine lessons root-caused + fixed in SPANS/segment_surah: (1) degenerate NEXT_OPENER 3:1 'الم' — same class as 19's 'طه', cut enforced structurally; (2) the ayah-number-order merged bracketing produced WRONG windows on cross-quote-dense Baqarah (min(prev) = 2:2 quote p.43, min(nxt) = 2:258 cross-ref → merged tail-cluster units got windows about DIFFERENT verses) — replaced with LOCUS-BASED bracketing (the ayah's own longest printable run, lead+trailing ladder ≥2 words/≥10 folded chars, pinned by blob-order anchor neighbors) + the **CONTAINMENT CONTRACT: every produced unit provably contains its own ayah verbatim; anything else is SKIPPED as an honest gap (no file, no unit, report-recorded)**. Under the contract: surah-2 41/55, surah-19 98→97 (19:48 honest gap), surah-36 83→80 (36:1/2/21/56/78 honest), surah-55 78→77 (55:39), surah-72 28→27 (72:20) — 6 previously-shipped merged units that could not prove containment were withdrawn, net +35 units. Chain: fetch (272 pages cached) → ingest (2,563 → 2,598, imami 1,250 → 1,285, Al-Mizan 384 → 419) → verify.py G1-G6 PASS → coverage refreshed → QA battery ALL PASS → plugin 9/9 (s2 asserts added, s19 re-baselined) → README/ANNOUNCEMENT/PROGRESS refreshed; training layer deliberately not regenerated (documented policy — train-side surahs) |
| 2026-12-08 | 12 | **Al-Mizan Maryam fill (queue item 1 continued): surah 19 ingested — 98/98 units, the largest single-surah Al-Mizan fill to date (92/98 bracketed-anchored + 6 honest merged flags: 19:1 opener group block, 19:27/48/92/94/95 unquoted-in-span).** Volume located by content walk (stride-locator returned vol13 p.190 = cross-quote false positive with NO 'مريم' on the page — ref-order bisect on quotes like Abasa 80:20, the documented caveat class; v13 = Isra+Kahf, v14 opens with Maryam). Head «( سورة مريم مكية وهي ثمان وتسعون آية )» verified at the top of vol 14 p.5 (print's count 98 = Tanzil); p.6 بيان غرض; 19:65 discussion p.85; Taha head «( سورة طه مكية وهي مائة وخمس وثلاثون آية )» (135 = Kufan) at p.118 pins the end — span (14,5,117). NEW machine lesson, root-caused and documented in SPANS[19]: the degenerate NEXT_OPENER 20:1 cut (single word 'طه') fired on p.14:91's Dahr 76:22 cross-quote «شراباً طهوراً» at blob char 151631, chopping pp.91-117 (anchored dropped to 73/98); removed — the cut is enforced STRUCTURALLY by the span end (Fatihah precedent); rebuild → 92/98. Chain: fetch (113 pages cached) → ingest (+98: 2,465 → 2,563, imami 1,152 → 1,250, Al-Mizan 286 → 384) → verify.py G1-G6 PASS (439 raw files) → coverage_summary refreshed (surah-19 al_mizan 98/98 gapless, qummi 89 with honest gap [32,33,35-38,58,63,64], ayyashi/kenz 0 = genuine work-scope gaps) → QA battery ALL PASS → plugin surah-19 asserts added, 9/9 → README + ANNOUNCEMENT + PROGRESS refreshed; training layer deliberately not regenerated (documented policy — surah 19 is a TRAIN-side surah; eval-side tooling does not apply) |
| 2026-12-08 | 11 | **Al-Mizan al-Tawba 9:114 fill (queue item 1 continued): 1 unit, bracketed-anchored, zero merged flags.** Span located against the print's own apparatus: the vol-9 فهرست (served at out-of-range p.700) places the Tawbah بحثs; the SECTION itself opens at vol 9 p.146 with the print's بيان opener («سموها سورة التوبة أو سورة البراءة»); content ends p.414 (9:129 through p.414), فهرست page at p.415, Yunus opens vol 10; the vol7/vol8 9-anchor islands were the documented cross-reference false-positive class (locator returned vol7 p.40 = inside al-An'am — discarded). HEAD_CUT = the بيان opener needle (fired on rebuild); NEXT_OPENER (10,1) belt-and-suspenders; AYAH_COUNTS[9]=129. Chain: fetch (269-page span, cache persisted) → ingest (+1 unit: 2,464 → 2,465, imami 1,151 → 1,152, Al-Mizan 285 → 286) → verify.py G1-G6 PASS → refresh_sft_eval_surah 9 (1 eval row + md re-rendered) → flatten_training flats rebuilt → coverage_summary refreshed (surah-9 al_mizan 1, honest Kenz work-scope gap only) → QA battery ALL PASS → plugin 9/9. Session-11 infrastructure: both tokens re-persisted + validated in a fresh outside-repo config store (GitHub PAT push-capable on both repos; HF token valid only with the documented trailing-pipe trimmed — 37 chars); git credential store configured mode-600; scratch-workspace git history SCRUBBED (a .secrets file with the PAT sat in 2 never-pushed commits — purged, tokens live only in the two outside-repo stores); both repos fast-forwarded to the GitHub heads (sessions that recycled after pushing had left local stale); HF mirror verified CURRENT at the session-10 snapshot (487c84e, PROGRESS.md live on the HF page); data/xref_edges.jsonl gitignored (regenerated-from-shards QA artifact; canonical tree carries the 3 shards) and sync_hf_mirror.sh hardened (--ignore-unmatch) |
| 2026-12-07 | 10 | **Al-Mizan al-An'am range fill (queue item 1): 6:74-90 ingested — 17 units, ALL bracketed-anchored, zero merged flags.** Volume-identification work: vol 6 of eshia 12016 proven = Baqarah 2:120-242 (host-text identification via deterministic Tanzil grep; the earlier locator's vol-6 hit was a cross-reference false positive — bisect boundary, not a head); al-An'am located in vol 7 by anchor walk (6:2@p.10 … 6:74 first hit p.165 … 6:91 first hits p.268); span vol7 pp.165-267 wired into the fetcher with the documented evidence chain. Ingest → KB 2,447 → 2,464 (imami 1,151, Al-Mizan 285). NEW TOOL scripts/refresh_sft_eval_surah.py: surah-6 SFT eval rows (17) re-rendered from the enriched KB via compile_v2 composers (eval side was untouched by the expand tool), md pages rewritten, flat variants rebuilt. Plugin tests re-baselined to the phase4c+ coverage state (stale qummi asserts for 71/72/55) + surah-6 al-mizan/ayyashi/kenz asserts added; 9/9 PASS. verify.py G1-G6 PASS, QA battery ALL PASS |
| 2026-12-07 | 9 | Tokens re-persisted + validated (HF trailing-pipe artifact fixed — 37-char token confirmed valid); PROGRESS.md created and pushed (GitHub + HF mirror); workspace repo secrets untracked + gitignored; **phase4e: Tafsir al-Ayyashi ingested as 8th work (+46 units, eshia 12013, earliest Imami riwayat witness, incomplete-print scope honestly recorded)**; total 2,447 units; verify.py G1-G6 PASS, QA battery ALL PASS incl. 2g block, plugin 9/9 |
| 2026-12-06 | 8 | Kenz al-Daqa'iq phase4d (+62 units, 7th work, located via Quran Noor portal lead); manifest validator enum fix; SOURCE_FINDINGS addendum; 2,401 units green |
| 2026-12-06 | 7 | Phase 4c Qummi recovery (+117 merged pericope units); 37 work gaps honestly recorded |
| 2026-12-05 | 6 | ar-Rahman +78; al-Jinn +28; DPO judge outage re-judged to FULL |
| 2026-12-05 | 5 | Al-Mizan expansions (Fatihah, Mumtahanah, al-Mulk, Nuh) — jurisdiction-limited PD resolution |
| earlier | 1–4 | Core pipeline, SFT/DPO/probe build, HF 9-config publish, plugin v0.3.0, QA battery, zip package |

## 6. Next steps (queue)

1. ~~Al-Mizan surah-2/19 range fill~~ **DONE 2026-12-08 (sessions 12-13)**:
   Maryam 97/98 + Baqarah 42/55 under the containment contract (honest gaps
   recorded per verse; 13 Baqarah + 1 Maryam verses the print splits with
   apparatus; 2:135 recovered session 16 via the nospace-locus fallback).
   Queue item 1 closed — every Al-Mizan range gap on the ingested
   verse set is now either filled or an honest recorded gap.
2. ~~Majma' al-Bayan surah 36 ingestion~~ **DONE 2026-12-08 (session 15)**:
   83/83 units (57 bracketed-anchored + 26 merged-with-neighbor honest flags),
   vol 8 pp.646-680 TOC-pinned — يس 646 / الصافات 681.
3. ~~Ayyashi Baqarah-range gap fill~~ **CLOSED 2026-12-08 (session 16) —
   final source gaps, machine-proven**: all 29 verses' best contiguous runs
   are 4–11 nospace chars / 1 word (diagnostic diag_ayyashi_gaps over the
   sha-pinned substrate) — far below the guarded 11+ char / >=3-word anchor
   floor; the print discusses without reproducing the verse text. Anchoring
   them would fabricate windows; they stay honest gaps. (Qummi's 37 residual
   gaps and Al-Mizan's 19 residual gaps are likewise machine-proven final —
   1:5's unique 2-word 11-char run declined to avoid weakening the
   anti-fabrication guard.)
4. ~~Kenz surahs 3–4~~ **DONE 2026-12-08 (sessions 16–17): queue item 4 CLOSED** — surah 3: 200/200 anchored, zero honest gaps; surah 4 (an-Nisa, vol2 pp. 335-703): 176/176 anchored, zero honest gaps; the riwayat compilation quotes every verse of all three hosted surahs (Kenz 62 → 438). The 1407 print's hosted scope for Kenz is now fully ingested — further Kenz volumes are not hosted (honest scope note stands).
5. Second-witness cross-check on noorlib 143433 (rights request first — draft committed a7627b6; needs a human send).
6. **Further surah expansion** — the standing growth queue: next candidates in the same onboarding pattern (scaffold → Tanzil gate → Qummi/Majma/Al-Mizan spans → Sunni fill). Surah 76 proves the full chain works beyond the hosted Kenz scope; surah 78 (session 20) added the QUMMI_SPAN_OVERRIDES machinery for mid-page pericope heads; each new surah is ~1 session of source-located work. NEXT_OPENER per session 19's wiring: surah 79 (An-Nazi'at) — Qummi p.402 mid-page (head-line needle already proven in the session-20 cut), Majma vol 10 p.649, Mizan vol 20 p.179.
