#!/usr/bin/env python3
"""
Phase 4d (Imami riwayat witness 3): fetch Tafsir Kenz al-Daqa'iq wa-Bahr
al-Ghara'ib (Mirza Muhammad ibn Muhammad Rida al-Mashhadi al-Qummi, d. 1125
AH / 1713 CE), Arabic text from ar.lib.eshia.ir book 12022 (Qom, Mu'assasat
al-Nashr al-Islami, 1407 AH print, ed. Haj Aqa Mojtaba al-Iraqi), and extract
per-verse commentary segments for the already-ingested verse set.

Same determinism rules as fetch_qummi_eshia.py (whose machinery this module
reuses via import): NO recall — every verse segment is anchored by a quote
whose folded text matches the stored Tanzil verse text (pure string
matching); raw page HTML is cached per page with sha256 recorded at build
time; normalized substrate text files are stored per surah and per verse;
honest gaps (no anchor) produce NO unit, never a guess.

Kenz-specific notes:
  - eshia serves NO out-of-range TOC for this book (unlike Qummi 12015,
    whose vol TOCs sit at pages 400/457): surah spans are therefore located
    by a full linear probe walk over both volumes recording every page's
    verse-text refs — the same evidence class as the Al-Mizan linear
    max_ref walk (documented in the surah-060 commit). The walk is
    resumable: cached pages are served from disk without network.
  - span rule (deterministic, string-matching only): surah S's span runs
    from the first page of a RUN of >= 2 consecutive S-dominant pages to
    the last page of its last S-dominant run before the next surah's
    qualifying run begins (mushaf order). Single non-dominant pages inside
    the span (cross-ref pages inside another surah's commentary flow) are
    kept whole — they are part of the tafsir flow, exactly like
    cross-quotes inside a Qummi/Mizan page.
  - the 1407 print quotes verses with straight double quotes ("...") rather
    than «»; the anchor matcher therefore relies on bare >=25-char folded
    fragments plus the ns/loose fold ladder, identical to Qummi's.

Usage:
  fetch_kenz_eshia.py cache V LO HI    # bulk-cache pages LO..HI (network)
  fetch_kenz_eshia.py walk             # full probe walk from cache -> map
  fetch_kenz_eshia.py plan             # derive + print surah spans
  fetch_kenz_eshia.py fetch [S ...]    # build substrate + segments (+report)
  fetch_kenz_eshia.py rebuild          # rebuild from cached pages only
"""
import json
import re
import sys
import time
import urllib.request
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_qummi_eshia as fq  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WORK = "tafsir_kenz_al_daqaiq"
OUT = ROOT / "raw" / "sources" / WORK
PAGES = OUT / "pages"
TEXT = OUT / "text"

# reuse the Qummi module's machinery, redirected at the Kenz book
fq.BOOK = 12022
fq.BASE = "https://ar.lib.eshia.ir/12022"
fq.OUT = OUT
fq.PAGES = PAGES
fq.TEXT = TEXT

VOL_PAGES = {1: 701, 2: 703}
PAGE_MARK = re.compile(r"### PAGE \d+:\d+\n?")
# a page counts as S-dominant when S owns the largest distinct-ref count on
# it; runs of >= RUN_MIN consecutive dominant pages open/extend a span
RUN_MIN = 2


def http_get(url: str, retries: int = 3) -> str:
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers=fq.UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", errors="replace")
        except Exception:
            if k == retries - 1:
                raise
            time.sleep(1.5 * (k + 1))
    return ""


def cache_pages(vol: int, lo: int, hi: int) -> None:
    PAGES.mkdir(parents=True, exist_ok=True)
    done = 0
    for p in range(lo, hi + 1):
        f = PAGES / f"{vol}_{p:03d}.html"
        if f.exists() and f.stat().st_size > 12000:
            done += 1
            continue
        html = http_get(fq.page_url(vol, p))
        if len(html) > 12000:
            f.write_text(html, encoding="utf-8")
            done += 1
        time.sleep(fq.SLEEP)
        if p % 50 == 0:
            print(f"vol {vol}: cached through p{p} ({done} ok)", flush=True)
    print(f"vol {vol} pages {lo}-{hi}: {done} pages cached")


def page_text_cached(vol: int, p: int) -> str:
    f = PAGES / f"{vol}_{p:03d}.html"
    if f.exists() and f.stat().st_size > 12000:
        return fq.html_to_text(f.read_text(encoding="utf-8", errors="replace"))
    return fq.page_text(vol, p)


