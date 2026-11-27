#!/usr/bin/env python3
"""
Ground the Imami hadith records for 6:74 from stored substrates.

SPLIT + GROUND (schema: one manifest source id per collection identity):
  h_006-074_imami            -> collection 'hadith_al_kafi' (hadith 558, v8
                                pp 366-367 al-Islamiyyah ed.): Azar = Ibrahim's
                                father + Nimrud astrologer birth narrative,
                                verbatim from raw/sources/hadith_al_kafi/
                                kafi_v8_p366-367.txt (fetched by
                                fetch_kafi_v8_azar.py). The legacy merged
                                'Al-Kafi / Bihar al-Anwar' field is resolved:
                                Bihar al-Anwar is NOT grounded and gets NO record
                                (noted in collection_note).
  h_006-074_imami_qummi_carry (NEW) -> collection 'tafsir_al_qummi': the
                                Prophet's "لَمْ نَزَلْ نَنْتَقِلُ مِنْ أَصْلَابِ
                                الطَّاهِرِينَ إِلَى أَرْحَامِ الطَّاهِرَاتِ"
                                hadith AS CARRIED in Tafsir al-Qummi's 6:74
                                pericope — verbatim from the ALREADY-STORED
                                substrate raw/sources/tafsir_al_qummi/text/
                                6-074.txt (sha-pinned, unchanged). Carrier-work
                                grounding, no isnad in the substrate (honest).

Honesty finding wired into data/audits.jsonl:
  - legacy summary "Azar was Ibrahim's uncle" is NOT verbatim in the grounded
    Al-Kafi hadith ("أَنَّ آزَرَ أَبَا إِبْرَاهِيمَ ع" = father); the uncle
    wording exists in OTHER Imami transmissions (Qisas al-Anbiya' al-Rawandi
    via Abu Basir, per secondary sources — not stored). Divergence UNRESOLVED,
    not adjudicated. The Ghaffari edition's footnote [8] (editorial, not
    hadith) remarks the hadith explicitly states the father was Azar.
  - all rijal/ghayb verdicts stay unresolved.

Pipeline order: build_audit_mvp.py -> fetch_kafi_v8_azar.py
              -> register_kafi_eshia.py -> THIS -> verify.py
"""
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "schema" / "hadith.schema.json"
HADITH = ROOT / "data" / "hadith.jsonl"
AUDITS = ROOT / "data" / "audits.jsonl"
UNITS = ROOT / "data" / "commentary_units.jsonl"

KAFI_SUB = ROOT / "raw" / "sources" / "hadith_al_kafi" / "kafi_v8_p366-367.txt"
QUMMI_SUB = ROOT / "raw" / "sources" / "tafsir_al_qummi" / "text" / "6-074.txt"
KAFI_REPORT = ROOT / "raw" / "sources" / "hadith_al_kafi" / "extraction_report.json"

TASH = re.compile(r"[\u064B-\u065F\u0670\u0640]")


def mfold(s: str) -> str:
    s = TASH.sub("", s)
    for a in ("أ", "إ", "آ", "ٱ", "ا"):
        s = s.replace(a, "ا")
    return s


def build_fold_map(text: str):
    """folded char list + original index for each kept char."""
    fc, fi = [], []
    for i, ch in enumerate(text):
        if ch not in " \u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670":
            fc.append(ch)
            fi.append(i)
    return fc, fi


def raw_slice(text: str, needle: str, start_hint: int = 0):
    """find folded needle at/after start_hint (folded coords); return raw span."""
    fc, fi = build_fold_map(text)
    folded = "".join(fc)
    h = mfold(needle)
    pos = folded.find(h, start_hint)
    if pos < 0:
        return None
    a = fi[pos]
    b = fi[pos + len(h) - 1] + 1
    return a, b


def verify_slice(needle_folded: str, text: str, span) -> str:
    a, b = span
    return text[a:b]


# --- 1. Al-Kafi hadith 558 ----------------------------------------------------
kafi_text = KAFI_SUB.read_text(encoding="utf-8")
kafi_sha = sha256(KAFI_SUB.read_bytes()).hexdigest()
sidecar = (KAFI_SUB.parent / (KAFI_SUB.name + ".sha256")).read_text().strip()
if kafi_sha != sidecar:
    sys.exit(f"FAIL: substrate sha mismatch {kafi_sha} != {sidecar}")
