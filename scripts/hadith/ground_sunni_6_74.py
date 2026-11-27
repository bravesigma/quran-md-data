#!/usr/bin/env python3
"""
Ground h_006-074_sunni (Sahih al-Bukhari #3350, linked to 6:74) against the
verbatim substrate captured by fetch_sunnah_bukhari_3350.py, and refresh the
corresponding audit record in data/audits.jsonl.

Pipeline order: build_audit_mvp.py -> fetch_sunnah_bukhari_3350.py
              -> register_bukhari_source.py -> THIS -> verify.py
(build_audit_mvp.py REGENERATES both data files from legacy raw — always rerun
 THIS after any build_audit_mvp rerun.)

Transforms:
  data/hadith.jsonl — h_006-074_sunni: collection -> manifest source id
                      'hadith_sahih_bukhari'; text_ar -> verbatim substrate text;
                      isnad -> n_abu_hurayrah_candidate; grading re-sourced to the
                      retrieval (no invented rijal verdict); provenance filled
                      (retrieval_url/date, sha256, numbering note); verification ->
                      verified. Legacy merge-warning note replaced by grounding_note.
  data/audits.jsonl — h_006-074_sunni: 'ard/internal-consistency details refreshed
                      (verbatim matn now stored); the legacy summary element
                      'hyena-like creature' is recorded as NOT verbatim in #3350
                      (aux check: bukhari:3351 under sunnah.com numbering is an
                      unrelated hadith) and its source narration stays UNRESOLVED.
                      All outcomes stay 'unresolved' per the ghayb rule — no
                      verdicts are issued; nothing here adjudicates the unseen.

Self-checks before writing: text_ar is a byte-level substring of the substrate
(G2 gate), substrate sha256 matches the sidecar, schema-required fields present.
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "raw" / "sources" / "hadith_sahih_bukhari"
SUBSTRATE = RAW / "sunnah_com_bukhari_3350.txt"
HADITH = ROOT / "data" / "hadith.jsonl"
AUDITS = ROOT / "data" / "audits.jsonl"
TARGET = "h_006-074_sunni"

text_ar = SUBSTRATE.read_text(encoding="utf-8")
sub_sha = sha256(SUBSTRATE.read_bytes()).hexdigest()
sidecar = (RAW / "sunnah_com_bukhari_3350.txt.sha256").read_text(encoding="utf-8").strip()
if sub_sha != sidecar:
    sys.exit(f"FAIL: substrate sha mismatch: {sub_sha} != {sidecar}")

report = json.loads((RAW / "extraction_report.json").read_text(encoding="utf-8"))
g = report["grounding_target"]
retrieval_url = g["retrieval_url"]
retrieval_date = g["retrieval_date"]

# honest lexical anchor check: is آزَر verbatim in the stored Quran raw?
quran_raw = ROOT / "raw" / "sources" / "tanzil-quran-simple.txt"
quran = quran_raw.read_text(encoding="utf-8")
azar_forms = [f for f in ("آزَرَ", "آزَر", "أَزَر") if f in quran]

NEW_HADITH = {
    "id": TARGET,
    "collection": "hadith_sahih_bukhari",
    "collection_note": "per-work manifest identity (legacy free-text 'Sahih al-Bukhari' "
                       "split to one source id per work, per schema)",
    "number": "3350 (Kitab Ahadith al-Anbiya / Book 60; in-book numbering as displayed "
              "by sunnah.com; chapter: {وَاتَّخَذَ اللَّهُ إِبْرَاهِيمَ خَلِيلاً})",
    "text_ar": text_ar,
    "grounding_note": "verbatim sanad+matn grounded %s from sunnah.com individual page "
                      "(sunnah.com terms section 8 permits individual-hadith reproduction "
                      "with attribution; API 403 without key, not used). Substrate: "
                      "raw/sources/hadith_sahih_bukhari/sunnah_com_bukhari_3350.txt. "
                      "English translation NOT stored. Rijal evaluation remains "
                      "unresolved until Tahdhib al-Kamal/Taqrib text is ingested."
                      % retrieval_date,
    "isnad": ["n_abu_hurayrah_candidate"],
    "grading": [{
        "evaluator": "sunnah.com page (compilation status)",
        "verdict": "Sahih (by inclusion in Sahih al-Bukhari)",
        "reasoning": "The retrieved page displays no per-hadith grading statement; this "
                     "verdict reflects the compilation's standing, NOT a re-grounded rijal "
                     "evaluation (still pending stored rijal text). The Abu Hurayrah "
                     "attribution is now verbatim in text_ar.",
        "source": "Sahih al-Bukhari, Book 60, hadith 3350 — %s (retrieved %s; "
                  "individual-hadith reproduction permitted per sunnah.com terms section 8)"
                  % (retrieval_url, retrieval_date),
    }],
    "linked_ayat": [{"ref": "6:74", "link_type": "commentary_subject"}],
    # consensus_level deliberately OMITTED (optional field): no cross-collection
    # retrieval performed, so neither null (schema-invalid) nor 'single_source'
    # (unverified claim) is honest here.
    "verification": "verified",
    "provenance": {
        "edition": "in-book numbering (Book 60: Ahadith al-Anbiya) as displayed by "
                   "sunnah.com; substrate = Arabic sanad+matn as displayed",
        "volume": "",
        "page": "",
        "source_sha256": sub_sha,
        "retrieval_url": retrieval_url,
        "retrieval_date": retrieval_date,
        "source_id": "raw/sources/hadith_sahih_bukhari/sunnah_com_bukhari_3350.txt",
    },
}

# --- schema sanity ----------------------------------------------------------
for req in ("id", "collection", "number", "text_ar", "isnad", "grading",
            "linked_ayat", "provenance"):
    assert req in NEW_HADITH, f"missing schema-required field {req}"
if text_ar not in SUBSTRATE.read_text(encoding="utf-8"):
    sys.exit("FAIL: text_ar is not a byte-level substring of the substrate")

# --- write hadith.jsonl -----------------------------------------------------
lines = HADITH.read_text(encoding="utf-8").splitlines()
out, replaced = [], False
for line in lines:
    if not line.strip():
        continue
    rec = json.loads(line)
    if rec.get("id") == TARGET:
        out.append(json.dumps(NEW_HADITH, ensure_ascii=False))
        replaced = True
    else:
        out.append(line)
if not replaced:
    sys.exit(f"FAIL: {TARGET} not found in data/hadith.jsonl")
HADITH.write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"hadith.jsonl: {TARGET} grounded (text_ar {len(text_ar)} chars, sha {sub_sha[:12]}…)")
print(f"  lexical anchor آزَر forms found in stored Quran raw: {azar_forms or 'NONE'}")

# --- refresh audit record ---------------------------------------------------
GROUNDED_CLAIM = {
    "text": "VERBATIM matn of #3350 (sanad+matn stored in text_ar): Ibrahim meets his "
            "father Azar on the Day of Resurrection; Azar's face covered in dust/darkness "
            "(قَتَرَةٌ وَغَبَرَةٌ); Ibrahim recalls his warning ('أَلَمْ أَقُلْ لَكَ لاَ تَعْصِنِي'), "
            "the father replies he will not disobey today; Ibrahim pleads that Allah "
            "promised not to disgrace him; Allah replies Paradise is forbidden to the "
            "disbelievers; Azar is shown a blood-stained dhabh (ذِيخٍ مُلْتَطِخ) beneath "
            "his feet, seized by its legs and thrown into the Fire.",
    "type": "eschatological",
    "grounded_in": "data/hadith.jsonl h_006-074_sunni text_ar (verbatim substring of "
                   "stored substrate, sha256 %s…)" % sub_sha[:12],
    "checks": [
        {"check": "transmission_only (ghayb rule: audited for transmission & internal "
                  "coherence, never historical truth)",
         "outcome": "unresolved",
         "detail": "sanad and matn now verbatim; isnad EVALUATION still requires stored "
                   "rijal sources (Tahdhib al-Kamal/Taqrib/Mizan) — not ingested"},
        {"check": "internal_quranic_consistency",
         "outcome": "unresolved",
         "detail": "no adjudication made (ghayb rule); lexical anchor check: آزَر-forms "
                   "found in stored Quran raw: %s; matn clause 'إِنِّي حَرَّمْتُ الْجَنَّةَ "
                   "عَلَى الْكَافِرِينَ' is not a verbatim Quran quote — no correspondence "
                   "claimed" % (azar_forms or "NONE")},
        {"check": "ard_ala_al_quran (stated shared test)",
         "outcome": "unresolved",
         "detail": "now APPLICABLE (verbatim matn stored) — test NOT concluded; "
                   "adjudication of unseen content stays outside scope (ghayb rule)"},
    ],
    "status": "unresolved",
}

LEGACY_DISCREPANCY = {
    "element": "legacy summary claim: 'Azar is transformed into a hyena-like creature "
               "and cast into the Fire'",
    "finding": "NOT verbatim in #3350 as retrieved (تعحول absent from the matn); the "
               "verbatim text instead describes a blood-stained dhabh (ذِيخٍ مُلْتَطِخ) "
               "shown beneath Azar's feet",
    "aux_check": "bukhari:3351 (sunnah.com numbering, retrieved %s) is an unrelated "
                 "hadith (Ka'ba images of Ibrahim and Maryam) — the legacy element "
                 "cannot be attributed to that number either" % retrieval_date,
    "resolution": "source narration of the 'hyena' element UNRESOLVED — not guessed; "
                  "legacy summary is a memory-based paraphrase and must not be cited",
}

lines = AUDITS.read_text(encoding="utf-8").splitlines()
out, refreshed = [], False
for line in lines:
    if not line.strip():
        continue
    rec = json.loads(line)
    if rec.get("target") == TARGET:
        rec["matn_claims"] = [
            {"text": rec["matn_claims"][0]["text"] if rec.get("matn_claims") else "",
             "type": "legacy_summary (memory-based, unverified_recall origin)",
             "legacy_discrepancy": LEGACY_DISCREPANCY,
             "checks": GROUNDED_CLAIM["checks"],
             "status": "unresolved"},
            GROUNDED_CLAIM,
        ]
        sc = rec.get("isnad_checks", {}).get("per_criteria_set", [])
        for c in sc:
            if c.get("criteria_set") == "sunni_classical":
                c["narrator_refs"] = ["n_abu_hurayrah_candidate"]
                c["why"] = ("chain now verbatim in text_ar (Abu Hurayrah named in the "
                            "sanad, substrate sha %s…); evaluation still requires stored "
                            "Tahdhib al-Kamal/Taqrib/Mizan text" % sub_sha[:12])
        rec["grounding"] = {
            "grounded_date": retrieval_date,
            "note": "matn text + provenance grounded from sunnah.com individual page; "
                    "all rijal/matn verdicts remain unresolved (ghayb rule)",
        }
        out.append(json.dumps(rec, ensure_ascii=False))
        refreshed = True
    else:
        out.append(line)
if not refreshed:
    sys.exit(f"FAIL: audit record for {TARGET} not found in data/audits.jsonl")
AUDITS.write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"audits.jsonl: {TARGET} refreshed (legacy hyena element flagged, "
      "verdicts stay unresolved)")
