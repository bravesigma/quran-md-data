#!/usr/bin/env python3
"""
Phase 4c (Imami gap closure, source 3): fetch Al-Mizan fi Tafsir al-Qur'an
(Allamah Sayyid Muhammad Husayn Tabataba'i, d. 15 Nov 1981, Qom) Arabic text
from the digital library of Madrasat al-Fiqahah (ar.lib.eshia.ir), book
12016, Ismailian Publications print, and extract per-verse commentary
segments for the already-ingested verse set (surah 14 / Ibrahim first).

Determinism rules (project constitution) — identical to fetch_majma_eshia.py:
  - NO recall: every verse segment is anchored by a quote whose folded text
    matches the stored Tanzil verse text (pure string matching).
  - Raw page HTML is stored per page with sha256; normalized substrate text
    files are stored per surah and per verse; G2 verifies quotes verbatim
    against the per-verse files.
  - Normalization applied to substrate: remove bidi/ZWNJ/ZWJ control chars,
    collapse runs of whitespace. Diacritics and edition punctuation are kept
    verbatim.

Al-Mizan-specific notes:
  - The Ismailian print marks Quran quotes with parentheses (and sometimes
    «»), and appends the ayah number inside a following paren "(١)". The
    anchor regex therefore also accepts paren-delimited spans; matching
    thresholds (>=0.55 containment / >=10-char fragment) are unchanged and
    every anchor's match ratio is recorded in the report.
  - eshia book 12016 carries the "نسخة غير مصححة" (uncorrected transcription)
    flag in the شناسنامه of at least some volumes — recorded honestly in
    extraction_report.json and the manifest entry.
  - The surah-14 span is cut at the first surah-15:1 (Hijr opener) anchor so
    no next-surah commentary leaks into the last verse's segment.

Usage:
  fetch_al_mizan_eshia.py probe V P   # inspect one page (debug)
  fetch_al_mizan_eshia.py fetch       # fetch span + build substrate + report
  fetch_al_mizan_eshia.py rebuild     # rebuild from cached pages only
"""
import json
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from hashlib import sha256
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
WORK = "tafsir_al_mizan"
OUT = ROOT / "raw" / "sources" / WORK
PAGES = OUT / "pages"
TEXT = OUT / "text"

BOOK = 12016
BASE = f"https://ar.lib.eshia.ir/{BOOK}"
UA = {"User-Agent": "Mozilla/5.0 (compatible; quran-md-research/0.1; academic verbatim-extraction pipeline)"}
SLEEP = 0.65

