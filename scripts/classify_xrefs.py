#!/usr/bin/env python3
"""
Phase 3: apply LLM-classifier decisions to queued xref edges.

The classifier's decisions live in data/xref_review_decisions.json and were
made ONLY from supplied verse text + corpus evidence (see that file's note).
This script is deterministic: it matches decisions to queued edges, fills
relation + records the rationale, and keeps review_status='queue' with
human_reviewed=false. Human review flips edges to accepted.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

def main():
    dec = json.loads((DATA_DIR / "xref_review_decisions.json").read_text(encoding="utf-8"))
    edges = [json.loads(l) for l in (DATA_DIR / "xref_edges.jsonl").open(encoding="utf-8")]
    applied = 0
    for d in dec["decisions"]:
        m = d["match"]
        if d.get("create"):
            edges.append({
                "from": m["from"],
                "to": m["to"],
                "source": m["source"],
                "relation": d["relation"],
                "evidence": d.get("evidence", {"kind": "llm_review"}),
                "citing_mufassir": m.get("citing_mufassir"),
                "confidence": 0.85,
                "human_reviewed": False,
                "review_status": "queue",
                "classifier_rationale": d["rationale"],
                "classified_by": dec["classifier"],
            })
            applied += 1
            continue
        matched = False
        for e in edges:
            if e["from"] == m["from"] and e["to"] == m["to"] and e["source"] == m["source"] and e["relation"] is None:
                ev_kind = m.get("evidence_kind")
                if ev_kind and e["evidence"].get("kind") != ev_kind:
                    continue
                e["relation"] = d["relation"]
                e["classifier_rationale"] = d["rationale"]
                e["classified_by"] = dec["classifier"]
                e["review_status"] = "queue"
                e["human_reviewed"] = False
                applied += 1
                matched = True
                break
        if not matched:
            # classifier-created edge (e.g. narrative link not present in citation graph)
            edges.append({
                "from": m["from"],
                "to": m["to"],
                "source": m["source"],
                "relation": d["relation"],
                "evidence": {"kind": "llm_review", "basis": "classifier decision from supplied verse texts + corpus evidence"},
                "citing_mufassir": m.get("citing_mufassir"),
                "confidence": 0.8,
                "human_reviewed": False,
                "review_status": "queue",
                "classifier_rationale": d["rationale"],
                "classified_by": dec["classifier"],
            })
            applied += 1
    with (DATA_DIR / "xref_edges.jsonl").open("w", encoding="utf-8") as f:
        for e in edges:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    rel = sum(1 for e in edges if e.get("relation"))
    print(f"classifier decisions applied: {applied}; edges with relation: {rel}/{len(edges)} (rest queued unclassified)")

if __name__ == "__main__":
    main()
