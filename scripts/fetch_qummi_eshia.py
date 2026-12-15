#!/usr/bin/env python3
"""
Phase 4b (Imami gap closure, source 2): fetch Tafsir al-Qummi (Ali ibn
Ibrahim al-Qummi, d. 307 AH) Arabic text from the digital library of
Madrasat al-Fiqahah (ar.lib.eshia.ir), Najaf: Maktabat al-Huda 1387/1967
edition (ed. Sayyid Tayyib al-Musawi al-Jaza'iri), and extract per-verse
commentary segments for the already-ingested verse set.

Same determinism rules as fetch_majma_eshia.py:
  - NO recall: every verse segment is anchored by a quote whose folded text
    matches the stored Tanzil verse text (pure string matching).
  - Raw page HTML is stored per page with sha256; normalized substrate text
    files are stored per surah and per verse; G2 verifies quotes verbatim
    against the per-verse files.
  - Normalization applied to substrate: remove bidi/ZWNJ/ZWJ control chars,
    collapse runs of whitespace. Diacritics and edition punctuation are kept
    verbatim.

Qummi-specific notes:
  - Early hadith-based tafsir: discussion frequently covers verse RANGES and
    sometimes skips verses entirely. Page spans come from the EDITION'S OWN
    TOC (eshia serves the complete pericope TOC as out-of-range digital
    pages: vol 1 -> page 400, vol 2 -> page 457). Verses with no pericope in
    the TOC are reported as uncovered and produce NO unit (never guessed).
  - Quranic quotes in the Najaf edition may appear without «» marks; the
    anchor matcher therefore ALSO accepts bare >=25-char folded verse
    fragments found contiguously in the substrate (folded coordinates are
    mapped back to raw coordinates via fold_with_map).

Usage:
  fetch_qummi_eshia.py probe V P        # inspect one page (debug)
  fetch_qummi_eshia.py toc              # fetch + parse both TOCs, show map
  fetch_qummi_eshia.py plan             # show per-surah fetch spans + coverage
  fetch_qummi_eshia.py fetch            # fetch spans + build substrate + report
  fetch_qummi_eshia.py rebuild          # rebuild from cached pages only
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
WORK = "tafsir_al_qummi"
OUT = ROOT / "raw" / "sources" / WORK
PAGES = OUT / "pages"
TEXT = OUT / "text"

BOOK = 12015
BASE = f"https://ar.lib.eshia.ir/{BOOK}"
UA = {"User-Agent": "Mozilla/5.0 (compatible; quran-md-research/0.1; academic verbatim-extraction pipeline)"}
SLEEP = 0.65

# eshia serves the complete edition TOC on these out-of-range page ids
TOC_PAGES = {1: 400, 2: 457}
# content page bounds per volume (excludes the appended TOC pages)
VOL_PAGES = {1: (1, 396), 2: (1, 452)}

TASHKEEL = re.compile(r"[\u064B-\u0652\u0670\u0640]")
QMARKS = re.compile(r"[\u06D6-\u06ED\u08A0-\u08FF\u08D3-\u08FF]")
CTRL = re.compile(r"[\u200B-\u200F\u202A-\u202E\u2060-\u206F\uFEFF]")
JUNK = re.compile(r"جستجوی سریع.*?اعراب گذاری", re.DOTALL)
BRACKETS = "«»﴿﴾()[]{}<>\"'.,:;!?؟،؛…ـ"

PERICOPE_RE = re.compile(r"\[سورة\s+[^(\]]+\((\d+)\):\s+([^]]+)\]\s+(\d{1,3})")
VRANGE_RE = re.compile(r"الآيات\s+(\d{1,3})\s+الى\s+(\d{1,3})")
VONE_RE = re.compile(r"آية\s+(\d{1,3})")

# Opt-in per-surah span overrides (same grounding class as the Mizan
# fetcher's SPANS comments): a TOC start-page marks where a pericope BEGINS,
# but the PREVIOUS pericope's commentary may continue INTO the next
# pericope's TOC page, up to that pericope's own head line. The
# content-extend rule cannot grab such a page (it requires verse-text refs;
# here p.402 quotes NO surah-78 verse text). Each override:
#   "hi"  -> min end page of the span (plan hi_eff extended to include it)
#   "cut" -> exact head-line needle (codepoint-escaped to avoid
#            diacritic-order typing traps); the blob for THIS surah is
#            truncated at the needle's first occurrence — everything from
#            the next surah's head onward is discarded. Wired surahs only;
#            every other surah's plan and blob stay byte-identical.
#            Loud SystemExit if the wired needle is absent (never guess).
QUMMI_SPAN_OVERRIDES = {
    78: {
        # session 20 (2026-12-09): TOC says An-Nazi'at starts p.402 -> plan
        # end = p.401. Evidence: diag walk (scripts/diag_walk_s78.py qummi
        # 401 412) + cached-page inspection — the An-Naba head sits mid-p.401
        # ('78 سُورَةُ النَّبإ...آياتها إحدى و أربعون 41' — print head count
        # 41 vs Tanzil 40, noted honestly; scaffold gate is Tanzil),
        # commentary continues onto p.402: the الأحقاب riwaya at p.402 top
        # ('قال: الأحقاب السنين- و الحقب ثمانون سنة...') directly continues
        # the 78:22 variant reading 'لِلطَّاغِينَ مَآباً لَابِثِينَ فِيهَا
        # أَحْقَاباً' quoted at p.401 tail ('للطاغين مآبا أي منزلا لابثين
        # فيها أحقابا [1]') — same riwaya, split by the page break — up to
        # the An-Nazi'at head line mid-p.402 (needle below, verified on the
        # served page; needle = head line only, the '79' print marker and
        # the body 'النَّازِعاتِ غَرْقاً' carry different diacritic order).
        # Span 401-402 + head-line cut keeps ALL An-Naba text and discards
        # everything from the 79 head onward.
        "hi": 402,
        "cut": "79 \u0633\u064F\u0648\u0631\u064E\u0629\u064F \u0627\u0644\u0646\u0651\u064E\u0627\u0632\u0650\u0639\u064E\u0627\u062A\u0650 \u0645\u064E\u0643\u0651\u0650\u064A\u0651\u064E\u0629\u064C",
    },
    79: {
        # session 21 (2026-12-10): TOC says An-Nazi'at starts p.402 and Abasa
        # at p.404 -> plan end = p.403. Evidence: diag walk (scripts/
        # diag_walk_s78.py qummi 402 410) + cached-page inspection — the 79
        # head sits mid-p.402 (session 20 cut needle), commentary continues
        # through p.404: the عبس head line sits MID-p.404 at char ~4763
        # ('80 سُورَةُ عَبَسَ مَكِّيَّةٌ' — print head count 42 vs Tanzil 40,
        # noted honestly; scaffold gate is Tanzil). Needle extracted
        # PROGRAMMATICALLY from the served p.404 text (diacritic-order trap:
        # the typed 78-style spelling does not match — cf. \u064f before
        # \u0648), verified unique in the 402-404 blob (count=1, loud
        # SystemExit if absent). Span 402-404 + head-line cut keeps ALL
        # An-Nazi'at text and discards everything from the 80 head onward.
        "hi": 404,
        "cut": "80 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0639\u064e\u0628\u064e\u0633\u064e \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    80: {
        # session 22 (2026-12-10): TOC says Abasa pericopes pp.404-405 and
        # Takwir at p.407 -> plan end = p.406. Evidence: diag walk (scripts/
        # diag_walk_s78.py qummi 404 410) + cached-page inspection — 80:17
        # riwaya (قتل الانسان) at p.406 head, Abasa glossary tail (القتار);
        # the Takwir head sits at p.407 char 0 spelled سِورَةُ التَّكْوِيرُ —
        # kasra on س, damma-ending on التَّكْوِيرُ (print grammar
        # irregularity) and NO '81 ' print marker, so the walk probe's
        # surah_heads=[] on p.407 and the typed damma-form سُورَةُ does NOT
        # match (diacritic-order trap again — extract, never type). Needle
        # extracted PROGRAMMATICALLY from the served p.407 text, verified
        # unique (count=1) in the 404-407 blob, loud SystemExit if absent.
        # Span 404-407 + head-line cut keeps ALL Abasa text (p.407 carries
        # zero Abasa content before the head at char 0) and discards
        # everything from the Takwir head onward.
        "hi": 407,
        "cut": "\u0633\u0650\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u062a\u0651\u064e\u0643\u0652\u0648\u0650\u064a\u0631\u064f \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c \u0622\u064a\u064e\u0627\u062a\u064f\u0647\u064e\u0627 \u062a\u0650\u0633\u0652\u0639\u064c \u0648\u064e",
    },
    81: {
        # session 23 (2026-12-10): TOC says Takwir pericopes pp.407-408
        # (28 covered, missing=[14]). Evidence: diag walk (scripts/
        # diag_walk_s78.py qummi 407 412) + served-page inspection —
        # 81:22-29 commentary continues through p.409 (81:29 quote
        # 'وَ ما تَشاؤُنَ إِلَّا أَنْ يَشاءَ اللَّهُ رَبُّ الْعالَمِينَ'
        # at p.409 head; the Infitar head sits MID-p.409 at char ~1124,
        # announced 19 ayat = substrate count, print marker '82' before
        # the head). Needle extracted PROGRAMMATICALLY from the served
        # p.409 text, verified unique (count=1) in the 407-409 blob,
        # loud SystemExit if absent. Span 407-409 + head-line cut keeps
        # ALL At-Takwir text and discards everything from the 82 head
        # onward.
        "hi": 409,
        "cut": "82 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u0646\u0652\u0641\u0650\u0637\u064e\u0627\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    82: {
        # session 24 (2026-12-10): TOC plan = (409, 409) — the Infitar pericope
        # (1-19, full 19 = substrate count) starts p.409 and the Mutaffifin
        # (83) pericope starts p.410, so the TOC span is ALREADY exact. But
        # the Infitar head sits MID-p.409 (extracted head line: marker '82' +
        # 'سُورَةُ الْإِنْفِطَارِ مَكِّيَّةٌ', announced 19 ayat = substrate
        # count, folded-coordinate detection + fold_with_map back-mapping —
        # the bare/typed forms do not match the served text, session-22/23
        # diacritic-order lesson; needle verified count=1 in the p.409 blob)
        # and the 81:29-area tail PRECEDES it on the same page, so surah 82
        # needs the new "head" cut (keep-FROM-needle-onward — session-24
        # extension of the override machinery, mirroring the Mizan HEAD_CUT;
        # the same needle string as OVERRIDES[81]["cut"], one line two roles:
        # 81's end / 82's start). No "cut"/"hi" needed — TOC plan end is
        # exact and p.410 (83 content, refs 83:2/83:7) is outside.
        "head": "82 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u0646\u0652\u0641\u0650\u0637\u064e\u0627\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    83: {
        # session 25 (2026-12-10): TOC plan = (410, 411) — the Mutaffifin
        # pericope (1-36, full 36 = substrate count) starts p.410 and the
        # Inshiqaq (84) pericope TOC-starts p.412. TWO served-text facts
        # override the TOC plan (both extracted via folded-coordinate
        # back-mapping, probe_s83_qummi_heads.py + probe_s83_qummi_needles.py
        # — the typed forms count=0, the diacritic-order trap again):
        # (1) the Mutaffifin head sits MID-p.410 (orig char 443: marker '83' +
        # 'سُورَةُ الْمُطَفِّفِينَ مَكِّيَّةٌ [1] آيَاتُهَا سِتٌّ وَ ثَلَاثُونَ
        # 36' = 36 ayat matching the substrate) and the 82:19-area theology
        # tail (وَ الْإِلَهِيَّةَ لِلَّهِ وَحْدَهُ لَا شَرِيكَ لَهُ.) PRECEDES
        # it on the same page -> "head" cut (keep-FROM-needle-onward, the
        # session-24 class; needle count=1 in the pp.410-412 blob);
        # (2) 83 commentary RUNS ONTO p.412 (chars 0-895: the هَلْ جُوزِيَ
        # الْكُفَّارُ بحث tail; probe saw 83 refs there) before the Inshiqaq
        # head at orig char 895 ('84 سُورَةُ الْإِنْشِقَاقِ مَكِّيَّةٌ' + 25
        # ayat = substrate count) -> hi=412 + "cut" at the 84 head (keep-
        # BEFORE-needle, so no 84 leak; needle count=1 in the blob).
        "hi": 412,
        "head": "83 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0645\u064f\u0637\u064e\u0641\u0651\u0650\u0641\u0650\u064a\u0646\u064e \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "cut": "84 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u0646\u0652\u0634\u0650\u0642\u064e\u0627\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    84: {
        # session 26 (2026-12-11): TOC plan pericope-start = p.412 (the
        # Inshiqaq pericope) — TWO served-text facts shape the override
        # (both extracted programmatically from the served pages,
        # probe_s84_qummi_needles.py — the typed forms count=0, the
        # diacritic-order trap yet again):
        # (1) the Inshiqaq head sits MID-p.412 (orig char 892: marker '84' +
        # 'سُورَةُ الْإِنْشِقَاقِ مَكِّيَّةٌ آيَاتُهَا خَمْسٌ وَ عِشْرُونَ 25'
        # = 25 ayat matching the substrate) and the 83:29-area tail PRECEDES
        # it on the same page -> "head" cut (keep-FROM-needle-onward, the
        # session-24 class; the needle is byte-identical to the
        # OVERRIDES[83]["cut"] string — one line two roles: 83's end / 84's
        # start; byte-identity asserted by the probe before wiring);
        # (2) 84 commentary runs through p.413 up to the Buruj head at orig
        # char 1612 ('85 سُورَةُ الْبُرُوجِ مَكِّيَّةٌ آيَاتُهَا اثْنَتَانِ
        # وَ عِشْرُونَ 22' = 22 ayat matching the Tanzil surah-85 substrate
        # count) -> hi=413 + "cut" at the 85 head (keep-BEFORE-needle, so no
        # 85 leak; needle count=1 in the pp.412-413 blob).
        "hi": 413,
        "head": "84 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u0646\u0652\u0634\u0650\u0642\u064e\u0627\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "cut": "85 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0628\u064f\u0631\u064f\u0648\u062c\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    85: {
        # session 27 (2026-12-11): TOC plan = (413, 415) — TWO served-text
        # facts shape the override (both extracted programmatically from the
        # served pages, probe_s85_qummi_needles.py — the typed forms count=0,
        # the diacritic-order trap yet again):
        # (1) the Buruj head sits MID-p.413 (orig char 1612: marker '85' +
        # 'سُورَةُ الْبُرُوجِ مَكِّيَّةٌ آيَاتُهَا اثْنَتَانِ وَ عِشْرُونَ 22'
        # = 22 ayat matching the Tanzil surah-85 substrate count) and the
        # 84:9-area tail PRECEDES it on the same page -> "head" cut
        # (keep-FROM-needle-onward, the session-24 class; the needle is
        # byte-identical to the OVERRIDES[84]["cut"] string — one line two
        # roles: 84's end / 85's start; byte-identity asserted by the probe
        # before wiring);
        # (2) 85 commentary runs through p.414-415 up to the TARIQ head at
        # orig char 248 of p.415 ('86 سُورَةُ الطَّارِقِ مَكِّيَّةٌ آيَاتُهَا
        # سَبْعَ عَشْرَةَ 17' = 17 ayat matching the Tanzil surah-86 count;
        # the session-26 queue note's "A'la" label was a mislabel — the
        # 86:17 ref on p.416 is Tariq commentary continuing beyond the cut)
        # -> hi=415 + "cut" at the 86 head (keep-BEFORE-needle, so no 86
        # leak; needle count=1 in the pp.413-415 blob).
        "hi": 415,
        "head": "85 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0628\u064f\u0631\u064f\u0648\u062c\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "cut": "86 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0637\u0651\u064e\u0627\u0631\u0650\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    86: {
        # session 28 (2026-12-11): span = (415, 416) — TWO served-text facts
        # shape the override (both extracted programmatically from the served
        # pages via folded-coordinate back-mapping,
        # probe_s86_qummi_needles.py — the typed forms count=0, the
        # diacritic-order trap yet again):
        # (1) the Tariq head sits MID-p.415 (orig char 248: marker '86' +
        # 'سُورَةُ الطَّارِقِ مَكِّيَّةٌ آيَاتُهَا سَبْعَ عَشْرَةَ 17' = 17
        # ayat matching the Tanzil surah-86 substrate count) and the 85:17-
        # area tail PRECEDES it on the same page -> "head" cut
        # (keep-FROM-needle-onward, the session-24 class; the needle is
        # byte-identical to the OVERRIDES[85]["cut"] string — one line two
        # roles: 85's end / 86's start; byte-identity asserted by the probe
        # before wiring);
        # (2) 86 commentary runs through p.416 up to the A'la head at orig
        # char 1123 ('87 سُورَةُ الْأَعْلَى مَكِّيَّةٌ آيَاتُهَا تِسْعَ
        # عَشْرَةَ 19' = 19 ayat matching the Tanzil surah-87 count) ->
        # hi=416 + "cut" at the 87 head (keep-BEFORE-needle, so no 87 leak;
        # needle count=1 in the pp.415-416 blob; leak-check pages beyond the
        # cut carry zero surah-86 refs).
        "hi": 416,
        "head": "86 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0637\u0651\u064e\u0627\u0631\u0650\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "cut": "87 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0623\u064e\u0639\u0652\u0644\u064e\u0649 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    87: {
        # session 29 (2026-12-11): TOC plan = (416, 417) — TWO served-text
        # facts shape the override (both extracted programmatically from the
        # served pages, probe_s87_qummi_needles.py — the typed folded form
        # الاعلى count=0, the ى->ي fold trap this time; the diacritic-order
        # lesson generalizes: extract, never type):
        # (1) the A'la head sits MID-p.416 (orig char 1123: marker '87' +
        # 'سُورَةُ الْأَعْلَى مَكِّيَّةٌ آيَاتُهَا تِسْعَ عَشْرَةَ 19' = 19
        # ayat matching the Tanzil surah-87 substrate count) and the 86 بحث
        # tail PRECEDES it on the same page -> "head" cut (keep-FROM-needle-
        # onward, the session-24 class; the needle is byte-identical to the
        # OVERRIDES[86]["cut"] string — one line two roles: 86's end / 87's
        # start; byte-identity asserted by the probe before wiring);
        # (2) NO "cut"/"hi" needed: the TOC plan end is already exact — the
        # Ghashiyah (88) pericope TOC-starts p.418 and its head line sits at
        # char 0 of served p.418 (marker-less 'سُورَةُ الْغَاشِيَةٍ مَكِّيَّةٌ
        # آيَاتُهَا سِتٌّ وَ عِشْرُونَ 26' = 26 ayat matching Tanzil surah-88;
        # the session-22 Takwir-class marker-less head), so plan end = 417
        # covers ALL 87 commentary (p.417 tail = the 87:9 Ibn-Abbas riwaya)
        # with zero 88 leak (leak-check pp.418+ clean, head needle count=1
        # in the pp.416-417 blob, zero 87 refs before the head on p.416).
        "head": "87 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0623\u064e\u0639\u0652\u0644\u064e\u0649 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    88: {
        # session 30 (2026-12-12): TOC plan = (418, 419) — TWO served-text
        # facts shape the override (both extracted programmatically from the
        # served pages, probe_s88_qummi_needles.py — the typed folded form
        # الْغَاشِيَةٍ count=0, the documented extract-never-type trap):
        # (1) the Ghashiyah head sits at CHAR 0 of served p.418, MARKER-LESS
        # ('سُورَةُ الْغَاشِيَةٍ مَكِّيَّةٌ آيَاتُهَا سِتٌّ وَ عِشْرُونَ 26' =
        # 26 ayat matching the Tanzil surah-88 substrate count; the
        # session-22 Takwir-class marker-less head) — nothing precedes it on
        # p.418, so NO "head" key is wired (the span's first page begins
        # exactly at the head);
        # (2) 88 commentary runs through p.419 (88:22-26 tail) up to the
        # FAJR head at orig char 1059 of p.419 ('89 سُورَةُ الْفَجْرِ
        # مَكِّيَّةٌ آيَاتُهَا ثَلاثُونَ 30' = 30 ayat matching Tanzil
        # surah-89) — the Fajr pericope (1-5) TOC-starts the SAME page p.419
        # -> "hi"=419 (belt-and-suspenders: the TOC plan end is already 419)
        # + "cut" at the Fajr head (keep-BEFORE-needle, so no 89 leak;
        # needle count=1 in the pp.418-419 blob; leak-check pp.420+ clean,
        # zero 88 refs before the head on p.418 and after the cut on p.419).
        "hi": 419,
        "cut": "89 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0641\u064e\u062c\u0652\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    89: {
        # session 31 (2026-12-11): TOC plan = (419, 422) — TWO served-text
        # facts shape the override (both extracted programmatically from the
        # served pages, probe_s89_qummi_needles.py — typed folded forms
        # count=0 in the head search, the documented extract-never-type trap):
        # (1) the Fajr head sits MID-p.419 at orig char 1059 ('89 سُورَةُ
        # الْفَجْرِ مَكِّيَّةٌ آيَاتُهَا ثَلاثُونَ 30' = 30 ayat matching the
        # Tanzil surah-89 substrate count; the session-30 pinned evidence) —
        # MARKER'D ('89 ' digits precede the head words) and the 88:22-26
        # tail precedes it on the same page -> "head" key wired
        # (keep-FROM-needle, the session-23 surah-81 class);
        # (2) 89 commentary runs through p.422 (the 89:27-30 pericope
        # TOC-starts p.422) up to the BALAD head at orig char 740 of p.422
        # ('90 سُورَةُ الْبَلَدِ مَكِّيّةٌ آيَاتُهَا عِشْرُونَ 20' = 20 ayat
        # matching Tanzil surah-90) -> "hi"=422 (belt-and-suspenders: the TOC
        # plan end is already 422) + "cut" at the Balad head
        # (keep-BEFORE-needle, so no 90 leak; needle count=1 in the
        # pp.419-422 blob; leak-check p.423 clean, zero 89 refs before the
        # head on p.419 and after the cut on p.422).
        "head": "89 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0641\u064e\u062c\u0652\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 422,
        "cut": "90 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0628\u064e\u0644\u064e\u062f\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u0629\u064c",
    },
    90: {
        # session 32 (2026-12-12): TOC plan = (422, 423) — TWO served-text
        # facts shape the override (both extracted programmatically from the
        # served pages, probe_s90_qummi_needles.py — typed folded forms
        # count=0 in the head search, the documented extract-never-type trap):
        # (1) the Balad head sits MID-p.422 at orig char 740 ('90 سُورَةُ
        # الْبَلَدِ مَكِّيّةٌ آيَاتُهَا عِشْرُونَ 20' = 20 ayat matching the
        # Tanzil surah-90 substrate count; the session-31 pinned evidence) —
        # MARKER'D ('90 ' digits precede the head words) and the 89:27-28
        # tail precedes it on the same page -> "head" key wired
        # (keep-FROM-needle, the session-23 surah-81 class); the needle is
        # BYTE-IDENTICAL to OVERRIDES[89].cut (one line, two roles: 89's end
        # / 90's start — asserted by the probe before wiring);
        # (2) NO "hi" override and NO end cut: 90 commentary runs through
        # p.423 (the 90:18-20 region: أصحاب الميمنة glosses through نار
        # مؤصدة = 90:20), the TOC's next pericope (91:1-4) TOC-starts p.424
        # and the marker-less Shams head sits at CHAR 0 of p.424 OUTSIDE the
        # TOC plan end 423 — the session-29 surah-87 class (head-only
        # override, no end cut); leak-checks clean (zero 90 refs before the
        # head on p.422 and beyond the span on p.424; Shams head print count
        # 15 = Tanzil surah-91).
        "head": "90 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0628\u064e\u0644\u064e\u062f\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u0629\u064c",
    },
    91: {
        # session 33 (2026-12-13): TOC plan = (424, 424) — THREE served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s91_qummi_needles.py — typed folded forms
        # count=0 in the head search, the documented extract-never-type trap):
        # (1) the Shams head sits at CHAR 0 of p.424 ('سُورَةُ الشَّمْسِ
        # مَكِّيَّةٌ آيَاتُهَا خَمْسَ عَشْرَةَ 15' = 15 ayat matching the
        # Tanzil surah-91 substrate count; session-32 pinned evidence that the
        # marker-less head opens p.424) — MARKER-LESS (no '91 ' digits), the
        # session-29 surah-87 head class;
        # (2) the 91:14-15 tail ('قَالَ أَخَذَهُمْ بَغْتَةً وَ غَفْلَةً
        # بِاللَّيْلِ وَ لا يَخافُ عُقْباها قَالَ: مِنْ بَعْدِ هَؤُلَاءِ
        # الَّذِينَ أَهْلَكْنَاهُمْ لَا يَخَافُونَ.') SPILLS onto p.425's
        # pre-head region — the TOC plan end 424 under-counts the spill;
        # (3) the Layl head is MARKER'D ('92 سُورَةُ اللَّيْلِ مَكِّيَّةٌ
        # آيَاتُهَا إِحْدَى وَ عِشْرُونَ 21' = 21 ayat matching the Tanzil
        # surah-92 substrate count) and sits MID-p.425 at orig char 146 ->
        # "head" key wired (keep-FROM-needle: char 0 head = whole span) +
        # "hi": 425 + "cut" at the Layl head needle (keep-TO, the session-23
        # surah-81 class: tail + next head share p.425); the cut needle is
        # BYTE-IDENTICAL to the future OVERRIDES[92].head (one line two
        # roles — asserted by the probe before wiring). Leak-checks clean
        # (zero 91 refs before the head on p.424 and after the cut on
        # p.425; both needles count=1 in the pp.424-425 blob).
        "head": "\u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0634\u0651\u064e\u0645\u0652\u0633\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 425,
        "cut": "92 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0644\u0651\u064e\u064a\u0652\u0644\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    92: {
        # session 34 (2026-12-13): TOC plan = (425, 426) — THREE served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s92_qummi_needles.py — typed folded forms
        # count=0 in the head search, the documented extract-never-type trap):
        # (1) the Layl head is MARKER'D ('92 سُورَةُ اللَّيْلِ مَكِّيَّةٌ
        # آيَاتُهَا إِحْدَى وَ عِشْرُونَ 21' = 21 ayat matching the Tanzil
        # surah-92 substrate count) and sits MID-p.425 at orig char 146 —
        # the needle is BYTE-IDENTICAL to OVERRIDES[91].cut (one line two
        # roles: 91's end / 92's start — asserted by the probe before
        # wiring) -> "head" key wired (keep-FROM-needle, the session-23
        # surah-81 class);
        # (2) 92 commentary runs through p.426 (92:20 refs surfaced there;
        # the TOC's next pericope (93) TOC-starts p.427);
        # (3) NO "hi" override and NO end cut: the MARKER-LESS Dhuha head
        # ('سُورَةُ الضُّحَى مَكِّيَّةٌ آيَاتُهَا إِحْدَى عَشْرَةَ 11' = 11
        # ayat matching the Tanzil surah-93 substrate count) sits at CHAR 0
        # of p.427 OUTSIDE the TOC plan end 426 — the session-32 surah-90
        # class (head-only override, no end cut). Leak-checks clean (zero 92
        # refs before the head on p.425 and beyond the span on p.427).
        "head": "92 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0644\u0651\u064e\u064a\u0652\u0644\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    93: {
        # session 35 (2026-12-13): TOC plan = (427, 427) UNDER-COUNTS — THREE
        # served-text facts shape the override (all extracted programmatically
        # from the served pages, probe_s93_qummi_needles.py — typed folded
        # forms count=0 in head searches, the documented extract-never-type
        # trap):
        # (1) the Dhuha head is MARKER-LESS ('سُورَةُ الضُّحَى مَكِّيَّةٌ
        # آيَاتُهَا إِحْدَى عَشْرَةَ 11' = 11 ayat matching the Tanzil
        # surah-93 substrate count) and sits at CHAR 0 of p.427 (session-34
        # pinned evidence re-verified by the probe) — the span's first page
        # STARTS with the head, so NO "head" key is needed (no start
        # truncation);
        # (2) the Sharh head is MARKER'D ('94 سُورَةُ الْإِنْشِرَاحِ
        # مَكِّيَّةٌ وَ هِيَ ثَمَانُ آيَاتٍ 8' = 8 ayat matching the Tanzil
        # surah-94 substrate count; the print's Inshirah spelling) and sits
        # MID-p.428 at orig char 585 — the 93 tail (the Abu Jarud riwaya on
        # 'ما وَدَّعَكَ رَبُّكَ وَ ما قَلى' = 93:3) SPILLS onto p.428 ->
        # "hi": 428 + "cut" at the Sharh head needle (keep-TO, the
        # session-20 surah-78 class: tail + next head share p.428);
        # (3) leak-checks clean: zero 93 refs after the cut on p.428; the
        # cut needle count=1 in the pp.427-428 blob (loud check before
        # fetch).
        "hi": 428,
        "cut": "94 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u0646\u0652\u0634\u0650\u0631\u064e\u0627\u062d\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    94: {
        # session 36 (2026-12-13): TOC plan = (428, 428) — TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s94_qummi_needles.py — typed folded forms
        # count=0 in head searches, the documented extract-never-type trap):
        # (1) the Sharh head is MARKER'D ('94 سُورَةُ الْإِنْشِرَاحِ
        # مَكِّيَّةٌ وَ هِيَ ثَمَانُ آيَاتٍ 8' = 8 ayat matching the Tanzil
        # surah-94 substrate count; the print's Inshirah spelling) and sits
        # MID-p.428 at orig char 585 (session-35 pinned evidence re-verified
        # by the probe) — the needle is BYTE-IDENTICAL to OVERRIDES[93].cut
        # (one line two roles: 93's end / 94's start, asserted before
        # wiring) -> "head" key (keep-FROM-needle, the session-32 surah-90
        # class) STARTS the span there with the 93 tail preceding;
        # (2) the Tin head is MARKER'D ('95 سُورَةُ التِّينِ مَكِّيَّةٌ وَ
        # هِيَ ثَمَانُ آيَاتٍ 8' = 8 ayat matching the Tanzil surah-95
        # substrate count) and sits MID-p.429 at orig char 247 — the 94 tail
        # SPILLS onto p.429 (TOC plan end 428 under-counts) -> "hi": 429 +
        # "cut" at the Tin head needle (keep-TO, the session-20 surah-78
        # class: tail + next head share p.429);
        # (3) leak-checks clean: zero 94 refs before the head on p.428 and
        # after the cut on p.429; head and cut needles count=1 each in the
        # pp.428-429 blob (loud check before fetch).
        "head": "94 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u0646\u0652\u0634\u0650\u0631\u064e\u0627\u062d\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 429,
        "cut": "95 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u062a\u0651\u0650\u064a\u0646\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    95: {
        # session 37 (2026-12-13): TOC plan = (429, 429) — TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s95_qummi_needles.py — typed folded forms
        # count=0 in head searches, the documented extract-never-type trap):
        # (1) the Tin head is MARKER'D ('95 سُورَةُ التِّينِ مَكِّيَّةٌ وَ
        # هِيَ ثَمَانُ آيَاتٍ 8' = 8 ayat matching the Tanzil surah-95
        # substrate count) and sits MID-p.429 at orig char 247 (session-36
        # pinned evidence re-verified by the probe) — the needle is
        # BYTE-IDENTICAL to OVERRIDES[94].cut (one line two roles: 94's end /
        # 95's start, asserted before wiring) -> "head" key (keep-FROM-needle,
        # the session-32 surah-90 class) STARTS the span there with the 94
        # tail preceding;
        # (2) the Alaq head is MARKER'D ('96 سُورَةُ الْعَلَقِ مَكِّيَّةٌ
        # آيَاتُهَا تِسْعَ عَشْرَةَ 19' = 19 ayat matching the Tanzil
        # surah-96 substrate count) and sits MID-p.430 at orig char 281 — the
        # 95 tail SPILLS onto p.430 (TOC plan end 429 under-counts) ->
        # "hi": 430 + "cut" at the Alaq head needle (keep-TO, the session-20
        # surah-78 class: tail + next head share p.430);
        # (3) leak-checks clean: zero 95 refs before the head on p.429 and
        # after the cut on p.430; head and cut needles count=1 each in the
        # pp.429-430 blob (loud check before fetch).
        "head": "95 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u062a\u0651\u0650\u064a\u0646\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 430,
        "cut": "96 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0639\u064e\u0644\u064e\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    96: {
        # session 38 (2026-12-13): TOC plan = (430, 430) — TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s96_qummi_needles.py — typed folded forms
        # count=0 in head searches, the documented extract-never-type trap):
        # (1) the Alaq head is MARKER'D ('96 سُورَةُ الْعَلَقِ مَكِّيَّةٌ وَ
        # آيَاتُهَا تِسْعَ عَشْرَةَ 19' = 19 ayat matching the Tanzil
        # surah-96 substrate count) and sits MID-p.430 at orig char 281
        # (session-37 pinned evidence re-verified by the probe) — the needle
        # is BYTE-IDENTICAL to OVERRIDES[95].cut (one line two roles: 95's
        # end / 96's start, asserted before wiring) -> "head" key
        # (keep-FROM-needle, the session-32 surah-90 class) STARTS the span
        # there with the 95 tail preceding;
        # (2) the Qadr head is MARKER'D but with the print's sukun-on-waw
        # spelling ('97 سُوْرَةُ الْقَدْرِ مَكِّيَّةٌ' — the documented
        # diacritic-composition trap, session-34 Dhuha class sibling; print
        # count 5 = Tanzil surah-97) and sits MID-p.431 at orig char 650 —
        # the 96 tail SPILLS onto p.431 (TOC plan end 430 under-counts) ->
        # "hi": 431 + "cut" at the Qadr head needle (keep-TO, the session-20
        # surah-78 class: tail + next head share p.431);
        # (3) leak-checks clean: zero 96 refs before the head on p.430 and
        # after the cut on p.431; head and cut needles count=1 each in the
        # pp.430-431 blob (loud check before fetch).
        "head": "96 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0639\u064e\u0644\u064e\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 431,
        "cut": "97 \u0633\u064f\u0648\u0652\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0642\u064e\u062f\u0652\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    97: {
        # session 39 (2026-12-13): TOC plan = (431, 431) — TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s97_qummi_needles.py — typed folded forms
        # count=0 in head searches, the documented extract-never-type trap):
        # (1) the Qadr head is MARKER'D but with the print's sukun-on-waw
        # spelling ('97 سُوْرَةُ الْقَدْرِ مَكِّيَّةٌ' — the documented
        # diacritic-composition trap, session-34 Dhuha class sibling; print
        # count 5 = Tanzil surah-97) and sits MID-p.431 at orig char 650
        # (session-38 pinned evidence re-verified by the probe) — the needle
        # is BYTE-IDENTICAL to OVERRIDES[96].cut (one line two roles: 96's
        # end / 97's start, asserted before wiring) -> "head" key
        # (keep-FROM-needle, the session-32 surah-90 class) STARTS the span
        # there with the 96 tail preceding;
        # (2) the Bayyinah head is MARKER'D ('98 سُورَةُ الْبَيِّنَةِ
        # مَدَنِيَّةٌ' — print count 8 = Tanzil surah-98) and sits MID-p.432
        # at orig char 143 — the 97 tail SPILLS onto p.432 (TOC plan end 431
        # under-counts) -> "hi": 432 + "cut" at the Bayyinah head needle
        # (keep-TO, the session-20 surah-78 class: tail + next head share
        # p.432);
        # (3) leak-checks clean: zero 97 refs before the head on p.431 and
        # after the cut on p.432; head and cut needles count=1 each in the
        # pp.431-432 blob (loud check before fetch).
        "head": "97 \u0633\u064f\u0648\u0652\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0642\u064e\u062f\u0652\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 432,
        "cut": "98 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0628\u064e\u064a\u0651\u0650\u0646\u064e\u0629\u0650 \u0645\u064e\u062f\u064e\u0646\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    98: {
        # session 40 (2026-12-14): TOC plan = (432, 432) — TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s98_qummi_needles.py — typed folded forms
        # count=0 in head searches, the documented extract-never-type trap):
        # (1) the Bayyinah head is MARKER'D ('98 سُورَةُ الْبَيِّنَةِ
        # مَدَنِيَّةٌ' — print count 8 = Tanzil surah-98) and sits MID-p.432
        # at orig char 143 (session-39 pinned evidence re-verified by the
        # probe) — the needle is BYTE-IDENTICAL to OVERRIDES[97].cut (one
        # line two roles: 97's end / 98's start, asserted before wiring) ->
        # "head" key (keep-FROM-needle, the session-32 surah-90 class)
        # STARTS the span there with the 97 tail preceding;
        # (2) the Zalzalah head is UNNUMBERED ('سُورَةُ الزِّلْزَالِ
        # مَدَنِيَّةٌ' — print count 8 = Tanzil surah-99; no '99' marker
        # digits, the unnumbered-head class) and sits at CHAR 0 of p.433
        # PAGE-TOP — the 98 span ends cleanly at p.432 -> "hi": 432, NO
        # "cut" (TOC plan (432,432) agrees; the session-39 s97-style
        # mid-page tail-spill does NOT occur);
        # (3) leak-checks clean: zero 98 refs before the head on p.432 and
        # after p.433 top; head needle count=1 in the pp.432 blob (loud
        # check before fetch).
        "head": "98 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0628\u064e\u064a\u0651\u0650\u0646\u064e\u0629\u0650 \u0645\u064e\u062f\u064e\u0646\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 432,
    },
    99: {
        # session 41 (2026-12-14): TOC plan = (433, 433) — TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s99_qummi_needles.py — typed folded forms
        # count=0 in head searches, the documented extract-never-type trap):
        # (1) the Zalzalah head is UNNUMBERED ('سُورَةُ الزِّلْزَالِ
        # مَدَنِيَّةٌ' — print count 8 = Tanzil surah-99; no '99' marker
        # digits, the unnumbered-head class discovered in session 40) and
        # sits at CHAR 0 of p.433 PAGE-TOP (session-40 pinned evidence
        # re-verified by the probe) — the span starts NATURALLY at p.433
        # (TOC plan start 433 agrees) -> NO "head" key;
        # (2) the MARKER'D Adiyat head '100 سُورَةُ الْعَادِيَاتِ
        # مَكِّيَّةٌ' (print count 11 = Tanzil surah-100, the [1]-digit
        # apparatus form) sits MID-p.434 at orig char 255 with the 99:8
        # tail preceding — the s91 spill-twist class (the TOC plan end 433
        # under-counts) -> "hi": 434 + "cut" keep-TO at the Adiyat needle
        # (BYTE-EXACT from the probe, count=1 in the pp.433-434 blob);
        # (3) leak-checks clean: zero 99 refs on p.432 (98 territory) and
        # after the cut needle on p.434 (loud check before fetch).
        "hi": 434,
        "cut": "100 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0639\u064e\u0627\u062f\u0650\u064a\u064e\u0627\u062a\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    100: {
        # session 42 (2026-12-14): TOC plan = (434, 439) — TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages, probe_s100_qummi_needles.py — typed folded forms
        # count=0 in head searches, the documented extract-never-type trap):
        # (1) the Adiyat head is MARKER'D ('100 سُورَةُ الْعَادِيَاتِ
        # مَكِّيَّةٌ' — print count 11 = Tanzil surah-100, the [1]-digit
        # apparatus form) and sits MID-p.434 at orig char 255 (session-41
        # pinned evidence re-verified by the probe) — the needle is
        # BYTE-IDENTICAL to OVERRIDES[99].cut (one line two roles: 99's end
        # / 100's start, asserted before wiring) -> "head" key
        # (keep-FROM-needle, the session-32 surah-90 class) STARTS the span
        # there with the 99:8 tail preceding;
        # (2) the Qari'ah head is UNNUMBERED ('سُورَةُ الْقَارِعَةِ
        # مَكِّيَّةٌ' — print count 11 = Tanzil surah-101; no '101' marker
        # digits, the SECOND unnumbered-head occurrence after the
        # session-40 Zalzalah head) and sits at CHAR 0 of p.440 PAGE-TOP —
        # the 100 span ends cleanly at p.439 -> "hi": 439, NO "cut" (TOC
        # plan end 439 agrees);
        # (3) leak-checks clean: zero 100 refs before the head on p.434 and
        # beyond p.440 top; head needle count=1 in the pp.434-439 blob
        # (loud check before fetch).
        "head": "100 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0639\u064e\u0627\u062f\u0650\u064a\u064e\u0627\u062a\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 439,
    },
    101: {
        # session 43 (2026-12-14): TOC plan = (440, 439) — the print's TOC
        # lists the Takathur pericope ALSO on p.440 (the Takathur head sits
        # MID-p.440) so the plan end 439 under-counts (the session-41 s99
        # class). TWO served-text facts shape the override (all extracted
        # programmatically from the served pages,
        # probe_s101_qummi_needles.py — typed folded forms count=0 in head
        # searches, the documented extract-never-type trap):
        # (1) the Qari'ah head is UNNUMBERED ('سُورَةُ الْقَارِعَةِ
        # مَكِّيَّةٌ' — print count 11 = Tanzil surah-101; no '101' marker
        # digits, the SECOND unnumbered-head occurrence after the
        # session-40 Zalzalah head) and sits at CHAR 0 of p.440 PAGE-TOP
        # (session-42 pinned evidence re-verified by the probe) — the span
        # starts NATURALLY at p.440 (TOC plan start 440 agrees) -> NO
        # "head" key;
        # (2) the MARKER'D Takathur head '102 سُورَةُ التَّكَاثُرِ
        # مَكِّيَّةٌ' (print count 8 = Tanzil surah-102) sits MID-p.440 at
        # orig char 657 — the session-20/78 cut class -> "hi": 440 + "cut"
        # keep-TO at the Takathur needle (BYTE-EXACT from the probe,
        # count=1 in the p.440 blob);
        # (3) leak-checks clean: zero 101 refs on p.439 (100 territory)
        # and after the cut needle on p.440 / on p.441 (loud check before
        # fetch).
        "hi": 440,
        "cut": "102 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u062a\u0651\u064e\u0643\u064e\u0627\u062b\u064f\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    102: {
        # session 44 (2026-12-14): TOC plan = (440, 440) — the print's TOC
        # lists the 'Asr pericope on p.441 so plan end 440 agrees with the
        # actual span end. THREE served-text facts shape the override (all
        # extracted programmatically from the served pages,
        # probe_s102_qummi_needles.py — typed folded forms count=0 in head
        # searches, the documented extract-never-type trap):
        # (1) the Takathur head is MARKER'D ('102 سُورَةُ التَّكَاثُرِ
        # مَكِّيَّةٌ' — print count 8 = Tanzil surah-102, the [1]-digit
        # apparatus form) and sits MID-p.440 at orig char 657 (session-43
        # pinned evidence re-verified by the probe) — the needle is
        # BYTE-IDENTICAL to OVERRIDES[101].cut (one line two roles: 101's
        # end / 102's start, asserted before wiring) -> "head" key
        # (keep-FROM-needle, the session-32 surah-90 class) STARTS the span
        # there with the 101:11 tail preceding;
        # (2) the 'Asr head carries the print's PARENTHESIZED marker form
        # ('(103) سُورَةُ الْعَصْرِ مَكِّيَّةٌ' — print count 3 = Tanzil
        # surah-103; a NEW apparatus-form discovery: the print mixes the
        # bare-digit marker '102 ' with the paren marker '(103)') and sits
        # at CHAR 0 of p.441 PAGE-TOP — the 102 span ends cleanly at p.440
        # -> "hi": 440, NO "cut" (TOC plan end 440 agrees — the clean
        # session-40/95 end class);
        # (3) leak-checks clean: zero 102 refs before the head on p.440
        # (101 territory) and on p.441 (beyond the span); head needle
        # count=1 in the p.440 blob (loud check before fetch).
        "head": "102 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u062a\u0651\u064e\u0643\u064e\u0627\u062b\u064f\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 440,
    },
    103: {
        # session 45 (2026-12-14): TOC plan = (441, 440) — the print's TOC
        # lists the Humazah pericope ALSO on p.441 (the Humazah head sits
        # MID-p.441) so the plan end 440 under-counts (the session-41 s99
        # spill class). THREE served-text facts shape the override (all
        # extracted programmatically from the served pages,
        # probe_s103_qummi_needles.py — typed folded forms count=0 in head
        # searches, the documented extract-never-type trap):
        # (1) the 'Asr head is PAREN-MARKER'D ('(103) سُورَةُ الْعَصْرِ
        # مَكِّيَّةٌ' — print count 3 = Tanzil surah-103, the paren
        # apparatus form discovered in session 44) and sits at CHAR 0 of
        # p.441 PAGE-TOP (session-44 pinned evidence re-verified by the
        # probe) — the span starts NATURALLY at p.441 (TOC plan start 441
        # agrees) -> NO "head" key;
        # (2) the Humazah head is ALSO paren-marker'd ('(104) سُورَةُ
        # الْهُمَزَةِ مَكِّيَّةٌ' — print count 9 = Tanzil surah-104) and
        # sits MID-p.441 at orig char 982 with the 103 tail preceding — the
        # session-20/78 cut class -> "hi": 441 + "cut" keep-TO at the
        # Humazah needle (BYTE-EXACT from the probe, count=1 in the p.441
        # blob);
        # (3) leak-checks clean: zero 103 refs on p.440 (102 territory),
        # after the cut needle on p.441, and on p.442 (loud check before
        # fetch). NOTE: BOTH heads in this stretch use the paren-marker
        # apparatus form — the print's bare-digit '102 ' marker of the
        # session-43/44 stretch is GONE from p.441 onward (extracted never
        # typed).
        "hi": 441,
        "cut": "(104) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0647\u064f\u0645\u064e\u0632\u064e\u0629\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    104: {
        # session 46 (2026-12-14): TOC plan = (441, 441) — the print's TOC
        # lists the Fil pericope ALSO on p.442 (the Fil head sits MID-p.442)
        # so the plan end 441 under-counts (the s91 spill class). THREE
        # served-text facts shape the override (all extracted
        # programmatically from the served pages,
        # probe_s104_qummi_needles.py — typed folded forms count=0 in head
        # searches, the documented extract-never-type trap):
        # (1) the Humazah head is PAREN-MARKER'D ('(104) سُورَةُ الْهُمَزَةِ
        # مَكِّيَّةٌ' — print count 9 = Tanzil surah-104, the paren
        # apparatus form) and sits MID-p.441 at orig char 982 (session-45
        # pinned evidence re-verified by the probe) — the needle is
        # BYTE-IDENTICAL to OVERRIDES[103].cut (one line two roles: 103's
        # end / 104's start, asserted before wiring) -> "head" key
        # (keep-FROM-needle, the session-32 surah-90 class) STARTS the span
        # there with the 103 tail preceding;
        # (2) the Fil head is ALSO paren-marker'd ('(105) سُورَةُ الْفِيلِ
        # مَكِّيَّةٌ' — print count 5 = Tanzil surah-105) and sits MID-p.442
        # at orig char 208 with the 104 tail preceding — the session-20/78
        # cut class -> "hi": 442 + "cut" keep-TO at the Fil needle
        # (BYTE-EXACT from the probe, count=1 in the pp.441-442 blob);
        # (3) leak-checks clean: zero 104 refs before the head on p.441
        # (103 territory), after the cut needle on p.442, and on p.443
        # (loud check before fetch). NOTE: the whole pp.440-442 stretch
        # uses the paren-marker apparatus form ('(103)' '(104)' '(105)')
        # — extracted never typed.
        "head": "(104) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0647\u064f\u0645\u064e\u0632\u064e\u0629\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 442,
        "cut": "(105) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0641\u0650\u064a\u0644\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    105: {
        # session 47 (2026-12-14): TOC plan = (442, 443) — the print's TOC
        # lists the Quraysh pericope ALSO on p.444 (the Quraysh head sits
        # MID-p.444) so the plan end 443 under-counts (the s91 spill class).
        # THREE served-text facts shape the override (all extracted
        # programmatically from the served pages via the GENERIC probe
        # scripts/probe_qummi_generic.py — typed folded forms count=0 in
        # head searches, the documented extract-never-type trap):
        # (1) the Fil head is PAREN-MARKER'D ('(105) سُورَةُ الْفِيلِ
        # مَكِّيَّةٌ' — print count 5 = Tanzil surah-105) and sits MID-p.442
        # at orig char 208 (session-46 pinned evidence re-verified) — the
        # needle is BYTE-IDENTICAL to OVERRIDES[104].cut (one line two
        # roles: 104's end / 105's start, asserted before wiring) -> "head"
        # key (keep-FROM-needle, the session-32 surah-90 class) STARTS the
        # span there with the 104 tail preceding;
        # (2) the Quraysh head is ALSO paren-marker'd ('(106) سُورَةُ
        # قُرَيْشٍ مَكِّيَّةٌ' — print count 4 = Tanzil surah-106) and sits
        # MID-p.444 at orig char 129 with the 105 tail preceding — the
        # session-20/78 cut class -> "hi": 444 + "cut" keep-TO at the
        # Quraysh needle (BYTE-EXACT from the probe, count=1 in the
        # pp.442-444 blob);
        # (3) leak-checks clean: zero 105 refs before the head on p.442
        # (104 territory), after the cut needle on p.444, and on p.445
        # (loud check before fetch). The paren-marker apparatus form
        # continues through the whole pp.441-444 stretch ('(103)' '(104)'
        # '(105)' '(106)' — extracted never typed).
        "head": "(105) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0641\u0650\u064a\u0644\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 444,
        "cut": "(106) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0642\u064f\u0631\u064e\u064a\u0652\u0634\u064d \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    106: {
        # session 48 (2026-12-14): TOC plan = (444, 443) — the print's TOC
        # lists the Ma'un pericope ALSO on p.444 (the Ma'un head sits
        # MID-p.444) so the plan end 443 under-counts (the s91 spill class).
        # THREE served-text facts shape the override (all extracted
        # programmatically from the served pages via the GENERIC probe
        # scripts/probe_qummi_generic.py — typed folded forms count=0 in
        # head searches, the documented extract-never-type trap):
        # (1) the Quraysh head is PAREN-MARKER'D ('(106) سُورَةُ قُرَيْشٍ
        # مَكِّيَّةٌ' — print count 4 = Tanzil surah-106) and sits MID-p.444
        # at orig char 129 (session-47 pinned evidence re-verified) — the
        # needle is BYTE-IDENTICAL to OVERRIDES[105].cut (one line two
        # roles: 105's end / 106's start, asserted before wiring) -> "head"
        # key (keep-FROM-needle, the session-32 surah-90 class) STARTS the
        # span there with the 105 tail preceding;
        # (2) the Ma'un head is ALSO paren-marker'd ('(107) سُورَةُ
        # الْمَاعُونِ مَكِّيَّةٌ' — print count 7 = Tanzil surah-107) and
        # sits MID-p.444 at orig char 1095 with the 106 tail preceding —
        # the session-20/78 cut class -> "hi": 444 + "cut" keep-TO at the
        # Ma'un needle (BYTE-EXACT from the probe, count=1 in the p.444
        # blob);
        # (3) leak-checks clean: zero 106 refs before the head on p.444
        # (105 territory), after the cut needle on p.444, and on p.445
        # (loud check before fetch). The paren-marker apparatus form
        # continues through the whole pp.441-444 stretch ('(103)' '(104)'
        # '(105)' '(106)' '(107)' — extracted never typed).
        "head": "(106) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0642\u064f\u0631\u064e\u064a\u0652\u0634\u064d \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 444,
        "cut": "(107) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0645\u064e\u0627\u0639\u064f\u0648\u0646\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    107: {
        # session 49 (2026-12-15): TOC plan = (444, 444) — the plan end
        # agrees exactly this time (no spill): the Kawthar head opens
        # PAGE-TOP p.445. TWO served-text facts shape the override (all
        # extracted programmatically from the served pages via the GENERIC
        # probe scripts/probe_qummi_generic.py — typed folded forms count=0
        # in head searches, the documented extract-never-type trap):
        # (1) the Ma'un head is PAREN-MARKER'D ('(107) سُورَةُ الْمَاعُونِ
        # مَكِّيَّةٌ' — print count 7 = Tanzil surah-107) and sits MID-p.444
        # at orig char 1095 (session-48 pinned evidence re-verified) — the
        # needle is BYTE-IDENTICAL to OVERRIDES[106].cut (one line two
        # roles: 106's end / 107's start, asserted before wiring) -> "head"
        # key (keep-FROM-needle, the session-32 surah-90 class) STARTS the
        # span there with the 106 tail preceding;
        # (2) the Kawthar head is ALSO paren-marker'd ('(108) سُورَةُ
        # الْكَوْثَرِ مَكِّيَّةٌ' — print count 3 = Tanzil surah-108) and
        # sits PAGE-TOP p.445 at orig char 0 -> the session-90/92 head-only
        # class: "hi": 444, NO cut (span = the p.444 tail, exclusive of the
        # 107-head page);
        # (3) leak-checks clean: zero 107 refs before the head on p.444
        # (106 territory) and beyond the span on p.445 (loud check before
        # fetch). The paren-marker apparatus form continues through the
        # whole pp.441-445 stretch ('(103)' '(104)' '(105)' '(106)' '(107)'
        # '(108)' — extracted never typed).
        "head": "(107) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0645\u064e\u0627\u0639\u064f\u0648\u0646\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 444,
    },
    108: {
        # session 50 (2026-12-15): TOC plan = (445, 444) — the plan end
        # under-counts by 1 (the s91 spill class): the Kawthar pericope and
        # the Kafirun head share p.445. TWO served-text facts shape the
        # override (all extracted programmatically from the served pages via
        # the GENERIC probe scripts/probe_qummi_generic.py — typed folded
        # forms count=0 in head searches, the documented extract-never-type
        # trap):
        # (1) the Kawthar head is PAREN-MARKER'D ('(108) سُورَةُ الْكَوْثَرِ
        # مَكِّيَّةٌ' — print count 3 = Tanzil surah-108) and sits at CHAR 0
        # of p.445 PAGE-TOP — a NATURAL start (the session-44 surah-103
        # class): the span begins at the page top with the TOC plan start
        # 445 agreeing; the paren-marker apparatus form continues from the
        # pp.441-444 stretch; the "head" key is carried as BELT-AND-
        # SUSPENDERS (the composite head+hi+cut form — the head needle is
        # p.445's own prefix, asserted post-wire);
        # (2) the Kafirun head is ALSO paren-marker'd ('(109) سُورَةُ
        # الْكَافِرُونَ مَكِّيَّةٌ' — print count 6 = Tanzil surah-109) and
        # sits MID-p.445 at orig char 752 with the 108 tail preceding — the
        # session-20/78 cut class -> "hi": 445 + "cut" keep-TO at the
        # Kafirun needle (BYTE-EXACT from the probe, count=1 in the p.445
        # blob);
        # (3) leak-checks clean: zero 108 refs before the head (the span
        # opens the page), after the cut needle on p.445, and on p.446
        # (loud check before fetch).
        "head": "(108) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0643\u064e\u0648\u0652\u062b\u064e\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 445,
        "cut": "(109) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0643\u064e\u0627\u0641\u0650\u0631\u064f\u0648\u0646\u064e \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    109: {
        # session 51 (2026-12-15): TOC plan = (445, 445) — the plan end
        # under-counts by 1 (the s91 spill class): the Kafirun pericope runs
        # into p.446 where the Nasr head sits MID-page. TWO served-text
        # facts shape the override (all extracted programmatically from the
        # served pages via the GENERIC probe scripts/probe_qummi_generic.py
        # — typed folded forms count=0 in head searches, the documented
        # extract-never-type trap):
        # (1) the Kafirun head is PAREN-MARKER'D ('(109) سُورَةُ الْكَافِرُونَ
        # مَكِّيَّةٌ' — print count 6 = Tanzil surah-109) and sits MID-p.445
        # at orig char 752 (session-50 pinned evidence re-verified) — the
        # needle is BYTE-IDENTICAL to OVERRIDES[108].cut (one line two
        # roles: 108's end / 109's start, asserted before wiring) -> "head"
        # key (keep-FROM-needle, the session-32 surah-90 class) STARTS the
        # span there with the 108 tail preceding;
        # (2) the Nasr head is ALSO paren-marker'd ('(110) سُورَةُ النَّصْرِ
        # مَكِّيَّةٌ' — print count 3 = Tanzil surah-110; the print
        # apparatus carries a BRACKETED '[مَدَنِيَّةٌ]' right after
        # مَكِّيَّةٌ — the revelation-place dispute documented IN THE
        # PRINT ITSELF, ayah count still agrees) and sits MID-p.446 at orig
        # char 328 with the 109 tail preceding — the session-20/78 cut
        # class -> "hi": 446 + "cut" keep-TO at the Nasr needle
        # (BYTE-EXACT from the probe, count=1 in the pp.445-446 blob);
        # (3) leak-checks clean: zero 109 refs before the head on p.445
        # (108 territory), after the cut needle on p.446, and on p.447
        # (loud check before fetch).
        "head": "(109) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0643\u064e\u0627\u0641\u0650\u0631\u064f\u0648\u0646\u064e \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 446,
        "cut": "(110) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0646\u0651\u064e\u0635\u0652\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    110: {
        # session 52 (2026-12-15): TOC plan = (446, 447) — the plan end
        # agrees exactly this time (no spill): the Lahab head opens
        # PAGE-TOP p.448. TWO served-text facts shape the override (all
        # extracted programmatically from the served pages via the GENERIC
        # probe scripts/probe_qummi_generic.py — typed folded forms count=0
        # in head searches, the documented extract-never-type trap):
        # (1) the Nasr head is PAREN-MARKER'D ('(110) سُورَةُ النَّصْرِ
        # مَكِّيَّةٌ' — print count 3 = Tanzil surah-110; the print
        # apparatus carries a BRACKETED '[مَدَنِيَّةٌ]' right after
        # مَكِّيَّةٌ — the revelation-place dispute documented IN THE
        # PRINT ITSELF, ayah count still agrees) and sits MID-p.446 at orig
        # char 328 (session-51 pinned evidence re-verified) — the needle is
        # BYTE-IDENTICAL to OVERRIDES[109].cut (one line two roles: 109's
        # end / 110's start, asserted before wiring) -> "head" key
        # (keep-FROM-needle, the session-32 surah-90 class) STARTS the span
        # there with the 109 tail preceding;
        # (2) the Lahab head is ALSO paren-marker'd ('(111) سُورَةُ اللَّهَبِ
        # مَكِّيَّةٌ' — print count 5 = Tanzil surah-111; the Qummi print
        # titles surah-111 اللَّهَب while Majma titles it المسد and Mizan
        # تبت — THREE different print titles for the same surah, all
        # extracted byte-exactly, documented) and sits PAGE-TOP p.448 char
        # 0 -> the session-90/92/107 head-only class: "hi": 447, NO cut;
        # (3) leak-checks clean: zero 110 refs before the head on p.446
        # (109 territory) and beyond the span on p.448 (loud check before
        # fetch). The paren-marker apparatus form continues through the
        # whole pp.441-448 stretch (extracted never typed).
        "head": "(110) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0646\u0651\u064e\u0635\u0652\u0631\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 447,
    },
    111: {
        # session 53 (2026-12-15): TOC plan = (448, 447) — the plan end
        # under-counts by 1 (the s91 spill class): the Lahab pericope and
        # the Ikhlas head share p.448. TWO served-text facts shape the
        # override (all extracted programmatically from the served pages via
        # the GENERIC probe scripts/probe_qummi_generic.py — typed folded
        # forms count=0 in head searches, the documented extract-never-type
        # trap):
        # (1) the Lahab head is PAREN-MARKER'D ('(111) سُورَةُ اللَّهَبِ
        # مَكِّيَّةٌ' — print count 5 = Tanzil surah-111) and sits at CHAR 0
        # of p.448 PAGE-TOP — a NATURAL start (the session-44 surah-103
        # class); the "head" key is carried as BELT-AND-SUSPENDERS (the
        # composite head+hi+cut form — the head needle is p.448's own
        # prefix, asserted post-wire);
        # (2) the Ikhlas head '(112) سُورَةُ الْإِخْلَاصِ مَكِّيَّةُ' sits
        # MID-p.448 at orig char 777 — the session-20/78 cut class ->
        # "hi": 448 + "cut" keep-TO at the Ikhlas needle (BYTE-EXACT from
        # the probe, count=1 in the p.448 blob);
        # (3) DOCUMENTED PRINT-COUNT QUIRK: the print apparatus counts
        # surah-112 Al-Ikhlas as 'آيَاتُهَا خَمْسٌ 5' (5 ayat) vs the
        # Tanzil substrate 4 — the classic basmala-counted Ikhlas
        # apparatus, recorded in qummi_s111_needles.json
        # (print_count_quirk_N); the ayah count still derives from Tanzil
        # FIRST (the standing rule), never from the print;
        # (4) leak-checks clean: zero 111 refs before the head (the span
        # opens the page), after the cut needle on p.448, and on p.449
        # (loud check before fetch).
        "head": "(111) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0644\u0651\u064e\u0647\u064e\u0628\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "hi": 448,
        "cut": "(112) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u062e\u0652\u0644\u064e\u0627\u0635\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064f",
    },
    112: {
        # session 54 (2026-12-15): TOC plan = (448, 448) — the plan end
        # under-counts by 1 (the s91 spill class): the Ikhlas pericope and
        # the Falaq head share p.449. TWO served-text facts shape the
        # override (all extracted programmatically from the served pages via
        # the GENERIC probe scripts/probe_qummi_generic.py — typed folded
        # forms count=0 in head searches, the documented extract-never-type
        # trap):
        # (1) the Ikhlas head is PAREN-MARKER'D ('(112) سُورَةُ الْإِخْلَاصِ
        # مَكِّيَّةُ') and sits MID-p.448 at orig char 777 with the Lahab
        # tail preceding -> keep-FROM at the own-head needle (the session-32
        # surah-90 class; the needle is BYTE-IDENTICAL to OVERRIDES[111].cut
        # — one line two roles: 111's end / 112's start — asserted by the
        # probe and post-wire);
        # (2) the Falaq head is BARE-marker'd ('113 سُورَةُ الْفَلَقِ
        # مَكِّيَّةٌ' — print count 5 = Tanzil surah-113) and sits MID-p.449
        # at orig char 1107 — the session-20/78 cut class -> "hi": 449 +
        # "cut" keep-TO at the Falaq needle (BYTE-EXACT from the probe,
        # count=1 in the pp.448-449 blob);
        # (3) DOCUMENTED PRINT-COUNT QUIRK: the print apparatus counts
        # surah-112 Al-Ikhlas ITSELF as 'آيَاتُهَا خَمْسٌ 5' (5 ayat) vs the
        # Tanzil substrate 4 — the classic basmala-counted Ikhlas apparatus,
        # the SAME quirk session-53 documented from the other side as
        # print_count_quirk_N; recorded verbatim in qummi_s112_needles.json
        # (print_count_quirk_S) via ALLOW_PRINT_COUNT_QUIRK_S=112:5; the
        # ayah count still derives from Tanzil FIRST (the standing rule),
        # never from the print;
        # (4) leak-checks clean: zero 112 refs before the head on p.448 (the
        # Lahab pericope territory), after the cut needle on p.449, and on
        # p.450 (loud check before fetch).
        "head": "(112) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0625\u0650\u062e\u0652\u0644\u064e\u0627\u0635\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064f",
        "hi": 449,
        "cut": "113 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0641\u064e\u0644\u064e\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    113: {
        # session 55 (2026-12-15): TOC plan = (449, 449) — AGREES exactly
        # (the Falaq pericope ends at the p.449 boundary; the Nas head sits
        # at CHAR 0 of p.450 PAGE-TOP). TWO served-text facts shape the
        # override (all extracted programmatically from the served pages via
        # the GENERIC probe scripts/probe_qummi_generic.py — typed folded
        # forms count=0 in head searches, the documented extract-never-type
        # trap):
        # (1) the Falaq head is BARE-marker'd ('113 سُورَةُ الْفَلَقِ
        # مَكِّيَّةٌ' — print count 5 = Tanzil surah-113, agrees) and sits
        # MID-p.449 at orig char 1107 with the Ikhlas tail preceding ->
        # keep-FROM at the own-head needle (the session-32 surah-90/110
        # class, NO hi extension, NO cut; the needle is BYTE-IDENTICAL to
        # OVERRIDES[112].cut — one line two roles: 112's end / 113's start
        # — asserted by the probe and post-wire);
        # (2) the Nas head is PAREN-MARKER'D ('(114) سُورَةُ النَّاسِ
        # مَكِّيَّةٌ' with the BRACKETED '[مَدَنِيَّةٌ]' apparatus — the
        # revelation-place dispute documented IN THE PRINT, the surah-110
        # Nasr head sibling class; print count 6 = Tanzil surah-114, agrees)
        # and sits at CHAR 0 of p.450 PAGE-TOP -> hi = 450-1 = 449, NO cut
        # (TOC plan end 449 agrees exactly);
        # (3) leak-checks clean: zero 113 refs before the head on p.449 (the
        # Ikhlas pericope territory), and on p.450 (loud check before
        # fetch).
        "head": "113 \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0652\u0641\u064e\u0644\u064e\u0642\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
    },
    114: {
        # session 56 (2026-12-15): LAST-SURAH class — no next-surah bound
        # exists, the end bound is a CONTENT-GROUNDED structural boundary.
        # THREE served-text facts shape the override (all extracted
        # programmatically via scripts/probe_s114_last_surah.py — the
        # GENERIC probes require an N bound; surah 114 has none; typed
        # folded/bracketed forms count=0 in byte searches, the documented
        # extract-never-type trap):
        # (1) the Nas head is PAREN-MARKER'D ('(114) سُورَةُ النَّاسِ
        # مَكِّيَّةٌ' — print count 6 = Tanzil surah-114, agrees) with the
        # BRACKETED '[مَدَنِيَّةٌ]' apparatus (the revelation-place dispute
        # documented IN THE PRINT — the surah-110 Nasr head sibling class)
        # and sits at CHAR 0 of p.450 PAGE-TOP — a NATURAL start (the
        # session-44 surah-103 class); the "head" key is carried as
        # BELT-AND-SUSPENDERS (the head needle is p.450's own prefix,
        # asserted post-wire);
        # (2) the Nas pericope runs p.450 ONLY: the edition's own TOC
        # pericope is (450, 1-6), zero 114 verse-text refs on pp.451-452,
        # and ALL six ayah anchors live on p.450;
        # (3) the CODA-BOUNDARY cut (extracted 54-char chain opening of
        # p.451): p.451 opens the print's closing coda (the
        # Quran-compilation hadith 'يا علي القرآن خلف فراشي في الصحف' — a
        # whole-Quran theme, not Nas pericope content) and p.452 carries
        # the COLOPHON ('قد وقع الفراغ من تصحيح هذا الكتاب المستطاب
        # (تفسير علي ابن إبراهيم القمي…') — the cut trims both, blob keeps
        # p.450 only; cut needle count=1 in the pp.450-452 blob;
        # (4) leak-checks clean: zero 114 refs before the head (the head
        # opens the page) and beyond the span on pp.451-452.
        "head": "(114) \u0633\u064f\u0648\u0631\u064e\u0629\u064f \u0627\u0644\u0646\u0651\u064e\u0627\u0633\u0650 \u0645\u064e\u0643\u0651\u0650\u064a\u0651\u064e\u0629\u064c",
        "cut": "\u0648\u064e \u0639\u064e\u0646\u0652\u0647\u064f \u0639\u064e\u0646\u0652 \u0623\u064e\u062d\u0652\u0645\u064e\u062f\u064e \u0628\u0652\u0646\u0650 \u0623\u064e\u0628\u0650\u064a \u0639\u064e\u0628\u0652\u062f\u0650 \u0627\u0644\u0644\u0651\u064e\u0647\u0650 \u0639\u064e\u0646\u0652",
    },
    5: {
        # session 57 (2026-12-15): the FIRST post-tail gap-fill surah (the
        # tail 71-114 is complete). TOC plan = (160, 192) — the plan end
        # under-counts by 1 (the s91 spill class): the Ma'idah tail and the
        # An'am head share p.193. THREE served-text facts shape the
        # override (all extracted programmatically from the served pages via
        # scripts/probe_s5.py — the head needle has NO tashkeel in this
        # early-print region, unlike the diacritic-heavy late-surah heads;
        # typed folded/bracketed forms count=0 in byte searches, the
        # documented extract-never-type trap):
        # (1) the Ma'idah head is BARE-marker'd ('5 سورة المائدة مدنية و هي
        # مائة و عشرون آية 120' — print count 120 = Tanzil surah-5, agrees)
        # and sits MID-vol1-p.160 at orig char 276 with the 4:176 tail
        # preceding -> keep-FROM at the own-head needle (the session-32
        # surah-90 class; NOTE vol 1 = surahs 1-~81, vol 2 = ~82-114 — the
        # first vol-1 entry in the OVERRIDES dict);
        # (2) the An'am head '6 سورة الأنعام' sits MID-p.193 at orig char
        # 1707 — the session-20/78 cut class -> "hi": 193 + "cut" keep-TO
        # at the An'am needle (BYTE-EXACT from the probe, count=1 in the
        # pp.160-193 blob);
        # (3) leak-checks clean: zero 5 refs before the head on p.160 (the
        # 4:176 territory), after the cut needle on p.193, and on p.194
        # (loud check before fetch).
        "head": "5 \u0633\u0648\u0631\u0629 \u0627\u0644\u0645\u0627\u0626\u062f\u0629",
        "hi": 193,
        "cut": "6 \u0633\u0648\u0631\u0629 \u0627\u0644\u0623\u0646\u0639\u0627\u0645",
    },
    7: {
        # session 58 (2026-12-16): surah-7 Al-A'raf, scope 1-100 (the
        # surah-6 partial-scope precedent — the full Mizan A'raf territory
        # runs pp.5-300+ with heavy essay interleaving). TOC plan for the
        # 1-100 targets = (222, 238) — the plan is complete (toc_agrees):
        # the (1,236,57,102) pericope + the (1,236,127,136) pericope share
        # pp.236-238, the next TOC pericope (1,239,137,144) bounds the end.
        # TOC honest gaps (the edition's own map — never guessed):
        # 7:12-16 and 7:25 have NO TOC pericope. HEAD-ONLY override class:
        # the A'raf head is BARE-marker'd ('7 سورة الأعراف مكية و هي مائتان
        # و ست آية 206' — print count 206 = Tanzil surah-7, agrees; NO
        # tashkeel in this early-print region) and sits MID-vol1-p.222 at
        # orig char 1847 with the 6:165 tail ('…وَ إِنَّهُ لَغَفُورٌ
        # رَحِيمٌ') preceding -> keep-FROM at the own-head needle (the
        # session-32 surah-90 class); NO hi/cut needed (the plan end is
        # TOC-bounded — the head role is the only override here); head
        # needle count=1 in the pp.222-238 blob, leak-checks clean (zero
        # 7 refs before the head on p.222).
        "head": "7 \u0633\u0648\u0631\u0629 \u0627\u0644\u0623\u0639\u0631\u0627\u0641",
    },
}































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
    """Same v2 extraction as Majma: fence to td#book-page-content, drop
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
    seg = re.sub(r"^\d{1,4}\s+", "", seg)  # eshia prints the page number first
    return normalize(JUNK.sub(" ", seg))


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