# Surah 14 (Ibrahim, 52 ayahs) opens at vol 12 p.5 (verified 2026-12-05 from
# the served page: "( سورة إبراهيم مكية ، وهي اثنتان وخمسون آية )" and the
# 14:1 quote; vol 11 TOC covers Yusuf + Ra'd only). Hijr (15) commentary is
# underway by vol12 p.205 (15:1 anchor present); span end set to 204, plus a
# hard cut at the first 15:1 anchor inside the blob.
#
# Surah 36 (Ya-Sin, 83 ayahs) tafsir starts at vol 17 p.~62 (verified:
# p.60 = Fatir 35:45 end; p.62 = "( بيان ) غرض السورة..." of Ya-Sin;
# p.64-76 = 36:8..36:22 discussions; vol-17 فهرست (served at out-of-range
# page 700) has no يس header but its entries bracket Ya-Sin between Fatir
# (last بحث p.38) and al-Saffat (first بحث p.124)). al-Saffat (37) head is
# before p.124; hard cut at the first 37:1 anchor inside the blob.
# Surah 1 (Al-Fatihah, 7 ayahs): in the Ismailian print the Fatiha section is
# titled "سورة الحمد" (NOT سورة الفاتحة) — the served head reads
# "ـ سورة الحمد وهي سبع آيات بسم الله الرحمن الرحيم ـ ١. ..." at vol1 p.15
# (verified 2026-12-05; p.14 = 503-byte intro-essay tail). The Baqarah head
# "( سورة البقرة وهي مأتان وست وثمانون آية )" is at vol1 p.43, so the span
# ends at 42; pages 40-42 are the Fatiha صلاة/جري بحثs (verified). No
# next-opener hard cut: the Baqarah opener "الم" (3 folded chars) is below
# QUOTE_RE's 6-char minimum, so the cut is enforced structurally by the span
# end instead.
# Surah 60 (Al-Mumtahanah, 13 ayahs): head "( سورة الممتحنة مدنية ، وهي ثلاث
# عشرة آية )" verified on the served page at vol 19 p.225 (2026-12-05); the
# as-Saff head "* * * ( سورة الصف مدنية ، وهي أربع عشرة آية )" sits at p.247,
# p.246 is still 60:12 discussion (عصم الكوافر) — span ends at 246, plus a
# hard cut at the first 61:1 anchor inside the blob. Locator caveat learned
# here: surah_head_hits also matches parenthesized CROSS-REFERENCES to the
# surah name inside other surahs' tafsir (it returned vol18 p.130 which is
# ad-Dukhan 44 commentary quoting "( سورة الممتحنة ـ … )"), so every span
# boundary is verified manually against the served head line + linear
# max_ref walk, never trusted from the locator alone.
SPANS = {
    1: [(1, 15, 42)],
    14: [(12, 5, 204)],
    36: [(17, 58, 124)],
    60: [(19, 225, 246)],
    # Surah 67 (al-Mulk, 30 ayahs): head "( سورة الملك مكية ، وهي ثلاثون آية )"
    # verified on the served page at vol 19 p.347 TAIL (2026-12-05; followed
    # immediately by بسم الله + the تَبارَكَ 67:1 quote; the preceding text on
    # p.347 is at-Tahrim 66:12 discussion). al-Qalam head
    # "( سورة القلم مكية ، وهي اثنتان وخمسون آية )" sits at the very TOP of
    # p.366; p.365 is still al-Mulk 67:27-30 discussion (كنتم تسألونه) —
    # span ends at 365, plus a hard cut at the first 68:1 anchor (does not
    # fire: the Qalam opener is outside the blob, kept as belt-and-suspenders,
    # same as the sura-60 span). Locator caveat applies (surah_head_hits
    # matched a cross-reference at vol19 p.70 = an-Najm commentary): boundaries
    # verified manually via served head lines + max_ref bracket walk
    # 19/340 (66,4) -> 19/347 head -> 19/366 (68 head).
    67: [(19, 347, 365)],
    # Surah 71 (Nuh, 28 ayahs): head "( سورة نوح مكية وهي ثمان وعشرون آية )"
    # verified at the TOP of vol 20 p.25 (2026-12-05; the opening paren quote
    # carries بسم الله + the 71:1 text, so 71:1 may not anchor as its own quote
    # and falls back to the merged-segment path like Fatihah 1:1). p.36 is
    # still Nuh 71:28 (( بيان ) هلاك القوم + « إلخ » المراد بمن دخل بيته);
    # the al-Jinn head "( سورة الجن مكية ، وهي ثمان وعشرون آية )" sits at
    # char 345 of the SAME-vol p.37, whose tail runs into 72:11 — span ends
    # at 36, plus a hard cut at the first 72:1 anchor (may not fire if the
    # Jinn opener is unbracketed; belt-and-suspenders either way). Bracketed
    # by max_ref walk 20/23 (70,39) -> 20/25 (head) -> 20/26 (71,1) ->
    # 20/36 (71,28) -> 20/38 (72,1).
    71: [(20, 25, 36)],
    # Surah 72 (al-Jinn, 28 ayahs): head "( سورة الجن مكية وهي ثمان وعشرون آية )"
    # verified at char 343 of vol 20 p.37 (2026-12-05; the p.37 head portion is
    # Nuh 71:28 tail — « ولا تزد الظالمين إلا تبارا » — hence HEAD_CUT). The
    # opener group block ( بسم الله الرحمن الرحيم قل أوحي إلي ... عجبا (١) is
    # structurally uncapturable by QUOTE_RE (every potential close point is the
    # "(" of the next (N) marker, and the regex requires ")" to close), so 72:1
    # may anchor only via a later « » re-quote; the HEAD_CUT guarantees its
    # fallback window starts at the section head either way. End: p.58 is still
    # Jinn 72:18 discussion (عصمة الأنبياء); the al-Muzzammil head
    # "( سورة المزمل ..." sits at char 375 of p.59, whose head portion is Jinn
    # 72:26-28 tail (الْغَيْبِ فَلا يُظْهِرُ عَلى غَيْبِهِ أَحَداً) — span ends
    # at 59 with END_CUT at the Muzzammil head so the 72:26-28 tail is KEPT and
    # no Muzzammil text leaks; hard cut at the first 73:1 anchor kept as
    # belt-and-suspenders (does not fire — the Muzzammil opener is outside the
    # END_CUT blob). Bracketed by max_ref walk 20/40 (72,16) -> 20/55 (72,28)
    # -> 20/58 (72,18 tail region) -> 20/59 (Muzzammil head, no matchable
    # quotes on the whole page) -> 20/60 (73,1).
    72: [(20, 37, 59)],
    # Surah 76 (Al-Insan — the print titles it "سورة الدهر" / ad-Dahr, "مدنية
    # وهي إحدى وثلاثون آية" = 31 ayat, matches Tanzil): head "( سورة الدهر
    # مدنية وهي إحدى وثلاثون آية )" verified on vol 20 p.119 (2026-12-09,
    # session 18); the preceding al-Qiyamah (75) head "(سورة القيامة مكية وهي
    # أربعون آية)" sits at p.102; the next surah head "( سورة المرسلات مكية
    # وهي خمسون آية )" at p.144 pins the end — span pp.119-143, no cuts.
    # Cross-quote-dense band (76:26/22 refs inside Qiyamah pages 69/74) is the
    # documented false-positive class — the HEAD-line probe was used instead
    # of a ref walk for the boundary.
    76: [(20, 119, 143)],
    # Surah 77 (Al-Mursalat — 50 ayat, matches Tanzil): head "( سورة المرسلات
    # مكية وهي خمسون آية )" verified on vol 20 p.144 (2026-12-09, session 18 —
    # it pins 76's end; session 19 probe walk: p.144 carries NO 77 refs (head
    # portion + cross-refs 42:8/52:11/68:48 only), first 77 refs (77:1) p.145,
    # 77 refs (max 77:48) run through p.157 (77-only page), p.158 = first
    # 78:1 refs (An-Naba content begins) — span pp.144-157, NEXT_OPENER
    # (78,1) belt-and-suspenders. diag: scripts/diag_walk_s77.py mizan 144 168.
    77: [(20, 144, 157)],
    # Surah 78 (An-Naba, 40 ayahs): span head pinned by session 19 — first
    # 78:1 refs at vol 20 p.158 (p.157 = last 77-only page, Mursalat head
    # verified there session 18). Session-20 probe walk
    # (scripts/diag_walk_s78.py mizan 158 180): 78 refs run p.158 (78:1)
    # through p.176 (max 78:40 on pp.175-176), p.177 tail cross-quote
    # (78:38), p.178 no refs (بحث tail), p.179 = first 79:1 refs (An-Nazi'at
    # content begins) — span pp.158-178, all 40 ayat represented (78:1
    # p.158 ... 78:40 pp.175-176), NEXT_OPENER (79,1) belt-and-suspenders.
    # NOTE pp.173-174 carry only cross-quotes (97:4, 70:4 area) inside the
    # 78:38 روح discussion — kept inside the span, anchor machinery decides.
    78: [(20, 158, 178)],
    # Surah 79 (An-Nazi'at, 46 ayahs): first 79:1 refs at vol 20 p.179
    # (verified by probe walk 2026-12-10, scripts/diag_walk_s78.py mizan 179
    # 204; session 20 saw the same boundary); 79 refs continue through p.198
    # (79:40/44/46; pp.182-184 mostly بحث apparatus + cross-quotes, anchor
    # machinery decides); the Abasa head "( سورة عبس مكية وهي اثنان وأربعون
    # آية )" (print count 42 vs Tanzil 40, noted honestly) verified at char 2
    # of p.199 TOP — span ends at 198, exclusive of the 80-head page;
    # NEXT_OPENER (80,1) belt-and-suspenders.
    79: [(20, 179, 198)],
    # Surah 80 (Abasa): head "( سورة عبس مكية وهي اثنان وأربعون آية )" verified
    # at char 0 of vol 20 p.199 TOP (session 21 saw it at char 2; the served
    # head line is undiacritized). PRINT COUNT 42 = TANZIL SUBSTRATE COUNT 42:
    # the local sha256-anchored Tanzil uthmani substrate splits
    # ووجوه يومئذ عليها غبرة / ترهقها قترة as ayat 40+41 (42 total, index
    # attributes verified programmatically 2026-12-10) — the session-21
    # 'print 42 vs Tanzil 40' note described the standard Hafs mushaf count
    # from memory, NOT the substrate; the scaffold gate (verify_scaffold_tanzil
    # surah 80) passes 42/42 with zero mismatches after scaffolding 42 keys.
    # Probe walk (scripts/diag_walk_s78.py mizan 199 224, 2026-12-10): 80 refs
    # p.199 (80:1/80:2) through p.210 (max (80,42) — print numbering),
    # p.205 zero refs (بحث tail), pp.211-212 80:31/80:37 tail discussion; the
    # Takwir head "( سورة التكوير مكية وهي تسع وعشرون آية )" (print count 29 =
    # standard) verified at char 1013 of p.212 MID-PAGE — span pp.199-212 with
    # END_CUT at the Takwir head (keeps the 80:31-42 tail on p.212, no Takwir
    # leak); NEXT_OPENER (81,1) belt-and-suspenders. First 81:1 refs p.213.
    80: [(20, 199, 212)],
    # Surah 81 (At-Takwir, 29 ayat — Tanzil substrate count, sha256
    # 8c5aeae20363a98f; the print's own head also says 29, verified p.407
    # char 0 in the Qummi edition and the Majma head 'تسع و عش'). Session 22
    # verified the Takwir head "( سورة التكوير مكية وهي تسع وعشرون آية )"
    # at char 1013 of vol 20 p.212 MID-PAGE (so the span STARTS at p.212 and
    # needs HEAD_CUT — the p.212 head portion is Abasa 80:31/80:37 tail, per
    # the probe walk refs). Ayah walk (scripts/diag_walk_s78.py MIZAN 212 229):
    # 81 refs run p.213 (81:1-5) through p.220 (81:28) with بحث tails on
    # p.221 (81:15-18) and p.222 (81:25); the Infitar head
    # "( سورة الانفطار مكية وهي تسع عشرة آية )" sits at p.222 (folded 'سوره'
    # @152 / 'الانفطار' @157 / 'مكيه' @166, preceded by the '* * *' divider,
    # print count 19 = Tanzil substrate count 19) — span pp.212-222 with
    # END_CUT at the Infitar head; NEXT_OPENER (82,1) belt-and-suspenders.
    # NOTE: NO formal Infitar head sits on p.223 — that page opens with the
    # Takwir closing formula 'والسورة مكية بلا كلام' then Infitar 82:1 quotes
    # directly; the head is on p.222 (served-text verified 2026-12-10).
    81: [(20, 212, 222)],
    # Surah 82 (Al-Infitar, 19 ayat — Tanzil substrate count, sha256-anchored;
    # the print's own head on p.222 also says تسع عشرة آية = 19, verified
    # served 2026-12-10). Probe walk (scripts/diag_walk_s78.py MIZAN 222 232):
    # the Infitar head "( سورة الانفطار مكية وهي تسع عشرة آية )" sits at char
    # 185 of p.222 MID-PAGE (preceded by the Takwir 81:25 tail + '* * *'
    # divider, session-23 evidence) — span STARTS at p.222 and needs HEAD_CUT
    # (same needle as END_CUT[81], one line two roles: 81's end / 82's start).
    # 82 refs run p.223 (82:4/82:5, among cross-refs 3:30/36:12/69:16/75:14/
    # 79:35/81:6) through p.229 (82:19 بحث tail; pp.224-228 carry 82:6-82:18
    # among documented cross-refs 7:156/8:37/14:7/17:13/21:27/45:29/50:17/
    # 80:16/2:165-167/17:78/40:16/95:4); the Mutaffifin head
    # "( سورة المطففين مكية أو مدنية وهي ست وثلاثون آية )" sits at char 547 of
    # p.229 MID-PAGE (print count 36 = Tanzil substrate count for surah 83,
    # preceded by the 82:19-area من غرر الروايات tail + '* * *' divider) —
    # span pp.222-229 with END_CUT at the Mutaffifin head (keeps the 82 tail
    # on p.229, no 83 leak); NEXT_OPENER (83,1) belt-and-suspenders. First
    # 83:1/83:3 refs p.230 (outside the span).
    82: [(20, 222, 229)],
    # Surah 83 (al-Mutaffifin, 36 ayahs): head "( سورة المطففين مكية أو مدنية
    # وهي ست وثلاثون آية )" verified at char 547 of vol 20 p.229 MID-PAGE
    # (session-24 evidence, probe_s82_mizan_head.py; print count 36 = Tanzil
    # substrate count for surah 83, derived FIRST from the sha-pinned XML) —
    # span STARTS at p.229 and needs HEAD_CUT (same needle as END_CUT[82],
    # one line two roles: 82's end / 83's start). 83 refs run p.230 (83:1/
    # 83:3, among cross-refs 11:85) through p.239 (83:27-83:36 INCLUDING the
    # last ayah 83:36, among cross-refs 52:11/68:15/95:5/102:5/6:25/24:25/
    # 40:16/57:21/2:148); p.240 is still 83 tail (83:26/29/30 refs + the
    # فَكِهِينَ quote بحث); the Inshiqaq head
    # "( سورة الانشقاق مكية وهي خمس وعشرون آية )" sits at char 1241 of p.240
    # MID-PAGE (probe_s83_mizan_84head.py, print count 25 = Tanzil substrate
    # count for surah 84, preceded by the 83 tail + '* * *' divider) — span
    # pp.229-240 with END_CUT at the Inshiqaq head (keeps the 83 tail on
    # p.240, no 84 leak); NEXT_OPENER (84,1) belt-and-suspenders. First 84:1
    # refs p.241 (outside the span).
    83: [(20, 229, 240)],
    # Surah 84 (al-Inshiqaq, 25 ayat): head "( سورة الانشقاق مكية وهي خمس
    # وعشرون آية )" verified at char 1241 of vol 20 p.240 MID-PAGE (session-25
    # evidence, probe_s83_mizan_84head.py; print count 25 = Tanzil substrate
    # count for surah 84 derived FIRST from the sha-pinned XML) — span STARTS
    # at p.240 and needs HEAD_CUT (same needle as END_CUT[83], one line two
    # roles: 83's end / 84's start). 84 refs run p.241 (84:1/84:6) through
    # p.246 (84:19-84:20, max 84:23; pp.242-245 carry 84:2-84:18 among
    # documented cross-refs 14:48/99:2/4:47/40:75/69:19/69:25/17:13/9:106/
    # 3:21/26:227); p.247 head portion is still 84 tail (refs 84:4/84:8/
    # 84:10/84:19, NO 85 refs pre-head) then the Buruj head
    # "( سورة البروج مكية وهي اثنتان وعشرون آية )" sits at char 1479 of p.247
    # MID-PAGE (probe_s84_mizan_head.py, print count 22 = Tanzil substrate
    # count for surah 85, preceded by the وُرُوِي ذلك عن الصادق tail + '* * *'
    # divider) — span pp.240-247 with END_CUT at the Buruj head (keeps the 84
    # tail on p.247, no 85 leak); NEXT_OPENER (85,1) belt-and-suspenders.
    # BOTH needles count=1 in the pp.240-248 blob (probe output, 2026-12-11).
    84: [(20, 240, 247)],
    # Surah 85 (al-Buruj, 22 ayat): head "( سورة البروج مكية وهي اثنتان
    # وعشرون آية )" verified at char 1479 of vol 20 p.247 MID-PAGE (session-26
    # evidence, probe_s84_mizan_head.py; print count 22 = Tanzil substrate
    # count for surah 85 derived FIRST from the sha-pinned XML) — span STARTS
    # at p.247 and needs HEAD_CUT (same needle as END_CUT[84], one line two
    # roles: 84's end / 85's start). 85 refs run p.249 (85:1/85:2/85:3)
    # through p.254 (85:17/85:19/85:20, max 85:20; pp.248/250-253 carry
    # 85:4-85:14 among documented cross-refs 2:8/22:11/15:16/22:78/33:45/
    # 2:277/4:56/35:36/4:78/11:103/25:61/11:107); pp.255-257 are the بحث tail
    # (85:1/85:4 re-refs, max-ref walk) with NO 86 refs pre-head — the Tariq
    # head "( سورة الطارق مكية وهي سبع عشرة آية )" (print count 17 = Tanzil
    # substrate count for surah 86) sits at char 1257 of p.257 MID-PAGE
    # (probe_s85_mizan_head.py, 2026-12-11) — span pp.247-257 with END_CUT at
    # the Tariq head (keeps the 85 tail on p.257, no 86 leak); NEXT_OPENER
    # (86,1) belt-and-suspenders. BOTH needles count=1 in the pp.247-258
    # blob (probe output, 2026-12-11).
    85: [(20, 247, 257)],
    # Surah 86 (at-Tariq, 17 ayat): head "( سورة الطارق مكية وهي سبع عشرة
    # آية )" verified at char 1257 of vol 20 p.257 MID-PAGE (session-27
    # evidence, probe_s85_mizan_head.py; print count 17 = Tanzil substrate
    # count for surah 86 derived FIRST from the sha-pinned XML) — span
    # STARTS at p.257 and needs HEAD_CUT (same needle as END_CUT[85], one
    # line two roles: 85's end / 86's start). 86 refs run p.258 (86:1-4)
    # through p.262 (86:9-13, max 86:17 on p.261; pp.258-262 carry 86:5-86:15
    # among documented cross-refs); p.263 head portion is still 86 tail
    # (معاذ بن جبل hadith tail, NO 86 refs after the A'la head — leak-check
    # clean) then the A'la head "( سورة الأعلى مكية وهي تسع عشرة آية )" sits
    # at char 114 of p.263 MID-PAGE (probe_s86_mizan_head.py, 2026-12-11,
    # print count 19 = Tanzil surah-87 count) — span pp.257-263 with END_CUT
    # at the A'la head (keeps the 86 tail on p.263, no 87 leak); NEXT_OPENER
    # (87,1) belt-and-suspenders. BOTH needles count=1 in the pp.257-263
    # blob (probe output, 2026-12-11).
    86: [(20, 257, 263)],
    # Surah 87 (al-A'la, 19 ayat): head "( سورة الأعلى مكية وهي تسع عشرة آية )"
    # verified at char 114 of vol 20 p.263 MID-PAGE (session-28 evidence,
    # probe_s86_mizan_head.py; print count 19 = Tanzil substrate count for
    # surah 87 derived FIRST from the sha-pinned XML) — span STARTS at p.263
    # and needs HEAD_CUT (same needle as END_CUT[86], one line two roles:
    # 86's end / 87's start; byte-identity asserted by the probe before
    # wiring). 87 refs run p.264 (87:1/87:14) through p.271 (87:19 — the LAST
    # ayah; pp.264-270 carry 87:2-87:18 among documented cross-refs); p.272
    # head portion is still 87 tail (NO surfaced 87 refs after the Ghashiyah
    # head — leak-check clean) then the Ghashiyah head
    # "( سورة الغاشية مكية وهي ست وعشرون آية )" sits at char 224 of p.272
    # MID-PAGE (probe_s87_mizan_head.py, 2026-12-11, print count 26 = Tanzil
    # surah-88 count, wa-prefixed compound 'ست وعشرون' parsed by the probe's
    # extended words_count) — span pp.263-272 with END_CUT at the Ghashiyah
    # head (keeps the 87 tail on p.272, no 88 leak); NEXT_OPENER (88,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.263-272 blob
    # (probe output, 2026-12-11).
    87: [(20, 263, 272)],
    # Surah 88 (al-Ghashiyah, 26 ayat): head "( سورة الغاشية مكية وهي ست
    # وعشرون آية )" verified at char 224 of vol 20 p.272 MID-PAGE (session-29
    # evidence, probe_s87_mizan_head.py; print count 26 = Tanzil substrate
    # count for surah 88 derived FIRST from the sha-pinned XML, wa-prefixed
    # compound 'ست وعشرون' parsed by the extended words_count) — span STARTS
    # at p.272 and needs HEAD_CUT (same needle as END_CUT[87], one line two
    # roles: 87's end / 88's start; byte-identity asserted by the probe
    # before wiring). 88 refs run p.273 (88:1-5/88:9) through p.277 (88:23-
    # 88:26 — the LAST ayah among refs; pp.273-276 carry 88:2-88:25 among
    # documented cross-refs); the Fajr head "( سورة الفجر مكية وهي ثلاثون
    # آية )" sits at char 951 of p.277 MID-PAGE (probe_s88_mizan_head.py,
    # 2026-12-12, print count 30 = Tanzil surah-89 count) — span pp.272-277
    # with END_CUT at the Fajr head (keeps the 88 tail on p.277, no 89
    # leak); NEXT_OPENER (89,1) belt-and-suspenders. BOTH needles count=1 in
    # the pp.272-277 blob (probe output, 2026-12-12).
    88: [(20, 272, 277)],
    # Surah 89 (al-Fajr, 30 ayat): head "( سورة الفجر مكية وهي ثلاثون آية
    # )" verified at char 951 of vol 20 p.277 MID-PAGE (session-30 evidence,
    # probe_s88_mizan_head.py; print count 30 = Tanzil substrate count for
    # surah 89 derived FIRST from the sha-pinned XML) — span STARTS at p.277
    # and needs HEAD_CUT (same needle as END_CUT[88], one line two roles:
    # 88's end / 89's start; byte-identity asserted by the probe before
    # wiring). 89 refs run p.279 (89:1-3) through p.288's span-side (89:29
    # surfaced p.285 + 89:30 on p.286 among documented cross-refs); the
    # Balad head "( سورة البلد مكية وهي عشرون آية )" sits at char 444 of
    # p.288 MID-PAGE (probe_s89_mizan_head.py, 2026-12-11, print count 20 =
    # Tanzil surah-90 count) — span pp.277-288 with END_CUT at the Balad
    # head (keeps the 89 tail on p.288, no 90 leak); NEXT_OPENER (90,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.277-288 blob
    # (probe output, 2026-12-11).
    89: [(20, 277, 288)],
    # Surah 90 (al-Balad, 20 ayat): head "( سورة البلد مكية وهي عشرون آية
    # )" verified at char 444 of vol 20 p.288 MID-PAGE (session-31 evidence,
    # probe_s89_mizan_head.py; print count 20 = Tanzil substrate count for
    # surah 90 derived FIRST from the sha-pinned XML) — span STARTS at p.288
    # and needs HEAD_CUT (same needle as END_CUT[89], one line two roles:
    # 89's end / 90's start; byte-identity asserted by probe_s90_mizan_head
    # before wiring). 90 refs run p.289 (90:1-3) through p.295's span-side
    # (90:20 surfaced p.294 + 90:10/11/16 بحث tail on p.295; the (91,8)
    # quote on p.292 is a Balad-discussion cross-reference «وَنَفْسٍ وَما
    # سَوَّاها» الشمس:٨, informational); the Shams head "( سورة الشمس مكية
    # وهي خمس عشرة آية )" sits at char 1194 of p.295 MID-PAGE
    # (probe_s90_mizan_head.py, 2026-12-12, print count 15 = Tanzil
    # surah-91 count) — span pp.288-295 with END_CUT at the Shams head
    # (keeps the 90 tail on p.295, no 91 leak); NEXT_OPENER (91,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.288-295 blob
    # (probe output, 2026-12-12).
    90: [(20, 288, 295)],
    # Surah 91 (ash-Shams, 15 ayat): head "( سورة الشمس مكية وهي خمس عشرة
    # آية )" verified at char 1194 of vol 20 p.295 MID-PAGE (session-32
    # evidence, probe_s90_mizan_head.py; print count 15 = Tanzil substrate
    # count for surah 91 derived FIRST from the sha-pinned XML) — span
    # STARTS at p.295 and needs HEAD_CUT (same needle as END_CUT[90], one
    # line two roles: 90's end / 91's start; byte-identity asserted by
    # probe_s91_mizan_head before wiring). 91 refs run p.296 (91:1-4)
    # through p.300 (91:7-10 بحث tail); the Layl head "( سورة الليل مكية
    # وهي إحدى وعشرون آية )" sits at char 694 of p.301 MID-PAGE
    # (probe_s91_mizan_head.py, 2026-12-13, print count 21 = Tanzil
    # surah-92 count) — span pp.295-301 with END_CUT at the Layl head
    # (keeps the 91 tail on p.301, no 92 leak); NEXT_OPENER (92,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.295-301 blob
    # (probe output, 2026-12-13).
    91: [(20, 295, 301)],
    # Surah 92 (al-Layl, 21 ayat): head "( سورة الليل مكية وهي إحدى وعشرون
    # آية )" verified at char 694 of vol 20 p.301 MID-PAGE (session-33
    # evidence, probe_s91_mizan_head.py; print count 21 = Tanzil substrate
    # count for surah 92 derived FIRST from the sha-pinned XML) — span
    # STARTS at p.301 and needs HEAD_CUT (same needle as END_CUT[91], one
    # line two roles: 91's end / 92's start; byte-identity asserted by
    # probe_s92_mizan_head before wiring). 92 refs run p.302 (92:1-4)
    # through p.308 (92:6/17/18/19 بحث tail); the Dhuha head "( سورة الضحى
    # مكية أو مدنية وهي إحدى عشرة آية )" sits at char 1105 of p.309
    # MID-PAGE (probe_s92_mizan_head.py, 2026-12-13, print count 11 = Tanzil
    # surah-93 count) — span pp.301-309 with END_CUT at the Dhuha head
    # (keeps the 92 tail on p.309, no 93 leak); NEXT_OPENER (93,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.301-309 blob
    # (probe output, 2026-12-13).
    92: [(20, 301, 309)],
    # Surah 93 (ad-Duhaa, 11 ayat): head "( سورة الضحى مكية أو مدنية وهي إحدى
    # عشرة آية )" verified at char 1105 of vol 20 p.309 MID-PAGE (session-34
    # evidence, probe_s92_mizan_head.py; print count 11 = Tanzil substrate
    # count for surah 93 derived FIRST from the sha-pinned XML) — span
    # STARTS at p.309 and needs HEAD_CUT (same needle as END_CUT[92], one
    # line two roles: 92's end / 93's start; byte-identity asserted by
    # probe_s93_mizan_head before wiring). 93 refs run p.310 (93:2-7)
    # through p.313 (93:11 بحث tail); the Sharh head "( سورة ألم نشرح مكية
    # أو مدنية وهي ثمان آيات )" (the print's Alam-Nashrah spelling — TWO
    # name words) sits at char 749 of p.313 MID-PAGE (probe_s93_mizan_head.py,
    # 2026-12-13, print count 8 = Tanzil surah-94) — span pp.309-313 with
    # END_CUT at the Sharh head (keeps the 93 tail on p.313, no 94 leak);
    # NEXT_OPENER (94,1) belt-and-suspenders. BOTH needles count=1 in the
    # pp.309-313 blob (probe output, 2026-12-13).
    93: [(20, 309, 313)],
    # Surah 94 (ash-sharh, the print's Alam-Nashrah spelling, 8 ayat): head
    # "( سورة ألم نشرح مكية أو مدنية وهي ثمان آيات )" verified at char 749 of
    # vol 20 p.313 MID-PAGE (session-35 evidence, probe_s93_mizan_head.py
    # located it; print count 8 = Tanzil substrate) — span STARTS at p.313
    # and needs HEAD_CUT (same needle as END_CUT[93], one line two roles:
    # 93's end / 94's start; byte-identity asserted by probe_s94_mizan_head
    # before wiring). 94 refs run p.314 (94:1/5) through p.316 (94:5); the
    # Tin head "( سورة التين مكية وهي ثمان آيات )" sits at char 761 of
    # p.318 MID-PAGE (probe_s94_mizan_head.py, 2026-12-13, print count 8 =
    # Tanzil surah-95) — span pp.313-318 with END_CUT at the Tin head
    # (keeps the 94 tail on p.318, no 95 leak); NEXT_OPENER (95,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.313-318 blob
    # (probe output, 2026-12-13).
    94: [(20, 313, 318)],
    # Surah 95 (at-tin, 8 ayat): head "( سورة التين مكية وهي ثمان آيات )"
    # verified at char 761 of vol 20 p.318 MID-PAGE (session-36 evidence,
    # probe_s94_mizan_head.py located it; print count 8 = Tanzil substrate) —
    # span STARTS at p.318 and needs HEAD_CUT (same needle as END_CUT[94],
    # one line two roles: 94's end / 95's start; byte-identity asserted by
    # probe_s95_mizan_head before wiring). 95 refs run p.319 (95:3-5)
    # through p.321 (95:7/8); the Alaq head "( سورة العلق مكية وهي تسع عشرة
    # آية )" sits at char 316 of p.322 MID-PAGE (probe_s95_mizan_head.py,
    # 2026-12-13, print count 19 = Tanzil surah-96 via the s36-fixed
    # wa-compound words_count) — span pp.318-322 with END_CUT at the Alaq
    # head (keeps the 95 tail on p.322, no 96 leak); NEXT_OPENER (96,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.318-322 blob
    # (probe output, 2026-12-13).
    95: [(20, 318, 322)],
    # Surah 96 (al-alaq, 19 ayat): head "( سورة العلق مكية وهي تسع عشرة
    # آية )" verified at char 316 of vol 20 p.322 MID-PAGE (session-37
    # evidence, probe_s95_mizan_head.py located it; print count 19 = Tanzil
    # substrate) — span STARTS at p.322 and needs HEAD_CUT (same needle as
    # END_CUT[95], one line two roles: 95's end / 96's start; byte-identity
    # asserted by probe_s96_mizan_head before wiring). 96 refs run pp.323
    # (96:1/2) through p.329 (96:9/19); the Qadr head "( سورة القدر مكية
    # وهي خمس آيات )" sits at char 0 of p.330 PAGE-TOP (probe_s96_mizan_head
    # .py, 2026-12-13, print count 5 = Tanzil surah-97) — span pp.322-330
    # with END_CUT at the Qadr head (page-top boundary, no mid-page tail to
    # keep); NEXT_OPENER (97,1) belt-and-suspenders. BOTH needles count=1 in
    # the pp.322-330 blob (probe output, 2026-12-13).
    96: [(20, 322, 330)],
    # Surah 97 (al-qadr, 5 ayat): head "( سورة القدر مكية وهي خمس آيات )"
    # verified at CHAR 0 of vol 20 p.330 PAGE-TOP (session-38 evidence,
    # probe_s96_mizan_head.py located it via END_CUT[96]; print count 5 =
    # Tanzil substrate) — span STARTS at p.330 and needs NO HEAD_CUT: the
    # head is already at the page top (the fetcher's `if S in HEAD_CUT`
    # guard is optional; session-39 is the first page-top-head span since
    # the Mizan walk entered these ajz). The head needle is byte-identical
    # to END_CUT[96] — one line two roles (96's end / 97's start), asserted
    # by probe_s97_mizan_head before wiring. 97 refs run pp.331 (97:3/4)
    # through p.335 (97:4); the Bayyinah head "( سورة البينة مدنية وهي ثمان
    # آيات )" sits at char 961 of p.335 MID-PAGE (probe_s97_mizan_head.py,
    # 2026-12-13, print count 8 = Tanzil surah-98) — span pp.330-335 with
    # END_CUT at the Bayyinah head (mid-page tail of the 97 pericope before
    # it is kept); NEXT_OPENER (98,1) belt-and-suspenders. BOTH needles
    # count=1 in the pp.330-335 blob (probe output, 2026-12-13).
    97: [(20, 330, 335)],
    # Surah 98 (al-bayyinah, 8 ayat): head "( سورة البينة مدنية وهي ثمان
    # آيات )" verified at char 961 of vol 20 p.335 MID-PAGE (session-39
    # evidence, probe_s97_mizan_head.py located it via END_CUT[97]; print
    # count 8 = Tanzil substrate; probe_s98_mizan_head.py re-verified
    # 2026-12-14) — the needle is byte-identical to END_CUT[97]: one line
    # two roles (97's end / 98's start), asserted before wiring. Because
    # the head sits MID-PAGE with the 97 tail preceding it on p.335, this
    # is NOT the 97 page-top-head class: HEAD_CUT[98] IS wired (keep-FROM).
    # 98 refs run p.336 (98:1) through p.341 (98:7); the Zalzalah head
    # "( سورة الزلزال مدنية وهي ثمان آيات )" sits at char 1333 of p.341
    # MID-PAGE (probe_s98_mizan_head.py, 2026-12-14, print count 8 = Tanzil
    # surah-99; the print titles it الزلزال — extracted, never typed) —
    # span pp.335-341 with END_CUT at the Zalzalah head (mid-page tail of
    # the 98 pericope before it is kept); NEXT_OPENER (99,1) belt-and-
    # suspenders. BOTH needles count=1 in the pp.335-341 blob (probe
    # output, 2026-12-14).
    98: [(20, 335, 341)],
    # Surah 99 (al-zalzalah, 8 ayat): head "( سورة الزلزال مدنية وهي ثمان
    # آيات )" verified at char 1333 of vol 20 p.341 MID-PAGE (session-40
    # evidence, probe_s98_mizan_head.py located it via END_CUT[98]; print
    # count 8 = Tanzil substrate; probe_s99_mizan_head.py re-verified
    # 2026-12-14) — the needle is byte-identical to END_CUT[98]: one line
    # two roles (98's end / 99's start), asserted before wiring. Because
    # the head sits MID-PAGE with the 98 tail preceding it on p.341, this
    # is the 98 mid-page-head class: HEAD_CUT[99] IS wired (keep-FROM).
    # 99 refs run p.342 (99:1-6) through p.344 (99:1-8 surfaced); the
    # Adiyat head "( سورة العاديات مدنية وهي إحدى عشرة آية )" sits at char
    # 1563 of p.344 MID-PAGE (probe_s99_mizan_head.py, 2026-12-14, print
    # count 11 = Tanzil surah-100; NOTE the print titles Al-Adiyat مدنية —
    # an upstream print anomaly, informational only: standard view Makkan,
    # count 11 agrees — extracted, never typed) — span pp.341-344 with
    # END_CUT at the Adiyat head (mid-page tail of the 99 pericope before
    # it is kept); NEXT_OPENER (100,1) belt-and-suspenders. BOTH needles
    # count=1 in the pp.341-344 blob (probe output, 2026-12-14).
    99: [(20, 341, 344)],
    # Surah 100 (al-adiyat, 11 ayat): head "( سورة العاديات مدنية وهي إحدى
    # عشرة آية )" verified at char 1563 of vol 20 p.344 MID-PAGE (session-41
    # evidence, probe_s99_mizan_head.py located it via END_CUT[99]; print
    # count 11 = Tanzil substrate; NOTE the print titles Al-Adiyat مدنية —
    # an upstream print anomaly, informational only: standard view Makkan,
    # count 11 agrees — extracted, never typed; probe_s100_mizan_head.py
    # re-verified 2026-12-14) — the needle is byte-identical to END_CUT[99]:
    # one line two roles (99's end / 100's start), asserted before wiring.
    # Because the head sits MID-PAGE with the 99:8 tail preceding it on
    # p.344, HEAD_CUT[100] IS wired (keep-FROM). 100 refs run p.345
    # (100:1-3) through p.348 (100:9 surfaced); the Qari'ah head
    # "( سورة القارعة مكية وهي إحدى عشرة آية )" sits at char 412 of p.348
    # MID-PAGE (probe_s100_mizan_head.py, 2026-12-14, print count 11 =
    # Tanzil surah-101 — extracted, never typed) — span pp.344-348 with
    # END_CUT at the Qari'ah head (mid-page tail of the 100 pericope before
    # it is kept); NEXT_OPENER (101,1) belt-and-suspenders. BOTH needles
    # count=1 in the pp.344-348 blob (probe output, 2026-12-14).
    100: [(20, 344, 348)],
    # Surah 101 (al-qari'ah, 11 ayat): head "( سورة القارعة مكية وهي إحدى
    # عشرة آية )" verified at char 412 of vol 20 p.348 MID-PAGE (session-42
    # evidence, probe_s100_mizan_head.py located it via END_CUT[100];
    # print count 11 = Tanzil substrate; probe_s101_mizan_head.py
    # re-verified 2026-12-14) — the needle is byte-identical to END_CUT[100]:
    # one line two roles (100's end / 101's start), asserted before wiring.
    # Because the head sits MID-PAGE with the 100:11 tail preceding it on
    # p.348, HEAD_CUT[101] IS wired (keep-FROM). 101 refs run p.348
    # (101:2-3) through p.350 (101:5/8/9 surfaced before the cut); the
    # Takathur head "( سورة التكاثر مكية وهي ثمان آيات )" sits at char 761
    # of p.350 MID-PAGE (probe_s101_mizan_head.py, 2026-12-14, print count 8
    # = Tanzil surah-102 — extracted, never typed) — span pp.348-350 with
    # END_CUT at the Takathur head (mid-page tail of the 101 pericope before
    # it is kept); NEXT_OPENER (102,1) belt-and-suspenders. BOTH needles
    # count=1 in the pp.348-350 blob (probe output, 2026-12-14).
    101: [(20, 348, 350)],
    # Surah 102 (at-takathur, 8 ayat): head "( سورة التكاثر مكية وهي ثمان
    # آيات )" verified at char 761 of vol 20 p.350 MID-PAGE (session-43
    # evidence, probe_s101_mizan_head.py located it via END_CUT[101];
    # print count 8 = Tanzil substrate; probe_s102_mizan_head.py
    # re-verified 2026-12-14) — the needle is byte-identical to END_CUT[101]:
    # one line two roles (101's end / 102's start), asserted before wiring.
    # Because the head sits MID-PAGE with the 101:11 tail preceding it on
    # p.350, HEAD_CUT[102] IS wired (keep-FROM). 102 refs run p.351
    # (102:1-6) through p.353 (102:5/7 surfaced); the 'Asr head
    # "( سورة العصر مكية وهي ثلاث آيات )" sits at char 789 of p.355
    # MID-PAGE (probe_s102_mizan_head.py, 2026-12-14, print count 3 =
    # Tanzil surah-103 — extracted, never typed) — span pp.350-355 with
    # END_CUT at the 'Asr head (mid-page tail of the 102 pericope before it
    # is kept); NEXT_OPENER (103,1) belt-and-suspenders. BOTH needles
    # count=1 in the pp.350-355 blob (probe output, 2026-12-14).
    102: [(20, 350, 355)],
    # Surah 103 (al-'asr, 3 ayat): head "( سورة العصر مكية وهي ثلاث آيات )"
    # verified at char 789 of vol 20 p.355 MID-PAGE (session-44 evidence,
    # probe_s102_mizan_head.py located it via END_CUT[102]; print count 3 =
    # Tanzil substrate; probe_s103_mizan_head.py re-verified 2026-12-14) —
    # the needle is byte-identical to END_CUT[102]: one line two roles
    # (102's end / 103's start), asserted before wiring. Because the head
    # sits MID-PAGE with the 102:8 tail preceding it on p.355,
    # HEAD_CUT[103] IS wired (keep-FROM). 103 refs run p.355 (103:1)
    # through p.357 (103:2/3); the Humazah head "( سورة الهمزة مكية وهي تسع
    # آيات )" sits MID-PAGE on p.358 (probe_s103_mizan_head.py,
    # 2026-12-14, print count 9 = Tanzil surah-104 — extracted, never
    # typed) — span pp.355-358 with END_CUT at the Humazah head (mid-page
    # tail of the 103 pericope before it is kept); NEXT_OPENER (104,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.355-358 blob
    # (probe output, 2026-12-14).
    103: [(20, 355, 358)],
    # Surah 104 (al-humazah, 9 ayat): head "( سورة الهمزة مكية وهي تسع
    # آيات )" verified MID-PAGE on vol 20 p.358 (session-45 evidence,
    # probe_s103_mizan_head.py located it via END_CUT[103]; print count 9 =
    # Tanzil substrate; probe_s104_mizan_head.py re-verified 2026-12-14 at
    # char 493) — the needle is byte-identical to END_CUT[103]: one line
    # two roles (103's end / 104's start), asserted before wiring. Because
    # the head sits MID-PAGE with the 103 tail preceding it on p.358,
    # HEAD_CUT[104] IS wired (keep-FROM). 104 refs run p.358 (104:1)
    # through p.360 (104:8/9 surfaced); the Fil head "( سورة الفيل مكية
    # وهي خمس آيات )" sits at char 386 of p.361 MID-PAGE
    # (probe_s104_mizan_head.py, 2026-12-14, print count 5 = Tanzil
    # surah-105 — extracted, never typed) — span pp.358-361 with END_CUT
    # at the Fil head (mid-page tail of the 104 pericope before it is
    # kept); NEXT_OPENER (105,1) belt-and-suspenders. BOTH needles count=1
    # in the pp.358-361 blob (probe output, 2026-12-14).
    104: [(20, 358, 361)],
    # Surah 105 (al-fil, 5 ayat): head "( سورة الفيل مكية وهي خمس آيات )"
    # verified at char 386 of vol 20 p.361 MID-PAGE (session-46 evidence,
    # probe_s104_mizan_head.py located it via END_CUT[104]; print count 5 =
    # Tanzil substrate; probe_mizan_generic.py re-verified 2026-12-14) —
    # the needle is byte-identical to END_CUT[104]: one line two roles
    # (104's end / 105's start), asserted before wiring. Because the head
    # sits MID-PAGE with the 104 tail preceding it on p.361, HEAD_CUT[105]
    # IS wired (keep-FROM). 105 refs run p.361 (105:1/2) through p.362
    # (105:2-5 surfaced); the Quraysh head "( سورة قريش ..." sits MID-PAGE
    # on p.364 (probe_mizan_generic.py, 2026-12-14, print count 4 = Tanzil
    # surah-106 — extracted, never typed) — span pp.361-364 with END_CUT
    # at the Quraysh head (mid-page tail of the 105 pericope before it is
    # kept); NEXT_OPENER (106,1) belt-and-suspenders. BOTH needles count=1
    # in the pp.361-364 blob (probe output, 2026-12-14).
    105: [(20, 361, 364)],
    # Surah 106 (quraysh, 4 ayat): head "( سورة قريش مكية وهي أربع آيات )"
    # verified at char 107 of vol 20 p.364 MID-PAGE (session-47 evidence,
    # probe_mizan_generic.py located it via END_CUT[105]; print count 4 =
    # Tanzil substrate; probe_mizan_generic.py re-verified 2026-12-14 for
    # surah 106) — the needle is byte-identical to END_CUT[105]: one line
    # two roles (105's end / 106's start), asserted before wiring. Because
    # the head sits MID-PAGE with the 105 tail preceding it on p.364,
    # HEAD_CUT[106] IS wired (keep-FROM). 106 refs run p.365 (106:2)
    # through p.367 (106:1-4 surfaced); the Ma'un head "( سورة الماعون
    # مكية وهي سبع آيات )" sits at char 785 of p.367 MID-PAGE
    # (probe_mizan_generic.py, 2026-12-14, print count 7 = Tanzil surah-107
    # — extracted, never typed) — span pp.364-367 with END_CUT at the
    # Ma'un head (mid-page tail of the 106 pericope before it is kept);
    # NEXT_OPENER (107,1) belt-and-suspenders. BOTH needles count=1 in the
    # pp.364-367 blob (probe output, 2026-12-14).
    106: [(20, 364, 367)],
    # Surah 107 (maun, 7 ayat): head "( سورة الماعون مدنية أو مكية وهي سبع
    # آيات )" verified at char 785 of vol 20 p.367 MID-PAGE (session-48
    # evidence, probe_mizan_generic.py located it via END_CUT[106]; print
    # count 7 = Tanzil substrate — note the print says 'مدنية أو مكية',
    # revelation place disputed in this print, ayah count still agrees;
    # probe_mizan_generic.py re-verified 2026-12-15 for surah 107) — the
    # needle is byte-identical to END_CUT[106]: one line two roles (106's
    # end / 107's start), asserted before wiring. Because the head sits
    # MID-PAGE with the 106 tail preceding it on p.367, HEAD_CUT[107] IS
    # wired (keep-FROM). 107 refs run p.368 (107:1/2/5/7) through p.369
    # (107:5/7); the Kawthar head "( سورة الكوثر مكية وهي ثلاث آيات )" sits
    # at char 1457 of p.369 MID-PAGE (probe_mizan_generic.py, 2026-12-15,
    # print count 3 = Tanzil surah-108 — extracted, never typed) — span
    # pp.367-369 with END_CUT at the Kawthar head (mid-page tail of the
    # 107 pericope before it is kept); NEXT_OPENER (108,1)
    # belt-and-suspenders. BOTH needles count=1 in the pp.367-369 blob
    # (probe output, 2026-12-15).
    107: [(20, 367, 369)],
    # Surah 108 (kawthar, 3 ayat): head "( سورة الكوثر مكية وهي ثلاث آيات )"
    # verified at char 1457 of vol 20 p.369 MID-PAGE (session-49 evidence,
    # probe_mizan_generic.py located it via END_CUT[107]; print count 3 =
    # Tanzil substrate; probe_mizan_generic.py re-verified 2026-12-15 for
    # surah 108) — the needle is byte-identical to END_CUT[107]: one line
    # two roles (107's end / 108's start), asserted before wiring. Because
    # the head sits MID-PAGE with the 107 tail preceding it on p.369,
    # HEAD_CUT[108] IS wired (keep-FROM). 108 refs run p.370 (108:1/108:3)
    # through p.373 (108:1/108:3); the Kafirun head "( سورة الكافرون مكية
    # وهي ست آيات )" sits at char 648 of p.373 MID-PAGE
    # (probe_mizan_generic.py, 2026-12-15, print count 6 = Tanzil surah-109
    # — extracted, never typed) — span pp.369-373 with END_CUT at the
    # Kafirun head (mid-page tail of the 108 pericope before it is kept);
    # NEXT_OPENER (109,1) belt-and-suspenders. BOTH needles count=1 in the
    # pp.369-373 blob (probe output, 2026-12-15).
    108: [(20, 369, 373)],
    # Surah 109 (kafirun, 6 ayat): head "( سورة الكافرون مكية وهي ست آيات )"
    # verified at char 648 of vol 20 p.373 MID-PAGE (session-50 evidence,
    # probe_mizan_generic.py located it via END_CUT[108]; print count 6 =
    # Tanzil substrate; probe_mizan_generic.py re-verified 2026-12-15 for
    # surah 109) — the needle is byte-identical to END_CUT[108]: one line
    # two roles (108's end / 109's start), asserted before wiring. Because
    # the head sits MID-PAGE with the 108 tail preceding it on p.373,
    # HEAD_CUT[109] IS wired (keep-FROM). 109 refs run p.373 (109:1/109:2)
    # through p.375 (109:3/109:4); the Nasr head "( سورة النصر مدنية وهي
    # ثلاث آيات )" sits at CHAR 0 of p.376 PAGE-TOP (probe_mizan_generic.py,
    # 2026-12-15, print count 3 = Tanzil surah-110 — extracted, never typed;
    # the print titles Nasr مدنية here — a per-print apparatus difference
    # vs Qummi's makkiyya+[مَدَنِيَّةٌ] bracket form, documented) — span
    # pp.373-376 with END_CUT at the Nasr head (the char-0 position means
    # the cut fires at the page top, nothing of p.376 precedes it);
    # NEXT_OPENER (110,1) belt-and-suspenders. BOTH needles count=1 in the
    # pp.373-376 blob (probe output, 2026-12-15).
    109: [(20, 373, 376)],
    # Surah 110 (nasr, 3 ayat): head "( سورة النصر مدنية وهي ثلاث آيات )"
    # verified at CHAR 0 of vol 20 p.376 PAGE-TOP (session-51 evidence,
    # probe_mizan_generic.py located it via END_CUT[109]; print count 3 =
    # Tanzil substrate; probe_mizan_generic.py re-verified 2026-12-15 for
    # surah 110; the print titles Nasr مدنية — per-print apparatus
    # difference vs Qummi's makkiyya+[مَدَنِيَّةٌ] bracket form,
    # documented) — the needle is byte-identical to END_CUT[109]: one line
    # two roles (109's end / 110's start), asserted before wiring. The
    # char-0 position means the span STARTS at the p.376 page top (nothing
    # precedes the head). 110 refs run p.376 (110:1/110:2) through p.378
    # (110:1); the تبت head "( سورة تبت مكية وهي خمس آيات )" sits at char
    # 1283 of p.383 MID-PAGE (probe_mizan_generic.py, 2026-12-15, print
    # count 5 = Tanzil surah-111 — extracted, never typed; the Mizan print
    # titles surah-111 تبت "Perish" — the THIRD print title variant after
    # Qummi's اللَّهَب and Majma's المسد, documented) — span pp.376-383
    # with END_CUT at the تبت head (mid-page tail of the 110 pericope
    # before it is kept); NEXT_OPENER (111,1) belt-and-suspenders. BOTH
    # needles count=1 in the pp.376-383 blob (probe output, 2026-12-15).
    110: [(20, 376, 383)],
    # session 53 (2026-12-15): HEAD_CUT[111] = '( سورة تبت' — the تبت
    # head sits MID-p.383 char 1283 with the 110 tail preceding
    # (byte-identical to END_CUT[110] one line two roles — asserted before
    # wiring); the Mizan print titles surah-111 تبت — the THIRD print
    # title variant for surah-111 (Qummi اللَّهَب / Majma المسد / Mizan
    # تبت), all extracted byte-exactly, documented. 111 refs run p.384
    # (111:1/111:2/111:3) through p.385 (111:3/111:4/111:5), plus
    # pp.386-387 discussion tails (111:1 p.386, 111:4 p.387);
    # END_CUT[111] = '( سورة الإخلاص' MID-PAGE on p.387 @char 172 ->
    # span pp.383-387 with END_CUT at the Ikhlas head; BOTH needles
    # count=1 in the pp.383-387 blob (probe output, 2026-12-15).
    111: [(20, 383, 387)],
    # session 54 (2026-12-15): HEAD_CUT[112] = '( سورة الإخلاص' — the
    # Ikhlas head sits MID-p.387 char 172 with the 111 (تبت) tail preceding
    # (byte-identical to END_CUT[111] one line two roles — asserted before
    # wiring); the Mizan print counts 112 as 4 آيات — AGREES with the
    # Tanzil substrate. 112 refs run p.387 (112:1) through p.388
    # (112:2/112:3), plus p.390 discussion tail (112:1);
    # END_CUT[112] = '( سورة الفلق' MID-PAGE on p.392 @char 109 ->
    # span pp.387-392 with END_CUT at the Falaq head; BOTH needles
    # count=1 in the pp.387-392 blob (probe output, 2026-12-15).
    112: [(20, 387, 392)],
    # session 55 (2026-12-15): HEAD_CUT[113] = '( سورة الفلق' — the
    # Falaq head sits MID-p.392 char 109 with the 112 (Ikhlas) tail
    # preceding (byte-identical to END_CUT[112] one line two roles —
    # asserted before wiring); the Mizan print counts 113 as 5 آيات —
    # AGREES with the Tanzil substrate. 113 refs run p.392 (113:1/113:2/
    # 113:3) through p.393 (113:4/113:5);
    # END_CUT[113] = '( سورة الناس' MID-PAGE on p.395 @char 712 ->
    # span pp.392-395 with END_CUT at the Nas head; BOTH needles
    # count=1 in the pp.392-395 blob (probe output, 2026-12-15).
    113: [(20, 392, 395)],
    # session 56 (2026-12-15): LAST-SURAH class. HEAD_CUT[114] = '(
    # سورة الناس' — the Nas head sits MID-p.395 char 712 with the 113
    # (Falaq) tail preceding (byte-identical to END_CUT[113] one line two
    # roles — asserted before wiring); the Mizan print line extracted
    # verbatim reads '( سورة الناس مدنية وهي ست آيات )' — the توضيح-form
    # print titles Nas مدنية (the revelation-place dispute documented IN
    # THE PRINT, matching Majma's توضيح on p.867; api.quran.com metadata
    # says Meccan, agreeing with the head-line مكية forms of BOTH prints
    # — all extracted byte-exactly and documented); the Mizan print counts
    # 114 as 6 آيات — AGREES with the Tanzil substrate. 114 refs run
    # p.396 (114:1) through p.397 (114:4/114:5); p.398 carries the closing
    # waswas-hadith (the 114:4 theme — part of the pericope) and ends with
    # the COLOPHON;
    # END_CUT[114] = the COLOPHON formula (extracted 'تم الكتاب والحمد
    # لله…' needle MID-p.398 @663 — the author's completion note, 23
    # Ramadan 392 AH) -> span pp.395-398 with END_CUT at the colophon;
    # NO NEXT_OPENER[114] (no surah 115 — the documented NO-19-entry
    # precedent shows entries may be absent by design); BOTH needles
    # count=1 in the pp.395-398 blob (probe output, 2026-12-15).
    114: [(20, 395, 398)],
    # session 57 (2026-12-15): the FIRST post-tail gap-fill surah. The
    # FIRST TWO-TUPLE span in this dict: the Ma'idah tafsir runs vol 5
    # pp.156-401 (the interleaved Mizan essay structure — the established
    # precedent; the essay territory between the verse discussions is part
    # of the pericope) + vol 6 pp.1-377 (the 5:55 wilayah / 5:67 balagh /
    # 5:114 ma'ida-table / 5:118 discussions). HEAD_CUT[5] = the QUOTED
    # apparatus head '\u00ab \u0633\u0648\u0631\u0629 \u0627\u0644\u0645\u0627\u0626\u062f\u0629 \u0645\u062f\u0646\u064a\u0629 \u0648\u0647\u064a \u0645\u0627\u0626\u0629 \u0648\u0639\u0634\u0631\u0648\u0646 \u0622\u064a\u0629 \u00bb' — a NEW head-form class (« » not
    # parens; print count مائة وعشرون آية = 120 = Tanzil surah-5, agrees;
    # the head says مدنية = api.quran.com) — the head sits MID-vol5-p.156
    # at char 508 with the 4:176 tail preceding -> keep-FROM; the head-line
    # count=1 in the pp.156-401 + 1-377 blob. NO END_CUT: no An'am head
    # inside the span (surah 6 starts in Mizan vol 7, cross-volume) — the
    # vol-tail completion note '(تم والحمد لله)' on vol 6 p.377 replaces
    # the next-head bound (the surah-114 structural-boundary class); vol 6
    # p.378 = blank-page note, p.379 = الفهرس, vol 5 p.402 = فهرس.
    5: [(5, 156, 401), (6, 1, 377)],
    # Surah 55 (ar-Rahman, 78 ayahs): head "( سورة الرحمن مكية ، أو مدنية وهي
    # ثمان وسبعون آية )" verified at char 744 of vol 19 p.92 (2026-12-05 — the
    # print itself hedges مكية ، أو مدنية; the head portion of p.92 is still
    # an-Najm tail + بحث apparatus, hence HEAD_CUT; pp.92-93 are the opener
    # (N)-style group blocks, structurally uncapturable by QUOTE_RE — 55:1-4
    # anchor later via « » re-quotes). p.114's head portion is still Rahman
    # 55:70-area discussion (انطباق الآية ... إبهام) and the al-Waqi'ah head
    # "( سورة الواقعة مكية ، وهي ست وتسعون آية )" sits mid-page — span ends at
    # 114 with END_CUT at the Waqi'ah head so the Rahman tail is KEPT and no
    # Waqi'ah text leaks; hard cut at the first 56:1 anchor as
    # belt-and-suspenders. Locator caveat fired here as documented: p.94
    # contains "سورة الرحمن" as a CROSS-REFERENCE inside 55:1 tafsil (not a
    # head); bracketed by max_ref walk 19/89 (54,48) -> 19/92 (head, no
    # matchable quotes) -> 19/93 (55,13) -> 19/111 (55,78 بحث) -> 19/114
    # (Waqi'ah head) -> 19/115 (56,3).
    55: [(19, 92, 114)],
    # Surah 6 (al-An'am) TARGET-RANGE span 6:74-90 (17 ingested-target verses):
    # al-An'am commentary runs through eshia vol 7 of book 12016 (vol 6 =
    # Baqarah 2:120-242 region — verified: v6 pp.270-276 host text is the
    # 2:126-129 prayer discussion; the Ma'idah quotes seen on v6 pp.36/50/
    # 110/146 are CROSS-REFERENCES inside Baqarah discussions, Tanzil-grep
    # identified). vol 7 anchor walk (2026-12-07): 6:2 hit p.10 -> 6:19-20
    # p.40 -> 6:52-53 p.100 -> 6:60-62 p.130 -> 6:71 p.144 -> 6:74 FIRST hit
    # p.165 (len 39; pp.164/166/167 probed) -> 6:75-76 p.172 -> 6:80 p.192
    # (star/moon/sun story) -> 6:82-83 pp.200-204 (تِلْكَ حُجَّتُنا) -> بحث
    # pages 208-232 -> 6:87 p.248 -> 6:87/89/90 p.256 -> 6:88/90 p.260 ->
    # بحث p.264 -> 6:91/93 FIRST hits p.268 (lens 36/45/92) — span ends 267,
    # one page before the 6:91 Jewish-request discussion. Targets are only
    # 74-90 (ingested_targets), so the p.165 head portion (6:73 tail) cannot
    # produce an ayah segment; no HEAD_CUT needed, no END_CUT needed (p.267
    # still inside the 6:90 بحث per the anchor map).
    6: [(7, 165, 267)],
    # Surah 9 (At-Tawbah/Bara'a, 129 ayahs; dataset target = 9:114 only):
    # located 2026-12-08 against the print's own apparatus. The vol-9 فهرست
    # (served at out-of-range page 700/9999) lists "سورة التوبة ... 184" بحث
    # entries and the Anfal martyrs list at 34 — but the SECTION ITSELF opens
    # earlier: vol 9 p.146 carries the section opener "( بيان ) الآيات مفتتح
    # قبيل من الآيات سموها سورة التوبة أو سورة البراءة" with max8=0 on that
    # page (Anfal commentary ends by p.145; p.100-141 max8 44-73 with Tawbah
    # cross-ref quotes — the locator's earlier vol7/vol8 9-anchor islands were
    # the documented cross-reference false-positive class). Span end: content
    # ends at p.414 (max9=129 — 9:129 discussion through p.414); p.415 is the
    # volume's فهرست page ("٤ فهرس أسماء شهداء بدر تاريخي وروائي ٣٤ سورة التوبة
    # ١ ـ ١٦ ..."); Yunus opens vol 10 (its فهرست shows Hud بحثs), so no
    # Yunus head sits inside the blob — hard cut at 10:1 kept as
    # belt-and-suspenders. 9:114 anchor verified in the linear walk:
    # p.396 (112) -> p.398 9:114 HIT (quote len 40) -> p.400 (118) ->
    # p.404 (123) -> p.406 9:113 HIT (len 79, the print discusses 9:113 after
    # 9:114 — anchor-number-ordered bracketing handles the inversion) ->
    # p.412-414 (129).
    9: [(9, 146, 414)],
    # Surah 19 (Maryam, 98 ayahs): head "( سورة مريم مكية وهي ثمان وتسعون آية )"
    # verified at the TOP of vol 14 p.5 (2026-12-08; the print's own ayah count
    # 98 matches Tanzil). The opener group block ( بسم الله الرحمن الرحيم.
    # كهيعص ... ١٥) is the documented unbracketable-by-QUOTE_RE class (every
    # close point is the '(' of the next (N) marker), so 19:1-15 anchor only
    # via later « » re-quotes or the flagged merged path; ( بيان ) غرض السورة
    # at p.6, كهيعص discussion p.7, 19:65 discussion p.85 (probe). End: p.117
    # is the last Maryam page (19:96/97 discussion; refs walk 115 (19,91) ->
    # 116 (19,96) -> 117 (19,97)); p.118 carries the Taha head
    # "( سورة طه مكية وهي مائة وخمس وثلاثون آية )" (135 = Kufan count, print
    # verified) so the span ends at 117 with the Taha head page OUTSIDE —
    # no END_CUT needed. NO NEXT_OPENER hard cut: 20:1 is the single word
    # 'طه' (2 folded chars) and next_opener_pos tests `ay in q` on EVERY
    # matched quote — the first quote containing any ط→ه letter sequence
    # fires it (observed 2026-12-08: p.14:91's Dahr 76:22 cross-quote
    # "شَراباً طَهُوراً" fired the cut at blob char 151631, chopping pages
    # 91-117 and turning 19:76-98 into merged flags; root-caused and
    # removed). The cut is enforced STRUCTURALLY by the span end, same as
    # Fatihah's Baqarah opener. Volume map: vol 13 = Isra (17)
    # + Kahf (18) ending 18:110-area p.405; vol 14 opens with Maryam.
    # Locator caveat fired (documented class): the stride locator returned
    # vol13 p.190 = a philosophical discussion quoting A'raf 7:58 / An'am
    # 6:19 / Rum 30:30 / Abasa 80:20 with NO 'مريم' on the page — ref-order
    # bisect false positive on cross-quotes, discarded; volume identified
    # instead by content walk (v14 p.85 = 19:65 رب السماوات discussion,
    # v14 p.165 = Taha 20:63).
    19: [(14, 5, 117)],
    # Surah 2 (Baqarah) TARGET-RANGE span 2:1-141 (55 ingested-target verses):
    # located 2026-12-08 (session 13). Volume map CORRECTED: vols 1-2 of eshia
    # 12016 carry Baqarah (vol 1 = 2:1-~182, vol 2 = 2:183-286: v2 p.5 = the
    # 2:183-185 fasting discussion, v2 p.305 = 2:264, v2 p.405 = 2:269-273;
    # vols 3-6 = Aal-Imran/Nisa/Ma'idah/Ma'idah-tail by content probes). The
    # session-10 side-note "vol 6 = Baqarah 2:120-242" was a misread of
    # cross-quote-dense Ma'idah pages (the 2:126-129 prayers quoted there are
    # cross-references) — the al-An'am fill itself (vol 7, verified 17/17) is
    # unaffected; v6's fitra/Jafar-sermon pages are Ma'idah commentary.
    # Span: head "( سورة البقرة وهي مأتان وست وثمانون آية )" verified at the
    # TOP of vol 1 p.43 (2026-12-05, Fatihah session; Fatihah بحثs end on
    # p.42, so no HEAD_CUT needed). Ayah walk (2026-12-08): 2:134/2:141
    # needles @ p.298, 2:130-134 @ p.299, بيان 2:130 @ p.300, 2:131 @
    # pp.302-303, 2:132 @ p.305, 2:133-141 group block @ p.309, 2:135 @
    # p.310, 2:136 @ p.311, 2:137-138 @ p.312, 2:139-140 @ p.313, 2:141 tail
    # @ p.314; 2:142 ("سيقول السفهاء") FIRST needle hit @ p.315 — span ends
    # at 314 with the qibla discussion starting mid-volume, no END_CUT
    # needed. NO NEXT_OPENER hard cut: 3:1 is 'الم' (3 folded chars) — the
    # degenerate-opener class (see SPANS[19]: 20:1 'طه' fired on a Dahr
    # cross-quote; ay-in-q matches any quote containing the letters in
    # sequence); cut enforced STRUCTURALLY by the span end (Fatihah
    # precedent). The 2:1-5 opener group block ( بسم الله الرحمن الرحيم الم
    # ... ) is the documented unbracketable-by-QUOTE_RE class, so 2:1-5
    # anchor only via later « » re-quotes or the flagged merged path.
    2: [(1, 43, 314)],
    # session 58 (2026-12-16): surah-7 Al-A'raf, scope 1-100 (the surah-6
    # partial-scope precedent). The A'raf tafsir for the 1-100 scope runs
    # vol 8 pp.5-204 (the interleaved Mizan essay structure; the 7:100-102
    # group discussion ends p.204 — p.202 max ref 100, p.203 max 101,
    # p.204 max 102; p.205 opens the 101-103 territory). vol 8 pp.1-4 are
    # blank (بدون متن) — the section opens naturally at p.5. HEAD_CUT[7] =
    # the ARABIC-INDIC numeral head '(\u0667) \u0633\u0648\u0631\u0629 \u0627\u0644\u0623\u0639\u0631\u0627\u0641 \u0645\u0643\u064a\u0629 \u0648\u0647\u064a \u0645\u0627\u0626\u062a\u0627 \u0648\u0633\u062a\u0629 \u0622\u064a\u0629 (\u0662\u0660\u0666)' — a NEW head-form
    # class (٧ in parens, not the western-digit parens of Majma or the
    # BARE/QUOTED forms; print count مائتا وستة آية (٢٠٦) = 206 = Tanzil —
    # agrees; the head says مكية = api.quran.com) — keep-FROM
    # belt-and-suspenders (the s114 page-top class; only the section
    # basmala precedes at char 23). NO END_CUT / NO NEXT_OPENER: the
    # surah-6 partial-scope precedent — the span pages ARE the bound; NO
    # AYAH_COUNTS[7] (print count agrees — no quirk-gate entry).
    7: [(8, 5, 204)],
}

