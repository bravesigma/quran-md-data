#!/usr/bin/env python3
"""
audit_narrators.py — verify every narrators.jsonl verbatim_grounding entry:
quote_ar must be a verbatim substring of the stored substrate file, and the
substrate_sha256 must match the file's current sha256 (both, per entry).

No recall: pure string matching against stored files. Exits non-zero on any
issue; prints one line per entry class.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NARR = ROOT / "data/narrators.jsonl"


def main():
    rows = [json.loads(l) for l in NARR.open(encoding="utf-8") if l.strip()]
    issues, checked = [], 0
    for r in rows:
        for g in r.get("verbatim_grounding", []):
            qk = g.get("quote_key", "?")
            rel, quote, sha = g.get("substrate", ""), g.get("quote_ar", ""), g.get("substrate_sha256", "")
            if not rel or not quote:
                issues.append((r["id"], qk, "missing substrate/quote fields"))
                continue
            f = ROOT / rel
            if not f.exists():
                issues.append((r["id"], qk, f"substrate file missing: {rel}"))
                continue
            data = f.read_bytes()
            actual = hashlib.sha256(data).hexdigest()
            if sha and actual != sha:
                issues.append((r["id"], qk, f"sha256 mismatch stored={sha[:12]} actual={actual[:12]}"))
            text = data.decode("utf-8", errors="ignore")
            checked += 1
            if quote not in text:
                issues.append((r["id"], qk, "quote_ar NOT verbatim in substrate"))
    n_eval = sum(len(r.get("evaluations", [])) for r in rows)
    print(f"narrators={len(rows)} evaluations={n_eval} grounding_entries_checked={checked} issues={len(issues)}")
    for i in issues:
        print("ISSUE:", i)
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
