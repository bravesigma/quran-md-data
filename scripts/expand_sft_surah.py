#!/usr/bin/env python3
"""
expand_sft_surah.py — append grounded SFT rows + md pages for a newly ingested
surah WITHOUT touching the curated DPO/probe artifacts.

Why not run compile_v2.py wholesale after expansion:
  compile_v2.main() rewrites training/dpo.jsonl with rejected=None placeholders,
  regenerates hallucination_probe.jsonl from a fixed pick list, and writes the
  intermediate split with EVAL_SURAHS={2,6,9,14,19,60} — all three would
  destroy curated state (153 real DPO rejected outputs; the 45-item probe; the
  final by-surah split). The expansion therefore reuses compile_v2's OWN row
  composers (answer_for_verse / compile_verse_md) via import and only:
    1. appends the new surah's rows to training/sft.jsonl (train side — the
       new surah is a TRAIN surah; the heldout eval set is fixed by the
       anti-hallucination family and must not change),
    2. writes the per-verse md pages for the new surah,
    3. sorts sft.jsonl by (surah, ayah).
  Idempotent: verses already present in sft.jsonl are skipped, so re-runs and
  partial re-ingests are safe. Run scripts/resplit_sft_by_surah.py afterwards
  (with the surah registered as TRAIN) and scripts/flatten_training.py last.

Usage: python3 scripts/expand_sft_surah.py 67
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compile_v2 import answer_for_verse, compile_verse_md, load_jsonl  # noqa: E402

RAW_DIR = ROOT / "raw"
DATA_DIR = ROOT / "data"
TRAIN_DIR = ROOT / "training"
MD_DIR = ROOT / "md" / "surahs"


def verse_key_of(row):
    return row["output"]["verse_key"]


def sort_key(row):
    s, a = verse_key_of(row).split(":")
    return (int(s), int(a))


def main():
    surah = int(sys.argv[1]) if len(sys.argv) > 1 else 67
    prefix = f"{surah:03d}"
    targets = sorted(RAW_DIR.glob(f"{prefix}-*.json"))
    if not targets:
        sys.exit(f"no raw/{prefix}-*.json records — run ingest_verses.py first")

    units = load_jsonl(DATA_DIR / "commentary_units.jsonl")
    edges = load_jsonl(DATA_DIR / "xref_edges.jsonl")
    words = []
    for wf in sorted(DATA_DIR.glob("words_[0-9]*.jsonl")):
        words.extend(json.loads(l) for l in wf.open(encoding="utf-8"))

    sft_path = TRAIN_DIR / "sft.jsonl"
    existing = [json.loads(l) for l in sft_path.open(encoding="utf-8") if l.strip()]
    have = {verse_key_of(r) for r in existing}

    added = 0
    for jf in targets:
        v = json.loads(jf.read_text(encoding="utf-8"))
        vk = v["verse_key"]
        if vk in have:
            print(f"{vk}: already in sft.jsonl, skipped")
            continue
        ans = answer_for_verse(v, units, edges, words)
        rec = {
            "instruction": f"Grounded analysis of Quran {vk}: morphology (Quranic Arabic Corpus), Sunni classical tafsir (stored verbatim excerpts), cross-reference notes, and positions — with provenance. No unverified content.",
            "output": ans,
            "split_key": f"surah_{surah}",
            "grounded": True,
        }
        existing.append(rec)
        added += 1
        # md page (same composer as compile_v2 -> same verified shape)
        name = (v.get("surah_name_en") or f"Surah {surah}").lower()
        slug = f"{prefix}-{name.replace(' ', '-').replace(chr(39), '')}"
        out_dir = MD_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{prefix}-{v['ayah_number']:03d}.md").write_text(
            compile_verse_md(v, units, edges, words), encoding="utf-8")

    existing.sort(key=sort_key)
    with sft_path.open("w", encoding="utf-8") as f:
        for r in existing:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    from collections import Counter
    dist = Counter(verse_key_of(r).split(":")[0] for r in existing)
    print(f"added {added} rows; sft.jsonl now {len(existing)} rows by surah: "
          f"{dict(sorted(dist.items(), key=lambda kv: int(kv[0])))}")


if __name__ == "__main__":
    main()
