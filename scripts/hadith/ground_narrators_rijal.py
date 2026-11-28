#!/usr/bin/env python3
"""
Ground the narrator records for the 6:74 isnad evaluation from the stored rijal
substrates (fetched by fetch_rijal_entries.py, registered by
register_rijal_sources.py).

What it does:
  1. data/narrators.jsonl — replaces n_abu_hurayrah_candidate with a grounded
     n_abu_hurayrah record and adds 10 more records covering every sanad leg of
     h_006-074_sunni (5 legs) and h_006-074_imami (6 legs). Every evaluation
     carries VERBATIM quotes from the stored substrates; each quote is asserted
     to be a byte-level substring of its sha-pinned substrate file
     (G2-discipline, self-checked here). Identity ambiguity is NEVER merged:
     candidate_identities[] records every reading with resolved_same /
     resolved_different / unresolved per the stored text only.
  2. data/hadith.jsonl — isnad arrays of h_006-074_sunni and h_006-074_imami
     updated to the grounded narrator ids (chain order as the sanad reads).
     text_ar is NOT touched (G2 verbatim gate unchanged).
  3. data/audits.jsonl — isnad_checks refreshed: per-narrator biographical
     verdicts are now GROUNDED; the composite pass/fail stays unresolved
     (hadith-specific takhrij — error/confusion timing vs this hadith's path —
     is not stored). matn_claims[].type fixed to audit.schema.json enum values
     (legacy-origin marker moved to a type_note field) so all audit records
     validate against schema/audit.schema.json.

Honesty findings wired in:
  - the Kafi father-leg label 'ibrahim_ibn_ali_al_qummi' (legacy, memory-based)
    is superseded: Najashi [١٨] names 'Ali as 'b. Ibrahim b. Hashim' and its
    ijaza chain reads 'علي بن إبراهيم بن هاشم عن أبيه إبراهيم' → resolved to
    نـإبراهيم بن هاشم (resolved_different recorded on the legacy label).
  - Najashi served copy is 'نسخة غير مصححة': entry [٨٨٧] opens 'زياد بن عيسى
    أبو أحمد الازدي' while its body carries the classical Ibn Abi 'Umayr
    biography (94 books, d. 217) — both readings kept as unresolved candidates.
  - Hisham: Najashi/Tusi spell 'سالم', the Kafi chain spells 'سليم' — not
    merged (schema: never auto-merge).
  - Abu Basir / Abu Ayyub / Hisham chain-leg PINNING (which Abu Basir is in
    THIS chain) is not determinable from the stored biographical entries —
    recorded as unresolved candidates, not adjudicated.

Pipeline order: fetch_rijal_entries.py -> register_rijal_sources.py -> THIS
              -> verify.py
"""
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = ROOT / "schema"
NARRATORS = ROOT / "data" / "narrators.jsonl"
HADITH = ROOT / "data" / "hadith.jsonl"
AUDITS = ROOT / "data" / "audits.jsonl"

SUB = {
    "najashi": ROOT / "raw" / "sources" / "rijal_al_najashi" / "rijal_entries_rijal_al_najashi.txt",
    "tusi": ROOT / "raw" / "sources" / "rijal_tusi" / "rijal_entries_rijal_tusi.txt",
    "taqrib": ROOT / "raw" / "sources" / "rijal_taqrib_al_tahdhib" / "rijal_entries_rijal_taqrib_al_tahdhib.txt",
    "kamal": ROOT / "raw" / "sources" / "rijal_tahdhib_al_kamal" / "rijal_entries_rijal_tahdhib_al_kamal.txt",
    "tahdhib": ROOT / "raw" / "sources" / "rijal_tahdhib_al_tahdhib" / "rijal_entries_rijal_tahdhib_al_tahdhib.txt",
}
SUB_SHA = {}

def sub_sha(key: str) -> str:
    if key not in SUB_SHA:
        data = SUB[key].read_bytes()
        digest = sha256(data).hexdigest()
        sidecar = SUB[key].with_suffix(".txt.sha256").read_text().strip()
        if digest != sidecar:
            sys.exit(f"FAIL: substrate sha mismatch for {key}: {digest} != {sidecar}")
        SUB_SHA[key] = digest
    return SUB_SHA[key]

