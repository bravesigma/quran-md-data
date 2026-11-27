#!/usr/bin/env python3
"""
PHASE 3 ACCEPTANCE TEST: 6:74 against 2:133, 14:41, 9:114, 19:41-48, 60:4.

The graph must surface BOTH the lexical link AND the usage split, and carry
the Sunni and Imami positions on Azar with sources. Run: python3 tests/test_6_74.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW = ROOT / "raw"

PASS = True

def check(name, cond, detail=""):
    global PASS
    mark = "PASS" if cond else "FAIL"
    if not cond:
        PASS = False
    print(f"[{mark}] {name}" + (f" — {detail}" if detail else ""))

def main():
    E = [json.loads(l) for l in (DATA_DIR / "xref_edges.jsonl").open(encoding="utf-8")]

    # 1. lexical link via lemma أَبٍ from 6:74
    ab_lemma_edges = [e for e in E if e["from"] == "6:74" and e["source"] == "lexical"
                      and e["evidence"].get("shared_lemma") == "أَبٍ"
                      and e["relation"] == "same_usage"]
    targets = {e["to"] for e in ab_lemma_edges}
    check("lexical same_usage edges via lemma أَبٍ", len(ab_lemma_edges) >= 5,
          f"targets={sorted(targets)}")
    check("…covers 9:114 and 60:4", {"9:114", "60:4"} <= targets)

    # 2. root link to 2:133 (ابو)
    root_edge = [e for e in E if e["from"] == "6:74" and e["to"] == "2:133"
                 and e["source"] == "lexical" and e["evidence"].get("shared_root") == "ابو"]
    check("lexical link 6:74 ↔ 2:133 via root ابو", len(root_edge) >= 1)

    # 3. usage split: NO أب-family link to 14:41; contrast edges exist
    ab_to_1441 = [e for e in E if e["from"] == "6:74" and e["to"] == "14:41"
                  and e["source"] == "lexical"
                  and (e["evidence"].get("shared_root") == "ابو" or e["evidence"].get("shared_lemma") == "أَبٍ")]
    check("no أب-family lexical link 6:74 → 14:41", len(ab_to_1441) == 0,
          "14:41 uses lemma وَٰلِدَيَّ (root ولد)")
    contrast = [e for e in E if e["from"] == "14:41" and e["relation"] == "contrast"
                and e["to"] in ("6:74", "9:114", "60:4")]
    check("contrast edges 14:41 → {6:74, 9:114, 60:4}", len(contrast) >= 3,
          f"{len(contrast)} contrast edges")

    # 4. exegetical edges via Ibn Kathir's own citations
    ibn_k = [e for e in E if e["from"] == "6:74" and e.get("citing_mufassir") == "tafsir_ibn_kathir_ar"
             and (e["to"].startswith("19:") or e["to"] == "9:114")]
    check("exegetical edges citing_mufassir=Ibn Kathir → 19:xx / 9:114", len(ibn_k) >= 5,
          f"{len(ibn_k)} edges")

    # 5. parallel_narrative relation assigned
    para = [e for e in E if e["from"] == "6:74" and e["relation"] == "parallel_narrative"]
    check("parallel_narrative edges from 6:74", len(para) >= 5, f"{len(para)} edges")

    # 6. positions with sources
    v74 = json.loads((RAW / "006-074.json").read_text(encoding="utf-8"))
    pos = v74.get("positions", [])
    sunni = [p for p in pos if p["tradition"] == "sunni" and p.get("verification") == "verified"
             and p.get("citations")]
    imami = [p for p in pos if p["tradition"] == "imami"]
    check("Sunni position on Azar with verified stored-text citation", len(sunni) >= 1)
    imami_grounded = (len(imami) >= 1
                      and imami[0].get("verification") == "verified"
                      and any(c.get("work") == "tafsir_majma_albayan"
                              for c in imami[0].get("citations", []))
                      and imami[0].get("grounding", {}).get("pending"))
    check("Imami position grounded from stored Majma' text; pending list honest",
          imami_grounded,
          "Majma' ingested (v2 substrate); Al-Mizan license-blocked; Qummi pending transcription")
    ok = True
    for p in pos:
        for c in p.get("citations", []):
            t = (ROOT / c["source_id"]).read_text(encoding="utf-8")
            if c["quote_ar"] not in t:
                ok = False
    check("all position citations verbatim in stored substrate (sunni + imami)", ok)

    # 7. review queue discipline
    classified = [e for e in E if e.get("relation")]
    queued = [e for e in classified if e.get("review_status") == "queue" and not e.get("human_reviewed")]
    check("all classified edges remain in review queue (human_reviewed=false)",
          len(classified) == len(queued))

    print()
    print("RESULT:", "PASS" if PASS else "FAIL")
    sys.exit(0 if PASS else 1)

if __name__ == "__main__":
    main()