krep = json.loads(KAFI_REPORT.read_text(encoding="utf-8"))

start = kafi_text.find("558 - ")
end_marker = "أَسْتَأْمِرَ أَبَاكَ"
end = kafi_text.find(end_marker)
if start < 0 or end < 0 or end <= start:
    sys.exit("FAIL: Al-Kafi slice markers not found (extraction drift)")
text_ar_kafi = kafi_text[start:end + len(end_marker)]
if text_ar_kafi not in kafi_text:
    sys.exit("FAIL: text_ar_kafi not a byte-level substring of substrate")
if "علي بن ابراهيم" not in mfold(text_ar_kafi) or \
        "استامر اباك" not in mfold(text_ar_kafi):
    sys.exit("FAIL: Al-Kafi slice content sanity check failed")

# --- 2. Qummi carried hadith ---------------------------------------------------
qummi_text = QUMMI_SUB.read_text(encoding="utf-8")
qummi_sha = sha256(QUMMI_SUB.read_bytes()).hexdigest()
_fc, _fi = build_fold_map(qummi_text)
_folded = "".join(_fc)
pos = _folded.find(mfold("وقالرسولاللهصلى"))
pos_e = _folded.find(mfold("الطاهرات"), pos)
if pos < 0 or pos_e < 0:
    sys.exit("FAIL: carried hadith markers not found in Qummi substrate")
a = _fi[pos]
b = _fi[pos_e + len(mfold("الطاهرات")) - 1] + 1
if b < len(qummi_text) and qummi_text[b] == "،":
    b += 1
text_ar_qummi = qummi_text[a:b]
if text_ar_qummi not in qummi_text:
    sys.exit("FAIL: text_ar_qummi not a byte-level substring of stored substrate")

units = [json.loads(l) for l in UNITS.open(encoding="utf-8")]
qunit = next(u for u in units if u.get("id") == "cu_tafsir_al_qummi_6_74")
qp = qunit.get("provenance", {})
retrieval_date_qummi = qp.get("retrieval_date", "2026-11-27")

# --- 3. records ----------------------------------------------------------------
LEGACY_GRADING = {
    "evaluator": "legacy_record (imami)",
    "verdict": "Muwaththaq / Hasan (corroborated by multiple chains)",
    "reasoning": "LEGACY CLAIM (memory-based, unverified_recall origin) — kept for "
                 "traceability only; NOT re-grounded. Re-grounding requires stored "
                 "rijal sources (Mir'at al-Uqul / Mu'jam Rijal al-Hadith / Najashi / "
                 "Tusi) — none ingested yet.",
    "source": "legacy raw enrichment (unverified_recall)",
}

KAFI_ISNAD = [
    "ali_ibn_ibrahim_al_qummi (unresolved candidate — carrier: book compiler chain)",
    "ibrahim_ibn_ali_al_qummi (unresolved candidate — father of the compiler)",
    "ibn_abi_umayr (unresolved candidate)",
    "hisham_ibn_salim (unresolved candidate)",
    "abi_ayyub_al_khazzaz (unresolved candidate)",
    "abu_basir (unresolved candidate)",
    "imam_jafar_al_sadiq (matn authority, per chain in text_ar)",
]

REC_KAFI = {
    "id": "h_006-074_imami",
    "collection": "hadith_al_kafi",
    "collection_note": "per-work identity: legacy free-text 'Al-Kafi / Bihar al-Anwar' "
                       "SPLIT — this record grounds the Al-Kafi side only; the Bihar "
                       "al-Anwar reference is NOT grounded (no verbatim text stored) "
                       "and gets no record",
    "number": "558 (al-Rawda, vol 8, pp 366-367, al-Islamiyyah ed. Ghaffari/Akhundi; "
              "hadith continues beyond the grounded window at p368)",
    "text_ar": text_ar_kafi,
    "grounding_note": "verbatim sanad+matn window grounded 2026-11-27 from eshia book "
                      "11005 (use_with_notice host precedent 86854/12015; 2 individual "
                      "pages, no bulk, AI widgets not used). Substrate: "
                      "raw/sources/hadith_al_kafi/kafi_v8_p366-367.txt (main text of "
                      "pp 366-367, footnote apparatus excluded, single-space page "
                      "join). Inline edition footnote markers [1]/[2] inside the "
                      "window are retained verbatim (flagged). The hadith continues "
                      "after the window (p368: idol-making brothers episode; star/"
                      "moon/sun sequence pp 368-369).",
    "isnad": KAFI_ISNAD,
    "grading": [LEGACY_GRADING],
    "linked_ayat": [{"ref": "6:74", "link_type": "commentary_subject"}],
    "verification": "verified",
    "provenance": {
        "edition": "al-Islamiyyah edition (Ghaffari/Akhundi) as served by "
                   "ar.lib.eshia.ir book 11005; hadith 558; inline footnote markers "
                   "retained, apparatus excluded",
        "volume": "8",
        "page": "366-367",
        "source_sha256": kafi_sha,
        "retrieval_url": "https://ar.lib.eshia.ir/11005/8/366, "
                         "https://ar.lib.eshia.ir/11005/8/367",
        "retrieval_date": "2026-11-27",
        "source_id": "raw/sources/hadith_al_kafi/kafi_v8_p366-367.txt",
    },
}

