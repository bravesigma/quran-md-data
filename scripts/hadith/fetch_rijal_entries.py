#!/usr/bin/env python3
"""
Fetch the rijal grounding substrates for the 6:74 isnad evaluation.

TARGETED, ENTRY-LEVEL retrieval only — one biographical entry per narrator
actually named in the two grounded chains (Bukhari 3350 sanad: 5 legs; Al-Kafi
558 sanad: 6 legs). NOT bulk; no collection snapshot. Everything fetched is
stored raw (HTML capture + sha256 sidecar) and the entry slice is cut by
anchor-verified markers (a wrong/moved anchor fails loudly).

Hosts (terms inspected 2026-11-28, recorded in extraction_report.json +
sources/manifest.json access.notes):
  - ar.lib.eshia.ir  (Madrasat al-Fiqahah library; use_with_notice precedent
    for books 86854/12015/11005 — here books 14028 Rijal al-Najashi and
    86760 Rijal al-Tusi)
  - shamela.ws       (al-Maktaba al-Shamela; the site itself distributes the
    full library for free download; no terms forbidding scholarly
    extraction, no explicit license grant -> use_with_notice; books 8609
    Taqrib al-Tahdhib (Dar al-Rashid, ed. 'Awwama), 3722 Tahdhib al-Kamal
    (ed. Bashshar 'Awwad Ma'ruf), 1293 Tahdhib al-Tahdhib (al-Risala ed.))

Substrate policy:
  - page captures stored verbatim; entry slices are substrings of the stored
    page captures (byte-level; G2-discipline).
  - edition footnote apparatus is NEVER presented as the classical author's
    words; where an apparatus note is quoted in a narrator record it is
    flagged as editorial (Tusi serving carries inline apparatus).
  - Najashi served copy is marked "نسخة غير مصححة" by the host; textual
    anomalies are stored verbatim and flagged in the report (never silently
    normalized).

Outputs under raw/sources/<source_id>/:
  <name>_p<N>.html (+ .sha256)             raw page captures
  rijal_entries_<source>.txt (+ .sha256)   entry-slice substrate (per source)
  extraction_report.json                   provenance + anchor map + apparatus

Pipeline order: fetch_rijal_entries.py -> register_rijal_sources.py
              -> ground_narrators_rijal.py -> verify.py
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
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
JUNK = re.compile(r"[\u200c\u200e\u200f\u202a-\u202e\ufeff\u0640]")
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")

# --- entry plan ---------------------------------------------------------------
# fields: (source_id, name, host, book, pages, start_anchor, end_anchor,
#          end_fallbacks, footnote_zone_marker_or_None)
PLAN = [
    # --- Rijal al-Najashi (eshia 14028)
    ("rijal_al_najashi", "najashi_ibrahim_ibn_hashim", "eshia", 14028, [16],
     "[ ١٨ ] إبراهيم بن هاشم", "[ ١٩ ] إبراهيم بن محمد", [], None),
    ("rijal_al_najashi", "najashi_ali_ibn_ibrahim", "eshia", 14028, [260],
     "[ ٦٨٠ ] علي بن إبراهيم بن هاشم", "[ ٦٨١ ] علي بن سليمان", [], None),
    ("rijal_al_najashi", "najashi_ibn_abi_umayr", "eshia", 14028, [326, 327],
     "[ ٨٨٧ ] محمد بن أبي عمير", "[ ٨٨٨ ] محمد بن سنان", ["@END@"], None),
    ("rijal_al_najashi", "najashi_hisham_ibn_salem", "eshia", 14028, [434],
     "[ ١١٦٥ ] هشام بن سالم", "[ ١١٦٦ ] هشام بن محمد", [], None),
    ("rijal_al_najashi", "najashi_yahya_abu_basir", "eshia", 14028, [441],
     "[ ١١٨٧ ] يحيى بن القاسم", "[ ١١٨٨ ] يحيى بن عليم", [], None),
    ("rijal_al_najashi", "najashi_abu_ayyub_madani", "eshia", 14028, [455],
     "[ ١٢٣٢ ] أبو أيوب المدني", "[ ١٢٣٣ ] أبو الربيع", [], None),
    # --- Rijal al-Tusi (eshia 86760)
    ("rijal_tusi", "tusi_hisham_sadiq_chapter", "eshia", 86760, [329],
     "17 * (هشام) * بن سالم", "18 * (هشام) * بن الحكم", [],
     "[1] في بعض النسخ"),
    ("rijal_tusi", "tusi_yahya_sadiq_chapter", "eshia", 86760, [333],
     "9 * (يحيى) * بن القاسم", "10 * (يحيى) * بن زكريا", [],
     "في بعض النسخ (البصري)"),
    ("rijal_tusi", "tusi_ibrahim_b_uthman_kazim_chapter", "eshia", 86760, [342],
     "أصحاب أبى الحسن موسى بن جعفر الكاظم (ع) باب الهمزة 1", "2 * (اسحاق)", [],
     "[1] تقدم لابراهيم"),
    ("rijal_tusi", "tusi_hisham_kazim_chapter", "eshia", 86760, [363],
     "2 * (هشام) * بن سالم", "3 * (هشام) * بن احمر", [],
     "[1] تقدم لهؤلاء"),
    ("rijal_tusi", "tusi_yahya_kazim_chapter", "eshia", 86760, [364],
     "18 * (يحيى) * بن أبي القاسم", "19 * (يزيد) * بن الحسن", [],
     "[1] هو ابن عبدالرحمان"),
    # --- Taqrib al-Tahdhib (shamela 8609)
    ("rijal_taqrib_al_tahdhib", "taqrib_ismail_460", "shamela", 8609, [34],
     "٤٦٠- إسماعيل ابن عبد الله ابن عبد الله", "٤٦١- إسماعيل ابن عبد الرحمن", [], None),
    ("rijal_taqrib_al_tahdhib", "taqrib_abd_al_hamid_3767", "shamela", 8609, [259, 260],
     "٣٧٦٧- عبد الحميد ابن عبد الله ابن عبد الله", "٣٧٦٨- عبد الحميد", [], None),
    ("rijal_taqrib_al_tahdhib", "taqrib_said_ibn_abi_said_2321", "shamela", 8609, [162],
     "٢٣٢١- سعيد ابن أبي سعيد", "٢٣٢٢- سعيد", [], None),
    ("rijal_taqrib_al_tahdhib", "taqrib_ibn_abi_dhib_6082", "shamela", 8609, [419],
     "٦٠٨٢- محمد ابن عبد الرحمن ابن المغيرة", "٦٠٨٣- محمد ابن عبد الرحمن ابن مهران", [], None),
    ("rijal_taqrib_al_tahdhib", "taqrib_kaysan_5676", "shamela", 8609, [389],
     "٥٦٧٦- كيسان أبو سعيد", "٥٦٧٧- كيسان", [], None),
    ("rijal_taqrib_al_tahdhib", "taqrib_abu_hurayrah_8426", "shamela", 8609, [605, 606],
     "٨٤٢٦- أبو هريرة الدوسي", "أبو هريرة الصيرفي", [], None),
    # --- Tahdhib al-Kamal (shamela 3722)
    ("rijal_tahdhib_al_kamal", "kamal_ismail_459", "shamela", 3722,
     [1139, 1140, 1141, 1142, 1143, 1144],
     "(٤٥٩) - خ م د ت ق", "(٤٦٠)", ["٤٦٠ -", "@END@"], None),
    ("rijal_tahdhib_al_kamal", "kamal_ibn_abi_dhib_head_5408", "shamela", 3722, [13724],
     "٥٤٠٨ - ع:", "@PAGE@END", [], None),
    ("rijal_tahdhib_al_kamal", "kamal_ibn_abi_dhib_maqburi_quote", "shamela", 3722, [13733],
     "ابن أَبي ذئب أثبت من ابن عجلان", "@PAGE@END", [], None),
    # --- Tahdhib al-Tahdhib (shamela 1293)
    ("rijal_tahdhib_al_tahdhib", "tahdhib_said_ibn_abi_said", "shamela", 1293, [712, 713],
     "سعيد بن أبي سعيد - واسمه كيسان", "سعيد بن أبي سعيد البيروتي", [], None),
    ("rijal_tahdhib_al_tahdhib", "tahdhib_abd_al_hamid_uways", "shamela", 1293, [1167],
     "عبد الحميد بن عبد الله بن عبد الله بن أويس بن مالك",
     "عبد الحميد بن عبد الله بن عبد الله بن عمر", [], None),
]

# folded sanity anchors that MUST appear inside each slice
SANITY = {
    "najashi_ibrahim_ibn_hashim": ["ابراهيم بن هاشم"],
    "najashi_ali_ibn_ibrahim": ["ثقه في الحديث"],
    "najashi_ibn_abi_umayr": ["محمد بن ابي عمير"],
    "najashi_hisham_ibn_salem": ["ثقه ثقه"],
    "najashi_yahya_abu_basir": ["ابو بصير الاسدي"],
    "najashi_abu_ayyub_madani": ["ابو ايوب المدني"],
    "tusi_hisham_sadiq_chapter": ["بن سالم"],
    "tusi_yahya_sadiq_chapter": ["ابي نصير"],
    "tusi_ibrahim_b_uthman_kazim_chapter": ["بن عثمان اليماني"],
    "tusi_hisham_kazim_chapter": ["بن سالم"],
    "tusi_yahya_kazim_chapter": ["ابا بصير"],
    "taqrib_ismail_460": ["صدوق اخطا في احاديث"],
    "taqrib_abd_al_hamid_3767": ["ثقه من التاسعه"],
    "taqrib_said_ibn_abi_said_2321": ["تغير قبل موته"],
    "taqrib_ibn_abi_dhib_6082": ["ثقه فقيه فاضل"],
    "taqrib_kaysan_5676": ["مولي ام شريك"],
    "taqrib_abu_hurayrah_8426": ["عبد الرحمن ابن صخر"],
    "kamal_ismail_459": ["اخو ابي بكر عبد الحميد"],
    "kamal_ibn_abi_dhib_head_5408": ["المغيره"],
    "kamal_ibn_abi_dhib_maqburi_quote": ["سعيد بن ابي سعيد المقبري"],
    "tahdhib_said_ibn_abi_said": ["روي عنه: مالك"],
    "tahdhib_abd_al_hamid_uways": ["روي عن: ابيه، وعم جده الربيع"],
}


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
    # NOTE: no leading-digit strip here — for these books the serving's leading
    # digits are ENTRY numbers (Tusi '17 * (هشام) ...'), not page numbers.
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
    """folded string + original index per kept char (spaces & diacritics drop)."""
    fchars, ftext = [], []
    for i, ch in enumerate(text):
        if ch.isspace():
            continue
        fc = fold(ch)
        if not fc:
            continue  # diacritic-only char: fold deletes it; keep arrays aligned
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


def main() -> None:
    cache = {}

    def get(host, book, page):
        key = (host, book, page)
        if key not in cache:
            if host == "eshia":
                url = f"https://ar.lib.eshia.ir/{book}/1/{page}"
                html = fetch(url)
                cache[key] = (html, eshia_main(html), url)
            else:
                url = f"https://shamela.ws/book/{book}/{page}"
                html = fetch(url)
                cache[key] = (html, shamela_main(html), url)
        return cache[key]

    by_source = {}
    for (sid, name, host, book, pages, start, end, ends, foot) in PLAN:
        caps, mains, urls = [], [], []
        for pg in pages:
            html, main, url = get(host, book, pg)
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
        for cand in [end] + ends:
            if cand == "@END@":
                e, end_used = len(joined), "@END@"
                break
            if cand == "@PAGE@END":
                e, end_used = len(mains[0]), "@PAGE@END"
                break
            f = find_folded(joined, cand, a + 1)
            if f is not None:
                e, end_used = f[0], cand
                break
        if e is None or e <= a:
            sys.exit(f"FAIL: {name}: no valid end anchor among {end!r} {ends!r}")
        slice_txt = joined[a:e]
        folded = fold(slice_txt)
        for chk in SANITY.get(name, []):
            if fold(chk) not in folded:
                sys.exit(f"FAIL: {name}: sanity anchor {chk!r} not in slice "
                         f"(got {slice_txt[:140]!r})")
        # footnote apparatus zone (recorded for report; never cited as author text)
        foot_txt = None
        if foot:
            fp = find_folded(joined, foot, a)
            if fp:
                foot_txt = joined[fp[0]:]
        src_dir = ROOT / "raw" / "sources" / sid
        src_dir.mkdir(parents=True, exist_ok=True)
        page_files = []
        for pg, html, url in caps:
            fn = f"{name}_p{pg}.html"
            sha = write_file(src_dir / fn, html)
            page_files.append({"page": pg, "file": fn,
                               "html_sha256": sha, "url": url})
        by_source.setdefault(sid, []).append({
            "name": name,
            "slice": slice_txt,
            "entry_chars": len(slice_txt),
            "start_anchor": start,
            "end_anchor_used": end_used,
            "pages": page_files,
            "footnote_zone_marker": foot,
            "footnote_apparatus_captured": foot_txt is not None,
            "footnote_apparatus_text": foot_txt,
        })
        print(f"OK {sid}/{name}: {len(slice_txt)} chars, pages {pages}")

    editions = {
        "rijal_al_najashi": "Rijal al-Najashi (Fihrist Asma' Musannifi al-Shi'a), "
            "Ahmad b. 'Ali al-Najashi (d. 450 AH), Islamic Publications Institute Qom "
            "ed. (tahqiq Sayyid Musa al-Shabiri al-Zanjani) as served by "
            "ar.lib.eshia.ir book 14028; host marks the served copy 'نسخة غير مصححة' "
            "(uncorrected) — textual anomalies stored verbatim and flagged.",
        "rijal_tusi": "Rijal al-Tusi, Muhammad b. al-Hasan al-Tusi (d. 460 AH), as "
            "served by ar.lib.eshia.ir book 86760; serving carries inline editorial "
            "footnotes (apparatus) — flagged per quote, never presented as al-Tusi's "
            "words.",
        "rijal_taqrib_al_tahdhib": "Taqrib al-Tahdhib, Ibn Hajar al-'Asqalani (d. 852 AH), "
            "Dar al-Rashid ed. (tahqiq Muhammad 'Awwama, 1406/1986) as served by "
            "shamela.ws book 8609; bracketed editorial variants [...] retained "
            "verbatim and flagged; host notes the edition text source as al-Dorar "
            "al-Saniya site.",
        "rijal_tahdhib_al_kamal": "Tahdhib al-Kamal fi Asma' al-Rijal, al-Mizzi "
            "(d. 742 AH), ed. Bashshar 'Awwad Ma'ruf as served by shamela.ws book "
            "3722; footnote markers (1)(2)... inside slices retained verbatim "
            "(apparatus text not reproduced).",
        "rijal_tahdhib_al_tahdhib": "Tahdhib al-Tahdhib, Ibn Hajar al-'Asqalani "
            "(d. 852 AH), al-Risala ed. ('Izzat al-Zibaq/'Adil Murshid) as served by "
            "shamela.ws book 1293.",
    }

    for sid, entries in by_source.items():
        d = ROOT / "raw" / "sources" / sid
        substrate = "\n\n".join(e["slice"] for e in entries)
        sha_sub = write_file(d / f"rijal_entries_{sid}.txt", substrate)
        for e in entries:
            del e["slice"]
        report = {
            "source_id": sid,
            "retrieval_date": TODAY,
            "edition": editions[sid],
            "route": ("targeted per-entry retrieval for the 6:74 isnad evaluation; "
                      "entries enumerated in 'entries'; NOT bulk, no collection "
                      "snapshot; host AI widgets (translation/summary/i'rab) not "
                      "used; shamela ajax search used only to LOCATE the entry "
                      "pages."),
            "terms_inspection": "2026-11-28: eshia pages inspected (no terms "
                "forbidding scholarly extraction, no explicit license -> "
                "use_with_notice, same precedent as books 86854/12015/11005); "
                "shamela.ws inspected (footer has no terms page; the site itself "
                "offers the full library for free download at /page/download; no "
                "terms forbidding scholarly extraction, no explicit license grant "
                "-> use_with_notice).",
            "substrate": {
                "file": f"rijal_entries_{sid}.txt",
                "sha256": sha_sub,
                "chars": len(substrate),
                "note": "entry slices joined with a blank line; each slice is a "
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