NEXT_OPENER = {
    76: (77, 1),
    77: (78, 1),
    14: (15, 1),
    6: (7, 1),
    36: (37, 1),
    60: (61, 1),
    67: (68, 1),
    71: (72, 1),
    72: (73, 1),
    55: (56, 1),
    9: (10, 1),
    78: (79, 1),
    79: (80, 1),
    80: (81, 1),
    81: (82, 1),
    82: (83, 1),
    83: (84, 1),
    84: (85, 1),
    85: (86, 1),
    86: (87, 1),
    87: (88, 1),
    88: (89, 1),
    89: (90, 1),
    90: (91, 1),
    91: (92, 1),
    92: (93, 1),
    93: (94, 1),
    94: (95, 1),
    95: (96, 1),
    96: (97, 1),
    97: (98, 1),
    98: (99, 1),
    99: (100, 1),
    100: (101, 1),
    101: (102, 1),
    102: (103, 1),
    103: (104, 1),
    104: (105, 1),
    105: (106, 1),
    106: (107, 1),
    107: (108, 1),
    108: (109, 1),
    109: (110, 1),
    110: (111, 1),
    111: (112, 1),
    112: (113, 1),
    113: (114, 1),
    5: (6, 1),
    # NO 19: (20,1) entry — degenerate opener, see SPANS[19] comment.
}
AYAH_COUNTS = {1: 7, 5: 120, 14: 52, 36: 83, 60: 13, 67: 30, 71: 28, 72: 28, 55: 78,
               6: 165, 9: 129, 19: 98, 2: 286, 76: 31, 77: 50, 78: 40, 79: 46,
               80: 42, 81: 29, 82: 19, 83: 36, 84: 25, 85: 22, 86: 17, 87: 19, 88: 26, 89: 30, 90: 20, 91: 15, 92: 21, 93: 11, 94: 8, 95: 8, 96: 19, 97: 5, 98: 8, 99: 8, 100: 11, 101: 11, 102: 8, 103: 3, 104: 9, 105: 5, 106: 4, 107: 7, 108: 3, 109: 6, 110: 3, 111: 5, 112: 4, 113: 5, 114: 6}

