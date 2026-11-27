#!/usr/bin/env python3
"""
Grounding substrate for hadith_sahih_bukhari — Sahih al-Bukhari #3350 (linked to 6:74).

Route: sunnah.com INDIVIDUAL hadith page (https://sunnah.com/bukhari:3350).
License basis (per sources/manifest.json hadith_kutub_sittah entry, terms_verified=true,
verbatim quote of sunnah.com/about section 8): "Reproducing individual hadith or
selections of hadith for a teaching/didactic/presentation purpose is permitted."
This fetches exactly TWO individual hadith pages (#3350 grounding target, #3351 as an
auxiliary conflation check) — NOT a collection snapshot; no scraping of listing /
search / bulk endpoints; API (key-gated) was attempted separately and returned 403
without a key, so the individual-page route is the only route used.

Outputs (raw/sources/hadith_sahih_bukhari/):
  sunnah_com_bukhari_3350.html      — captured page HTML, sunnah.com English
                                      translation REMOVED (copyrighted translation
                                      not redistributed; retrieval evidence kept)
  sunnah_com_bukhari_3350.txt       — verbatim Arabic matn block (G2 gate substrate)
  aux_check_bukhari_3351.html       — auxiliary conflation-check capture (same rules)
  *.sha256                          — sha256 sidecars
  extraction_report.json            — provenance: URLs, retrieval date, shas, parsed
                                      fields, aux check result

Pipeline order: build_audit_mvp.py -> THIS -> register_bukhari_source.py
              -> ground_sunni_6_74.py -> verify.py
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
URL_3350 = "https://sunnah.com/bukhari:3350"
URL_3351 = "https://sunnah.com/bukhari:3351"
STRIP_MARKER = "[sunnah.com English translation removed before storage; see retrieval_url]"


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    last = None
    for attempt in (1, 2):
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
    en = soup.find(class_="english_hadith_full")
    ar_ch = soup.find(class_="arabicchapter")
    en_ch = soup.find(class_="englishchapter")
    crumbs = soup.select(".breadcrumb, .crumbs, .collection_summary")
    return {
        "arabic_matn": ar.get_text(" ", strip=True) if ar else None,
        "arabic_chapter": ar_ch.get_text(strip=True) if ar_ch else None,
        "english_chapter": en_ch.get_text(strip=True) if en_ch else None,
        "english_present": en is not None,
        "grade_elements_on_page": bool(soup.find(class_="hadith_grade")),
        "breadcrumb_text": " | ".join(
            c.get_text(" | ", strip=True) for c in crumbs[:1]) or None,
    }


def strip_english(html: str) -> str:
    """Remove the sunnah.com English translation block from the stored capture.

    The Arabic matn (the G2 verification substrate) is kept; the copyrighted
    English translation is not redistributed."""
    return re.sub(
        r'(<div class="english_hadith_full)[^"]*(">).*?(</div>)',
        r"\1\2" + STRIP_MARKER + r"\3",
        html, flags=re.S)


def write_file(path: Path, data: str) -> str:
    path.write_text(data, encoding="utf-8")
    digest = sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # --- 3350: grounding target -------------------------------------------
    html_3350, final_3350 = fetch(URL_3350)
    fields = parse_page(html_3350)
    if not fields["arabic_matn"]:
        sys.exit("FAIL: arabic_hadith_full not found on page — layout changed?")
    if "إِبْرَاهِيم" not in fields["arabic_matn"] or "يَوْمَ الْقِيَامَةِ" not in fields["arabic_matn"]:
        sys.exit("FAIL: retrieved matn does not match the Ibrahim/Azar eschatological "
                 "hadith (missing إِبْرَاهِيم / يَوْمَ الْقِيَامَةِ) — wrong page?")

    sha_capture = sha256(html_3350.encode("utf-8")).hexdigest()
    sha_stored_html = write_file(OUT / "sunnah_com_bukhari_3350.html",
                                 strip_english(html_3350))
    sha_substrate = write_file(OUT / "sunnah_com_bukhari_3350.txt",
                               fields["arabic_matn"])

    # --- 3351: auxiliary conflation check (legacy summary says 'hyena-like') -
    html_3351, final_3351 = fetch(URL_3351)
    f3351 = parse_page(html_3351)
    aux = {
        "url": final_3351,
        "matn_length": len(f3351["arabic_matn"] or ""),
        "contains_ta_hul (تعحول)": bool(f3351["arabic_matn"] and "تعحول" in f3351["arabic_matn"]),
        "contains_dhihk (ذِيخ)": bool(f3351["arabic_matn"] and "ذِيخ" in f3351["arabic_matn"]),
    }
    aux["stored_sha256"] = write_file(OUT / "aux_check_bukhari_3351.html",
                                      strip_english(html_3351))

    report = {
        "grounding_target": {
            "collection_source_id": "hadith_sahih_bukhari",
            "hadith_number": "3350",
            "retrieval_url": final_3350,
            "retrieval_date": now,
            "capture_sha256_full_page": sha_capture,
            "stored_html_sha256_english_stripped": sha_stored_html,
            "substrate_txt_sha256": sha_substrate,
            "substrate_chars": len(fields["arabic_matn"]),
            "arabic_chapter": fields["arabic_chapter"],
            "english_chapter": fields["english_chapter"],
            "grade_elements_on_page": fields["grade_elements_on_page"],
            "english_translation_stored": False,
            "english_translation_note": (
                "sunnah.com English translation present on live page but removed from "
                "the stored capture (copyrighted translation not redistributed); "
                "retrieval evidence = capture_sha256_full_page + retrieval_url/date"),
        },
        "aux_conflation_check_3351": aux,
        "route_and_license_basis": {
            "api_attempted": "https://api.sunnah.com/v1/ with X-API-Key: returned 403 Forbidden without a key",
            "pages_fetched": 2,
            "basis": "sunnah.com terms section 8 (verbatim-quoted in sources/manifest.json "
                     "hadith_kutub_sittah entry): individual-hadith reproduction for "
                     "didactic/research purposes permitted; no scraping, no bulk endpoints, "
                     "no collection snapshot",
        },
        "pipeline_note": "substrate .txt is the G2 verbatim gate reference; "
                         "data/hadith.jsonl text_ar must be a byte-level substring of it",
    }
    (OUT / "extraction_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    print(f"3350 matn: {len(fields['arabic_matn'])} chars | substrate sha {sha_substrate[:12]}…")
    print(f"3351 aux check: تعحول={aux['contains_ta_hul (تعحول)']} "
          f"ذِيخ={aux['contains_dhihk (ذِيخ)']}")
    print(f"report: {OUT / 'extraction_report.json'}")


if __name__ == "__main__":
    main()
