#!/usr/bin/env python3
"""
Split DPO by surah (deterministic, never random) — aligns the DPO held-out set
with the SFT one so preference-behavior generalization can be measured on the
same anti-hallucination surahs.

Before: training/dpo.jsonl = 185 rows (all surahs), no eval split.

After:
  train  -> training/dpo.jsonl            surahs 1, 2, 19  (7 + 55 + 98 - overlap... actual counts asserted)
  heldout-> training/eval/dpo_eval.jsonl  surahs 6, 9, 14, 60

Rows are moved VERBATIM (no content edits); split_key already equals each row's
own surah and is preserved. Rows are written sorted by (surah, ayah). The
generation audit (training/dpo_generation_report.json) still describes all 185
generated rows and is intentionally untouched.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAIN = ROOT / "training/dpo.jsonl"
EVAL = ROOT / "training/eval/dpo_eval.jsonl"

TRAIN_SURAHS = {"1", "2", "19", "36", "55", "67", "71", "72"}
HELDOUT_SURAHS = {"6", "9", "14", "60"}


def load(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def verse_key_of(row):
    vk = (row.get("chosen") or {}).get("verse_key")
    if not vk:
        raise SystemExit(f"row without chosen.verse_key: {str(row)[:80]}")
    return vk


def sort_key(row):
    s, a = verse_key_of(row).split(":")
    return (int(s), int(a))


def write(p, rows):
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def main():
    rows = load(TRAIN)
    if EVAL.exists():
        rows = rows + load(EVAL)
        print(f"re-run detected: merging {len(rows)} rows from both files")

    before_keys = sorted(verse_key_of(r) for r in rows)
    if len(set(before_keys)) != len(before_keys):
        sys.exit("duplicate verse_keys in DPO rows — refusing")

    train, heldout = [], []
    for r in rows:
        s = verse_key_of(r).split(":")[0]
        if s in TRAIN_SURAHS:
            train.append(r)
        elif s in HELDOUT_SURAHS:
            heldout.append(r)
        else:
            sys.exit(f"row in unexpected surah {s} — refusing silent drop")

    # sanity: split_key must agree with surah membership
    for r in train + heldout:
        vk = verse_key_of(r)
        expected = f"surah_{vk.split(':')[0]}"
        if r["split_key"] != expected:
            sys.exit(f"split_key '{r['split_key']}' != surah {expected} for {vk}")

    # every row moved verbatim: compare serialized rows before/after
    canon = {verse_key_of(r): json.dumps(r, ensure_ascii=False, sort_keys=True) for r in rows}
    for r in train + heldout:
        if canon[verse_key_of(r)] != json.dumps(r, ensure_ascii=False, sort_keys=True):
            sys.exit(f"row {verse_key_of(r)} mutated during split — refusing")

    train.sort(key=sort_key)
    heldout.sort(key=sort_key)
    write(TRAIN, train)
    write(EVAL, heldout)

    after_keys = sorted(verse_key_of(r) for r in load(TRAIN) + load(EVAL))
    assert after_keys == before_keys, "verse_key multiset changed — refusing"

    from collections import Counter
    tc = Counter(verse_key_of(r).split(":")[0] for r in train)
    hc = Counter(verse_key_of(r).split(":")[0] for r in heldout)
    print(f"train: {len(train)} rows {dict(sorted(tc.items()))} -> training/dpo.jsonl")
    print(f"held-out eval: {len(heldout)} rows {dict(sorted(hc.items()))} -> training/eval/dpo_eval.jsonl")
    print("total preserved:", len(after_keys))


if __name__ == "__main__":
    main()