# Opt-in deterministic blob cuts (pure string finds, applied per-surah BEFORE
# anchor scanning; never guessed — each needle is verified on the served page
# before being registered here):
#   HEAD_CUT: first occurrence of the target surah's own head line — used when
#     the span's FIRST page still carries the PREVIOUS surah's tail (al-Jinn's
#     head sits at char 343 of vol-20 p.37, whose head portion is Nuh tail).
#     The cut keeps the head onward, so ayah-1 fallback windows start at the
#     section head, not in another surah's discussion.
#   END_CUT: first occurrence of the NEXT surah's head line — used when the
#     span's LAST page carries target-surah tail content BEFORE the next
#     surah's head (al-Muzzammil's head sits at char 375 of vol-20 p.59, whose
#     head portion is Jinn 72:26-28 tail). The cut keeps everything before it,
#     so no target-surah content is lost and no next-surah text leaks.
HEAD_CUT = {
    72: "( سورة الجن مكية",
    55: "( سورة الرحمن",
    # session 23 (2026-12-10): the span's first page p.212 carries the Abasa
    # tail (80:31/80:37 refs, probe walk) up to the Takwir head at char 1013
    # (session-22 verification); keep the head onward. Same needle as
    # END_CUT[80] — one line, two roles (80's end / 81's start).
    81: "( سورة التكوير",
    # session 24 (2026-12-10): the span's first page p.222 carries the Takwir
    # tail (81:25 بحث refs, probe walk) up to the Infitar head at char 185
    # (session-23 verification of the served text); keep the head onward. Same
    # needle as END_CUT[81] — one line, two roles (81's end / 82's start).
    82: "( سورة الانفطار",
    # session 25 (2026-12-10): the span's first page p.229 carries the Infitar
    # tail (82:19 بحث refs, probe walk) up to the Mutaffifin head at char 547
    # (session-24 verification of the served text); keep the head onward. Same
    # needle as END_CUT[82] — one line, two roles (82's end / 83's start).
    83: "( سورة المطففين",
    # session 26 (2026-12-11): the span's first page p.240 carries the
    # Mutaffifin tail (83:26/29/30 refs, probe walk) up to the Inshiqaq head
    # at char 1241 (session-25 verification of the served text); keep the
    # head onward. Same needle as END_CUT[83] — one line, two roles (83's
    # end / 84's start).
    84: "( سورة الانشقاق",
    # session 27 (2026-12-11): the span's first page p.247 carries the
    # Inshiqaq tail (84:4/84:8/84:10/84:19 refs, probe walk) up to the Buruj
    # head at char 1479 (session-26 verification of the served text); keep
    # the head onward. Same needle as END_CUT[84] — one line, two roles
    # (84's end / 85's start).
    85: "( سورة البروج",
    # session 28 (2026-12-11): the span's first page p.257 carries the
    # Buruj tail (85:1/85:4 بحث refs, probe walk) up to the Tariq head at
    # char 1257 (session-27 verification of the served text); keep the
    # head onward. Same needle as END_CUT[85] — one line, two roles (85's
    # end / 86's start).
    86: "( سورة الطارق",
    # session 29 (2026-12-11): the span's first page p.263 carries the Tariq
    # tail (معاذ بن جبل hadith tail, zero surfaced 87 refs, probe walk) up to
    # the A'la head at char 114 (session-28 verification of the served text);
    # keep the head onward. Same needle as END_CUT[86] — one line, two roles
    # (86's end / 87's start); byte-identity asserted by probe_s87_mizan_head
    # before wiring. Count=1 in the pp.263-272 blob (pre-fetch gate).
    87: "( سورة الأعلى",
    # session 30 (2026-12-12): the span's first page p.272 carries the A'la
    # tail (zero surfaced 88 refs before the head, probe walk) up to the
    # Ghashiyah head at char 224 (session-29 verification of the served
    # text); keep the head onward. Same needle as END_CUT[87] — one line,
    # two roles (87's end / 88's start); byte-identity asserted by
    # probe_s88_mizan_head before wiring. Count=1 in the pp.272-277 blob
    # (pre-fetch gate).
    88: "( سورة الغاشية",
    # session 31 (2026-12-11): the span's first page p.277 carries the
    # Ghashiyah tail (zero surfaced 89 refs before the head, probe walk) up
    # to the Fajr head at char 951 (session-30 verification of the served
    # text); keep the head onward. Same needle as END_CUT[88] — one line,
    # two roles (88's end / 89's start); byte-identity asserted by
    # probe_s89_mizan_head before wiring. Count=1 in the pp.277-288 blob
    # (pre-fetch gate).
    89: "( سورة الفجر",
    # session 32 (2026-12-12): the span's first page p.288 carries the
    # Fajr tail (zero surfaced 90 refs before the head, probe walk) up
    # to the Balad head at char 444 (session-31 verification of the served
    # text); keep the head onward. Same needle as END_CUT[89] — one line,
    # two roles (89's end / 90's start); byte-identity asserted by
    # probe_s90_mizan_head before wiring. Count=1 in the pp.288-295 blob
    # (pre-fetch gate).
    90: "( سورة البلد",
    # session 33 (2026-12-13): the span's first page p.295 carries the
    # Balad tail (90:10/11/16 بحث tail, zero surfaced 91 refs before the
    # head, probe walk) up to the Shams head at char 1194 (session-32
    # verification of the served text); keep the head onward. Same needle
    # as END_CUT[90] — one line, two roles (90's end / 91's start);
    # byte-identity asserted by probe_s91_mizan_head before wiring.
    # Count=1 in the pp.295-301 blob (pre-fetch gate).
    91: "( سورة الشمس",
    # session 34 (2026-12-13): the span's first page p.301 carries the
    # Shams tail (91:14-15 tail, zero surfaced 92 refs before the head,
    # probe walk) up to the Layl head at char 694 (session-33 verification
    # of the served text); keep the head onward. Same needle as END_CUT[91]
    # — one line, two roles (91's end / 92's start); byte-identity asserted
    # by probe_s92_mizan_head before wiring. Count=1 in the pp.301-309 blob
    # (pre-fetch gate).
    92: "( سورة الليل",
    # session 35 (2026-12-13): the span's first page p.309 carries the
    # Layl tail (92:19-21 بحث tail, zero surfaced 93 refs before the head,
    # probe walk) up to the Dhuha head at char 1105 (session-34 verification
    # of the served text); keep the head onward. Same needle as END_CUT[92]
    # — one line, two roles (92's end / 93's start); byte-identity asserted
    # by probe_s93_mizan_head before wiring. Count=1 in the pp.309-313 blob
    # (pre-fetch gate).
    93: "( سورة الضحى",
    # session 36 (2026-12-13): the span's first page p.313 carries the Duhaa
    # tail (93:11 بحث tail, zero surfaced 94 refs before the head, probe
    # walk) up to the Sharh head at char 749 (session-35 verification of the
    # served text); keep the head onward. Same needle as END_CUT[93] — one
    # line, two roles (93's end / 94's start); byte-identity asserted by
    # probe_s94_mizan_head before wiring. Count=1 in the pp.313-318 blob
    # (pre-fetch gate).
    94: "( سورة ألم نشرح",
    # session 37 (2026-12-13): the span's first page p.318 carries the Sharh
    # tail (94 tail بحث, zero surfaced 95 refs before the head, probe walk)
    # up to the Tin head at char 761 (session-36 verification of the served
    # text); keep the head onward. Same needle as END_CUT[94] — one line,
    # two roles (94's end / 95's start); byte-identity asserted by
    # probe_s95_mizan_head before wiring. Count=1 in the pp.318-322 blob
    # (pre-fetch gate).
    95: "( سورة التين",
    # session 38 (2026-12-13): the span's first page p.322 carries the Tin
    # tail (95 tail بحث, zero surfaced 96 refs before the head, probe walk)
    # up to the Alaq head at char 316 (session-37 verification of the served
    # text); keep the head onward. Same needle as END_CUT[95] — one line,
    # two roles (95's end / 96's start); byte-identity asserted by
    # probe_s96_mizan_head before wiring. Count=1 in the pp.322-330 blob
    # (pre-fetch gate).
    96: "( سورة العلق",
    # Tawbah section opener on vol9 p.146 (verified on the served page
    # 2026-12-08; the print names the surah both ways in the opener itself).
    9: "( بيان ) الآيات مفتتح قبيل من الآيات سموها سورة التوبة أو سورة البراءة",
    # session 40 (2026-12-14): extracted from the served p.335 text (char
    # 961, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s98_mizan_head.py) — the full head is
    # "( سورة البينة مدنية وهي ثمان آيات )" (print count 8 = Tanzil substrate
    # count for surah 98); the p.335 occurrence is the ONLY one in the
    # pp.335-341 blob. Byte-identical to END_CUT[97] — one line two roles
    # (97's end / 98's start), asserted before wiring. Count=1 verified
    # before fetch (loud check in the pre-fetch gate); zero 98 refs before
    # the head on p.335 (leak-check clean). NOTE: this IS wired (unlike 97)
    # — the Bayyinah head sits MID-p.335 with the 97 tail preceding, the
    # opposite of 97's page-top-head class.
    98: "( سورة البينة",
    # session 41 (2026-12-14): extracted from the served p.341 text (char
    # 1333, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s99_mizan_head.py) — the full head is
    # "( سورة الزلزال مدنية وهي ثمان آيات )" (print count 8 = Tanzil substrate
    # count for surah 99); the p.341 occurrence is the ONLY one in the
    # pp.341-344 blob. Byte-identical to END_CUT[98] — one line two roles
    # (98's end / 99's start), asserted before wiring. Count=1 verified
    # before fetch (loud check in the pre-fetch gate); zero 99 refs before
    # the head on p.341 (leak-check clean).
    99: "( سورة الزلزال",
    # session 42 (2026-12-14): extracted from the served p.344 text (char
    # 1563, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s100_mizan_head.py) — the full head is
    # "( سورة العاديات مدنية وهي إحدى عشرة آية )" (print count 11 = Tanzil
    # substrate count for surah 100; NOTE the print titles Al-Adiyat مدنية —
    # an upstream print anomaly, informational only: standard view Makkan,
    # count 11 agrees — extracted, never typed); the p.344 occurrence is the
    # ONLY one in the pp.344-348 blob. Byte-identical to END_CUT[99] — one
    # line two roles (99's end / 100's start), asserted before wiring.
    # Count=1 verified before fetch (loud check in the pre-fetch gate); zero
    # 100 refs before the head on p.344 (leak-check clean).
    100: "( سورة العاديات",
    # session 43 (2026-12-14): extracted from the served p.348 text (char
    # 412, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s101_mizan_head.py) — the full head is
    # "( سورة القارعة مكية وهي إحدى عشرة آية )" (print count 11 = Tanzil
    # substrate count for surah 101, extracted, never typed); the p.348
    # occurrence is the ONLY one in the pp.348-350 blob. Byte-identical to
    # END_CUT[100] — one line two roles (100's end / 101's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 101 refs before the head on p.348 (leak-check
    # clean).
    101: "( سورة القارعة",
    # session 44 (2026-12-14): extracted from the served p.350 text (char
    # 761, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s102_mizan_head.py) — the full head is
    # "( سورة التكاثر مكية وهي ثمان آيات )" (print count 8 = Tanzil
    # substrate count for surah 102, extracted, never typed); the p.350
    # occurrence is the ONLY one in the pp.350-355 blob. Byte-identical to
    # END_CUT[101] — one line two roles (101's end / 102's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 102 refs before the head on p.350 (leak-check
    # clean).
    102: "( سورة التكاثر",
    # session 45 (2026-12-14): extracted from the served p.355 text (char
    # 789, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s103_mizan_head.py) — the full head is
    # "( سورة العصر مكية وهي ثلاث آيات )" (print count 3 = Tanzil
    # substrate count for surah 103, extracted, never typed); the p.355
    # occurrence is the ONLY one in the pp.355-358 blob. Byte-identical to
    # END_CUT[102] — one line two roles (102's end / 103's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 103 refs before the head on p.355 (leak-check
    # clean).
    103: "( سورة العصر",
    # session 46 (2026-12-14): extracted from the served p.358 text (MID-PAGE
    # boundary at char 493, probe script
    # /home/z/my-project/scripts/probe_s104_mizan_head.py) — the full head is
    # "( سورة الهمزة مكية وهي تسع آيات )" (print count 9 = Tanzil
    # substrate count for surah 104, extracted, never typed); the p.358
    # occurrence is the ONLY one in the pp.358-361 blob. Byte-identical to
    # END_CUT[103] — one line two roles (103's end / 104's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 104 refs before the head on p.358 (leak-check
    # clean).
    104: "( سورة الهمزة",
    # session 47 (2026-12-14): extracted from the served p.361 text (char
    # 386, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة الفيل مكية وهي خمس آيات )" (print count 5 = Tanzil
    # substrate count for surah 105, extracted, never typed); the p.361
    # occurrence is the ONLY one in the pp.361-364 blob. Byte-identical to
    # END_CUT[104] — one line two roles (104's end / 105's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 105 refs before the head on p.361 (leak-check
    # clean).
    105: "( سورة الفيل",
    # session 48 (2026-12-14): extracted from the served p.364 text (char
    # 107, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة قريش مكية وهي أربع آيات )" (print count 4 = Tanzil
    # substrate count for surah 106, extracted, never typed); the p.364
    # occurrence is the ONLY one in the pp.364-367 blob. Byte-identical to
    # END_CUT[105] — one line two roles (105's end / 106's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 106 refs before the head on p.364 (leak-check
    # clean).
    106: "( سورة قريش",
    # session 49 (2026-12-15): extracted from the served p.367 text (char
    # 785, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة الماعون مدنية أو مكية وهي سبع آيات )" (print count 7 = Tanzil
    # substrate count for surah 107, extracted, never typed); the p.367
    # occurrence is the ONLY one in the pp.367-369 blob. Byte-identical to
    # END_CUT[106] — one line two roles (106's end / 107's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 107 refs before the head on p.367 (leak-check
    # clean).
    107: "( سورة الماعون",
    # session 50 (2026-12-15): extracted from the served p.369 text (char
    # 1457, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة الكوثر مكية وهي ثلاث آيات )" (print count 3 = Tanzil
    # substrate count for surah 108, extracted, never typed); the p.369
    # occurrence is the ONLY one in the pp.369-373 blob. Byte-identical to
    # END_CUT[107] — one line two roles (107's end / 108's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 108 refs before the head on p.369 (leak-check
    # clean).
    108: "( سورة الكوثر",
    # session 51 (2026-12-15): extracted from the served p.373 text (char
    # 648, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة الكافرون مكية وهي ست آيات )" (print count 6 = Tanzil
    # substrate count for surah 109, extracted, never typed); the p.373
    # occurrence is the ONLY one in the pp.373-376 blob. Byte-identical to
    # END_CUT[108] — one line two roles (108's end / 109's start), asserted
    # before wiring. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 109 refs before the head on p.373 (leak-check
    # clean).
    109: "( سورة الكافرون",
    # session 52 (2026-12-15): extracted from the served p.376 text (CHAR 0,
    # PAGE-TOP boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة النصر مدنية وهي ثلاث آيات )" (print count 3 = Tanzil
    # substrate count for surah 110, extracted, never typed; the print
    # titles Nasr مدنية — per-print apparatus difference documented); the
    # p.376 occurrence is the ONLY one in the pp.376-383 blob. Byte-identical
    # to END_CUT[109] — one line two roles (109's end / 110's start),
    # asserted before wiring. Count=1 verified before fetch (loud check in
    # the pre-fetch gate); zero 110 refs before the head on p.376 — the
    # char-0 position makes this vacuous (leak-check clean).
    110: "( سورة النصر",
    # session 53 (2026-12-15): the تبت head — byte-identical to
    # END_CUT[110] one line two roles (110's end / 111's start), asserted
    # before wiring; sits MID-p.383 char 1283 with the 110 tail preceding
    # so the 111 span STARTS there (keep-FROM); count=1 in the
    # pp.383-387 blob.
    111: "( سورة تبت",
    # session 54 (2026-12-15): the Ikhlas head — byte-identical to
    # END_CUT[111] one line two roles (111's end / 112's start), asserted
    # before wiring; sits MID-p.387 char 172 with the 111 tail preceding
    # so the 112 span STARTS there (keep-FROM); count=1 in the
    # pp.387-392 blob.
    112: "( سورة الإخلاص",
    # session 55 (2026-12-15): the Falaq head — byte-identical to
    # END_CUT[112] one line two roles (112's end / 113's start), asserted
    # before wiring; sits MID-p.392 char 109 with the 112 tail preceding
    # so the 113 span STARTS there (keep-FROM); count=1 in the
    # pp.392-395 blob.
    113: "( سورة الفلق",
    # session 56 (2026-12-15): the Nas head — byte-identical to
    # END_CUT[113] one line two roles (113's end / 114's start), asserted
    # before wiring; sits MID-p.395 char 712 with the 113 tail preceding
    # so the 114 span STARTS there (keep-FROM); count=1 in the
    # pp.395-398 blob. LAST-SURAH class: no NEXT_OPENER[114] (no surah
    # 115); the END_CUT is the print's COLOPHON formula, not a next-head.
    114: "( سورة الناس",
    # session 57 (2026-12-15): the QUOTED apparatus head (« » form — a
    # NEW head-form class) — sits MID-vol5-p.156 char 508 with the 4:176
    # tail preceding so the 5 span STARTS there (keep-FROM); count=1 in
    # the pp.156-401 + 1-377 blob. NO END_CUT[5]: the vol-tail completion
    # note '(تم والحمد لله)' on vol 6 p.377 replaces the next-head bound
    # (surah 6 starts in Mizan vol 7 — cross-volume; the surah-114
    # structural-boundary class).
    5: "\u00ab \u0633\u0648\u0631\u0629 \u0627\u0644\u0645\u0627\u0626\u062f\u0629 \u0645\u062f\u0646\u064a\u0629 \u0648\u0647\u064a \u0645\u0627\u0626\u0629 \u0648\u0639\u0634\u0631\u0648\u0646 \u0622\u064a\u0629 \u00bb",
    # session 58 (2026-12-16): the ARABIC-INDIC numeral head '(٧) …' — a
    # NEW head-form class — sits at vol8 p.5 char 23 with only the section
    # basmala preceding (vol 8 pp.1-4 are blank, بدون متن) -> keep-FROM
    # belt-and-suspenders (the s114 page-top class); head-line count=1 in
    # the pp.5-204 blob. NO END_CUT[7]: the surah-6 partial-scope precedent
    # — the span pages ARE the bound (the 7:100-102 group ends p.204,
    # p.205 opens the 101-103 territory).
    7: "(\u0667) \u0633\u0648\u0631\u0629 \u0627\u0644\u0623\u0639\u0631\u0627\u0641 \u0645\u0643\u064a\u0629 \u0648\u0647\u064a \u0645\u0627\u0626\u062a\u0627 \u0648\u0633\u062a\u0629 \u0622\u064a\u0629 (\u0662\u0660\u0666)",
}














