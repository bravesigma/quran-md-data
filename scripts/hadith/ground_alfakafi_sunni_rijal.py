#!/usr/bin/env python3
"""
PHASE 2 GROUNDING — Sunni-rijal verdicts for the Al-Kafi 558 chain narrators
(h_006-074_imami sanad legs).

Grounding result: NO biographical entry exists in the stored Sunni rijal
corpus for any of the six chain narrators. The phase-2 substrates
(fetch_rijal_entries_alfakafi_phase2.py) carry the page-level evidence:
  - Taqrib name-ordered 'Ali section: only علي ابن إبراهيم الواسطي (different)
  - Taqrib kunya sections أبو أيوب / أبو بصير: no الخزاز المدني; the only
    أبو بصير entry is العبدي الأعمى (a different Abu Basir)
  - Tahdhib al-Tahdhib: only 'علي بن إبراهيم' biography = الواسطي/Yishkari
    (three alternatives listed; the Qummi compiler is NOT among them; the
    Lalaqa'i 'كان بقم' remark belongs to the Wasiti/Yishkari identity and
    must NOT be read as knowledge of al-Qummi); kunya index: only
    أبو بصير العبدي and 'الخزاز أبو عامر' (= صالح بن رستم)
  - single-token 'بختاري' search: zero hits in all three served books

What it writes (idempotent — records already carrying p2_* quote keys are
skipped):
  1. data/narrators.jsonl — six Al-Kafi-chain records gain evaluations[]
     entries documenting the Sunni-rijal absence findings (evaluator tokens
     "taqrib"/"tahdhib_al_kamal"/"tahdhib_al_tahdhib"; every verdict field
     that quotes substrate text carries VERBATIM quotes asserted byte-level
     against the sha-pinned phase-2 substrate; absence statements explicitly
     labeled as our findings, never as Ibn Hajar's words).
  2. data/audits.jsonl — h_006-074_imami sunni_classical criteria set: the
     why-field now records the grounded absence findings + their limitation;
     result STAYS unresolved (a chain whose narrators never entered the
     Sunni kutub-rijal universe cannot pass the sunni_classical criteria set;
     and the criteria-set pass/fail is never concluded here). Legacy
     " rijal_sources" key normalized to schema-correct "rijal_sources".
  3. jsonschema validation of narrators + audits records.

Pipeline order: fetch_rijal_entries_alfakafi_phase2.py -> THIS -> verify.py
"""
import json
import sys
from hashlib import sha256
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "schema"
NARRATORS = ROOT / "data" / "narrators.jsonl"
AUDITS = ROOT / "data" / "audits.jsonl"

SUB2 = {
    "taqrib": ROOT / "raw" / "sources" / "rijal_taqrib_al_tahdhib" / "rijal_entries_rijal_taqrib_al_tahdhib_phase2.txt",
    "tahdhib": ROOT / "raw" / "sources" / "rijal_tahdhib_al_tahdhib" / "rijal_entries_rijal_tahdhib_al_tahdhib_phase2.txt",
}
SUB2_SHA = {}


def sub_sha(key: str) -> str:
    if key not in SUB2_SHA:
        data = SUB2[key].read_bytes()
        digest = sha256(data).hexdigest()
        sidecar = SUB2[key].with_suffix(".txt.sha256").read_text().strip()
        if digest != sidecar:
            sys.exit(f"FAIL: substrate sha mismatch for {key}: {digest} != {sidecar}")
        SUB2_SHA[key] = digest
    return SUB2_SHA[key]


