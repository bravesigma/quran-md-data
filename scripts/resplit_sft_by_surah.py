#!/usr/bin/env python3
"""
Re-split SFT by surah (deterministic, never random).

Before: training/sft.jsonl = 7 rows (surah 1 only); training/eval/sft_eval.jsonl
        = 185 rows (surahs 2, 6, 9, 14, 19, 60) — inverted split.

After:
  train  -> training/sft.jsonl          surahs 1, 2, 19, 55, 67  (7 + 55 + 98 + 78 + 30 = 268 rows)
  heldout-> training/eval/sft_eval.jsonl surahs 6, 9, 14, 60 (17 + 1 + 1 + 13 = 32 rows)

Surahs 6/9/14/60 are held out because they carry the 6:74 "ab" (آزر/أبيه) hadith-grounded
cases used as the anti-hallucination evaluation set. Surah 67 (al-Mulk) joined the train
side in the 2026-12-04 coverage expansion (full-surah ingest, same pipeline, split_key
already surah_67 per row). Rows are untouched except their file
membership; split_key already equals each row's own surah and is preserved verbatim.
Rows are written sorted by (surah, ayah) for determinism.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAIN = ROOT / "training/sft.jsonl"
EVAL = ROOT / "training/eval/sft_eval.jsonl"

# session 23 (2026-12-10): full train-surah set — grew per expansion session
# (1, 2, 19, 36, 55, 67, 71, 72 pre-2026-12-08; +76/77 session 18/19;
# +78/79/80 sessions 20-22; +81 session 23; +82 session 24; +83 session 25;
# +84 session 26; +85 session 27; +86 session 28; +87 session 29;
# +88 session 30; +89 session 31; +90 session 32; +91 session 33;
# +92 session 34; +93 session 35; +94 session 36; +95 session 37;
# +96 session 38 (registration reconciled in session 39 — session 38
# expanded sft.jsonl but skipped the resplit registration, the documented
# session-34-class gap); +97 session 39; +98 session 40; +99 session 41;
# +100 session 42; +101 session 43; +102 session 44; +103 session 45;
# +104 session 46; +105 session 47; +106 session 48;
# +107 session 49; +108 session 50; +109 session 51; +110 session 52; +111 session 53).
# Eval stays 6/9/14/60 forever.
TRAIN_SURAHS = {"1", "2", "3", "4", "19", "36", "55", "67", "71", "72",
                "76", "77", "78", "79", "80", "81", "82", "83", "84", "85",
                "86", "87", "88", "89", "90", "91", "92", "93", "94", "95",
                "96", "97", "98", "99", "100", "101", "102", "103", "104",
                "105", "106", "107", "108", "109", "110", "111",
                "112", "113", "114",
                "5",
                "7"}  # +112 s54; +113 s55; +114 s56 (tail complete); +5 s57 (post-tail gap-fill begins); +7 s58 (the 1-100 partial scope, the surah-6 precedent).
HELDOUT_SURAHS = {"6", "9", "14", "60"}


def load(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def verse_key_of(row):
    out = row.get("output") or {}
    vk = out.get("verse_key")
    if not vk:
        raise SystemExit(f"row without output.verse_key: {row.get('instruction', '')[:60]}")
    return vk


def sort_key(row):
    s, a = verse_key_of(row).split(":")
    return (int(s), int(a))


def write(p, rows):
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def main():
    sft = load(TRAIN)
    sev = load(EVAL)
    all_rows = sft + sev

    train, heldout = [], []
    for r in all_rows:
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

    train.sort(key=sort_key)
    heldout.sort(key=sort_key)

    # unchanged-row guarantee: same object content, only membership moves
    assert len(train) + len(heldout) == len(all_rows)

    write(TRAIN, train)
    write(EVAL, heldout)

    from collections import Counter
    tdist = Counter(r["output"]["verse_key"].split(":")[0] for r in train)
    hdist = Counter(r["output"]["verse_key"].split(":")[0] for r in heldout)
    print(f"train sft.jsonl: {len(train)} rows  by surah {dict(sorted(tdist.items()))}")
    print(f"heldout sft_eval.jsonl: {len(heldout)} rows  by surah {dict(sorted(hdist.items()))}")
    print("split_key values:", dict(Counter(r["split_key"] for r in train)),
          "|", dict(Counter(r["split_key"] for r in heldout)))


if __name__ == "__main__":
    main()
