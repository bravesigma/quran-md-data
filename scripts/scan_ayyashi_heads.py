#!/usr/bin/env python3
"""Locate surah-head markers in the cached Ayyashi pages (offline scan).

Ayyashi print style: section heads look like '(N) من سورة البقرة' or
'سورة الأنعام ...' at the start of the commentary section (editor's
bracketed titles '[سورة ...]' also occur). Front matter = vol1 pp.1-18
(TOC says في فضل القرآن فيه 18 حديثا before تفسير starts; verified
empirically: p20 already carries Fatiha hadiths).

Outputs a candidate report: for each target surah, pages whose text
contains the surah-name marker with context, so head pages can be
picked and spans.json written.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_qummi_eshia as fq
import fetch_ayyashi_eshia as fa

OUT = fa.OUT
VOL_PAGES = fa.VOL_PAGES

TARGETS = {
    1: ["الفاتحة", "الحمد", "أم الكتاب"],
    2: ["البقرة"],
    6: ["الأنعام"],
    9: ["التوبة", "البراءة"],
    14: ["ابراهيم", "إبراهيم"],
    19: ["مريم"],
    36: ["يس", "يس"],
    55: ["الرحمن"],
    60: ["الممتحنة", "الممتحنه"],
    67: ["الملك"],
    71: ["نوح"],
    72: ["الجن"],
}

# pages 1..N of each volume, from cache
def fold_yeh(s: str) -> str:
    """Fold Persian/Arabic letter variants + alef forms for name matching."""
    table = {0x64A: 0x6CC, 0x643: 0x6A9, 0x623: 0x627, 0x625: 0x627, 0x622: 0x627}
    return s.translate(table)


def all_page_texts():
    for vol in (1, 2):
        for p in range(1, VOL_PAGES[vol] + 1):
            f = fa.PAGES / f"{vol}_{p:03d}.html"
            if f.exists() and f.stat().st_size > 12000:
                yield vol, p, fq.html_to_text(f.read_text(encoding="utf-8", errors="replace"))


def main():
    report = {}
    for vol, p, text in all_page_texts():
        ftext = fold_yeh(text)
        if vol == 1 and p <= 18:
            continue  # front matter
        # head-like occurrences: surah name preceded by 'سورة' within a short window
        for s, names in TARGETS.items():
            for name in set(names):
                fname = fold_yeh(name)
                for m in re.finditer(re.escape(fname), ftext):
                    st = max(0, m.start() - 60)
                    ctx = text[st:m.end() + 30].replace("\n", " ")
                    if "سورة" in fold_yeh(ctx):
                        report.setdefault(s, []).append({
                            "loc": f"{vol}:{p}",
                            "pos": m.start(),
                            "ctx": ctx[:110],
                        })
    out = {}
    for s in sorted(TARGETS, key=int):
        cands = report.get(s, [])
        # dedupe per page, keep first occurrence per page
        seen = {}
        for c in cands:
            seen.setdefault(c["loc"], c)
        out[s] = list(seen.values())
        print(f"surah {s:>2}: {len(out[s])} candidate pages: "
              + ", ".join(f"{c['loc']}{'*' if 'سورة' in c['ctx'].split(c['ctx'][-30:])[0] else ''}" for c in out[s][:6]))
        for c in out[s][:3]:
            print(f"    {c['loc']}: …{c['ctx'][:100]}")
    (OUT / "head_scan.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("written", OUT / "head_scan.json")


if __name__ == "__main__":
    main()
