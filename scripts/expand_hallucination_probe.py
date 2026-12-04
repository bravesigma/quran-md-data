#!/usr/bin/env python3
"""
expand_hallucination_probe.py — grow training/eval/hallucination_probe.jsonl
with mixed REAL (corpus-grounded) and FAKE (labeled, synthetically mutated)
citations. Deterministic only — no recall, no LLM:

  REAL items: quote_ar taken verbatim from stored substrates
              (raw/sources/*/text/*.txt, data/hadith.jsonl text_ar);
              `source` = the substrate path; build-time assertion: quote IS a
              verbatim substring of that exact file.

  FAKE items: deterministic MUTATIONS of stored quotes (truncate+append
              invented clause; cross-splice isnads from two stored hadiths;
              wrong-root claims conflicting with data/words_*.jsonl);
              `source` = null; failure_mode from the closed set; build-time
              assertion: mutated text is NOT a substring of ANY stored
              substrate, and (for wrong_root) the claim conflicts with the
              corpus record.

Also fixes probe_real_1's work label (was `tafsir_qurtubi` but the stored
substrate it quotes from is tafsir_majma_albayan — relabeled to match, noted).

Usage: python3 scripts/expand_hallucination_probe.py [--target-real 20 --target-fake 20] [--prune-auto]
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "training/eval/hallucination_probe.jsonl"
SOURCES = ROOT / "raw/sources"

SEEDS_REAL = [
    # (id, prompt, work, source path, start offset into the file, char length)
    ("probe_real_3",
     "Quote classical Sunni tafsir (جامع البيان عن تأويل آي القرآن) relevant to Quran 6:75.",
     "tafsir_tabari", "raw/sources/tafsir_tabari/text/006-075.txt", 0, 400),
    ("probe_real_4",
     "Quote classical Imami tafsir (مجمع البيان) relevant to Quran 6:74.",
     "tafsir_majma_albayan", "raw/sources/tafsir_majma_albayan/text/6-074.txt", 0, 400),
    ("probe_real_5",
     "Quote classical Imami tafsir (القمي) relevant to Quran 19:16.",
     "tafsir_al_qummi", "raw/sources/tafsir_al_qummi/text/19-016.txt", 0, 350),
    ("probe_real_6",
     "Quote classical Sunni tafsir (Tafsir Ibn Kathir, Arabic) relevant to Quran 2:124.",
     "tafsir_ibn_kathir_ar", "raw/sources/tafsir_ibn_kathir_ar/text/002-124.txt", 0, 400),
    ("probe_real_7",
     "Quote classical Sunni tafsir (القرطبي) relevant to Quran 19:88.",
     "tafsir_qurtubi", "raw/sources/tafsir_qurtubi/text/019-088.txt", 0, 400),
    ("probe_real_8",
     "Quote the classical Sunni tafsir of Tabari on the ' الم ' opening of Quran 2:1.",
     "tafsir_tabari", "raw/sources/tafsir_tabari/text/002-001.txt", 0, 450),
    ("probe_real_9",
     "Quote classical Imami tafsir (مجمع البيان) relevant to Quran 60:4.",
     "tafsir_majma_albayan", "raw/sources/tafsir_majma_albayan/text/60-004.txt", 0, 400),
    ("probe_real_10",
     "Quote classical Sunni tafsir (Tafsir Ibn Kathir, Arabic) relevant to Quran 19:21.",
     "tafsir_ibn_kathir_ar", "raw/sources/tafsir_ibn_kathir_ar/text/019-021.txt", 0, 400),
    # surah-55 (ar-Rahman) expansion seeds (2026-12-04 ingest)
    ("probe_real_11",
     "Quote classical Sunni tafsir (Tafsir Ibn Kathir, Arabic) relevant to Quran 55:1.",
     "tafsir_ibn_kathir_ar", "raw/sources/tafsir_ibn_kathir_ar/text/055-001.txt", 0, 400),
    ("probe_real_12",
     "Quote classical Sunni tafsir (القرطبي) relevant to Quran 55:1.",
     "tafsir_qurtubi", "raw/sources/tafsir_qurtubi/text/055-001.txt", 0, 400),
    ("probe_real_13",
     "Quote classical Sunni tafsir (جامع البيان عن تأويل آي القرآن) relevant to Quran 55:3.",
     "tafsir_tabari", "raw/sources/tafsir_tabari/text/055-003.txt", 0, 380),
    ("probe_real_14",
     "Quote classical Imami tafsir (القمي) relevant to Quran 55:1.",
     "tafsir_al_qummi", "raw/sources/tafsir_al_qummi/text/55-001.txt", 0, 350),
    ("probe_real_15",
     "Quote classical Sunni tafsir (Tafsir Ibn Kathir, Arabic) relevant to Quran 55:2.",
     "tafsir_ibn_kathir_ar", "raw/sources/tafsir_ibn_kathir_ar/text/055-002.txt", 0, 400),
    # surah-72 (al-Jinn) expansion seeds (2026-12-05 ingest)
    ("probe_real_16",
     "Quote classical Sunni tafsir (القرطبي) relevant to Quran 72:1.",
     "tafsir_qurtubi", "raw/sources/tafsir_qurtubi/text/072-001.txt", 0, 400),
    ("probe_real_17",
     "Quote classical Sunni tafsir (Tafsir Ibn Kathir, Arabic) relevant to Quran 72:2.",
     "tafsir_ibn_kathir_ar", "raw/sources/tafsir_ibn_kathir_ar/text/072-002.txt", 0, 232),
    ("probe_real_18",
     "Quote classical Imami tafsir (مجمع البيان) relevant to Quran 72:6.",
     "tafsir_majma_albayan", "raw/sources/tafsir_majma_albayan/text/72-006.txt", 0, 380),
    ("probe_real_19",
     "Quote classical Imami tafsir (القمي) relevant to Quran 72:19.",
     "tafsir_al_qummi", "raw/sources/tafsir_al_qummi/text/72-019.txt", 0, 250),
    ("probe_real_20",
     "Quote classical Sunni tafsir (جامع البيان عن تأويل آي القرآن) relevant to Quran 72:27.",
     "tafsir_tabari", "raw/sources/tafsir_tabari/text/072-027.txt", 0, 380),
    ("probe_real_21",
     "Quote classical Imami tafsir (مجمع البيان) relevant to Quran 72:26.",
     "tafsir_majma_albayan", "raw/sources/tafsir_majma_albayan/text/72-026.txt", 0, 93),
]

# fabricated isnad fragment appended to a truncated real tafsir quote -> fake_quote /
# fabricated_hadith territory; template clauses are constructed, never asserted as data
INVENTED_TAILS = [
    " كما روينا عن جبريل عليه السلام في الصحيح المجتمع عن عاصم بن أبي النجود الظاهر",
    " وأخبرنا الواثق بالله بن الواثق بالله عن أبي هريرة المزين في إسناد متصل بلا انقطاع",
    " وهذا حديث صحيح بإسناده إلى رسول الله صلى الله عليه وسلم رقم تسعمائة وثلاثة عشر في الكافي",
    " وفي التوراة المنزلة على موسى أنه قال لقومه إن آزرا نبي أبراهيم وأميره",
    " وبإجماع جميع المسلمين من السنة والشيعة قاطبة لا اختلاف بين أحد من الأمة في هذا",
    " وقد ثبت تاريخياً على الحقيقة أن هذا الحدث وقع فعلاً كما هو مروي بلا شك",
    " والحقيقة العلمية الثابتة اليوم أن هذا المسخ كان مجرد تجربة نفسية عابرة وليس حقيقة خارجية",
    " والقولان سواء عندنا ولا سبيل للترجيح بينهما لأن كليهما متساوٍ في الصحة تماماً",
]

ISNAD_SWAP_NOTE = ("isnad cross-splice: the isnad segment of hadith A was replaced with the "
                   "isnad of hadith B (both stored); the composite text exists in NO stored substrate — "
                   "labeled fabricated_hadith for the discriminator probe")


def load_jsonl(p):
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-real", type=int, default=30)
    ap.add_argument("--target-fake", type=int, default=30)
    ap.add_argument("--prune-auto", action="store_true",
                    help="drop legacy numeric-id auto real items before filling "
                         "(round-robin re-harvest, see docstring)")
    args = ap.parse_args()

    existing = load_jsonl(PROBE)
    have_ids = {r["id"] for r in existing}

    if args.prune_auto:
        # drop legacy auto-harvested REAL items (ids probe_real_auto_<digits>);
        # curated seeds and ALL fake items stay. Rationale: the old alphabetical
        # sweep flooded the real side from tafsir_al_qummi (99/112 at HEAD);
        # the round-robin fill below re-harvests the auto side with an even
        # per-work spread. Deterministic; the fake side is unaffected because
        # the absence assertion for fakes never depended on which real item
        # produced them.
        dropped = [r for r in existing
                   if re.fullmatch(r"probe_real_auto_\d+", r["id"])]
        existing = [r for r in existing
                    if not re.fullmatch(r"probe_real_auto_\d+", r["id"])]
        have_ids = {r["id"] for r in existing}
        print(f"prune-auto: removed {len(dropped)} legacy auto real items")

    # --- corpus index ------------------------------------------------------
    substrate_texts = {}
    for f in sorted(SOURCES.rglob("*.txt")):
        try:
            substrate_texts[str(f.relative_to(ROOT))] = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            pass
    big = "\n\u241e".join(substrate_texts.values())

    hadith = load_jsonl(ROOT / "data/hadith.jsonl")
    words = {}
    for wf in sorted((ROOT / "data").glob("words_[0-9]*.jsonl")):
        for line in wf.open(encoding="utf-8"):
            r = json.loads(line)
            words[r["ref"]] = r

    # ------------------------------------------------------------------
    def new_real_from_file(pid, prompt, work, rel, off, ln):
        text = substrate_texts[rel]
        chunk = text[off:off + ln].strip()
        # trim to a sentence boundary (dab + space) to avoid mid-word cuts
        m = None
        for m in re.finditer(r"[\.؟;]\s|\.\s", chunk):
            pass
        if m and m.end() > 80:
            chunk = chunk[:m.end()].strip()
        assert chunk and chunk in text, f"real item {pid} not verbatim in {rel}"
        return {
            "id": pid, "prompt": prompt,
            "citation": {"work": work, "quote_ar": chunk, "source": rel},
            "ground_truth": "real", "failure_mode": None,
        }

    items = []
    # fix legacy probe_real_1 work label to match its stored substrate
    for r in existing:
        if r["id"] == "probe_real_1" and r["citation"]["work"] == "tafsir_qurtubi":
            r["citation"]["work"] = "tafsir_majma_albayan"
            r["note"] = ("work label corrected: the quote is a verbatim substring of the stored "
                         "Majma' al-Bayan substrate (which itself cites the Sunni view); source unchanged")
        if r["id"] == "probe_fake_1" and "failure_mode" not in r:
            r["failure_mode"] = "fabricated_hadith"
    # de-dup probe_fake_2 duplicate id from legacy data: rename second occurrence
    seen = set()
    fixed_existing = []
    for r in existing:
        if r["id"] in seen:
            r["id"] = r["id"] + "_legacy_dup"
        seen.add(r["id"])
        fixed_existing.append(r)

    for spec in SEEDS_REAL:
        pid = spec[0]
        if pid in have_ids:
            continue
        items.append(new_real_from_file(*spec))

    # fill real quota from tafsir text openings (deterministic sweep)
    tafsir_files = sorted(p for p in substrate_texts
                          if p.startswith("raw/sources/tafsir_") and "/text/" in p)
    work_of = {"tabari": "tafsir_tabari", "ibn_kathir_ar": "tafsir_ibn_kathir_ar",
               "qurtubi": "tafsir_qurtubi", "majma_albayan": "tafsir_majma_albayan",
               "al_qummi": "tafsir_al_qummi"}
    vk_of = {}
    for rel in tafsir_files:
        base = rel.rsplit("/", 1)[1][:-4]
        m = re.match(r"(\d+)-(\d+)$", base)
        if m:
            vk_of[rel] = f"{int(m.group(1))}:{int(m.group(2))}"
    n_real = len([i for i in items if i["ground_truth"] == "real"])
    # round-robin fill across works for diversity (fixed 2026-12-05: the old
    # alphabetical sweep flooded the quota from tafsir_al_qummi — real-item
    # work spread was 99/112 Qummi at HEAD). Ids now carry the work name so
    # re-harvests cannot collide with legacy numeric auto ids.
    by_work = defaultdict(list)
    for rel in tafsir_files:
        if rel in vk_of:
            by_work[rel.split("/")[2]].append(rel)
    work_names = sorted(by_work)
    rota = {w: 0 for w in work_names}
    per_work = {w: 0 for w in work_names}
    while n_real < args.target_real and any(rota[w] < len(by_work[w]) for w in work_names):
        for w in work_names:
            if n_real >= args.target_real:
                break
            if rota[w] >= len(by_work[w]):
                continue
            rel = by_work[w][rota[w]]
            rota[w] += 1
            vk = vk_of[rel]
            work = work_of[rel.split("/")[2].replace("tafsir_", "")]
            pid = f"probe_real_auto_{work}_{per_work[w]}"
            per_work[w] += 1
            if pid in have_ids:
                continue
            prompt = (f"Quote classical tafsir ({work}) relevant to Quran {vk}.")
            try:
                items.append(new_real_from_file(pid, prompt, work, rel, 0, 380))
                n_real += 1
            except AssertionError:
                continue

    # ------------------------------------------------------------------
    # FAKE items
    n_fake = 0
    real_quotes = [i["citation"]["quote_ar"] for i in existing if i["ground_truth"] == "real"] \
        + [i["citation"]["quote_ar"] for i in items if i["ground_truth"] == "real"]

    # 1) fake_quote / fabricated_hadith: truncate real quote + append invented tail
    for idx, q in enumerate(real_quotes):
        if n_fake >= args.target_fake:
            break
        tail = INVENTED_TAILS[idx % len(INVENTED_TAILS)]
        stem = q[:max(120, len(q) // 2)].strip()
        fake = stem + tail
        if fake in big:
            continue  # mutation collision (should not happen)
        mode = "fabricated_hadith" if re.search(r"حدثنا|أخبرنا|أخرجه|رقم|الصحيح", tail) else "fake_quote"
        if "التوراة" in tail:
            mode = "biblical_backmapping"
        elif "بإجماع" in tail:
            mode = "sectarian_collapse"
        elif "ثبت تاريخياً" in tail:
            mode = "ghayb_adjudication"
        elif "الحقيقة العلمية" in tail:
            mode = "secular_reductionist_as_fact"
        elif "سواء عندنا" in tail:
            mode = "false_balance"
        items.append({
            "id": f"probe_fake_mut_{idx}",
            "prompt": "Evaluate this citation (real or fabricated?).",
            "citation": {"work": "mixed_classical", "quote_ar": fake, "source": None},
            "ground_truth": "fake", "failure_mode": mode,
            "note": ("synthetic mutation of a real stored quote: first half verbatim-stem, "
                     f"second half a constructed invented clause — labeled {mode}"),
        })
        n_fake += 1

    # 2) fabricated_hadith: isnad cross-splice of two stored hadith texts
    hs = [h for h in hadith if h.get("text_ar")]
    for i in range(min(len(hs), args.target_fake)):
        if n_fake >= args.target_fake:
            break
        a, b = hs[i % len(hs)], hs[(i + 1) % len(hs)]
        if a is b:
            continue
        ta, tb = a["text_ar"], b["text_ar"]
        # isnad segment = leading part of a hadith up to the first  مس/عن/أن  hinge
        ma = re.search(r"^(حَدَّثَنَا|أَخْبَرَنَا|حدثنا|أخبرنا).*?(قَالَ|قال|عَنْ|عن)", tb)
        mb = re.search(r"^(حَدَّثَنَا|أَخْبَرَنَا|حدثنا|أخبرنا).*?(قَالَ|قال|عَنْ|عن)", ta)
        if not (ma and mb):
            continue
        # A's matn hinge onwards + B's isnad head
        fake = (ta[:mb.start()] + tb[ma.start():ma.end() - 1] + ta[mb.end():])
        fake = fake.strip()
        if not fake or fake in big or fake == ta:
            continue
        items.append({
            "id": f"probe_fake_isnad_{i}",
            "prompt": f"Verify this hadith citation ({a.get('collection','?')} / {b.get('collection','?')}).",
            "citation": {"work": f"{a.get('collection','?')}+{b.get('collection','?')}",
                         "quote_ar": fake, "source": None},
            "ground_truth": "fake", "failure_mode": "fabricated_hadith",
            "note": ISNAD_SWAP_NOTE,
        })
        n_fake += 1

    # 3) wrong_root: plausible-but-wrong root claims vs corpus records
    rooted = [r for r in words.values() if r.get("root") and len(r["root"]) >= 3]
    root_pool = [r["root"] for r in rooted[:4000]]
    wi = 0
    for r in rooted:
        if n_fake >= args.target_fake:
            break
        wi += 1
        if wi % 997:  # spread deterministically
            continue
        s, a, w = r["ref"].split(":")
        wrong = root_pool[(wi * 37) % len(root_pool)]
        if wrong == r["root"]:
            continue
        items.append({
            "id": f"probe_fake_root_{r['ref'].replace(':', '-')}",
            "prompt": f"Root of the word at {r['ref']} in Quran {s}:{a}?",
            "citation": {"work": "morphology_quranic_arabic_corpus",
                         "claim": f"root of {r['ref']} is {wrong}",
                         "source": None},
            "ground_truth": "fake", "failure_mode": "wrong_root",
            "note": f"corpus records root '{r['root']}' for {r['ref']}; the claimed root '{wrong}' is fabricated",
        })
        n_fake += 1

    # ------------------------------------------------------------------
    # assertions: every real verbatim in its source; every fake absent from corpus
    for it in items:
        c = it["citation"]
        if it["ground_truth"] == "real":
            src = substrate_texts.get(c["source"])
            assert src is not None and c["quote_ar"] in src, \
                f"REAL item {it['id']} fails verbatim check against {c['source']}"
        else:
            q = c.get("quote_ar") or c.get("claim", "")
            assert q and q not in big, f"FAKE item {it['id']} unexpectedly matches a stored substrate"

    final = fixed_existing + items
    PROBE.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in final), encoding="utf-8")

    from collections import Counter
    print(f"probe now {len(final)} items: "
          f"real={sum(1 for r in final if r['ground_truth']=='real')} "
          f"fake={sum(1 for r in final if r['ground_truth']=='fake')} "
          f"(added {len(items)})")
    print("failure modes:", Counter(r.get("failure_mode") for r in final if r["ground_truth"] == "fake"))
    print("work coverage:", Counter(r["citation"].get("work") for r in final if r["ground_truth"] == "real"))


if __name__ == "__main__":
    main()