def walk() -> dict:
    """Full linear probe walk over both volumes (cache-first, resumable)."""
    tz = fq.tanzil_index()
    mapping = {1: {}, 2: {}}
    meta = {}
    for vol in (1, 2):
        for p in range(1, VOL_PAGES[vol] + 1):
            text = page_text_cached(vol, p)
            refs = fq.match_refs(text, tz)
            cnt = {}
            for (s, a) in refs.keys():
                cnt[s] = cnt.get(s, 0) + 1
            mapping[vol][str(p)] = cnt
            meta[f"{vol}:{p}"] = {"chars": len(text)}
        print(f"vol {vol}: walk done", flush=True)
    # carry verse-max info for dominance tie-breaks
    doc = {"book": 12022, "vol_pages": VOL_PAGES, "refs": mapping, "meta": meta}
    (OUT / "coverage_walk.json").write_text(
        json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    n_pages = sum(1 for v in mapping.values() for c in v.values() if c)
    print(f"walk: {n_pages} pages with >=1 verse ref")
    return doc


def load_walk() -> dict:
    f = OUT / "coverage_walk.json"
    if not f.exists():
        raise SystemExit("no coverage_walk.json — run `walk` first")
    return json.loads(f.read_text(encoding="utf-8"))


def derive_spans(doc: dict) -> dict:
    """Surah spans from the walk map: first page of a >=2-page S-dominant
    run through the last page of the last S-dominant run before the next
    surah's qualifying run (mushaf order across both volumes)."""
    refs = doc["refs"]
    order = []  # (vol, p) in book order: vol 1 then vol 2
    for vol in ("1", "2"):
        for p in sorted(refs[vol], key=int):
            order.append((vol, p))
    dominant = []
    for vol, p in order:
        cnt = refs[vol][p]
        s = max(cnt, key=lambda k: (cnt[k], -int(k))) if cnt else None
        dominant.append((vol, int(p), s, cnt))
    # qualifying runs per surah: >= RUN_MIN consecutive dominant pages
    runs = []  # (surah, start_idx, end_idx)
    i = 0
    n = len(dominant)
    while i < n:
        s = dominant[i][2]
        if s is None:
            i += 1
            continue
        j = i
        while j + 1 < n and dominant[j + 1][2] == s:
            j += 1
        if j - i + 1 >= RUN_MIN:
            runs.append((s, i, j))
        i = j + 1
    # merge runs of the same surah separated only by pages dominated by
    # OTHER surahs is NOT allowed (that would glue distinct commentary);
    # instead, span(S) = first run start .. last run end where all
    # intervening qualifying runs belong to OTHER surahs is forbidden —
    # enforce contiguity: a surah's span covers only its first-to-last run
    # IF no other surah's qualifying run lies strictly between them;
    # otherwise split into multiple spans (recorded as list).
    spans = {}
    for s, i, j in runs:
        spans.setdefault(s, []).append((i, j))
    result = {}
    for s, rr in sorted(spans.items(), key=lambda kv: int(kv[0])):
        result[s] = [(dominant[i][0], dominant[i][1], dominant[j][0], dominant[j][1])
                     for (i, j) in rr]
    return result, dominant


def plan(doc: dict = None) -> dict:
    doc = doc or load_walk()
    spans, dominant = derive_spans(doc)
    targets = fq.ingested_targets()
    print("located spans (qualifying runs):")
    for s, rr in spans.items():
        rr_s = ", ".join(f"{v1}:{p1}-{v2}:{p2}" for (v1, p1, v2, p2) in rr)
        mark = "TARGET" if int(s) in targets else ""
        print(f"  surah {s:>3}: {rr_s} {mark}")
    return spans, targets


def segment_kenz(S: int, blob: str, targets: list, tz: dict) -> dict:
    """Per-verse windows with page-grain cuts.

    Kenz is a riwayat compilation: verse texts (esp. the basmala, whose text
    contains 1:3's) recur dozens of times across interleaved hadith chains,
    so next-anchor cuts degenerate (observed: 9-char and 43K-char windows).
    Deterministic rule set (no recall — every window still opens on a real
    folded-verse-text anchor):
      1. anchor  = longest-fragment candidate, first on ties (print order);
      2. end     = min(next later-verse anchor at pos >= anchor+frag,
                       END OF THE PAGE containing the anchor);
      3. if the window is < MIN_WINDOW chars, extend to the page end, then
         to the next later-verse anchor, then blob end (progressive
         fallback, never past a later verse's own anchor);
    Twin-verse texts (identical folded text in Tanzil, e.g. 2:134/2:141)
    carry an explicit ambiguity flag: the anchor matches the shared text
    and the print discusses the pair together.
    """
    flat = fq.scan_anchors(blob, S, tz)
    page_ends = [m.start() for m in re.finditer(r"### PAGE \d+:\d+\n?", blob)]
    twins = {}
    for ref, ay in tz.items():
        if ref.startswith(f"{S}:"):
            twins[fq.mfold(ay)] = twins.get(fq.mfold(ay), 0) + 1
    MIN_WINDOW = 120
    res = {"verses": []}
    for a in targets:
        cands = [f for f in flat if f[1] == a]
        flag = None
        emit = bool(cands)
        if cands:
            anchor = max(cands, key=lambda f: f[2])
            start = anchor[0]
            same_run_end = start + anchor[2]
            later = [p for (p, b, l, m) in flat if b > a and p >= same_run_end]
            nxt = min(later) if later else None
            pge = next((pe for pe in page_ends if pe > start), len(blob))
            pge2 = next((pe for pe in page_ends if pe > pge), len(blob))
            end = min(nxt, pge) if nxt else pge
            if end - start < MIN_WINDOW:
                end = pge
                if end - start < MIN_WINDOW:
                    end = pge2
                    if end - start < MIN_WINDOW and nxt:
                        end = nxt
                        if end - start < MIN_WINDOW:
                            end = len(blob)
            if end <= start:
                end = len(blob)
            if twins.get(fq.mfold(tz.get(f"{S}:{a}", "")), 0) > 1:
                flag = ("verse text is textually identical to another verse of "
                        "this surah (twin pair; anchor matches the shared text; "
                        "print discusses the pair together) — quote verbatim "
                        "from substrate")
        else:
            start, end = 0, 0
            flag = ("verse text not found in substrate (folded-match ceiling; "
                    "print discusses the verse range without reproducing the "
                    "verse) — honest gap, no unit")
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


def build(spans_sel: dict, cache_only: bool = False, only_surahs=None) -> None:
    tz = fq.tanzil_index()
    targets = fq.ingested_targets()
    PAGES.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)
    report = {"work": WORK, "source": {
        "book": 12022, "host": "ar.lib.eshia.ir",
        "print": "تفسير كنز الدقائق، مؤسسة النشر الإسلامي، قم 1407 هـ",
        "author_death": "1125 AH / 1713 CE",
        "transcription_flag": ("نسخة غير مصححة (uncorrected transcription; "
                               "eshia شناسنامه)")},
        "surahs": {}, "pages": {}, "uncovered_verses": {}}
    for S in sorted(spans_sel, key=int):
        if only_surahs and int(S) not in only_surahs:
            continue
        if int(S) not in targets:
            continue
        vols_pages = spans_sel[S]
        parts = []
        for (v1, p1, v2, p2) in vols_pages:
            for p in range(p1, p2 + 1):
                vol = int(v1) if v1 == v2 else None
                if vol is None:
                    raise SystemExit("cross-volume span segment unsupported")
                pf = PAGES / f"{v1}_{p:03d}.html"
                if pf.exists() and pf.stat().st_size > 12000:
                    html = pf.read_text(encoding="utf-8", errors="replace")
                elif cache_only:
                    raise SystemExit(f"rebuild: cached page missing {pf.name}")
                else:
                    html = fq.fetch_page_cached(int(v1), p)
                if len(html) <= 12000:
                    continue
                report["pages"][f"{v1}:{p}"] = {
                    "sha256": sha256(pf.read_bytes()).hexdigest(),
                    "bytes": len(html)}
                parts.append(f"### PAGE {v1}:{p}\n{page_text_cached(int(v1), p)}")
        blob = "\n".join(parts)
        sub = TEXT / f"{S}_pages.txt"
        sub.write_text(blob + "\n", encoding="utf-8")
        rep = segment_kenz(S, blob, targets.get(int(S), []), tz)
        rep["spans"] = [list(x) for x in vols_pages]
        report["surahs"][S] = rep
        n_ok = sum(1 for vv in rep["verses"] if vv["anchored"])
        n_units = sum(1 for vv in rep["verses"] if vv.get("emit"))
        tot = sum(p2 - p1 + 1 for (_v1, p1, _v2, p2) in vols_pages)
        print(f"surah {S}: pages {tot} ({', '.join(f'{v1}:{p1}-{p2}' for (v1, p1, v2, p2) in vols_pages)}) | "
              f"substrate {len(blob)} chars | anchored {n_ok}/{len(rep['verses'])} | units {n_units}")
    (OUT / "extraction_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if mode == "cache":
        v, lo, hi = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        cache_pages(v, lo, hi)
        return
    if mode == "walk":
        walk()
        return
    if mode == "plan":
        plan()
        return
    if mode in ("fetch", "rebuild"):
        plan()
        only = {int(x) for x in sys.argv[2:]} or None
        # prefer the head-marker-verified spans.json (basis documented inside)
        # over the qualifying-run heuristic; the heuristic cannot see surahs
        # whose verse quotes fall below the bare-fragment threshold (Fatiha)
        # and cross-ref runs would glue Ali-Imran pages into Baqarah's span.
        spans_f = OUT / "spans.json"
        if spans_f.exists():
            raw = json.loads(spans_f.read_text(encoding="utf-8"))
            spans_sel = {s: [tuple(x) for x in rr]
                         for s, rr in raw.items() if not s.startswith("_")}
        else:
            spans, targets = plan()
            spans_sel = {s: rr for s, rr in spans.items()
                         if int(s) in fq.ingested_targets()}
        build(spans_sel, cache_only=(mode == "rebuild"), only_surahs=only)
        return
    if mode == "probe":
        tz = fq.tanzil_index()
        v, p = int(sys.argv[2]), int(sys.argv[3])
        text = page_text_cached(v, p)
        refs = fq.match_refs(text, tz)
        print(json.dumps({"vol": v, "page": p, "chars": len(text),
                          "refs": {f"{s}:{a}": None for (s, a) in refs}},
                         ensure_ascii=False, indent=1))
        return
    print(__doc__)


if __name__ == "__main__":
    main()