def fold_with_map(s: str) -> tuple:
    """Fold exactly like mfold() but return (folded, imap) where imap[j] is
    the index in the ORIGINAL string of the source char of folded char j.
    Required so bare-fragment anchors found in folded coordinates can be
    mapped back to raw-blob coordinates for segmentation."""
    out = []
    imap = []
    last_ws = True  # suppress leading whitespace (matches mfold strip)
    for i, ch in enumerate(s):
        if TASHKEEL.match(ch) or QMARKS.match(ch) or CTRL.match(ch):
            continue
        if ch in BRACKETS:
            ch2 = " "
        elif ch in ("أ", "إ", "آ", "ٱ"):
            ch2 = "ا"
        elif ch == "ى":
            ch2 = "ي"
        elif ch == "ة":
            ch2 = "ه"
        else:
            ch2 = ch
        if ch2.isspace():
            if last_ws:
                continue
            last_ws = True
            ch2 = " "
        else:
            last_ws = False
        out.append(ch2)
        imap.append(i)
    folded = "".join(out).strip()
    if folded != mfold(s):
        raise AssertionError("fold_with_map disagrees with mfold")
    drop = len(out) - len(folded)  # trailing whitespace stripped
    return folded, imap[:len(imap) - drop] if drop else imap


LOOSE_MAP = str.maketrans({"ئ": "ا", "ؤ": "و", "ء": "ا"})


