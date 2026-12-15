# quran.md — honest project announcement (2026-12-05, refreshed through the Al-Ma'idah expansion — the post-tail gap-fill phase — 2026-12-15)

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
   The Al-Mizan expansion (+84 units, third Imami witness) re-verified all 2,038
   units: PASS. The Al-Mizan Fatihah extension (+7 units — the Ismailian print
   titles the section سورة الحمد) and Mumtahanah extension (+13 units, all 13
   bracketed-anchored) re-verified all 2,058 units: PASS. The al-Mulk extension
   (+30 units, 30/30 bracketed-anchored, zero merged flags — the cleanest
   Al-Mizan extraction so far) re-verified all 2,088 units: PASS, plus the
   independent QA battery: ALL PASS. The Nuh extension (+28 units, 28/28
   bracketed-anchored, zero merged flags) re-verified all 2,116 units: PASS,
   and the al-Jinn extension (+28 units, 27/28 anchored — one honest merged
   flag on 72:20, plus new deterministic head/end blob cuts) re-verified all
   2,144 units: PASS. The ar-Rahman extension (+78 units — the largest surah
   since Ya-Sin; 74/78 anchored, 4 honest merged flags on short ayahs)
   re-verified all 2,222 units: PASS. The Phase 4c Qummi recovery (+117 merged
   pericope-bounded units — the 154-verse gap decomposed against the edition's own
   TOC: 117 recoverable, 37 genuine work gaps) re-verified all 2,339 units: PASS,
   with the QA battery ALL PASS and tests/test_imami_qummi.py 14/14. The Kenz
   al-Daqa'iq expansion (+62 units, 7th work, second riwayat-class Imami witness,
   located via the Quran Noor portal lead and ingested from eshia book 12022)
   re-verified all 2,401 units: PASS. The al-Ayyashi expansion (+46 units, 8th
   work, the EARLIEST riwayat-class Imami witness — d. ~320 AH, ingested from
   eshia book 12013 with head-marker-verified spans and the honest finding that
   the Rasuli print contains surahs 1-18 only) re-verified all 2,447 units: PASS.
   The al-An'am Al-Mizan range fill (+17 units, 2026-12-07 — vol 7 pp.165-267 of
   book 12016, span located by a 6:74→6:91 anchor bracket walk after the
   vol-6=Baqarah discovery; all 17 target verses 6:74-90 bracketed-anchored,
   zero merged flags) re-verified all 2,464 units: PASS. The al-Tawba 9:114
   Al-Mizan fill (+1 unit, 2026-12-08 — vol 9 pp.146-414 of book 12016, span
   located against the print's own apparatus: the volume فهرست places the
   Tawbah بحثs, the section opens at p.146 with the print's بيان opener, and
   content ends at p.414 before the فهرست page; 9:114 bracketed-anchored, zero
   merged flags) re-verified all 2,465 units: PASS. The Maryam Al-Mizan fill
   (+98 units, 2026-12-08 — vol 14 pp.5-117 of book 12016, head «سورة مريم
   مكية وهي ثمان وتسعون آية» verified at the top of p.5 and the Taha head at
   p.118 pinning the end; 92/98 bracketed-anchored + 6 honest merged flags;
   a degenerate NEXT_OPENER cut for 20:1 — the single word 'طه' matching any
   quote with a ط→ه letter sequence, e.g. «شراباً طهوراً» on p.91 — was
   root-caused and removed in favor of structural span-end enforcement)
   re-verified all 2,563 units: PASS. The al-Baqarah Al-Mizan fill (+41/55 of
   the 2:1-141 target set, 2026-12-08 — vol 1 pp.43-314 of book 12016, head at
   the top of p.43 and the 2:142 needle at p.315 pinning the end; 20
   bracketed-anchored + 21 merged-with-ayah, 14 honest gaps) came with an
   extraction hardening: locus-based merged bracketing plus the CONTAINMENT
   CONTRACT — every produced unit now provably contains its own ayah verbatim,
   and segments that cannot (the print splits them with inline apparatus) are
   SKIPPED as honest gaps rather than shipped with a wrong window; 6
   previously-shipped merged units failed the contract and were withdrawn
   honestly (19:48, 36:21/56/78, 55:39, 72:20). Re-verified all 2,598 units: PASS.
   The At-Tariq onboarding (+101 units, 2026-12-11 — 17 verses, all eight works'
   spans probe-walked with both needles count=1 pre-fetch; Qummi 12 anchored +
   5 merged recoveries = 17/17 ZERO honest gaps, THIRD full-Qummi surah after
   83/84; Majma 9 anchored + 8 merged; Mizan 15 anchored + 2 merged; one new
   upstream 404 Ibn Kathir 86:16 retried honest) re-verified all 6,626 units: PASS. The
   Al-A'la onboarding (+113 units, 2026-12-11 — 19 verses, all eight works' spans
   probe-walked pre-fetch; Qummi 13 anchored + 5 merged recoveries = 18/19 (ONE honest gap
   87:2, the Najaf print discusses without reproducing); Majma 11 anchored + 8 merged = 19/19;
   Mizan 19/19 anchored ZERO flags — the first fully-anchored span since 83; ZERO new Sunni
   404s) re-verified all 6,739 units: PASS. The Al-Ghashiyah onboarding (+155 units,
   2026-12-12 — 26 verses, all three Imami spans probe-walked pre-fetch; Qummi 23 anchored +
   2 merged recoveries = 25/26 (ONE honest gap 88:10); Majma 16 anchored + 10 merged = 26/26;
   Mizan 23 anchored + 3 merged = 26/26; Sunni 26×3 with ZERO new upstream 404s) re-verified
   all 6,894 units: PASS. The Al-Fajr onboarding (+176 units, 2026-12-11 — 30 verses, all
   three Imami spans probe-walked pre-fetch; Qummi 22 anchored + 4 merged recoveries = 26/30
   (FOUR honest gaps 89:11/89:12/89:13/89:24); Majma 30/30; Mizan 22 anchored + 4 merged =
   30/30; Sunni 30×3 with ZERO new upstream 404s) re-verified all 7,070 units: PASS.
   The Al-Balad onboarding (+120 units, 2026-12-12 — 20 verses, all three Imami spans
   probe-walked pre-fetch; Qummi 16 anchored + 4 pericope-bounded merged recoveries = 20/20
   (ZERO honest gaps — the FOURTH full-Qummi surah after 83/84/86, head-ONLY override with
   the head byte-identical to OVERRIDES[89].cut, one line two roles); Majma 11 anchored +
   9 merged = 20/20 (90:20 the LAST ayah on p.751, the Shams head opens p.752 — no cut);
   Mizan 18 anchored + 2 merged = 20/20 (HEAD_CUT one line two roles with END_CUT[89],
   END_CUT '( سورة الشمس' p.295 MID-PAGE, NEXT_OPENER (91,1)); Sunni 20×3 with ZERO new
   upstream 404s) re-verified all 7,190 units: PASS. The Ash-Shams onboarding (+87 units,
   2026-12-13 — 15 verses, all three Imami spans probe-walked pre-fetch; Qummi 12 anchored
   with 3 honest gaps 91:5/91:6/91:13 kept — the cat2 merged recovery was attempted and
   none of the three is recoverable from the cached pp.424-425 span; Majma 5 anchored +
   10 merged = 15/15; Mizan 13 anchored + 2 merged = 15/15; Sunni 15×3 with ZERO new
   upstream 404s) re-verified all 7,277 units: PASS. The Al-Layl onboarding (+120
   units, 2026-12-13 — 21 verses, all three Imami spans probe-walked pre-fetch;
   Qummi 15 anchored with SIX honest gaps 92:4/6/9/13/18/21 kept — the cat2 merged
   recovery was attempted and none of the six pericopes is inside the cached
   pp.425-426 span; Majma 9 anchored + 12 merged = 21/21; Mizan 17 anchored +
   4 merged = 21/21; Sunni 21×3 with ZERO new upstream 404s) re-verified all
   7,397 units: PASS. The Ad-Duhaa onboarding (+66 units, 2026-12-13 — 11
   verses, all three Imami spans probe-walked pre-fetch; Qummi 10 anchored +
   ONE cat2 merged recovery of 93:1 = 11/11 ZERO honest gaps — the FIFTH
   full-Qummi surah after 83/84/86/90, via the session-20 surah-78 hi+cut
   class: the MARKER'D Sharh head '94 سُورَةُ الْإِنْشِرَاحِ مَكِّيَّةٌ' (print
   count 8 = Tanzil surah-94, Inshirah spelling) sits MID-p.428 so the 93 tail
   spills onto p.428; Majma 3 anchored + 8 merged = 11/11; Mizan 11/11 ALL
   anchored — zero merged, zero honest gaps, END_CUT '( سورة ألم نشرح' (the
   print's Alam-Nashrah spelling, TWO name words); Sunni 11×3 with ZERO new
   upstream 404s) re-verified all 7,463 units: PASS. The Ash-Sharh onboarding (+48 units,
   2026-12-13 — 8 verses, all three Imami spans probe-walked pre-fetch; Qummi
   8/8 ALL anchored — the SIXTH full-Qummi surah after 83/84/86/90/93 — via the
   COMPOSITE head+hi+cut override class; Majma 2 anchored + 6 merged = 8/8; Mizan
   5 anchored + 3 merged 94:3/7/8 = 8/8; Sunni 8×3 with ZERO new upstream 404s —
   the first surah gapless on every fetched work) re-verified all
   7,511 units: PASS. The At-Tin onboarding (+48 units, 2026-12-13 — 8
   verses, the SECOND consecutive gapless surah: Qummi 7 anchored + ONE cat2
   merged recovery of 95:2 = 8/8 — the SEVENTH full-Qummi surah; Majma
   4 anchored + 4 merged = 8/8; Mizan 6 anchored + 2 merged 95:1/95:2 = 8/8;
   Sunni 8×3 with ZERO new upstream 404s; upstream TOC quirk recorded and
   handled: the print's surah-95 pericope covers ayahs 1-7 only, 95:8 still
   anchored via content-grounded extension) re-verified all
   7,559 units: PASS. The Al-Alaq onboarding (+113 units, 2026-12-13 — 19
   verses, the FIRST revelation: Qummi 13 anchored + SIX cat2 merged recoveries
   of 96:7/10/11/12/16/17 = 19/19 — the EIGHTH full-Qummi surah; Majma 12
   anchored + 7 merged = 19/19; Mizan 13 anchored + 6 merged = 19/19; Sunni
   19×3 with ONE new upstream 404 (tabari 96:7 — genuine upstream hole,
   honest gap kept); the print's Qadr head-line spells سورة with a sukun on
   the waw (سُوْرَةُ) — the documented diacritic-composition trap, handled by
   the permissive probe scan) re-verified all
   7,672 units: PASS. The Al-Qadr onboarding (+30 units, 2026-12-13 — 5
   verses, the Night of Decree: Qummi 4 anchored + ONE cat2 merged recovery of
   97:5 = 5/5 — the NINTH full-Qummi surah after 83/84/86/90/93/94/95/96; Majma
   4 anchored + 1 merged = 5/5; Mizan 5/5 ALL anchored via the FIRST page-top-head
   span of this Mizan stretch (NO HEAD_CUT — the head sits at CHAR 0 of p.330);
   Sunni 5×3 with ZERO new 404s) re-verified all
   7,702 units: PASS. The Al-Bayyinah onboarding (+24 units, 2026-12-14 — 8
   verses, the Clear Proof: Qummi 6 anchored + TWO cat2 merged recoveries of
   98:2/98:3 = 8/8 — the TENTH full-Qummi surah after 83/84/86/90/93/94/95/96/97;
   Majma 7 anchored + 1 merged = 8/8; Mizan 8/8 ALL anchored via the head+hi
   Mizan class with BOTH cuts (HEAD_CUT '( سورة البينة' MID-p.335 — one line
   two roles with END_CUT[97] — and END_CUT '( سورة الزلزال' MID-p.341);
   Sunni 8×3 with ZERO new 404s) re-verified all
   7,750 units: PASS. The Az-Zalzalah onboarding (+24 units, 2026-12-14 — 8
   verses, the Earthquake: Qummi 7 anchored + ONE cat2 merged recovery of 99:5
   = 8/8 — the ELEVENTH full-Qummi surah after 83/84/86/90/93/94/95/96/97/98;
   Majma 5 anchored + 3 merged = 8/8; Mizan 8/8 ALL anchored via the hi+cut
   Qummi class (the UNNUMBERED Zalzalah head sits at CHAR 0 of p.433 — the span
   starts naturally — and the MARKER'D Adiyat head sits MID-p.434 after the
   99:8 tail, the s91 spill-twist class); Sunni 8×3 with ZERO new 404s)
   re-verified all
   7,798 units: PASS. The Al-'Adiyat onboarding (+33 units, 2026-12-14 — 11
   verses, the Chargers: Qummi 11/11 ALL anchored on FIRST fetch — the
   TWELFTH full-Qummi surah after 83/84/86/90/93/94/95/96/97/98/99, zero
   honest gaps, ZERO merged recoveries needed, the unnumbered-head class
   recurring (the Qari'ah head carries no '101' marker digits);
   UPSTREAM QUIRK: the print's TOC pericope covers ayahs 1-10 only — 100:11
   anchored via content-grounded matching; Majma 8 anchored + 3 merged =
   11/11; Mizan 9 anchored + 2 merged = 11/11; Sunni 11×3 with ZERO new
   404s) re-verified all
   7,864 units: PASS. The Al-Qari'ah onboarding (+65 units, 2026-12-14 — 11
   verses, the Striking Calamity: Qummi 7 anchored + 3 cat2 merged recoveries =
   10/11 with ONE honest gap 101:11 (the print's TOC pericope covers ayahs
   1-10 only — the session-37/95/100 quirk class recurring, missing=[11]
   faithfully recorded); Majma 7 anchored + 4 merged = 11/11; Mizan 10 anchored
   + 1 merged = 11/11; Sunni 11×3 with ZERO new 404s) re-verified all
   7,929 units: PASS. The At-Takathur onboarding (+47 units, 2026-12-14 — 8
   verses, the Rivalry in World Increase: Qummi 3 anchored + 5 cat2 merged
   recoveries = 8/8 ZERO honest gaps (the THIRTEENTH full-Qummi surah); Majma
   7 anchored + 1 merged = 8/8; Mizan 7 anchored with ONE honest gap 102:8
   ('skip ayah split by apparatus in-span' — a NEW note class, never guessed);
   Sunni 8×3 with ZERO new 404s) re-verified all 7,976 units: PASS. The Al-'Asr onboarding (+18 units, 2026-12-14 — 3
   verses, the Declining Day: Qummi 2 anchored + 1 cat2 merged recovery = 3/3
   ZERO honest gaps; Majma 1 anchored + 2 merged = 3/3; Mizan 3/3 ALL
   anchored; Sunni 3×3 with ZERO new 404s) re-verified all 7,994 units: PASS. The Al-Humazah onboarding (+54 units, 2026-12-14 — 9
   verses, the Slanderer: Qummi 6 anchored + 3 cat2 merged recoveries = 9/9
   ZERO honest gaps (the FOURTEENTH full-Qummi surah); Majma 7 anchored + 2
   merged = 9/9; Mizan 9/9 ALL anchored; Sunni 9×3 with ZERO new 404s)
   re-verified all 8,048 units: PASS. The Al-Fil onboarding (+30 units, 2026-12-14 — 5
   verses, the Elephant: Qummi 4 anchored + 1 cat2 merged recovery = 5/5 ZERO
   honest gaps (the FIFTEENTH full-Qummi surah); Majma 3 anchored + 2 merged
   = 5/5; Mizan 5/5 ALL anchored; Sunni 5×3 with ZERO new 404s) re-verified
   all 8,078 units: PASS. The Quraysh onboarding (+24 units, 2026-12-14 — 4
   verses: Qummi 2 anchored + 2 cat2 merged recoveries = 4/4 ZERO honest gaps
   (the SIXTEENTH full-Qummi surah); Majma 3 anchored + 1 merged = 4/4; Mizan
   4/4 ALL anchored; Sunni 4×3 with ZERO new 404s) re-verified all 8,102
   units: PASS.
2. **The verbatim contract is now a live API.** Plugin v0.3.0 ships `verify_quote`:
   any agent can re-check a citation (verbatim substring + sha256 stamp match)
   before repeating it — the same contract as the build gate, exposed over MCP.
   9/9 tests pass (now including the 8th-work Ayyashi asserts).
3. **On-policy DPO negatives, never hand-written.** Rejected answers are real
   base-model outputs (glm-4-plus, no stored context), labeled by deterministic
   corpus checks on every row plus an LLM judge whose stance-level verdicts are
   only stored with verbatim evidence substrings. Judge coverage is FULL on all
   364 kept rows: the single outage-pending row (72:28) from a 2026-12-05 endpoint
   degradation mid-sweep (18 failed attempts including a trivial-prompt probe) was
   purged and re-judged to FULL the same day once the endpoint recovered, per the
   sweep protocol. Earlier: the 25 backlog rows from the 2026-12-04 endpoint outage
   were re-judged once the endpoint recovered (5 stale error entries purged and
   re-judged per the sweep protocol). 6 Ya-Sin rows with no valid draft remain
   dropped rather than synthesized — still documented per row in the generation report.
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
9. **Al-Mizan joined as a third Imami witness — with an evidence-chained license
   analysis, not vibes.** 420 units via ar.lib.eshia.ir book 12016 across eleven
   surah regions (incl. al-Baqarah 42/55 of the 2:1-141 target set — 2026-12-08,
   session 16 nospace-locus recovery of 2:135 from the p.309 group block) (Ya-Sin 83, ar-Rahman 78, Maryam 98 — 92 bracketed-anchored + 6
   honest merged flags, the largest single-surah Al-Mizan ingested to date,
   al-Mulk 30 — every one of the 30 ayahs
   bracketed-anchored, Nuh 28 — all 28 anchored, al-Jinn 28 — 27 anchored + 1
   honest merged flag, Fatihah 7, Mumtahanah 13, al-An'am 74-90 — 17, all
   anchored, al-Tawba 9:114 — 1, anchored); Ya-Sin's
   Imami side is now carried by BOTH witnesses — Al-Mizan (all 83 ingested
   verses) AND Majma' al-Bayan (83/83 units, 2026-12-08: the vol-8 tail of
   eshia 86854 serves content again, TOC-pinned span 646-680, 57 anchored +
   26 honest merged flags). The license call is jurisdiction-limited and sourced: author
   d. 15 Nov 1981; Iran reformed Art. 12 to life+50 on 22 Aug 2010 → protected
   in Iran until 2031; but Iran is not Berne/UCC/WTO and URAA does not restore
   Iranian works (U.S. Circ. 38a) → public domain in the US, the host
   jurisdiction — both facts stated in the card, not buried. The uncorrected
   transcription (نسخة غير مصححة) is flagged on every unit.
10. **The whole project is now mirrored on GitHub:** github.com/bravesigma/
   quran-md-data + quran-md-plugin (created and pushed 2026-12-05), alongside
   the HF dataset — with a credential stored outside the repos, never committed.

## What is NOT great (say it before a critic does)

1. **Coverage is 28 surahs of 114** (1,247 verses): 1, 2 (partial: 2:1-141), 3, 4, 6
   (74–90), 9 (1 verse), 14 (1 verse), 19, 36, 55, 60, 67, 71, 72, 76, 77, 78, 79, 80,
   81, 82, 83, 84, 85, 86, 87, 88, 89. This is a pilot-scale corpus, not
   a whole-Quran resource. At the audited pace this is months of work.
2. **Al-Mizan: the Arabic original is in, but the analysis has real limits.** The
   2026-12-05 no-restoration analysis puts the Arabic original in the US public
   domain (host jurisdiction) while it stays PROTECTED IN IRAN until 2031 and is
   not cleared for Germany (1930 bilateral caveat). The English translation
   (Tawheed Institute Australia — which explicitly forbids AI/database use) and
   the WOFIS translation remain excluded. The eshia transcription is marked
   نسخة غير مصححة (uncorrected) — orthography noise is possible; the flag rides
   on every Al-Mizan unit and the removal pledge stands if any finding is
   challenged by a verified rights-holder claim.
3. **Majma' al-Bayan was unavailable on the hosted source for surahs 3–4 and 20–40 at
   the 2026-12-04 audit** (eshia served 91-byte stubs on vols 2, 3, 7, 8 — verified).
   RESOLVED for Ya-Sin on 2026-12-08: the vol-8 tail serves content again and the
   surah-36 span (pp.646-680, TOC-pinned يس 646 / الصافات 681) is ingested — 83/83
   units, 57 anchored + 26 honest merged flags. The stub band (vols 2/3/7/8 pp.1-400)
   still persists for OTHER surah ranges — a real limit for future expansions,
   recorded, never worked around.