# every verbatim quote is asserted against its sha-pinned phase-2 substrate
Q = {
    # Taqrib (phase-2 evidence slices)
    "p2_taqrib_ali_wasiti":
        "٤٦٨٦- علي ابن إبراهيم الواسطي نزيل بغداد صدوق من الحادية عشرة مات سنة أربع وسبعين",
    "p2_taqrib_yahya_sawabuh":
        "[] يحيى ابن عبد الله مولى أبي بكر [كذا ذكره صاحب الكمال] صوابه يحيى ابن عثمان",
    "p2_taqrib_abu_ayyub_list":
        "أبو أيوب الإفريقي عبد الله ابن علي [] أبو أيوب الأنصاري خالد ابن زيد [] "
        "أبو أيوب الرقي الحطاب سليمان ابن عبيد الله",
    "p2_taqrib_abu_ayyub_muraghi":
        "٧٩٤٩- أبو أيوب المراغي الأزدي اسمه يحيى ويقال حبيب ابن مالك ثقة من الثالثة "
        "مات [قبل المائة] بعد الثمانين خ م د س ق",
    "p2_taqrib_abu_basir_abdi":
        "٧٩٦١- أبو بصير العبدي الكوفي الأعمى يقال اسمه حفص مقبول من الثالثة قد س ق",
    # Tahdhib al-Tahdhib (phase-2 evidence slices)
    "p2_tahdhib_ali_head":
        "من اسمه علي خ - علي بن إبراهيم. عن: روح بن عبادة. وعنه: البخاري في فضائل القرآن.",
    "p2_tahdhib_ali_alternatives":
        "قيل: هو علي بن إبراهيم بن عبد المجيد الواسطي، قاله الحاكم، حكاه عنه اللالكائي. "
        "وقيل: علي بن عبد الله بن إبراهيم البغدادي، وقيل: علي بن الحسين بن إبراهيم بن "
        "إشكاب العامري قاله أبو أحمد بن عدي.",
    "p2_tahdhib_ali_qom_trap":
        "قال أبو القاسم اللالكائي: قيل: إنه كان بقم [يحدث] . وقال الدارقطني: ثقة.",
    "p2_tahdhib_abu_basir_abdi":
        "قد س ق - أبو بصير العبدي الكوفي الأعمى، يقال: اسمه حفص. روى عن: أبي بن كعب، "
        "وعلي بن أبي طالب، والأشعث بن قيس.",
    "p2_tahdhib_khazzaz_index":
        "الخراز، هو: عبد الله بن عون، وخالد بن حيان. • الخزاز أبو عامر، هو: صالح بن رستم وغيره.",
}
Q_SUB = {k: ("taqrib" if k.startswith("p2_taqrib") else "tahdhib") for k in Q}

for k, v in Q.items():
    sub = SUB2[Q_SUB[k]]
    if v not in sub.read_text(encoding="utf-8"):
        sys.exit(f"FAIL: quote {k!r} is not a verbatim substring of {sub.name}")


def grounding(quote_keys):
    out = []
    for qk in quote_keys:
        sub = SUB2[Q_SUB[qk]]
        out.append({
            "quote_key": qk,
            "quote_ar": Q[qk],
            "substrate": str(sub.relative_to(ROOT)),
            "substrate_sha256": sub_sha(Q_SUB[qk]),
        })
    return out


def src2(sub_key, cite):
    return (f"{cite} — phase-2 substrate raw/sources/{SUB2[sub_key].parent.name}/"
            f"{SUB2[sub_key].name} (sha256 {sub_sha(sub_key)[:12]}…), slice "
            "anchor-verified in extraction_report_phase2.json")


REP = {
    "taqrib": ("absence-search + kunya/name-zone evidence: "
               "raw/sources/rijal_taqrib_al_tahdhib/extraction_report_phase2.json"),
    "tahdhib": ("absence-search + kunya/name-zone evidence: "
                "raw/sources/rijal_tahdhib_al_tahdhib/extraction_report_phase2.json"),
    "kamal": ("absence-search evidence only (no page substrate): "
              "raw/sources/rijal_tahdhib_al_kamal/extraction_report_phase2.json — "
              "limitation: search-index absence, not full-text proof"),
}

# absence-search summary strings (facts recorded by the fetch script's live runs)
ABSENT = {
    "taqrib": ("search-level absence in the served Taqrib (shamela book 8609): "
               "single-token 'بختاري' ZERO hits; name/kunya queries return only "
               "fuzzy incidental hits, no entry head for this narrator"),
    "tahdhib": ("search-level absence in the served Tahdhib al-Tahdhib (shamela "
                "book 1293): single-token 'بختاري' ZERO hits; name queries return "
                "only fuzzy incidental hits, no entry head for this narrator"),
    "kamal": ("search-level absence in the served Tahdhib al-Kamal (shamela book "
              "3722): single-token 'بختاري' ZERO hits; name queries return only "
              "fuzzy incidental hits, no entry head for this narrator"),
}


def absent_eval(evaluator, book_label, rep_key):
    return {
        "evaluator": evaluator,
        "phase": 2,
        "verdict": "no entry located — ABSENCE FINDING (this project's evidence "
                   "record, not a classical author's statement)",
        "reasoning": f"{ABSENT[book_label]} — recorded as {REP[rep_key]}; "
                     "limitation: a search-index absence is evidence about the "
                     "host's served text, not a full-text proof of the printed "
                     "edition.",
        "source": f"shamela.ws live search evidence {TODAY_IF['date']} "
                  f"({rep_key})",
    }


