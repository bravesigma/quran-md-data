#!/usr/bin/env python3
"""
Ground the two Kitab al-Tafsir instances of the Ibrahim/Azar hadith that Ibn
Hajar's Fath al-Bari commentary (phase5-takhrij substrate) refers to alongside
#3350:

  bukhari:4768 — route of Ibrahim b. Tahman (عن ابن أبي ذئب عن سعيد بن أبي سعيد
                 المقبري عن أبيه عن أبي هريرة): "إن إبراهيم يرى أباه يوم
                 القيامة عليه الغبرة والقترة"
  bukhari:4769 — the abridged form of #3350's own route (إسماعيل عن أخيه عن
                 ابن أبي ذئب عن سعيد المقبري عن أبي هريرة): "يلقى إبراهيم
                 أباه يوم القيامة"

Route: sunnah.com INDIVIDUAL hadith pages (terms section 8 — individual-hadith
reproduction with attribution permitted; API not used, 403 without key). Two
individual pages only — NOT a collection snapshot. English translations
stripped before storage (same rule as fetch_sunnah_bukhari_3350.py).

Outputs (raw/sources/hadith_sahih_bukhari/):
  sunnah_com_bukhari_4768.html/.txt(+.sha256), sunnah_com_bukhari_4769.html/.txt
  extraction_report_phase2.json — provenance for both, incl. the Fath al-Bari
  linkage note (al-Salafiyya apparatus cross-ref "طرفاه في: ٤٧٦٨، ٤٧٦٩").

Pipeline order: fetch_sunnah_bukhari_3350.py -> fetch_takhrij_6_74.py -> THIS
              -> ground_takhrij_6_74.py -> verify.py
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
OUT = ROOT / "raw" / "sources" / "hadith_sahih_bukhari"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
STRIP_MARKER = "[sunnah.com English translation removed before storage; see retrieval_url]"

TARGETS = [
    # (number, url, expected folded fragments — fail loudly if missing)
    ("4768", "https://sunnah.com/bukhari:4768",
     ["ابن ابي ذئب", "سعيد بن ابي سعيد", "راي اباه", "الغبره"]),
    ("4769", "https://sunnah.com/bukhari:4769",
     ["ابن ابي ذئب", "سعيد المقبري", "يلقي ابراهيم", "حرمت الجنه"]),
]


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    last = None
    for _ in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8"), resp.geturl()
        except Exception as e:
            last = e
            print(f"  retrying ({e})")
    raise RuntimeError(f"fetch failed twice: {url}: {last}")


def parse_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    ar = soup.find(class_="arabic_hadith_full")
    ar_ch = soup.find(class_="arabicchapter")
    en = soup.find(class_="english_hadith_full")
    return {
        "arabic_matn": ar.get_text(" ", strip=True) if ar else None,
        "arabic_chapter": ar_ch.get_text(strip=True) if ar_ch else None,
        "english_present": en is not None,
    }


def strip_english(html: str) -> str:
    return re.sub(
        r'(<div class="english_hadith_full)[^"]*(">).*?(</div>)',
        r"\1\2" + STRIP_MARKER + r"\3",
        html, flags=re.S)


def fold(s: str) -> str:
    t = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", s)
    for a in ("أ", "إ", "آ", "ٱ", "ا"):
        t = t.replace(a, "ا")
    t = t.replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"\s+", "", t)


def write_file(path: Path, data: str) -> str:
    path.write_text(data, encoding="utf-8")
    digest = sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results = []
    for num, url, expect in TARGETS:
        html, final_url = fetch(url)
        fields = parse_page(html)
        if not fields["arabic_matn"]:
            sys.exit(f"FAIL: bukhari:{num} — arabic_hadith_full not found (layout changed?)")
        f = fold(fields["arabic_matn"])
        missing = [e for e in expect if fold(e) not in f]
        if missing:
            sys.exit(f"FAIL: bukhari:{num} matn missing expected fragments {missing}; "
                     f"matn head: {fields['arabic_matn'][:120]!r}")
        sha_capture = sha256(html.encode("utf-8")).hexdigest()
        sha_html = write_file(OUT / f"sunnah_com_bukhari_{num}.html", strip_english(html))
        sha_txt = write_file(OUT / f"sunnah_com_bukhari_{num}.txt", fields["arabic_matn"])
        results.append({
            "hadith_number": num,
            "role": ("Kitab al-Tafsir bab {wa-la tukhzini yawma yub'athun} — parallel "
                     "instance of the Ibrahim/Azar hadith named by Fath al-Bari "
                     "(al-Salafiyya apparatus cross-ref 'طرفاه في: ٤٧٦٨، ٤٧٦٩')"),
            "retrieval_url": final_url,
            "retrieval_date": now,
            "capture_sha256_full_page": sha_capture,
            "stored_html_sha256_english_stripped": sha_html,
            "substrate_txt_sha256": sha_txt,
            "substrate_chars": len(fields["arabic_matn"]),
            "arabic_chapter": fields["arabic_chapter"],
            "english_translation_stored": False,
            "expected_fragments_found": True,
        })
        print(f"OK bukhari:{num} — {len(fields['arabic_matn'])} chars, "
              f"substrate sha {sha_txt[:12]}…")
        print(f"   matn: {fields['arabic_matn'][:160]!r}")

    report = {
        "purpose": "phase5-takhrij: direct grounding of Bukhari's two Kitab al-Tafsir "
                   "instances of the Ibrahim/Azar hadith complex, so the composite "
                   "'compiler-condition admission' basis rests on Bukhari's own text, "
                   "not on the Fath al-Bari editorial cross-reference alone.",
        "targets": results,
        "route_and_license_basis": {
            "api_attempted": "not attempted again (known 403 without key, 2026-11-27)",
            "pages_fetched": len(results),
            "basis": "sunnah.com terms section 8 (verbatim-quoted in sources/manifest.json "
                     "hadith_sahih_bukhari entry): individual-hadith reproduction for "
                     "didactic/research purposes permitted; no scraping, no bulk endpoints, "
                     "no collection snapshot; English translations stripped before storage",
        },
    }
    (OUT / "extraction_report_phase2.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"report: {OUT / 'extraction_report_phase2.json'}")


if __name__ == "__main__":
    main()
