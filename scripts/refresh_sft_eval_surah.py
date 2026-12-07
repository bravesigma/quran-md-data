#!/usr/bin/env python3
"""
refresh_sft_eval_surah.py — regenerate SFT EVAL rows for one already-ingested
surah from the CURRENT KB, using compile_v2's own composers (same shape as
expand_sft_surah.py, but for the held-out eval side).

Why: expand_sft_surah.py only appends TRAIN rows and skips verses already
present, so when new units (e.g. Al-Mizan surah-6) arrive for an EVAL surah,
the eval rows stay stale. This script re-renders ONLY the eval rows whose
verse_key belongs to the given surah — it never touches other eval rows,
never touches training/sft.jsonl, DPO, or probe artifacts.

Also rewrites the per-verse md pages for that surah (same composer).

Usage: python3 scripts/refresh_sft_eval_surah.py 6
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compile_v2 import answer_for_verse, compile_verse_md, load_jsonl  # noqa: E402

DATA_DIR = ROOT / "data"
TRAIN_DIR = ROOT / "training"
MD_DIR = ROOT / "md" / "surahs"

EVAL_META = {
    "grounded": True,
    "split_key": None,  # filled per-row from the existing row
}


def verse_key_of(row):
    return row["output"]["verse_key"]


def main():
    surah = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    prefix = f"{surah:03d}"
    raw = sorted(RAW := (ROOT / "raw").glob(f"{prefix}-*.json"))
    if not raw:
        sys.exit(f"no raw/{prefix}-*.json records")

    units = load_jsonl(DATA_DIR / "commentary_units.jsonl")
    edges = load_jsonl(DATA_DIR / "xref_edges.jsonl")
    words = []
    for wf in sorted(DATA_DIR.glob("words_[0-9]*.jsonl")):
        words.extend(json.loads(l) for l in wf.open(encoding="utf-8"))

    eval_path = TRAIN_DIR / "eval" / "sft_eval.jsonl"
    rows = [json.loads(l) for l in eval_path.open(encoding="utf-8") if l.strip()]
    n_target = sum(1 for r in rows if verse_key_of(r).split(":")[0] == str(surah))
    print(f"sft_eval rows for surah {surah}: {n_target} of {len(rows)}")

    by_vk = {}
    for jf in raw:
        v = json.loads(jf.read_text(encoding="utf-8"))
        by_vk[v["verse_key"]] = v

    out, refreshed = [], 0
    for r in rows:
        vk = verse_key_of(r)
        if vk.split(":")[0] != str(surah):
            out.append(r)
            continue
        if vk not in by_vk:
            print(f"  WARN {vk}: no raw record, row left as-is")
            out.append(r)
            continue
        ans = answer_for_verse(by_vk[vk], units, edges, words)
        old_keys = set(r["output"].keys())
        new_keys = set(ans.keys())
        if old_keys != new_keys:
            print(f"  note {vk}: output keys changed {sorted(old_keys ^ new_keys)}")
        nr = dict(r)
        nr["output"] = ans
        out.append(nr)
        refreshed += 1

    eval_path.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out),
        encoding="utf-8")
    print(f"refreshed {refreshed} eval rows; file now {len(out)} rows")

    # md pages for the surah
    n = 0
    for vk, v in sorted(by_vk.items()):
        name = (v.get("surah_name_en") or f"Surah {surah}").lower()
        slug = f"{prefix}-{name.replace(' ', '-').replace(chr(39), '')}"
        out_dir = MD_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{prefix}-{v['ayah_number']:03d}.md").write_text(
            compile_verse_md(v, units, edges, words), encoding="utf-8")
        n += 1
    print(f"md pages rewritten: {n}")


if __name__ == "__main__":
    main()
