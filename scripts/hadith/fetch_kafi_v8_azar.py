#!/usr/bin/env python3
"""
Fetch the Al-Kafi hadith grounding substrate (v8, pp 366-367, hadith 558:
"أنّ آزَرَ أَبا إِبراهيم ع كان منجّماً لنمرود..." — Abu Basir <- Abu Ayyub
al-Khazzaz <- Hisham ibn Salim <- Ibn Abi Umayr <- Ibrahim ibn Ali <- Ali ibn
Ibrahim <- al-Kulayni, matn authority Imam al-Sadiq).

Route: ar.lib.eshia.ir book 11005 (al-Kafi, al-Islamiyyah ed., Ghaffari/Akhundi)
— the SAME host already classified use_with_notice for Majma' al-Bayan (86854)
and Tafsir al-Qummi (12015). TWO individual print pages fetched; NOT bulk; the
host's AI widgets (translation/summary/i'rab) are not used.

Substrate: normalized main-text of print pages 366-367 (trailing footnote
apparatus blocks excluded from the substrate — they stay in the stored raw HTML
captures; page join = single space). G2: data/hadith.jsonl text_ar must be a
byte-level substring of this substrate.

Outputs under raw/sources/hadith_al_kafi/:
  kafi_v8_p366.html / kafi_v8_p367.html (+ .sha256)   raw captures
  kafi_v8_p366-367.txt  (+ .sha256)                    G2 gate substrate
  extraction_report.json                               provenance

Pipeline order: build_audit_mvp.py -> THIS -> register_kafi_eshia.py
              -> ground_imami_6_74.py -> verify.py
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "raw" / "sources" / "hadith_al_kafi"
BOOK = 11005
VOL = 8
PAGES = (366, 367)
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
JUNK = re.compile(r"[\u200c\u200e\u200f\u202a-\u202e\ufeff\u0640]")
TASH = re.compile(r"[\u064B-\u065F\u0670\u0640]")


def mfold(s: str) -> str:
    """Aggressive folding for CHECKS ONLY (never stored)."""
    s = TASH.sub("", s)
    for a in ("أ", "إ", "آ", "ٱ", "ا"):
        s = s.replace(a, "ا")
    return s
# trailing footnote apparatus of each print page (separable in the Ghaffari
# edition's eshia rendering)
FOOT_366 = " [8] [1] قوله"
FOOT_367 = " [1] الغار"


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for _ in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8"), resp.geturl()
        except Exception as e:
            last = e
            print(f"  retrying ({e})")
    raise RuntimeError(f"fetch failed twice: {url}: {last}")


def page_main_text(html: str, foot_marker: str) -> str:
    """eshia page -> normalized main text, footnote block cut at foot_marker."""
    soup = BeautifulSoup(html, "html.parser")
    content = soup.find("td", id="book-page-content")
    if content is None:
        sys.exit("FAIL: td#book-page-content missing — layout changed?")
    for junk in content.find_all(class_="sticky-menue"):
        junk.decompose()
    seg = content.get_text(" ", strip=True)
    seg = re.sub(r"^\d{1,4}\s+", "", seg)
    t = re.sub(r"\s+", " ", JUNK.sub(" ", seg))
    i = t.find(foot_marker)
    if i < 0:
        sys.exit(f"FAIL: footnote marker {foot_marker!r} not found — extraction drift?")
    return t[:i]


def write_file(path: Path, data: str) -> str:
    path.write_text(data, encoding="utf-8")
    digest = sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    mains, reports = [], {}
    for p, foot in zip(PAGES, (FOOT_366, FOOT_367)):
        html, final = fetch(f"https://ar.lib.eshia.ir/{BOOK}/{VOL}/{p}")
        main = page_main_text(html, foot)
        if p == 366 and "ازر ابا ابراهيم" not in mfold(main):
            sys.exit("FAIL: p366 main text missing the Azar hadith — wrong page?")
        if p == 367 and "منجما" not in mfold(main):
            sys.exit("FAIL: p367 main text missing the continuation — wrong page?")
        sha_cap = sha256(html.encode("utf-8")).hexdigest()
        sha_html = write_file(OUT / f"kafi_v{VOL}_p{p}.html", html)
        mains.append(main)
        reports[p] = {
            "retrieval_url": final,
            "retrieval_date": now,
            "capture_sha256_full_page": sha_cap,
            "stored_html_sha256": sha_html,
            "main_text_chars": len(main),
            "footnote_block_cut_at": foot,
            "footnote_policy": "footnote apparatus excluded from substrate; "
                               "present in stored raw HTML; inline [n] markers "
                               "inside the quote retained verbatim (flagged)",
        }

    substrate = mains[0] + " " + mains[1]
    if "ان آزَرَ أبا إِبراهيم ع كان منجّماً" not in mfold(substrate) and \
            mfold("أَنَّ آزَرَ أَبَا إِبْرَاهِيمَ ع كَانَ مُنَجِّماً") not in mfold(substrate):
        sys.exit("FAIL: cross-page hadith slice not contiguous in substrate — "
                 "page join drift?")
    sha_sub = write_file(OUT / f"kafi_v{VOL}_p{PAGES[0]}-{PAGES[1]}.txt", substrate)

    report = {
        "source_id": "hadith_al_kafi",
        "edition": "al-Rawda, vol 8, pp 366-367, al-Islamiyyah ed. (Ghaffari/Akhundi) "
                   "as served by ar.lib.eshia.ir book 11005",
        "hadith_number_in_edition": "558",
        "route": "eshia use_with_notice host precedent (books 86854, 12015); 2 pages, "
                 "individual hadith grounding, no bulk, AI widgets not used",
        "pages": reports,
        "substrate_txt_sha256": sha_sub,
        "substrate_chars": len(substrate),
        "substrate_note": "main text of pp 366-367 concatenated with a single space at "
                          "the page join; hadith 558 spans the join",
        "pipeline_note": "substrate .txt is the G2 verbatim gate reference; "
                         "data/hadith.jsonl text_ar must be a byte-level substring of it",
    }
    (OUT / "extraction_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"hadith 558 substrate: {len(substrate)} chars | sha {sha_sub[:12]}…")
    print(f"pages: {[reports[p]['retrieval_url'] for p in PAGES]}")


if __name__ == "__main__":
    main()