4. **106 verses have no Qummi unit** (the 2026-12-05 154-verse gap was decomposed by the
   phase4c audit — 117 recovered via pericope-bounded merged segments, 37 confirmed genuine;
   the count now stands at 106 honest-gap verses across 22 of the 28 covered surahs, and
   surahs 83, 84 AND 86 are gapless: 36/36 via 24 anchors + 12 merged recoveries, 25/25 via
   15 anchors + 10 merged recoveries, 17/17 via 12 anchors + 5 merged recoveries — the
   THIRD full-Qummi surah after 83/84; surah 88 lands at 25/26 via 23 anchors + 2 merged
   recoveries with ONE honest gap 88:10; surah 89 lands at 26/30 via 22 anchors + 4 merged
   recoveries with FOUR honest gaps 89:11/89:12/89:13/89:24; surah 85 carries 8 honest gaps
   85:6/7/9/16/17/18/19/20, surah 87 carries ONE honest gap 87:2
   — the Najaf print discusses without reproducing). The
   audit proves the gap is genuine; it is still a gap.
5. **Upstream API holes:** the by_ayah index 404s for 12 keys — Tabari 55:36, 55:51,
   55:53, 72:2, 77:16, 77:17, 81:9, 82:2 and Ibn Kathir 77:14, 77:18, 77:23, 86:16 (each retried
   live at least twice; recorded honest gaps, never worked around). Qurtubi is complete
   on all 1,247 ingested verses.
6. **The LLM supply chain is fragile.** The judge/generator endpoint hard
   rate-limited during the Ya-Sin DPO run (2026-12-04) and degraded again mid-sweep
   on 2026-12-05 (the al-Jinn judge pass left 72:28 pending for hours before the
   endpoint recovered and the sweep protocol closed it the same day); the run is
   checkpointed and retried with cooldowns rather than hand-written — which is the
   honest choice, but it makes build time unpredictable.
7. **Data scale is small for training:** 1,215 SFT train rows / 32 held-out eval;
   364 DPO train rows / 32 held-out eval. Useful as a groundedness probe and
   a policy demonstration; not yet a full fine-tuning corpus.
8. **Push state:** the dataset and plugin are pushed to HF and mirrored to
   GitHub (github.com/bravesigma/quran-md-data, github.com/bravesigma/quran-md-plugin).
   The push credential is a user-supplied GitHub fine-grained PAT stored OUTSIDE
   the repos with restricted permissions; the user will revoke it when pushes are
   done — correct hygiene, and the earlier HF-token revocation after chat exposure
   remains the security precedent.

## The one-line pitch, honestly qualified

"An AI-readable Quranic knowledge base where **every quote is provably in the
source, every sectarian claim is stored as a position rather than a verdict, and
every gap is documented instead of faked** — currently 16 surahs deep, designed to
scale the other 100 the same way."

10. **First new-surah onboarding (session 16): Ali 'Imran joins the KB.** 200 verses
   scaffolded (api.quran.com v4 meta; arabic_text fold-verified 200/200 against the stored
   Tanzil uthmani), corpus morphology attached, and Kenz al-Daqa'iq (the riwayat compilation)
   extracted from the cached vol2 pp. 8-334 al-Imran section — 200/200 units anchored with
   ZERO honest gaps. 13 surahs, 639 verses, 2,882 units.
11. **Second new-surah onboarding (session 17): An-Nisa joins the KB — queue item 4 CLOSED.**
   176 verses scaffolded (arabic_text fold-verified 176/176 against the sha256-checked Tanzil
   substrate via the new reusable gate `scripts/verify_scaffold_tanzil.py`), corpus morphology
   re-ingested (815 verse files), Kenz vol2 pp. 335-703 extracted (span pre-wired session 16) —
   176/176 units anchored, ZERO honest gaps; the riwayat compilation quotes every verse of all
   three hosted surahs (Kenz 62 → 438 — its hosted-print scope is now fully ingested). SFT train
   layer expanded 407 → 783 (surah 3 backfilled +200, surah 4 +176, canonical composer, flats
   rebuilt; DPO/probe deliberately untouched — documented policy). 14 surahs, 815 verses, 3,058
   units (imami 1,745). verify.py G1–G6 PASS; QA battery ALL PASS (re-baselined); plugin 9/9 v0.5.0.
12. **Full Sunni-side fill (session 17 continuation): surahs 3+4 had ZERO Sunni units — fixed.**
   1,128 new PD Arabic units fetched via api.quran.com (Tabari 200+176, Ibn Kathir 200+176,
   Qurtubi 200+176; the four known Tabari 404s on 55:36/51/53 and 72:2 remain the only honest
   Sunni gaps dataset-wide) — Sunni 1,313 → 2,441 (Tabari 435 → 811, Ibn Kathir 439 → 815,
   Qurtubi 439 → 815); total KB 3,058 → **4,186**. The Imami store was rebuilt work-by-work
   after the Sunni ingest (append-with-dedup semantics, every unit re-anchored from its
   sha-pinned substrate; 1,745 Imami restored). SFT rows for surahs 3+4 re-composed from the
   enriched KB so answers carry the Sunni excerpts too. verify.py G1–G6 PASS; QA battery ALL
   PASS; plugin 9/9 v0.6.0.

   **Session 18 (2026-12-09) — Al-Insan (76) joins the KB, 15 surahs / 846 verses / 4,712 units.**
   First surah beyond the hosted Kenz scope: Qummi vol 2 pp.398-399 (16 anchored + 7 merged
   recoveries = 23/31; 8 no-TOC-pericope honest gaps), Majma' vol 10 pp.608-626 (probe-walked,
   23 anchored + 8 merged = 31/31), Sunni full fill (31×3 via api.quran.com), Al-Mizan vol 20
   pp.119-143 (head-verified سورة الدهر = 31 Madani ayat; 30/31 anchored, honest gap 76:16).
   Bonus: the Qummi rebuild extended coverage to surahs 3 (180/200) and 4 (169/176) — the
   first Qummi units for those surahs anywhere in the dataset. The four Tabari 404s were
   retried live and remain honest upstream gaps. KB 4,186 → 4,712 (Sunni 2,534 / Imami 2,178).
   verify.py G1–G6 PASS (846 raw files); QA battery re-baselined (846/814/15) ALL PASS; plugin
   9/9 v0.7.0.

   **Session 19 (2026-12-09) — Al-Mursalat (77) joins the KB, 16 surahs / 896 verses / 5,006 units.**
   Both eshia spans were pinned by bounded probe walks BEFORE any fetch, evidence-adjacent to
   session 18's boundary work (new reusable diagnostic scripts/diag_walk_s77.py): Majma' vol 10
   pp.628-636 (27 anchored + 23 merged = 50/50; p.637 = the An-Naba head), Al-Mizan vol 20
   pp.144-157 (43 anchored + 7 merged = 50/50; first 77 refs p.145, first 78:1 refs p.158).
   Qummi's TOC lists the whole surah on a single page (vol 2 p.400; 78 opens 401): 19 anchored
   + 30 merged recoveries = 49/50, honest gap 77:13. Sunni fill 145 fetches (Tabari 48, Ibn
   Kathir 47, Qurtubi 50; five NEW upstream 404s — Tabari 77:16/17, Ibn Kathir 77:14/18/23 —
   retried live twice, honest). Machine lesson documented: Al-Mizan targets come from the
   3-digit text substrates ingest_commentary builds, so the Mizan fetch must run AFTER the
   Sunni ingest (0/0 caught and root-caused mid-chain). KB 4,712 → 5,006 (Sunni 2,679 / Imami
   2,327; +294 units, deltas reconcile exactly). verify.py G1–G6 PASS (896 raw files); QA
   battery re-baselined (896/864/16) ALL PASS; plugin 9/9 v0.8.0.

   **Session 20 (2026-12-09) — An-Naba (78) joins the KB, 17 surahs / 936 verses / 5,243 units.**
   All three eshia spans pinned by bounded probe walks BEFORE any fetch (new reusable
   diagnostic scripts/diag_walk_s78.py): Majma' vol 10 pp.637-648 (p.637 = the An-Naba head,
   40 ayat matching Tanzil; 22 anchored + merged flags = 40/40), Al-Mizan vol 20 pp.158-178
   (37 anchored + 3 merged = 40/40; first 79:1 refs p.179). NEW MACHINERY — opt-in
   QUMMI_SPAN_OVERRIDES: the TOC-driven plan alone gave span 401-401 (12/40 anchored) because
   the content-extend rule needs verse-text refs and p.402 quotes none — but cached-page
   inspection proved commentary flows onto p.402 (the الأحقاب riwaya at p.402 top continues
   the 78:22 variant reading quoted at p.401 tail) up to the An-Nazi'at head line mid-page;
   the override (evidence-commented, codepoint-escaped cut needle, loud-fail if absent, other
   surahs byte-identical) extended the span: 18/40 anchored + 19 merged recoveries = 37/40,
   honest gaps 78:4/5/22. Sunni fill 120 fetches (Tabari/IK/Qurtubi 40 each, ZERO new 404s).
   KB 5,006 → 5,243 (Sunni 2,799 / Imami 2,444; +237 units, deltas reconcile exactly; Ayyashi
   46 and Kenz 438 unchanged = honest work-scope for 78). verify.py G1–G6 PASS (936 raw
   files); QA battery re-baselined (936/904/17) ALL PASS; plugin 9/9 v0.8.1.

   **Session 21 (2026-12-10) — An-Nazi'at (79) joins the KB, 18 surahs / 982 verses / 5,507 units.**
   All three eshia spans pinned by bounded probe walks BEFORE any fetch, reusing the session-20
   diagnostic (diag_walk_s78.py is host-generic): Majma' vol 10 pp.649-660 (p.649 TOP = the
   An-Nazi'at head, 46 ayat matching Tanzil; 79:46 refs on p.660; Abasa head TOP p.661 — 24
   anchored + merged flags = 46/46), Al-Mizan vol 20 pp.179-198 (first 79:1 refs p.179 exactly
   as session 20 observed; last 79-only refs p.198; the Abasa head verified at char 2 of p.199,
   print head count 42 vs Tanzil 40 noted honestly — 39 anchored + 7 merged = 46/46). Qummi
   span override 402-404 with the cut needle extracted PROGRAMMATICALLY from the served page
   ("80 سُورَةُ عَبَسَ مَكِّيَّةٌ" mid-p.404; diacritic-order trap documented: the typed
   spelling does not match the served codepoints; needle unique in the blob, loud-fail if
   absent): 25/46 anchored + 9 merged recoveries = 34/46, honest gaps 79:5/15/17-22/31/37-39;
   other surahs byte-identical (77 unchanged 19/50, 78 unchanged 18/40). Sunni fill 138 fetches
   (Tabari/IK/Qurtubi 46 each, ZERO new 404s). KB 5,243 → 5,507 (Sunni 2,937 / Imami 2,570;
   +264 units, deltas reconcile exactly: +138 Sunni, +46 Majma, +34 Qummi, +46 Mizan; Ayyashi
   46 and Kenz 438 unchanged = honest work-scope for 79). verify.py G1–G6 PASS (982 raw files);
   QA battery re-baselined (982/950/18) ALL PASS with a new surah-79 integrity block; plugin
   9/9 v0.9.0. DPO/probe deliberately untouched (documented policy).

   **Session 22 (2026-12-10) — Abasa (80) joins the KB, 19 surahs / 1,024 verses / 5,757 units.**
   Spans pinned by bounded probe walks BEFORE any fetch: Majma' vol 10 pp.661-669 (Abasa head
   TOP p.661, 42-ayat print count matching the substrate; Takwir head TOP p.670 — 24 anchored +
   merged flags = 42/42), Al-Mizan vol 20 pp.199-212 (Abasa head TOP p.199; the Takwir head
   '( سورة التكوير مكية وهي تسع وعشرون آية )' verified at char 1013 MID-p.212 -> END_CUT keeps
   the 80 tail — 31 anchored + 10 merged = 41/42, honest gap 80:16). Qummi span override
   404-407 with the Takwir head-line cut needle extracted PROGRAMMATICALLY from the served
   page (spelled سِورَةُ التَّكْوِيرُ — kasra on س, damma-ending, NO '81 ' print marker; the
   typed damma-form does not match; needle unique, loud-fail if absent): 20 anchored + 21
   merged recoveries = 41/42, honest gap 80:18. SUBSTRATE CORRECTION: the sha256-anchored
   Tanzil uthmani substrate has 42 ayat for surah 80 (غبرة/قترة = separate ayat 40+41, the
   Kufan split) — the classical prints' 42 MATCHES the substrate; the scaffold gate caught
   the initial 40-key undercount BEFORE propagation -> 42/42 fold-verified, zero mismatches.
   Sunni fill 126 fetches (42x3, ZERO new 404s). KB 5,507 → 5,757 (Sunni 3,063 / Imami 2,694;
   +250 units, deltas reconcile exactly: +126 Sunni, +42 Majma, +41 Qummi, +41 Mizan; Ayyashi
   46 and Kenz 438 unchanged = honest work-scope for 80). verify.py G1–G6 PASS (1,024 raw
   files); QA battery re-baselined (1,024/992/19) ALL PASS with a new surah-80 integrity block;
   plugin 9/9 v0.10.0. DPO/probe deliberately untouched (documented policy).

   **Session 23 (2026-12-10) — At-Takwir (81) joins the KB, 20 surahs / 1,053 verses / 5,926
   units.** The ayah count was derived from the sha256-anchored Tanzil substrate FIRST
   (index=81 block → 29 ayat) and every print head independently agrees (Qummi 'تسع و
   عشرون 29', Majma 'تسع و عش', Mizan 'تسع وعشرون آية') — 29/29 fold-verified scaffold.
   Spans pinned by bounded probe walks BEFORE any fetch: Qummi TOC said pp.407-408 but the
   walk showed 81:22-29 commentary continues through p.409 (the TOC bound would have
   truncated it) → span override 407-409 with the Infitar head-line cut needle extracted
   PROGRAMMATICALLY from the served page ('82 سُورَةُ الْإِنْفِطَارِ مَكِّيَّةٌ', 19-ayat
   count = substrate; 21 anchored + 6 merged recoveries = 27/29, honest gaps 81:14
   no-TOC-pericope + 81:26). Majma' vol 10 pp.670-678 (Infitar head opens p.679 —
   page-aligned end, no cut needed; 8 anchored + 21 merged flags = 29/29). Al-Mizan vol 20
   pp.212-222 (HEAD_CUT reuses the session-22 Takwir needle — one line, two roles; the
   Infitar head sits on p.222, NOT on p.223 which opens with the Takwir closing formula
   'والسورة مكية بلا كلام' then 82:1 quotes directly; 24 anchored + 3 merged = 27/29,
   honest gaps 81:8 + 81:29 apparatus-split). Sunni fill 87 fetches, ONE new upstream 404
   (Tabari 81:9 — retried, direct API 404 confirmed, recorded honest gap, never worked
   around). KB 5,757 → 5,926 (Sunni 3,149 / Imami 2,777; +169 units, deltas reconcile
   exactly: +86 Sunni [28 Tabari + 29 IK + 29 Qurtubi], +29 Majma, +27 Qummi, +27 Mizan;
   Ayyashi 46 and Kenz 438 unchanged = honest work-scope for 81). verify.py G1–G6 PASS
   (1,053 raw files); QA battery re-baselined (1,053/1,021/20) ALL PASS with a new surah-81
   integrity block; plugin 9/9 v0.11.0. DPO/probe deliberately untouched (documented policy).

   **Session 24 (2026-12-10) — Al-Infitar (82) joins the KB, 21 surahs / 1,072 verses / 6,038 units.**
   (Committed to README + PROGRESS only — this changelog skipped it; summarized here.) Session-24
   HEAD-cut machinery added to the Qummi override class (Infitar head MID-p.409 after the 81:29
   tail); Tabari 82:2 upstream 404 confirmed twice, honest; +112 units, deltas reconcile exactly;
   QA battery 2k block; plugin v0.12.0.

   **Session 25 (2026-12-10) — Al-Mutaffifin (83) joins the KB, 22 surahs / 1,108 verses / 6,252 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (36; all three print heads agree).
   Spans probe-walked BEFORE fetch: Majma' vol 10 pp.685-694 (head TOP p.685, 36 ayat = substrate;
   Inshiqaq head opens p.695), Al-Mizan vol 20 pp.229-240 (HEAD_CUT '( سورة المطففين' char 547 of
   p.229 — one line two roles with END_CUT[82]; END_CUT '( سورة الانشقاق' char 1241 of p.240,
   25 ayat = substrate; NEXT_OPENER (84,1)), Qummi TOC plan (410,411) overridden by TWO served-text
   facts (the 82 theology tail precedes the 83 head MID-p.410 -> head-cut; 83 commentary runs onto
   p.412 -> hi=412 + cut at the 84 head char 895) — BOTH needles extracted programmatically via
   folded-coordinate back-mapping (typed forms count=0, the documented diacritic-order trap);
   pre-fetch gate verified every needle count=1 before any fetch. Chain: Sunni fill 108 fetches
   (36×3, ZERO new 404s) -> Sunni 3,205 -> 3,313; Qummi 24 anchored + 12 merged = 36/36 (ZERO
   honest gaps — first full-Qummi surah since 4) -> 1,016; Majma 23 anchored + 13 merged = 36/36
   -> 732; Mizan 32 anchored + 2 merged = 34/36 (honest gaps 83:5 + 83:16) -> 707; Ayyashi/Kenz 0
   = honest work-scope. KB 6,038 → 6,252 (Sunni 3,313 / Imami 2,939; +214 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,108 raw files); QA battery re-baselined (1,108/1,076/22) ALL
   PASS with a new surah-83 integrity block 2l. DPO/probe deliberately untouched (documented
   policy).

   **Session 28 (2026-12-11) — At-Tariq (86) joins the KB, 25 surahs / 1,172 verses / 6,626 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (17; all three print heads agree —
   Qummi '86' marker + 'سُورَةُ الطَّارِقِ مَكِّيَّةٌ آيَاتُهَا سَبْعَ عَشْرَةَ 17' MID-p.415
   char 248 via folded-coordinate back-mapping, typed forms count=0; Majma '(86) سورة الطارق
   مكية و آياتها سبع عشرة (17)' TOP p.712 433-byte pure head page; Mizan '( سورة الطارق مكية
   وهي سبع عشرة آية )' char 1257 MID-p.257); scaffold 17/17 fold-verified zero mismatches,
   mushaf page 591. Spans probe-walked BEFORE fetch: Majma' vol 10 pp.712-716 (head TOP p.712;
   86 refs p.713-716 incl. 86:17 the LAST ayah; A'la head opens p.717 pure head page — no cut,
   leak-check clean), Al-Mizan vol 20 pp.257-263 (HEAD_CUT '( سورة الطارق' char 1257 of p.257 —
   one line two roles with END_CUT[85]; END_CUT '( سورة الأعلى' char 114 of p.263, 19 ayat =
   Tanzil surah-87 count; 86 refs p.258-262; NEXT_OPENER (87,1)), Qummi (415,416) (the 86 head
   MID-p.415 char 248 after the 85 بحث tail -> head-cut, byte-identical to OVERRIDES[85].cut;
   86 commentary runs through p.416 up to the A'LA head char 1123 of p.416 -> hi=416 + cut) —
   BOTH needles extracted programmatically via folded-coordinate back-mapping (typed forms
   count=0, the documented diacritic-order trap); pre-fetch gate verified every needle count=1
   before any fetch. Chain: Sunni fill 51 fetches (17×3, ONE new 404: Ibn Kathir 86:16, retried,
   honest) -> Sunni 3,454 -> 3,504; Qummi 12 anchored + 5 merged = 17/17 (ZERO honest gaps —
   THIRD full-Qummi surah after 83/84) -> 1,072; Majma 9 anchored + 8 merged = 17/17 -> 796;
   Mizan 15 anchored + 2 merged = 17/17 (zero honest gaps) -> 770; Ayyashi/Kenz 0 = honest
   work-scope. KB 6,525 → 6,626 (Sunni 3,504 / Imami 3,122; +101 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,172 raw files); QA battery re-baselined (1,172/1,140/25)
   ALL PASS with a new surah-86 integrity block 2o. Plugin v0.15.0 → v0.16.0 (s86 asserts,
   9/9). DPO/probe deliberately untouched (documented policy).

   **Session 29 (2026-12-11) — Al-A'la (87) joins the KB, 26 surahs / 1,191 verses / 6,739 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (19; all three print heads agree —
   Qummi '87' marker + 'سُورَةُ الْأَعْلَى مَكِّيَّةٌ آيَاتُهَا تِسْعَ عَشْرَةَ 19' MID-p.416
   char 1123 via folded-coordinate back-mapping — the folded form spells 'سوره الاعلي', the
   typed الاعلى count=0, the ى->ي fold trap this session; Majma '(87) سورة الأعلى مكية و
   آياتها تسع عشرة (19)' TOP p.717 head-marker at char 6; Mizan '( سورة الأعلى مكية وهي تسع
   عشرة آية )' char 114 MID-p.263); scaffold 19/19 fold-verified zero mismatches, metadata
   Al-A'la/الأعلى, mushaf pages 591-592. Spans probe-walked BEFORE fetch: Majma' vol 10
   pp.717-722 (head TOP p.717; 87 refs p.719-722 incl. 87:18 max surfaced; Ghashiyah head
   opens p.723 431-byte pure head page — no cut, leak-check clean), Al-Mizan vol 20 pp.263-272
   (HEAD_CUT '( سورة الأعلى' char 114 of p.263 — one line two roles with END_CUT[86];
   END_CUT '( سورة الغاشية' char 224 of p.272, print count 26 = Tanzil surah-88 count parsed
   from the wa-prefixed compound 'ست وعشرون'; 87 refs p.264-271 incl. 87:19 the LAST ayah;
   NEXT_OPENER (88,1); 19/19 anchored ZERO flags — the first fully-anchored Mizan span since
   83), Qummi (416,417) head-ONLY override (the 87 head MID-p.416 char 1123 after the 86 بحث
   tail -> head-cut, byte-identical to OVERRIDES[86].cut; NO end cut needed — the TOC plan end
   417 is already exact, the marker-less Ghashiyah head 'سُورَةُ الْغَاشِيَةٍ' sits at char 0
   of p.418 outside the span, the session-22 Takwir-class marker-less head) — the needle
   count=1 gate + leak-checks verified BEFORE any fetch. Chain: Sunni fill 57 fetches (19×3,
   ZERO new 404s — the eleven documented keys are all pre-87, retried, honest) -> Sunni
   3,504 -> 3,561; Qummi 13 anchored + 5 merged recoveries 87:5/10/11/16/17 = 18/19 (ONE
   honest gap 87:2) -> 1,090; Majma 11 anchored + 8 merged = 19/19 -> 815; Mizan 19/19
   anchored (zero honest gaps) -> 789; Ayyashi/Kenz 0 = honest work-scope. KB 6,626 → 6,739
   (Sunni 3,561 / Imami 3,178; +113 units, deltas reconcile exactly). verify.py G1–G6 PASS
   (1,191 raw files); QA battery re-baselined (1,191/1,159/26) ALL PASS with a new surah-87
   integrity block 2p. Plugin v0.16.0 → v0.17.0 (s87 asserts, 9/9). DPO/probe deliberately
   untouched (documented policy).

   **Session 30 (2026-12-12) — Al-Ghashiyah (88) joins the KB, 27 surahs / 1,217 verses / 6,894 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (26; all three print heads agree —
   Qummi marker-less 'سُورَةُ الْغَاشِيَةٍ مَكِّيَّةٌ آيَاتُهَا سِتٌّ وَ عِشْرُونَ 26' at
   CHAR 0 of served p.418 (the session-22 Takwir-class marker-less head, nothing precedes it),
   extracted via folded 'سوره الغاشيه' — typed forms count=0, the documented extract-never-type
   trap; Majma '(88) سورة الغاشية مكية و آياتها ست و عش(رون)' TOP p.723 head-marker at char 6
   (431-byte pure head page, session-29 evidence); Mizan '( سورة الغاشية مكية وهي ست وعشرون
   آية )' char 224 MID-p.272, wa-prefixed compound 'ست وعشرون' parsed by the extended
   words_count); scaffold 26/26 fold-verified zero mismatches, metadata Al-Ghashiyah/الغاشية,
   mushaf page 592. Spans probe-walked BEFORE fetch: Qummi (418,419) — the Fajr head
   '89 سُورَةُ الْفَجْرِ مَكِّيَّةٌ آيَاتُهَا ثَلاثُونَ 30' sits MID-p.419 char 1059 (print
   count 30 = Tanzil surah-89 count; the Fajr pericope 1-5 TOC-starts the SAME page) ->
   hi=419 (belt-and-suspenders: the TOC plan end is already 419) + cut needle (keep-BEFORE-
   needle), NO head key (head at char 0); both needles count=1 in the pp.418-419 blob,
   leak-check pp.420+ clean, zero 88 refs before the head and after the cut (probe_s88_
   qummi_needles.py); Majma vol 10 pp.723-729 (head TOP p.723, 26-ayat print count =
   substrate, 88 refs p.725-729 incl. 88:26 the LAST ayah, Fajr head opens p.730 671-byte
   pure head page — no cut, leak-check clean; probe_s88_majma_span.py); Mizan vol 20
   pp.272-277 (HEAD_CUT[88] = '( سورة الغاشية' same needle as END_CUT[87] one line two
   roles, END_CUT[88] = '( سورة الفجر' extracted from served p.277 char 951 MID-PAGE,
   print count 30 = Tanzil surah-89 count, NEXT_OPENER (89,1), AYAH_COUNTS[88]=26; 88 refs
   p.273-277 incl. 88:26 the LAST ayah; probe_s88_mizan_head.py, both needles count=1 in
   the pp.272-277 blob); consolidated pre-fetch gate 24/24 PASS (prefetch_gate_s88.py)
   BEFORE any fetch. Chain: Sunni fill 78 fetches (26×3, ZERO new 404s — the eleven
   documented keys are all pre-88, retried, honest) -> Sunni 3,561 -> 3,639; Qummi 23
   anchored + 2 merged recoveries = 25/26 (ONE honest gap 88:10 kept) -> 1,115; Majma
   16 anchored + 10 merged = 26/26 (zero honest gaps) -> 841; Mizan 23 anchored + 3 merged
   88:6/7/10 = 26/26 (zero honest gaps) -> 815; Ayyashi/Kenz 0 = honest work-scope.
   KB 6,739 → 6,894 (Sunni 3,639 / Imami 3,255; +155 units, deltas reconcile exactly).
   verify.py G1–G6 PASS (1,217 raw files); QA battery re-baselined (1,217/1,185/27) ALL
   PASS with a new surah-88 integrity block 2q. Plugin v0.17.0 → v0.18.0 (s88 asserts,
   9/9). DPO/probe deliberately untouched (documented policy).

   **Session 42 (2026-12-14) — Al-'Adiyat (100) joins the KB, 39 surahs / 1,381 verses / 7,864 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (11; all three print
   heads agree: Qummi MARKER'D '100 سُورَةُ الْعَادِيَاتِ مَكِّيَّةٌ [1] 11'
   MID-p.434 char 255 — the session-41 pinned evidence re-verified by the probe,
   the needle BYTE-IDENTICAL to OVERRIDES[99].cut one line two roles, the
   [1]-digit apparatus form; Majma '(100) سورة العاديات مكية و آياتها إحدى
   عشرة' TOP p.801 char 6; Mizan '( سورة العاديات مدنية وهي إحدى عشرة آية )'
   char 1563 of p.344 MID-PAGE — the print titles Al-Adiyat مدنية, an upstream
   print anomaly, informational only: standard view Makkan, count 11 agrees),
   scaffold 11/11 fold-verified zero mismatches, metadata Al-'Adiyat/العاديات
   Meccan, mushaf pages 599-600. Spans probe-walked BEFORE fetch: Qummi
   (434,439) — the head+hi override class (NO cut): MARKER'D Adiyat head
   (keep-FROM-needle head key STARTS the span with the 99:8 tail preceding) +
   the UNNUMBERED Qari'ah head 'سُورَةُ الْقَارِعَةِ مَكِّيَّةٌ' (print count
   11 = Tanzil surah-101; NO '101' marker digits — the SECOND unnumbered-head
   occurrence after the session-40 Zalzalah head) at CHAR 0 of p.440 PAGE-TOP
   -> hi=439, NO cut (TOC plan end 439 agrees); head needle count=1 in the
   pp.434-439 blob, leak-checks clean (probe_s100_qummi_needles.py); Majma
   vol 10 pp.801-805 (head TOP p.801, refs pp.801-805 max surfaced 11,
   Qari'ah head opens p.806 — no cut, leak-check clean;
   probe_s100_majma_span.py); Mizan vol 20 pp.344-348 (HEAD_CUT[100] =
   '( سورة العاديات' — the Adiyat head sits MID-p.344 char 1563 with the 99:8
   tail preceding, byte-identical to END_CUT[99] one line two roles;
   END_CUT[100] = '( سورة القارعة' char 412 of p.348 MID-PAGE print count 11
   = Tanzil surah-101 (extracted, never typed), NEXT_OPENER (101,1),
   AYAH_COUNTS[100] = 11; both needles count=1 in the pp.344-348 blob;
   probe_s100_mizan_head.py); consolidated pre-fetch gate 27/27 PASS
   (prefetch_gate_s100.py) BEFORE any fetch. Chain: Sunni fill 33 fetches
   (11×3 — ZERO new upstream 404s) -> Sunni rebuild 4,097 -> 4,130 BEFORE the
   eshia fetches -> Qummi 11/11 ALL anchored on FIRST fetch (the TWELFTH
   full-Qummi surah after 83/84/86/90/93/94/95/96/97/98/99; UPSTREAM QUIRK:
   the print's TOC pericope covers ayahs 1-10 ONLY (b=10 vs Tanzil 11, the
   session-37/95 class) — 100:11 still anchored via content-grounded matching
   inside the span, the plan entry faithfully records missing=[11]) -> 1,266;
   Majma 8 anchored + 3 merged 100:1/100:7/100:10 'short/unmatchable ayah'
   detection limit = 11/11 (zero honest gaps) -> 1,005; Mizan 9 anchored + 2
   merged 100:10/100:11 = 11/11 (zero honest gaps) -> 979; Ayyashi/Kenz 0 =
   honest work-scope. The documented fetch-re-segmentation GOTCHA hit and was
   handled (drift reverted via git checkout raw/, the surah-100 report/plan
   entries re-merged from the captured s100_recovery_entry_*.json artifacts
   recover_s100_eshia.py; the expected 8-file modified set matched exactly).
   KB 7,798 -> 7,864 (Sunni 4,130 / Imami 3,734; +66 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,381 raw files); QA battery re-baselined
   (1,381/1,349/39) ALL PASS with a new surah-100 integrity block. SFT train
   1,338 -> 1,349 (+11, surah 100 = TRAIN split; resplit TRAIN_SURAHS +100
   registered), flats 1,349/32/364/32. DPO/probe deliberately untouched
   (documented policy). Plugin v0.29.0 → v0.30.0 (s100 asserts, 9/9) next.

   **Session 58 (2026-12-16) — Al-A'raf scope 7:1-100 joins the KB, 55 surahs / 1,680 verses / 9,639 units. The first partial-scope surah (7:1-100 of 206, the surah-6 74-90 partial precedent — the full Mizan A'raf territory runs pp.5-300+ with heavy essay interleaving; the 7:101-206 remainder is queued).**
   Ayah count derived from the pinned Tanzil substrate FIRST (206 for the
   full surah; scope 1-100) — all three print heads agree on 206: Qummi
   BARE-marker'D '7 سورة الأعراف مكية و هي مائتان و ست آية 206' MID-vol1-
   p.222 char 1847 with the 6:165 tail preceding (HEAD-ONLY override — the
   plan supplies lo/hi (222,238) from the TOC pericope map for the 1-100
   targets, the {head}-only form, NO hi/cut needed); Majma '(7) سورة
   الأعراف مكية و آياتها ست و مائتان (206)' TOP vol4 p.608 char 6 (the
   print's توضيح records a Medinan opinion — قتادة و الضحاك — against the
   head's مكية, documented in-print, api.quran.com Meccan); Mizan
   ARABIC-INDIC '(٧) سورة الأعراف مكية وهي مائتا وستة آية (٢٠٦)' char 23
   of vol8 p.5 — a NEW head-form class (٧ in parens; only the section
   basmala precedes; vol 8 pp.1-4 are blank بدون متن). Metadata
   Al-A'raf/الأعراف Meccan (api.quran.com), mushaf pages 151-163, scaffold
   100/100 fold-verified zero mismatches (106 scope-remainder ayahs
   documented). Mizan page prefetch 224 pages (resumable foreground
   chunks). Pre-fetch gate ALL PASS (prefetch_gate_s7.py — 38 checks).
   Sunni fill 300 fetches ZERO new upstream 404s -> Sunni rebuild 4,726 ->
   5,026. Eshia fetches: Qummi 55 anchored -> cat2 merged recovery
   RECOVERED 39 (recover_qummi_merged_s7.py; the 57-102 pericope pages
   quote only ~13 of its 46 verses verbatim — the print's word-gloss
   style for this stretch) -> Qummi 94/100 with SIX honest TOC gaps
   7:12/13/14/15/16/25 (the edition's own TOC map has no pericope for
   them, never guessed); Majma 90 anchored + 10 merged = 100/100 ZERO
   honest gaps (scope span (608,700) — p.700 carries the 7:100-101 group
   discussion); Mizan via the TARGETED DRIVER fetch_mizan_s7_targeted.py
   (all 200 span pages pre-cached, zero page drift) 94 anchored + 4
   merged = 98/100 with TWO honest gaps 7:6/7:39. SESSION-58 MACHINERY
   FIX: the Majma segment_surah gained the inversion guard (the s1 Qummi
   hardening class) — the head-page apparatus refs {29,137} made the
   naive min(ayah>a) end bound land BEFORE the preceding discussion for
   nine verses -> 0-char windows; the guard opens at the nearest
   preceding anchor IN BLOB ORDER, the targeted driver re-segmented s7
   clean, all ten merged windows non-empty. Drift GOTCHA handled
   (recover_s7_eshia.py, expected 8-file modified set matched exactly).
   Ingest chain: Qummi 1,459 -> 1,553, Majma 1,204 -> 1,304, Mizan 1,174
   -> 1,272, Ayyashi 46, Kenz 438 -> Imami 4,613; total KB 9,047 ->
   9,639. Morphology 1,680 verse files; coverage 1,680/55; verify.py
   G1-G6 PASS. SFT 1,548 -> 1,648 (surah 7 = TRAIN split; resplit
   TRAIN_SURAHS +7 registered), flats 1,648/32/364/32. QA battery
   re-baselined (1,680/1,648/55) ALL PASS + new surah-7 integrity block
   (391 checks). DPO/probe deliberately untouched (documented policy).
   Plugin v0.45.0 -> v0.46.0 (s7 asserts, 9/9). Next target: the surah-7
   scope remainder 7:101-206, or surah 8 (Al-Anfal, 75 ayat) — the next
   numeric gap.