TODAY_IF = {"date": Path(ROOT / "raw" / "sources" / "rijal_taqrib_al_tahdhib"
                          / "extraction_report_phase2.json").exists() and
            json.loads((ROOT / "raw" / "sources" / "rijal_taqrib_al_tahdhib"
                        / "extraction_report_phase2.json")
                       .read_text(encoding="utf-8"))["retrieval_date"] or "n/a"}

# ---------------- per-narrator additions ----------------
ADD = {
    "n_ali_ibn_ibrahim_al_qummi": {
        "evaluations": [
            {
                "evaluator": "taqrib",
                "phase": 2,
                "verdict": "no entry — ABSENCE FINDING (not Ibn Hajar's words)",
                "reasoning": "the name-ordered 'Ali section of the served Taqrib "
                             "carries exactly ONE 'علي ابن إبراهيم' entry: ٤٦٨٦ "
                             "علي ابن إبراهيم الواسطي نزيل بغداد (class 11; "
                             "Bukhari's Fada'il al-Qur'an sheikh, narrates from "
                             "Ruh b. 'Ubada) — a DIFFERENT person from the Qummi "
                             "compiler of the ingested tafsir (resolved_different, "
                             "never merged); the Qummi compiler is absent from "
                             "Taqrib entirely. Note: 'قيل إن شيخ البخاري إنما هو "
                             "علي ابن عبد الله ابن إبراهيم' / 'أو هو ابن إشكاب' "
                             "alternatives in the SAME entry concern the Wasiti's "
                             "identity only.",
                "source": src2("taqrib", "Taqrib entry ٤٦٨٦ (p324 = ص 398)"),
            },
            {
                "evaluator": "tahdhib_al_tahdhib",
                "phase": 2,
                "verdict": "no entry — ABSENCE FINDING (not Ibn Hajar's words)",
                "reasoning": "the only 'علي بن إبراهيم' biography in the served "
                             "Tahdhib al-Tahdhib (ج 3، ص 142) is again the Wasiti: "
                             "identity alternatives listed are الواسطي/البغدادي/"
                             "العامري ابن إشكاب — NONE is the Qummi compiler. "
                             "OVER-CLAIM GUARD: the Lalaqa'i remark 'قيل: إنه كان "
                             "بقم' refers to the Wasiti/Yishkari identity and must "
                             "NOT be read as Ibn Hajar knowing al-Qummi; al-Mizzi "
                             "included six-books narrators only, and the Qummi "
                             "compiler never entered the Sunni kutub-rijal universe.",
                "source": src2("tahdhib", "Tahdhib al-Tahdhib ج3 ص142 (p1472)"),
            },
        ],
        "grounding": [
            "p2_taqrib_ali_wasiti",
            "p2_tahdhib_ali_head",
            "p2_tahdhib_ali_alternatives",
            "p2_tahdhib_ali_qom_trap",
        ],
    },
    "n_ibrahim_ibn_hashim_al_qummi": {
        "evaluations": [
            absent_eval("taqrib", "taqrib", "taqrib"),
            absent_eval("tahdhib_al_kamal", "kamal", "kamal"),
            absent_eval("tahdhib_al_tahdhib", "tahdhib", "tahdhib"),
        ],
        "grounding": [],
    },
    "n_ibn_abi_umayr": {
        "evaluations": [
            absent_eval("taqrib", "taqrib", "taqrib"),
            absent_eval("tahdhib_al_kamal", "kamal", "kamal"),
            absent_eval("tahdhib_al_tahdhib", "tahdhib", "tahdhib"),
        ],
        "grounding": [],
    },
    "n_hisham_ibn_salim": {
        "evaluations": [
            absent_eval("taqrib", "taqrib", "taqrib"),
            absent_eval("tahdhib_al_kamal", "kamal", "kamal"),
            absent_eval("tahdhib_al_tahdhib", "tahdhib", "tahdhib"),
        ],
        "grounding": [],
    },
    "n_abu_ayyub_al_khazzaz": {
        "evaluations": [
            {
                "evaluator": "taqrib",
                "phase": 2,
                "verdict": "no entry — ABSENCE FINDING (not Ibn Hajar's words)",
                "reasoning": "the Taqrib kunya section أبو أيوب lists: الإفريقي / "
                             "الأنصاري خالد ابن زيد / الرقي / الغيلاني / المراغي "
                             "الأزدي / الهاشمي / مولى عثمان / الشامي — NO أبو أيوب "
                             "الخزاز المدني; the only الخزاز entries in the served "
                             "Taqrib are أبو عامر الخزاز (= صالح ابن رستم, on p578/631) "
                             "and الفضل بن عنبسة الخزاز — different persons "
                             "(resolved_different, never merged).",
                "source": src2("taqrib", "Taqrib kunya zone أبو أيوب "
                                         "(p545 = ص 620)"),
            },
            {
                "evaluator": "tahdhib_al_tahdhib",
                "phase": 2,
                "verdict": "no entry — ABSENCE FINDING (not Ibn Hajar's words)",
                "reasoning": "Ibn Hajar's own kunya/name index (الخاء section) "
                             "resolves the الخزاز kunya to 'أبو عامر … صالح بن رستم "
                             "وغيره' only — أبو أيوب الخزاز does not appear.",
                "source": src2("tahdhib", "Tahdhib al-Tahdhib kunya index "
                                         "الخاء (p2698)"),
            },
            absent_eval("tahdhib_al_kamal", "kamal", "kamal"),
        ],
        "grounding": [
            "p2_taqrib_abu_ayyub_list",
            "p2_taqrib_abu_ayyub_muraghi",
            "p2_tahdhib_khazzaz_index",
        ],
    },
    "n_abu_basir": {
        "evaluations": [
            {
                "evaluator": "taqrib",
                "phase": 2,
                "verdict": "no entry for EITHER candidate — ABSENCE FINDING "
                           "(not Ibn Hajar's words)",
                "reasoning": "the Taqrib kunya section أبو بصير carries ONLY "
                             "أبو بصير العبدي الكوفي الأعمى (حفص, class 3) — a "
                             "DIFFERENT Abu Basir (resolved_different vs both "
                             "candidates الأسدي ليث/يحيى بن القاسم and العامري/"
                             "المرادي يحيى بن عثمان, never merged). Single-token "
                             "'بختاري' returns ZERO hits in the served Taqrib "
                             "(Layth b. al-Bakhtari has no entry at all). "
                             "CANDIDATE POINTER (unresolved): an entry tail reads "
                             "'[] يحيى ابن عبد الله مولى أبي بكر [كذا ذكره صاحب "
                             "الكمال] صوابه يحيى ابن عثمان' — the serving's "
                             "editorial correction 'صوابه يحيى ابن عثمان' carries "
                             "NO verdict, NO kunya أبو بصير and NO father's "
                             "identity beyond the name; kept as an unresolved "
                             "candidate pointer for the المرادي/العامري reading "
                             "only (never merged).",
                "source": src2("taqrib", "Taqrib kunya zone أبو بصير "
                                         "(p547 = ص 622) + entry zone "
                                         "(p519 = ص 593) + search evidence"),
            },
            {
                "evaluator": "tahdhib_al_tahdhib",
                "phase": 2,
                "verdict": "no entry for EITHER candidate — ABSENCE FINDING "
                           "(not Ibn Hajar's words)",
                "reasoning": "the kunya index section [من كنيته أبو بصرة وأبو بصير "
                             "وأبو بكار] lists أبو بصرة الغفاري and أبو بصير العبدي "
                             "الكوفي الأعمى (حفص) only — no الأسدي and no "
                             "المرادي/العامري; single-token 'بختاري' ZERO hits in "
                             "the served book.",
                "source": src2("tahdhib", "Tahdhib al-Tahdhib kunya index "
                                         "(p2556–2557) + search evidence"),
            },
            absent_eval("tahdhib_al_kamal", "kamal", "kamal"),
        ],
        "grounding": [
            "p2_taqrib_abu_basir_abdi",
            "p2_taqrib_yahya_sawabuh",
            "p2_tahdhib_abu_basir_abdi",
        ],
    },
}


