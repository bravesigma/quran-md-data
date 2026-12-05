#!/usr/bin/env python3
"""
Deterministically split data/xref_edges.jsonl into shard files
(xref_edges_00.jsonl, xref_edges_01.jsonl, ...) each <= TARGET MiB.

Used by the HF mirror sync: Hugging Face's pre-receive hook rejects any file
> 10 MiB, and the 19 MiB xref_edges.jsonl blob is baked into the canonical
GitHub history, so the HF mirror is synced as a single-commit orphan snapshot
in which this one file is sharded (same convention as words_00/01/02.jsonl).
The canonical single file stays on GitHub; row order is preserved exactly and
no line is ever split across shards.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "xref_edges.jsonl"
TARGET_BYTES = 9_500_000  # < HF's 10 MiB pre-receive limit, with headroom


def main():
    raw = SRC.read_bytes()
    lines = raw.splitlines(keepends=True)
    total = sum(len(l) for l in lines)
    if total != len(raw):
        print("ERROR: newline reconstruction mismatch", file=sys.stderr)
        sys.exit(1)
    shards = []
    cur, cur_bytes = [], 0
    for l in lines:
        if cur and cur_bytes + len(l) > TARGET_BYTES:
            shards.append(cur)
            cur, cur_bytes = [], 0
        cur.append(l)
        cur_bytes += len(l)
    if cur:
        shards.append(cur)
    for f in ROOT.glob("data/xref_edges_*.jsonl"):
        f.unlink()
    rows = 0
    for i, shard in enumerate(shards):
        out = ROOT / f"data/xref_edges_{i:02d}.jsonl"
        out.write_bytes(b"".join(shard))
        n = len(shard)
        rows += n
        size = out.stat().st_size
        assert size <= 10_000_000, f"shard {out.name} exceeds 10 MiB: {size}"
        print(f"{out.name}: {n} rows, {size} bytes")
    parsed = 0
    for f in sorted(ROOT.glob("data/xref_edges_*.jsonl")):
        for line in f.open(encoding="utf-8"):
            if line.strip():
                json.loads(line)
                parsed += 1
    assert parsed == rows, f"row count mismatch: {parsed} parsed vs {rows} written"
    print(f"OK: {len(shards)} shards, {rows} rows total (single-file count: "
          f"{sum(1 for l in raw.splitlines() if l.strip())})")


if __name__ == "__main__":
    main()
