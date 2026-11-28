#!/usr/bin/env python3
"""
PHASE 2 — Sunni-rijal absence evidence for the Al-Kafi 558 chain narrators
(sanad legs of h_006-074_imami).

Question the phase answers: does the ALREADY-REGISTERED Sunni rijal corpus
(Taqrib 8609, Tahdhib al-Kamal 3722, Tahdhib al-Tahdhib 1293 on shamela.ws)
carry a biographical entry for ANY of the six Al-Kafi chain narrators?

Method (targeted, entry-level; NO bulk retrieval, no collection snapshot):
  1. LIVE absence search — shamela ajax search per book per name token,
     results (hit counts + links) recorded verbatim into
     extraction_report_phase2.json as search_evidence. Single-token checks
     (e.g. 'بختاري') returning ZERO hits are strong negatives; multi-word
     queries are fuzzy and only used to inspect for entry heads.
  2. Page-level evidence — the book zones where the kunya/name WOULD sit are
     fetched and stored verbatim (page captures + anchor-verified slices):
     the kunya/name index pages of Tahdhib al-Tahdhib and the kunya sections
     of Taqrib prove WHICH entries Ibn Hajar does list there (nearest
     same-name entries, all different persons), with the serving's editorial
     brackets retained verbatim and flagged.

Substrate policy: same as phase 1 (fetch_rijal_entries.py) — page captures
stored verbatim; slices are substrings of the stored captures' normalized
main text (G2-discipline); host boilerplate ("يهدف المشروع …") is stripped
from page main text and NEVER stored inside a slice; editorial brackets
[...] are the edition's, kept verbatim and flagged per quote.

NEW FILES (phase-1 files are never clobbered):
  raw/sources/<sid>/p2_<name>_p<N>.html (+ .sha256)
  raw/sources/<sid>/rijal_entries_<sid>_phase2.txt (+ .sha256)
  raw/sources/<sid>/extraction_report_phase2.json
  sources/manifest.json — access.urls appended for the two fetched books

Pipeline order: THIS -> ground_alfakafi_sunni_rijal.py -> verify.py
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

ROOT = Path(__file__).resolve().parents[2]
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
JUNK = re.compile(r"[\u200c\u200e\u200f\u202a-\u202e\ufeff\u0640]")
BOILER = "يهدف المشروع"
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# --- page-level evidence plan -----------------------------------------------
# (source_id, name, host, book, pages, start_anchor, end_anchor, sanity)
PLAN = [
    # Taqrib al-Tahdhib (shamela 8609)
    ("rijal_taqrib_al_tahdhib", "p2_ali_wasiti_4686", 8609, [324],
     "ذكر من اسمه علي وكل من لم أذكر له كنية فكنيته أبو الحسن",
     "٤٦٨٧- علي ابن إسحاق",
     ["علي ابن إبراهيم الواسطي نزيل بغداد"]),
    ("rijal_taqrib_al_tahdhib", "p2_yahya_sawabuh_7590", 8609, [519],
     "٧٥٩٠- يحيى ابن عبد الله ابن يزيد ابن أنيس",
     "٧٥٩١- يحيى ابن عبد الحميد",
     ["صوابه يحيى ابن عثمان", "كذا ذكره صاحب الكمال"]),
    ("rijal_taqrib_al_tahdhib", "p2_abu_ayyub_kunya_zone", 8609, [545],
     "أبو إياس البجلي عامر ابن عبدة",
     "٧٩٥٠- أبو أيوب الشامي",
     ["أبو أيوب الأنصاري خالد ابن زيد", "أبو أيوب المراغي الأزدي"]),
    ("rijal_taqrib_al_tahdhib", "p2_abu_basir_kunya_zone", 8609, [547],
     "٧٩٦٠- أبو بشير بفتح أوله",
     "٧٩٦٢- أبو بكر ابن إسحاق ابن يسار",
     ["أبو بصير العبدي الكوفي الأعمى", "أبو بصرة الغفاري حميل ابن بصرة"]),
    # Tahdhib al-Tahdhib (shamela 1293)
    ("rijal_tahdhib_al_tahdhib", "p2_ali_ibrahim_wasiti_entry", 1293, [1472],
     "من اسمه علي خ - علي بن إبراهيم. عن: روح بن عبادة.",
     "وأما ابن إشكاب، والبغدادي فسيأتي ذكرهما",
     ["علي بن إبراهيم بن عبد المجيد الواسطي", "كان بقم", "الدارقطني: ثقة"]),
    ("rijal_tahdhib_al_tahdhib", "p2_abu_basir_kunya_index", 1293, [2556, 2557],
     "من كنيته أبو بصرة وأبو بصير وأبو بكار",
     "أبو بكار الغزال. هو الحكم بن فروخ",
     ["أبو بصير العبدي الكوفي الأعمى", "أبو بصرة الغفاري"]),
    ("rijal_tahdhib_al_tahdhib", "p2_khazzaz_kunya_index", 1293, [2698],
     "الخراز، هو: عبد الله بن عون",
     "الخوزي، هو: إبراهيم بن يزيد",
     ["الخزاز أبو عامر", "صالح بن رستم"]),
]

# --- live absence-search evidence plan --------------------------------------
SEARCHES = [
    # zero-hit single-token checks (strong negatives)
    (8609, "بختاري"), (1293, "بختاري"), (3722, "بختاري"),
    # per-narrator name/kunya/nisba checks (fuzzy; entry-head inspection)
    (8609, "أبو بصير"), (8609, "أبو أيوب"), (8609, "علي بن إبراهيم"),
    (8609, "إبراهيم بن هاشم"), (8609, "ابن أبي عمير"), (8609, "هشام بن سالم"),
    (8609, "هشام الجعفي"), (8609, "يحيى بن عثمان"), (8609, "الخزاز"),
    (1293, "علي بن إبراهيم"), (1293, "إبراهيم بن هاشم"), (1293, "ابن أبي عمير"),
    (1293, "هشام بن سالم"), (1293, "هشام الجعفي"), (1293, "الخزاز"),
    (1293, "محمد بن أبي عمير"),
    (3722, "علي بن إبراهيم"), (3722, "إبراهيم بن هاشم"), (3722, "ابن أبي عمير"),
    (3722, "هشام بن سالم"), (3722, "هشام الجعفي"), (3722, "الخزاز"),
    (3722, "ليث البختاري"), (3722, "محمد بن أبي عمير"),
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
            print(f"  retrying ({e})", file=sys.stderr)
            time.sleep(1)
    raise RuntimeError(f"fetch failed twice: {url}: {last}")


def shamela_main(html: str) -> str:
    parts = []
    for b in re.findall(r"<p>(.*?)</p>", html, re.S):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)).strip()
        if not t:
            continue
        if any(k in t for k in ("يبحث الموقع", "لا يُشترط", "النتائج", "المكتبة الشاملة")):
            continue
        parts.append(JUNK.sub(" ", t))
    txt = re.sub(r"\s+", " ", " ".join(parts))
    # host boilerplate footer (project description / support call) — strip
    i = txt.find(BOILER)
    if i >= 0:
        txt = txt[:i]
    return txt.strip()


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
    for book, term in SEARCHES:
        body = urllib.parse.urlencode({"term": term, "books[]": str(book)}).encode()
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
            sys.exit(f"FAIL: search {book}/{term}: failed twice")
        arts = re.findall(r'<article class="srch-result">(.*?)</article>', html, re.S)
        hits = []
        for a in arts[:5]:
            m = re.search(r'href="https://shamela\.ws/book/(\d+)/(\d+)"', a)
            if m:
                hits.append({"book": int(m.group(1)), "page": int(m.group(2))})
        out.append({"book": book, "term": term, "hit_count_returned": len(arts),
                    "first_links": hits})
        print(f"  search {book} {term!r}: {len(arts)} hits -> {[h['page'] for h in hits]}")
        time.sleep(0.4)
    return out


def main() -> None:
    cache = {}

    def get_main(book, page):
        key = (book, page)
        if key not in cache:
            url = f"https://shamela.ws/book/{book}/{page}"
            html = fetch(url)
            cache[key] = (html, shamela_main(html), url)
        return cache[key]

    print("== absence searches ==")
    search_evidence = run_searches()

    by_source = {}
    print("== page captures ==")
    for (sid, name, book, pages, start, end, sanity) in PLAN:
        caps, mains, urls = [], [], []
        for pg in pages:
            html, main, url = get_main(book, pg)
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
        f = find_folded(joined, end, a + 1)
        if f is None or f[0] <= a:
            sys.exit(f"FAIL: {name}: end anchor not found: {end!r}")
        e = f[0]
        slice_txt = joined[a:e]
        folded = fold(slice_txt)
        for chk in sanity:
            if fold(chk) not in folded:
                sys.exit(f"FAIL: {name}: sanity anchor {chk!r} not in slice "
                         f"(got {slice_txt[:160]!r})")
        if BOILER in slice_txt:
            sys.exit(f"FAIL: {name}: host boilerplate leaked into slice")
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
            "entry_chars": len(slice_txt),
            "start_anchor": start,
            "end_anchor_used": end,
            "pages": page_files,
            "sanity_anchors": sanity,
        })
        print(f"OK {sid}/{name}: {len(slice_txt)} chars, pages {pages}")

    editions = {
        "rijal_taqrib_al_tahdhib":
            "Taqrib al-Tahdhib, Ibn Hajar al-'Asqalani (d. 852 AH), Dar al-Rashid ed. "
            "(tahqiq Muhammad 'Awwama, 1406/1986) as served by shamela.ws book 8609 "
            "(same edition as phase 1); bracketed editorial variants [...] retained "
            "verbatim and flagged.",
        "rijal_tahdhib_al_tahdhib":
            "Tahdhib al-Tahdhib, Ibn Hajar al-'Asqalani (d. 852 AH), al-Risala ed. "
            "('Izzat al-Zibaq/'Adil Murshid) as served by shamela.ws book 1293 "
            "(same edition as phase 1); footnote markers and bracketed apparatus "
            "retained verbatim and flagged.",
    }

    for sid, entries in by_source.items():
        d = ROOT / "raw" / "sources" / sid
        substrate = "\n\n".join(e["slice"] for e in entries)
        sha_sub = write_file(d / f"rijal_entries_{sid}_phase2.txt", substrate)
        for e in entries:
            del e["slice"]
        report = {
            "source_id": sid,
            "phase": 2,
            "retrieval_date": TODAY,
            "edition": editions[sid],
            "route": ("phase-2 targeted page-level evidence for the SUNNI-RIJAL "
                      "ABSENCE question on the Al-Kafi 558 chain narrators "
                      "(h_006-074_imami): live shamela ajax search evidence (below) "
                      "plus kunya/name zones and nearest same-name entries stored "
                      "verbatim; NOT bulk, no collection snapshot; host AI widgets "
                      "(translation/summary/i'rab) not used; phase-1 files and "
                      "report left untouched."),
            "absence_check_limitation": (
                "A search-index zero/absence result is evidence about the HOST'S "
                "served text index, not a full-text proof of the printed edition; "
                "the stored kunya/name zones are the page-level evidence of which "
                "entries Ibn Hajar does list in the relevant sections. The finding "
                "is therefore recorded as 'no entry located in the served text', "
                "never as an absolute negative on the printed work."),
            "substrate": {
                "file": f"rijal_entries_{sid}_phase2.txt",
                "sha256": sha_sub,
                "chars": len(substrate),
                "note": "evidence slices joined with a blank line; each slice is a "
                        "byte-level substring of the stored page captures' "
                        "normalized main text (G2-discipline); host boilerplate "
                        "stripped and never stored inside a slice",
            },
            "entries": entries,
            "search_evidence": search_evidence,
        }
        (d / "extraction_report_phase2.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{sid}: phase2 substrate {len(substrate)} chars, sha {sha_sub[:12]}…, "
              f"{len(entries)} evidence slices, report written")

    # --- manifest access.urls update (append new pages; idempotent) ---
    mf = ROOT / "sources" / "manifest.json"
    manifest = json.loads(mf.read_text(encoding="utf-8"))
    changed = []
    for s in manifest["sources"]:
        if s["id"] in by_source:
            urls = s["access"].setdefault("urls", [])
            for e in by_source[s["id"]]:
                for pf in e["pages"]:
                    if pf["url"] not in urls:
                        urls.append(pf["url"])
            note_add = (
                f" Phase 2 ({TODAY}): page-level ABSENCE evidence for the Al-Kafi "
                "chain narrators added (kunya/name zones + nearest same-name "
                "entries; live ajax-search evidence in extraction_report_phase2.json; "
                "search-level absence limitation stated there).")
            if note_add not in s["access"].setdefault("notes", ""):
                s["access"]["notes"] += note_add
            changed.append(s["id"])
    mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                  encoding="utf-8")
    print(f"manifest access.urls updated for: {changed}")


if __name__ == "__main__":
    main()
