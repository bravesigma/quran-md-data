# quran.md — honest project announcement (2026-12-05, refreshed after the al-Jinn expansion)

## What this project is

`quran.md` is a **canonical, cross-sectarian Quranic knowledge base** for AI systems,
built on one hard rule: **no recall, only extraction**. Every quoted Arabic string in
the dataset is a verbatim substring of a stored, sha256-pinned source file. A build
fails if it is not. Sunni classical tafsir (al-Tabari, Ibn Kathir, al-Qurtubi) and
Twelver Imami classical tafsir (al-Qummi, Majma' al-Bayan) are stored **side by side
as `positions[]` — never merged, never adjudicated**. Disagreement is data, not a
bug to be smoothed away.

## What is actually great (verified, not vibes)

1. **Anti-hallucination gates G1–G6 run on every build.** Each `quote_ar` is checked
   verbatim against its sha256-anchored substrate with character offsets; morphology
   claims must match the Quranic Arabic Corpus; the build refuses to pass on any
   violation. This session re-verified all 1,954 units after the al-Jinn expansion: PASS.
2. **The verbatim contract is now a live API.** Plugin v0.3.0 ships `verify_quote`:
   any agent can re-check a citation (verbatim substring + sha256 stamp match)
   before repeating it — the same contract as the build gate, exposed over MCP.
   9/9 tests pass.
3. **On-policy DPO negatives, never hand-written.** Rejected answers are real
   base-model outputs (glm-4-plus, no stored context), labeled by deterministic
   corpus checks on every row plus an LLM judge whose stance-level verdicts are
   only stored with verbatim evidence substrings. Judge coverage is FULL on 363 of
   364 kept rows — the single pending row (72:28) dates from a 2026-12-05 endpoint
   degradation mid-sweep (18 failed attempts including a trivial-prompt probe), its
   two citation-level failure modes are fully deterministically verified, and the
   re-judge is queued per the no-hand-fill policy. Earlier: the 25 backlog rows from
   the 2026-12-04 endpoint outage were re-judged once the endpoint recovered (5 stale
   error entries purged and re-judged per the sweep protocol). 6 Ya-Sin rows with no
   valid draft remain dropped rather than synthesized — still documented per row
   in the generation report.
4. **Leaks are structural-impossible:** train/eval splits are cut by surah, never
   randomly. The held-out set (surahs 6, 9, 14, 60) contains the 6:74 "ab"
   hadith-grounded anti-hallucination family — the exact case a model is most
   likely to fake from memory.
5. **A hallucination probe with absence assertions:** 228 items (115 real / 113 fake),
   with an even per-work spread across all five tafsir works — a round-robin fill
   replaced the alphabetical sweep that had silently given 99/112 real items to one
   work (Qummi); every fake citation is asserted absent from every substrate at build time.
6. **Gaps are reported, not papered over.** This session's Qummi gap audit
   (cache-only, deterministic) proved which verses the source itself does not
   comment on, fixed its own volume-resolution bug, and recovered 2 genuine units
   (Qummi 55:27, 55:43) via a narrowly-guarded anchor exception (>=3 words,
   >=11 folded chars, unique in substrate) — the gap went 105 → 103 honestly,
   not by loosening the matcher (154 verses now, re-audited after the al-Jinn
   expansion: 37 no-pericope + 117 no-anchor, 0 pages missing from cache).
7. **A destructive-rewrite incident was caught and fixed the same day.** A bare
   `ingest_commentary.py` run silently dropped all 300 Majma' units (imami
   550 → 263); the count was caught by cross-checking, restored from the stored
   substrates via the per-work idempotent ingest, and the enforced run order is
   now documented in the README.
8. **Reproducibility:** every artifact rebuilds from `raw/` per
   `docs/REPRODUCIBILITY.md`; the only non-deterministic steps are the two declared
   LLM phases (DPO generation, judge), which are checkpointed and policy-gated.

## What is NOT great (say it before a critic does)

1. **Coverage is 12 surahs of 114** (439 verses): 1, 2 (partial), 6 (74–90), 9
   (1 verse), 14 (1 verse), 19, 36, 55, 60, 67, 71, 72. This is a pilot-scale corpus, not
   a whole-Quran resource. At the audited pace this is months of work.
2. **Al-Mizan is license-blocked.** The single most important Imami tafsir is
   excluded from the published dataset. The Imami side rests on Qummi + Majma'
   al-Bayan, both use-with-notice pending permission, removal pledged.
3. **Majma' al-Bayan is unavailable on the hosted source for surahs 3–4 and 20–40**
   (eshia serves only vols 1, 4, 5, 6, 9, 10; vols 2, 3, 7, 8 redirect to stubs —
   verified this session). Ya-Sin therefore has no Majma' units at all.
4. **154 verses have no Qummi unit** (37 with no pericope in the edition TOC, 117
   whose pericope contains no matchable verse anchor above the noise floor). The
   audit proves the gap is genuine; it is still a gap.
5. **Upstream API holes:** Tabari has no text for 55:36, 55:51, 55:53 and 72:2 (the
   index itself 404s). Ya-Sin has no Majma' units at all (see below).
6. **The LLM supply chain is fragile.** The judge/generator endpoint hard
   rate-limited during the Ya-Sin DPO run (2026-12-04) and degraded again mid-sweep
   on 2026-12-05 (the al-Jinn judge pass completed 27/28 before the endpoint started
   returning empty responses to every call, including a trivial-prompt probe); the
   run is checkpointed and retried with cooldowns rather than hand-written — which
   is the honest choice, but it makes build time unpredictable.
7. **Data scale is small for training:** 407 SFT train rows / 32 held-out eval;
   364 DPO train rows / 32 held-out eval. Useful as a groundedness probe and
   a policy demonstration; not yet a full fine-tuning corpus.
8. **Everything is unpushed right now.** The dataset token was revoked after it
   appeared in chat (the correct security call); dataset and plugin commits sit in
   local git bundles awaiting a fresh push credential.

## The one-line pitch, honestly qualified

"An AI-readable Quranic knowledge base where **every quote is provably in the
source, every sectarian claim is stored as a position rather than a verdict, and
every gap is documented instead of faked** — currently 12 surahs deep, designed to
scale the other 102 the same way."