END_CUT = {
    # NOTE: this print drops the space after "(" on this head — verified on the
    # served page 2026-12-05: "(سورة المزمل مكية وهي عشرون آية)" (the print's
    # own Muzzammil ayah count: 20 — the Kufan variant; irrelevant to Jinn).
    72: "(سورة المزمل",
    55: "( سورة الواقعة",
    # verified on the served page 2026-12-10, char 1013 of vol 20 p.212,
    # count=1 in the pp.199-212 blob (extracted programmatically from the
    # served text — the print's head lines are undiacritized).
    80: "( سورة التكوير",
    # session 23 (2026-12-10): extracted from the served p.222 text — the
    # needle occurs once in the pp.212-222 blob (count verified in the
    # patcher output; the glossary word 'والانفطار' on p.223 is OUTSIDE the
    # span end page and does not match this needle prefix).
    81: "( سورة الانفطار",
    # session 24 (2026-12-10): extracted from the served p.229 text (char 547,
    # probe script /home/z/my-project/scripts/probe_s82_mizan_head.py) — the
    # full head is "( سورة المطففين مكية أو مدنية وهي ست وثلاثون آية )" (print
    # count 36 = Tanzil substrate count for surah 83); the p.230/231 occurrences
    # of المطففين are CROSS-REFERENCES inside the 83:1 discussion (no '( سورة'
    # head prefix) and sit outside the span end anyway. Count=1 in the
    # pp.222-229 blob verified before fetch (loud check below).
    82: "( سورة المطففين",
    # session 25 (2026-12-10): extracted from the served p.240 text (char 1241,
    # probe script /home/z/my-project/scripts/probe_s83_mizan_84head.py) — the
    # full head is "( سورة الانشقاق مكية وهي خمس وعشرون آية )" (print count 25
    # = Tanzil substrate count for surah 84); the p.240 occurrence is the ONLY
    # one in the pp.229-240 blob (p.241/242 occurrences are INSIDE the 84
    # section, outside the span end). Count=1 verified before fetch (loud
    # check in the pre-fetch gate).
    83: "( سورة الانشقاق",
    # session 26 (2026-12-11): extracted from the served p.247 text (char
    # 1479, probe script /home/z/my-project/scripts/probe_s84_mizan_head.py)
    # — the full head is "( سورة البروج مكية وهي اثنتان وعشرون آية )" (print
    # count 22 = Tanzil substrate count for surah 85); the p.247 occurrence
    # is the ONLY one in the pp.240-247 blob (p.248+ occurrences are INSIDE
    # the 85 section, outside the span end). Count=1 verified before fetch
    # (loud check in the pre-fetch gate).
    84: "( سورة البروج",
    # session 27 (2026-12-11): extracted from the served p.257 text (char
    # 1257, probe script /home/z/my-project/scripts/probe_s85_mizan_head.py)
    # — the full head is "( سورة الطارق مكية وهي سبع عشرة آية )" (print
    # count 17 = Tanzil substrate count for surah 86); the p.257 occurrence
    # is the ONLY one in the pp.247-258 blob (p.258+ occurrences are INSIDE
    # the 86 section, outside the span end). Count=1 verified before fetch
    # (loud check in the pre-fetch gate). The session-26 queue note's
    # "A'la head" label was a mislabel — the next head after Buruj in this
    # print is TARIQ (86), and the 86 refs begin p.258 (86:1-4).
    85: "( سورة الطارق",
    # session 28 (2026-12-11): extracted from the served p.263 text (char
    # 114, probe script /home/z/my-project/scripts/probe_s86_mizan_head.py)
    # — the full head is "( سورة الأعلى مكية وهي تسع عشرة آية )" (print
    # count 19 = Tanzil substrate count for surah 87); the p.263 occurrence
    # is the ONLY one in the pp.257-263 blob (p.264+ occurrences are INSIDE
    # the 87 section, outside the span end). Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 86 refs after the cut on
    # p.263 (leak-check clean).
    86: "( سورة الأعلى",
    # session 29 (2026-12-11): extracted from the served p.272 text (char
    # 224, probe script /home/z/my-project/scripts/probe_s87_mizan_head.py)
    # — the full head is "( سورة الغاشية مكية وهي ست وعشرون آية )" (print
    # count 26 = Tanzil substrate count for surah 88, wa-prefixed compound
    # 'ست وعشرون' parsed by the probe's extended words_count); the p.272
    # occurrence is the ONLY one in the pp.263-272 blob (p.273+ occurrences
    # are INSIDE the 88 section, outside the span end). Count=1 verified
    # before fetch (loud check in the pre-fetch gate); zero 87 refs after
    # the cut on p.272 (leak-check clean).
    87: "( سورة الغاشية",
    # session 30 (2026-12-12): extracted from the served p.277 text (char
    # 951, probe script /home/z/my-project/scripts/probe_s88_mizan_head.py)
    # — the full head is "( سورة الفجر مكية وهي ثلاثون آية )" (print count
    # 30 = Tanzil substrate count for surah 89); the p.277 occurrence is the
    # ONLY one in the pp.272-277 blob (p.278+ occurrences are INSIDE the 89
    # section, outside the span end). Count=1 verified before fetch (loud
    # check in the pre-fetch gate); zero 88 refs after the cut on p.277
    # (leak-check clean).
    88: "( سورة الفجر",
    # session 31 (2026-12-11): extracted from the served p.288 text (char
    # 444, probe script /home/z/my-project/scripts/probe_s89_mizan_head.py)
    # — the full head is "( سورة البلد مكية وهي عشرون آية )" (print count
    # 20 = Tanzil substrate count for surah 90); the p.288 occurrence is the
    # ONLY one in the pp.277-288 blob (p.289+ occurrences are INSIDE the 90
    # section, outside the span end). Count=1 verified before fetch (loud
    # check in the pre-fetch gate); zero 89 refs after the cut on p.288
    # (leak-check clean).
    89: "( سورة البلد",
    # session 32 (2026-12-12): extracted from the served p.295 text (char
    # 1194, probe script /home/z/my-project/scripts/probe_s90_mizan_head.py)
    # — the full head is "( سورة الشمس مكية وهي خمس عشرة آية )" (print count
    # 15 = Tanzil substrate count for surah 91); the p.295 occurrence is the
    # ONLY one in the pp.288-295 blob. Count=1 verified before fetch (loud
    # check in the pre-fetch gate); zero 90 refs after the cut on p.295
    # (leak-check clean).
    90: "( سورة الشمس",
    # session 33 (2026-12-13): extracted from the served p.301 text (char
    # 694, probe script /home/z/my-project/scripts/probe_s91_mizan_head.py)
    # — the full head is "( سورة الليل مكية وهي إحدى وعشرون آية )" (print
    # count 21 = Tanzil substrate count for surah 92); the p.301 occurrence
    # is the ONLY one in the pp.295-301 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 91 refs after the cut on
    # p.301 (leak-check clean).
    91: "( سورة الليل",
    # session 34 (2026-12-13): extracted from the served p.309 text (char
    # 1105, probe script /home/z/my-project/scripts/probe_s92_mizan_head.py)
    # — the full head is "( سورة الضحى مكية أو مدنية وهي إحدى عشرة آية )"
    # (print count 11 = Tanzil substrate count for surah 93); the p.309
    # occurrence is the ONLY one in the pp.301-309 blob. Count=1 verified
    # before fetch (loud check in the pre-fetch gate); zero 92 refs after
    # the cut on p.309 (leak-check clean).
    92: "( سورة الضحى",
    # session 35 (2026-12-13): extracted from the served p.313 text (char
    # 749, probe script /home/z/my-project/scripts/probe_s93_mizan_head.py)
    # — the full head is "( سورة ألم نشرح مكية أو مدنية وهي ثمان آيات )"
    # (the print's Alam-Nashrah spelling — TWO name words, the needle takes
    # both; print count 8 = Tanzil substrate count for surah 94); the p.313
    # occurrence is the ONLY one in the pp.309-313 blob. Count=1 verified
    # before fetch (loud check in the pre-fetch gate); zero 93 refs after
    # the cut on p.313 (leak-check clean).
    93: "( سورة ألم نشرح",
    # session 36 (2026-12-13): extracted from the served p.318 text (char
    # 761, probe script /home/z/my-project/scripts/probe_s94_mizan_head.py)
    # — the full head is "( سورة التين مكية وهي ثمان آيات )" (print count 8
    # = Tanzil substrate count for surah 95); the p.318 occurrence is the
    # ONLY one in the pp.313-318 blob. Count=1 verified before fetch (loud
    # check in the pre-fetch gate); zero 94 refs after the cut on p.318
    # (leak-check clean).
    94: "( سورة التين",
    # session 37 (2026-12-13): extracted from the served p.322 text (char
    # 316, probe script /home/z/my-project/scripts/probe_s95_mizan_head.py)
    # — the full head is "( سورة العلق مكية وهي تسع عشرة آية )" (print count
    # 19 = Tanzil substrate count for surah 96, wa-compound parsed); the
    # p.322 occurrence is the ONLY one in the pp.318-322 blob. Count=1
    # verified before fetch (loud check in the pre-fetch gate); zero 95 refs
    # after the cut on p.322 (leak-check clean).
    95: "( سورة العلق",
    # session 38 (2026-12-13): extracted from the served p.330 text (char 0,
    # PAGE-TOP boundary, probe script
    # /home/z/my-project/scripts/probe_s96_mizan_head.py) — the full head is
    # "( سورة القدر مكية وهي خمس آيات )" (print count 5 = Tanzil substrate
    # count for surah 97); the p.330 occurrence is the ONLY one in the
    # pp.322-330 blob. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 96 refs after the cut on p.330 (leak-check
    # clean).
    96: "( سورة القدر",
    # session 39 (2026-12-13): extracted from the served p.335 text (char
    # 961, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s97_mizan_head.py) — the full head is
    # "( سورة البينة مدنية وهي ثمان آيات )" (print count 8 = Tanzil substrate
    # count for surah 98); the p.335 occurrence is the ONLY one in the
    # pp.330-335 blob. Count=1 verified before fetch (loud check in the
    # pre-fetch gate); zero 97 refs after the cut on p.335 (leak-check
    # clean). NOTE: no HEAD_CUT[97] entry — the Qadr head sits at CHAR 0 of
    # p.330 PAGE-TOP (session-38 pinned, re-verified), so the span opens
    # directly at the head.
    97: "( سورة البينة",
    # session 40 (2026-12-14): extracted from the served p.341 text (char
    # 1333, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s98_mizan_head.py) — the full head is
    # "( سورة الزلزال مدنية وهي ثمان آيات )" (print count 8 = Tanzil
    # substrate count for surah 99; the print titles it الزلزال — extracted,
    # never typed); the p.341 occurrence is the ONLY one in the pp.335-341
    # blob. Count=1 verified before fetch (loud check in the pre-fetch
    # gate); zero 98 refs after the cut on p.341 (leak-check clean).
    98: "( سورة الزلزال",
    # session 41 (2026-12-14): extracted from the served p.344 text (char
    # 1563, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s99_mizan_head.py) — the full head is
    # "( سورة العاديات مدنية وهي إحدى عشرة آية )" (print count 11 = Tanzil
    # substrate count for surah 100; NOTE the print titles Al-Adiyat مدنية —
    # an upstream print anomaly, informational only: standard view Makkan,
    # count 11 agrees — extracted, never typed); the p.344 occurrence is the
    # ONLY one in the pp.341-344 blob. Count=1 verified before fetch (loud
    # check in the pre-fetch gate); zero 99 refs after the cut on p.344
    # (leak-check clean).
    99: "( سورة العاديات",
    # session 42 (2026-12-14): extracted from the served p.348 text (char
    # 412, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s100_mizan_head.py) — the full head is
    # "( سورة القارعة مكية وهي إحدى عشرة آية )" (print count 11 = Tanzil
    # substrate count for surah 101 — extracted, never typed); the p.348
    # occurrence is the ONLY one in the pp.344-348 blob. Count=1 verified
    # before fetch (loud check in the pre-fetch gate); zero 100 refs after
    # the cut on p.348 (leak-check clean).
    100: "( سورة القارعة",
    # session 43 (2026-12-14): extracted from the served p.350 text (char
    # 761, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s101_mizan_head.py) — the full head is
    # "( سورة التكاثر مكية وهي ثمان آيات )" (print count 8 = Tanzil substrate
    # count for surah 102 — extracted, never typed); the p.350 occurrence is
    # the ONLY one in the pp.348-350 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 101 refs after the cut on
    # p.350 (leak-check clean).
    101: "( سورة التكاثر",
    # session 44 (2026-12-14): extracted from the served p.355 text (char
    # 789, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s102_mizan_head.py) — the full head is
    # "( سورة العصر مكية وهي ثلاث آيات )" (print count 3 = Tanzil substrate
    # count for surah 103 — extracted, never typed); the p.355 occurrence is
    # the ONLY one in the pp.350-355 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 102 refs after the cut on
    # p.355 (leak-check clean).
    102: "( سورة العصر",
    # session 45 (2026-12-14): extracted from the served p.358 text (MID-PAGE
    # boundary, probe script
    # /home/z/my-project/scripts/probe_s103_mizan_head.py) — the full head is
    # "( سورة الهمزة مكية وهي تسع آيات )" (print count 9 = Tanzil substrate
    # count for surah 104 — extracted, never typed); the p.358 occurrence is
    # the ONLY one in the pp.355-358 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 103 refs after the cut on
    # p.358 (leak-check clean).
    103: "( سورة الهمزة",
    # session 46 (2026-12-14): extracted from the served p.361 text (char
    # 386, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_s104_mizan_head.py) — the full head is
    # "( سورة الفيل مكية وهي خمس آيات )" (print count 5 = Tanzil substrate
    # count for surah 105 — extracted, never typed); the p.361 occurrence is
    # the ONLY one in the pp.358-361 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 104 refs after the cut on
    # p.361 (leak-check clean).
    104: "( سورة الفيل",
    # session 47 (2026-12-14): extracted from the served p.364 text (MID-PAGE
    # boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة قريش ... )" (print count 4 = Tanzil substrate count for
    # surah 106 — extracted, never typed); the p.364 occurrence is the ONLY
    # one in the pp.361-364 blob. Count=1 verified before fetch (loud check
    # in the pre-fetch gate); zero 105 refs after the cut on p.364
    # (leak-check clean).
    105: "( سورة قريش",
    # session 48 (2026-12-14): extracted from the served p.367 text (char
    # 785, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة الماعون مكية وهي سبع آيات )" (print count 7 = Tanzil substrate
    # count for surah 107 — extracted, never typed); the p.367 occurrence is
    # the ONLY one in the pp.364-367 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 106 refs after the cut on
    # p.367 (leak-check clean).
    106: "( سورة الماعون",
    # session 49 (2026-12-15): extracted from the served p.369 text (char
    # 1457, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة الكوثر مكية وهي ثلاث آيات )" (print count 3 = Tanzil substrate
    # count for surah 108 — extracted, never typed); the p.369 occurrence is
    # the ONLY one in the pp.367-369 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 107 refs after the cut on
    # p.369 (leak-check clean).
    107: "( سورة الكوثر",
    # session 50 (2026-12-15): extracted from the served p.373 text (char
    # 648, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة الكافرون مكية وهي ست آيات )" (print count 6 = Tanzil substrate
    # count for surah 109 — extracted, never typed); the p.373 occurrence is
    # the ONLY one in the pp.369-373 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 108 refs after the cut on
    # p.373 (leak-check clean).
    108: "( سورة الكافرون",
    # session 51 (2026-12-15): extracted from the served p.376 text (CHAR 0,
    # PAGE-TOP boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة النصر مدنية وهي ثلاث آيات )" (print count 3 = Tanzil substrate
    # count for surah 110 — extracted, never typed; the print titles Nasr
    # مدنية — per-print apparatus difference vs Qummi's
    # makkiyya+[مَدَنِيَّةٌ] bracket form, documented); the p.376 occurrence
    # is the ONLY one in the pp.373-376 blob. Count=1 verified before fetch
    # (loud check in the pre-fetch gate); zero 109 refs after the cut on
    # p.376 (leak-check clean).
    109: "( سورة النصر",
    # session 52 (2026-12-15): extracted from the served p.383 text (char
    # 1283, MID-PAGE boundary, probe script
    # /home/z/my-project/scripts/probe_mizan_generic.py) — the full head is
    # "( سورة تبت مكية وهي خمس آيات )" (print count 5 = Tanzil substrate
    # count for surah 111 — extracted, never typed; the Mizan print titles
    # surah-111 تبت "Perish" — the THIRD print title variant after Qummi's
    # اللَّهَب and Majma's المسد, documented); the p.383 occurrence is the
    # ONLY one in the pp.376-383 blob. Count=1 verified before fetch (loud
    # check in the pre-fetch gate); zero 110 refs after the cut on p.383
    # (leak-check clean).
    110: "( سورة تبت",
    # session 53 (2026-12-15): the Ikhlas head sits MID-PAGE on p.387
    # @char 172 (the Mizan print counts 112 as 4 آيات — AGREES with the
    # Tanzil substrate; extracted, never typed) -> span pp.383-387 keeps
    # the تبت pericope tail before it; NEXT_OPENER (112,1)
    # belt-and-suspenders; count=1 in the pp.383-387 blob.
    111: "( سورة الإخلاص",
    # session 54 (2026-12-15): the Falaq head sits MID-PAGE on p.392
    # @char 109 (the Mizan print counts 113 as 5 آيات — AGREES with the
    # Tanzil substrate; extracted, never typed) -> span pp.387-392 keeps
    # the Ikhlas pericope tail before it; NEXT_OPENER (113,1)
    # belt-and-suspenders; count=1 in the pp.387-392 blob.
    112: "( سورة الفلق",
    # session 55 (2026-12-15): the Nas head sits MID-PAGE on p.395
    # @char 712 (the Mizan print titles surah-114 الناس مكية وهي ست آيات
    # — print count 6 = Tanzil surah-114, agrees; extracted, never typed)
    # -> span pp.392-395 keeps the Falaq pericope tail before it;
    # NEXT_OPENER (114,1) belt-and-suspenders; count=1 in the pp.392-395
    # blob.
    113: "( سورة الناس",
    # session 56 (2026-12-15): LAST-SURAH class — the END_CUT is the
    # print's COLOPHON formula (EXTRACTED from the served page, never
    # typed): the author's completion note 'تم الكتاب والحمد لله واتفق
    # الفراغ من تأليفه في ليلة القدر المباركة الثالثة والعشرين من ليالي
    # شهر رمضان من شهور سنة اثنتين وتسعين وثلاثمائة بعد الألف من الهجرة'
    # sits MID-p.398 @char 663, after the closing waswas-hadith (the
    # 114:4 theme — part of the pericope) -> span pp.395-398 keeps the
    # Nas pericope and trims the colophon; count=1 in the pp.395-398
    # blob.
    114: "\u062a\u0645 \u0627\u0644\u0643\u062a\u0627\u0628 \u0648\u0627\u0644\u062d\u0645\u062f \u0644\u0644\u0647 \u0648\u0627\u062a\u0641\u0642 \u0627\u0644\u0641\u0631\u0627\u063a \u0645\u0646 \u062a\u0623\u0644\u064a\u0641\u0647 \u0641\u064a \u0644\u064a",
}























