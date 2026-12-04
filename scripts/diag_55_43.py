#!/usr/bin/env python3
"""Efficient diagnosis of the 55:43 phrase-scan hit: locate the best
contiguous folded run of the verse text inside (a) the per-surah substrate
and (b) the per-verse substrate, with context, and show the extraction
report flag for the verse. Deterministic, cache-only, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch_qummi_eshia as fq  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "raw/sources/tafsir_al_qummi"
S, A = 55, 43
VK = f"{S}:{A}"


def best_run(verse_words, sub_words):
    """Longest contiguous run of the VERSE (in order) appearing in sub_words.
    Efficient: index sub positions by first word."""
    idx = {}
    for i, w in enumerate(sub_words):
        idx.setdefault(w, []).append(i)
    best = (0, -1)  # (run_len, sub_pos)
    n, m = len(verse_words), len(sub_words)
    for start in range(n):
        for i in idx.get(verse_words[start], ()):
            k = 0
            while start + k < n and i + k < m and verse_words[start + k] == sub_words[i + k]:
                k += 1
            if k > best[0]:
                best = (k, i)
    return best


def report(vw, sw, label):
    k, pos = best_run(vw, sw)
    ctx = " ".join(sw[max(0, pos - 8):pos + k + 8]) if pos >= 0 else ""
    print(f"{label}: best run = {k} words ({sum(len(w) for w in sw[pos:pos+k])} chars)")
    print(f"  verse run: {' '.join(vw[:k])}")
    print(f"  context:   ...{ctx[:300]}...")
    return k


vw = fq.mfold(json.load(open(ROOT / f"raw/{S:03d}-{A:03d}.json"))["arabic_text"]).split()

per_surah = fq.mfold((OUT / f"text/{S}_pages.txt").read_text(encoding="utf-8")).split()
report(vw, per_surah, "per-surah substrate")

per_verse_p = OUT / f"text/{S}-{A:03d}.txt"
if per_verse_p.exists():
    per_verse = fq.mfold(per_verse_p.read_text(encoding="utf-8")).split()
    report(vw, per_verse, "per-verse substrate")
else:
    print("per-verse substrate: MISSING", per_verse_p.name)

rep = OUT / "extraction_report.json"
if rep.exists():
    r = json.loads(rep.read_text(encoding="utf-8"))
    hit = None
    if isinstance(r, dict):
        for key in (f"{VK}", f"{S:03d}-{A:03d}"):
            if key in r:
                hit = r[key]
    if hit is None and "verses" in r:
        hit = r["verses"].get(VK) or r["verses"].get(f"{S:03d}-{A:03d}")
    print("extraction_report entry:", json.dumps(hit, ensure_ascii=False)[:400] if hit else "not found")
