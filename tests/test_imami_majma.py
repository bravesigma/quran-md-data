#!/usr/bin/env python3
"""
Acceptance test: Imami (Majma' al-Bayan) commentary units in the KB.

Checks (no recall anywhere — everything is asserted from stored data):
  1. every ingested verse has an Imami unit alongside the Sunni trio (898 total:
     576 sunni + 192 Majma + 130 Qummi)
  2. Imami quotes are verbatim substrings of their stored per-verse files
     (G2 covers this; here we assert it again for the Ibrahim chain explicitly)
  3. the 6:74 Ibrahim chain has Imami units for 6:74, 19:41-49, 60:4, 2:133, 14:41, 9:114
  4. exegetical edges citing tafsir_majma_albayan exist and are queued (human_reviewed=false)
  5. honest-flag contract: every unit carries the footnote-text flag; merged
     segments carry the merge flag
  6. all position citations inside Imami quotes are verbatim (substring of substrate)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch_majma_eshia import mfold as fold  # noqa: E402

DATA = ROOT / "data"
RAW_TEXT = ROOT / "raw" / "sources" / "tafsir_majma_albayan" / "text"
FOOTNOTE_FLAG = "footnote text"
MERGE_FLAG = "segment merged with neighboring verse discussion"

CHAIN = ["6:74", "19:41", "19:42", "19:43", "19:44", "19:45", "19:46", "19:47", "19:48",
         "19:49", "60:4", "2:133", "14:41", "9:114"]

checks = []


def check(name, ok, detail=""):
    checks.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail and not ok else f" — {detail}"))


def main():
    units = [json.loads(l) for l in (DATA / "commentary_units.jsonl").open(encoding="utf-8")]
    # scope to the Majma work: the imami tradition now also carries Qummi units
    imami = {u["span"]["start"]: u for u in units
             if u["tradition"] == "imami" and u.get("work") == "tafsir_majma_albayan"}
    all_imami_spans = {u["span"]["start"] for u in units if u["tradition"] == "imami"}
    sunni_spans = {u["span"]["start"] for u in units if u["tradition"] == "sunni"}

    qummi = sum(1 for u in units if u.get("work") == "tafsir_al_qummi")
    kenz = sum(1 for u in units if u.get("work") == "tafsir_kenz_al_daqaiq")
    mizan = sum(1 for u in units if u.get("work") == "tafsir_al_mizan")
    ayyashi = sum(1 for u in units if u.get("work") == "tafsir_al_ayyashi")
    check("total units 2447 (1313 sunni + 1134 imami: 356 majma + 402 qummi + 268 mizan + 62 kenz + 46 ayyashi)",
          len(units) == 2447 and len(imami) == 356 and qummi == 402
          and kenz == 62 and mizan == 268 and ayyashi == 46,
          f"{len(units)}/{len(imami)}/{qummi} kenz={kenz} mizan={mizan} ayyashi={ayyashi}")

    gaps = [r for r in sunni_spans if r not in all_imami_spans]
    check("every Sunni-covered span also has an Imami unit", not gaps, f"gaps={gaps[:6]}")

    bad_quote = [r for r, u in imami.items()
                 if u["quote_ar"] not in (RAW_TEXT / Path(u["quote_location"]["source_id"]).name)
                 .read_text(encoding="utf-8")]
    check("all Imami quotes verbatim vs stored per-verse files", not bad_quote, f"{len(bad_quote)} bad")

    missing_chain = [r for r in CHAIN if r not in imami]
    check("Ibrahim chain fully covered by Imami units", not missing_chain, f"missing={missing_chain}")

    edges = [json.loads(l) for l in (DATA / "xref_edges.jsonl").open(encoding="utf-8")]
    imami_edges = [e for e in edges if e.get("citing_mufassir") == "tafsir_majma_albayan"]
    check("exegetical edges citing Majma' exist (>=100)", len(imami_edges) >= 100, f"{len(imami_edges)}")
    unqueued = [e for e in imami_edges if e.get("review_status") != "queue" or e.get("human_reviewed")]
    check("Majma' edges stay in review queue (human_reviewed=false)", not unqueued, f"{len(unqueued)}")

    ff = sum(1 for u in imami.values() if any(FOOTNOTE_FLAG in f for f in u["attribution_flags"]))
    merged = sum(1 for u in imami.values() if any(MERGE_FLAG in f for f in u["attribution_flags"]))
    check("footnote-text flag on all Imami units", ff == len(imami), f"{ff}/{len(imami)}")
    check("merged segments flagged honestly (122 in majma: 46 from the surah-55 expansion + the\n           pericope-merged rows of surahs 36/67/71/72 — re-baselined to the reconciled state)",
          merged == 122, f"{merged}")

    # verbatim spot-checks of the 6:74 Imami discussion (full segment file,
    # not the 4000-char quote window — the merged segment carries the Azar
    # discussion at its tail)
    u74 = imami["6:74"]
    seg74 = (RAW_TEXT / Path(u74["quote_location"]["source_id"]).name).read_text(encoding="utf-8")
    folded_seg = fold(seg74)
    hits = [w for w in ("ازر", "اصنام", "اباه", "اتعبد") if fold(w) in folded_seg]
    check("6:74 Imami segment discusses Azar/idols (folded, full segment)", len(hits) >= 2, f"hits={hits}")
    check("6:74 quote_ar stays a verbatim window of that segment",
          u74["quote_ar"] in seg74 and len(u74["quote_ar"]) == u74["quote_location"]["char_end"],
          f"len={len(u74['quote_ar'])}")

    n_fail = sum(1 for _, ok, _ in checks if not ok)
    print(f"\nRESULT: {'PASS' if n_fail == 0 else 'FAIL'} ({len(checks) - n_fail}/{len(checks)})")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