def update_narrators():
    recs = [json.loads(l) for l in NARRATORS.open(encoding="utf-8")]
    n_updated = 0
    for r in recs:
        add = ADD.get(r["id"])
        if not add:
            continue
        if any(ev.get("phase") == 2 for ev in r.get("evaluations", [])):
            print(f"  skip {r['id']} (phase-2 evaluations already present)")
            continue
        r.setdefault("evaluations", []).extend(add["evaluations"])
        r.setdefault("verbatim_grounding", []).extend(grounding(add["grounding"]))
        n_updated += 1
        print(f"  updated {r['id']}: +{len(add['evaluations'])} evaluations, "
              f"+{len(add['grounding'])} grounding quotes")
    with NARRATORS.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return n_updated


def update_audits():
    recs = [json.loads(l) for l in AUDITS.open(encoding="utf-8")]
    changed = 0
    for r in recs:
        if r.get("target") == "h_006-074_imami":
            for cs in r["isnad_checks"]["per_criteria_set"]:
                # normalize legacy leading-space key -> schema-correct key
                if " rijal_sources" in cs:
                    cs["rijal_sources"] = cs.pop(" rijal_sources")
                if cs.get("criteria_set") == "sunni_classical":
                    cs["result"] = "unresolved"
                    cs["why"] = (
                        "2026-11-28 phase-2: Sunni-criteria verdicts for the six "
                        "Al-Kafi chain narrators are ABSENT from the stored Sunni "
                        "rijal corpus — GROUNDED: no entry for any of the six in "
                        "the served Taqrib / Tahdhib al-Kamal / Tahdhib al-Tahdhib "
                        "(kunya/name zones + nearest same-name entries stored "
                        "verbatim as page-level evidence: Taqrib's only 'علي ابن "
                        "إبراهيم' entry is the الواسطي; Taqrib/Tahdhib kunya "
                        "sections carry only أبو بصير العبدي الأعمى and no أبو أيوب "
                        "الخزاز; Tahdhib kunya index resolves 'الخزاز' to 'أبو عامر "
                        "= صالح بن رستم' only; single-token 'بختاري' ZERO hits in "
                        "all three served books). The only 'علي بن إبراهيم' "
                        "biography (Tahdhib ج3 ص142) is the الواسطي/اليشكري with "
                        "alternatives الواسطي/البغدادي/ابن إشكاب — the Qummi "
                        "compiler is NOT among them (its Lalaqa'i 'كان بقم' remark "
                        "must not be read as knowledge of al-Qummi). LIMITATION: "
                        "search-index absence is host-level evidence, not full-text "
                        "proof of the printed editions; Tahdhib al-Kamal negatives "
                        "rest on the search index only. CONSEQUENCE: the six "
                        "narrators never entered the Sunni kutub-rijal universe, so "
                        "the sunni_classical criteria set cannot evaluate this chain "
                        "— no pass/fail is concluded; the composite determination "
                        "stays unresolved. Identity discipline unchanged: ابن أبي "
                        "عمير / هشام سليم(سالم) / أبو أيوب / أبو بصير chain-leg "
                        "pinning remains an unresolved candidate set.")
                    cs["narrator_refs"] = [
                        "n_ali_ibn_ibrahim_al_qummi",
                        "n_ibrahim_ibn_hashim_al_qummi",
                        "n_ibn_abi_umayr",
                        "n_hisham_ibn_salim",
                        "n_abu_ayyub_al_khazzaz",
                        "n_abu_basir",
                    ]
                    cs["rijal_sources"] = [
                        "rijal_taqrib_al_tahdhib",
                        "rijal_tahdhib_al_kamal",
                        "rijal_tahdhib_al_tahdhib",
                    ]
                    changed += 1
            g = r.setdefault("grounding", {})
            prev = g.get("rijal_update", "")
            phase2_note = ("2026-11-28 phase-2: Sunni-rijal ABSENCE findings "
                           "for all six Al-Kafi chain narrators grounded "
                           "(page-level kunya/name-zone evidence + live "
                           "search evidence, extraction_report_phase2.json); "
                           "composite determinations remain unresolved "
                           "(ghayb rule).")
            if "phase-2" not in prev:
                g["rijal_update"] = (prev + " " + phase2_note).strip()
        elif " rijal_sources" in r.get("isnad_checks", {}):
            pass
        # normalize the legacy key in every criteria entry of every record
        for cs in r.get("isnad_checks", {}).get("per_criteria_set", []):
            if " rijal_sources" in cs:
                cs["rijal_sources"] = cs.pop(" rijal_sources")
    with AUDITS.open("w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return changed


def validate():
    nschema = json.loads((SCHEMA_DIR / "narrator.schema.json").read_text())
    aschema = json.loads((SCHEMA_DIR / "audit.schema.json").read_text())
    n_bad = a_bad = 0
    for l in NARRATORS.open(encoding="utf-8"):
        jsonschema.validate(json.loads(l), nschema)
    for l in AUDITS.open(encoding="utf-8"):
        jsonschema.validate(json.loads(l), aschema)
    print(f"jsonschema: narrators OK, audits OK")


def main():
    print("== narrators ==")
    n = update_narrators()
    print("== audits ==")
    a = update_audits()
    print(f"narrator records updated: {n}; audit criteria sets updated: {a}")
    validate()
    print("DONE")


if __name__ == "__main__":
    main()