REC_QUMMI = {
    "id": "h_006-074_imami_qummi_carry",
    "collection": "tafsir_al_qummi",
    "collection_note": "carrier-work grounding: the hadith as quoted inside Tafsir "
                       "al-Qummi's 6:74 pericope (not a Kutub Arba'a book record); "
                       "no isnad in the carrier substrate",
    "number": "6:74 pericope (Najaf ed. vol 1, pp 205-211 as served; Prophet's "
              "statement quoted within the tafsir)",
    "text_ar": text_ar_qummi,
    "grounding_note": "verbatim sentence grounded from the ALREADY-STORED sha-pinned "
                      "substrate of the ingested Qummi 6:74 unit (cu_tafsir_al_qummi_"
                      "6_74) — no new retrieval. The slice carries no edition footnote "
                      "markers. Attribution inside the carrier: 'قال رسول الله ص' — no "
                      "chain recorded in the substrate, so isnad stays empty; the same "
                      "pericope contains a segment naming al-Zajjaj (d. 311 AH, "
                      "post-dating al-Qummi d. 307/329) which is flagged at the unit "
                      "level as possibly editorial — NOT part of this slice.",
    "isnad": [],
    "grading": [LEGACY_GRADING],
    "linked_ayat": [{"ref": "6:74", "link_type": "commentary_subject"}],
    "verification": "verified",
    "provenance": {
        "edition": "Najaf: Maktabat al-Huda 1387/1967 (ed. Sayyid Tayyib al-Musawi "
                   "al-Jaza'iri) as served by ar.lib.eshia.ir book 12015",
        "volume": "1",
        "page": "1:205-1:211 (pericope as served)",
        "source_sha256": qummi_sha,
        "retrieval_url": "https://ar.lib.eshia.ir/12015/1/205",
        "retrieval_date": retrieval_date_qummi,
        "source_id": "raw/sources/tafsir_al_qummi/text/6-074.txt",
    },
}

schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
for name, rec in (("kafi", REC_KAFI), ("qummi_carry", REC_QUMMI)):
    try:
        jsonschema.validate(rec, schema)
    except jsonschema.ValidationError as e:
        sys.exit(f"FAIL: {name} record schema-invalid: {e.message[:120]}")

# --- 4. write hadith.jsonl -------------------------------------------------------
lines = [l for l in HADITH.read_text(encoding="utf-8").splitlines() if l.strip()]
out, replaced, added = [], False, False
for line in lines:
    rec = json.loads(line)
    if rec.get("id") == "h_006-074_imami":
        out.append(json.dumps(REC_KAFI, ensure_ascii=False))
        replaced = True
    elif rec.get("id") == "h_006-074_imami_qummi_carry":
        out.append(json.dumps(REC_QUMMI, ensure_ascii=False))
        added = True
    else:
        out.append(line)
if not replaced:
    sys.exit("FAIL: h_006-074_imami not found in data/hadith.jsonl")
if not added:
    out.append(json.dumps(REC_QUMMI, ensure_ascii=False))
HADITH.write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"hadith.jsonl: h_006-074_imami grounded from Al-Kafi 558 "
      f"(text_ar {len(text_ar_kafi)} chars, sha {kafi_sha[:12]}…)")