def nsfold(s: str, loose: bool = False) -> str:
    """Nospace fold for MATCHING ONLY: fold, then drop all whitespace and
    digits. Digits are Najaf-edition inline footnote markers (never part of
    a Quranic verse); whitespace placement diverges between the edition and
    Tanzil (e.g. "و يرث" vs "ويرث"). loose=True additionally normalizes
    hamza carriers (ئ/ؤ/ء), catching يسئلون vs يسألون class divergences."""
    f, _ = fold_with_map(s)
    ns = "".join(c for c in f if not c.isspace() and not c.isdigit())
    if loose:
        ns = ns.translate(LOOSE_MAP)
    return ns


def tanzil_index() -> dict:
    tree = ET.parse(ROOT / "raw" / "sources" / "tanzil-quran-simple.xml")
    idx = {}
    for sura in tree.getroot().iter("sura"):
        si = int(sura.attrib["index"])
        for aya in sura.iter("aya"):
            idx[f"{si}:{int(aya.attrib['index'])}"] = mfold(aya.attrib.get("text", ""))
    return idx


QUOTE_RE = re.compile(r"[«﴿]([^«»﴿﴾]{6,400})[»﴾]")


def match_refs(text: str, tz: dict) -> dict:
    """All verse refs whose text appears on this page (string matching only).
    Bracketed quotes AND bare >=25-char folded fragments both count; used by
    the debug probe."""
    out = {}
    candidates = []
    for m in QUOTE_RE.finditer(text):
        candidates.append((mfold(m.group(1)), m.start()))
    flat = mfold(text)
    for ref, ay in tz.items():
        if len(ay) >= 25 and ay in flat:
            candidates.append((ay, flat.find(ay)))
    for q, pos in candidates:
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
                out[key] = (q, best[1], pos)
    return out