TASHKEEL = re.compile(r"[\u064B-\u0652\u0670\u0640]")
QMARKS = re.compile(r"[\u06D6-\u06ED\u08A0-\u08FF\u08D3-\u08FF]")
CTRL = re.compile(r"[\u200B-\u200F\u202A-\u202E\u2060-\u206F\uFEFF]")
JUNK = re.compile(r"جستجوی سریع.*?اعراب گذاری", re.DOTALL)
BRACKETS = "«»﴿﴾()[]{}<>\"'.,:;!?؟،؛…ـ"

# Al-Mizan Ismailian print: ayah quotes in ( ) or «» ; ayah-number markers
# appear as a following "(١)" so the span stops before them naturally.
QUOTE_RE = re.compile(r"[«﴿(]([^«»﴿﴾()]{6,500})[»﴾)]")


def http_get(url: str, retries: int = 3) -> str:
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", errors="replace")
        except Exception:
            if k == retries - 1:
                raise
            time.sleep(1.5 * (k + 1))
    return ""


def normalize(s: str) -> str:
    s = CTRL.sub("", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def page_url(v: int, p: int) -> str:
    return f"{BASE}/{v}/{p}"


def html_to_text(html: str) -> str:
    """Same v2 extraction as Majma/Qummi: fence to td#book-page-content, drop
    sticky-menue tool chrome, strip the leading printed page number."""
    soup = BeautifulSoup(html, "html.parser")
    content = soup.find("td", id="book-page-content")
    if content is None:
        t = soup.get_text()
        i = t.find("اسم الکتاب")
        if i < 0:
            return ""
        j = t.find("اسم الکتاب", i + 10)
        seg = t[i:j] if j > 0 else t[i:]
        return normalize(JUNK.sub(" ", seg))
    for junk in content.find_all(class_="sticky-menue"):
        junk.decompose()
    seg = content.get_text(" ", strip=True)
    seg = re.sub(r"^\d{1,4}\s+", "", seg)
    return normalize(JUNK.sub(" ", seg))


def fetch_page_cached(v: int, p: int) -> str:
    PAGES.mkdir(parents=True, exist_ok=True)
    f = PAGES / f"{v}_{p:03d}.html"
    if f.exists() and f.stat().st_size > 12000:
        return f.read_text(encoding="utf-8", errors="replace")
    html = http_get(page_url(v, p))
    if len(html) > 12000:
        f.write_text(html, encoding="utf-8")
    time.sleep(SLEEP)
    return html


def page_text(v: int, p: int) -> str:
    return html_to_text(fetch_page_cached(v, p))


def mfold(s: str) -> str:
    """Aggressive folding for MATCHING ONLY (never stored)."""
    s = TASHKEEL.sub("", s)
    s = QMARKS.sub("", s)
    s = CTRL.sub("", s)
    for ch in BRACKETS:
        s = s.replace(ch, " ")
    for a in ("أ", "إ", "آ", "ٱ", "ا"):
        s = s.replace(a, "ا")
    s = s.replace("ى", "ي").replace("ة", "ه")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def tanzil_index() -> dict:
    tree = ET.parse(ROOT / "raw" / "sources" / "tanzil-quran-simple.xml")
    idx = {}
    for sura in tree.getroot().iter("sura"):
        si = int(sura.attrib["index"])
        for aya in sura.iter("aya"):
            idx[f"{si}:{int(aya.attrib['index'])}"] = mfold(aya.attrib.get("text", ""))
    return idx


def match_refs(text: str, tz: dict) -> dict:
    """All verse refs whose text appears quoted on this page (string matching).
    Same three-tier matcher as Majma; refs across the WHOLE Quran (needed for
    the next-surah cut, which matches a Hijr quote)."""
    out = {}
    for m in QUOTE_RE.finditer(text):
        q = mfold(m.group(1))
        if len(q) < 6:
            continue
        best = None
        for ref, ay in tz.items():
            if ay in q:
                ratio = len(ay) / len(q)
                if best is None or ratio > best[1]:
                    best = (ref, ratio)
            elif q in ay and len(q) >= 10:
                if best is None or best[1] < 1.0:
                    best = (ref, 1.0)
            elif len(q) >= 25 and q[:25] in ay:
                if best is None or best[1] < 1.0:
                    best = (ref, 1.0)
        if best and best[1] >= 0.55:
            s, a = best[0].split(":")
            key = (int(s), int(a))
            if key not in out or out[key][1] < best[1]:
                out[key] = (m.group(1), best[1], m.start())
    return out


def probe(v: int, p: int, tz: dict) -> dict:
    text = page_text(v, p)
    refs = match_refs(text, tz)
    maxref = max(refs.keys()) if refs else None
    return {"vol": v, "page": p, "bytes": len(text),
            "refs": sorted(refs.keys()), "max_ref": maxref, "text": text}


# ingested verses per surah: the union of verses that already have a
# per-verse substrate for ANY existing work (Sunni api.quran.com pipeline
# covers more verses than the raw/*.json verse records; e.g. surah 14 has
# 41 unit verses but only 014-041.json). Deriving from the substrate
# directories keeps Al-Mizan targets aligned with the actual unit set.
def ingested_targets() -> dict:
    targets = {}
    base = ROOT / "raw" / "sources"
    for workdir in sorted(base.glob("*")):
        tdir = workdir / "text"
        if not tdir.is_dir():
            continue
        for f in tdir.glob("*.txt"):
            m = re.match(r"^(\d{3})-(\d{3})\.txt$", f.name)
            if not m:
                continue
            s, a = int(m.group(1)), int(m.group(2))
            targets.setdefault(s, set()).add(a)
    return {s: sorted(ay) for s, ay in targets.items()}


def scan_anchors(blob: str, S: int, tz: dict) -> list:
    """All surah-S quote anchors in blob coordinates: (pos, ayah, quote_len).

    Al-Mizan groups ayahs: one paren quote can contain several consecutive
    ayahs (the tafsil then discusses the group). Every ayah fully contained
    in a quote (>=0.55 coverage ratio) is emitted as an anchor AT THE SAME
    position, so each group member's segment runs from the group quote to
    the next distinct anchor (the shared discussion text). Fragment quotes
    (quote inside one ayah, >=10 folded chars) anchor only that ayah,
    resolved deterministically: shortest containing ayah, tie -> smallest
    ayah number.
    """
    out = []
    tz_s = {ref: ay for ref, ay in tz.items() if ref.startswith(f"{S}:")}
    for m in QUOTE_RE.finditer(blob):
        q = mfold(m.group(1))
        if len(q) < 6:
            continue
        contained = []
        for ref, ay in tz_s.items():
            a_n = int(ref.split(":")[1])
            if ay in q and len(ay) / len(q) >= 0.55:
                contained.append(a_n)
        if not contained:
            frags = []
            for ref, ay in tz_s.items():
                a_n = int(ref.split(":")[1])
                if q in ay and len(q) >= 10:
                    frags.append((len(ay), a_n))
            if frags:
                contained = [min(frags)[1]]
        for a_n in sorted(set(contained)):
            out.append((m.start(), a_n, len(m.group(0))))
    out.sort()
    return out


def _fold_stream(raw: str, nospace: bool):
    """Per-char fold identical to find_folded_start's fold class.
    nospace=True additionally drops whitespace and digit chars from the
    stream (2026-12-08 lesson: the Ismailian print's transcription inserts
    spacing divergence inside words, e.g. 2:135 'تهتد وا', so the spaced
    fold can miss a verse that IS verbatim in the substrate).
    Returns (folded_string, raw_index_per_folded_char)."""
    folded = []
    ridx = []
    for i, ch in enumerate(raw):
        if TASHKEEL.match(ch) or QMARKS.match(ch) or CTRL.match(ch):
            continue
        if ch in BRACKETS:
            ch = " "
        if ch in ("أ", "إ", "آ", "ٱ"):
            ch = "ا"
        elif ch == "ى":
            ch = "ي"
        elif ch == "ة":
            ch = "ه"
        if nospace and (ch.isspace() or ch.isdigit()):
            continue
        folded.append(ch)
        ridx.append(i)
    return "".join(folded), ridx


def find_folded_all(raw: str, needle: str) -> list:
    """All raw start offsets of folded `needle` (>=10 folded chars), in raw
    order. Same fold class as find_folded_start; pure string matching."""
    n = mfold(needle)
    if len(n) < 10 or not raw:
        return []
    fc, ridx = _fold_stream(raw, nospace=False)
    out = []
    k = fc.find(n)
    while k >= 0:
        out.append(ridx[k])
        k = fc.find(n, k + 1)
    return out


def find_folded_all_ns(raw: str, needle: str) -> list:
    """All raw start offsets of `needle` under the whitespace-free fold
    (whitespace and digits dropped on both sides). Only consulted when no
    spaced candidate passes containment; the containment contract itself is
    unchanged (full folded ayah verbatim inside the window; the stored quote
    stays a raw verbatim substring, G2-checked)."""
    n = "".join(c for c in mfold(needle) if not c.isspace() and not c.isdigit())
    if len(n) < 10 or not raw:
        return []
    fc, ridx = _fold_stream(raw, nospace=True)
    out = []
    k = fc.find(n)
    while k >= 0:
        out.append(ridx[k])
        k = fc.find(n, k + 1)
    return out


def find_folded_start_ns(raw: str, needle_ns: str):
    """First raw offset of the already-nospace-folded `needle_ns`."""
    occs = find_folded_all_ns(raw, needle_ns)
    return occs[0] if occs else None


def ns_of(s: str) -> str:
    """Whitespace-free fold of an already-mfold'd or raw string."""
    return "".join(c for c in mfold(s) if not c.isspace() and not c.isdigit())


def next_opener_pos(blob: str, ref: tuple, tz: dict):
    """First position of the next surah's opener quote (Hijr 15:1)."""
    S, A = ref
    ay = tz.get(f"{S}:{A}")
    if not ay:
        return None
    best = None
    for m in QUOTE_RE.finditer(blob):
        q = mfold(m.group(1))
        if ay in q:
            if best is None or m.start() < best:
                best = m.start()
    return best


def find_folded_start(raw: str, needle: str):
    """First raw index i such that folded(raw[i:]) starts matching folded
    `needle` (>=10 folded chars). Pure string matching (no recall): the
    per-char fold of `raw` is precomputed with a cumulative index array so a
    folded-space match maps back to an exact raw offset. Returns None when
    the needle does not occur.
    """
    n = mfold(needle)
    if len(n) < 10 or not raw:
        return None
    # per-char fold without whitespace collapse (raw is already
    # whitespace-normalized at page level), with folded-length prefix sums
    folded = []
    cum = [0]
    for ch in raw:
        c = ch
        if TASHKEEL.match(ch) or QMARKS.match(ch) or CTRL.match(ch):
            cum.append(cum[-1])
            continue
        if c in BRACKETS:
            c = " "
        if c in ("أ", "إ", "آ", "ٱ", "ا"):
            c = "ا"
        elif c == "ى":
            c = "ي"
        elif c == "ة":
            c = "ه"
        folded.append(c)
        cum.append(cum[-1] + 1)
    fc = "".join(folded)
    k = fc.find(n)
    if k < 0:
        return None
    # map folded offset k back to raw offset: cum[j] counts folded chars in
    # raw[0..j), so the k-th folded char (0-based) is produced by the first
    # raw index j with cum[j+1] == k+1, i.e. bisect_left(cum, k+1) - 1
    import bisect as _b
    return _b.bisect_left(cum, k + 1) - 1


def segment_surah(S: int, blob: str, targets: list, tz: dict) -> dict:
    """Cut per-verse segments; write per-verse text files; return report.
    Identical semantics to Majma segment_surah, plus a hard cut of the blob
    at the first next-surah opener anchor.

    Unanchored-ayah fallback (merged segments): brackets the ayah by
    nearest-anchor positions in AYAH-NUMBER order; when the print discusses
    ayahs out of sequence the bracketed window can invert (end <= start —
    observed for Fatiha 1:3/1:4 where the 1:5 quote precedes the 1:2 quote);
    the guard then takes the next anchor position in blob order. The start is
    refined to the ayah's own folded-text occurrence inside the window when
    one exists (string matching only), so the merged quote still contains the
    ayah itself wherever the print prints it unbracketed. Ayah 1 keeps the
    section head + ayah list as its window start.
    """
    cut = None
    if S in NEXT_OPENER:
        cut = next_opener_pos(blob, NEXT_OPENER[S], tz)
        if cut:
            blob = blob[:cut]
    flat = scan_anchors(blob, S, tz)
    PAGE_MARK = re.compile(r"### PAGE \d+:\d+\n?")
    res = {"verses": [], "next_surah_cut": cut}
    for a in targets:
        cands = [f for f in flat if f[1] == a]
        flag = None
        locus_meta = None
        if cands:
            anchor = max(cands, key=lambda f: f[2])
            nxt = [f[0] for f in flat if f[0] > anchor[0] and f[1] > a]
            start, end = anchor[0], (min(nxt) if nxt else len(blob))
        else:
            if a == 1:
                # Ayah 1 keeps the section head + ayah list as its window
                # start (documented Fatihah precedent — the opener group
                # block + head contain the verse itself).
                prev = [f[0] for f in flat if f[1] < a]
                nxt = [f[0] for f in flat if f[1] > a]
                start = min(prev) if prev else 0
                end = min(nxt) if nxt else len(blob)
                flag = "short/unmatchable ayah; segment merged with neighboring verse discussion (detection limit)"
                if end <= start:
                    later = [f[0] for f in flat if f[0] > start]
                    end = min(later) if later else len(blob)
                ay_folded = mfold(tz.get(f"{S}:{a}", ""))
                occ = find_folded_start(blob[start:end], ay_folded) if len(ay_folded) >= 10 else None
                if occ is not None:
                    start = start + occ
                if ay_folded not in mfold(blob[start:end]):
                    res["verses"].append({
                        "ref": f"{S}:{a}", "anchored": False, "skipped": True,
                        "flag": "no printable occurrence of the ayah in-span; "
                                "unit not produced (honest work gap, no locus)",
                        "anchor_candidates": 0, "segment_chars": 0, "sha256": None,
                    })
                    print(f"  skip {S}:{a} no printable occurrence of the ayah in-span (honest gap)")
                    continue
                seg = PAGE_MARK.sub("‖", blob[start:end]).strip()
                f = TEXT / f"{S}-{a:03d}.txt"
                f.write_text(seg + "\n", encoding="utf-8")
                res["verses"].append({
                    "ref": f"{S}:{a}", "anchored": False, "flag": flag,
                    "anchor_candidates": 0, "segment_chars": len(seg),
                    "sha256": sha256(f.read_bytes()).hexdigest(),
                })
                continue
            # Locus-based merged path (2026-12-08, Baqarah lesson): the
            # ayah-number-order bracketing (min-position of lower-ayah /
            # higher-ayah anchors) is wrong on cross-quote-dense surahs —
            # Baqarah's بحثs quote other Baqarah ayat everywhere, so
            # min(prev) landed on the 2:2 quote (p.43) and min(nxt) on the
            # 2:258 cross-ref, giving merged tail-cluster units (2:126 etc.)
            # windows about DIFFERENT verses. Fix, pure string matching only:
            # locate the ayah's own longest printable run in the blob (lead
            # ladder words[:n] full->2, then trailing ladder words[-n:]; the
            # print often quotes an ayah inline after 'قوله تعالى :' starting
            # at its beginning, or splits it with apparatus), require >= 2
            # words / >= 10 folded chars (Qummi-audit ceiling), pin P at the
            # occurrence and bracket by BLOB-ORDER anchor neighbors. STRONG
            # CONTRACT: the segment is kept only if the FULL folded ayah is
            # verbatim inside it; verses with no run or no containment are
            # honest gaps: SKIPPED (no file, no unit) rather than given a
            # wrong window.
            ay_folded = mfold(tz.get(f"{S}:{a}", ""))
            ay_ns = ns_of(ay_folded)
            words = ay_folded.split()
            # Multi-occurrence candidate loci (2026-12-08 lesson): the
            # single-first-occurrence policy anchored a cross-quote instead
            # of the ayah's own discussion when a fragment occurs more than
            # once (2:135's lead needle matched an earlier cross-quote page
            # while the ayah's own text sits in the 2:133-141 group block,
            # p.309). Iterate ALL occurrences of each needle length, in blob
            # order; every candidate must pass the SAME containment contract
            # (full folded ayah verbatim inside its window). Nospace
            # fallback: when no spaced candidate passes, the needle search
            # is repeated under the whitespace-free fold because this print's
            # transcription splits words with spacing divergence; the
            # contract itself never changes and the stored quote stays a raw
            # verbatim substring (G2-checked).
            found = None  # (start, end, level, occ_idx, used_n)
            had_candidate = False
            for ladder in (lambda n: " ".join(words[:n]), lambda n: " ".join(words[-n:])):
                if found:
                    break
                for n in range(len(words), 1, -1):
                    needle = ladder(n)
                    nf_sp = mfold(needle)
                    if len(nf_sp) < 10:
                        continue
                    occs = [(p, "spaced", i + 1)
                            for i, p in enumerate(find_folded_all(blob, needle))]
                    if len(ns_of(needle)) >= 10:
                        occs += [(p, "nospace", i + 1)
                                 for i, p in enumerate(find_folded_all_ns(blob, needle))]
                    if not occs:
                        continue
                    occs.sort(key=lambda t: (t[0], 0 if t[1] == "spaced" else 1, t[2]))
                    had_candidate = True
                    for (P, lvl, idx) in occs:
                        before = [f[0] for f in flat if f[0] <= P]
                        after = [f[0] for f in flat if f[0] > P]
                        start = max(before) if before else 0
                        end = min(after) if after else len(blob)
                        if end <= start:
                            later = [f[0] for f in flat if f[0] > start]
                            end = min(later) if later else len(blob)
                        seg_raw = blob[start:end]
                        if a > 1 and len(ay_folded) >= 10:
                            occ = find_folded_start(seg_raw, ay_folded)
                            if occ is None and len(ay_ns) >= 10:
                                occ = find_folded_start_ns(seg_raw, ay_ns)
                            if occ is None:
                                for lead in (" ".join(words[:n]), " ".join(words[-n:])):
                                    occ = find_folded_start(seg_raw, lead)
                                    if occ is None and len(ns_of(lead)) >= 10:
                                        occ = find_folded_start_ns(seg_raw, ns_of(lead))
                                    if occ is not None:
                                        break
                            if occ is not None:
                                start = start + occ
                                seg_raw = blob[start:end]
                        ok = ay_folded in mfold(seg_raw) or (
                            len(ay_ns) >= 10 and ay_ns in ns_of(seg_raw))
                        if ok:
                            found = (start, end, lvl, idx, n)
                            break
                    if found:
                        break
            if not found:
                if not had_candidate:
                    res["verses"].append({
                        "ref": f"{S}:{a}", "anchored": False, "skipped": True,
                        "flag": "no >=2-word run of the ayah printable in-span; "
                                "unit not produced (honest work gap, no locus)",
                        "anchor_candidates": 0, "segment_chars": 0, "sha256": None,
                    })
                    print(f"  skip {S}:{a} no >=2-word printable run of the ayah in-span (honest gap)")
                    continue
                res["verses"].append({
                    "ref": f"{S}:{a}", "anchored": False, "skipped": True,
                    "flag": "ayah run located but full ayah text not printable "
                            "contiguously in-span (print splits it with apparatus); "
                            "unit not produced (honest work gap)",
                    "anchor_candidates": 0, "segment_chars": 0, "sha256": None,
                })
                print(f"  skip {S}:{a} ayah split by apparatus in-span (honest gap)")
                continue
            start, end, lvl, idx, used = found
            flag = "short/unmatchable ayah; segment merged with neighboring verse discussion (detection limit)"
            if lvl == "nospace":
                flag += ("; locus + containment proven under the whitespace-free "
                         "fold (print transcription spacing divergence splits "
                         "words, e.g. 'تهتد وا'); ayah text verbatim in substrate")
            locus_meta = {"locus_level": lvl, "locus_occurrence": idx,
                          "locus_needle_words": used}
        seg = PAGE_MARK.sub("‖", blob[start:end]).strip()
        f = TEXT / f"{S}-{a:03d}.txt"
        f.write_text(seg + "\n", encoding="utf-8")
        entry = {
            "ref": f"{S}:{a}", "anchored": bool(cands), "flag": flag,
            "anchor_candidates": len(cands),
            "segment_chars": len(seg),
            "sha256": sha256(f.read_bytes()).hexdigest(),
        }
        if locus_meta:
            entry.update(locus_meta)
        res["verses"].append(entry)
        if flag:
            print(f"  note {S}:{a} {flag}")
    return res


def build_all(tz: dict, cache_only: bool):
    targets = ingested_targets()
    PAGES.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)
    report = {
        "work": WORK,
        "source": {
            "book": BOOK,
            "host": "ar.lib.eshia.ir",
            "print": "الميزان في تفسير القرآن، منشورات اسماعيليان",
            "transcription_flag": "نسخة غير مصححة (uncorrected transcription; eshia شناسنامه)",
        },
        "surahs": {},
        "pages": {},
    }
    for S, spans in sorted(SPANS.items()):
        parts = []
        for (v, lo, hi) in spans:
            for p in range(lo, hi + 1):
                pf = PAGES / f"{v}_{p:03d}.html"
                if pf.exists() and pf.stat().st_size > 12000:
                    html = pf.read_text(encoding="utf-8", errors="replace")
                elif cache_only:
                    raise SystemExit(f"rebuild: cached page missing {pf.name}")
                else:
                    html = fetch_page_cached(v, p)
                if len(html) <= 12000:
                    continue
                report["pages"][f"{v}:{p}"] = {"sha256": sha256(pf.read_bytes()).hexdigest(), "bytes": len(html)}
                parts.append(f"### PAGE {v}:{p}\n{page_text(v, p)}")
        blob = "\n".join(parts)
        cuts = {}
        if S in HEAD_CUT:
            idx = blob.find(HEAD_CUT[S])
            if idx > 0:
                blob = blob[idx:]
                cuts["head_cut_at"] = HEAD_CUT[S]
        if S in END_CUT:
            idx = blob.find(END_CUT[S])
            if idx > 0:
                blob = blob[:idx]
                cuts["end_cut_at"] = END_CUT[S]
        sub = TEXT / f"{S}_pages.txt"
        sub.write_text(blob + "\n", encoding="utf-8")
        rep = segment_surah(S, blob, targets.get(S, []), tz)
        if cuts:
            rep.update(cuts)
            print(f"  surah {S} cuts: {cuts}")
        report["surahs"][str(S)] = rep
        n_ok = sum(1 for vv in rep["verses"] if vv["anchored"])
        n_capped = AYAH_COUNTS.get(S, 0)
        print(f"surah {S}: substrate sha={sha256(sub.read_bytes()).hexdigest()[:12]}… anchored {n_ok}/{len(rep['verses'])} (of {n_capped} ayahs in the surah)")
    (OUT / "extraction_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


# Al-Mizan prints surah heads as "( سورة إبراهيم مكية ، وهي اثنتان وخمسون آية )"
HEAD_RE = re.compile(r"\(\s*سورة\s+([^\n(]{1,30})")


def surah_head_hits(text: str, surah: int, tz: dict) -> list:
    """Surah-name headers on this page whose folded name matches the Tanzil
    sura name for `surah` (containment in either direction)."""
    want = ""
    tree = None  # names come from the Tanzil XML's sura "name" attribute
    import xml.etree.ElementTree as ET
    tree = ET.parse(ROOT / "raw" / "sources" / "tanzil-quran-simple.xml")
    for s in tree.getroot().iter("sura"):
        if int(s.attrib["index"]) == surah:
            want = mfold(s.attrib.get("name", ""))
            break
    if not want:
        return []
    out = []
    for m in HEAD_RE.finditer(text):
        name = mfold(m.group(1))
        if want in name or name in want:
            out.append(m.group(1).strip())
    return out


def locate(surah: int, tz: dict, vols: list, pmax: int = 480) -> tuple:
    """Stride-scan + bisect within each candidate volume; return (vol,page).
    Bracketing by max verse ref of the target surah; head match short-circuits."""
    target = (surah, 1)
    for v in vols:
        hits = []
        pages = list(range(10, pmax, 30))
        seen_pages = set()
        for p in pages:
            if p in seen_pages:
                continue
            seen_pages.add(p)
            try:
                r = probe(v, p, tz)
            except Exception:
                continue
            if surah_head_hits(r["text"], surah, tz):
                return (v, p)
            if r["max_ref"] is None:
                continue
            hits.append((p, r["max_ref"]))
            time.sleep(SLEEP)
        below = [h for h in hits if h[1] < target]
        above = [h for h in hits if h[1] > target]
        if below and above:
            lo, hi = max(below)[0], min(above)[0]
            while hi - lo > 1:
                mid = (lo + hi) // 2
                r = probe(v, mid, tz)
                time.sleep(SLEEP)
                if surah_head_hits(r["text"], surah, tz):
                    return (v, mid)
                if r["max_ref"] is None or r["max_ref"] < target:
                    lo = mid
                else:
                    hi = mid
            return (v, hi)
    raise SystemExit(f"surah {surah} not located in volumes {vols}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "probe"
    tz = tanzil_index()
    if mode == "probe":
        v, p = int(sys.argv[2]), int(sys.argv[3])
        r = probe(v, p, tz)
        r.pop("text")
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    if mode == "locate":
        vols = [int(x) for x in sys.argv[2].split(",")]
        surah = int(sys.argv[3])
        (v, p) = locate(surah, tz, vols)
        print(json.dumps({"surah": surah, "vol": v, "page": p, "url": page_url(v, p)},
                         ensure_ascii=False))
        return
    if mode == "fetch":
        build_all(tz, cache_only=False)
        return
    if mode == "rebuild":
        build_all(tz, cache_only=True)
        return
    print(__doc__)


if __name__ == "__main__":
    main()
