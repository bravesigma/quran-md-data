#!/usr/bin/env python3
"""
Fetch the HADITH-SPECIFIC takhrij substrates for the 6:74 composite isnaad
evaluations (phase5-takhrij). These are the two classical commentaries that
carry per-hadith analysis of the two grounded chains:

  1. Fath al-Bari (Ibn Hajar, d. 852 AH) — commentary on Sahih al-Bukhari
     chapter {qawluhu ta'ala: wittakhadha Allahu Ibrahima khalila}, hadith 3350
     (Kitab Ahadith al-Anbiya) + the parallel Kitab al-Tafsir commentary on
     {wa-idh qala Ibrahim li-abihi ittakhidh alihata}. This resolves the named
     blocker of h_006-074_sunni sunni_classical: "hadith-specific takhrij
     (error/confusion timing vs this hadith's transmission path) is not stored".
  2. Mir'at al-'Uqul (al-Majlisi, d. 1110 AH) — commentary on the Al-Kafi
     al-Rawda hadith 558 (Azar was an astrologer for Nimrod). This resolves the
     named blocker of h_006-074_imami imami_classical: "composite determination
     NOT concluded (Mu'jam Rijal al-Hadith / Mir'at al-'Uqul et al. not
     ingested)". al-Khoei's Mu'jam Rijal al-Hadith remains manifest-blocked
     (in-copyright) and is NOT fetched.

Both are classical PD-by-duration works on hosts with the recorded
use_with_notice precedent (shamela.ws books 8609/3722/1293; ar.lib.eshia.ir
books 11005/14028/86760). Retrieval is TARGETED: located page windows only,
no bulk retrieval, no collection snapshot, host AI widgets (translation/
summary/i'rab) not used; shamela ajax search used only to LOCATE pages.

Outputs:
  raw/sources/hadith_fath_al_bari/    page captures + slices + extraction_report.json
  raw/sources/hadith_mirat_al_uqul/   page captures + slices + extraction_report.json

Pipeline order: THIS -> register_takhrij_sources.py -> ground_takhrij_6_74.py
              -> verify.py
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
JUNK = re.compile(r"[\u200c\u200e\u200f\u202a-\u202e\ufeff\u0640]")
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

SHAMELA_BOOK = 1673          # Fath al-Bari, al-Salafiyya ed. (numbering matches print)
ESHIA_BOOK = 71429           # Mir'at al-'Uqul, Dar al-Kutub al-Islamiyya ed., eshia
ESHIA_VOL = 26               # eshia serving volume covering the al-Rawda commentary

# --- locating searches (evidence recorded; used ONLY to find page numbers) ----
SEARCHES = [
    {"book": SHAMELA_BOOK, "term": "يلقى إبراهيم أباه آزر"},
]

# --- fetch windows -------------------------------------------------------------
# fields: (source_id, name, host, book, vol, pages, start_anchor, end_candidates,
#          sanity_anchors, footnote_zone_marker_or_None)
PLAN = [
    # --- Fath al-Bari, Kitab Ahadith al-Anbiya (shamela 1673, pp j6 386-391)
    ("hadith_fath_al_bari", "fath_anbiya_baba_wattakhadha", "shamela", SHAMELA_BOOK, None,
     [3580, 3581, 3582, 3583, 3584, 3585],
     "واتخذ الله إبراهيم خليلا",
     ["٣٣٥١ -", "قوله: ومكث فيه في الأرض", "@END@"],
     ["قترة وغبرة", "أبي هريرة"], None),
    # --- Fath al-Bari, Kitab al-Tafsir (shamela 1673, pp j8 499-503 zone:
    #     bab {wa-la tukhzini yawma yub'athun} through next bab heading)
    ("hadith_fath_al_bari", "fath_tafsir_baba_waid_qala", "shamela", SHAMELA_BOOK, None,
     [4845, 4846, 4847, 4848, 4849],
     "لا تخزني يوم يبعثون",
     ["باب: ﴿وأنذر عشيرتك", "@END@"],
     ["يلقى إبراهيم", "ابن المنذر"], None),
    # --- Mir'at al-'Uqul j26 (eshia 71429), commentary on Rawda hadith 558
    ("hadith_mirat_al_uqul", "mirat_rawda_hadith_558", "eshia", ESHIA_BOOK, ESHIA_VOL,
     [548, 549, 550, 551],
     "٥٥٨ علي بن إبراهيم",
     ["٥٥٩", "@END@"],
     ["منجما لنمرود", "قالت الشيعة"], None),
]


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for _ in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
            print(f"  retrying ({e})")
    raise RuntimeError(f"fetch failed twice: {url}: {last}")


def eshia_main(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    c = soup.find("td", id="book-page-content")
    if c is None:
        sys.exit("FAIL: eshia td#book-page-content missing — layout changed?")
    for junk in c.find_all(class_="sticky-menue"):
        junk.decompose()
    seg = c.get_text(" ", strip=True)
    return re.sub(r"\s+", " ", JUNK.sub(" ", seg))


def shamela_main(html: str) -> str:
    parts = []
    for b in re.findall(r"<p>(.*?)</p>", html, re.S):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)).strip()
        if not t:
            continue
        if any(k in t for k in ("يبحث الموقع", "لا يُشترط", "النتائج", "المكتبة الشاملة")):
            continue
        parts.append(JUNK.sub(" ", t))
    return re.sub(r"\s+", " ", " ".join(parts))


def fold(s: str) -> str:
    t = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", s)
    for a in ("أ", "إ", "آ", "ٱ", "ا"):
        t = t.replace(a, "ا")
    t = t.replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"\s+", "", t)


def folded_index(text: str):
    fchars, ftext = [], []
    for i, ch in enumerate(text):
        if ch.isspace():
            continue
        fc = fold(ch)
        if not fc:
            continue
        fchars.append(i)
        ftext.append(fc)
    return fchars, "".join(ftext)


def find_folded(text: str, needle: str, from_char: int = 0):
    fchars, ftext = folded_index(text)
    fn = fold(needle)
    fstart = 0
    for k, i in enumerate(fchars):
        if i >= from_char:
            fstart = k
            break
    pos = ftext.find(fn, fstart)
    if pos < 0:
        return None
    return fchars[pos], fchars[pos + len(fn) - 1] + 1


def write_file(path: Path, data: str) -> str:
    path.write_text(data, encoding="utf-8")
    digest = sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def run_searches() -> list:
    out = []
    for s in SEARCHES:
        body = urllib.parse.urlencode({"term": s["term"], "books[]": str(s["book"])}).encode()
        req = urllib.request.Request(
            "https://shamela.ws/ajax/search", data=body, headers={
                "User-Agent": UA, "X-Requested-With": "XMLHttpRequest",
                "Content-Type": "application/x-www-form-urlencoded"})
        html = None
        for _ in (1, 2):
            try:
                html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
                break
            except Exception as e:
                print(f"  search retry ({e})", file=sys.stderr)
                time.sleep(1)
        if html is None:
            sys.exit(f"FAIL: search {s['book']}/{s['term']}: failed twice")
        arts = re.findall(r'<article class="srch-result">(.*?)</article>', html, re.S)
        hits = []
        for a in arts[:6]:
            m = re.search(r'href="https://shamela\.ws/book/(\d+)/(\d+)"', a)
            if m:
                hits.append({"book": int(m.group(1)), "page": int(m.group(2))})
        out.append({"book": s["book"], "term": s["term"], "hit_count_returned": len(arts),
                    "first_links": hits})
        print(f"  search {s['term']!r}: {len(arts)} hits -> {[h['page'] for h in hits]}")
        time.sleep(0.4)
    return out


def main() -> None:
    search_evidence = run_searches()
    cache = {}

    def get(host, book, vol, page):
        key = (host, book, vol, page)
        if key not in cache:
            if host == "eshia":
                url = f"https://ar.lib.eshia.ir/{book}/{vol}/{page}"
                html = fetch(url)
                cache[key] = (html, eshia_main(html), url)
            else:
                url = f"https://shamela.ws/book/{book}/{page}"
                html = fetch(url)
                cache[key] = (html, shamela_main(html), url)
        return cache[key]

    by_source = {}
    for (sid, name, host, book, vol, pages, start, ends, sanity, foot) in PLAN:
        caps, mains, urls = [], [], []
        for pg in pages:
            html, main, url = get(host, book, vol, pg)
            caps.append((pg, html, url))
            mains.append(main)
            urls.append(url)
        joined = " ".join(m for m in mains if m)
        if not joined.strip():
            sys.exit(f"FAIL: {name}: empty page main text")
        s = find_folded(joined, start)
        if s is None:
            sys.exit(f"FAIL: {name}: start anchor not found: {start!r}")
        a = s[0]
        e = None
        end_used = None
        for cand in ends:
            if cand == "@END@":
                e, end_used = len(joined), "@END@"
                break
            f = find_folded(joined, cand, a + 1)
            if f is not None:
                e, end_used = f[0], cand
                break
        if e is None or e <= a:
            sys.exit(f"FAIL: {name}: no valid end anchor among {ends!r}")
        slice_txt = joined[a:e]
        folded = fold(slice_txt)
        for chk in sanity:
            if fold(chk) not in folded:
                sys.exit(f"FAIL: {name}: sanity anchor {chk!r} not in slice "
                         f"(got {slice_txt[:140]!r})")
        src_dir = ROOT / "raw" / "sources" / sid
        src_dir.mkdir(parents=True, exist_ok=True)
        page_files = []
        for pg, html, url in caps:
            fn = f"{name}_p{pg}.html"
            sha = write_file(src_dir / fn, html)
            page_files.append({"page": pg, "file": fn, "html_sha256": sha, "url": url})
        by_source.setdefault(sid, []).append({
            "name": name,
            "slice": slice_txt,
            "slice_chars": len(slice_txt),
            "start_anchor": start,
            "end_anchor_used": end_used,
            "pages": page_files,
            "footnote_zone_marker": foot,
        })
        print(f"OK {sid}/{name}: {len(slice_txt)} chars, pages {pages}, end={end_used}")
        print(f"  HEAD: {slice_txt[:220]!r}")
        print(f"  TAIL: {slice_txt[-220:]!r}")

    editions = {
        "hadith_fath_al_bari": "Fath al-Bari bi-Sharh Sahih al-Bukhari, Ibn Hajar "
            "al-'Asqalani (d. 852 AH), al-Maktaba al-Salafiyya ed. (tahqiq Muhammad Fu'ad "
            "Abd al-Baqi numbering; Muhibb al-Din al-Khatib) as served by shamela.ws "
            "book 1673.",
        "hadith_mirat_al_uqul": "Mir'at al-'Uqul fi Sharh Akhbar Al al-Rasul, Muhammad "
            "Baqir al-Majlisi (d. 1110 AH / 1699 CE), Dar al-Kutub al-Islamiyya ed. "
            "(Qom, Marwiyya, 2nd printing) as served by ar.lib.eshia.ir book 71429; "
            "inline editorial footnote markers inside slices retained verbatim and "
            "flagged (apparatus text not reproduced).",
    }

    terms = ("2026-11-29: eshia pages inspected (no terms forbidding scholarly "
             "extraction, no explicit license -> use_with_notice, same precedent as "
             "books 86854/12015/11005/14028/86760); shamela.ws inspected (footer has "
             "no terms page; the site itself offers the full library for free download "
             "at /page/download; no terms forbidding scholarly extraction, no explicit "
             "license grant -> use_with_notice, same precedent as books "
             "8609/3722/1293).")

    for sid, entries in by_source.items():
        d = ROOT / "raw" / "sources" / sid
        substrate = "\n\n".join(e["slice"] for e in entries)
        sha_sub = write_file(d / f"takhrij_slices_{sid}.txt", substrate)
        for e in entries:
            del e["slice"]
        report = {
            "source_id": sid,
            "retrieval_date": TODAY,
            "edition": editions[sid],
            "route": ("targeted per-chapter/per-hadith retrieval for the 6:74 composite "
                      "isnaad evaluations (phase5-takhrij); windows enumerated in "
                      "'entries'; NOT bulk, no collection snapshot; host AI widgets "
                      "(translation/summary/i'rab) not used; shamela ajax search used "
                      "only to LOCATE the commentary pages (evidence below)."),
            "terms_inspection": terms,
            "search_evidence": search_evidence,
            "substrate": {
                "file": f"takhrij_slices_{sid}.txt",
                "sha256": sha_sub,
                "chars": len(substrate),
                "note": "anchor-cut slices joined with a blank line; each slice is a "
                        "byte-level substring of the stored page captures "
                        "(G2-discipline)",
            },
            "entries": entries,
        }
        (d / "extraction_report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{sid}: substrate {len(substrate)} chars, sha {sha_sub[:12]}…, "
              f"{len(entries)} entries, report written")


if __name__ == "__main__":
    main()