# every verbatim quote is asserted against its substrate below
Q = {
    # --- Najashi
    "najashi_ibrahim_head":
        "إبراهيم بن هاشم أبو إسحاق القمي أصله كوفي ، انتقل إلى قم ، قال أبو عمرو الكشي : "
        "« تلميذ يونس بن عبد الرحمن من أصحاب الرضا [ عليه السلام ] » ، هذا قول الكشي ، "
        "وفيه نظر ، وأصحابنا يقولون : أول من نشر حديث الكوفيين بقم هو.",
    "najashi_ibrahim_ijaza":
        "حدثنا علي بن إبراهيم بن هاشم عن أبيه إبراهيم بها",
    "najashi_ali_verdict":
        "ثقة في الحديث ، ثبت ، معتمد ، صحيح المذهب ، سمع فأكثر ( وأكثر )",
    "najashi_ali_ijaza":
        "كتب إلي علي بن إبراهيم بإجازة سائر حديثه وكتبه",
    "najashi_887_opening":
        "[ ٨٨٧ ] محمد بن أبي عمير زياد بن عيسى أبو أحمد الازدي من موالي المهلب بن أبي "
        "صفرة وقيل مولى بني أمية. والاول أصح.",
    "najashi_887_books":
        "صنف محمد بن أبي عمير أربعة وتسعين كتاب",
    "najashi_887_death":
        "مات محمد بن أبي عمير سنة سبع عشرة ومائتين",
    "najashi_887_carry":
        "حدثنا علي بن إبراهيم ، عن أبيه ، عن ابن أبي عمير بجميع كتبه",
    "najashi_hisham":
        "هشام بن سالم الجواليقي مولى بشر بن مروان أبو الحكم ، كان من سبي الجوزجان ، "
        "روى عن أبي عبد الله وأبي الحسن عليهما السلام ، ثقة ثقة",
    "najashi_yahya":
        "يحيى بن القاسم أبو بصير الاسدي ، وقيل : أبو محمد ، ثقة ، وجيه ، روى عن أبي "
        "جعفر وأبي عبد الله عليهما السلام ، وقيل يحيى بن أبي القاسم ، واسم أبي القاسم إسحاق",
    "najashi_yahya_death":
        "ومات أبو بصير سنة خمسين ومائة",
    "najashi_abu_ayyub":
        "أبو أيوب المدني قال ابن نوح : حدثنا محمد بن علي بن هشام قال : حدثنا علي بن "
        "محمد ما جيلويه بكتاب أبي أيوب المدني",
    # --- Tusi (serving carries editorial apparatus; flagged per quote)
    "tusi_hisham_sadiq":
        "17 * (هشام) * بن سالم الجوالبقي الجعفي [3] مولاهم كوفى ابومحمد.",
    "tusi_yahya_sadiq":
        "9 * (يحيى) * بن القاسم ابومحمد يعرف بابي نصير [4] الاسدي مولاهم كوى. تابعي "
        "مات سنة خمسين ومائة بعد أبى عبدالله (عليه السلام) .",
    "tusi_ibrahim_kazim":
        "1 * (ابراهيم) * بن عثمان اليمانى، له كتاب روى عن أبى جعفر وأبى عبدالله "
        "(عليهما السلام) ايضا.",
    "tusi_hisham_kazim":
        "2 * (هشام) * بن سالم.",
    "tusi_yahya_kazim":
        "18 * (يحيى) * بن أبي القاسم يكى أبا بصير [3] .",
    # --- Taqrib
    "taqrib_ismail":
        "٤٦٠- إسماعيل ابن عبد الله ابن عبد الله ابن أويس ابن مالك ابن أبي عامر الأصبحي "
        "أبو عبد الله ابن أبي أويس المدني صدوق أخطأ في أحاديث من حفظه من العاشرة مات "
        "سنة ست وعشرين خ م د ت ق",
    "taqrib_abd_al_hamid":
        "٣٧٦٧- عبد الحميد ابن عبد الله ابن عبد الله ابن أويس الأصبحي أبو بكر ابن أبي "
        "أويس مشهور بكنيته كأبيه ثقة من التاسعة ووقع عند الأزدي أبو بكر الأعشى في إسناد "
        "حديث فنسبه إلى الوضع فلم يصب مات سنة اثنتين ومائتين خ م د ت س",
    "taqrib_said":
        "٢٣٢١- سعيد ابن أبي سعيد كيسان المقبري أبو سعد المدني ثقة من الثالثة تغير قبل "
        "موته بأربع سنين وروايته عن عائشة وأم سلمة مرسلة مات في حدود العشرين وقيل قبلها "
        "وقيل بعدها ع",
    "taqrib_ibn_abi_dhib":
        "٦٠٨٢- محمد ابن عبد الرحمن ابن المغيرة ابن الحارث ابن أبي ذئب القرشي العامري "
        "أبو الحارث المدني ثقة فقيه فاضل من السابعة مات سنة ثمان وخمسين وقيل سنة تسع ع",
    "taqrib_kaysan":
        "٥٦٧٦- كيسان أبو سعيد المقبري المدني مولى أم شريك ويقال هو الذي يقال له صاحب "
        "العباء ثقة ثبت من الثانية مات سنة مائة ع",
    "taqrib_abu_hurayrah":
        "٨٤٢٦- أبو هريرة الدوسي الصحابي الجليل حافظ الصحابة اختلف في اسمه واسم أبيه "
        "قيل عبد الرحمن ابن صخر",
    "taqrib_abu_hurayrah_death":
        "مات سنة سبع وقيل سنة ثمان وقيل تسع وخمسين وهو ابن ثمان وسبعين سنة ع",
    # --- Tahdhib al-Kamal
    "kamal_ismail_head":
        "(٤٥٩) - خ م د ت ق: إِسماعيل بن عَبد الله بْن عَبد الله بْن أويس بن مالك بن "
        "أَبي عامر الأصبحي، أَبُو عَبْد اللَّهِ بن أَبي أويس المدني، حليف بني تيم بْن "
        "مرة، وهُوَ أخو أبي بكر عبد الحميد بْن أَبي أويس، وابن أخت مالك بن أنس.",
    "kamal_ismail_via_brother":
        "وأخيه أبي بكر عبد الحميد بْن أَبي أويس (خ م)",
    "kamal_ismail_verdicts":
        "قال أبو طالب، عَن أحمد بْن حنبل (١) : لا بأس به (٢) . وكذلك قال عثمان بْن "
        "سَعِيد الدارمي (٣) ، عَن يحيى بْن مَعِين.",
    "kamal_ismail_yahya_neg":
        "وَقَال معاوية بْن صَالِح (٥) ، عَنْ يحيى: أَبُو أويس وابنه ضعيفان.",
    "kamal_ismail_ibn_adi":
        "وأثنى عليه ابْن مَعِين، وأحمد، والبخاري يحدث عنه الكثير (٤) ، وهُوَ خير من "
        "أبيه أبي أويس (٥)",
    "kamal_ismail_death":
        "قال أَبُو القاسم: مات سنة ست، ويُقال: فِي رجب سنة سبع وعشرين ومئتين (٦) .",
    "kamal_dhib_head":
        "٥٤٠٨ - ع: مُحَمَّد بن عبد الرحمن بن المغيرة بن الحارث بن أَبي ذئب (١) ، واسمه "
        "هشام، بْن شعبة بْن عَبد اللَّه بْن أَبي قيس بْن عبدود بن نصر بن مَالِك بن حسل "
        "بْن عامر بْن لؤي بْن غالب القرشي العامري، أَبُو الحارث المدني.",
    "kamal_dhib_maqburi":
        "ابن أَبي ذئب أثبت من ابن عجلان في حديث سَعِيد بْن أَبي سَعِيد المقبري، "
        "اختلطت على ابْن عجلان فأرسلها.",
    "kamal_dhib_zuhri":
        "فقال: ابن أَبي ذئب ثقة.",
    "kamal_dhib_madani":
        "وَقَال مُعَاوِيَة بْن صالح (٤) عن يَحْيَى بْن مَعِين: ابْن أَبي ذئب مدني ثقة.",
    # --- Tahdhib al-Tahdhib
    "tahdhib_said_students":
        "روى عنه: مالك، وابن إسحاق، ويحيى بن سعيد الأنصاري، وابن عجلان، وابن أبي ذئب",
    "tahdhib_said_verdicts":
        "قال عبد الله بن أحمد عن أبيه: ليس به بأس. وقال عثمان الدارمي، عن ابن معين: "
        "سعيد أوثق، يعني من العلاء بن عبد الرحمن. وقال ابن المديني، وابن سعد، والعجلي، "
        "وأبو زرعة، والنسائي: ثقة.",
    "tahdhib_said_confusion":
        "وقال يعقوب بن شيبة: قد كان تغير وكبر واختلط قبل موته، يقال بأربع سنين، وكان "
        "شعبة يقول: حدثنا سعيد المقبري بعد ما كبر. وقال الواقدي: اختلط قبل موته بأربع سنين.",
    "tahdhib_said_death":
        "وقال نوح بن حبيب: مات سنة (١١٧) . وقال يعقوب بن شيبة، وغيره: مات في أول خلافة "
        "هشام. وقال ابن سعد وابن أبي خيثمة: مات في آخر خلافة هشام سنة (١٢٣) .",
    "tahdhib_abd_al_hamid":
        "عبد الحميد بن عبد الله بن عبد الله بن أويس بن مالك بن أبي عامر الأصبحي، أبو بكر "
        "بن أبي أويس المدني الأعشى. روى عن: أبيه، وعم جده الربيع بن مالك، وابن أبي ذئب، "
        "وابن عجلان، ومالك بن أنس، وسليمان بن بلال، والثوري، وهشام بن سعيد، وغيرهم. "
        "وعنه: أخوه إسماعيل، وأيوب بن سليمان بن بلال، وإسحاق بن راهويه، ومحمد بن رافع، "
        "ومحمد بن سعد، ومحمد بن عبد الله بن عبد الحكم، وغيرهم.",
    "tahdhib_abd_al_hamid_verdicts":
        "قال عثمان الدارمي، عن ابن معين: ثقة. وقال آخر عن يحيى: ليس به بأس. وقال الآجري: "
        "قدمه أبو داود على إسماعيل تقديما شديدا.",
    "tahdhib_abd_al_hamid_mixed":
        "قلت: وقال النسائي: ضعيف. وقال الحاكم، عن الدارقطني: حجة.",
    "tahdhib_abd_al_hamid_death":
        "وذكره ابن حبان في «الثقات» ، وقال: مات ببغداد سنة اثنتين ومائتين.",
}
# quote -> substrate key
Q_SUB = {k: ("najashi" if k.startswith("najashi") else
             "tusi" if k.startswith("tusi_") else
             "taqrib" if k.startswith("taqrib") else
             "kamal" if k.startswith("kamal") else "tahdhib")
         for k in Q}


def grounding(quote_keys):
    """build verbatim_grounding entries and assert substrings."""
    out = []
    for qk in quote_keys:
        sub = SUB[Q_SUB[qk]]
        text = sub.read_text(encoding="utf-8")
        if Q[qk] not in text:
            sys.exit(f"FAIL: quote {qk!r} is not a verbatim substring of {sub.name}")
        out.append({
            "quote_key": qk,
            "quote_ar": Q[qk],
            "substrate": str(sub.relative_to(ROOT)),
            "substrate_sha256": sub_sha(Q_SUB[qk]),
        })
    return out


