#!/usr/bin/env python3
"""List the pericope pages the Qummi gap audit expects but finds uncached,
grouped per surah, so they can be refetched. Read-only diagnostic."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_qummi_eshia as fq  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "raw/sources/tafsir_al_qummi"

# same TOC parsing as qummi_gap_audit.py
pericopes = {}
for pf in sorted((OUT / "pages").glob("*.html")):
    m = re.match(r"(\d+)_(\d+)\.html", pf.name)
    if not m:
        continue
    vol, pg = int(m.group(1)), int(m.group(2))
    if not ((vol == 1 and pg >= 400) or (vol == 2 and pg >= 452)):
        continue
    text = fq.html_to_text(pf.read_text(encoding="utf-8", errors="replace"))
    for pc in fq.parse_toc(text, vol):
        pericopes[(pc["surah"], pc["a"], pc["b"])] = pc["page"]

cu = [json.loads(l) for l in (ROOT / "data/commentary_units.jsonl").open(encoding="utf-8") if l.strip()]
covered = set()
for u in cu:
    if u.get("work") != "tafsir_al_qummi":
        continue
    s, e = u["span"]["start"], u["span"]["end"]
    k = lambda v: (int(v.split(":")[0]), int(v.split(":")[1]))
    cur, end = k(s), k(e)
    if cur > end:
        cur, end = end, cur
    while cur <= end:
        covered.add(f"{cur[0]}:{cur[1]}")
        if cur == end:
            break
        cur = (cur[0], cur[1] + 1)

all_verses = [json.load(open(f, encoding="utf-8"))["verse_key"]
              for f in sorted((ROOT / "raw").glob("[0-9]*.json"))]
missing = [v for v in all_verses if v not in covered]
cached_pages = {p.name for p in (OUT / "pages").glob("*.html")}

per_page = {}
per_surah = {}
for v in missing:
    s, a = map(int, v.split(":"))
    cands = [(k, pg) for k, pg in pericopes.items() if k[0] == s and k[1] <= a <= k[2]]
    for (k, pg) in cands:
        vol = 1 if pg <= fq.VOL_PAGES[1][1] else 2
        pf = f"{vol}_{pg:03d}.html"
        if pf not in cached_pages:
            per_page.setdefault(pf, []).append(v)
            per_surah.setdefault(s, set()).add(pf)

print("verses without Qummi unit:", len(missing))
print("uncached pericope pages:", len(per_page))
for s in sorted(per_surah):
    print(f"  surah {s}: pages {sorted(per_surah[s])}")
json.dump({"missing_verses": missing,
           "uncached_pages": {p: sorted(v) for p, v in sorted(per_page.items())}},
          open(ROOT / "raw/sources/tafsir_al_qummi/uncached_pages.json", "w"),
          ensure_ascii=False, indent=1)
print("written: raw/sources/tafsir_al_qummi/uncached_pages.json")
