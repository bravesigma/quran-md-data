#!/usr/bin/env python3
"""
Phase 4 (Imami gap): fetch Majma' al-Bayan (Tabrisi, d. 548 AH) Arabic text
from the digital library of Madrasat al-Fiqahah (ar.lib.eshia.ir), Dar
al-Ma'rifah edition, and extract per-verse commentary segments for the
already-ingested verse set.

Determinism rules (project constitution):
  - NO recall: every verse segment is anchored by a quote whose folded text
    matches the stored Tanzil verse text (pure string matching).
  - Raw page HTML is stored per page with sha256; normalized substrate text
    files are stored per surah and per verse; G2 verifies quotes verbatim
    against the per-verse files.
  - Normalization applied to substrate: remove bidi/ZWNJ/ZWJ control chars,
    collapse runs of whitespace. Diacritics and edition punctuation are kept
    verbatim.

Usage:
  fetch_majma_eshia.py probe V P        # inspect one page (debug)
  fetch_majma_eshia.py locate           # find surah start pages
  fetch_majma_eshia.py fetch            # fetch spans + build substrate + report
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
WORK = "tafsir_majma_albayan"
OUT = ROOT / "raw" / "sources" / WORK
PAGES = OUT / "pages"
TEXT = OUT / "text"

BOOK = 86854
BASE = f"https://ar.lib.eshia.ir/{BOOK}"
UA = {"User-Agent": "Mozilla/5.0 (compatible; quran-md-research/0.1; academic verbatim-extraction pipeline)"}
SLEEP = 0.65

# target surahs = surahs of the 192 ingested verses; anchors known from TOC
TARGETS = {
    1: {"start": (1, 87), "name": "الفاتحة"},
    2: {"start": (1, 111), "name": "البقرة"},
    6: {"vol_guess": [5, 6], "name": "الأنعام"},
    9: {"vol_guess": [7, 8], "name": "التوبة"},
    14: {"vol_guess": [8, 9], "name": "إبراهيم"},
    19: {"vol_guess": [9, 10], "name": "مريم"},
    60: {"vol_guess": [10], "name": "المجادلة"},
    71: {"vol_guess": [10], "name": "نوح"},
    72: {"vol_guess": [10], "name": "الجن"},
}

TASHKEEL = re.compile(r"[\u064B-\u0652\u0670\u0640]")
QMARKS = re.compile(r"[\u06D6-\u06ED\u08A0-\u08FF\u08D3-\u08FF]")
CTRL = re.compile(r"[\u200B-\u200F\u202A-\u202E\u2060-\u206F\uFEFF]")
SURAH_HEAD = re.compile(r"\((\d+)\)\s+سورة\s+([^\n(]{1,30})")
JUNK = re.compile(r"جستجوی سریع.*?اعراب گذاری", re.DOTALL)
BRACKETS = "«»﴿﴾()[]{}<>\"'.,:;!?؟،؛…ـ"


def http_get(url: str, retries: int = 3) -> str:
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", errors="replace")
        except Exception as e:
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
    """Normalize a stored page HTML into the book-content text only.

    v2 extraction: fence to td#book-page-content (the book text container),
    drop the sticky-menue tool chrome inside it, and strip the leading
    printed page number. Site nav, header, footer (Book_Title edition line)
    and tool panels never enter the substrate. Inline edition footnotes stay
    in the flow — they are flagged downstream, never silently dropped.
    """
    soup = BeautifulSoup(html, "html.parser")
    content = soup.find("td", id="book-page-content")
    if content is None:
        # defensive fallback to the v1 fencing (should not trigger on eshia)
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
    """Fetch (cache-first) a page and return its normalized CONTENT text."""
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


QUOTE_RE = re.compile(r"[«﴿]([^«»﴿﴾]{6,400})[»﴾]")


def match_refs(text: str, tz: dict) -> dict:
    """All verse refs whose text appears quoted on this page (string matching)."""
    out = {}
    for m in QUOTE_RE.finditer(text):
        q = mfold(m.group(1))
        if len(q) < 6:
            continue
        best = None
        for ref, ay in tz.items():
            if ay in q:
                # full verse inside a larger quoted span -> require decent coverage
                ratio = len(ay) / len(q)
                if best is None or ratio > best[1]:
                    best = (ref, ratio)
            elif q in ay and len(q) >= 10:
                # contiguous fragment of a long verse -> size guard instead of
                # ratio (a 10+ char folded Quranic fragment is a reliable anchor)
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


def ref_key(ref) -> tuple:
    s, a = str(ref).split(":")
    return (int(s), int(a))


def probe(v: int, p: int, tz: dict) -> dict:
    text = page_text(v, p)
    heads = [(int(m.group(1)), m.group(2).strip()) for m in SURAH_HEAD.finditer(text)]
    refs = match_refs(text, tz)
    maxref = max(refs.keys()) if refs else None
    return {"vol": v, "page": p, "bytes": len(text), "surah_heads": heads,
            "refs": sorted(refs.keys()), "max_ref": maxref, "text": text}


def locate(surah: int, tz: dict, vols: list, pmax: int = 560) -> tuple:
    """Stride-scan + bisect within each candidate volume; return (vol,page)."""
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
            if any(h[0] == surah for h in r["surah_heads"]):
                return (v, p)
            if r["max_ref"] is None:
                continue
            hits.append((p, r["max_ref"]))
            time.sleep(SLEEP)
        # bisect between the brackets around target
        below = [h for h in hits if h[1] < target]
        above = [h for h in hits if h[1] > target]
        if below and above:
            lo, hi = max(below)[0], min(above)[0]
            while hi - lo > 1:
                mid = (lo + hi) // 2
                r = probe(v, mid, tz)
                time.sleep(SLEEP)
                if any(h[0] == surah for h in r["surah_heads"]):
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
        found = {}
        if (OUT / "anchors.json").exists():
            found = json.loads((OUT / "anchors.json").read_text(encoding="utf-8"))
        for s in (6, 9, 14, 19, 60):
            key = str(s)
            if key in found:
                continue
            (v, p) = locate(s, tz, TARGETS[s].get("vol_guess", [5]))
            found[key] = {"vol": v, "page": p, "url": page_url(v, p)}
            print(f"surah {s}: vol {v} page {p}  ({page_url(v, p)})")
            (OUT / "anchors.json").write_text(
                json.dumps(found, ensure_ascii=False, indent=1), encoding="utf-8")
            time.sleep(SLEEP)
        print(json.dumps(found, ensure_ascii=False, indent=1))
        return
    if mode == "fetch":
        fetch_all(tz)
        return
    if mode == "rebuild":
        build_all(tz, cache_only=True)
        return
    print(__doc__)


# ingested verses per surah (from raw/*.json), resolved at fetch time
def ingested_targets() -> dict:
    targets = {}
    for jf in (ROOT / "raw").glob("*.json"):
        d = json.loads(jf.read_text(encoding="utf-8"))
        s, a = int(d["surah_number"]), int(d["ayah_number"])
        targets.setdefault(s, []).append(a)
    return {s: sorted(ay) for s, ay in targets.items()}


# walk spans resolved by the locate scans (2026-11-27; 67 added 2026-12-04
# via scripts/locate_majma_67.py; 71 added 2026-12-05 via
# scripts/locate_majma_71.py: stride-walk from the Mulk span end, walk-forward
# evidence = 71 head at vol10 p540, 72 head at vol10 p550)
SPANS = {
    1: [(1, 87, 110)],
    2: [(1, 111, 210), (1, 380, 416)],
    6: [(4, 481, 514)],
    9: [(5, 108, 121)],
    14: [(6, 486, 496)],
    19: [(6, 773, 826)],
    55: [(9, 296, 320)],
    60: [(9, 405, 419)],
    67: [(10, 486, 491)],
    # 76 added 2026-12-09 (session 18): located by content probe walk in vol 10 —
    # 75 refs end p.607, first 76-carrying page p.608, 76 refs (incl. 76:31, the
    # last ayah) run through p.626, p.627 carries no verse refs (divider),
    # surah 77 opens p.628. Span excludes the empty divider page.
    76: [(10, 608, 626)],
    # 77 added 2026-12-09 (session 19): probe walk (scripts/diag_walk_s77.py
    # majma 628 645) — 77 refs run p.628 (77:2/5/6) through p.636 (max 77:46),
    # p.637 carries the An-Naba head (78, 'النبإ مكية و آياتها أربعون') with a
    # 78:40 ref — span pp.628-636, exclusive of the 78-head page.
    77: [(10, 628, 636)],
    # 78 added 2026-12-09 (session 20): probe walk (scripts/diag_walk_s78.py
    # majma 637 650) — p.637 carries the An-Naba head (78, 'النبإ مكية و
    # آياتها أربعون' = 40 ayat, matching Tanzil) with a 78:40 ref, 78 refs run
    # p.639 (78:1-5) through p.647 (78:38-40), p.648 tail (no refs), p.649
    # carries the An-Nazi'at head (79, 'النازعات مكية و آياتها ست و أر' = 46
    # ayat, matching Tanzil) — span pp.637-648, all 40 ayat represented
    # (78:1 refs p.639, 78:40 refs p.647), exclusive of the 79-head page.
    78: [(10, 637, 648)],
    # 79 added 2026-12-10 (session 21): probe walk (scripts/diag_walk_s78.py
    # majma 649 670) — An-Nazi'at head 'النازعات مكية و آياتها ست و أر' (= 46
    # ayat, matching Tanzil) at the TOP of p.649; 79 refs run p.651 (79:6/8)
    # through p.660 (max 79:46); p.661 TOP carries the Abasa head (80, 'عبس
    # مكية و آياتها ثنتان و أربع') — span pp.649-660, exclusive of the
    # 80-head page.
    79: [(10, 649, 660)],
    # 80 added 2026-12-10 (session 22): probe walk (scripts/diag_walk_s78.py
    # majma 661 676) — Abasa head (80, 'عبس مكية و آياتها ثنتان و أربع' = 42
    # ayat) at the TOP of p.661; the print's 42 COUNTS THE SUBSTRATE WAY (the
    # sha256-anchored Tanzil uthmani substrate also has 42 ayat for surah 80:
    # ووجوه يومئذ عليها غبرة / ترهقها قترة are separate ayat 40+41, verified
    # programmatically via the index attributes; scaffold gate 42/42 zero
    # mismatches); 80 refs run p.663 (80:20/23) through p.669 (80:42), p.662
    # apparatus-only; p.670 TOP carries the Takwir head (81, 'التكوير مكية و
    # آياتها تسع و عش' = 29 ayat, matching Tanzil) — span pp.661-669,
    # exclusive of the 81-head page, no cut needed (head at page top).
    80: [(10, 661, 669)],
    71: [(10, 540, 549)],
    # 72 added 2026-12-05 via dense probe walk (scripts evidence in commit
    # message): 72 head at vol10 p550 (edition TOC line itself says
    # "الجن مكية و آياتها ثمان و عشرو" = 28 ayat, matching Tanzil), last
    # verse-text refs on p562-563 (72:27, 72:28), 73 head at vol10 p565
    72: [(10, 550, 564)],
    # 36 added 2026-12-08 (queue item 2): the 2026-12-04 availability audit
    # (coverage_note_surah_036.json) found vols 2/3/7/8 serving 91-byte stubs;
    # the vol-8 TAIL now serves content (p500 = Luqman refs, p680 = 36:83,
    # p740 = 38:31) and the volume TOC served at out-of-range p860 lists
    # "(36) سورة يس مكية و آياتها ثلاث و ثمانون (83) 646" with الصافات at
    # 681 — span (8, 646, 680), TOC-pinned both ends
    36: [(8, 646, 680)],
    # 81 added 2026-12-10 (session 23): probe walk (scripts/diag_walk_s78.py
    # majma 670 676) + folded-page scan — Takwir head 'التكوير مكية و آياتها
    # تسع و عش' (= 29 ayat, matching Tanzil) at the TOP of p.670; 81 refs run
    # p.671 (81:9) through p.676 (81:26), commentary (incl. footnoted الخنس
    # 81:15-16 and بضنين 81:19/24 back-refs) continues through p.678 with ZERO
    # 81/82-title hits in the folded text of pp.676-678; the Infitar head
    # '(82) سورة انفطرت مكية و آياتها تسع عشرة (19)' (= 19 ayat, matching
    # Tanzil) opens p.679 — span pp.670-678, exclusive of the 82-head page.
    81: [(10, 670, 678)],
    # 82 added 2026-12-10 (session 24): probe walk (scripts/diag_walk_s78.py
    # majma 679 690) — Infitar head 'انفطرت مكية و آياتها تسع عشرة' (= 19
    # ayat, matching Tanzil) at the TOP of p.679 (nrefs=0 on the head page,
    # no preceding-surah tail -> no HEAD_CUT); 82 refs run p.680 (82:19 بحث
    # area, with a 2:175 cross-ref) through p.683 (82:12/13/15/18/19);
    # p.684 is a 205-byte empty divider (zero refs — excluded per the
    # session-18 surah-76 divider precedent); the Mutaffifin head
    # 'المطففين مكية و آياتها ست و ثل(اث وثلاثون)' (= 36 ayat, matching
    # Tanzil) opens p.685 with a 83:29 ref — span pp.679-683, exclusive of
    # divider + 83-head page, no cut needed.
    82: [(10, 679, 683)],
    # 83 added 2026-12-10 (session 25): probe walk (scripts/diag_walk_s78.py
    # majma 685 695) — Mutaffifin head 'المطففين مكية و آياتها ست و ثل(اث
    # وثلاثون)' (= 36 ayat, matching Tanzil) at the TOP of p.685 (one 83:29
    # ref on the head page belongs to the 83 section itself, no preceding-surah
    # tail -> no HEAD_CUT); 83 refs run p.686 (83:3) through p.694 (83:34/
    # 83:36 — the LAST ayah, among cross-refs 2:9); the Inshiqaq head
    # 'انشقت مكية و آياتها خمس و عشرو' (= 25 ayat, matching Tanzil) opens
    # p.695 — span pp.685-694, exclusive of the 84-head page, no cut needed.
    83: [(10, 685, 694)],
    # 84 added 2026-12-11 (session 26): probe walk (scripts/diag_walk_s78.py
    # majma 695 712 + probe_s84_majma_head.py) — Inshiqaq head 'انشقت مكية و
    # آياتها خمس و عشرون (25)' (= 25 ayat, matching Tanzil) at the TOP of
    # p.695 (char 16 of 426 bytes; one 17:71 cross-ref on the head page, no
    # preceding-surah tail -> no HEAD_CUT). The print's own apparatus notes
    # the count variant (عدد آيها ثلاث و عشرون بصري شامي و خمس في الباقي =
    # 22 Basri-Shami / 25 in the rest) — the substrate (Kufan) count 25
    # governs, print head count agrees. 84 refs run p.696-698 (84:6/84:14)
    # through p.702 (84:15/84:20/84:22, max 84:22; the 84:23-25 tail refs sit
    # in بحث blocks the ref parser does not surface — anchoring is
    # QUOTE_RE-based, discovered honestly at fetch time); the Buruj head
    # '(85) سورة البروج مكية و آياتها ثنتان و عشرون (22)' (= 22 ayat, matching
    # Tanzil) opens p.703 (461-byte pure head page, nrefs=0, no 84 content —
    # probe printed the full page text) — span pp.695-702, exclusive of the
    # 85-head page, no cut needed.
    84: [(10, 695, 702)],
    # 85 added 2026-12-11 (session 27): probe walk (scripts/diag_walk_s78.py
    # majma 703 712) — Buruj head '(85) سورة البروج مكية و آياتها ثنتان و ع
    # (شرون)' (= 22 ayat, matching Tanzil) at the TOP of p.703 (461-byte pure
    # head page, nrefs=0, no 84 content — already probe-verified by session
    # 26 with the full page text printed, no preceding-surah tail -> no
    # HEAD_CUT). 85 refs run p.704 (85:12) through p.711 (85:17/85:21/
    # 85:22 — max 85:22, the LAST ayah; pp.706-708 carry zero surfaced refs:
    # commentary + cross-ref blocks 2:143/24:24/33:45 inside the 85 بحث);
    # the Tariq head '(86) سورة الطارق مكية و آياتها سبع عشرة' (= 17 ayat,
    # matching Tanzil) opens p.712 (433-byte pure head page) — span
    # pp.703-711, exclusive of the 86-head page, no cut needed.
    85: [(10, 703, 711)],
    # 86 added 2026-12-11 (session 28): probe walk
    # (scripts/probe_s86_majma_span.py, majma 712 717) — Tariq head
    # '(86) سورة الطارق مكية و آياتها سبع عشرة (17)' (= 17 ayat, matching
    # Tanzil substrate count derived FIRST from the sha-pinned XML) at the
    # TOP of p.712 (433-byte pure head page, nrefs=0, no 85 content —
    # already probe-verified by session 27 with the full page text printed,
    # no preceding-surah tail -> no HEAD_CUT). 86 refs run p.713 (86:4)
    # through p.716 (86:13/86:15/86:17 — max 86:17, the LAST ayah); the
    # A'la head '(87) سورة الأعلى مكية و آياتها تسع عشرة (19)' (= 19 ayat,
    # matching Tanzil) opens p.717 (pure head page, top of page) — span
    # pp.712-716, exclusive of the 87-head page, no cut needed; zero 86
    # refs beyond the span (pp.717-718 leak-check clean).
    86: [(10, 712, 716)],
    # 87 added 2026-12-11 (session 29): probe walk
    # (scripts/probe_s87_majma_span.py, majma 717 723) — A'la head
    # '(87) سورة الأعلى مكية و آياتها تسع عشرة (19)' (= 19 ayat, matching
    # Tanzil substrate count derived FIRST from the sha-pinned XML) at the
    # TOP of p.717 (head-marker '(87)' at char 6; one 87:1 ref on the head
    # page belongs to the 87 section itself, no preceding-surah tail -> no
    # HEAD_CUT). 87 refs run p.719 (87:1/87:5/87:9) through p.722 (87:18 —
    # max surfaced ref; p.718 is a 723-byte light page with zero surfaced
    # refs inside the span, pp.720-721 carry the 87:6-87:14 discussion among
    # cross-refs); the Ghashiyah head '(88) سورة الغاشية مكية و آياتها ست و
    # عش(رون)' (= 26 ayat, matching Tanzil) opens p.723 (431-byte pure head
    # page, nrefs=0, no 87 content) — span pp.717-722, exclusive of the
    # 88-head page, no cut needed; zero 87 refs beyond the span
    # (pp.723-724 leak-check clean).
    87: [(10, 717, 722)],
    # 88 added 2026-12-12 (session 30): probe walk
    # (scripts/probe_s88_majma_span.py, majma 723 736) — Ghashiyah head
    # '(88) سورة الغاشية مكية و آياتها ست و عش(رون)' (= 26 ayat, matching
    # Tanzil substrate count derived FIRST from the sha-pinned XML) at the
    # TOP of p.723 (431-byte pure head page, head-marker '(88)' at char 6,
    # nrefs=0, no 87 content — session-29 already verified the pure-head
    # class, no preceding-surah tail -> no HEAD_CUT). 88 refs run p.725
    # (88:1/88:2/88:23/88:24) through p.729 (88:25/88:26 — max 88:26, the
    # LAST ayah; p.724 is a 1490-byte light page with zero surfaced refs
    # inside the span); the Fajr head '(89) سورة الفجر مكية و آياتها ثلاثون'
    # (= 30 ayat, matching Tanzil surah-89) opens p.730 (671-byte pure head
    # page, nrefs=88=0) — span pp.723-729, exclusive of the 89-head page, no
    # cut needed; zero 88 refs beyond the span (pp.730+ leak-check clean).
    88: [(10, 723, 729)],
    # 89 added 2026-12-11 (session 31): probe walk
    # (scripts/probe_s89_majma_span.py, majma 730 743) — Fajr head
    # '(89) سورة الفجر مكية و آياتها ثلاثون' (= 30 ayat, matching Tanzil
    # substrate count derived FIRST from the sha-pinned XML) at the TOP of
    # p.730 (671-byte pure head page, head-marker '(89)' at char 6,
    # nrefs-before=0 — session-30 already verified the pure-head class, no
    # preceding-surah tail -> no HEAD_CUT). 89 refs run p.732 (89:25) through
    # p.742 (89:27/89:28/89:29 — the walk's first stop at p.742 still had 89
    # refs running, extended once to find the Balad head); the Balad head
    # '(90) سورة البلد مكية و آياتها عشرون' (= 20 ayat, matching Tanzil
    # surah-90) opens p.743 (495-byte pure head page, nrefs 88/89/90 = 0 on
    # the head page) — span pp.730-742, exclusive of the 90-head page, no
    # cut needed; zero 89 refs beyond the span (pp.743+ leak-check clean).
    89: [(10, 730, 742)],
    # 90 added 2026-12-12 (session 32): probe walk
    # (scripts/probe_s90_majma_span.py, majma 743 752) — Balad head
    # '(90) سورة البلد مكية و آياتها عشرون' (= 20 ayat, matching Tanzil
    # substrate count derived FIRST from the sha-pinned XML) at the TOP of
    # p.743 (495-byte pure head page, head-marker '(90)' at char 6,
    # session-31 already verified the pure-head class, no preceding-surah
    # tail -> no HEAD_CUT). 90 refs run p.744 (90:11/13/17) through p.751
    # (90:15/17/18/19/20 — the LAST ayah surfaced there; the walk extended
    # once past p.749 to find the Shams head); the Shams head '(91) سورة
    # الشمس مكية و آياتها خمس عشرة' (= 15 ayat, matching Tanzil surah-91)
    # opens p.752 (792-byte page, head at char 11, nrefs 90 = 0 on the head
    # page) — span pp.743-751, exclusive of the 91-head page, no cut needed;
    # zero 90 refs beyond the span (pp.752+ leak-check clean).
    90: [(10, 743, 751)],
    # 91 added 2026-12-13 (session 33): probe walk
    # (scripts/probe_s91_majma_span.py, majma 752 757) — Shams head
    # '(91) سورة الشمس مكية و آياتها خمس عشرة' (= 15 ayat, matching Tanzil
    # substrate count derived FIRST from the sha-pinned XML) opens p.752
    # (session-32 evidence: head-marker '(91)' at char 6, no preceding-surah
    # tail -> no HEAD_CUT). 91 refs run p.753 (91:1-4) through p.756
    # (91:13/14 — the LAST ayah surfaced there); the Layl head '(92) سورة
    # الليل مكية و آياتها إحدى و عشر' opens p.757 (313-byte pure head page,
    # zero 91 refs) — span pp.752-756, exclusive of the 92-head page, no cut
    # needed; zero 91 refs beyond the span (pp.757+ leak-check clean). NOTE:
    # the print's own Layl head-line says 'إحدى و عشر' (11) — an upstream
    # print anomaly (Tanzil surah-92 = 21); informational only, the span
    # does not depend on the next surah's count.
    91: [(10, 752, 756)],
    # 92 added 2026-12-13 (session 34): probe walk
    # (scripts/probe_s92_majma_span.py, majma 757 762) — Layl head
    # '(92) سورة الليل مكية و آياتها إحدى و عشر' opens p.757 (session-33
    # evidence: 313-byte pure head page, head-marker '(92)' at char 6, zero
    # 91 refs; NOTE the print's own head-line says 'إحدى و عشر' (11) — an
    # upstream print anomaly, Tanzil surah-92 = 21, informational only). 92
    # refs run p.759 (92:4) through p.761 (92:20 — the LAST ayah surfaced
    # there); the Dhuha head '(93) سورة الضحى مكية و آياتها إحدى عشرة'
    # opens p.762 (510-byte pure head page, zero 92 refs) — span pp.757-761,
    # exclusive of the 93-head page, no cut needed; zero 92 refs beyond the
    # span (pp.762+ leak-check clean).
    92: [(10, 757, 761)],
    # 93 added 2026-12-13 (session 35): probe walk
    # (scripts/probe_s93_majma_span.py, majma 762 769) — Dhuha head
    # '(93) سورة الضحى مكية و آياتها إحدى عشرة' opens p.762 (session-34
    # evidence: 510-byte pure head page, head-marker '(93)' at char 6, zero
    # 92 refs; print count 11 = Tanzil surah-93, NO upstream anomaly this
    # time). 93 refs run p.764 (93:9/11) through p.768 (93:4 — the LAST ayah
    # surfaced there); the Sharh head '(94) سورة الشرح مكية و آياتها ثمان'
    # opens p.769 (760-byte pure head page, zero 93 refs) — span pp.762-768,
    # exclusive of the 94-head page, no cut needed; zero 93 refs beyond the
    # span (pp.769+ leak-check clean).
    93: [(10, 762, 768)],
    # 94 added 2026-12-13 (session 36): probe walk
    # (scripts/probe_s94_majma_span.py, majma 769 774) — Sharh head
    # '(94) سورة الشرح مكية و آياتها ثمان' opens p.769 (session-35
    # evidence: 760-byte pure head page, '(94)' head-marker at char 6, zero
    # 93 refs; print count 8 = Tanzil surah-94). 94 refs run p.770 (94:3)
    # through p.772 (94:5); p.773 (752B pericope tail) carries zero surfaced
    # ref markers but sits inside the span; the Tin head '(95) سورة التين
    # مكية و آياتها ثمان' opens p.774 (614-byte pure head page, zero 94
    # refs) — span pp.769-773, exclusive of the 95-head page, no cut needed;
    # zero 94 refs beyond the span (pp.774+ leak-check clean).
    94: [(10, 769, 773)],
    # 95 added 2026-12-13 (session 37): probe walk
    # (scripts/probe_s95_majma_span.py, majma 774 778) — Tin head
    # '(95) سورة التين مكية و آياتها ثمان' opens p.774 (session-36
    # evidence: 614-byte pure head page, '(95)' head-marker at char 6, zero
    # 94 refs; print count 8 = Tanzil surah-95). 95 refs run p.775 (95:4)
    # through p.777 (95:7); the Alaq head '(96) سورة العلق مكية و آياتها
    # تسع عشرة' opens p.778 (490-byte pure head page, zero 95 refs) —
    # span pp.774-777, exclusive of the 96-head page, no cut needed; zero
    # 95 refs beyond the span (pp.778+ leak-check clean).
    95: [(10, 774, 777)],
    # 96 added 2026-12-13 (session 38): probe walk
    # (scripts/probe_s96_majma_span.py, majma 778 784) — Alaq head
    # '(96) سورة العلق مكية و آياتها تسع عشرة' opens p.778 (session-37
    # evidence: 490-byte pure head page, '(96)' head-marker at char 6, zero
    # 95 refs; print count 19 = Tanzil surah-96). 96 refs run pp.779-783
    # (max surfaced 18); the Qadr head '(97) سورة القدر مكية و آياتها خمس'
    # opens p.784 (900-byte pure head page, zero 96 refs) — span pp.778-783,
    # exclusive of the 97-head page, no cut needed; zero 96 refs beyond the
    # span (pp.784+ leak-check clean).
    96: [(10, 778, 783)],
    # 97 added 2026-12-13 (session 39): probe walk
    # (scripts/probe_s97_majma_span.py, majma 784 791) — Qadr head
    # '(97) سورة القدر مكية و آياتها خمس' opens p.784 (session-37
    # evidence: 900-byte pure head page, '(97)' head-marker at char 6, zero
    # 96 refs; print count 5 = Tanzil surah-97). 97 refs run pp.785-790
    # (max surfaced 5); the Bayyinah head '(98) سورة البينة مدنية و آياتها
    # ثمان' opens p.791 — span pp.784-790, exclusive of the 98-head page,
    # no cut needed; zero 97 refs beyond the span (pp.791+ leak-check clean).
    97: [(10, 784, 790)],
    # 98 added 2026-12-14 (session 40): probe walk
    # (scripts/probe_s98_majma_span.py, majma 791 796) — Bayyinah head
    # '(98) سورة البينة مدنية و آياتها ثمان' opens p.791 (session-39
    # evidence: '(98)' head-marker at char 6, zero 97 refs; print count 8 =
    # Tanzil surah-98). 98 refs run pp.792-795 (max surfaced 8); the
    # Zalzalah head '(99) سورة الزلزلة مدنية و آياتها ثمان' opens p.796 —
    # span pp.791-795, exclusive of the 99-head page, no cut needed; zero
    # 98 refs beyond the span (pp.796+ leak-check clean).
    98: [(10, 791, 795)],
    # 99 added 2026-12-14 (session 41): probe walk
    # (scripts/probe_s99_majma_span.py, majma 796 801) — Zalzalah head
    # '(99) سورة الزلزلة مدنية و آياتها ثمان' opens p.796 TOP char 6
    # (session-40 evidence: '(99)' head-marker at char 6, zero 98 refs;
    # print count 8 = Tanzil surah-99). 99 refs run pp.796-800 (max
    # surfaced 7); the Adiyat head '(100) سورة العاديات مكية و آياتها إحدى
    # عشرة' opens p.801 — span pp.796-800, exclusive of the 100-head page,
    # no cut needed; zero 99 refs beyond the span (pp.801+ leak-check
    # clean).
    99: [(10, 796, 800)],
    # 100 added 2026-12-14 (session 42): probe walk
    # (scripts/probe_s100_majma_span.py, majma 801 806) — Adiyat head
    # '(100) سورة العاديات مكية و آياتها إحدى عشرة' opens p.801 (session-41
    # evidence: '(100)' head-marker at char 6, zero 99 refs; print count 11
    # = Tanzil surah-100). 100 refs run pp.801-805 (max surfaced 11); the
    # Qari'ah head '(101) سورة القارعة مكية و آياتها إحدى عشر' opens p.806 —
    # span pp.801-805, exclusive of the 101-head page, no cut needed; zero
    # 100 refs beyond the span (pp.806+ leak-check clean).
    100: [(10, 801, 805)],
    # 101 added 2026-12-14 (session 43): probe walk
    # (scripts/probe_s101_majma_span.py, majma 806 810) — Qari'ah head
    # '(101) سورة القارعة مكية و آياتها إحدى عشر' opens p.806 (session-42
    # evidence: '(101)' head-marker at char 6, zero 100 refs; print count 11
    # = Tanzil surah-101). 101 refs run pp.807-809 (max surfaced 11 — the
    # full count); the Takathur head '(102) سورة التكاثر مكية و آياتها ثمان'
    # opens p.810 — span pp.806-809, exclusive of the 102-head page, no cut
    # needed; zero 101 refs beyond the span (pp.810+ leak-check clean).
    101: [(10, 806, 809)],
    # 102 added 2026-12-14 (session 44): probe walk
    # (scripts/probe_s102_majma_span.py, majma 810 814) — Takathur head
    # '(102) سورة التكاثر مكية و آياتها ثمان' opens p.810 (session-43
    # evidence: '(102)' head-marker at char 6, zero 101 refs; print count 8
    # = Tanzil surah-102). 102 refs run pp.810-813 (max surfaced 7); the
    # 'Asr head '(103) سورة العصر مكية و آياتها ثلاث' opens p.814 (the
    # session-43 walk pin re-verified) — span pp.810-813, exclusive of the
    # 103-head page, no cut needed; zero 102 refs beyond the span
    # (pp.814+ leak-check clean).
    102: [(10, 810, 813)],
    # 103 added 2026-12-14 (session 45): probe walk
    # (scripts/probe_s103_majma_span.py, majma 814 816) — 'Asr head
    # '(103) سورة العصر مكية و آياتها ثلاث' opens p.814 (session-44
    # evidence: '(103)' head-marker at char 6, zero 102 refs; print count 3
    # = Tanzil surah-103). 103 refs run pp.814-815 (max surfaced 2); the
    # Humazah head '(104) سورة الهمزة مكية و آياتها تسع' opens p.816 (the
    # session-44 walk pin re-verified) — span pp.814-815, exclusive of the
    # 104-head page, no cut needed; zero 103 refs beyond the span
    # (pp.816+ leak-check clean).
    103: [(10, 814, 815)],
    # 104 added 2026-12-14 (session 46): probe walk
    # (scripts/probe_s104_majma_span.py, majma 816 820) — Humazah head
    # '(104) سورة الهمزة مكية و آياتها تسع' opens p.816 (session-45
    # evidence: '(104)' head-marker at char 6, zero 103 refs; print count 9
    # = Tanzil surah-104). 104 refs run pp.816-819 (max surfaced 9 — the
    # full count); the Fil head '(105) سورة الفيل مكية و آياتها خمس' opens
    # p.820 (the session-44 walk pin re-verified) — span pp.816-819,
    # exclusive of the 105-head page, no cut needed; zero 104 refs beyond
    # the span (pp.820+ leak-check clean).
    104: [(10, 816, 819)],
    # 105 added 2026-12-14 (session 47): probe walk via the GENERIC
    # probe (scripts/probe_majma_generic.py, majma 820 827) — Fil head
    # '(105) سورة الفيل مكية و آياتها خمس' opens p.820 (session-44/46
    # evidence: '(105)' head-marker at char 6, zero 104 refs; print count 5
    # = Tanzil surah-105). 105 refs run pp.820-826 (max surfaced 5); the
    # Quraysh head '(106) سورة قريش مكية و آياتها أربع' opens p.827 — span
    # pp.820-826, exclusive of the 106-head page, no cut needed; the p.828
    # 105:5 ref is a CROSS-REFERENCE inside Quraysh's own pericope (the
    # ilaf discourse cites the Fil year — the page also carries 106:1
    # refs), documented in the probe output (xref_pages_beyond_span), NOT
    # a span leak; zero true leaks beyond the span.
    105: [(10, 820, 826)],
    # 106 added 2026-12-14 (session 48): probe walk via the GENERIC
    # probe (scripts/probe_majma_generic.py, majma 827 832) — Quraysh head
    # '(106) سورة قريش مكية و آياتها أربع' opens p.827 (session-47 probe
    # evidence: '(106)' head-marker at char 6, zero 105-span refs; print
    # count 4 = Tanzil surah-106). 106 refs run pp.827-831 (max surfaced 4
    # — the full count); the Ma'un head '(107) سورة الماعون مكية و آياتها
    # سبع' opens p.832 (the session-47 walk pin) — span pp.827-831,
    # exclusive of the 107-head page, no cut needed; zero 106 refs beyond
    # the span (pp.832+ leak-check clean; the p.828 105:5 xref inside
    # Quraysh's own pericope is INSIDE this span — the ilaf discourse,
    # faithfully part of the 106 commentary text).
    106: [(10, 827, 831)],
    # 107 added 2026-12-15 (session 49): probe walk via the GENERIC
    # probe (scripts/probe_majma_generic.py, majma 832 0) — Ma'un head
    # '(107) سورة الماعون مكية و آياتها سبع' opens p.832 TOP char 6
    # (session-48 probe evidence re-verified; print count 7 = Tanzil
    # surah-107). 107 refs run pp.832-834 (surfaced 1/2/4/5, max 5); the
    # Kawthar head '(108) سورة الكوثر' opens p.835 — span pp.832-834,
    # exclusive of the 108-head page, no cut needed; zero 107 refs beyond
    # the span (pp.835+ leak-check clean).
    107: [(10, 832, 834)],
    # 108 added 2026-12-15 (session 50): probe walk via the GENERIC
    # probe (scripts/probe_majma_generic.py, majma 835 839) — Kawthar head
    # '(108) سورة الكوثر مكية و آياتها ثلاث' opens p.835 TOP char 6
    # (session-49 probe evidence re-verified; print count 3 = Tanzil
    # surah-108). 108 refs run pp.835-838 (surfaced 1/3); the Kafirun head
    # '(109) سورة الكافرون' opens p.839 — span pp.835-838, exclusive of the
    # 109-head page, no cut needed; zero 108 refs beyond the span (pp.839+
    # leak-check clean).
    108: [(10, 835, 838)],
    # 109 added 2026-12-15 (session 51): probe walk via the GENERIC
    # probe (scripts/probe_majma_generic.py, majma 839 0) — Kafirun head
    # '(109) سورة الكافرون مكية و آياتها ست' opens p.839 TOP char 6
    # (session-50 probe evidence re-verified; print count 6 = Tanzil
    # surah-109). 109 refs run pp.839-842 (surfaced 1/2); the Nasr head
    # '(110) سورة النصر' opens p.843 — span pp.839-842, exclusive of the
    # 110-head page, no cut needed; zero 109 refs beyond the span (pp.843+
    # leak-check clean).
    109: [(10, 839, 842)],
    # 110 added 2026-12-15 (session 52): probe walk via the GENERIC
    # probe (scripts/probe_majma_generic.py, majma 843 0) — Nasr head
    # '(110) سورة النصر مدنية و آياتها ثلاث' opens p.843 TOP char 6
    # (session-51 probe evidence re-verified; print count 3 = Tanzil
    # surah-110). 110 refs run pp.843-849 (surfaced 3); the المسد head
    # '(111) سورة المسد' opens p.850 — span pp.843-849, exclusive of the
    # 111-head page, no cut needed; zero 110 refs beyond the span (pp.850+
    # leak-check clean).
    110: [(10, 843, 849)],
    # session 53 (2026-12-15): المسد head '(111) سورة المسد مكية و آياتها خمس'
    # (print count 5 = Tanzil surah-111; the Majma print titles surah-111
    # المسد vs Qummi's اللَّهَب — per-print naming difference documented)
    # opens p.850 TOP char 6 (session-52 probe evidence re-verified); 111
    # refs run pp.850-853 (surfaced 3/4/5, max 5); the Ikhlas head
    # '(112) سورة الإخلاص مكية و آياتها أربع' (print count 4 = Tanzil —
    # the Majma print AGREES with the substrate, only the Qummi print
    # carries the 5-count quirk) opens p.854 -> span exclusive of it, no
    # cut; leak-checks clean.
    111: [(10, 850, 853)],
    # session 54 (2026-12-15): الإخلاص head '(112) سورة الإخلاص مكية و
    # آياتها أربع' (print count 4 = Tanzil — the Majma print AGREES with the
    # substrate, only the Qummi print carries the 5-count quirk) opens
    # p.854 TOP char 6; 112 refs run pp.854-863 (surfaced 1/2/4, max 4);
    # the Falaq head '(113) سورة الفلق مكية و آياتها خمس' (print count 5 =
    # Tanzil) opens p.864 -> span exclusive of it, no cut; leak-checks
    # clean.
    112: [(10, 854, 863)],
    # session 55 (2026-12-15): الفلق head '(113) سورة الفلق مكية و آياتها
    # خمس' (print count 5 = Tanzil — agrees) opens p.864 TOP char 6; 113
    # refs run pp.864-866 (surfaced 1/2, max 2 — the small Falaq pericope;
    # merged recovery at ingest covers the rest per the s111/s112
    # precedent); the Nas head '(114) سورة الناس مكية و آياتها ست' (print
    # count 6 = Tanzil — agrees) opens p.867 -> span exclusive of it, no
    # cut; leak-checks clean.
    113: [(10, 864, 866)],
    # session 56 (2026-12-15): LAST-SURAH class — الناس head '(114) سورة
    # الناس مكية و آياتها ست' (print count 6 = Tanzil — agrees; the توضيح
    # on p.867 says مدنية — the revelation-place dispute documented IN THE
    # PRINT, matching the Mizan print title) opens p.867 TOP char 6; 114
    # refs run pp.868-869 (surfaced 1/2/4 and 2/3/4/5 — max 5 = the FULL
    # count); p.870 = prose discussion tail (zero refs, Nas-themed); the
    # print's BACK-MATTER (duplicated TOC 'الجزء العاشر 427 (62) سورة
    # الجمعة…', 9,468 chars each) starts p.871 -> span exclusive of it, NO
    # cut (the structural back-matter boundary replaces the next-head
    # bound — no surah 115 exists); leak-checks clean.
    114: [(10, 867, 870)],
    # session 57 (2026-12-15): المائدة head '(5) سورة المائدة مدنية و
    # آياتها عشرون و مائة' (print count 120 = Tanzil — agrees) opens vol3
    # p.231 TOP char 6; 5 refs run pp.231-418 (surfaced up to 119; p.418 =
    # 91-char fragment tail with an An'am xref); the print's BACK-MATTER
    # (duplicated TOC 'الجزء الثالث 3 (4) سورة النساء…', 7,323 chars each)
    # starts p.419 -> span exclusive of it, NO cut (the surah-114
    # structural-boundary class — the next surah's head lives cross-volume
    # in vol 4); leak-checks clean.
    5: [(3, 231, 418)],
    # session 58 (2026-12-16): الأعراف head '(7) سورة الأعراف مكية و آياتها
    # ست و مائتان (206)' (print count 206 = Tanzil — agrees) opens vol4
    # p.608 TOP char 6 (the '(1) - ' 6-char artifact precedes — the s5
    # p.231 class); the print's توضيح records a Medinan opinion (قتادة و
    # الضحاك) against the head's مكية — documented, api Meccan (the s114
    # dispute class). SCOPE-BOUNDED span for the 1-100 targets: p.699 refs
    # {99}, p.700 refs {100,101} (the 7:100-101 group discussion — 100 is a
    # target, p.700 must be inside), pp.701-702 are ref-less lughat of the
    # same region, p.703 jumps to {106,107} -> end at 700 (the surah-6
    # partial-scope precedent); leak-checks clean.
    7: [(4, 608, 700)],
}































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


def build_all(tz: dict, cache_only: bool):
    """Rebuild substrate + per-verse segments + report from stored page HTML.

    cache_only=True never touches the network and fails loudly if any span
    page is missing from the cache (used by the `rebuild` mode).
    """
    targets = ingested_targets()
    PAGES.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)
    report = {"surahs": {}, "pages": {}}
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
        sub = TEXT / f"{S}_pages.txt"
        sub.write_text(blob + "\n", encoding="utf-8")
        rep = segment_surah(S, blob, targets.get(S, []), tz)
        report["surahs"][str(S)] = rep
        n_ok = sum(1 for vv in rep["verses"] if vv["anchored"])
        print(f"surah {S}: substrate sha={sha256(sub.read_bytes()).hexdigest()[:12]}… anchored {n_ok}/{len(rep['verses'])}")
    (OUT / "extraction_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


def fetch_all(tz: dict):
    build_all(tz, cache_only=False)


def scan_anchors(blob: str, S: int, tz: dict) -> list:
    """All surah-S quote anchors in blob coordinates: (pos, ayah, quote_len)."""
    out = []
    tz_s = {ref: ay for ref, ay in tz.items() if ref.startswith(f"{S}:")}
    for m in QUOTE_RE.finditer(blob):
        q = mfold(m.group(1))
        if len(q) < 6:
            continue
        best = None  # (ayah, ratio)
        for ref, ay in tz_s.items():
            a_n = int(ref.split(":")[1])
            if ay in q and len(ay) / len(q) >= 0.55:
                if best is None or len(ay) > len(tz_s[f"{S}:{best}"]):
                    best = a_n
            elif q in ay and len(q) >= 10:
                if best is None:
                    best = a_n
        if best is not None:
            out.append((m.start(), best, len(m.group(0))))
    out.sort()
    return out


def segment_surah(S: int, blob: str, targets: list, tz: dict) -> dict:
    """Cut per-verse segments; write per-verse text files; return report."""
    flat = scan_anchors(blob, S, tz)
    PAGE_MARK = re.compile(r"### PAGE \d+:\d+\n?")
    res = {"verses": []}
    for a in targets:
        cands = [f for f in flat if f[1] == a]
        flag = None
        if cands:
            # longest quoted restatement of this ayah opens the segment
            anchor = max(cands, key=lambda f: f[2])
            nxt = [f[0] for f in flat if f[0] > anchor[0] and f[1] > a]
            start, end = anchor[0], (min(nxt) if nxt else len(blob))
        else:
            # session-58 inversion guard (the session-1 Qummi hardening
            # class): an unanchored verse's window must open at the LAST
            # anchor position BEFORE it IN BLOB ORDER and close at the NEXT
            # anchor position AFTER that IN BLOB ORDER. The naive
            # min(ayah<a)/min(ayah>a) pair inverts when the print's apparatus
            # quotes out-of-order verses early in the blob (surah 7's head
            # page p.608 carries apparatus refs {29,137}: for 7:6 the naive
            # end bound lands INSIDE the head page, before the 7:2-5
            # discussion -> 0-char window). The guard keeps the merged
            # segment non-empty and honest; never guessed.
            prev = [f[0] for f in flat if f[1] < a]
            start = max(prev) if prev else 0
            nxt = [f[0] for f in flat if f[0] > start]
            end = min(nxt) if nxt else len(blob)
            if end <= start:
                end = len(blob)
            flag = "short/unmatchable ayah; segment merged with neighboring verse discussion (detection limit)"
        seg = PAGE_MARK.sub("‖", blob[start:end]).strip()
        f = TEXT / f"{S}-{a:03d}.txt"
        f.write_text(seg + "\n", encoding="utf-8")
        res["verses"].append({
            "ref": f"{S}:{a}", "anchored": bool(cands), "flag": flag,
            "segment_chars": len(seg), "sha256": sha256(f.read_bytes()).hexdigest(),
        })
        if flag:
            print(f"  note {S}:{a} {flag}")
    return res


if __name__ == "__main__":
    main()