print(f"hadith.jsonl: h_006-074_imami_qummi_carry grounded from stored Qummi "
      f"substrate (text_ar {len(text_ar_qummi)} chars, sha {qummi_sha[:12]}…)")

# --- 5. audits -------------------------------------------------------------------
KAFI_CLAIM_GROUNDED = {
    "text": "VERBATIM window of hadith 558 (chain in text_ar: Ali ibn Ibrahim al-Qummi "
            "<- his father <- Ibn Abi Umayr <- Hisham ibn Salim <- Abu Ayyub al-Khazzaz "
            "<- Abu Basir <- Imam al-Sadiq): 'أَنَّ آزَرَ أَبَا إِبْرَاهِيمَ ع كَانَ "
            "مُنَجِّماً لِنُمْرُودَ' — Azar WAS Ibrahim's father and Nimrud's "
            "astrologer; Nimrud's dream of the destroying newborn; women segregated; "
            "Azar's wife conceived (pregnancy hidden from the astrologers); the cave; "
            "the thumb-milk; the mother's visits.",
    "type": "eschatological/doctrinal (6:74-adjacent birth narrative)",
    "grounded_in": "data/hadith.jsonl h_006-074_imami text_ar (verbatim substring of "
                   "stored substrate, sha256 %s…)" % kafi_sha[:12],
    "checks": [
        {"check": "transmission_only (ghayb rule: audited for transmission & internal "
                  "coherence, never historical truth)",
         "outcome": "unresolved",
         "detail": "full chain now verbatim in text_ar (6 named transmitters); "
                   "EVALUATION still requires stored rijal sources (Tahdhib al-Kamal/"
                   "Taqrib/Mu'jam Rijal al-Hadith/Najashi/Tusi) — none ingested"},
        {"check": "internal_quranic_consistency",
         "outcome": "unresolved",
         "detail": "no adjudication (ghayb rule); the grounded window covers 6:74-"
                   "adjacent birth material; the matn's star/moon/sun sequence (6:75-"
                   "76 material) lies AFTER the window (pp 368-369, stored raw only)"},
        {"check": "ard_ala_al_quran (stated shared test)",
         "outcome": "unresolved",
         "detail": "now APPLICABLE (verbatim matn stored) — test NOT concluded"},
    ],
    "status": "unresolved",
}

KAFI_DISCREPANCY = {
    "element": "legacy summary claim: 'Narrations from Imam al-Sadiq affirming that "
               "the direct biological ancestors of Prophet Muhammad and Prophet "
               "Ibrahim were pure monotheists, and Azar was Ibrahim's uncle'",
    "finding": "the 'uncle' element is NOT verbatim in the grounded Al-Kafi hadith — "
               "hadith 558 states 'أَنَّ آزَرَ أَبَا إِبْرَاهِيمَ ع' (Azar was his "
               "FATHER). The uncle wording belongs to OTHER Imami transmissions "
               "(e.g. Qisas al-Anbiya' al-Rawandi via Abu Basir, per secondary "
               "sources — not stored); Al-Kafi's and Rawandi's transmissions share the "
               "astrologer-birth narrative but DIVERGE on the kinship term.",
    "edition_note": "the Ghaffari edition's footnote [8] (editorial apparatus, NOT "
                    "hadith) remarks: 'هذا الخبر صريح في كون والده عليه السلام آزر "
                    "فلعله ورد تقية' — recorded as an editorial observation only.",
    "resolution": "transmission divergence UNRESOLVED — not adjudicated; both positions "
                  "exist in the Imami corpus. The 'pure ancestors' half of the legacy "
                  "claim is grounded separately by h_006-074_imami_qummi_carry.",
}

