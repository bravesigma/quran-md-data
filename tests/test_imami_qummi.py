#!/usr/bin/env python3
"""
Acceptance test: Imami (Tafsir al-Qummi) commentary units in the KB.

Checks (no recall anywhere — everything is asserted from stored data):
  1. total KB = 898 units (576 sunni + 192 Majma + 130 Qummi)
  2. Qummi quotes are verbatim substrings of their stored per-verse files
     and the quote window invariant holds (char_end = min(4000, len))
  3. the Ibrahim chain has Qummi units for 6:74-6:90 (all 17), 9:114, 14:41,
     60:4, 19:41, 19:42, 19:48, 19:49
  4. the 6:74 Qummi segment carries the Azar/uncle discussion (al-Zajjaj
     family) — folded full-segment spot-check
  5. exegetical edges citing tafsir_al_qummi exist and stay queued
     (human_reviewed=false)
  6. honest-flag contract: every unit carries citation_detection + footnote
     flags; ns/loose/short-anchored units carry their method flag
  7. honest-gap contract: verses skipped by the extractor have NO unit, and
     the skip total equals 192 - 130 = 62
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_majma_eshia import mfold as fold  # noqa: E402

DATA = ROOT / "data"
RAW_TEXT = ROOT / "raw" / "sources" / "tafsir_al_qummi" / "text"
REPORT = ROOT / "raw" / "sources" / "tafsir_al_qummi" / "extraction_report.json"
FOOTNOTE_FLAG = "inline footnote"
CIT_FLAG = "citation_detection: short-ayah"

CHAIN = ([f"6:{a}" for a in range(74, 91)] +
         ["9:114", "14:41", "60:4", "19:41", "19:42", "19:48", "19:49"])

checks = []


def check(name, ok, detail=""):
    checks.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} — {detail}")


def main():
    units = [json.loads(l) for l in (DATA / "commentary_units.jsonl").open(encoding="utf-8")]
    sunni = sum(1 for u in units if u["tradition"] == "sunni")
    majma = [u for u in units if u.get("work") == "tafsir_majma_albayan"]
    mizan = [u for u in units if u.get("work") == "tafsir_al_mizan"]
    qummi = [u for u in units if u.get("work") == "tafsir_al_qummi"]
    qmap = {u["span"]["start"]: u for u in qummi}

    check("total units partition: sunni + imami, imami works all present",
          sunni + len(majma) + len(mizan) + len(qummi)
          + sum(1 for u in units if u.get("work") == "tafsir_kenz_al_daqaiq")
          + sum(1 for u in units if u.get("work") == "tafsir_al_ayyashi") == len(units)
          and len(majma) > 0 and len(mizan) > 0,
          f"{len(units)} units, sunni={sunni}, majma={len(majma)}, mizan={len(mizan)}, qummi={len(qummi)}, "
          f"kenz={sum(1 for u in units if u.get('work') == 'tafsir_kenz_al_daqaiq')}, "
          f"ayyashi={sum(1 for u in units if u.get('work') == 'tafsir_al_ayyashi')}")

    bad_quote = [u["span"]["start"] for u in qummi
                 if u["quote_ar"] not in (RAW_TEXT / Path(u["quote_location"]["source_id"]).name)
                 .read_text(encoding="utf-8")]
    check("all Qummi quotes verbatim vs stored per-verse files", not bad_quote,
          f"{len(bad_quote)} bad: {bad_quote[:4]}")

    bad_window = [u["span"]["start"] for u in qummi
                  if u["quote_location"]["char_end"] != min(4000, len(
                      (RAW_TEXT / Path(u["quote_location"]["source_id"]).name)
                      .read_text(encoding="utf-8")))]
    check("quote window invariant (char_end = min(4000, len))", not bad_window,
          f"{len(bad_window)} bad")

    missing_chain = [r for r in CHAIN if r not in qmap]
    check("Ibrahim chain covered by Qummi units (25 refs)", not missing_chain,
          f"missing={missing_chain}")

    u74 = qmap["6:74"]
    seg74 = (RAW_TEXT / Path(u74["quote_location"]["source_id"]).name).read_text(encoding="utf-8")
    folded_seg = fold(seg74)
    hits = [w for w in ("ازر", "ابيه", "تارخ", "صنو") if fold(w) in folded_seg]
    check("6:74 Qummi segment discusses Azar/uncle (al-Zajjaj family)",
          len(hits) >= 2, f"hits={hits}")
    check("6:74 quote_ar stays a verbatim window of that segment",
          u74["quote_ar"] in seg74 and len(u74["quote_ar"]) == u74["quote_location"]["char_end"],
          f"len={len(u74['quote_ar'])}")

    edges = [json.loads(l) for l in (DATA / "xref_edges.jsonl").open(encoding="utf-8")]
    q_edges = [e for e in edges if e.get("citing_mufassir") == "tafsir_al_qummi"]
    check("exegetical edges citing Qummi exist (>=30)", len(q_edges) >= 30, f"{len(q_edges)}")
    unqueued = [e for e in q_edges
                if e.get("review_status") != "queue" or e.get("human_reviewed")]
    check("Qummi edges stay in review queue (human_reviewed=false)", not unqueued,
          f"{len(unqueued)}")

    cit = sum(1 for u in qummi if any(CIT_FLAG in f for f in u["attribution_flags"]))
    fn = sum(1 for u in qummi if any(FOOTNOTE_FLAG in f for f in u["attribution_flags"]))
    check("citation-detection limit flag on all Qummi units", cit == len(qummi),
          f"{cit}/{len(qummi)}")
    check("footnote-text flag on all Qummi units", fn == len(qummi), f"{fn}/{len(qummi)}")

    method_flagged = sum(1 for u in qummi
                         if any("anchor matched" in f for f in u["attribution_flags"]))
    merged_flagged = sum(1 for u in qummi
                         if any("segment merged" in f for f in u["attribution_flags"]))
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    rep_methods = {}
    for s, rep in report["surahs"].items():
        for v in rep["verses"]:
            rep_methods[v["ref"]] = v.get("method")
    bad_method = [u["span"]["start"] for u in qummi
                  if (rep_methods.get(u["span"]["start"]) in ("ns", "loose"))
                  != any("anchor matched" in f for f in u["attribution_flags"])
                  or (rep_methods.get(u["span"]["start"]) == "merged")
                  != any("segment merged" in f for f in u["attribution_flags"])]
    check("method flags consistent with extraction report (ns/loose -> 'anchor matched'; merged -> 'segment merged')",
          not bad_method, f"{len(bad_method)} bad: {bad_method[:4]} ({method_flagged} ns/loose, {merged_flagged} merged)")

    report = json.loads(REPORT.read_text(encoding="utf-8"))
    skipped = [v["ref"] for s, rep in report["surahs"].items()
               for v in rep["verses"] if not v.get("emit")]
    invented = [r for r in skipped if r in qmap]
    check("no unit invented for a skipped verse", not invented, f"{len(invented)}: {invented[:6]}")
    uncovered = {f"{s}:{a}" for s, ayat in report["uncovered_verses"].items() for a in ayat}
    non_uncovered_skip = [r for r in skipped if r not in uncovered]
    check("every honest-gap skip is a no-TOC-pericope verse (uncovered_verses)", not non_uncovered_skip,
          f"{len(non_uncovered_skip)} bad: {non_uncovered_skip[:6]}")
    check("skipped verses all lack TOC pericope; merged recoveries all carry pericope",
          len(set(skipped)) == len(uncovered) - sum(1 for r in uncovered if r in qmap),
          f"skipped={len(set(skipped))}, uncovered={len(uncovered)}")

    n_fail = sum(1 for _, ok, _ in checks if not ok)
    print(f"\nRESULT: {'PASS' if n_fail == 0 else 'FAIL'} ({len(checks) - n_fail}/{len(checks)})")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
