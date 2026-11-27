#!/usr/bin/env python3
"""Manifest surgery: dedup the Majma' stub + conform enum values.

- removes the Phase-0 planning stub `tafsir_majma_al_bayan` (superseded by the
  ingested entry `tafsir_majma_albayan`; no data references the stub id);
- license.verified: composite string -> 'legal_analysis' (site-inspection date
  stays recorded in license.summary);
- redistribution.huggingface: 'allowed_with_notice' -> 'allowed_with_attribution'
  (the notice IS the attribution; NOTICE.md 3a carries it);
- summary_counts recomputed for the dedup (total 25->24, use 18->17).
"""
import json
from pathlib import Path

MF = Path(__file__).resolve().parent.parent / "sources" / "manifest.json"
STUB = "tafsir_majma_al_bayan"
REAL = "tafsir_majma_albayan"

m = json.loads(MF.read_text(encoding="utf-8"))
before = [s["id"] for s in m["sources"]]
if STUB in before:
    assert before.count(STUB) == 1, "expected exactly one stub entry"
    m["sources"] = [s for s in m["sources"] if s["id"] != STUB]

real = next(s for s in m["sources"] if s["id"] == REAL)
real["license"]["verified"] = "legal_analysis"
assert "2026-11-27" in real["license"]["summary"], "site-inspection date must stay in license.summary"
MARKER = "Published with the attribution/removal-notice in NOTICE.md 3a"
real["redistribution"]["huggingface"] = "allowed_with_attribution"
if MARKER not in real["redistribution"]["basis"]:
    real["redistribution"]["basis"] = (
        real["redistribution"]["basis"].rstrip()
        + " " + MARKER
        + " (use_with_notice classification per LICENSE_AUDIT addendum)."
    )
real.setdefault("flags", [
    "use_with_notice: host (ar.lib.eshia.ir) grants no explicit license; "
    "permission requested, removal pledged (NOTICE.md 3a)",
    "inline Dar al-Ma'rifa edition footnotes are retained inside flagged "
    "segments (attribution_flags on every unit) and never presented as "
    "Tabrisi's own words",
])

states = {}
for s in m["sources"]:
    states[s["proposed_state"]] = states.get(s["proposed_state"], 0) + 1
sc = m["summary_counts"]
sc["total_sources"] = len(m["sources"])
sc["proposed_use"] = states.get("use", 0)
sc["proposed_use_with_notice"] = states.get("use_with_notice", 0)
sc["exclude_until_resolved"] = states.get("exclude_until_resolved", 0)
sc["exclude_entirely"] = states.get("exclude_entirely", 0)

MF.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("sources now:", len(m["sources"]))
print("states:", states)
print("summary_counts:", {k: sc[k] for k in sc if k != "note"})