def evaluator_src(sub_key, cite):
    return (f"{cite} — substrate raw/sources/{SUB[sub_key].parent.name}/"
            f"{SUB[sub_key].name} (sha256 {sub_sha(sub_key)[:12]}…), "
            "entry slice anchor-verified in extraction_report.json")


SUNNI_SRC = ["rijal_taqrib_al_tahdhib", "rijal_tahdhib_al_kamal",
             "rijal_tahdhib_al_tahdhib"]
IMAMI_SRC = ["rijal_al_najashi", "rijal_tusi"]

RECORDS = [
    # ---------------- Sunni chain (Bukhari 3350 sanad, chain order)
    {
        "id": "n_ismail_ibn_abd_allah_al_asbahi",
        "names": ["إسماعيل بن عبد الله بن عبد الله بن أويس بن مالك بن أبي عامر الأصبحي",
                  "Isma'il b. 'Abd Allah b. 'Abd Allah b. Uways al-Asbahi"],
        "kunya": "أبو عبد الله بن أبي أويس",
        "nisba": "المدني (حليف بني تيم بن مرة)",
        "death_range": {"ah_start": 226, "ah_end": 227, "certainty": "disputed"},
        "candidate_identities": [
            {"identity_label": "إسماعيل بن عبد الله بن عبد الله بن أويس الأصبحي "
                               "(أبو عبد الله بن أبي أويس المدني)",
             "status": "resolved_same",
             "evidence": "chain leg 'إسماعيل بن عبد الله' whose sanad next reads "
                         "'أخبرني أخي عبد الحميد' — Tahdhib al-Kamal 459: "
                         "'وهُوَ أخو أبي بكر عبد الحميد بْن أَبي أويس' and his روى عن "
                         "list includes 'وأخيه أبي بكر عبد الحميد بْن أَبي أويس (خ م)'; "
                         "Tahdhib al-Tahdhib (Abd al-Hamid entry): 'وعنه: أخوه إسماعيل' "
                         "and 'روى عن: ... وابن أبي ذئب'; Taqrib 460 codes خ م د ت ق "
                         "(al-Bukhari among them). The alternative Isma'il b. 'Abd "
                         "Allah b. Abi Talha (Taqrib 459) is excluded: his brother is "
                         "Ishaq, not 'Abd al-Hamid (never silently merged)."},
        ],
        "evaluations": [
            {"evaluator": "taqrib",
             "verdict": "صدوق أخطأ في أحاديث من حفظه من العاشرة (class 10)",
             "reasoning": "verbatim Taqrib entry ٤٦٠; class codes خ م د ت ق; death "
                          "226 AH per this entry.",
             "source": evaluator_src("taqrib", "Taqrib al-Tahdhib (Dar al-Rashid ed., "
                                               "'Awwama), entry ٤٦٠")},
            {"evaluator": "tahdhib_al_kamal",
             "verdict": "mixed (al-Mizzi's collation)",
             "reasoning": "al-Mizzi collates: Ahmad b. Hanbal via Abu Talib 'لا بأس "
                          "به' and likewise Ibn Ma'in via al-Darimi; BUT Ibn Abi "
                          "Khaythama via Ibn Ma'in 'صدوق ضعيف العقل'; Mu'awiya b. "
                          "Salih via Yahya 'أبو أويس وابنه ضعيفان'; 'ابن أبي أويس "
                          "وأبوه يسرقان الحديث'; 'مخلط، يكذب، ليس بشيء'; al-Nasa'i "
                          "'ضعيف'/'ليس بثقة'; BALANCE by Ibn 'Adi: 'وأثنى عليه ابن "
                          "معين، وأحمد، والبخاري يحدث عنه الكثير... وهو خير من أبيه "
                          "أبي أويس'. Composite reading is NOT adjudicated here.",
             "source": evaluator_src("kamal", "Tahdhib al-Kamal (ed. Bashshar 'Awwad "
                                              "Ma'ruf), entry (٤٥٩), ج3 ص124-129")},
        ],
        "verbatim_grounding": grounding(["taqrib_ismail", "kamal_ismail_head",
                                         "kamal_ismail_via_brother",
                                         "kamal_ismail_verdicts",
                                         "kamal_ismail_yahya_neg",
                                         "kamal_ismail_ibn_adi",
                                         "kamal_ismail_death"]),
        "note": "chain leg 1 of h_006-074_sunni (as the sanad reads: حدثنا إسماعيل بن "
                "عبد الله قال أخبرني أخي عبد الحميد).",
    },
    {
        "id": "n_abd_al_hamid_ibn_abd_allah_al_asbahi",
        "names": ["عبد الحميد بن عبد الله بن عبد الله بن أويس بن مالك بن أبي عامر الأصبحي",
                  "'Abd al-Hamid b. 'Abd Allah b. 'Abd Allah b. Uways al-Asbahi"],
        "kunya": "أبو بكر بن أبي أويس",
        "nisba": "المدني الأعشى",
        "death_range": {"ah_start": 222, "ah_end": 222, "certainty": "exact"},
        "candidate_identities": [
            {"identity_label": "عبد الحميد بن عبد الله بن عبد الله بن أويس الأصبحي "
                               "(أبو بكر بن أبي أويس)",
             "status": "resolved_same",
             "evidence": "chain leg 'أخي عبد الحميد' (brother of the opening "
                         "transmitter) — Tahdhib al-Kamal 459 names Isma'il as "
                         "'أخو أبي بكر عبد الحميد بن أبي أويس'; Tahdhib al-Tahdhib "
                         "entry: 'وعنه: أخوه إسماعيل' + 'روى عن: ... وابن أبي ذئب' "
                         "(the next sanad leg); Taqrib 3767 codes خ م د ت س."},
        ],
        "evaluations": [
            {"evaluator": "taqrib",
             "verdict": "ثقة من التاسعة (class 9) — with the al-Azdi false "
                        "fabrication accusation noted and retracted by the entry "
                        "('فنسبه إلى الوضع فلم يصب')",
             "reasoning": "verbatim Taqrib entry ٣٧٦٧; death 222 AH; codes خ م د ت س.",
             "source": evaluator_src("taqrib", "Taqrib al-Tahdhib, entry ٣٧٦٧")},
            {"evaluator": "tahdhib_al_tahdhib",
             "verdict": "mixed-positive (Ibn Hajar's collation)",
             "reasoning": "Ibn Ma'in via al-Darimi 'ثقة'; 'ليس به بأس' via Yahya; "
                          "al-Ajuri: Abu Dawud trusted him 'على إسماعيل تقديما "
                          "شديدا'; Ibn Hibban in الثقات; al-Nasa'i 'ضعيف'; "
                          "al-Daraqutni via al-Hakim 'حجة'. Composite reading is "
                          "NOT adjudicated here.",
             "source": evaluator_src("tahdhib", "Tahdhib al-Tahdhib (al-Risala ed.), "
                                                "ج2 ص477")},
        ],
        "verbatim_grounding": grounding(["taqrib_abd_al_hamid",
                                         "tahdhib_abd_al_hamid",
                                         "tahdhib_abd_al_hamid_verdicts",
                                         "tahdhib_abd_al_hamid_mixed",
                                         "tahdhib_abd_al_hamid_death"]),
        "note": "chain leg 2 of h_006-074_sunni.",
    },
    {
        "id": "n_ibn_abi_dhib",
        "names": ["محمد بن عبد الرحمن بن المغيرة بن الحارث بن أبي ذئب القرشي العامري",
                  "Muhammad b. 'Abd al-Rahman b. al-Mughira b. al-Harith b. Abi Dhi'b"],
        "kunya": "أبو الحارث",
        "nisba": "القرشي العامري المدني",
        "death_range": {"ah_start": 158, "ah_end": 159, "certainty": "disputed"},
        "candidate_identities": [
            {"identity_label": "محمد بن عبد الرحمن بن المغيرة بن الحارث بن أبي ذئب",
             "status": "resolved_same",
             "evidence": "chain leg 'ابن أبي ذئب' — Taqrib 6082 + Taqrib cross-ref "
                         "p418 'محمد ابن عبد الرحمن ابن أبي ذئب اسم جده المغيرة "
                         "يأتي'; Tahdhib al-Kamal 5408 head names the full chain. "
                         "SERVING ANOMALY (flagged, stored verbatim): the served "
                         "head reads 'واسمه هشام، بْن شعبة...' — likely the "
                         "great-grandfather Abu Dhi'b's own name (Hisham b. Shu'ba) "
                         "run together by the unmarked serving; not silently "
                         "normalized."},
        ],
        "evaluations": [
            {"evaluator": "taqrib",
             "verdict": "ثقة فقيه فاضل من السابعة (class 7)",
             "reasoning": "verbatim Taqrib entry ٦٠٨٢; death 'سنة ثمان وخمسين وقيل "
                          "سنة تسع ع' — the served tail 'تسع ع' is truncated "
                          "('عشرين' expected); stored verbatim, flagged; range "
                          "158-159 recorded with certainty 'disputed'.",
             "source": evaluator_src("taqrib", "Taqrib al-Tahdhib, entry ٦٠٨٢")},
            {"evaluator": "tahdhib_al_kamal",
             "verdict": "ثقة (Ibn Ma'in, via multiple routes)",
             "reasoning": "al-Mizzi's collation: 'ابن أبي ذئب ثقة' and 'ابن أبي ذئب "
                          "مدني ثقة' via Ibn Ma'in; one adverse route ('لم يسمع من "
                          "الزهري شيئا... إنه عرض'); and the KEY identification "
                          "quote for the next sanad leg: 'ابن أبي ذئب أثبت من ابن "
                          "عجلان في حديث سعيد بن أبي سعيد المقبري'.",
             "source": evaluator_src("kamal", "Tahdhib al-Kamal, entry ٥٤٠٨, ج25 "
                                              "ص630-639")},
        ],
        "verbatim_grounding": grounding(["taqrib_ibn_abi_dhib", "kamal_dhib_head",
                                         "kamal_dhib_maqburi", "kamal_dhib_zuhri",
                                         "kamal_dhib_madani"]),
        "note": "chain leg 3 of h_006-074_sunni.",
    },
    {
        "id": "n_said_ibn_abi_said_al_maqburi",
        "names": ["سعيد بن أبي سعيد كيسان المقبري",
                  "Sa'id b. Abi Sa'id (Kaysan) al-Maqburi"],
        "kunya": "أبو سعد",
        "nisba": "المدني (المقبري نسبة إلى مقبرة بالمدينة كان مجاورا لها)",
        "death_range": {"ah_start": 117, "ah_end": 126, "certainty": "disputed"},
        "candidate_identities": [
            {"identity_label": "سعيد بن أبي سعيد المقبري (son of كيسان أبو سعيد "
                               "المقبري مولى أم شريك)",
             "status": "resolved_same",
             "evidence": "chain leg 'سعيد المقبري' — Ibn Ma'in via al-Ghalabi "
                         "(Tahdhib al-Kamal 5408): 'ابن أبي ذئب أثبت من ابن عجلان "
                         "في حديث سعيد بن أبي سعيد المقبري'; Tahdhib al-Tahdhib "
                         "(Sa'id entry): 'روى عنه: مالك، وابن إسحاق، ... وابن أبي "
                         "ذئب' — Ibn Abi Dhi'b (d. 158/159) cannot narrate directly "
                         "from the father Kaysan (d. 100 AH per Taqrib 5676), so "
                         "the leg is the son; the substrate spelling المقبري "
                         "matches. The البيروتي Sa'id is a different person "
                         "(Taqrib 2322; al-Khatib's conflation called a وهم by Ibn "
                         "Hajar in the stored Tahdhib entry)."},
        ],
        "evaluations": [
            {"evaluator": "taqrib",
             "verdict": "ثقة من الثالثة (class 3) — 'تغير قبل موته بأربع سنين وروايته "
                        "عن عائشة وأم سلمة مرسلة'",
             "reasoning": "verbatim Taqrib entry ٢٣٢١; death 'حدود العشرين وقيل قبلها "
                          "وقيل بعدها'.",
             "source": evaluator_src("taqrib", "Taqrib al-Tahdhib, entry ٢٣٢١")},
            {"evaluator": "tahdhib_al_tahdhib",
             "verdict": "mixed-positive (Ibn Hajar's collation) with pre-death "
                        "confusion (ikhlat) nuance",
             "reasoning": "'ليس به بأس' (Ahmad); Ibn Ma'in 'سعيد أوثق من العلاء بن عبد "
                          "الرحمن'; ثقة (Ibn al-Madini, Ibn Sa'd, al-'IJli, Abu "
                          "Zur'a, al-Nasa'i); 'ثقة جليل' (Ibn Kharash); صدوق (Abu "
                          "Hatim); CONFUSION: 'قد كان تغير وكبر واختلط قبل موته "
                          "يقال بأربع سنين' (Ya'qub b. Shayba; al-Waqidi); death "
                          "year disputed (117 / 123 / 'أبو عبيد: سنة (٢٥)' و'خليفة: "
                          "سنة (٢٦)' — the served numerals likely 125/126; stored "
                          "verbatim and flagged). Whether hadith 3350's path passes "
                          "before/after the confusion years is NOT determinable from "
                          "the stored biographical entries — composite not concluded.",
             "source": evaluator_src("tahdhib", "Tahdhib al-Tahdhib, ج2 ص22-23")},
            {"evaluator": "taqrib (family context)",
             "verdict": "father: كيسان أبو سعيد المقبري — 'ثقة ثبت من الثانية مات سنة "
                        "مائة' (context for the family identification; NOT a verdict "
                        "on the son)",
             "reasoning": "verbatim Taqrib entry ٥٦٧٦.",
             "source": evaluator_src("taqrib", "Taqrib al-Tahdhib, entry ٥٦٧٦")},
        ],
        "verbatim_grounding": grounding(["taqrib_said", "tahdhib_said_students",
                                         "tahdhib_said_verdicts",
                                         "tahdhib_said_confusion",
                                         "tahdhib_said_death", "taqrib_kaysan"]),
        "note": "chain leg 4 of h_006-074_sunni.",
    },
    {
        "id": "n_abu_hurayrah",
        "names": ["أبو هريرة الدوسي", "Abu Hurayrah al-Dawsi"],
        "kunya": "أبو هريرة",
        "nisba": "الدوسي",
        "death_range": {"ah_start": 57, "ah_end": 59, "certainty": "disputed"},
        "candidate_identities": [
            {"identity_label": "عبد الرحمن بن صخر الدوسي (the most-cited name "
                               "variant)",
             "status": "unresolved",
             "evidence": "Taqrib 8426: 'اختلف في اسمه واسم أبيه قيل عبد الرحمن ابن "
                         "صخر وقيل ابن غنم وقيل عبد الله ابن عائذ وقيل ابن عامر...' "
                         "(20+ variants listed; the entry itself does not settle "
                         "the name and states 'ونقطع بأن عبد شمس وعبدنهم غير بعد أن "
                         "أسلم') — per schema the identity label is kept unresolved "
                         "rather than asserted."},
        ],
        "evaluations": [
            {"evaluator": "taqrib",
             "verdict": "الصحابي الجليل حافظ الصحابة (Companion; class 1 by "
                        "definition of the Taqrib ordering)",
             "reasoning": "verbatim Taqrib entry ٨٤٢٦; death 'سنة سبع وقيل سنة ثمان "
                          "وقيل تسع وخمسين وهو ابن ثمان وسبعين سنة'.",
             "source": evaluator_src("taqrib", "Taqrib al-Tahdhib, entry ٨٤٢٦ "
                                               "(باب الكنى، حرف الهاء)")},
        ],
        "verbatim_grounding": grounding(["taqrib_abu_hurayrah",
                                         "taqrib_abu_hurayrah_death"]),
        "note": "chain leg 5 of h_006-074_sunni (source-ward end of the sanad). "
                "Replaces the placeholder record n_abu_hurayrah_candidate, which "
                "was created from the legacy enrichment's chain_notes and awaited "
                "stored rijal text.",
    },
    # ---------------- Imami chain (Al-Kafi 558 sanad, chain order)
    {
        "id": "n_ali_ibn_ibrahim_al_qummi",
        "names": ["علي بن إبراهيم بن هاشم القمي",
                  "'Ali b. Ibrahim b. Hashim al-Qummi"],
        "kunya": "أبو الحسن",
        "nisba": "القمي",
        "death_range": {"note": "no death year stated in the stored Najashi entry "
                                "[٦٨٠]; the classical 307/328 AH dispute is NOT "
                                "stored — left empty rather than filled from memory"},
        "candidate_identities": [
            {"identity_label": "علي بن إبراهيم بن هاشم أبو الحسن القمي (compiler of "
                               "the ingested tafsir_al_qummi)",
             "status": "resolved_same",
             "evidence": "chain leg 'عَلِيُّ بْنُ إِبْرَاهِيمَ' (first leg of the "
                         "Al-Kafi 558 sanad) = Najashi entry [٦٨٠] 'علي بن إبراهيم "
                         "بن هاشم أبو الحسن القمي' — the same compiler as the "
                         "already-ingested Tafsir al-Qummi (manifest source "
                         "tafsir_al_qummi)."},
        ],
        "evaluations": [
            {"evaluator": "najashi",
             "verdict": "ثقة في الحديث، ثبت، معتمد، صحيح المذهب (verbatim)",
             "reasoning": "verbatim Najashi [٦٨٠]: 'ثقة في الحديث ، ثبت ، معتمد ، "
                          "صحيح المذهب ، سمع فأكثر ( وأكثر ) ، وصنف كتبا وأضر في "
                          "وسط عمره' + the ijaza note 'كتب إلي علي بن إبراهيم بإجازة "
                          "سائر حديثه وكتبه'. The entry tail reads 'والله أعلم أنه "
                          "مضاف إليه' — served-copy anomaly (an uncorrected copy; "
                          "expected 'مضاف عن أبيه'); stored verbatim, flagged.",
             "source": evaluator_src("najashi", "Rijal al-Najashi (Islamic "
                                                "Publications Institute ed., tahqiq "
                                                "Zanjani), entry [٦٨٠], p260")},
        ],
        "verbatim_grounding": grounding(["najashi_ali_verdict", "najashi_ali_ijaza"]),
        "note": "chain leg 1 of h_006-074_imami (as the sanad reads).",
    },
    {
        "id": "n_ibrahim_ibn_hashim_al_qummi",
        "names": ["إبراهيم بن هاشم القمي", "Ibrahim b. Hashim al-Qummi"],
        "kunya": "أبو إسحاق",
        "nisba": "القمي (أصله كوفي، انتقل إلى قم)",
        "death_range": {"note": "no death year stated in the stored Najashi entry "
                                "[١٨] — left empty"},
        "candidate_identities": [
            {"identity_label": "إبراهيم بن هاشم أبو إسحاق القمي (father per Najashi)",
             "status": "resolved_same",
             "evidence": "the Kafi sanad names the leg only 'عَنْ أَبِيهِ' (unnamed "
                         "father after 'علي بن إبراهيم') — Najashi [٦٨٠] titles "
                         "'Ali as 'b. Ibrahim b. HASHIM'; Najashi [١٨] entry: "
                         "'إبراهيم بن هاشم أبو إسحاق القمي' with the ijaza chain "
                         "'حدثنا علي بن إبراهيم بن هاشم عن أبيه إبراهيم بها' — "
                         "convergence pins the father."},
            {"identity_label": "legacy enrichment label 'ibrahim_ibn_ali_al_qummi' "
                               "(father named as Ibrahim b. 'Ali)",
             "status": "resolved_different",
             "evidence": "no stored text names the father as Ibrahim b. 'Ali; "
                         "Najashi's entries name 'Ali as 'b. Ibrahim b. Hashim' and "
                         "the father as 'إبراهيم'. The legacy label came from the "
                         "memory-based (unverified_recall) enrichment and is "
                         "superseded by the stored text."},
        ],
        "evaluations": [
            {"evaluator": "najashi",
             "verdict": "descriptive only — NO explicit thiqa verdict in the stored "
                        "entry (no verdict invented)",
             "reasoning": "verbatim Najashi [١٨]: 'إبراهيم بن هاشم أبو إسحاق القمي "
                          "أصله كوفي ، انتقل إلى قم ، قال أبو عمرو الكشي : « تلميذ "
                          "يونس بن عبد الرحمن من أصحاب الرضا [ عليه السلام ] » ، هذا "
                          "قول الكشي ، وفيه نظر ، وأصحابنا يقولون : أول من نشر حديث "
                          "الكوفيين بقم هو.' — al-Najashi even marks al-Kashshi's "
                          "claim 'وفيه نظر'. A composite Imami verdict (e.g. from "
                          "Mu'jam Rijal al-Hadith) is NOT stored.",
             "source": evaluator_src("najashi", "Rijal al-Najashi, entry [١٨], p16")},
        ],
        "verbatim_grounding": grounding(["najashi_ibrahim_head",
                                         "najashi_ibrahim_ijaza"]),
        "note": "chain leg 2 of h_006-074_imami ('عن أبيه').",
    },
    {
        "id": "n_ibn_abi_umayr",
        "names": ["محمد بن أبي عمير (as spelled by Najashi's entry title)",
                  "Ibn Abi 'Umayr"],
        "kunya": "أبو محمد (classical reading, NOT in the served entry; the served "
                 "opening reads أبو أحمد) — recorded as unresolved",
        "nisba": "الجمحي (classical reading, NOT in the served entry) — unresolved",
        "death_range": {"ah_start": 217, "ah_end": 217, "certainty": "exact"},
        "candidate_identities": [
            {"identity_label": "محمد بن عمر بن أبي عمير الجمحي أبو محمد (the "
                               "classical identification: 94 books, jailed under "
                               "Harun/Ma'mun, d. 217)",
             "status": "unresolved",
             "evidence": "Najashi [٨٨٧] BODY matches this biography verbatim ('صنف "
                         "محمد بن أبي عمير أربعة وتسعين كتاب'؛ the jail stories؛ "
                         "'مات محمد بن أبي عمير سنة سبع عشرة ومائتين'؛ 'حدثنا علي "
                         "بن إبراهيم ، عن أبيه ، عن ابن أبي عمير بجميع كتبه' — the "
                         "Al-Kafi compiler's own carry!) — BUT the served entry "
                         "OPENING reads 'محمد بن أبي عمير زياد بن عيسى أبو أحمد "
                         "الازدي من موالي المهلب بن أبي صفرة' and the Tusi serving "
                         "contains no clean 'محمد بن عمر بن أبي عمير' main-text "
                         "entry; the host marks the copy 'نسخة غير مصححة' — the "
                         "ism/identity is NOT pinned by stored text, so the schema "
                         "forbids the merge."},
            {"identity_label": "محمد بن أبي عمير زياد بن عيسى أبو أحمد الأزدي "
                               "(companion of al-Kazim and al-Rida per the served "
                               "opening)",
             "status": "unresolved",
             "evidence": "same served entry [٨٨٧] opening — elements of both "
                         "persons coexist in the uncorrected copy."},
        ],
        "evaluations": [
            {"evaluator": "najashi",
             "verdict": "no explicit thiqa verdict in the served entry body (no "
                        "verdict invented)",
             "reasoning": "verbatim Najashi [٨٨٧] as served: 'جيل القدر عظيم "
                          "المنزلة فينا وعند المخالفين' (honour-language) + the "
                          "ijaza/carrier chains + books list + death 217; the "
                          "served opening contradiction is flagged above.",
             "source": evaluator_src("najashi", "Rijal al-Najashi, entry [٨٨٧], "
                                                "pp326-327")},
        ],
        "verbatim_grounding": grounding(["najashi_887_opening", "najashi_887_books",
                                         "najashi_887_death", "najashi_887_carry"]),
        "note": "chain leg 3 of h_006-074_imami ('عن ابن أبي عمير').",
    },
    {
        "id": "n_hisham_ibn_salim",
        "names": ["هشام بن سليم (Kafi chain spelling)",
                  "هشام بن سالم (Najashi/Tusi serving spelling)"],
        "nisba": "الجواليقي (Najashi/Tusi spelling) — the classical الجوهري form is "
                 "NOT in the stored text",
        "death_range": {"note": "no death year stated in the stored Najashi/Tusi "
                                "entries — left empty"},
        "candidate_identities": [
            {"identity_label": "هشام بن سالم الجواليقي الجعفي مولاهم كوفي أبو محمد "
                               "(وقيل أبو الحكم)",
             "status": "unresolved",
             "evidence": "Najashi [١١٦٥]: 'هشام بن سالم الجواليقي مولى بشر بن مروان "
                         "أبو الحكم ، كان من سبي الجوزجان ، روى عن أبي عبد الله وأبي "
                         "الحسن عليهما السلام ، ثقة ثقة' + Tusi Sadiq-chapter #17 "
                         "and Kazim-chapter #2 (spelling سالم) — but the Kafi chain "
                         "spells سليم and Najashi's 'مولى بشر بن مروان' differs from "
                         "the classical 'مولى بني جعفر' attribution; the two "
                         "spellings are NOT merged (schema rule)."},
            {"identity_label": "هشام بن سليم الجوهري مولى بني جعفر (the spelling "
                               "form matching the Kafi chain)",
             "status": "unresolved",
             "evidence": "chain spelling in h_006-074_imami text_ar; no stored rijal "
                         "entry under this exact spelling — identity question left "
                         "open, never adjudicated."},
        ],
        "evaluations": [
            {"evaluator": "najashi",
             "verdict": "ثقة ثقة (for the سالم-الجواليقي candidate, verbatim)",
             "reasoning": "verbatim Najashi [١١٦٥] (see candidate evidence); 'له كتاب "
                          "يرويه جماعة... وكتابه الحج ، وكتابه التفسير ، وكتابه "
                          "المعراج' + carried by 'ابن أبي عمير عنه بكتابه'.",
             "source": evaluator_src("najashi", "Rijal al-Najashi, entry [١١٦٥], "
                                                "p434")},
            {"evaluator": "tusi",
             "verdict": "no verdict in the Tusi main-text entries (terse entries); "
                        "editorial apparatus note recorded as apparatus ONLY",
             "reasoning": "verbatim Tusi Sadiq-chapter #17: '17 * (هشام) * بن سالم "
                          "الجوالبقي الجعفي [3] مولاهم كوفى ابومحمد.' (the serving "
                          "writes الجوالبقي — serving anomaly vs Najashi's "
                          "الجواليقي, stored verbatim) and Kazim-chapter #2: '2 * "
                          "(هشام) * بن سالم.' The serving's EDITORIAL footnote [3] "
                          "(apparatus, NOT al-Tusi's words) collates: Fihrist 'قال "
                          "له أصل'; Najashi 'ثقة'; Kashshi praise — recorded for "
                          "traceability, never presented as al-Tusi's verdict.",
             "source": evaluator_src("tusi", "Rijal al-Tusi (eshia 86760 serving), "
                                             "Sadiq-chapter p329 #17 + "
                                             "Kazim-chapter p363 #2")},
        ],
        "verbatim_grounding": grounding(["najashi_hisham", "tusi_hisham_sadiq",
                                         "tusi_hisham_kazim"]),
        "note": "chain leg 4 of h_006-074_imami ('عن هشام بن سليم').",
    },
    {
        "id": "n_abu_ayyub_al_khazzaz",
        "names": ["أبو أيوب الخزاز (Kafi chain laqab)"],
        "nisba": "الخزاز (chain); stored entries never use this laqab — unresolved",
        "death_range": {"note": "no death year stated in the stored Najashi/Tusi "
                                "entries — left empty"},
        "candidate_identities": [
            {"identity_label": "أبو أيوب المدني (Najashi kunya-chapter entry [١٢٣٢])",
             "status": "unresolved",
             "evidence": "Najashi [١٢٣٢] is the only أبو أيوب entry in the stored "
                         "Najashi text: 'أبو أيوب المدني قال ابن نوح : حدثنا محمد "
                         "بن علي بن هشام قال : حدثنا علي بن محمد ما جيلويه بكتاب أبي "
                         "أيوب المدني.' — the entry gives no ism and never uses the "
                         "laqab الخزاز; identification with the chain leg NOT pinned."},
            {"identity_label": "إبراهيم بن عثمان اليماني (Tusi Kazim-chapter #1)",
             "status": "unresolved",
             "evidence": "Tusi p342: '1 * (ابراهيم) * بن عثمان اليمانى، له كتاب روى عن "
                         "أبى جعفر وأبى عبدالله (عليهما السلام) ايضا.' — the ism "
                         "Ibrahim fits a أبو أيوب kunya but the kunya/laqab never "
                         "appear in the stored entry; NOT merged."},
        ],
        "evaluations": [
            {"evaluator": "najashi",
             "verdict": "no verdict in the stored entry (a single carrier-chain "
                        "citation)",
             "reasoning": "verbatim Najashi [١٢٣٢] (see above).",
             "source": evaluator_src("najashi", "Rijal al-Najashi, entry [١٢٣٢], "
                                                "p455")},
            {"evaluator": "tusi",
             "verdict": "no verdict in the Tusi main-text entry (descriptive only)",
             "reasoning": "verbatim Tusi Kazim-chapter #1 (see above).",
             "source": evaluator_src("tusi", "Rijal al-Tusi (eshia 86760 serving), "
                                             "Kazim-chapter p342 #1")},
        ],
        "verbatim_grounding": grounding(["najashi_abu_ayyub", "tusi_ibrahim_kazim"]),
        "note": "chain leg 5 of h_006-074_imami ('عن أبي أيوب الخزاز').",
    },
    {
        "id": "n_abu_basir",
        "names": ["أبو بصير (Kafi chain kunya)"],
        "kunya": "أبو بصير",
        "nisba": "الأسدي (for the primary candidate, per Najashi/Tusi)",
        "death_range": {"ah_start": 150, "ah_end": 150, "certainty": "exact"},
        "candidate_identities": [
            {"identity_label": "يحيى بن القاسم [أبي القاسم] الأسدي أبو بصير (وقيل "
                               "أبو محمد؛ يعرف بأبي نصير per the Tusi serving)",
             "status": "unresolved",
             "evidence": "Najashi [١١٨٧]: 'يحيى بن القاسم أبو بصير الاسدي ، وقيل : أبو "
                         "محمد ، ثقة ، وجيه ، روى عن أبي جعفر وأبي عبد الله عليهما "
                         "السلام ، وقيل يحيى بن أبي القاسم ، واسم أبي القاسم إسحاق' + "
                         "'ومات أبو بصير سنة خمسين ومائة' + Tusi Sadiq-chapter #9 + "
                         "Kazim-chapter #18 — the stored texts pin THIS man's "
                         "identity and verdicts, but do NOT pin that he is the Abu "
                         "Basir of THIS chain (the corpus knows multiple Abu Basirs; "
                         "the chain leg sits between أبو أيوب الخزاز and Imam "
                         "al-Sadiq) — unresolved per schema."},
        ],
        "evaluations": [
            {"evaluator": "najashi",
             "verdict": "ثقة ، وجيه (verbatim, for the يحيى بن القاسم candidate)",
             "reasoning": "verbatim Najashi [١١٨٧]; 'له كتاب يوم وليلة'; death 150 AH.",
             "source": evaluator_src("najashi", "Rijal al-Najashi, entry [١١٨٧], "
                                                "p441")},
            {"evaluator": "tusi",
             "verdict": "no verdict in the Tusi main-text entries (descriptive)",
             "reasoning": "verbatim Tusi Sadiq-chapter #9: '9 * (يحيى) * بن القاسم "
                          "ابومحمد يعرف بابي نصير [4] الاسدي مولاهم كوى. تابعي مات "
                          "سنة خمسين ومائة بعد أبى عبدالله (عليه السلام) .' + "
                          "Kazim-chapter #18: '18 * (يحيى) * بن أبي القاسم يكى أبا "
                          "بصير [3] .' — the serving's editorial footnote [4] notes "
                          "the أبو بصير reading 'في بعض النسخ' (apparatus, NOT "
                          "al-Tusi's words).",
             "source": evaluator_src("tusi", "Rijal al-Tusi (eshia 86760 serving), "
                                             "Sadiq-chapter p333 #9 + "
                                             "Kazim-chapter p364 #18")},
        ],
        "verbatim_grounding": grounding(["najashi_yahya", "najashi_yahya_death",
                                         "tusi_yahya_sadiq", "tusi_yahya_kazim"]),
        "note": "chain leg 6 of h_006-074_imami ('عن أبي بصير'); the matn authority "
                "Imam Ja'far al-Sadiq is a matn ref, not an evaluated transmitter.",
    },
]