QUMMI_CLAIM = {
    "text": "VERBATIM carried hadith (carrier: Tafsir al-Qummi 6:74 pericope, no chain "
            "in substrate): 'وَ قَالَ رَسُولُ اللَّهِ صَلَّى اللَّهُ عَلَيْهِ وَ آلِهِ "
            "وَ سَلَّمَ: لَمْ نَزَلْ نَنْتَقِلُ مِنْ أَصْلَابِ الطَّاهِرِينَ إِلَى "
            "أَرْحَامِ الطَّاهِرَاتِ' with the pericope's follow-up (إنما المشركون نجس "
            "… فلا يكون أحد أجداد النبي ولو بعيدا نجسا) — the pure-ancestors statement.",
    "type": "eschatological/doctrinal",
    "grounded_in": "data/hadith.jsonl h_006-074_imami_qummi_carry text_ar (verbatim "
                   "substring of stored substrate, sha256 %s…)" % qummi_sha[:12],
    "checks": [
        {"check": "transmission_only (ghayb rule)",
         "outcome": "unresolved",
         "detail": "NO chain in the carrier substrate — evaluation impossible until a "
                   "chained transmission of this statement is stored"},
        {"check": "internal_quranic_consistency",
         "outcome": "unresolved",
         "detail": "no adjudication (ghayb rule); the pericope itself links the "
                   "statement to 2:133's 'إِلهَ آبائِكَ' usage (اب relationship) and "
                   "6:111 — lexical contrast data available in xref_edges"},
        {"check": "ard_ala_al_quran (stated shared test)",
         "outcome": "unresolved",
         "detail": "now APPLICABLE (verbatim text stored) — test NOT concluded"},
    ],
    "status": "unresolved",
}

lines = [l for l in AUDITS.read_text(encoding="utf-8").splitlines() if l.strip()]
out, refreshed, appended = [], False, False
for line in lines:
    rec = json.loads(line)
    if rec.get("target") == "h_006-074_imami":
        legacy_text = ""
        if rec.get("matn_claims"):
            legacy_text = rec["matn_claims"][0].get("text", "")
        rec["matn_claims"] = [
            {"text": legacy_text,
             "type": "legacy_summary (memory-based, unverified_recall origin)",
             "legacy_discrepancy": KAFI_DISCREPANCY,
             "checks": KAFI_CLAIM_GROUNDED["checks"],
             "status": "unresolved"},
            KAFI_CLAIM_GROUNDED,
        ]
        sc = rec.get("isnad_checks", {}).get("per_criteria_set", [])
        for c in sc:
            if c.get("criteria_set") == "imami_classical":
                c["narrator_refs"] = KAFI_ISNAD
                c["why"] = ("chain now verbatim in text_ar (6 transmitters named, "
                            "substrate sha %s…); evaluation still requires stored "
                            "rijal sources" % kafi_sha[:12])
        rec["grounding"] = {
            "grounded_date": "2026-11-27",
            "note": "matn + chain grounded from Al-Kafi 558 (eshia 11005 v8 pp "
                    "366-367); rijal/matn verdicts remain unresolved (ghayb rule)",
        }
        out.append(json.dumps(rec, ensure_ascii=False))
        refreshed = True
    elif rec.get("target") == "h_006-074_imami_qummi_carry":
        rec["matn_claims"] = [QUMMI_CLAIM]
        rec["grounding"] = {"grounded_date": "2026-11-27",
                            "note": "carried hadith grounded from the stored Qummi "
                                    "substrate; verdicts remain unresolved"}
        out.append(json.dumps(rec, ensure_ascii=False))
        appended = True
    else:
        out.append(line)
if not refreshed:
    sys.exit("FAIL: audit record for h_006-074_imami not found")
if not appended:
    out.append(json.dumps({
        "target": "h_006-074_imami_qummi_carry",
        "isnad_checks": {"per_criteria_set": [
            {"criteria_set": "sunni_classical", "result": "unresolved",
             "why": "carrier is an Imami work; Sunni-criteria evaluation not applicable "
                    "until a Sunni-carried transmission is stored",
             "narrator_refs": [], "rijal_sources": []},
            {"criteria_set": "imami_classical", "result": "unresolved",
             "why": "no chain in the carrier substrate; evaluation requires a chained "
                    "transmission (Kutub Arba'a transcription or rijal sources) — none "
                    "stored",
             "narrator_refs": [], "rijal_sources": []}]},
        "matn_claims": [QUMMI_CLAIM],
        "shared_tests_applied": ["'ard 'ala al-Quran (stated shared test)",
                                 "internal_quranic_consistency"],
        "grounding": {"grounded_date": "2026-11-27",
                      "note": "carried hadith grounded from the stored Qummi "
                              "substrate; verdicts remain unresolved"},
    }, ensure_ascii=False))
AUDITS.write_text("\n".join(out) + "\n", encoding="utf-8")
print("audits.jsonl: h_006-074_imami refreshed (uncle-vs-father divergence flagged); "
      "h_006-074_imami_qummi_carry recorded")