def probe(v: int, p: int, tz: dict) -> dict:
    text = page_text(v, p)
    refs = match_refs(text, tz)
    maxref = max(refs.keys()) if refs else None
    return {"vol": v, "page": p, "bytes": len(text), "n_refs": len(refs),
            "refs": sorted(refs.keys()), "max_ref": maxref, "text": text}


# ---------------------------------------------------------------- TOC parsing

def fetch_toc(vol: int) -> str:
    return page_text(vol, TOC_PAGES[vol])


def parse_toc(text: str, vol: int) -> list:
    """TOC text -> pericope entries (surah, a, b, page, vol)."""
    out = []
    for m in PERICOPE_RE.finditer(text):
        s = int(m.group(1))
        rng = m.group(2)
        page = int(m.group(3))
        mv = VRANGE_RE.search(rng)
        if mv:
            a, b = int(mv.group(1)), int(mv.group(2))
        else:
            mv2 = VONE_RE.search(rng)
            if not mv2:
                continue
            a = b = int(mv2.group(1))
        if b >= a and page >= 1:
            out.append({"surah": s, "a": a, "b": b, "page": page, "vol": vol})
    return out


def load_pericopes(cache_only: bool = False) -> list:
    tocs = []
    for vol, tp in sorted(TOC_PAGES.items()):
        pf = PAGES / f"{vol}_{tp:03d}.html"
        if cache_only and not (pf.exists() and pf.stat().st_size > 12000):
            raise SystemExit(f"toc page missing from cache: {pf.name}")
        text = fetch_toc(vol)
        parsed = parse_toc(text, vol)
        if not parsed:
            raise SystemExit(f"TOC parse produced 0 pericopes for vol {vol}")
        tocs.extend(parsed)
    surahs = sorted(set(pc["surah"] for pc in tocs))
    print(f"TOC parsed: {len(tocs)} pericopes, surahs {surahs[0]}..{surahs[-1]} "
          f"({len(surahs)} surahs)")
    return tocs