SUNNI_ISNAD = ["n_ismail_ibn_abd_allah_al_asbahi",
               "n_abd_al_hamid_ibn_abd_allah_al_asbahi",
               "n_ibn_abi_dhib",
               "n_said_ibn_abi_said_al_maqburi",
               "n_abu_hurayrah"]
IMAMI_ISNAD = ["n_ali_ibn_ibrahim_al_qummi", "n_ibrahim_ibn_hashim_al_qummi",
               "n_ibn_abi_umayr", "n_hisham_ibn_salim", "n_abu_ayyub_al_khazzaz",
               "n_abu_basir", "imam_jafar_al_sadiq (matn authority, per chain in text_ar)"]


def main() -> None:
    # 0) sanity: every quote substring of its substrate (G2-discipline)
    for r in RECORDS:
        for g in r["verbatim_grounding"]:
            sub = ROOT / g["substrate"]
            if g["quote_ar"] not in sub.read_text(encoding="utf-8"):
                sys.exit(f"FAIL: {r['id']}: quote {g['quote_key']} not verbatim")
    print(f"verbatim grounding: {sum(len(r['verbatim_grounding']) for r in RECORDS)} "
          f"quotes verified against {len(SUB)} sha-pinned substrates")

    # 1) narrators.jsonl
    narr_schema = json.loads((SCHEMA_DIR / "narrator.schema.json").read_text())
    lines = [l for l in NARRATORS.read_text(encoding="utf-8").splitlines() if l.strip()]
    existing_ids = {json.loads(l)["id"] for l in lines}
    out = []
    replaced = False
    for line in lines:
        rid = json.loads(line)["id"]
        if rid == "n_abu_hurayrah_candidate":
            replaced = True
            continue  # replaced by grounded n_abu_hurayrah
        if rid in {r["id"] for r in RECORDS}:
            continue  # refresh path if re-run
        out.append(line)
    if not replaced and "n_abu_hurayrah" not in existing_ids:
        sys.exit("FAIL: neither n_abu_hurayrah_candidate nor n_abu_hurayrah found in "
                 "data/narrators.jsonl")
    for rec in RECORDS:
        try:
            jsonschema.validate(rec, narr_schema)
        except jsonschema.ValidationError as e:
            sys.exit(f"FAIL: narrator {rec['id']} schema-invalid: {e.message[:150]}")
        out.append(json.dumps(rec, ensure_ascii=False))
    NARRATORS.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"narrators.jsonl: n_abu_hurayrah_candidate replaced by "
          f"n_abu_hurayrah; {len(RECORDS)} grounded records written")

    # 2) hadith.jsonl isnad updates
    had_schema = json.loads((SCHEMA_DIR / "hadith.schema.json").read_text())
    lines = [l for l in HADITH.read_text(encoding="utf-8").splitlines() if l.strip()]
    out, n_done = [], 0
    for line in lines:
        rec = json.loads(line)
        if rec["id"] == "h_006-074_sunni":
            rec["isnad"] = SUNNI_ISNAD
            rec["grounding_note"] = rec["grounding_note"].replace(
                "Rijal evaluation remains unresolved until Tahdhib al-Kamal/Taqrib "
                "text is ingested.",
                "Rijal evaluation: per-narrator biographical verdicts grounded "
                "2026-11-28 from stored rijal substrates (see data/narrators.jsonl "
                "and data/audits.jsonl); the composite chain determination remains "
                "unresolved (hadith-specific takhrij not stored).")
            rijal_grading = {
                "evaluator": "rijaal_biographical_evaluations (grounded 2026-11-28)",
                "verdict": "per-narrator classical verdicts grounded in stored rijal "
                           "substrates; composite chain determination unresolved",
                "reasoning": "Abu Hurayrah: الصحابي الجليل (Taqrib 8426); Ibn Abi "
                             "Dhi'b: ثقة فقيه فاضل من السابعة (Taqrib 6082; Ibn "
                             "Ma'in ثقة per Kamal 5408); Sa'id b. Abi Sa'id al-Maqburi: "
                             "ثقة من الثالثة with pre-death ikhlat noted (Taqrib 2321; "
                             "Tahdhib al-Tahdhib); 'Abd al-Hamid b. 'Abd Allah b. "
                             "Uways: ثقة من التاسعة (Taqrib 3767) / mixed-positive "
                             "(Tahdhib al-Tahdhib); Isma'il b. 'Abd Allah b. Uways "
                             "al-Asbahi: صدوق أخطأ في أحاديث من حفظه من العاشرة "
                             "(Taqrib 460) with MIXED collated verdicts (Kamal 459: "
                             "Ahmad/Ibn Ma'in 'لا بأس به' vs Yahya 'ضعيفان/مخلط/"
                             "يسرقان الحديث' — Ibn 'Adi's balance noted). Whether "
                             "3350's transmission path predates the noted defects is "
                             "NOT determinable from the stored biographical entries.",
                "source": "raw/sources/rijal_taqrib_al_tahdhib/"
                          "rijal_entries_rijal_taqrib_al_tahdhib.txt (sha "
                          f"{sub_sha('taqrib')[:12]}…); "
                          "raw/sources/rijal_tahdhib_al_kamal/"
                          "rijal_entries_rijal_tahdhib_al_kamal.txt (sha "
                          f"{sub_sha('kamal')[:12]}…); "
                          "raw/sources/rijal_tahdhib_al_tahdhib/"
                          "rijal_entries_rijal_tahdhib_al_tahdhib.txt (sha "
                          f"{sub_sha('tahdhib')[:12]}…)",
            }
            rec["grading"] = [g for g in rec.get("grading", [])
                              if g.get("evaluator") != rijal_grading["evaluator"]]
            rec["grading"].append(rijal_grading)
        elif rec["id"] == "h_006-074_imami":
            rec["isnad"] = IMAMI_ISNAD
            rijal_note = (
                " RIJAL UPDATE 2026-11-28: per-narrator verdicts grounded from "
                "Najashi [٦٨٠]/[١٨]/[٨٨٧]/[١١٦٥]/[١١٨٧]/[١٢٣٢] + Tusi serving "
                "entries; the father leg corrected from the legacy label "
                "'ibrahim_ibn_ali_al_qummi' to إبراهيم بن هاشم per Najashi [١٨] "
                "(see data/narrators.jsonl n_ibrahim_ibn_hashim_al_qummi); "
                "composite determination unresolved (Mu'jam Rijal al-Hadith et al. "
                "not ingested).")
            note = rec["grounding_note"]
            while rijal_note.strip() in note:
                note = note.replace(rijal_note.strip(), "").replace("  ", " ")
            rec["grounding_note"] = note.rstrip() + rijal_note
        else:
            out.append(line)
            continue
        try:
            jsonschema.validate(rec, had_schema)
        except jsonschema.ValidationError as e:
            sys.exit(f"FAIL: hadith {rec['id']} schema-invalid: {e.message[:150]}")
        out.append(json.dumps(rec, ensure_ascii=False))
        n_done += 1
    HADITH.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"hadith.jsonl: isnad arrays grounded on {n_done} records")

    # 3) audits.jsonl refresh
    aud_schema = json.loads((SCHEMA_DIR / "audit.schema.json").read_text())
    lines = [l for l in AUDITS.read_text(encoding="utf-8").splitlines() if l.strip()]
    out, done = [], set()
    for line in lines:
        rec = json.loads(line)
        tgt = rec.get("target")

        # (a) fix matn_claims[].type to schema enum; move legacy marker to type_note
        TYPE_FIX = {
            "h_006-074_sunni": ("eschatological",
                                "legacy_summary (memory-based, unverified_recall "
                                "origin) — origin marker moved here; claim content "
                                "type per schema enum"),
            "h_006-074_imami": ("doctrinal",
                                "legacy_summary (memory-based, unverified_recall "
                                "origin) — origin marker moved here"),
            "h_006-074_imami_qummi_carry": ("doctrinal", None),
        }
        for mc in rec.get("matn_claims", []):
            t = mc.get("type", "")
            if t not in ("empirical_historical", "linguistic", "doctrinal",
                         "legal_ethical", "ghayb", "eschatological"):
                if tgt == "h_006-074_sunni":
                    fixed, note = TYPE_FIX["h_006-074_sunni"]
                elif tgt == "h_006-074_imami_qummi_carry":
                    fixed, note = TYPE_FIX["h_006-074_imami_qummi_carry"]
                else:
                    # Kafi grounded birth narrative vs legacy kinship claim
                    if "558" in mc.get("text", "") or "astrologer" in mc.get("text", ""):
                        fixed = "empirical_historical"
                        note = ("contains ghayb elements (Nimrud's dream) — audited "
                                "under the ghayb rule: transmission & internal "
                                "coherence only, never historical truth")
                    else:
                        fixed, note = TYPE_FIX["h_006-074_imami"]
                mc["type_note"] = note or mc.get("type_note")
                mc["type"] = fixed

        # (b) isnad_checks refresh
        sc = rec.get("isnad_checks", {}).get("per_criteria_set", [])
        for c in sc:
            cs = c.get("criteria_set")
            # normalize the schema's typo'd key ' rijal_sources' (leading space):
            # drop any no-space duplicate, keep the schema-defined key only
            if "rijal_sources" in c:
                legacy = c.pop("rijal_sources")
                c.setdefault(" rijal_sources", legacy)
            if tgt == "h_006-074_sunni":
                if cs == "sunni_classical":
                    c["result"] = "unresolved"
                    c["why"] = ("per-narrator biographical verdicts GROUNDED "
                                "2026-11-28 verbatim from stored rijal substrates "
                                "(Taqrib 8426/460/3767/2321/6082 + Tahdhib al-Kamal "
                                "459/5408 + Tahdhib al-Tahdhib, all sha-pinned; see "
                                "data/narrators.jsonl) — composite pass/fail NOT "
                                "concluded: hadith-specific takhrij (error/confusion "
                                "timing vs this hadith's transmission path) is not "
                                "stored")
                    c["narrator_refs"] = SUNNI_ISNAD
                    c[" rijal_sources"] = SUNNI_SRC
                elif cs == "imami_classical":
                    c["why"] = ("Imami-criteria evaluation of the SUNNI chain's "
                                "narrators requires Imami rijal verdicts on them "
                                "(not stored; the fetched Najashi/Tusi entries cover "
                                "only the Al-Kafi 558 chain)")
            elif tgt == "h_006-074_imami":
                if cs == "imami_classical":
                    c["result"] = "unresolved"
                    c["why"] = ("5 of 6 legs' biographical verdicts GROUNDED "
                                "2026-11-28 verbatim (Najashi [٦٨٠],[١٨],[٨٨٧],"
                                "[١١٦٥],[١١٨٧],[١٢٣٢] + Tusi serving entries; see "
                                "data/narrators.jsonl) — father leg identity "
                                "corrected from the legacy label 'ibrahim_ibn_ali_"
                                "al_qummi' to إبراهيم بن هاشم per Najashi [١٨] "
                                "(resolved_different recorded); identity questions "
                                "on ابن أبي عمير / هشام بن سليم(سالم) / أبو أيوب "
                                "الخزاز / أبو بصير chain-leg PINNING recorded as "
                                "UNRESOLVED candidates (never merged); Najashi "
                                "carries no explicit verdict for إبراهيم بن هاشم "
                                "himself; composite determination NOT concluded "
                                "(Mu'jam Rijal al-Hadith / Mir'at al-'Uqul et al. "
                                "not ingested)")
                    c["narrator_refs"] = IMAMI_ISNAD
                    c[" rijal_sources"] = IMAMI_SRC
                elif cs == "sunni_classical":
                    c["why"] = ("stored Sunni rijal (Taqrib/Tahdhib al-Kamal/"
                                "Tahdhib al-Tahdhib) covers only the Bukhari-3350 "
                                "chain; the Al-Kafi chain narrators' Sunni-criteria "
                                "verdicts are not ingested")
            # matn claim transmission-check detail update
            for mc in rec.get("matn_claims", []):
                for chk in mc.get("checks", []):
                    if chk.get("check", "").startswith("transmission_only"):
                        d = chk.get("detail", "")
                        if "EVALUATION still requires stored rijal sources" in d:
                            chk["detail"] = d.replace(
                                "EVALUATION still requires stored rijal sources "
                                "(Tahdhib al-Kamal/Taqrib/Mizan) — not ingested",
                                "per-narrator biographical verdicts grounded "
                                "2026-11-28 (see narrators.jsonl + isnad_checks); "
                                "composite transmission determination not concluded "
                                "(hadith-specific takhrij not stored)").replace(
                                "EVALUATION still requires stored rijal sources "
                                "(Tahdhib al-Kamal/Taqrib/Mu'jam Rijal al-Hadith/"
                                "Najashi/Tusi) — none ingested",
                                "per-narrator biographical verdicts grounded "
                                "2026-11-28 (see narrators.jsonl + isnad_checks); "
                                "composite transmission determination not concluded "
                                "(hadith-specific takhrij + composite Imami "
                                "verdicts not stored)")
            g = rec.get("grounding", {})
            if g:
                g["rijal_update"] = ("2026-11-28: per-narrator biographical verdicts "
                                     "grounded from stored rijal substrates; composite "
                                     "determinations remain unresolved (ghayb rule)")
        out.append(json.dumps(rec, ensure_ascii=False))
        done.add(tgt)
    for tgt in ("h_006-074_sunni", "h_006-074_imami"):
        if tgt not in done:
            sys.exit(f"FAIL: audit record for {tgt} not found")
    # validate every audit record against the schema
    for rec in (json.loads(l) for l in out):
        try:
            jsonschema.validate(rec, aud_schema)
        except jsonschema.ValidationError as e:
            sys.exit(f"FAIL: audit {rec.get('target')} schema-invalid: "
                     f"{e.message[:150]} (at {list(e.absolute_path)[:5]})")
    AUDITS.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("audits.jsonl: isnad_checks grounded; matn_claims types fixed to schema "
          "enum; all records validate against audit.schema.json")


if __name__ == "__main__":
    main()