**Session 57 (2026-12-15) — Al-Ma'idah (5) joins the KB, 54 surahs / 1,580 verses / 9,047 units. The post-tail gap-fill phase begins (the tail 71-114 completed in sessions 40-56; 61 surahs remain: 7, 8, 10-13, 15-18, 20-35, 37-54, 56-59, 61-66, 68-70).**
   Ayah count derived from the pinned Tanzil substrate FIRST (120; all three
   print heads agree: Qummi BARE-marker'D '5 سورة المائدة مدنية و هي مائة و
   عشرون آية 120' MID-vol1-p.160 char 276 — NO tashkeel in this early-print
   region, unlike the diacritic-heavy late-surah heads; Majma '(5) سورة
   المائدة مدنية و آياتها عشرون و مائة' TOP p.231 char 6; Mizan QUOTED
   '« سورة المائدة مدنية وهي مائة وعشرون آية »' char 508 of p.156 MID-PAGE
   — a NEW head-form class (« » not parens); all three prints say مدنية =
   api.quran.com), scaffold 120/120 fold-verified zero mismatches, metadata
   Al-Ma'idah/المائدة Medinan (api.quran.com), mushaf pages 106-127. NEW
   LOCATION WORK (the first surah outside the located territory): Qummi
   vol 1 (surahs 1-~81 — the FIRST vol-1 entry in the OVERRIDES dict; the
   TOC pericope map gave pp.160-192 directly), Majma vol 3 (stride-scan +
   bisect located the (5) head at p.231; the BACK-MATTER boundary at
   p.419; the surah-6 head lives cross-volume in vol 4), Mizan vol 5+6
   (the built-in locate's vol-4 return was a FALSE POSITIVE — the surah-5
   head found by stride scan at vol 5 p.156; the span crosses the vol 5/6
   boundary — the FIRST TWO-TUPLE span in the SPANS dict). Spans:
   Qummi (160,193) COMPOSITE head keep-FROM + hi + cut at the An'am head
   MID-p.193 char 1707 (the s91 spill class — TOC plan end 192
   under-counts); Majma (3,231,418) — the BACK-MATTER boundary replaces
   the next-head bound (the surah-114 structural class, cross-volume), NO
   cut; Mizan [(5,156,401),(6,1,377)] with HEAD_CUT[5] = the QUOTED head
   « … » keep-FROM + NO END_CUT — no An'am head inside the span: the
   vol-tail completion note '(تم والحمد لله)' on vol 6 p.377 replaces the
   next-head bound (the surah-114 structural class; vol 6 p.378 =
   blank-page note, p.379 = الفهرس, vol 5 p.402 = فهرس); NEXT_OPENER (6,1),
   AYAH_COUNTS[5] = 120; head-line count=1 in the pp.156-401 + 1-377 blob.
   Consolidated pre-fetch gate ALL PASS (prefetch_gate_s5.py — 32 checks)
   BEFORE any fetch; print counts agree everywhere — NO quirk gate. Chain:
   verse scaffolds 5:1-5:120 (120 files, fold-verified) -> Sunni fill 360
   fetches (120x3; ONE NEW upstream 404: Ibn Kathir 5:97 — a NEW documented
   honest gap, retried live, never guessed) -> Sunni rebuild 4,367 -> 4,726
   BEFORE the eshia fetches -> Mizan page prefetch (620 pages, resumable
   foreground chunks — the sandbox reaps background processes) -> fetch 5
   (Qummi 93 / Majma 114 / Mizan 120 anchored; Mizan via the TARGETED
   DRIVER fetch_mizan_s5_targeted.py — all 620 span pages pre-cached, zero
   page drift on Mizan; substrate 1,173,822 chars — the largest to date) ->
   cat2 merged recovery RECOVERED 25 verses (recover_qummi_merged_s5.py,
   ALL windows bounded by anchored-ayah boundaries, page-fallback variant
   NOT needed; 5:10/5:50 NOT in any cached pericope — the edition's own
   TOC pericope map has no cached entry for them, left honestly uncovered,
   never guessed) -> GOTCHA handled: fetch re-segmented committed segments
   — reverted via git checkout raw/ with only the surah-5 report/plan
   entries re-merged from the captured s5_recovery_entry_*.json artifacts
   (recover_s5_eshia.py — the template's uncovered-key bug FIXED
   preemptively this session; expected 8-file modified set matched
   exactly) -> ingest chain (Qummi 1,341 -> 1,459 [93 anchored + 25
   recovered + 2 honest gaps], Majma 1,084 -> 1,204 [114 anchored + 6
   merged], Mizan 1,054 -> 1,174 [120/120 ALL anchored], Ayyashi 46, Kenz
   438 -> Imami 4,321; all FIVE Imami works re-ingested after the Sunni
   rebuild wipes the store — the documented chain order) -> morphology
   1,580 verse files -> coverage 1,580/54 -> verify.py G1-G6 PASS (1,580
   raw files) -> SFT 1,428 -> 1,548 expansion (surah 5 = TRAIN split;
   resplit TRAIN_SURAHS +5 registered — no session-38-class gap), flats
   1,548/32/364/32 -> QA battery re-baselined (1,580/1,548/54) ALL PASS +
   new surah-5 integrity block. KB 8,346 -> 9,047 (+717 units, deltas
   reconcile exactly). DPO/probe deliberately untouched (documented
   policy). Plugin v0.44.0 -> v0.45.0 (s5 asserts, 9/9) next.

   **Session 56 (2026-12-15) — An-Nas (114) joins the KB: THE COMPLETE QURAN, 53 surahs / 1,460 verses / 8,346 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (6; all three
   print heads agree: Qummi PAREN-MARKER'D '(114) سُورَةُ النَّاسِ
   مَكِّيَّةٌ [مَدَنِيَّةٌ] آيَاتُهَا سِتٌّ (6)' at CHAR 0 of p.450
   PAGE-TOP — the bracketed apparatus documents the revelation-place
   dispute IN THE PRINT; Majma '(114) سورة الناس مكية و آياتها ست' TOP
   p.867 char 6 with the توضيح saying مدنية — the dispute again IN THE
   PRINT; Mizan '( سورة الناس مدنية وهي ست آيات )' char 712 of p.395
   MID-PAGE — the توضيح-form print titles Nas مدنية, matching Majma; both
   prints' head-line مكية forms vs the مدنية clarifications all extracted
   byte-exactly and documented; api.quran.com metadata says Meccan,
   agreeing with the head lines), scaffold 6/6 fold-verified zero
   mismatches, metadata An-Nas/الناس Meccan (api.quran.com), mushaf page
   604. LAST-SURAH class: no next-surah bound exists, so the GENERIC
   probes (which require an N) were replaced by a CONTENT-GROUNDED
   last-surah walk (scripts/probe_s114_last_surah.py) that derives the end
   bounds from structural back-matter boundaries, all needles EXTRACTED
   never typed: Qummi — the Nas pericope runs p.450 ONLY (the edition's
   own TOC pericope (450, 1-6), zero 114 refs beyond it); p.451 opens the
   print's closing CODA (the Quran-compilation hadith 'يا علي القرآن خلف
   فراشي في الصحف'), p.452 carries the COLOPHON ('قد وقع الفراغ من تصحيح
   هذا الكتاب المستطاب (تفسير علي ابن إبراهيم القمي…') -> OVERRIDES[114] =
   {head belt-and-suspenders at the CHAR-0 natural start, coda-boundary
   cut (extracted 54-char chain opening of p.451), count=1 in the
   pp.450-452 blob, leak-checks clean; Majma vol 10 pp.867-870 — refs
   pp.868-869 surfaced 1/2/4 + 2/3/4/5 (max 5 = the FULL count), p.870 =
   prose discussion tail, the print's BACK-MATTER (duplicated TOC 'الجزء
   العاشر 427 (62) سورة الجمعة…', 9,468 chars each) starts p.871 -> span
   exclusive of it, NO cut (the structural back-matter boundary replaces
   the next-head bound), leak-checks clean; Mizan vol 20 pp.395-398 —
   HEAD_CUT[114] = '( سورة الناس' byte-identical to END_CUT[113] one line
   two roles, refs 396: (114,1), 397: (114,4)/(114,5), p.398 carries the
   closing waswas-hadith (the 114:4 theme — part of the pericope) and ends
   with the COLOPHON 'تم الكتاب والحمد لله واتفق الفراغ من تأليفه في ليلة
   القدر المباركة الثالثة والعشرين من ليالي شهر رمضان من شهور سنة اثنتين
   وتسعين وثلاثمائة بعد الألف من الهجرة' (the author's completion note,
   23 Ramadan 392 AH) -> END_CUT[114] at the extracted colophon formula
   MID-p.398 @663, NO NEXT_OPENER[114] (no surah 115 — the documented
   NO-19-entry precedent), both needles count=1. Consolidated pre-fetch
   gate ALL PASS (prefetch_gate_s114.py — 32 checks) BEFORE any fetch;
   print counts agree everywhere — NO quirk gate needed. Chain: Sunni fill
   18 fetches (6x3, ZERO new 404s — all documented 404/empty keys are
   pre-114, retried live, honest) -> Sunni rebuild 4,349 -> 4,367 BEFORE
   the eshia fetches -> fetch 114 (Qummi 4 / Majma 5 / Mizan 4 anchored —
   Mizan via the TARGETED DRIVER fetch_mizan_s114_targeted.py, all four
   span pages 20:395-398 already cached, zero page drift on Mizan) -> cat2
   merged recovery RECOVERED BOTH 114:2 AND 114:3 (recover_qummi_merged_
   s114.py, windows bounded by anchored-ayah boundaries inside the p.450
   pericope, page-fallback variant NOT needed — the TWENTY-SECOND full-
   Qummi surah, ZERO honest gaps) -> GOTCHA handled: fetch re-segmented
   committed segments — reverted via git checkout raw/ with only the
   surah-114 report/plan entries re-merged from the captured
   s114_recovery_entry_*.json artifacts (recover_s114_eshia.py + all THREE
   eshia sources; the Qummi merge-back partially applied before the same
   cosmetic KeyError as s55 — the captured entries made the merge
   idempotent, expected 8-file modified set matched exactly) -> ingest
   chain (Qummi 1,335 -> 1,341 [4 anchored + 2 recovered = 6/6], Majma
   1,078 -> 1,084 [5 anchored + 1 merged 114:6 = 6/6], Mizan 1,050 ->
   1,054 [4 anchored + 2 honest gaps 114:2/114:3 'no >=2-word run of the
   ayah printable in-span (honest gap)' — never guessed], Ayyashi 46, Kenz
   438 -> Imami 3,979) -> morphology 1,460 verse files -> coverage
   1,460/53 -> verify.py G1-G6 PASS (1,460 raw files) -> SFT 1,422 -> 1,428
   expansion (surah 114 = TRAIN split; resplit TRAIN_SURAHS +114 registered
   — no session-38-class gap), flats 1,428/32/364/32 -> QA battery
   re-baselined (1,460/1,428/53) ALL PASS + new surah-114 integrity block.
   KB 8,296 -> 8,346 (+34 units, deltas reconcile exactly). ALL 114 SURAH
   HEADS NOW PINNED ACROSS THE THREE PRINTS. DPO/probe deliberately
   untouched (documented policy). Plugin v0.43.0 -> v0.44.0 (s114 asserts,
   9/9) next.

   **Session 55 (2026-12-15) — Al-Falaq (113) joins the KB, 52 surahs / 1,454 verses / 8,296 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (5; all three
   print heads agree: Qummi BARE-marker'D '113 سُورَةُ الْفَلَقِ مَكِّيَّةٌ
   آيَاتُهَا خَمْسٌ 5' MID-p.449 char 1107 — the needle BYTE-IDENTICAL to
   OVERRIDES[112].cut one line two roles; Majma '(113) سورة الفلق مكية و
   آياتها خمس' TOP p.864 char 6; Mizan '( سورة الفلق مكية وهي خمس آيات )'
   char 109 of p.392 MID-PAGE), scaffold 5/5 fold-verified zero mismatches,
   metadata Al-Falaq/الفلق Meccan (api.quran.com), mushaf page 604. Spans
   probe-walked BEFORE fetch via the GENERIC probe scripts: Qummi (449,449)
   — the head-only keep-FROM mid-page override class (the session-32
   surah-90/110 form, NO hi extension, NO cut): the BARE-marker'D Falaq
   head sits MID-p.449 char 1107 with the Ikhlas tail preceding, and the
   Nas head PAREN-MARKER'D '(114) سُورَةُ النَّاسِ مَكِّيَّةٌ' with the
   BRACKETED '[مَدَنِيَّةٌ]' apparatus (the revelation-place dispute
   documented IN THE PRINT, the surah-110 Nasr head sibling class; print
   count 6 = Tanzil surah-114, agrees) sits at CHAR 0 of p.450 PAGE-TOP ->
   hi=449 NO cut (TOC plan end 449 AGREES exactly); head needle count=1 in
   the p.449 blob, leak-checks clean; Majma vol 10 pp.864-866 (head TOP
   p.864, refs surfaced 1/2 — the small Falaq pericope, Nas head opens
   p.867 — no cut, leak-check clean); Mizan vol 20 pp.392-395 (HEAD_CUT[113]
   = '( سورة الفلق' byte-identical to END_CUT[112] one line two roles,
   END_CUT[113] = '( سورة الناس' MID-PAGE p.395 char 712 — the Mizan print
   titles surah-114 الناس مكية وهي ست آيات, print count 6 = Tanzil,
   NEXT_OPENER (114,1), AYAH_COUNTS[113] = 5, both needles count=1).
   Consolidated pre-fetch gate ALL PASS (prefetch_gate_s113.py — 34 checks;
   two gate checks initially used TYPED Arabic for the Nas head
   apparatus/printer count and were re-grounded to the EXTRACTED needle +
   structural ASCII checks — the extract-never-type discipline applies to
   the gates too) BEFORE any fetch; print counts agree everywhere this
   session — NO quirk gate needed. Chain: Sunni fill 15 fetches (5x3, ZERO
   new 404s — all documented 404/empty keys are pre-113, retried live,
   honest) -> Sunni rebuild 4,334 -> 4,349 BEFORE the eshia fetches -> fetch
   113 (Qummi 2 / Majma 2 / Mizan 5 anchored — Mizan via the TARGETED
   DRIVER fetch_mizan_s113_targeted.py, all four span pages 20:392-395
   already cached, zero page drift on Mizan; Qummi/Majma full fetches) ->
   cat2 merged recovery RECOVERED 113:2 (recover_qummi_merged_s113.py,
   window bounded by anchored-ayah boundaries inside the p.449 pericope;
   113:4/113:5 NOT in any cached pericope — the edition's own TOC pericope
   map has no cached entry for them, left honestly uncovered, never
   guessed) -> GOTCHA handled: fetch re-segmented committed segments —
   reverted via git checkout raw/ with only the surah-113 report/plan
   entries re-merged from the captured s113_recovery_entry_*.json artifacts
   (recover_s113_eshia.py + all THREE eshia sources; the Qummi merge-back
   partially applied before a cosmetic KeyError in the script — the
   captured entries made the merge idempotent, expected 8-file modified set
   matched exactly) -> ingest chain (Qummi 1,332 -> 1,335 [2 anchored + 1
   recovered + 2 honest gaps], Majma 1,073 -> 1,078 [2 anchored + 3 merged],
   Mizan 1,045 -> 1,050 [5/5 ALL anchored], Ayyashi 46, Kenz 438 -> Imami
   3,947) -> morphology 1,454 verse files -> coverage 1,454/52 -> verify.py
   G1-G6 PASS (1,454 raw files) -> SFT 1,417 -> 1,422 expansion (surah 113
   = TRAIN split; resplit TRAIN_SURAHS +113 registered — no session-38-class
   gap), flats 1,422/32/364/32 -> QA battery re-baselined (1,454/1,422/52)
   ALL PASS + new surah-113 integrity block. KB 8,268 -> 8,296 (+28 units,
   deltas reconcile exactly). DPO/probe deliberately untouched (documented
   policy). Plugin v0.42.0 -> v0.43.0 (s113 asserts, 9/9) next.

   **Session 54 (2026-12-15) — Al-Ikhlas (112) joins the KB, 51 surahs / 1,449 verses / 8,268 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (4; all three
   print heads agree: Qummi PAREN-MARKER'D '(112) سُورَةُ الْإِخْلَاصِ
   مَكِّيَّةُ آيَاتُهَا خَمْسٌ 5' MID-p.448 char 777 — the print apparatus
   counts Ikhlas as 5 ayat, the classic basmala-counted Ikhlas quirk,
   DOCUMENTED and carried as print_count_quirk_S while the ayah count still
   derives from Tanzil FIRST; Majma '(112) سورة الإخلاص مكية و آياتها أربع'
   TOP p.854 char 6 — أربع 4 AGREES; Mizan '( سورة الإخلاص مكية وهي أربع
   آيات )' char 172 of p.387 MID-PAGE — أربع 4 AGREES), scaffold 4/4
   fold-verified zero mismatches, metadata Al-Ikhlas/الإخلاص Meccan
   (api.quran.com), mushaf page 604. Spans probe-walked BEFORE fetch via
   the GENERIC probe scripts: Qummi (448,449) — the head keep-FROM
   mid-page override class (the session-32 surah-90 form): the PAREN-
   MARKER'D Ikhlas head sits MID-p.448 char 777 with the Lahab tail
   preceding (the needle BYTE-IDENTICAL to OVERRIDES[111].cut one line two
   roles, asserted by the probe and post-wire) and the BARE-marker'd Falaq
   head '113 سُورَةُ الْفَلَقِ مَكِّيَّةٌ' (print count 5 = Tanzil surah-113)
   sits MID-p.449 char 1107 -> hi=449 + cut keep-TO (TOC plan end 448
   under-counts — the s91 spill class, documented); head + cut needles
   count=1 in the pp.448-449 blob, leak-checks clean; Majma vol 10
   pp.854-863 (head TOP p.854, refs surfaced 1/2/4, Falaq head opens
   p.864 — no cut, leak-check clean); Mizan vol 20 pp.387-392 (HEAD_CUT[112]
   = '( سورة الإخلاص' byte-identical to END_CUT[111] one line two roles,
   END_CUT[112] = '( سورة الفلق' MID-PAGE p.392 char 109, NEXT_OPENER
   (113,1), AYAH_COUNTS[112] = 4, both needles count=1). Consolidated
   pre-fetch gate ALL PASS (prefetch_gate_s112.py — 37 checks) BEFORE any
   fetch; probe_qummi_generic.py EXTENDED with the ALLOW_PRINT_COUNT_QUIRK_S
   documented-quirk gate (the quirk is on S itself this session — session-53
   carried the same Ikhlas quirk from the N side). Chain: Sunni fill 12
   fetches (4x3, ZERO new 404s — all documented 404/empty keys are pre-112,
   retried live, honest) -> Sunni rebuild 4,322 -> 4,334 BEFORE the eshia
   fetches (Mizan fetcher self-seeds per-verse targets from the Sunni text/
   substrates) -> fetch 112 (Qummi 2 / Majma 3 / Mizan 3 anchored, Mizan
   cuts fired) -> cat2 merged recovery RECOVERED BOTH 112:1 AND 112:2
   (recover_qummi_merged_s112.py, windows bounded by anchored-ayah
   boundaries inside the pp.448-449 pericopes, page-fallback variant NOT
   needed — the TWENTY-FIRST full-Qummi surah, ZERO honest gaps) -> GOTCHA
   handled: fetch re-segmented committed segments (documented
   pages-served-differently drift) — reverted via git checkout raw/ with
   only the surah-112 report/plan entries re-merged from the captured
   s112_recovery_entry_*.json artifacts (recover_s112_eshia.py + all THREE
   eshia sources; the Mizan surah-112 report entry was produced by the
   targeted driver fetch_mizan_s112_targeted.py — all six span pages were
   already cached from session-53, zero page drift on Mizan; expected
   8-file modified set matched exactly) -> ingest chain (Qummi 1,328 ->
   1,332 [2 anchored + 2 recovered], Majma 1,069 -> 1,073 [3 anchored + 1
   merged 112:3], Mizan 1,041 -> 1,045 [3 anchored + 1 merged 112:4],
   Ayyashi 46, Kenz 438 -> Imami 3,934; all FIVE Imami works re-ingested
   after the Sunni rebuild wipes the store — the documented chain order) ->
   morphology 1,449 verse files -> coverage 1,449/51 -> verify.py G1-G6
   PASS (1,449 raw files) -> SFT 1,413 -> 1,417 expansion (surah 112 =
   TRAIN split; resplit TRAIN_SURAHS +112 registered — no session-38-class
   gap), flats 1,417/32/364/32 -> QA battery re-baselined (1,449/1,417/51)
   ALL PASS + new surah-112 integrity block. KB 8,244 -> 8,268 (+24 units,
   deltas reconcile exactly). DPO/probe deliberately untouched (documented
   policy). Plugin v0.41.0 -> v0.42.0 (s112 asserts, 9/9) next.

   **Session 53 (2026-12-15) — Al-Masad (111) joins the KB, 50 surahs / 1,445 verses / 8,244 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (5; all three
   print heads agree: Qummi PAREN-MARKER'D '(111) سُورَةُ اللَّهَبِ
   مَكِّيَّةٌ آيَاتُهَا خَمْسٌ (5)' at CHAR 0 of p.448 PAGE-TOP; Majma
   '(111) سورة المسد مكية و آياتها خمس' TOP p.850 char 6; Mizan
   '( سورة تبت مكية وهي خمس آيات )' char 1283 of p.383 MID-PAGE),
   scaffold 5/5 fold-verified zero mismatches, metadata Al-Masad/المسد
   Meccan (api.quran.com), mushaf page 603. UPSTREAM NAMING QUIRK
   documented: the three prints title this surah differently (Qummi
   اللَّهَب / Majma المسد / Mizan تبت) — all extracted byte-exactly. NEW
   PRINT-COUNT QUIRK documented: the Qummi print apparatus counts surah-112
   Al-Ikhlas as 'آيَاتُهَا خَمْسٌ 5' (5 ayat) vs the Tanzil substrate 4 —
   the classic basmala-counted Ikhlas apparatus; the probe gate records it
   (ALLOW_PRINT_COUNT_QUIRK_N=112:5, print_count_quirk_N in the needle
   JSON) and the ayah count still derives from Tanzil FIRST (never the
   print); Majma and Mizan both count Ikhlas 4 — agreeing with the
   substrate. Spans probe-walked BEFORE fetch via the GENERIC probe
   scripts: Qummi (448,448) COMPOSITE head+hi+cut (Lahab head char-0
   natural start, head key belt-and-suspenders; Ikhlas head MID-p.448
   char 777 -> hi=448 + cut keep-TO; TOC plan end 447 under-counts — the
   s91 spill class, documented; both needles count=1 in the p.448 blob,
   leak-checks clean); Majma vol 10 pp.850-853 (المسد head TOP p.850, refs
   surfaced 3/4/5, Ikhlas head opens p.854 — no cut, leak-check clean);
   Mizan vol 20 pp.383-387 (HEAD_CUT[111] = '( سورة تبت' — byte-identical
   to END_CUT[110] one line two roles; END_CUT[111] = '( سورة الإخلاص'
   MID-PAGE p.387 char 172, NEXT_OPENER (112,1), AYAH_COUNTS[111] = 5;
   both needles count=1). Consolidated pre-fetch gate ALL PASS
   (prefetch_gate_s111.py — 34 checks) BEFORE any fetch. Chain: Sunni fill
   15 fetches (5×3 — ZERO new upstream 404s) -> Sunni rebuild 4,307 ->
   4,322 BEFORE the eshia fetches -> fetch 111 (Qummi 4 / Majma 3 / Mizan 5
   anchored, Mizan cuts fired) -> cat2 merged recovery RECOVERED 111:5
   (recover_qummi_merged_s111.py) -> the documented fetch re-segmentation
   GOTCHA handled (drift reverted via git checkout raw/, the surah-111
   report/plan entries re-merged from the captured s111_recovery_entry_*.json
   artifacts — recover_s111_eshia.py + all THREE eshia sources, expected
   8-file modified set matched exactly) -> ingest chain (Qummi 1,323 ->
   1,328 [5/5 ZERO honest gaps — the TWENTIETH full-Qummi surah], Majma
   1,064 -> 1,069 [3 anchored + 2 merged = 5/5], Mizan 1,036 -> 1,041
   [5/5 ALL anchored], Ayyashi 46, Kenz 438 -> Imami 3,922) -> morphology
   1,445 verse files -> coverage 1,445/50 -> verify.py G1-G6 PASS (1,445
   raw files) -> SFT 1,408 -> 1,413 expansion (surah 111 = TRAIN split;
   resplit TRAIN_SURAHS +111 registered), flats 1,413/32/364/32 -> QA
   battery re-baselined (1,445/1,413/50) ALL PASS + new surah-111
   integrity block. KB 8,214 -> 8,244 (+30 units, deltas reconcile
   exactly). DPO/probe deliberately untouched (documented policy).
   Plugin v0.40.0 -> v0.41.0 (s111 asserts, 9/9) next.

   **Session 52 (2026-12-15) — An-Nasr (110) joins the KB, 49 surahs / 1,440 verses / 8,214 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (3; all three
   print heads agree: Qummi PAREN-MARKER'D '(110) سُورَةُ النَّصْرِ
   مَكِّيَّةٌ آيَاتُهَا ثَلَاثٌ (3)' MID-p.446 char 328 with the BRACKETED
   '[مَدَنِيَّةٌ]' apparatus — the session-51 pinned evidence re-verified
   by the probe, the needle BYTE-IDENTICAL to OVERRIDES[109].cut one line
   two roles; Majma '(110) سورة النصر مدنية و آياتها ثلاث' TOP p.843 char
   6; Mizan '( سورة النصر مدنية وهي ثلاث آيات )' CHAR 0 of p.376
   PAGE-TOP), scaffold 3/3 fold-verified zero mismatches, metadata
   An-Nasr/النصر Medinan (api.quran.com — agrees with Majma/Mizan's
   مدنية; the Qummi apparatus brackets the dispute مَكِّيَّةٌ
   [مَدَنِيَّةٌ], all documented), mushaf page 603. Spans probe-walked
   BEFORE fetch via the GENERIC probe scripts (probe_qummi_generic.py /
   probe_majma_generic.py / probe_mizan_generic.py): Qummi (446,447) — the
   head-only override class (the session-32 surah-90/92/107 class): the
   PAREN-MARKER'D Nasr head sits MID-p.446 char 328 so the span STARTS
   there (keep-FROM-needle) with the 109 tail preceding, and the
   ALSO-paren-marker'd Lahab head '(111) سُورَةُ اللَّهَبِ مَكِّيَّةٌ'
   (print count 5 = Tanzil surah-111; the Qummi print titles surah-111
   اللَّهَب while Majma titles it المسد and Mizan تبت — THREE different
   print titles for the same surah, all extracted byte-exactly,
   documented) sits PAGE-TOP p.448 char 0 -> hi=447, NO cut (TOC plan end
   447 agrees exactly); head needle count=1 in the pp.446-447 blob,
   leak-checks clean; Majma vol 10 pp.843-849 (head TOP p.843, refs
   surfaced 3, المسد head opens p.850 — no cut, leak-check clean); Mizan
   vol 20 pp.376-383 (HEAD_CUT[110] = '( سورة النصر' — the Nasr head sits
   at CHAR 0 of p.376 with the 109 tail ending exactly there,
   byte-identical to END_CUT[109] one line two roles — the span STARTS at
   the page top; END_CUT[110] = '( سورة تبت' MID-PAGE on p.383 char 1283
   print count 5 = Tanzil surah-111 (extracted, never typed; the print
   titles surah-111 تبت — the THIRD print title variant, documented),
   NEXT_OPENER (111,1), AYAH_COUNTS[110] = 3; both needles count=1 in the
   pp.376-383 blob); consolidated pre-fetch gate ALL PASS
   (prefetch_gate_s110.py) BEFORE any fetch. Chain: Sunni fill 9 fetches
   (3×3 — ZERO new upstream 404s) -> Sunni rebuild 4,298 -> 4,307 BEFORE
   the eshia fetches -> Qummi 2 anchored (110:1/110:2 'ns' fold-tolerant) +
   1 honest gap 110:3 (the cat2 merged recovery ran with an EMPTY window —
   recover_qummi_merged_s110.py recovered 0, the verse stays a documented
   honest gap, never guessed) -> 1,323; Majma 1 anchored + 2 merged
   110:1/110:2 'short/unmatchable ayah' detection limit = 3/3 (zero honest
   gaps) -> 1,064; Mizan 3/3 ALL anchored (zero merged, zero honest gaps)
   -> 1,036; Ayyashi/Kenz 0 = honest work-scope. The documented
   fetch-re-segmentation GOTCHA hit and was handled (drift reverted via
   git checkout raw/, the surah-110 report/plan entries re-merged from the
   captured s110_recovery_entry_*.json artifacts recover_s110_eshia.py;
   the expected 8-file modified set matched exactly). KB 8,197 -> 8,214
   (Sunni 4,307 / Imami 3,907; +17 units, deltas reconcile exactly).
   verify.py G1–G6 PASS (1,440 raw files); QA battery re-baselined
   (1,440/1,408/49) ALL PASS with a new surah-110 integrity block. SFT
   train 1,405 -> 1,408 (+3, surah 110 = TRAIN split; resplit
   TRAIN_SURAHS +110 registered), flats 1,408/32/364/32. DPO/probe
   deliberately untouched (documented policy). Plugin v0.39.0 → v0.40.0
   (s110 asserts, 9/9) next.

   **Session 51 (2026-12-15) — Al-Kafirun (109) joins the KB, 48 surahs / 1,437 verses / 8,197 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (6; all three
   print heads agree: Qummi PAREN-MARKER'D '(109) سُورَةُ الْكَافِرُونَ
   مَكِّيَّةٌ آيَاتُهَا سِتٌّ (6)' MID-p.445 char 752 — the session-50
   pinned evidence re-verified by the probe, the needle BYTE-IDENTICAL to
   OVERRIDES[108].cut one line two roles; Majma '(109) سورة الكافرون مكية و
   آياتها ست' TOP p.839 char 6; Mizan '( سورة الكافرون مكية وهي ست آيات )'
   char 648 of p.373 MID-PAGE), scaffold 6/6 fold-verified zero mismatches,
   metadata Al-Kafirun/الكافرون Meccan (api.quran.com), mushaf page 603.
   Spans probe-walked BEFORE fetch via the GENERIC probe scripts
   (probe_qummi_generic.py / probe_majma_generic.py / probe_mizan_generic.py):
   Qummi (445,446) — the COMPOSITE head+hi+cut override class: the
   PAREN-MARKER'D Kafirun head sits MID-p.445 char 752 so the span STARTS
   there (keep-FROM-needle) with the 108 tail preceding, and the
   ALSO-paren-marker'd Nasr head '(110) سُورَةُ النَّصْرِ مَكِّيَّةٌ'
   (print count 3 = Tanzil surah-110; the print apparatus carries a
   BRACKETED '[مَدَنِيَّةٌ]' right after مَكِّيَّةٌ — the
   revelation-place dispute documented IN THE PRINT ITSELF, ayah count
   still agrees) sits MID-p.446 char 328 -> hi=446 + cut keep-TO (TOC plan
   end 445 under-counts — the s91 spill class); head + cut needles count=1
   in the pp.445-446 blob, leak-checks clean; Majma vol 10 pp.839-842 (head
   TOP p.839, refs surfaced 1/2, Nasr head opens p.843 — no cut, leak-check
   clean); Mizan vol 20 pp.373-376 (HEAD_CUT[109] = '( سورة الكافرون' — the
   Kafirun head sits MID-p.373 char 648 with the 108 tail preceding,
   byte-identical to END_CUT[108] one line two roles; END_CUT[109] = '(
   سورة النصر' at CHAR 0 of p.376 PAGE-TOP print count 3 = Tanzil surah-110
   (extracted, never typed; the print titles Nasr مدنية here — per-print
   apparatus difference vs Qummi's makkiyya+[مَدَنِيَّةٌ] bracket form,
   documented), NEXT_OPENER (110,1), AYAH_COUNTS[109] = 6; both needles
   count=1 in the pp.373-376 blob); consolidated pre-fetch gate ALL PASS
   (prefetch_gate_s109.py) BEFORE any fetch. Chain: Sunni fill 18 fetches
   (6×3 — ZERO new upstream 404s) -> Sunni rebuild 4,280 -> 4,298 BEFORE
   the eshia fetches -> Qummi 6/6 ALL anchored on FIRST fetch (109:1-109:6
   'ns' fold-tolerant) = the NINETEENTH full-Qummi surah after
   83/84/86/90/93/94/95/96/97/98/99/100/102/104/105/106/107/108, ZERO
   recoveries needed -> 1,321; Majma 2 anchored + 4 merged
   109:3/109:4/109:5/109:6 'short/unmatchable ayah' detection limit = 6/6
   (zero honest gaps) -> 1,061; Mizan 6/6 ALL anchored (zero merged, zero
   honest gaps) -> 1,033; Ayyashi/Kenz 0 = honest work-scope. The
   documented fetch-re-segmentation GOTCHA hit and was handled (drift
   reverted via git checkout raw/, the surah-109 report/plan entries
   re-merged from the captured s109_recovery_entry_*.json artifacts
   recover_s109_eshia.py; the expected 8-file modified set matched
   exactly). KB 8,161 -> 8,197 (Sunni 4,298 / Imami 3,899; +36 units,
   deltas reconcile exactly). verify.py G1–G6 PASS (1,437 raw files); QA
   battery re-baselined (1,437/1,405/48) ALL PASS with a new surah-109
   integrity block. SFT train 1,399 -> 1,405 (+6, surah 109 = TRAIN split;
   resplit TRAIN_SURAHS +109 registered), flats 1,405/32/364/32. DPO/probe
   deliberately untouched (documented policy). Plugin v0.38.0 → v0.39.0
   (s109 asserts, 9/9) next.

   **Session 50 (2026-12-15) — Al-Kawthar (108) joins the KB, 47 surahs / 1,431 verses / 8,161 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (3; all three
   print heads agree: Qummi PAREN-MARKER'D '(108) سُورَةُ الْكَوْثَرِ
   مَكِّيَّةٌ آيَاتُهَا ثَلَاثٌ (3)' at CHAR 0 of p.445 PAGE-TOP — the
   session-49 pinned evidence re-verified by the live probe walk; Majma
   '(108) سورة الكوثر مكية و آياتها ثلاث' TOP p.835 char 6; Mizan
   '( سورة الكوثر مكية وهي ثلاث آيات )' char 1457 of p.369 MID-PAGE),
   scaffold 3/3 fold-verified zero mismatches, metadata Al-Kawthar/الكوثر
   Meccan (api.quran.com), mushaf page 602. Spans probe-walked BEFORE fetch
   via a FRESH pre-fetch gate (prefetch_gate_s108.py — rewritten this
   session, 34/34 PASS, every needle re-derived from the served pages —
   extracted, never typed): Qummi (445,445) COMPOSITE head+hi+cut override
   (the Kauthar head at CHAR 0 = a NATURAL start, head key wired
   belt-and-suspenders; the Kafirun head '(109) سُورَةُ الْكَافِرُونَ
   مَكِّيَّةٌ' MID-p.445 char 752 -> hi=445 + cut keep-TO, TOC plan end 444
   under-counts — the s91 spill class; both needles count=1 in the p.445
   blob, leak-checks clean); Majma vol 10 pp.835-838 (head TOP p.835, refs
   surfaced 1/3, Kafirun head opens p.839 — no cut, leak-check clean); Mizan
   vol 20 pp.369-373 (HEAD_CUT[108] = '( سورة الكوثر' — the Kawthar head
   sits MID-p.369 char 1457 with the 107 tail preceding, byte-identical to
   END_CUT[107] one line two roles; END_CUT[108] = '( سورة الكافرون'
   MID-PAGE on p.373 char 648 print count 6 = Tanzil surah-109 — extracted,
   never typed; NEXT_OPENER (109,1), AYAH_COUNTS[108] = 3; both needles
   count=1). Chain: Sunni fill 9 fetches (3×3 — ZERO new upstream 404s) ->
   Sunni rebuild 4,271 -> 4,280 BEFORE the eshia fetches -> fetch 108 (Qummi
   2 / Majma 2 / Mizan 3 anchored, Mizan cuts fired) -> cat2 merged recovery
   RECOVERED 108:3 (recover_qummi_merged_s108.py) -> the documented fetch
   re-segmentation GOTCHA handled (drift reverted via git checkout raw/, the
   surah-108 report/plan entries re-merged from the captured
   s108_recovery_entry_*.json artifacts — recover_s108_eshia.py + all THREE
   eshia sources, expected 8-file modified set matched exactly) -> ingest
   chain (Qummi 1,312 -> 1,315 [3/3 ZERO honest gaps — the EIGHTEENTH
   full-Qummi surah], Majma 1,052 -> 1,055 [2 anchored + 1 merged = 3/3],
   Mizan 1,024 -> 1,027 [3/3 ALL anchored], Ayyashi 46, Kenz 438 -> Imami
   3,881) -> morphology 1,431 verse files -> coverage 1,431/47 -> verify.py
   G1-G6 PASS (1,431 raw files) -> SFT 1,396 -> 1,399 expansion (surah 108 =
   TRAIN split; resplit TRAIN_SURAHS +108 registered), flats 1,399/32/364/32
   -> QA battery re-baselined (1,431/1,399/47) ALL PASS + new surah-108
   integrity block. KB 8,143 -> 8,161 (+18 units, deltas reconcile exactly).
   DPO/probe deliberately untouched (documented policy). Plugin v0.37.0 ->
   v0.38.0 (s108 asserts, 9/9) next.

   **Session 49 (2026-12-15) — Al-Ma'un (107) joins the KB, 46 surahs / 1,428 verses / 8,143 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (7; all three print
   heads agree: Qummi PAREN-MARKER'D '(107) سُورَةُ الْمَاعُونِ مَكِّيَّةٌ
   آيَاتُهَا سَبْعٌ (7)' MID-p.444 char 1095 — the session-48 pinned evidence
   re-verified live by the probe walk, the needle BYTE-IDENTICAL to
   OVERRIDES[106].cut one line two roles; Majma '(107) سورة الماعون مكية و
   آياتها سبع' TOP p.832 char 6; Mizan '( سورة الماعون مدنية أو مكية وهي سبع
   آيات )' char 785 of p.367 MID-PAGE — the Mizan print's revelation-place
   variant documented, ayah count agrees). Scaffold 7/7 fold-verified zero
   mismatches, metadata Al-Ma'un/الماعون Meccan, mushaf page 602. Spans
   probe-walked BEFORE fetch (live served-text re-verification 2026-12-15;
   every needle re-derived from the served pages — extracted, never typed):
   Qummi (444,444) HEAD-ONLY override (keep-FROM the Ma'un head; the Kawthar
   head PAGE-TOP p.445 char 0 -> hi=444 NO cut, TOC plan agrees exactly); Majma
   vol 10 pp.832-834 (Kawthar head opens p.835 — no cut); Mizan vol 20
   pp.367-369 with HEAD_CUT[107] + END_CUT[107] = '( سورة الكوثر' MID-p.369
   char 1457, NEXT_OPENER (108,1) belt-and-suspenders. Consolidated pre-fetch
   gate ALL PASS (prefetch_gate_s107.py — rewritten fresh this session) BEFORE
   any fetch. Chain: Sunni fill 21 fetches -> Sunni rebuild 4,250 -> 4,271
   (ZERO new 404s) BEFORE the eshia fetches -> fetch 107 (Qummi 5 / Majma 4 /
   Mizan 5 anchored, Mizan cuts fired) -> cat2 merged recovery RECOVERED
   107:4/107:6 (recover_qummi_merged_s107.py) -> the documented fetch
   re-segmentation GOTCHA handled (drift reverted via git checkout raw/, only
   the surah-107 report/plan entries re-merged from the captured
   s107_recovery_entry_*.json artifacts — recover_s107_eshia.py + all THREE
   eshia sources, expected 8-file modified set matched exactly) -> ingest
   chain (Qummi 1,305 -> 1,312 [7/7 ZERO honest gaps — the SEVENTEENTH
   full-Qummi surah], Majma 1,045 -> 1,052 [4 anchored + 3 merged = 7/7], Mizan
   1,018 -> 1,024 [5 anchored + 1 merged 107:4 + honest gap 107:6 "no >=2-word
   printable run of the ayah in-span" — never guessed], Ayyashi 46, Kenz 438 ->
   Imami 3,872) -> morphology 1,428 verse files -> coverage 1,428/46 -> verify.py
   G1-G6 PASS (1,428 raw files) -> SFT 1,389 -> 1,396 expansion (surah 107 =
   TRAIN split; resplit TRAIN_SURAHS +107 registered), flats 1,396/32/364/32 ->
   QA battery re-baselined (1,428/1,396/46) ALL PASS + new surah-107 integrity
   block (the battery's phantom sessions 50-52 — parallel-sandbox work that
   never landed on any remote — REMOVED, baselines returned to the canonical
   walk). KB 8,102 -> 8,143 (+41 units, deltas reconcile exactly: +21 Sunni +
   7 Qummi + 7 Majma + 6 Mizan). DPO/probe deliberately untouched (documented
   policy). Plugin v0.36.0 -> v0.37.0 (s107 asserts, 9/9) next.

   **Session 48 (2026-12-14) — Quraysh (106) joins the KB, 45 surahs / 1,421 verses / 8,102 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (4; all three
   print heads agree: Qummi PAREN-MARKER'D '(106) سُورَةُ قُرَيْشٍ مَكِّيَّةٌ
   آيَاتُهَا أَرْبَعٌ (4)' MID-p.444 char 129 — the session-47 pinned
   evidence re-verified by the probe, the needle BYTE-IDENTICAL to
   OVERRIDES[105].cut one line two roles; Majma '(106) سورة قريش مكية و
   آياتها أربع' TOP p.827 char 6; Mizan '( سورة قريش مكية وهي أربع آيات )'
   char 107 of p.364 MID-PAGE), scaffold 4/4 fold-verified zero mismatches,
   metadata Quraysh/قريش Meccan, mushaf page 602. Spans probe-walked BEFORE
   fetch via the GENERIC probe scripts: Qummi (444,444) — the COMPOSITE
   head+hi+cut override class: the PAREN-MARKER'D Quraysh head sits MID-p.444
   char 129 so the span STARTS there (keep-FROM-needle) with the 105 tail
   preceding, and the ALSO-paren-marker'd Ma'un head '(107) سُورَةُ الْمَاعُونِ
   مَكِّيَّةٌ' (print count 7 = Tanzil surah-107) sits MID-p.444 char 1095 ->
   hi=444 + cut keep-TO (the s91 spill class; TOC plan end 443 under-counts);
   head + cut needles count=1 in the p.444 blob, leak-checks clean; Majma vol
   10 pp.827-831 (head TOP p.827, refs max surfaced 4 — the full count, Ma'un
   head opens p.832 — no cut, leak-check clean; the p.828 105:5 xref — the
   ilaf discourse citing the Fil year — is INSIDE this span, faithfully part
   of the 106 commentary); Mizan vol 20 pp.364-367 (HEAD_CUT[106] = '(
   سورة قريش' — the Quraysh head sits MID-p.364 char 107 with the 105 tail
   preceding, byte-identical to END_CUT[105] one line two roles; END_CUT[106]
   = '( سورة الماعون' char 785 of p.367 MID-PAGE print count 7 = Tanzil
   surah-107 (extracted, never typed), NEXT_OPENER (107,1), AYAH_COUNTS[106]
   = 4; both needles count=1 in the pp.364-367 blob); consolidated pre-fetch
   gate ALL PASS (prefetch_gate_s106.py) BEFORE any fetch. Chain: Sunni fill
   12 fetches (4×3 — ZERO new upstream 404s) -> Sunni rebuild 4,238 -> 4,250
   BEFORE the eshia fetches -> Qummi 2 anchored (106:3/106:4 'ns'
   fold-tolerant) + TWO cat2 merged recoveries of 106:1/106:2
   (recover_qummi_merged_s106.py, windows bounded by anchored-ayah boundaries
   inside the single-page pericope, page-fallback variant NOT needed) = 4/4
   ZERO honest gaps (the SIXTEENTH full-Qummi surah after
   83/84/86/90/93/94/95/96/97/98/99/100/102/104/105) -> 1,305; Majma 3
   anchored + 1 merged 106:2 'short/unmatchable ayah' detection limit = 4/4
   (zero honest gaps) -> 1,045; Mizan 4/4 ALL anchored (zero merged, zero
   honest gaps) -> 1,018; Ayyashi/Kenz 0 = honest work-scope. The documented
   fetch-re-segmentation GOTCHA hit and was handled (drift reverted via git
   checkout raw/, the surah-106 report/plan entries re-merged from the
   captured s106_recovery_entry_*.json artifacts recover_s106_eshia.py; the
   expected 8-file modified set matched exactly). KB 8,078 -> 8,102 (Sunni
   4,250 / Imami 3,852; +24 units, deltas reconcile exactly). verify.py G1–G6
   PASS (1,421 raw files); QA battery re-baselined (1,421/1,389/45) ALL PASS
   with a new surah-106 integrity block. SFT train 1,385 -> 1,389 (+4, surah
   106 = TRAIN split; resplit TRAIN_SURAHS +106 registered), flats
   1,389/32/364/32. DPO/probe deliberately untouched (documented policy).
   Plugin v0.35.0 → v0.36.0 (s106 asserts, 9/9) next.

   **Session 47 (2026-12-14) — Al-Fil (105) joins the KB, 44 surahs / 1,417 verses / 8,078 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (5; all three print
   heads agree: Qummi PAREN-MARKER'D '(105) سُورَةُ الْفِيلِ مَكِّيَّةٌ
   آيَاتُهَا خَمْسٌ (5)' MID-p.442 char 208 — the session-46 pinned evidence
   re-verified by the probe, the needle BYTE-IDENTICAL to OVERRIDES[104].cut
   one line two roles; Majma '(105) سورة الفيل مكية و آياتها خمس' TOP p.820
   char 6; Mizan '( سورة الفيل مكية وهي خمس آيات )' char 386 of p.361
   MID-PAGE), scaffold 5/5 fold-verified zero mismatches, metadata
   Al-Fil/الفيل Meccan, mushaf page 601. Spans probe-walked BEFORE fetch (via
   the NEW GENERIC probe scripts probe_qummi_generic.py / probe_majma_generic.py
   / probe_mizan_generic.py — parameterized walkers that emit the same
   needle-JSON evidence with generic keys, the session-47 tooling upgrade):
   Qummi (442,444) — the COMPOSITE head+hi+cut override class: the
   PAREN-MARKER'D Fil head sits MID-p.442 char 208 so the span STARTS there
   (keep-FROM-needle) with the 104 tail preceding, and the ALSO-paren-marker'd
   Quraysh head '(106) سُورَةُ قُرَيْشٍ مَكِّيَّةٌ' (print count 4 = Tanzil
   surah-106) sits MID-p.444 char 129 -> hi=444 + cut keep-TO (the s91 spill
   class; TOC plan end 443 under-counts); head + cut needles count=1 in the
   pp.442-444 blob, leak-checks clean; Majma vol 10 pp.820-826 (head TOP
   p.820, refs max surfaced 5 — the full count, Quraysh head opens p.827 — no
   cut; the p.828 105:5 ref is a CROSS-REFERENCE inside Quraysh's own
   pericope (the ilaf discourse cites the Fil year — the page also carries
   106:1 refs), documented as xref_pages_beyond_span, NOT a leak — the FIRST
   xref-classified leak-check of the project); Mizan vol 20 pp.361-364
   (HEAD_CUT[105] = '( سورة الفيل' — the Fil head sits MID-p.361 char 386
   with the 104 tail preceding, byte-identical to END_CUT[104] one line two
   roles; END_CUT[105] = '( سورة قريش' MID-PAGE on p.364 print count 4 =
   Tanzil surah-106 (extracted, never typed), NEXT_OPENER (106,1),
   AYAH_COUNTS[105] = 5; both needles count=1 in the pp.361-364 blob);
   consolidated pre-fetch gate 27/27 PASS (prefetch_gate_s105.py) BEFORE any
   fetch. Chain: Sunni fill 15 fetches (5×3 — ZERO new upstream 404s) ->
   Sunni rebuild 4,223 -> 4,238 BEFORE the eshia fetches -> Qummi 4 anchored
   (105:1/105:3/105:4/105:5 'ns' fold-tolerant) + ONE cat2 merged recovery of
   105:2 (recover_qummi_merged_s105.py, window bounded by anchored-ayah
   boundaries inside the single-page pericope, page-fallback variant NOT
   needed) = 5/5 ZERO honest gaps (the FIFTEENTH full-Qummi surah after
   83/84/86/90/93/94/95/96/97/98/99/100/102/104) -> 1,301; Majma 3 anchored +
   2 merged 105:2/105:3 'short/unmatchable ayah' detection limit = 5/5 (zero
   honest gaps) -> 1,041; Mizan 5/5 ALL anchored (zero merged, zero honest
   gaps) -> 1,014; Ayyashi/Kenz 0 = honest work-scope. The documented
   fetch-re-segmentation GOTCHA hit and was handled (drift reverted via git
   checkout raw/, the surah-105 report/plan entries re-merged from the
   captured s105_recovery_entry_*.json artifacts recover_s105_eshia.py; the
   expected 8-file modified set matched exactly). KB 8,048 -> 8,078 (Sunni
   4,238 / Imami 3,840; +30 units, deltas reconcile exactly). verify.py G1–G6
   PASS (1,417 raw files); QA battery re-baselined (1,417/1,385/44) ALL PASS
   with a new surah-105 integrity block. SFT train 1,380 -> 1,385 (+5, surah
   105 = TRAIN split; resplit TRAIN_SURAHS +105 registered), flats
   1,385/32/364/32. DPO/probe deliberately untouched (documented policy).
   Plugin v0.34.0 → v0.35.0 (s105 asserts, 9/9) next.

   **Session 46 (2026-12-14) — Al-Humazah (104) joins the KB, 43 surahs / 1,412 verses / 8,048 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (9; all three print
   heads agree: Qummi PAREN-MARKER'D '(104) سُورَةُ الْهُمَزَةِ مَكِّيَّةٌ
   آيَاتُهَا تِسْعٌ (9)' MID-p.441 char 982 — the session-45 pinned evidence
   re-verified by the probe, the needle BYTE-IDENTICAL to OVERRIDES[103].cut
   one line two roles; Majma '(104) سورة الهمزة مكية و آياتها تسع' TOP p.816
   char 6; Mizan '( سورة الهمزة مكية وهي تسع آيات )' char 493 of p.358
   MID-PAGE), scaffold 9/9 fold-verified zero mismatches, metadata
   Al-Humazah/الهمزة Meccan, mushaf page 601. Spans probe-walked BEFORE fetch:
   Qummi (441,442) — the COMPOSITE head+hi+cut override class: the
   PAREN-MARKER'D Humazah head sits MID-p.441 char 982 so the span STARTS
   there (keep-FROM-needle, the session-32 surah-90 class) with the 103 tail
   preceding, and the ALSO-paren-marker'd Fil head '(105) سُورَةُ الْفِيلِ
   مَكِّيَّةٌ' (print count 5 = Tanzil surah-105) sits MID-p.442 char 208 ->
   hi=442 + cut keep-TO (the s91 spill class; TOC plan end 441 under-counts);
   head + cut needles count=1 in the pp.441-442 blob, leak-checks clean
   (probe_s104_qummi_needles.py); Majma vol 10 pp.816-819 (head TOP p.816,
   refs max surfaced 9 — the full count, Fil head opens p.820 — no cut,
   leak-check clean; probe_s104_majma_span.py); Mizan vol 20 pp.358-361
   (HEAD_CUT[104] = '( سورة الهمزة' — the Humazah head sits MID-p.358 char
   493 with the 103 tail preceding, byte-identical to END_CUT[103] one line
   two roles; END_CUT[104] = '( سورة الفيل' char 386 of p.361 MID-PAGE print
   count 5 = Tanzil surah-105 (extracted, never typed), NEXT_OPENER (105,1),
   AYAH_COUNTS[104] = 9; both needles count=1 in the pp.358-361 blob;
   probe_s104_mizan_head.py); consolidated pre-fetch gate 31/31 PASS
   (prefetch_gate_s104.py) BEFORE any fetch. Chain: Sunni fill 27 fetches
   (9×3 — ZERO new upstream 404s) -> Sunni rebuild 4,196 -> 4,223 BEFORE the
   eshia fetches -> Qummi 6 anchored (104:2/104:3/104:4/104:6/104:7/104:8 'ns'
   fold-tolerant) + THREE cat2 merged recoveries of 104:1/104:5/104:9
   (recover_qummi_merged_s104.py, windows bounded by anchored-ayah boundaries
   inside the single-page pericope, page-fallback variant NOT needed) = 9/9
   ZERO honest gaps (the FOURTEENTH full-Qummi surah after
   83/84/86/90/93/94/95/96/97/98/99/100/102) -> 1,296; Majma 7 anchored + 2
   merged 104:2/104:5 'short/unmatchable ayah' detection limit = 9/9 (zero
   honest gaps) -> 1,036; Mizan 9/9 ALL anchored (zero merged, zero honest
   gaps) -> 1,009; Ayyashi/Kenz 0 = honest work-scope. The documented
   fetch-re-segmentation GOTCHA hit and was handled (drift reverted via git
   checkout raw/, the surah-104 report/plan entries re-merged from the
   captured s104_recovery_entry_*.json artifacts recover_s104_eshia.py; the
   expected 8-file modified set matched exactly). KB 7,994 -> 8,048 (Sunni
   4,223 / Imami 3,825; +54 units, deltas reconcile exactly). verify.py G1–G6
   PASS (1,412 raw files); QA battery re-baselined (1,412/1,380/43) ALL PASS
   with a new surah-104 integrity block. SFT train 1,371 -> 1,380 (+9, surah
   104 = TRAIN split; resplit TRAIN_SURAHS +104 registered), flats
   1,380/32/364/32. DPO/probe deliberately untouched (documented policy).
   Plugin v0.33.0 → v0.34.0 (s104 asserts, 9/9) next.

   **Session 45 (2026-12-14) — Al-'Asr (103) joins the KB, 42 surahs / 1,403 verses / 7,994 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (3; all three print
   heads agree: Qummi PAREN-MARKER'D '(103) سُورَةُ الْعَصْرِ مَكِّيَّةٌ
   آيَاتُهَا ثَلَاثٌ (3)' at CHAR 0 of p.441 PAGE-TOP — the session-44 pinned
   evidence re-verified by the probe, the paren apparatus form discovered in
   session 44; Majma '(103) سورة العصر مكية و آياتها ثلاث' TOP p.814 char 6;
   Mizan '( سورة العصر مكية وهي ثلاث آيات )' char 789 of p.355 MID-PAGE),
   scaffold 3/3 fold-verified zero mismatches, metadata Al-'Asr/العصر Meccan,
   mushaf page 601. Spans probe-walked BEFORE fetch: Qummi (441,441) — the
   hi+cut override class (NO head key): the PAREN-MARKER'D 'Asr head sits at
   CHAR 0 of p.441 so the span starts NATURALLY there (TOC plan start 441
   agrees) and the ALSO-paren-marker'd Humazah head '(104) سُورَةُ الْهُمَزَةِ
   مَكِّيَّةٌ' (print count 9 = Tanzil surah-104) sits MID-p.441 char 982 ->
   hi=441 + cut keep-TO (the s91 spill class; TOC plan end 440 under-counts);
   cut needle count=1 in the p.441 blob, leak-checks clean
   (probe_s103_qummi_needles.py); Majma vol 10 pp.814-815 (head TOP p.814, refs
   max surfaced 2, Humazah head opens p.816 — no cut, leak-check clean;
   probe_s103_majma_span.py); Mizan vol 20 pp.355-358 (HEAD_CUT[103] = '(
   سورة العصر' — the 'Asr head sits MID-p.355 char 789 with the 102:8 tail
   preceding, byte-identical to END_CUT[102] one line two roles; END_CUT[103]
   = '( سورة الهمزة' MID-PAGE on p.358 print count 9 = Tanzil surah-104
   (extracted, never typed), NEXT_OPENER (104,1), AYAH_COUNTS[103] = 3; both
   needles count=1 in the pp.355-358 blob; probe_s103_mizan_head.py);
   consolidated pre-fetch gate 27/27 PASS (prefetch_gate_s103.py) BEFORE any
   fetch. Chain: Sunni fill 9 fetches (3×3 — ZERO new upstream 404s) -> Sunni
   rebuild 4,187 -> 4,196 BEFORE the eshia fetches -> Qummi 2 anchored
   (103:2/103:3 'ns' fold-tolerant) + ONE cat2 merged recovery of 103:1
   (recover_qummi_merged_s103.py, window bounded by anchored-ayah boundaries
   inside the single-page pericope, page-fallback variant NOT needed) = 3/3
   ZERO honest gaps -> 1,287; Majma 1 anchored + 2 merged 103:1/103:3
   'short/unmatchable ayah' detection limit = 3/3 (zero honest gaps) -> 1,027;
   Mizan 3/3 ALL anchored (zero merged, zero honest gaps) -> 1,000; Ayyashi/
   Kenz 0 = honest work-scope. The documented fetch-re-segmentation GOTCHA hit
   and was handled (drift reverted via git checkout raw/, the surah-103
   report/plan entries re-merged from the captured s103_recovery_entry_*.json
   artifacts recover_s103_eshia.py; the expected 8-file modified set matched
   exactly). KB 7,976 -> 7,994 (Sunni 4,196 / Imami 3,798; +18 units, deltas
   reconcile exactly). verify.py G1–G6 PASS (1,403 raw files); QA battery
   re-baselined (1,403/1,371/42) ALL PASS with a new surah-103 integrity block.
   SFT train 1,368 -> 1,371 (+3, surah 103 = TRAIN split; resplit TRAIN_SURAHS
   +103 registered), flats 1,371/32/364/32. DPO/probe deliberately untouched
   (documented policy). Plugin v0.32.0 → v0.33.0 (s103 asserts, 9/9) next.

   **Session 44 (2026-12-14) — At-Takathur (102) joins the KB, 41 surahs / 1,400 verses / 7,976 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (8; all three print
   heads agree: Qummi MARKER'D '102 سُورَةُ التَّكَاثُرِ مَكِّيَّةٌ آيَاتُهَا
   ثَمَانٌ 8' MID-p.440 char 657 — the session-43 pinned evidence re-verified by
   the probe, the needle BYTE-IDENTICAL to OVERRIDES[101].cut one line two
   roles; Majma '(102) سورة التكاثر مكية و آياتها ثمان' TOP p.810 char 6; Mizan
   '( سورة التكاثر مكية وهي ثمان آيات )' char 761 of p.350 MID-PAGE), scaffold
   8/8 fold-verified zero mismatches, metadata At-Takathur/التكاثر Meccan,
   mushaf page 600. Spans probe-walked BEFORE fetch: Qummi (440,440) — the
   head+hi override class (NO cut): the MARKER'D Takathur head sits MID-p.440
   char 657 so the span STARTS there (keep-FROM-needle, the session-32 surah-90
   class) with the 101:11 tail preceding, and the 'Asr head carries the print's
   PARENTHESIZED marker form '(103) سُورَةُ الْعَصْرِ مَكِّيَّةٌ' (print count
   3 = Tanzil surah-103 — a NEW apparatus-form discovery: the print mixes the
   bare-digit marker '102 ' with the paren marker '(103)') at CHAR 0 of p.441
   PAGE-TOP -> hi=440 NO cut (TOC plan end 440 AGREES — the clean session-40/95
   end class); head needle count=1 in the p.440 blob, leak-checks clean
   (probe_s102_qummi_needles.py); Majma vol 10 pp.810-813 (head TOP p.810, refs
   max surfaced 7, 'Asr head opens p.814 — no cut, leak-check clean;
   probe_s102_majma_span.py); Mizan vol 20 pp.350-355 (HEAD_CUT[102] = '(
   سورة التكاثر' — the Takathur head sits MID-p.350 char 761 with the 101:11
   tail preceding, byte-identical to END_CUT[101] one line two roles; END_CUT[102]
   = '( سورة العصر' char 789 of p.355 MID-PAGE print count 3 = Tanzil surah-103
   (extracted, never typed), NEXT_OPENER (103,1), AYAH_COUNTS[102] = 8; both
   needles count=1 in the pp.350-355 blob; probe_s102_mizan_head.py);
   consolidated pre-fetch gate 29/29 PASS (prefetch_gate_s102.py) BEFORE any
   fetch. Chain: Sunni fill 24 fetches (8×3 — ZERO new upstream 404s) -> Sunni
   rebuild 4,163 -> 4,187 BEFORE the eshia fetches -> Qummi 3 anchored
   (102:1/102:2/102:8 'ns' fold-tolerant) + FIVE cat2 merged recoveries of
   102:3/102:4/102:5/102:6/102:7 (recover_qummi_merged_s102.py, windows bounded
   by anchored-ayah boundaries inside the single-page pericope, page-fallback
   variant NOT needed) = 8/8 ZERO honest gaps (the THIRTEENTH full-Qummi surah
   after 83/84/86/90/93/94/95/96/97/98/99/100) -> 1,284; Majma 7 anchored + 1
   merged 102:8 'short/unmatchable ayah' detection limit = 8/8 (zero honest
   gaps) -> 1,024; Mizan 7 anchored with ONE honest gap 102:8 ('skip ayah split
   by apparatus in-span (honest gap)' — a NEW note class: the ayah's text is
   split by an apparatus marker in the served print, the contiguous-anchor
   requirement fails, no unit emitted — never guessed) -> 997; Ayyashi/Kenz 0 =
   honest work-scope. The documented fetch-re-segmentation GOTCHA hit and was
   handled (drift reverted via git checkout raw/, the surah-102 report/plan
   entries re-merged from the captured s102_recovery_entry_*.json artifacts
   recover_s102_eshia.py; the expected 8-file modified set matched exactly).
   KB 7,929 -> 7,976 (Sunni 4,187 / Imami 3,789; +47 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,400 raw files); QA battery re-baselined
   (1,400/1,368/41) ALL PASS with a new surah-102 integrity block. SFT train
   1,360 -> 1,368 (+8, surah 102 = TRAIN split; resplit TRAIN_SURAHS +102
   registered), flats 1,368/32/364/32. DPO/probe deliberately untouched
   (documented policy). Plugin v0.31.0 → v0.32.0 (s102 asserts, 9/9) next.

   **Session 43 (2026-12-14) — Al-Qari'ah (101) joins the KB, 40 surahs / 1,392 verses / 7,929 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (11; all three print
   heads agree: Qummi UNNUMBERED 'سُورَةُ الْقَارِعَةِ مَكِّيَّةٌ آيَاتُهَا
   إِحْدَى عَشْرَةَ 11' at CHAR 0 of p.440 PAGE-TOP — the session-42 pinned
   evidence re-verified by the probe, NO '101' marker digits (the SECOND
   unnumbered-head occurrence after the session-40 Zalzalah head); Majma '(101)
   سورة القارعة مكية و آياتها إحدى عشر' TOP p.806 char 6; Mizan '( سورة القارعة
   مكية وهي إحدى عشرة آية )' char 412 of p.348 MID-PAGE), scaffold 11/11
   fold-verified zero mismatches, metadata Al-Qari'ah/القارعة Meccan, mushaf
   page 600. Spans probe-walked BEFORE fetch: Qummi (440,440) — the hi+cut
   override class (NO head key): the UNNUMBERED Qari'ah head sits at CHAR 0 of
   p.440 so the span starts NATURALLY there (TOC plan start 440 agrees) and the
   MARKER'D Takathur head '102 سُورَةُ التَّكَاثُرِ مَكِّيَّةٌ' (print count 8
   = Tanzil surah-102) sits MID-p.440 char 657 -> hi=440 + cut keep-TO (the
   session-20/78 class; TOC plan end 439 under-counts — the s99 class); cut
   needle count=1 in the p.440 blob, leak-checks clean
   (probe_s101_qummi_needles.py); Majma vol 10 pp.806-809 (head TOP p.806, refs
   pp.807-809 max surfaced 11 — the full count, Takathur head opens p.810 — no
   cut, leak-check clean; probe_s101_majma_span.py); Mizan vol 20 pp.348-350
   (HEAD_CUT[101] = '( سورة القارعة' — the Qari'ah head sits MID-p.348 char 412
   with the 100:11 tail preceding, byte-identical to END_CUT[100] one line two
   roles; END_CUT[101] = '( سورة التكاثر' char 761 of p.350 MID-PAGE print
   count 8 = Tanzil surah-102 (extracted, never typed), NEXT_OPENER (102,1),
   AYAH_COUNTS[101] = 11; both needles count=1 in the pp.348-350 blob;
   probe_s101_mizan_head.py); consolidated pre-fetch gate 28/28 PASS
   (prefetch_gate_s101.py) BEFORE any fetch. Chain: Sunni fill 33 fetches
   (11×3 — ZERO new upstream 404s) -> Sunni rebuild 4,130 -> 4,163 BEFORE the
   eshia fetches -> Qummi 7 anchored (101:1 'short' whole-word opener +
   101:3-8 'ns' fold-tolerant) + THREE cat2 merged recoveries of
   101:2/101:9/101:10 (recover_qummi_merged_s101.py, windows bounded by
   anchored-ayah boundaries inside the single-page pericope, page-fallback
   variant NOT needed) = 10/11 with ONE honest gap 101:11 (UPSTREAM QUIRK: the
   print's TOC pericope covers ayahs 1-10 ONLY — the session-37/95/100 class,
   the plan entry faithfully records missing=[11]) -> 1,276; Majma 7 anchored +
   4 merged 101:3/101:5/101:8/101:10 'short/unmatchable ayah' detection limit =
   11/11 (zero honest gaps) -> 1,016; Mizan 10 anchored + 1 merged 101:6 =
   11/11 (zero honest gaps) -> 990; Ayyashi/Kenz 0 = honest work-scope. The
   documented fetch-re-segmentation GOTCHA hit and was handled (drift reverted
   via git checkout raw/, the surah-101 report/plan entries re-merged from the
   captured s101_recovery_entry_*.json artifacts recover_s101_eshia.py; the
   expected 8-file modified set matched exactly). KB 7,864 -> 7,929 (Sunni
   4,163 / Imami 3,766; +65 units, deltas reconcile exactly). verify.py G1–G6
   PASS (1,392 raw files); QA battery re-baselined (1,392/1,360/40) ALL PASS
   with a new surah-101 integrity block. SFT train 1,349 -> 1,360 (+11, surah
   101 = TRAIN split; resplit TRAIN_SURAHS +101 registered), flats
   1,360/32/364/32. DPO/probe deliberately untouched (documented policy).
   Plugin v0.30.0 → v0.31.0 (s101 asserts, 9/9) next.

   **Session 41 (2026-12-14) — Az-Zalzalah (99) joins the KB, 38 surahs / 1,370 verses / 7,798 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (8; all three print heads
   agree: Qummi UNNUMBERED 'سُورَةُ الزِّلْزَالِ مَدَنِيَّةٌ آيَاتُهَا ثَمَانٌ 8'
   at CHAR 0 of p.433 PAGE-TOP — the session-40 pinned evidence re-verified by the
   probe, NO '99' marker digits (the unnumbered-head class discovered in session 40);
   Majma '(99) سورة الزلزلة مدنية و آياتها ثمان' TOP p.796 char 6; Mizan '( سورة
   الزلزال مدنية وهي ثمان آيات )' char 1333 of p.341 MID-PAGE), scaffold 8/8
   fold-verified zero mismatches, metadata Az-Zalzalah/الزلزلة Medinan, mushaf page
   599. Spans probe-walked BEFORE fetch: Qummi (433,434) — the hi+cut override class
   (NO head key): the UNNUMBERED Zalzalah head sits at CHAR 0 of p.433 so the span
   starts NATURALLY there (TOC plan start 433 agrees) and the MARKER'D Adiyat head
   '100 سُورَةُ الْعَادِيَاتِ مَكِّيَّةٌ' (print count 11 = Tanzil surah-100, the
   [1]-digit apparatus form) sits MID-p.434 char 255 with the 99:8 tail preceding ->
   hi=434 + cut keep-TO — the s91 spill-twist class (TOC plan end 433 under-counts);
   cut needle count=1 in the pp.433-434 blob, leak-checks clean
   (probe_s99_qummi_needles.py); Majma vol 10 pp.796-800 (head TOP p.796, refs
   pp.796-800 max surfaced 7, Adiyat head opens p.801 — no cut, leak-check clean;
   probe_s99_majma_span.py); Mizan vol 20 pp.341-344 (HEAD_CUT[99] = '( سورة الزلزال'
   — the Zalzalah head sits MID-p.341 char 1333 with the 98 tail preceding,
   byte-identical to END_CUT[98] one line two roles; END_CUT[99] = '( سورة العاديات'
   char 1563 of p.344 MID-PAGE print count 11 = Tanzil surah-100 — NOTE the print
   titles Al-Adiyat مدنية, an upstream print anomaly, informational only: standard
   view Makkan, count 11 agrees — extracted, never typed, NEXT_OPENER (100,1),
   AYAH_COUNTS[99] = 8; both needles count=1 in the pp.341-344 blob;
   probe_s99_mizan_head.py); consolidated pre-fetch gate 27/27 PASS
   (prefetch_gate_s99.py) BEFORE any fetch. Chain: Sunni fill 24 fetches (8×3 — ZERO
   new upstream 404s) -> Sunni rebuild 4,073 -> 4,097 BEFORE the eshia fetches ->
   Qummi 7 anchored + ONE cat2 merged recovery of 99:5 = 8/8 (the ELEVENTH full-Qummi
   surah after 83/84/86/90/93/94/95/96/97/98; the window opens at the 99:1 anchored
   boundary and runs to the blob end — the Adiyat head cut IS the true end, the
   session-37 refinement; page-fallback variant NOT needed) -> 1,255; Majma 5 anchored
   + 3 merged 99:2/99:3/99:8 'short/unmatchable ayah' detection limit = 8/8 (zero
   honest gaps) -> 994; Mizan 8/8 ALL anchored (zero merged, zero honest gaps) ->
   968; Ayyashi/Kenz 0 = honest work-scope. The documented fetch-re-segmentation
   GOTCHA hit and was handled (drift reverted via git checkout raw/, only the
   surah-99 report/plan entries re-merged, recovery script recover_s99_eshia.py
   persisted, covering ALL THREE eshia sources; the expected 8-file modified set
   matched exactly). KB 7,750 -> 7,798 (Sunni 4,097 / Imami 3,701; +48 units, deltas
   reconcile exactly). verify.py G1–G6 PASS (1,370 raw files); QA battery
   re-baselined (1,370/1,338/38) ALL PASS with a new surah-99 integrity block. SFT
   train 1,330 -> 1,338 (+8, surah 99 = TRAIN split; resplit TRAIN_SURAHS +99
   registered — no session-38-class gap), flats 1,338/32/364/32. DPO/probe
   deliberately untouched (documented policy). Plugin v0.28.0 → v0.29.0 (s99
   asserts, 9/9) next.

   **Session 40 (2026-12-14) — Al-Bayyinah (98) joins the KB, 37 surahs / 1,362 verses / 7,750 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (8; all three print heads
   agree: Qummi MARKER'D '98 سُورَةُ الْبَيِّنَةِ مَدَنِيَّةٌ [2] آيَاتُهَا ثَمَانٌ 8'
   MID-p.432 char 143 — the session-39 pinned evidence re-verified by the probe, the
   needle BYTE-IDENTICAL to OVERRIDES[97].cut one line two roles; Majma '(98) سورة
   البينة مدنية و آياتها ثمان' TOP p.791 char 6; Mizan '( سورة البينة مدنية وهي ثمان
   آيات )' char 961 of p.335 MID-PAGE), scaffold 8/8 fold-verified zero mismatches,
   metadata Al-Bayyinah/البينة, mushaf pages 598-599. Spans probe-walked BEFORE fetch:
   Qummi (432,432) — the head+hi override class (NO cut): MARKER'D Bayyinah head
   (keep-FROM-needle head key STARTS the span with the 97 tail preceding) + the
   UNNUMBERED Zalzalah head 'سُورَةُ الزِّلْزَالِ مَدَنِيَّةٌ' (print count 8 = Tanzil
   surah-99; NO '99' marker digits — the unnumbered-head class, a NEW discovery for
   this print) at CHAR 0 of p.433 PAGE-TOP -> hi=432, NO cut (TOC plan (432,432)
   agrees; the session-39 s97-style mid-page tail-spill does NOT occur); head needle
   count=1 in the p.432 blob, leak-checks clean (probe_s98_qummi_needles.py); Majma
   vol 10 pp.791-795 (head TOP p.791, refs pp.792-795 max surfaced 8, Zalzalah head
   opens p.796 — no cut, leak-check clean; probe_s98_majma_span.py); Mizan vol 20
   pp.335-341 (HEAD_CUT[98] = '( سورة البينة' — the Bayyinah head sits MID-p.335
   char 961 with the 97 tail preceding, byte-identical to END_CUT[97] one line two
   roles, the OPPOSITE of 97's page-top-head class; END_CUT[98] = '( سورة الزلزال'
   char 1333 of p.341 MID-PAGE print count 8 = Tanzil surah-99 (the print titles it
   الزلزال — extracted, never typed), NEXT_OPENER (99,1), AYAH_COUNTS[98] = 8; both
   needles count=1 in the pp.335-341 blob; probe_s98_mizan_head.py); consolidated
   pre-fetch gate 24/24 PASS (prefetch_gate_s98.py) BEFORE any fetch. Chain: Sunni
   fill 24 fetches (8×3 — ZERO new upstream 404s) -> Sunni rebuild 4,049 -> 4,073
   BEFORE the eshia fetches -> Qummi 6 anchored + TWO cat2 merged recoveries of
   98:2/98:3 = 8/8 (the TENTH full-Qummi surah after 83/84/86/90/93/94/95/96/97;
   the window opens at the 98:1 anchored boundary and runs to the blob end — the
   Zalzalah page-top head IS the true end, the session-37 refinement; page-fallback
   variant NOT needed) -> 1,247; Majma 7 anchored + 1 merged 98:4 'short/unmatchable
   ayah' detection limit = 8/8 (zero honest gaps) -> 986; Mizan 8/8 ALL anchored
   (zero merged, zero honest gaps) -> 960; Ayyashi/Kenz 0 = honest work-scope. The
   documented fetch-re-segmentation GOTCHA hit and was handled (drift reverted via
   git checkout raw/, only the surah-98 report/plan entries re-merged, recovery
   script recover_s98_eshia.py persisted, covering ALL THREE eshia sources; the
   expected 8-file modified set matched exactly). KB 7,702 -> 7,750 (Sunni 4,073 /
   Imami 3,677; +24 units, deltas reconcile exactly). verify.py G1–G6 PASS (1,362
   raw files); QA battery re-baselined (1,362/1,330/37) ALL PASS with a new
   surah-98 integrity block. SFT train 1,322 -> 1,330 (+8, surah 98 = TRAIN split;
   resplit TRAIN_SURAHS +98 registered — no session-38-class gap), flats
   1,330/32/364/32. DPO/probe deliberately untouched (documented policy). Plugin
   v0.27.0 → v0.28.0 (s98 asserts, 9/9) next.

   **Session 39 (2026-12-13) — Al-Qadr (97) joins the KB, 36 surahs / 1,354 verses / 7,702 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (5; all three print heads
   agree: Qummi marker'd '97 سُوْرَةُ الْقَدْرِ مَكِّيَّةٌ [2] آيَاتُهَا خَمْسٌ 5'
   MID-p.431 char 650 — the session-38 pinned evidence re-verified by the probe, the
   needle BYTE-IDENTICAL to OVERRIDES[96].cut one line two roles; Majma '(97) سورة
   القدر مكية و آياتها خمس' TOP p.784 — a 900-byte pure head page; Mizan '( سورة
   القدر مكية وهي خمس آيات )' CHAR 0 of p.330 PAGE-TOP), scaffold 5/5
   fold-verified zero mismatches, metadata Al-Qadr/القدر, mushaf page 598. Spans
   probe-walked BEFORE fetch: Qummi (431,432) — the COMPOSITE head+hi+cut class:
   MARKER'D Qadr head with the print's sukun-on-waw spelling (diacritic-composition
   trap, the session-34 Dhuha class sibling — the probe scan is permissive and the
   needle is extracted, never typed) MID-p.431 char 650 (keep-FROM-needle head key
   STARTS the span with the 96 tail preceding) + the MARKER'D Bayyinah head
   '98 سُورَةُ الْبَيِّنَةِ مَدَنِيَّةٌ' (print count 8 = Tanzil surah-98) MID-p.432
   char 143 (the 97 tail spills onto p.432, TOC plan end 431 under-counts -> hi=432 +
   cut); head and cut needles count=1 each in the pp.431-432 blob, leak-checks clean
   (probe_s97_qummi_needles.py); Majma vol 10 pp.784-790 (head TOP p.784, refs
   pp.785-790 max surfaced 5, Bayyinah head opens p.791 — no cut, leak-check clean;
   probe_s97_majma_span.py); Mizan vol 20 pp.330-335 (NO HEAD_CUT[97] — the FIRST
   page-top-head span of this Mizan stretch: the Qadr head sits at CHAR 0 of p.330,
   byte-identical to END_CUT[96] one line two roles, the fetcher's optional
   `if S in HEAD_CUT` guard skipped; END_CUT[97] = '( سورة البينة' char 961 of p.335
   MID-PAGE print count 8 = Tanzil surah-98, NEXT_OPENER (98,1), AYAH_COUNTS[97] =
   5; both needles count=1 in the pp.330-335 blob; probe_s97_mizan_head.py);
   consolidated pre-fetch gate 23/23 PASS (prefetch_gate_s97.py) BEFORE any fetch.
   Chain: Sunni fill 15 fetches (5×3 — ZERO new upstream 404s) -> Sunni rebuild
   4,034 -> 4,049 BEFORE the eshia fetches -> Qummi 4 anchored + ONE cat2 merged
   recovery of 97:5 = 5/5 (the NINTH full-Qummi surah after 83/84/86/90/93/94/95/96;
   the window opens at the 97:1 anchored boundary and runs to the blob end — the
   Bayyinah cut IS the true end, the session-37 next-pericope-inside-span refinement;
   page-fallback variant NOT needed) -> 1,239; Majma 4 anchored + 1 merged 97:2
   'short/unmatchable ayah' detection limit = 5/5 (zero honest gaps) -> 978; Mizan
   5/5 ALL anchored (zero merged, zero honest gaps) -> 952; Ayyashi/Kenz 0 = honest
   work-scope. The documented fetch-re-segmentation GOTCHA hit and was handled (drift
   reverted via git checkout raw/, only the surah-97 report/plan entries re-merged,
   recovery script recover_s97_eshia.py persisted, covering ALL THREE eshia sources;
   the expected 8-file modified set matched exactly). The session-38 resplit
   registration gap was RECONCILED (TRAIN_SURAHS +96 had been skipped — the
   documented session-34-class gap — now +96/+97 registered together). KB
   7,672 -> 7,702 (Sunni 4,049 / Imami 3,653; +30 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,354 raw files); QA battery re-baselined
   (1,354/1,322/36) ALL PASS with a new surah-97 integrity block. SFT train
   1,317 -> 1,322 (+5, surah 97 = TRAIN split), flats 1,322/32/364/32. DPO/probe
   deliberately untouched (documented policy). Plugin v0.26.0 → v0.27.0 (s97
   asserts, 9/9) next.

   **Session 38 (2026-12-13) — Al-Alaq (96) joins the KB, 35 surahs / 1,349 verses / 7,672 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (19; all three print heads
   agree: Qummi marker'd '96 سُورَةُ الْعَلَقِ مَكِّيَّةٌ آيَاتُهَا تِسْعَ عَشْرَةَ 19'
   MID-p.430 char 281 — the session-37 pinned evidence re-verified by the probe, the
   needle BYTE-IDENTICAL to OVERRIDES[95].cut one line two roles; Majma '(96) سورة
   العلق مكية و آياتها تسع عشرة' TOP p.778 — a 490-byte pure head page; Mizan '( سورة
   العلق مكية وهي تسع عشرة آية )' char 316 of p.322 MID-PAGE), scaffold 19/19
   fold-verified zero mismatches, metadata Al-'Alaq/العلق, mushaf page 597. Spans
   probe-walked BEFORE fetch: Qummi (430,431) — the COMPOSITE head+hi+cut class:
   MARKER'D Alaq head MID-p.430 (keep-FROM-needle head key STARTS the span with the 95
   tail preceding) + the MARKER'D Qadr head with the print's sukun-on-waw spelling
   '97 سُوْرَةُ الْقَدْرِ مَكِّيَّةٌ' (diacritic-composition trap, the session-34
   Dhuha class sibling — the standard 'سُورَةُ' needle misses it, the probe scan is
   permissive and the needle is extracted, never typed) MID-p.431 char 650 (print
   count 5 = Tanzil surah-97; the 96 tail spills onto p.431, TOC plan end 430
   under-counts -> hi=431 + cut); head and cut needles count=1 each in the pp.430-431
   blob, leak-checks clean (probe_s96_qummi_needles.py); Majma vol 10 pp.778-783 (head
   TOP p.778, refs pp.779-783 max surfaced 18, Qadr head opens p.784 — a 900-byte pure
   head page — no cut, leak-check clean; probe_s96_majma_span.py); Mizan vol 20
   pp.322-330 (HEAD_CUT[96] = '( سورة العلق' same needle as END_CUT[95] one line two
   roles byte-identity asserted, END_CUT[96] = '( سورة القدر' char 0 of p.330
   PAGE-TOP print count 5 = Tanzil surah-97, NEXT_OPENER (97,1), AYAH_COUNTS[96] =
   19; both needles count=1 in the pp.322-330 blob; probe_s96_mizan_head.py);
   consolidated pre-fetch gate 24/24 PASS (prefetch_gate_s96.py) BEFORE any fetch.
   Chain: Sunni fill 57 fetches (19×3 — ONE new upstream 404: tabari 96:7
   'Tafsir not found for ayah', retried live, genuine upstream hole, honest gap kept;
   56 stored) -> Sunni rebuild 3,978 -> 4,034 BEFORE the eshia fetches -> Qummi 13
   anchored + SIX cat2 merged recoveries of 96:7/10/11/12/16/17 = 19/19 (the EIGHTH
   full-Qummi surah after 83/84/86/90/93/94/95; ALL windows bounded by anchored-ayah
   boundaries, page-fallback variant NOT needed) -> 1,234; Majma 12 anchored + 7
   merged = 19/19 (zero honest gaps) -> 973; Mizan 13 anchored + 6 merged
   96:10/12/13/16/17/18 = 19/19 (zero honest gaps) -> 947; Ayyashi/Kenz 0 = honest
   work-scope. The documented fetch-re-segmentation GOTCHA hit and was handled (drift
   reverted via git checkout raw/, only the surah-96 report/plan entries re-merged,
   recovery script recover_s96_eshia.py persisted, covering ALL THREE eshia sources).
   KB 7,559 → 7,672 (Sunni 4,034 / Imami 3,638; +113 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,349 raw files); QA battery re-baselined
   (1,349/1,317/35) ALL PASS with a new surah-96 integrity block. SFT train
   1,298 -> 1,317 (+19, surah 96 = TRAIN split), flats 1,317/32/364/32. DPO/probe
   deliberately untouched (documented policy). Plugin v0.25.0 → v0.26.0 (s96
   asserts, 9/9) next.

   **Session 37 (2026-12-13) — At-Tin (95) joins the KB, 34 surahs / 1,330 verses / 7,559 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (8; all three print heads
   agree: Qummi marker'd '95 سُورَةُ التِّينِ مَكِّيَّةٌ وَ هِيَ ثَمَانُ آيَاتٍ 8'
   MID-p.429 char 247 — the session-36 pinned evidence re-verified by the probe, the
   needle BYTE-IDENTICAL to OVERRIDES[94].cut one line two roles; Majma '(95) سورة
   التين مكية و آياتها ثمان' TOP p.774 — a 614-byte pure head page; Mizan '( سورة
   التين مكية وهي ثمان آيات )' char 761 of p.318 MID-PAGE), scaffold 8/8 fold-verified
   zero mismatches, metadata At-Tin/التين, mushaf page 597. Spans probe-walked BEFORE
   fetch: Qummi (429,430) — the COMPOSITE head+hi+cut class: MARKER'D Tin head
   MID-p.429 (keep-FROM-needle head key STARTS the span with the 94 tail preceding) +
   MARKER'D Alaq head '96 سُورَةُ الْعَلَقِ مَكِّيَّةٌ' MID-p.430 char 281 (print
   count 19 = Tanzil surah-96; the 95 tail spills onto p.430, TOC plan end 429
   under-counts -> hi=430 + cut); head and cut needles count=1 each in the pp.429-430
   blob, leak-checks clean (probe_s95_qummi_needles.py); Majma vol 10 pp.774-777 (head
   TOP p.774, refs pp.775-777 incl. 95:4-95:7, Alaq head opens p.778 — a 490-byte pure
   head page — no cut, leak-check clean; probe_s95_majma_span.py); Mizan vol 20
   pp.318-322 (HEAD_CUT[95] = '( سورة التين' same needle as END_CUT[94] one line two
   roles byte-identity asserted, END_CUT[95] = '( سورة العلق' char 316 of p.322
   MID-PAGE print count 19 via the s36-fixed wa-compound words_count, NEXT_OPENER
   (96,1), AYAH_COUNTS[95] = 8; both needles count=1 in the pp.318-322 blob;
   probe_s95_mizan_head.py); consolidated pre-fetch gate 24/24 PASS
   (prefetch_gate_s95.py) BEFORE any fetch. Chain: Sunni fill 24 fetches (8×3, ZERO
   new 404s — the twelve documented 404/empty keys are all pre-95, retried, honest)
   -> Sunni rebuild 3,954 -> 3,978 BEFORE the eshia fetches -> Qummi 7 anchored + ONE
   cat2 merged recovery of 95:2 = 8/8 (the SEVENTH full-Qummi surah after
   83/84/86/90/93/94; the recovery needed TWO grounded refinements, both persisted in
   recover_qummi_merged_s95.py: (a) head-key spans carry NO page marker for the
   blob's first page (the head-cut removed it) — the lo page start is synthesized
   from the plan span; (b) when the next pericope starts INSIDE the span, the window
   runs to the blob end — the cut IS the true end — instead of truncating at the
   shared page's marker; UPSTREAM QUIRK recorded: the print's TOC pericope for
   surah 95 covers ayahs 1-7 ONLY (b=7 vs Tanzil 8), 95:8 was still anchored via
   content-grounded extension and carries a unit) -> 1,215; Majma 4 anchored + 4
   merged 95:1/2/3/8 = 8/8 (zero honest gaps) -> 954; Mizan 6 anchored + 2 merged
   95:1/95:2 = 8/8 (zero honest gaps) -> 928; Ayyashi/Kenz 0 = honest work-scope.
   The documented fetch-re-segmentation GOTCHA hit and was handled (drift reverted
   via git checkout raw/, only the surah-95 report/plan entries re-merged, recovery
   script recover_s95_eshia.py persisted, covering ALL THREE eshia sources).
   KB 7,511 → 7,559 (Sunni 3,978 / Imami 3,581; +48 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,330 raw files); QA battery re-baselined
   (1,330/1,298/34) ALL PASS with a new surah-95 integrity block. SFT train
   1,290 -> 1,298 (+8, surah 95 = TRAIN split), flats 1,298/32/364/32. DPO/probe
   deliberately untouched (documented policy).

   **Session 36 (2026-12-13) — Ash-Sharh (94) joins the KB, 33 surahs / 1,322 verses / 7,511 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (8; all three print heads
   agree: Qummi marker'd '94 سُورَةُ الْإِنْشِرَاحِ مَكِّيَّةٌ وَ هِيَ ثَمَانُ آيَاتٍ 8'
   MID-p.428 char 585 — the print's Inshirah spelling, the session-35 pinned evidence
   re-verified by the probe, the needle BYTE-IDENTICAL to OVERRIDES[93].cut one line two
   roles; Majma '(94) سورة الشرح مكية و آياتها ثمان' TOP p.769 — a 760-byte pure head
   page; Mizan '( سورة ألم نشرح مكية أو مدنية وهي ثمان آيات )' char 749 of p.313
   MID-PAGE), scaffold 8/8 fold-verified zero mismatches, metadata Ash-Sharh/الشرح,
   mushaf page 596. Spans probe-walked BEFORE fetch: Qummi (428,429) — the COMPOSITE
   head+hi+cut class: MARKER'D Sharh head MID-p.428 (keep-FROM-needle head key STARTS
   the span with the 93 tail preceding) + MARKER'D Tin head '95 سُورَةُ التِّينِ
   مَكِّيَّةٌ' MID-p.429 char 247 (the 94 tail spills onto p.429, TOC plan end 428
   under-counts -> hi=429 + cut); head and cut needles count=1 each in the pp.428-429
   blob, leak-checks clean (probe_s94_qummi_needles.py); Majma vol 10 pp.769-773 (head
   TOP p.769, refs pp.770-772 incl. 94:3/94:5, Tin head opens p.774 — a 614-byte pure
   head page — no cut, leak-check clean; probe_s94_majma_span.py); Mizan vol 20
   pp.313-318 (HEAD_CUT[94] = '( سورة ألم نشرح' same needle as END_CUT[93] one line
   two roles byte-identity asserted, END_CUT[94] = '( سورة التين' char 761 of p.318
   MID-PAGE, NEXT_OPENER (95,1), AYAH_COUNTS[94] = 8; both needles count=1 in the
   pp.313-318 blob; probe_s94_mizan_head.py — which also fixed the documented
   words_count 'آية|آيات' spelling-alternation group-swallowing trap the s93 print
   never hit); consolidated pre-fetch gate 24/24 PASS (prefetch_gate_s94.py) BEFORE
   any fetch. Chain: Sunni fill 24 fetches (8×3, ZERO new 404s — the twelve documented
   404/empty keys are all pre-94, retried, honest) -> Sunni rebuild 3,930 -> 3,954
   BEFORE the eshia fetches -> Qummi 8/8 ALL anchored = 8/8 (the SIXTH full-Qummi
   surah after 83/84/86/90/93 — NO cat2 recovery needed) -> 1,207; Majma 2 anchored +
   6 merged 94:1/2/4/6/7/8 = 8/8 (zero honest gaps) -> 946; Mizan 5 anchored + 3
   merged 94:3/7/8 = 8/8 (zero honest gaps) -> 920; Ayyashi/Kenz 0 = honest
   work-scope. The documented fetch-re-segmentation GOTCHA hit and was handled (drift
   reverted via git checkout raw/, only the surah-94 report/plan entries re-merged,
   recovery script recover_s94_eshia.py persisted, covering ALL THREE eshia sources).
   KB 7,463 → 7,511 (Sunni 3,954 / Imami 3,557; +48 units, deltas reconcile exactly).
   verify.py G1–G6 PASS (1,322 raw files); QA battery re-baselined (1,322/1,290/33)
   ALL PASS with a new surah-94 integrity block. SFT train 1,282 -> 1,290 (+8, surah
   94 = TRAIN split), flats 1,290/32/364/32. DPO/probe deliberately untouched
   (documented policy).

   **Session 34 (2026-12-13) — Al-Layl (92) joins the KB, 31 surahs / 1,303 verses / 7,397 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (21; all three print heads
   agree: Qummi marker'd '92 سُورَةُ اللَّيْلِ مَكِّيَّةٌ آيَاتُهَا إِحْدَى وَ
   عِشْرُونَ 21' MID-p.425 char 143 — the session-33 pinned evidence re-verified by the
   probe, the needle BYTE-IDENTICAL to OVERRIDES[91].cut one line two roles; Majma
   '(92) سورة الليل مكية و آياتها إحدى و عشر' TOP p.757 — NOTE the print's own head-line
   says 'إحدى و عشر' (11), an upstream print anomaly, Tanzil surah-92 = 21, informational
   only; Mizan '( سورة الليل مكية وهي إحدى وعشرون آية )' char 694 of p.301 MID-PAGE),
   scaffold 21/21 fold-verified zero mismatches, metadata Al-Layl/الليل mushaf pages
   595-596. Spans probe-walked BEFORE fetch: Qummi (425,426) head-ONLY override — the
   session-32 surah-90 class: the MARKER'D Layl head sits MID-p.425 with the 91:14-15
   tail preceding (keep-FROM-needle head key), 92 refs run through p.426 (92:20 the LAST
   ayah surfaced), and the MARKER-LESS Dhuha head 'سُورَةُ الضُّحَى مَكِّيَّةٌ
   آيَاتُهَا إِحْدَى عَشْرَةَ 11' (print count 11 = Tanzil surah-93) sits at CHAR 0 of
   p.427 OUTSIDE the TOC plan end 426 -> NO hi override, NO end cut; leak-checks clean
   (zero 92 refs before the head on p.425 and beyond the span on p.427; the folded Dhuha
   needle is 'سوره الضحي' — the documented ى->ي fold trap, extract-never-type;
   probe_s92_qummi_needles.py); Majma vol 10 pp.757-761 (head TOP p.757 313-byte pure
   head page, refs pp.759-761 incl. 92:20 the LAST ayah surfaced p.761, Dhuha head opens
   p.762 a 510-byte pure head page — no cut, leak-check clean; probe_s92_majma_span.py);
   Mizan vol 20 pp.301-309 (HEAD_CUT[92] = '( سورة الليل' same needle as END_CUT[91]
   one line two roles byte-identity asserted, END_CUT[92] = '( سورة الضحى' char 1105 of
   p.309 MID-PAGE print count 11 = Tanzil surah-93, NEXT_OPENER (93,1), AYAH_COUNTS[92]
   = 21; 92 refs pp.302-308; probe_s92_mizan_head.py, both needles count=1 in the
   pp.301-309 blob); consolidated pre-fetch gate 23/23 PASS (prefetch_gate_s92.py)
   BEFORE any fetch. Chain: Sunni fill 63 fetches (21×3, ZERO new 404s — the twelve
   documented 404/empty keys are all pre-92, retried, honest) -> Sunni rebuild 3,834 ->
   3,897 BEFORE the eshia fetches (the Mizan fetcher self-seeds its per-verse targets
   from the Sunni text/ substrates); Qummi 15 anchored = 15/21 (SIX honest gaps
   92:4/92:6/92:9/92:13/92:18/92:21 kept — the cat2 merged recovery attempted 2026-12-13,
   none recoverable: the print's TOC pericopes for these verses are not inside the cached
   span; the documented fetch-re-segmentation GOTCHA hit and was handled: 298 drifted
   segments reverted via git checkout raw/, only the surah-92 report/plan entries
   re-merged, recovery script recover_s92_eshia.py persisted, this time covering ALL
   THREE eshia sources) -> 1,188; Majma 9 anchored + 12 merged = 21/21 (zero honest
   gaps) -> 927; Mizan 17 anchored + 4 merged 92:5/92:8/92:9/92:10 = 21/21 (zero honest
   gaps) -> 901; Ayyashi/Kenz 0 = honest work-scope. KB 7,277 → 7,397 (Sunni 3,897 /
   Imami 3,500; +120 units, deltas reconcile exactly). verify.py G1–G6 PASS (1,303 raw
   files); QA battery re-baselined (1,303/1,271/31) ALL PASS with a new surah-92
   integrity block. Plugin v0.21.0 → v0.22.0 (s92 asserts, 9/9). DPO/probe deliberately
   untouched (documented policy).

   **Session 33 (2026-12-13) — Ash-Shams (91) joins the KB, 30 surahs / 1,282 verses / 7,277 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (15; all three print heads
   agree: Qummi marker-less 'سُورَةُ الشَّمْسِ مَكِّيَّةٌ آيَاتُهَا خَمْسَ عَشْرَةَ 15' at
   CHAR 0 of p.424 — the session-32 pinned evidence re-verified by the probe; Majma
   '(91) سورة الشمس مكية و آياتها خمس عشرة' TOP p.752 char 6; Mizan '( سورة الشمس مكية
   وهي خمس عشرة آية )' char 1194 of p.295 MID-PAGE), scaffold 15/15 fold-verified zero
   mismatches, metadata Ash-Shams/الشمس mushaf page 595. Spans probe-walked BEFORE fetch:
   Qummi (424,425) — the 91:14-15 tail spills onto p.425 up to the MARKER'D Layl head
   '92 سُورَةُ اللَّيْلِ مَكِّيَّةٌ آيَاتُهَا إِحْدَى وَ عِشْرُونَ 21' at orig char 146
   (print 21 = Tanzil surah-92 count) -> head+cut override, hi=425, keep-TO at the Layl
   needle (byte-identical to the future OVERRIDES[92].head, one line two roles) — the
   session-23 surah-81 class with a spill twist: the TOC plan (424,424) under-counts the
   spill, both needles count=1 in the pp.424-425 blob, leak-checks clean
   (probe_s91_qummi_needles.py); Majma vol 10 pp.752-756 (head TOP p.752, refs pp.753-756
   incl. 91:13/14 the LAST ayahs surfaced p.756, Layl head opens p.757 a 313-byte pure
   head page — no cut; NOTE the print's own Layl head-line says 'إحدى و عشر' (11) — an
   upstream print anomaly, Tanzil surah-92 = 21, informational only;
   probe_s91_majma_span.py); Mizan vol 20 pp.295-301 (HEAD_CUT[91] = '( سورة الشمس' same
   needle as END_CUT[90] one line two roles byte-identity asserted, END_CUT[91] =
   '( سورة الليل' char 694 of p.301 MID-PAGE, NEXT_OPENER (92,1), AYAH_COUNTS[91]=15;
   91 refs pp.296-300; probe_s91_mizan_head.py, both needles count=1 in the pp.295-301
   blob); consolidated pre-fetch gate 24/24 PASS (prefetch_gate_s91.py) BEFORE any fetch.
   Chain: Sunni fill 45 fetches (15×3, ZERO new 404s — the twelve documented 404/empty
   keys are all pre-91, retried, honest) -> Sunni rebuild 3,729 -> 3,834 BEFORE the eshia
   fetches (the Mizan fetcher self-seeds its per-verse targets from the Sunni text/
   substrates); Qummi 12 anchored = 12/15 (3 honest gaps 91:5/91:6/91:13 kept — the cat2
   merged recovery attempted 2026-12-13, none recoverable: the print's TOC pericope for
   these verses is not inside the cached span; the documented fetch-re-segmentation GOTCHA
   hit and was handled: 314 drifted segments reverted via git checkout raw/, only the
   surah-91 report/plan entries re-merged, recovery script recover_s91_qummi.py persisted)
   -> 1,173; Majma 5 anchored + 10 merged = 15/15 (zero honest gaps) -> 906; Mizan
   13 anchored + 2 merged 91:5/91:6 = 15/15 (zero honest gaps) -> 880; Ayyashi/Kenz 0 =
   honest work-scope. KB 7,190 → 7,277 (Sunni 3,834 / Imami 3,443; +87 units, deltas
   reconcile exactly). verify.py G1–G6 PASS (1,282 raw files); QA battery re-baselined
   (1,282/1,250/30) ALL PASS with a new surah-91 integrity block 2s. Plugin v0.20.0 →
   v0.21.0 (s91 asserts, 9/9). DPO/probe deliberately untouched (documented policy).

   **Session 32 (2026-12-12, recovered 2026-12-13) — Al-Balad (90) joins the KB, 29 surahs / 1,267 verses / 7,190 units.**
   Onboarded by the parallel workstream; its DATA commit 56451419 was never pushed to
   GitHub, so this workspace recovered the exact tree from the published HF orphan
   snapshot 5d2327e (de-sharded commentary_units 4 shards -> 7,190 rows, xref_edges
   3 shards -> 75,650 rows byte-identical to the session-31 blob, words layer verified
   UNCHANGED — all 3 tracked shards + manifest byte-equal to the session-31 blobs) and
   recommitted it on the canonical line as f7b2062b (recovery provenance in the commit
   message; scripts recover_s32_from_hf.py + recover_s32_stage2.py persisted). Content:
   20 verses; Qummi 16 anchored + 4 pericope-bounded merged recoveries = 20/20 (ZERO
   honest gaps — the FOURTH full-Qummi surah after 83/84/86); Majma 11 anchored + 9
   merged = 20/20; Mizan 18 anchored + 2 merged 90:14/90:15 = 20/20; Sunni 20×3 with
   ZERO new upstream 404s. KB 7,070 → 7,190 (Sunni 3,789 / Imami 3,401; +120 units =
   60 Sunni 20×3 + 60 Imami 20 Majma + 20 Mizan + 20 Qummi).
   Plugin v0.19.0 → v0.20.0 (s90 asserts, 9/9 — unblocked by this recovery).

   **Session 31 (2026-12-11) — Al-Fajr (89) joins the KB, 28 surahs / 1,247 verses / 7,070 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (30; all three print heads agree —
   Qummi marker'd '89 سُورَةُ الْفَجْرِ مَكِّيَّةٌ آيَاتُهَا ثَلاثُونَ 30' MID-p.419 char
   1059 (the session-30 pinned evidence, extracted via folded coordinates — typed forms
   count=0, the documented extract-never-type trap); Majma '(89) سورة الفجر مكية و آياتها
   ثلاثون' TOP p.730 (671-byte pure head page, session-30 evidence); Mizan '( سورة الفجر
   مكية وهي ثلاثون آية )' char 951 MID-p.277); scaffold 30/30 fold-verified zero mismatches,
   metadata Al-Fajr/الفجر, mushaf pages 593-594. Spans probe-walked BEFORE fetch: Qummi
   (419,422) — the 88:22-26 tail precedes the marker'd Fajr head MID-p.419 -> "head" key
   (keep-FROM-needle, the session-23 surah-81 class) + hi=422 with cut at the Balad head
   '90 سُورَةُ الْبَلَدِ مَكِّيّةٌ آيَاتُهَا عِشْرُونَ 20' MID-p.422 char 740 (print count
   20 = Tanzil surah-90; the 89:27-30 pericope TOC-starts p.422); both needles count=1 in
   the pp.419-422 blob, leak-check p.423 clean, zero 89 refs before the head and after the
   cut (probe_s89_qummi_needles.py); Majma vol 10 pp.730-742 (head TOP p.730, 30-ayat print
   count = substrate, refs pp.732-742, first walk to p.742 stopped with 89 refs still running
   and was extended once, Balad head opens p.743 495-byte pure head page — no cut, leak-check
   clean; probe_s89_majma_span.py); Mizan vol 20 pp.277-288 (HEAD_CUT[89] = '( سورة الفجر'
   same needle as END_CUT[88] one line two roles, END_CUT[89] = '( سورة البلد' extracted from
   served p.288 char 444 MID-PAGE, print count 20 = Tanzil surah-90 count, NEXT_OPENER (90,1),
   AYAH_COUNTS[89]=30; 89 refs pp.279-286 incl. 89:30; probe_s89_mizan_head.py, both needles
   count=1 in the pp.277-288 blob); consolidated pre-fetch gate 24/24 PASS
   (prefetch_gate_s89.py) BEFORE any fetch. Chain: Sunni fill 90 fetches (30×3, ZERO new
   404s — the twelve documented keys are all pre-89, retried, honest) -> Sunni rebuild
   3,639 -> 3,729 (the Sunni text-substrate rebuild ran BEFORE the eshia fetches this time
   — session 30's chain order preserved: the Mizan fetcher self-seeds its per-verse targets
   from the Sunni text/ substrates); Qummi 22 anchored + 4 merged recoveries = 26/30 (FOUR
   honest gaps 89:11/89:12/89:13/89:24 kept) -> 1,141; Majma 30/30 (18 anchored + 12 merged,
   zero honest gaps) -> 871; Mizan 22 anchored + 4 merged 89:7/11/12/26 = 30/30 (zero honest
   gaps) -> 845; Ayyashi/Kenz 0 = honest work-scope. KB 6,894 → 7,070 (Sunni 3,729 / Imami
   3,341; +176 units, deltas reconcile exactly). verify.py G1–G6 PASS (1,247 raw files); QA
   battery re-baselined (1,247/1,215/28) ALL PASS with a new surah-89 integrity block 2r.
   Plugin v0.18.0 → v0.19.0 (s89 asserts, 9/9). DPO/probe deliberately untouched (documented
   policy).

   **Session 27 (2026-12-11) — Al-Buruj (85) joins the KB, 24 surahs / 1,155 verses / 6,525 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (22; all three print heads agree).
   Spans probe-walked BEFORE fetch: Majma' vol 10 pp.703-711 (head TOP p.703 — a 461-byte PURE
   head page verified by session 26's full-page print; 85 refs through p.711 incl. 85:22 the
   LAST ayah; Tariq head opens p.712 — no cut), Al-Mizan vol 20 pp.247-257 (HEAD_CUT
   '( سورة البروج' char 1479 of p.247 — one line two roles with END_CUT[84]; END_CUT
   '( سورة الطارق' char 1257 of p.257, 17 ayat = Tanzil surah-86 count; 85 refs p.249-257;
   NEXT_OPENER (86,1)), Qummi (413,415) (the 85 head MID-p.413 char 1612 after the 84 بحث tail
   -> head-cut, byte-identical to OVERRIDES[84].cut; 85 commentary runs through p.414-415 up
   to the TARIQ head char 248 of p.415 -> hi=415 + cut — the session-26 queue note's "A'la"
   label was a mislabel, the next head after Buruj is Tariq (86)) — BOTH needles extracted
   programmatically via folded-coordinate back-mapping (typed forms count=0, the documented
   diacritic-order trap); pre-fetch gate verified every needle count=1 before any fetch. Chain:
   Sunni fill 66 fetches (22×3, ZERO new 404s) -> Sunni 3,388 -> 3,454; Qummi 11 anchored + 3
   merged = 14/22 (8 honest gaps 85:6/7/9/16/17/18/19/20 — the Najaf print discusses without
   reproducing) -> 1,055; Majma 14 anchored + 8 merged = 22/22 -> 779; Mizan 18 anchored + 4
   merged = 22/22 (zero honest gaps) -> 753; Ayyashi/Kenz 0 = honest work-scope. KB 6,401 →
   6,525 (Sunni 3,454 / Imami 3,071; +124 units, deltas reconcile exactly). verify.py G1–G6
   PASS (1,155 raw files); QA battery re-baselined (1,155/1,123/24) ALL PASS with a new
   surah-85 integrity block 2n. Plugin v0.14.0 → v0.15.0 (s85 asserts, 9/9). DPO/probe
   deliberately untouched (documented policy).

   **Session 26 (2026-12-11) — Al-Inshiqaq (84) joins the KB, 23 surahs / 1,133 verses / 6,401 units.**
   Ayah count derived from the pinned Tanzil substrate FIRST (25; all three print heads agree —
   Majma's print apparatus transparently notes the 22/25 Basri-Shami count variant; the
   substrate count governs). Spans probe-walked BEFORE fetch: Majma' vol 10 pp.695-702 (head
   TOP p.695 char 16, 25 ayat = substrate; Buruj head opens p.703 — a 461-byte PURE head page,
   zero 84 content, verified by printing the full page), Al-Mizan vol 20 pp.240-247 (HEAD_CUT
   '( سورة الانشقاق' char 1241 of p.240 — one line two roles with END_CUT[83]; END_CUT
   '( سورة البروج' char 1479 of p.247, 22 ayat = substrate; p.247 pre-head content verified
   84 tail with NO 85 refs; NEXT_OPENER (85,1)), Qummi (412,413) (the 84 head MID-p.412 after
   the 83 بحث tail -> head-cut, byte-identical to OVERRIDES[83].cut; 84 commentary runs through
   p.413 up to the Buruj head char 1612 -> hi=413 + cut) — BOTH needles extracted programmatically
   via folded-coordinate back-mapping (typed forms count=0, the documented diacritic-order trap);
   pre-fetch gate verified every needle count=1 before any fetch. Chain: Sunni fill 75 fetches
   (25×3, ZERO new 404s) -> Sunni 3,313 -> 3,388; Qummi 15 anchored + 10 merged = 25/25 (ZERO
   honest gaps — SECOND full-Qummi surah after 83) -> 1,041; Majma 12 anchored + 13 merged =
   25/25 -> 757; Mizan 23 anchored + 1 merged = 24/25 (honest gap 84:11) -> 731; Ayyashi/Kenz 0
   = honest work-scope. KB 6,252 → 6,401 (Sunni 3,388 / Imami 3,013; +149 units, deltas reconcile
   exactly). verify.py G1–G6 PASS (1,133 raw files); QA battery re-baselined (1,133/1,101/23) ALL
   PASS with a new surah-84 integrity block 2m. DPO/probe deliberately untouched (documented
   policy).