# ingested verses per surah (from raw/*.json), resolved at fetch time
def ingested_targets() -> dict:
    targets = {}
    for jf in (ROOT / "raw").glob("*.json"):
        d = json.loads(jf.read_text(encoding="utf-8"))
        s, a = int(d["surah_number"]), int(d["ayah_number"])
        targets.setdefault(s, []).append(a)
    return {s: sorted(ay) for s, ay in targets.items()}


def compute_plan(pericopes: list, targets: dict, tz: dict = None,
                 content_extend: set = None) -> dict:
    """Plan per-surah fetch spans from the TOC pericope map.

    Returns {surah: {"vol", "lo", "hi", "pages", "missing_verses", "covered_verses"}}.
    A verse with no TOC pericope is genuinely uncovered by this work: it is
    listed in missing_verses and gets NO unit.

    content_extend: opt-in set of surahs whose span end-bound may be extended
    BEYOND the TOC bound by a content check. The edition TOC lists the page
    where a pericope STARTS; when the next surah's TOC start-page is off by
    one (al-Mulk: TOC says al-Qalam starts p.379, but p.379 demonstrably still
    carries al-Mulk commentary), the last page(s) of commentary would be
    silently dropped. Extension rule (deterministic, string-matching only,
    same grounding class as the anchor matcher): page hi+1 is added iff
    match_refs() on its own text finds >=1 verse-text ref of THIS surah;
    stops at the first page without such a ref, bounded by the volume's last
    content page. Never applied by default — pass the surah explicitly
    (e.g. `fetch 67`), so already-built substrate for other surahs cannot
    change underneath a verified build.
    """
    plan = {}
    all_pages = sorted(set((pc["page"], pc["vol"]) for pc in pericopes))
    for S, ayat in sorted(targets.items()):
        covered, missing = [], []
        for v in ayat:
            hit = [pc for pc in pericopes
                   if pc["surah"] == S and pc["a"] <= v <= pc["b"]]
            if hit:
                covered.append(min(hit, key=lambda pc: pc["page"]))
            else:
                missing.append(v)
        if not covered:
            plan[S] = {"vol": None, "lo": None, "hi": None, "pages": [],
                       "missing_verses": missing, "covered_verses": []}
            continue
        vol = covered[0]["vol"]
        lo = min(pc["page"] for pc in covered)
        hi = max(pc["page"] for pc in covered)
        # end bound: next pericope page strictly after hi (any surah, same vol).
        # No hi+2 cap: wide pericopes (e.g. Tawbah 37-118 @ p.290) legitimately
        # span many pages up to the next pericope.
        nxt = [p for (p, vv) in all_pages if vv == vol and p > hi]
        end = (min(nxt) - 1) if nxt else VOL_PAGES[vol][1]
        if end < hi:  # next pericope starts on the same page: keep fetching
            end = hi
        end = min(end, VOL_PAGES[vol][1])  # bound by volume content pages
        hi_eff = max(lo, end)
        if content_extend and S in content_extend and tz:
            # opt-in content-grounded extension (see docstring): extend while
            # the next page's own text still quotes THIS surah's verses.
            while hi_eff < VOL_PAGES[vol][1]:
                nxt_page = hi_eff + 1
                try:
                    text = page_text(vol, nxt_page)
                except Exception:
                    break
                refs = match_refs(text, tz)  # keys are (surah, ayah) tuples
                if not any(s == S for (s, _) in refs.keys()):
                    break
                hi_eff = nxt_page
                print(f"  content-extend surah {S}: TOC bound exceeded, page {vol}:{nxt_page} "
                      f"carries surah-{S} verse-text refs -> span extended")
        ov = QUMMI_SPAN_OVERRIDES.get(S)
        if ov and "hi" in ov:
            hi_eff = min(max(hi_eff, ov["hi"]), VOL_PAGES[vol][1])
        plan[S] = {"vol": vol, "lo": lo, "hi": hi_eff,
                   "missing_verses": missing,
                   "covered_verses": [v for v in ayat if v not in missing]}
    return plan


