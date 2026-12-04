#!/usr/bin/env python3
"""
expand_dpo_surah.py — stage chosen-only DPO rows for a newly ingested surah
(the committed, reusable version of the one-off staging used for surah 55).

Policy (unchanged):
  - chosen = the surah's grounded SFT outputs (already verify.py-gated);
  - rejected = None + PENDING rejected_source: NEVER hand-written, filled by
    scripts/generate_dpo_negatives.py gen/judge/apply against a real base
    model (on-policy, no stored context);
  - never touches rows of other surahs, never touches eval holdout rows;
  - idempotent: verses already present (by chosen.verse_key) are skipped;
  - sorts by (surah, ayah) of chosen.verse_key afterwards.
Run resplit_dpo_by_surah.py (surah registered as TRAIN) afterwards, then
flatten_training.py.

Usage: python3 scripts/expand_dpo_surah.py 36
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAIN_DIR = ROOT / "training"


def vk_of(row):
    return row["chosen"]["verse_key"]


def sort_key(row):
    s, a = vk_of(row).split(":")
    return (int(s), int(a))


def main():
    surah = int(sys.argv[1]) if len(sys.argv) > 1 else 67
    prefix = f"surah_{surah}"
    dpo_path = TRAIN_DIR / "dpo.jsonl"
    rows = [json.loads(l) for l in dpo_path.open(encoding="utf-8") if l.strip()]
    have = {vk_of(r) for r in rows}

    sft = [json.loads(l) for l in (TRAIN_DIR / "sft.jsonl").open(encoding="utf-8") if l.strip()]
    added = 0
    for rec in sft:
        if rec.get("split_key") != prefix:
            continue
        vkey = rec["output"]["verse_key"]
        if vkey in have:
            print(f"{vkey}: already in dpo.jsonl, skipped")
            continue
        rows.append({
            "prompt": rec["instruction"],
            "chosen": rec["output"],
            "rejected": None,
            "rejected_source": ("PENDING: generate with "
                                "scripts/generate_dpo_negatives.py against a real base "
                                "model (must be REAL on-policy output, not hand-written)"),
            "failure_mode": None,
            "split_key": prefix,
        })
        have.add(vkey)
        added += 1

    rows.sort(key=sort_key)
    with dpo_path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"staged {added} chosen-only rows for surah {surah}; dpo.jsonl now {len(rows)} rows")
    n_pending = sum(1 for r in rows if r.get("rejected") is None)
    print(f"rows still PENDING rejected generation: {n_pending}")


if __name__ == "__main__":
    main()