# ---------------------------------------------------------------- substrate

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


def build_all(tz: dict, cache_only: bool, plan_override: dict = None,
              content_extended: set = None):
    targets = ingested_targets()
    if plan_override is not None:
        plan = plan_override
    else:
        pericopes = load_pericopes(cache_only=cache_only)
        plan = compute_plan(pericopes, targets)
    # persist the content-extended surah set so every later fetch/rebuild
    # re-applies it automatically. Footgun this closes: `fetch 36` once
    # re-planned surah 67 WITHOUT its extension and silently shrank the
    # verified substrate (12 -> 8 anchored al-Mulk units) until the next
    # explicit `rebuild 55 67`. The extension decision itself stays
    # content-grounded per page (compute_plan re-derives it every run).
    plan["_content_extended"] = sorted(content_extended or [])
    (OUT / "fetch_plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    PAGES.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)
    report = {"surahs": {}, "pages": {}, "uncovered_verses": {}}
    plan_items = sorted((k, v) for k, v in plan.items() if isinstance(k, int))
    for S, sp in plan_items:
        if sp["vol"] is None:
            report["uncovered_verses"][str(S)] = sp["missing_verses"]
            print(f"surah {S}: NOT COVERED by Qummi per TOC ({len(sp['missing_verses'])} verses) - no units")
            continue
        if sp["missing_verses"]:
            report["uncovered_verses"][str(S)] = sp["missing_verses"]
        parts = []
        for p in range(sp["lo"], sp["hi"] + 1):
            pf = PAGES / f"{sp['vol']}_{p:03d}.html"
            if pf.exists() and pf.stat().st_size > 12000:
                html = pf.read_text(encoding="utf-8", errors="replace")
            elif cache_only:
                raise SystemExit(f"rebuild: cached page missing {pf.name}")
            else:
                html = fetch_page_cached(sp["vol"], p)
            if len(html) <= 12000:
                continue
            report["pages"][f"{sp['vol']}:{p}"] = {
                "sha256": sha256(pf.read_bytes()).hexdigest(), "bytes": len(html)}
            parts.append(f"### PAGE {sp['vol']}:{p}\n{page_text(sp['vol'], p)}")
        blob = "\n".join(parts)
        ov = QUMMI_SPAN_OVERRIDES.get(S)
        # session 24: "head" = keep-FROM-needle-onward cut (same grounding
        # class as the Mizan HEAD_CUT): when the span's FIRST page still
        # carries the PREVIOUS surah's tail before this surah's own head line
        # (surah 82: the Infitar head sits MID-p.409, the 81:29 tail precedes
        # it). Applied BEFORE the "cut" end-truncation; loud SystemExit if
        # the needle is absent (never guess).
        if ov and "head" in ov:
            hidx = blob.find(ov["head"])
            if hidx < 0:
                raise SystemExit(
                    f"surah {S}: wired head-cut needle not found in blob "
                    f"(never guess) — needle: {ov['head'][:24]}…")
            blob = blob[hidx:]
            print(f"  span override surah {S}: blob head-cut at own head "
                  f"({len(blob)} chars kept)")
        if ov and "cut" in ov:
            cut = blob.find(ov["cut"])
            if cut < 0:
                raise SystemExit(
                    f"surah {S}: wired head-cut needle not found in blob "
                    f"(never guess) — needle: {ov['cut'][:24]}…")
            blob = blob[:cut]
            print(f"  span override surah {S}: blob cut at next-pericope head "
                  f"({len(blob)} chars kept)")
        sub = TEXT / f"{S}_pages.txt"
        sub.write_text(blob + "\n", encoding="utf-8")
        rep = segment_surah(S, blob, targets.get(S, []), tz)
        report["surahs"][str(S)] = rep
        n_ok = sum(1 for vv in rep["verses"] if vv["anchored"])
        n_units = sum(1 for vv in rep["verses"] if vv.get("emit"))
        print(f"surah {S}: vol {sp['vol']} pages {sp['lo']}-{sp['hi']} | "
              f"substrate {len(blob)} chars | anchored {n_ok}/{len(rep['verses'])} | units {n_units}")
    (OUT / "extraction_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    n_unc = sum(len(v) for v in report["uncovered_verses"].values())
    print(f"uncovered verses (no TOC pericope, no unit): {n_unc}")


def scan_anchors(blob: str, S: int, tz: dict) -> list:
    """All surah-S verse anchors in RAW blob coordinates:
    (pos, ayah, frag_len, method). method is one of:
      bracket  - bracketed quote whose folded text contains the verse
      ns       - longest consecutive word-run matched ignoring whitespace and
                 digit divergence (Qummi's inline word-glosses between verse
                 phrases make full-verse contiguity impossible by design)
      loose    - ns run that additionally normalized hamza carriers
      short    - tiny opener verse (muqatta'ah etc.) matched as a whole word
                 with letter boundaries in the folded text
    """
    AR_LETTER = "\u0621-\u064A\u0671-\u06D3"
    out = []
    tz_s = {ref: ay for ref, ay in tz.items() if ref.startswith(f"{S}:")}
    for m in QUOTE_RE.finditer(blob):
        q_ns = nsfold(m.group(1))
        if len(q_ns) < 6:
            continue
        best = None  # (ayah, ratio)
        for ref, ay in tz_s.items():
            a_n = int(ref.split(":")[1])
            ay_ns = nsfold(ay)
            if len(ay_ns) < 10:
                continue
            if ay_ns in q_ns:
                ratio = len(ay_ns) / len(q_ns)
                if best is None or ratio > best[1]:
                    best = (a_n, ratio)
            elif q_ns in ay_ns and len(q_ns) >= 10:
                if best is None or best[1] < 1.0:
                    best = (a_n, 1.0)
        if best is not None and best[1] >= 0.55:
            out.append((m.start(), best[0], len(m.group(0)), "bracket"))
    # bare-fragment anchors: longest consecutive word-run per verse, with
    # position mapping back to raw coordinates via the nospace imap
    flat, imap = fold_with_map(blob)
    ns = "".join(c for c in flat if not c.isspace() and not c.isdigit())
    ns_imap = [imap[j] for j, c in enumerate(flat)
               if not c.isspace() and not c.isdigit()]
    ns_loose = ns.translate(LOOSE_MAP)
    MIN_RUN = 12     # reliable word-run length (nospace chars)
    MIN_LOOSE = 14   # hamza-loose runs need extra length to stay reliable
    for ref, ay in sorted(tz_s.items(), key=lambda kv: int(kv[0].split(":")[1])):
        a_n = int(ref.split(":")[1])
        ay_words = [w for w in ay.split(" ") if w]
        run, method = None, None
        # pass 1: exact nospace word-run
        best = (0, None)
        for i in range(len(ay_words)):
            cur = ""
            for j in range(i, len(ay_words)):
                cur += nsfold(ay_words[j])
                if cur not in ns:
                    break
                if len(cur) > best[0]:
                    best = (len(cur), cur)
        if best[0] >= MIN_RUN:
            run, method = best[1], "ns"
        else:
            # pass 2: hamza-loose word-run
            best_l = (0, None)
            for i in range(len(ay_words)):
                cur = ""
                for j in range(i, len(ay_words)):
                    cur += nsfold(ay_words[j], loose=True)
                    if cur not in ns_loose:
                        break
                    if len(cur) > best_l[0]:
                        best_l = (len(cur), cur)
            if best_l[0] >= MIN_LOOSE:
                run, method = best_l[1], "loose"
        if run is not None:
            hay = ns_loose if method == "loose" else ns
            pos = hay.find(run)
            while pos >= 0:
                if pos < len(ns_imap):
                    out.append((ns_imap[pos], a_n, len(run), method))
                pos = hay.find(run, pos + 1)
        elif len(nsfold(ay)) < MIN_RUN:
            # pass 3: tiny opener verse, whole-word with letter boundaries
            nsfull = nsfold(ay)
            if nsfull:
                for m2 in re.finditer(
                        f"(?<![{AR_LETTER}]){re.escape(nsfull)}(?![{AR_LETTER}])",
                        flat):
                    if m2.start() < len(imap):
                        out.append((imap[m2.start()], a_n, len(nsfull), "short"))
        else:
            # pass 4: GUARDED multi-word short-run exception (added 2026-12-04).
            # A verse can be quoted by the edition in a run of 11+ folded chars
            # that stays below the MIN_RUN=12 reliability floor (e.g. Qummi on
            # 55:43 quotes "هذه جهنم التي" = 11 nospace chars / 3 words). The
            # exception fires ONLY when all guards hold, so a looser matcher
            # cannot fabricate anchors:
            #   (a) the run is a contiguous IN-ORDER sequence of >= 3 verse
            #       words (multi-word phrases only — no single-word hits),
            #   (b) folded length >= 11 (the floor minus one char), exact fold,
            #   (c) the run occurs EXACTLY ONCE in the whole surah substrate
            #       (unique position -> unambiguous segment start),
            #   (d) attribution still rides on the edition's TOC pericope
            #       context, exactly like every other anchor class.
            best4 = (0, None)
            for i in range(len(ay_words)):
                cur = ""
                for j in range(i, len(ay_words)):
                    nxt = cur + nsfold(ay_words[j])
                    if nxt not in ns:
                        break
                    cur = nxt
                    if (j - i + 1) >= 3 and len(cur) > best4[0]:
                        best4 = (len(cur), cur)
            if best4[0] >= 11 and best4[1] is not None and ns.count(best4[1]) == 1:
                run, method = best4[1], "short_run"
                hay = ns
                pos = hay.find(run)
                while pos >= 0:
                    if pos < len(ns_imap):
                        out.append((ns_imap[pos], a_n, len(run), method))
                    pos = hay.find(run, pos + 1)
    out.sort(key=lambda f: (f[0], -f[2]))
    # de-duplicate: keep the strongest anchor at overlapping positions
    dedup = []
    for item in out:
        if dedup and item[1] == dedup[-1][1] and abs(item[0] - dedup[-1][0]) < 30:
            continue
        dedup.append(item)
    return dedup


def segment_surah(S: int, blob: str, targets: list, tz: dict) -> dict:
    """Cut per-verse segments; write per-verse text files; return report.

    A verse is EMITTED only when it has a real anchor in the substrate
    (bracketed quote or >=25-char folded fragment). Verses listed by the TOC
    but whose anchor cannot be found are flagged, not emitted (honest gap).
    """
    flat = scan_anchors(blob, S, tz)
    PAGE_MARK = re.compile(r"### PAGE \d+:\d+\n?")
    res = {"verses": []}
    for a in targets:
        cands = [f for f in flat if f[1] == a]
        flag = None
        emit = bool(cands)
        if cands:
            # longest quoted restatement of this ayah opens the segment
            anchor = max(cands, key=lambda f: f[2])
            nxt = [f[0] for f in flat if f[0] > anchor[0] and f[1] > a]
            if not nxt:  # boundary guard: cut at the next anchor of any verse
                nxt = [f[0] for f in flat if f[0] > anchor[0]]
            start, end = anchor[0], (min(nxt) if nxt else len(blob))
            if end <= start:
                end = len(blob)
            if anchor[3] == "loose":
                flag = ("anchor matched with hamza-loose folding (edition "
                        "orthography divergence; quote verbatim from substrate)")
            elif anchor[3] == "ns":
                flag = ("anchor matched ignoring intra-word spacing and inline "
                        "footnote markers (edition orthography; quote verbatim "
                        "from substrate)")
            elif anchor[3] == "short":
                flag = ("tiny opener verse anchored by whole-word match "
                        "(muqatta'ah-class opener; quote verbatim from substrate)")
            elif anchor[3] == "short_run":
                flag = ("multi-word short-run anchor: 11+ folded chars, >=3 verse "
                        "words, single occurrence in the surah substrate "
                        "(quote verbatim from substrate)")
        else:
            start, end = 0, 0
            flag = ("TOC lists a pericope but no quote anchor found in "
                    "substrate; verse skipped (honest gap)")
        seg = PAGE_MARK.sub("‖", blob[start:end]).strip() if emit else ""
        f = TEXT / f"{S}-{a:03d}.txt"
        f.write_text(seg + "\n", encoding="utf-8")
        res["verses"].append({
            "ref": f"{S}:{a}", "anchored": bool(cands), "emit": emit,
            "method": (max(cands, key=lambda f: f[2])[3] if cands else None),
            "flag": flag, "segment_chars": len(seg),
            "sha256": sha256(f.read_bytes()).hexdigest(),
        })
        if flag:
            print(f"  note {S}:{a} {flag}")
    return res


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "probe"
    if mode == "probe":
        tz = tanzil_index()
        v, p = int(sys.argv[2]), int(sys.argv[3])
        r = probe(v, p, tz)
        r.pop("text")
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    if mode == "toc":
        load_pericopes(cache_only=False)
        return
    if mode == "plan":
        extend = set(int(x) for x in sys.argv[2:]) if len(sys.argv) > 2 else set()
        pericopes = load_pericopes(cache_only=False)
        plan = compute_plan(pericopes, ingested_targets(), tanzil_index(), extend)
        for S, sp in sorted(plan.items()):
            if sp["vol"] is None:
                print(f"surah {S:2d}: NOT COVERED ({len(sp['missing_verses'])} verses)")
                continue
            miss = f" missing={sp['missing_verses']}" if sp["missing_verses"] else ""
            print(f"surah {S:2d}: vol {sp['vol']} pages {sp['lo']}-{sp['hi']}"
                  f" covered {len(sp['covered_verses'])}{miss}")
        return
    if mode in ("fetch", "rebuild"):
        # optional positional surahs: content-grounded span extension, opt-in
        # (see compute_plan docstring). The PERSISTED extend set from the last
        # build (_content_extended in fetch_plan.json) is always re-applied,
        # so a later `fetch <new_surah>` can no longer silently shrink an
        # already-verified span (surah-67 regression, fixed 2026-12-04).
        # No args and no prior build -> TOC-only spans.
        extend = set(int(x) for x in sys.argv[2:]) if len(sys.argv) > 2 else set()
        prior_pf = OUT / "fetch_plan.json"
        if prior_pf.exists():
            try:
                prior = json.loads(prior_pf.read_text(encoding="utf-8")).get(
                    "_content_extended", [])
                extend |= set(int(x) for x in prior)
                if extend:
                    print(f"content-extend set (persisted + args): {sorted(extend)}")
            except Exception as e:
                print(f"[warn] could not read prior fetch_plan.json: {e}")
        tz = tanzil_index()
        pericopes = load_pericopes(cache_only=(mode == "rebuild"))
        plan = compute_plan(pericopes, ingested_targets(), tz, extend)
        build_all(tz, cache_only=(mode == "rebuild"), plan_override=plan,
                  content_extended=extend)
        return
    print(__doc__)


if __name__ == "__main__":
    main()
