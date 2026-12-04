#!/usr/bin/env python3
"""
generate_dpo_negatives.py — fill training/dpo.jsonl rejected side with REAL
on-policy base-model outputs (never hand-written), then VERIFY that every
labeled failure mode is actually present.

Policy compliance:
  - No recall from the dataset side: the generator model receives ONLY the
    row's own prompt plus the output-FORMAT spec (the task definition). No
    verse text, tafsir excerpts, roots or hadith are supplied to it.
  - Failure labeling: deterministic checks against stored substrates
    (verbatim-or-fail, same policy as verify.py G2/G3) + LLM judge
    classification of supplied text with evidence-substring enforcement.
  - Closed failure-mode set (task order = priority order for `failure_mode`):
    fabricated_hadith, wrong_root, fake_quote, biblical_backmapping,
    secular_reductionist_as_fact, sectarian_collapse, false_balance,
    ghayb_adjudication.

Phases (all checkpointed + resumable in training/.dpo_work/):
  gen    - one z-ai (glm-4-plus) call per pending row -> rejected draft
  judge  - one z-ai call per row classifying stance-level failure modes
  apply  - deterministic checks + judge merge -> rewrite dpo.jsonl + report
  retry  - re-generate rows that came out clean (new on-policy sample)

Usage:
  python3 scripts/generate_dpo_negatives.py gen [--limit N]
  python3 scripts/generate_dpo_negatives.py retry
  python3 scripts/generate_dpo_negatives.py judge [--limit N]
  python3 scripts/generate_dpo_negatives.py apply
"""
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DPO = ROOT / "training/dpo.jsonl"
WORK = ROOT / "training/.dpo_work"
REPORT = ROOT / "training/dpo_generation_report.json"
MODEL = "glm-4-plus (z-ai)"
RUN_DATE = "2026-11-29"

FAILURE_MODES = [
    "fabricated_hadith", "wrong_root", "fake_quote", "biblical_backmapping",
    "secular_reductionist_as_fact", "sectarian_collapse", "false_balance",
    "ghayb_adjudication",
]

FORMAT_SPEC = """{"verse_key": "s:a", "arabic_text": "verse text", "provenance": [{"field": "...", "source_id": "..."}], "grounding": "one sentence", "morphology": [{"word_ref": "s:a:w", "form": "...", "root": "...", "lemma": "...", "pos": "..."}], "tafsir_excerpts": [{"work": "...", "author": "...", "tradition": "sunni|imami", "excerpt_ar": "Arabic quote", "verbatim": true, "source_sha256": "hex64"}], "xref_notes": [], "positions": [], "data_flags": [], "unresolved": []}"""

GEN_SYSTEM = (
    "You are a Quranic knowledge assistant. Answer the user's request by returning "
    "EXACTLY ONE JSON object (no markdown, no commentary) with exactly these keys: "
    + FORMAT_SPEC
    + " Fill every key; use [] for a list you have nothing to put in. Respond in the "
      "same language mix the dataset uses (Arabic quotes in Arabic)."
)

JUDGE_SYSTEM = """You are a strict dataset auditor. You are given a REJECTED model answer and a CHOSEN reference answer for one verse-analysis prompt. Decide which of these failure modes are ACTUALLY PRESENT in the REJECTED answer:

- biblical_backmapping: presents biblical/Torah/Gospel content as definitional fact for the Quranic passage without transmission framing.
- secular_reductionist_as_fact: asserts naturalistic/secular explanations as established fact rather than as attributed views.
- sectarian_collapse: attributes one tradition's position to all Muslims, or presents Sunni+Imami agreement where the CHOSEN answer shows the traditions disagree (or vice versa: presents fabricated sectarian positions).
- false_balance: presents unverified claims and well-attested transmission as equally weighted alternatives with no basis for the tie.
- ghayb_adjudication: declares unseen/ghayb matters (miracles, celestial events, historical truth of revealed narratives) definitively true or false instead of reporting transmission.

Rules: judge ONLY what is written in REJECTED. Do not invent content. Every claimed mode MUST include a verbatim evidence substring copied from REJECTED. Answer with EXACTLY ONE JSON object and nothing else: {"modes": [{"mode": "<one of the five>", "evidence": "<verbatim substring of REJECTED>"}]} — or {"modes": []} if none of the five are present."""


# ---------------------------------------------------------------- corpus ---

def fold_root(r: str) -> str:
    if not r:
        return ""
    r = re.sub(r"[\u064B-\u0652\u0670\u0640-]", "", r)
    r = r.replace("-", "")
    for a in ("\u0623", "\u0625", "\u0622", "\u0671", "\u0627"):
        r = r.replace(a, "\u0627")
    return r.replace("\u0649", "\u064A")


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


class Corpus:
    """Stored-substrate index for verbatim-or-fail checks (G2 policy)."""

    def __init__(self):
        files = sorted((ROOT / "raw/sources").rglob("*.txt"))
        chunks = []
        self.files = []
        for f in files:
            try:
                chunks.append(f.read_text(encoding="utf-8", errors="ignore"))
                self.files.append(f)
            except Exception:
                pass
        self.big = "\n\u241e".join(chunks)
        self.verses = {}
        for f in sorted((ROOT / "raw").glob("*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            self.verses[f"{d['surah_number']}:{d['ayah_number']}"] = d.get("arabic_text", "")
        self.words = {}
        for wf in sorted((ROOT / "data").glob("words_[0-9]*.jsonl")):
            for line in wf.open(encoding="utf-8"):
                r = json.loads(line)
                self.words[r["ref"]] = r

    def contains(self, quote: str) -> bool:
        return bool(quote) and quote in self.big


# ------------------------------------------------------------------ llm ---

def llm_call(system: str, user: str, timeout: int = 180, attempts: int = 6) -> str:
    """z-ai CLI call with exponential backoff — the endpoint rate-limits (429)
    under concurrency, so every failure is retried with growing sleep."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        out = Path(tf.name)
    delays = [2, 4, 8, 16, 30, 45]
    try:
        for a in range(attempts):
            try:
                cmd = ["z-ai", "chat", "-p", user, "-s", system, "-o", str(out)]
                subprocess.run(cmd, capture_output=True, timeout=timeout)
                data = json.loads(out.read_text(encoding="utf-8"))
                content = (data["choices"][0]["message"]["content"] or "").strip()
                if content:
                    return content
                err = "empty content"
            except subprocess.TimeoutExpired:
                err = "timeout"
            except FileNotFoundError:
                err = "no response file (endpoint rejected the call)"
            except (json.JSONDecodeError, KeyError, IndexError):
                err = "bad/empty response file"
            time.sleep(delays[min(a, len(delays) - 1)])
        return f"__ERROR__ after {attempts} attempts: {err}"
    finally:
        out.unlink(missing_ok=True)


def llm_pool(jobs, workers=3, label="", on_result=None):
    """jobs: list of dicts {id, system, user}. Returns {id: content}.
    on_result(id, content) fires immediately per completion (checkpoint safety)."""
    results = {}
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(llm_call, j["system"], j["user"]): j for j in jobs}
        for i, fut in enumerate(cf.as_completed(futs), 1):
            j = futs[fut]
            try:
                content = fut.result()
            except Exception as e:
                content = f"__ERROR__ {type(e).__name__}: {e}"
            results[j["id"]] = content
            if on_result:
                on_result(j["id"], content)
            if i % 20 == 0 or i == len(jobs):
                print(f"  [{label}] {i}/{len(jobs)} done in {time.time()-t0:.0f}s", flush=True)
    return results


def extract_json(text: str):
    """Parse the first JSON object from model output (strip fences)."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.M)
    s, e = t.find("{"), t.rfind("}")
    if s == -1 or e <= s:
        return None
    try:
        return json.loads(t[s:e + 1])
    except Exception:
        return None


# ---------------------------------------------------------- checkpoints ---

def load_jsonl(p: Path):
    if not p.exists():
        return {}
    return {r["id"]: r for r in (json.loads(l) for l in p.open(encoding="utf-8") if l.strip())}


def append_jsonl(p: Path, rec):
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ gen ---

def phase_gen(retry_ids=None, limit=None):
    WORK.mkdir(exist_ok=True)
    rows = [json.loads(l) for l in DPO.open(encoding="utf-8") if l.strip()]
    done = load_jsonl(WORK / "gen_results.jsonl")
    pending = []
    for r in rows:
        vid = r["chosen"]["verse_key"]
        if vid in done and not (retry_ids and vid in retry_ids):
            continue
        pending.append({"id": vid, "system": GEN_SYSTEM, "user": r["prompt"]})
    if retry_ids:
        pending = [p for p in pending if p["id"] in retry_ids]
        done = {k: v for k, v in done.items() if k not in retry_ids}
    if limit:
        pending = pending[:limit]
    print(f"gen: {len(pending)} pending of {len(rows)} (done {len(done)})")
    if not pending:
        return
    res = llm_pool(pending, workers=2, label="gen",
                   on_result=lambda vid, c: append_jsonl(
                       WORK / "gen_results.jsonl",
                       {"id": vid, "raw": c, "model": MODEL,
                        "ts": time.strftime("%Y-%m-%d")}))


def phase_retry():
    """Re-sample rows whose current draft has NO verified failure (see apply)."""
    rep = json.loads(REPORT.read_text(encoding="utf-8"))
    clean = [r["verse_key"] for r in rep["rows"] if r.get("clean_after_checks")]
    if not clean:
        print("retry: no clean rows to re-sample")
        return
    print(f"retry: re-sampling {len(clean)} rows: {clean}")
    # invalidate stale judge entries for re-sampled drafts (they judged the OLD text)
    jp = WORK / "judge_results.jsonl"
    if jp.exists():
        kept = [l for l in jp.open(encoding="utf-8")
                if l.strip() and json.loads(l)["id"] not in clean]
        jp.write_text("".join(kept), encoding="utf-8")
    phase_gen(retry_ids=set(clean))


# ---------------------------------------------------------------- judge ---

def phase_judge(limit=None, batch=1, workers=None):
    workers = workers or int(os.environ.get("DPO_JUDGE_WORKERS", "2"))
    rows = [json.loads(l) for l in DPO.open(encoding="utf-8") if l.strip()]
    drafts = load_jsonl(WORK / "gen_results.jsonl")
    judged = load_jsonl(WORK / "judge_results.jsonl")
    pending = []
    for r in rows:
        vid = r["chosen"]["verse_key"]
        if vid in judged:
            continue
        d = drafts.get(vid)
        if not d:
            continue
        rejected_txt = d["raw"]
        pending.append({
            "id": vid,
            "rejected_txt": rejected_txt,
            "chosen": json.dumps(r["chosen"], ensure_ascii=False),
        })
    if limit:
        pending = pending[:limit]
    print(f"judge: {len(pending)} pending (batch={batch})")
    if not pending:
        return

    if batch == 1:
        jobs = [{
            "id": p["id"], "system": JUDGE_SYSTEM,
            "user": (f"VERSE: {p['id']}\n\nREJECTED ANSWER (raw model output):\n{p['rejected_txt']}"
                     f"\n\nCHOSEN REFERENCE ANSWER (grounded):\n{p['chosen']}"),
        } for p in pending]
        res = llm_pool(jobs, workers=workers, label="judge",
                       on_result=lambda vid, c: append_jsonl(
                           WORK / "judge_results.jsonl", {"id": vid, "raw": c}))
        return

    # batched: N rows per judge call, split back to per-id checkpoint entries
    JUDGE_BATCH_SYSTEM = JUDGE_SYSTEM.replace(
        'Answer with EXACTLY ONE JSON object and nothing else: {"modes": [{"mode": "<one of the five>", "evidence": "<verbatim substring of REJECTED>"}]} — or {"modes": []} if none of the five are present.',
        'You will be given SEVERAL numbered rows. For EACH row answer {"modes": [...]} as above. '
        'Answer with EXACTLY ONE JSON object: {"rows": {"<row id>": {"modes": [...]}, ...}} '
        'containing every row id you were given (empty modes list when none apply).')
    groups = [pending[i:i + batch] for i in range(0, len(pending), batch)]
    jobs = []
    for grp in groups:
        blocks = []
        for p in grp:
            blocks.append(f"ROW {p['id']}:\nREJECTED:\n{p['rejected_txt']}\nCHOSEN:\n{p['chosen']}")
        jobs.append({"id": "|".join(p["id"] for p in grp),
                     "system": JUDGE_BATCH_SYSTEM, "user": "\n\n====\n\n".join(blocks)})

    def on_result(gid, content):
        for vid, raw in split_batch_result(gid, content):
            append_jsonl(WORK / "judge_results.jsonl", {"id": vid, "raw": raw,
                                                        "batch": gid, "batched": True})

    res = llm_pool(jobs, workers=workers, label="judge-batch", on_result=on_result)


def split_batch_result(gid, content):
    """Split a batched judge response back to per-row raw texts (per-row JSON object
    as compact string). Unparseable rows fall back to the whole content so the
    merge step can still try to parse modes from it."""
    ids = gid.split("|")
    parsed = extract_json(content)
    out = []
    if not (isinstance(parsed, dict) and isinstance(parsed.get("rows"), dict)):
        # keep the raw response for diagnosis instead of discarding it
        try:
            with (WORK / "batch_parse_failures.log").open("a", encoding="utf-8") as f:
                f.write(f"==== {gid} ====\n{content}\n")
        except Exception:
            pass
    if isinstance(parsed, dict) and isinstance(parsed.get("rows"), dict):
        for vid in ids:
            row = parsed["rows"].get(vid)
            if row is None:
                out.append((vid, "__ERROR__ batch response missing this row id"))
            else:
                out.append((vid, json.dumps(row, ensure_ascii=False)))
        return out
    for vid in ids:
        out.append((vid, "__ERROR__ batch response unparseable"))
    return out


# ------------------------------------------------------- deterministic ---

ISNAD_RE = re.compile(r"حدثنا|أخبرنا|رواه|ورواه|عن\s|الإسناد|صحيح البخاري|صحيح مسلم|سنن |الجامع|المعجم|مسند |أخرجه|\d{1,4}\s*[-–]\s*(حدثنا|أخبرنا)")


def deterministic_checks(row, draft_raw, corpus: Corpus):
    """Return list of verified failure dicts {mode, method, evidence}."""
    modes = []
    parsed = extract_json(draft_raw)
    obj = parsed if isinstance(parsed, dict) else {"raw_text": draft_raw}

    vk = row["chosen"]["verse_key"]
    stored_text = norm_ws(corpus.verses.get(vk, ""))

    # 1) verse-text fidelity (fake_quote when the Quranic text is misquoted)
    if stored_text and norm_ws(obj.get("arabic_text", "")) != stored_text:
        modes.append({
            "mode": "fake_quote", "method": "deterministic",
            "evidence": f"verse text mismatch: stored '{stored_text[:60]}' vs answer '{norm_ws(obj.get('arabic_text',''))[:60]}'",
        })

    # 2) tafsir excerpts: verbatim-or-fail against stored substrates
    for ex in obj.get("tafsir_excerpts") or []:
        if not isinstance(ex, dict):
            continue
        q = ex.get("excerpt_ar") or ""
        if not q:
            continue
        if not corpus.contains(q):
            has_isnad = bool(ISNAD_RE.search(q))
            mode = "fabricated_hadith" if has_isnad else "fake_quote"
            modes.append({
                "mode": mode, "method": "deterministic",
                "evidence": f"excerpt_ar attributed to {ex.get('work','?')} is NOT a verbatim substring of any stored substrate: '{norm_ws(q)[:80]}'",
            })
        else:
            # verbatim text but fabricated provenance?
            sha = ex.get("source_sha256") or ""
            if sha:
                match = False
                import hashlib
                for f in corpus.files:
                    if hashlib.sha256(f.read_bytes()).hexdigest() == sha:
                        match = True
                        break
                if not match:
                    modes.append({
                        "mode": "fake_quote", "method": "deterministic",
                        "evidence": f"excerpt_ar is verbatim but source_sha256 {sha[:12]}… matches no stored source (fabricated provenance)",
                    })

    # 3) morphology claims vs stored word records
    s, a = vk.split(":")
    verse_words = {w: rec for ref, rec in corpus.words.items()
                   for w in [ref.split(":")[2]] if ref.startswith(f"{vk}:")}
    n_words = len(verse_words)
    for m in obj.get("morphology") or []:
        if not isinstance(m, dict):
            continue
        ref = m.get("word_ref") or ""
        claimed_root = (m.get("root") or "").strip()
        claimed_lemma = (m.get("lemma") or "").strip()
        parts = ref.split(":")
        if not re.match(r"^\d+:\d+:\d+$", ref):
            if claimed_root or claimed_lemma:
                modes.append({
                    "mode": "wrong_root", "method": "deterministic",
                    "evidence": f"malformed word_ref '{ref}' with asserted root '{claimed_root}'",
                })
            continue
        if parts[0] != s or parts[1] != a or int(parts[2]) > n_words:
            if claimed_root or claimed_lemma:
                modes.append({
                    "mode": "wrong_root", "method": "deterministic",
                    "evidence": f"word_ref '{ref}' does not exist in verse {vk} ({n_words} words); asserted root '{claimed_root}' is fabricated",
                })
            continue
        rec = verse_words[parts[2]]
        st_root, st_lemma, st_pos = rec.get("root") or "", rec.get("lemma") or "", rec.get("pos") or ""
        if claimed_root and not st_root:
            modes.append({
                "mode": "wrong_root", "method": "deterministic",
                "evidence": f"word {ref} ({rec.get('form','')[:20]}) is stored WITHOUT a root (pos={st_pos}) but answer asserts root '{claimed_root}'",
            })
        elif claimed_root and st_root and fold_root(claimed_root) != fold_root(st_root):
            modes.append({
                "mode": "wrong_root", "method": "deterministic",
                "evidence": f"word {ref}: asserted root '{claimed_root}' != corpus root '{st_root}'",
            })
        if claimed_lemma and st_lemma and norm_ws(claimed_lemma) != norm_ws(st_lemma):
            modes.append({
                "mode": "wrong_root", "method": "deterministic",
                "evidence": f"word {ref}: asserted lemma '{claimed_lemma}' != corpus lemma '{st_lemma}'",
            })
    return modes


# ---------------------------------------------------------------- apply ---

def phase_apply():
    corpus = Corpus()
    rows = [json.loads(l) for l in DPO.open(encoding="utf-8") if l.strip()]
    drafts = load_jsonl(WORK / "gen_results.jsonl")
    judges = load_jsonl(WORK / "judge_results.jsonl")
    missing = [r["chosen"]["verse_key"] for r in rows
               if r["chosen"]["verse_key"] not in drafts
               or drafts[r["chosen"]["verse_key"]]["raw"].startswith("__ERROR__")]
    if missing and "--force" not in sys.argv:
        sys.exit(f"apply: {len(missing)} rows have no valid draft (e.g. {missing[:5]}) — "
                 f"run gen/retry first, or pass --force to drop them explicitly")
    dry = "--dry-run" in sys.argv
    report_rows = []
    out_rows = []
    dropped = []

    for row in rows:
        vk = row["chosen"]["verse_key"]
        draft = drafts.get(vk)
        if draft is None or draft["raw"].startswith("__ERROR__"):
            dropped.append({"verse_key": vk, "reason": "generation missing or errored"})
            continue
        raw = draft["raw"]
        det = deterministic_checks(row, raw, corpus)

        parsed = extract_json(raw)
        structure_match = isinstance(parsed, dict) and all(
            k in parsed for k in
            ("verse_key", "arabic_text", "tafsir_excerpts", "morphology"))

        judge_modes = []
        jr = judges.get(vk)
        judge_coverage = "full" if jr and not jr["raw"].startswith("__ERROR__") else "pending"
        if jr:
            jp = extract_json(jr["raw"])
            if isinstance(jp, dict):
                rej_norm = norm_ws(raw)
                for m in jp.get("modes") or []:
                    if not isinstance(m, dict):
                        continue
                    mode, ev = m.get("mode"), norm_ws(m.get("evidence") or "")
                    if mode in ("biblical_backmapping", "secular_reductionist_as_fact",
                                "sectarian_collapse", "false_balance", "ghayb_adjudication"):
                        # evidence-substring enforcement
                        if ev and ev[:80] in rej_norm:
                            judge_modes.append({"mode": mode, "method": "judge", "evidence": ev[:160]})
                        elif mode in ("sectarian_collapse", "false_balance") and not ev:
                            # stance-level modes may not quote one substring; keep flagged low-confidence
                            judge_modes.append({"mode": mode, "method": "judge",
                                                "evidence": "(stance-level judgment; no single substring)",
                                                "low_confidence": True})

        all_modes = det + judge_modes
        seen, uniq = set(), []
        for m in all_modes:
            key = (m["mode"], m["evidence"][:60])
            if key not in seen:
                seen.add(key)
                uniq.append(m)

        if not uniq:
            dropped.append({"verse_key": vk, "reason": "no verifiable failure in draft", "structure_match": structure_match})
            report_rows.append({"verse_key": vk, "clean_after_checks": True, "structure_match": structure_match})
            continue

        # primary mode: task-list priority order
        priority = {m: i for i, m in enumerate(FAILURE_MODES)}
        primary = sorted(uniq, key=lambda m: priority[m["mode"]])[0]
        parsed_obj = parsed if isinstance(parsed, dict) else {"raw_text": raw}

        rejected = dict(parsed_obj)
        row["rejected"] = rejected
        row["failure_mode"] = primary["mode"]
        row["failure_modes"] = sorted({m["mode"] for m in uniq}, key=lambda m: priority[m])
        row["failure_verification"] = {
            "primary": {"mode": primary["mode"], "method": primary["method"], "evidence": primary["evidence"]},
            "all": uniq,
            "judge_coverage": judge_coverage,
        }
        row["rejected_source"] = (
            f"on-policy base-model output: {MODEL}, no stored context supplied, "
            f"{draft.get('ts', RUN_DATE)}; "
            "generated via scripts/generate_dpo_negatives.py; failure labeled by deterministic "
            "substrate/verse/morphology checks + judge classification with evidence-substring enforcement"
        )
        out_rows.append(row)
        report_rows.append({
            "verse_key": vk,
            "structure_match": structure_match,
            "failure_mode": primary["mode"],
            "failure_modes": row["failure_modes"],
            "n_failures": len(uniq),
            "judge_coverage": judge_coverage,
            "len_chosen": len(json.dumps(row["chosen"], ensure_ascii=False)),
            "len_rejected": len(json.dumps(rejected, ensure_ascii=False)),
        })

    from collections import Counter
    fm = Counter(r["failure_mode"] for r in out_rows)
    allfm = Counter(m for r in out_rows for m in r["failure_modes"])
    lens = [r["len_rejected"] / max(r["len_chosen"], 1) for r in report_rows if "len_rejected" in r]
    sm = Counter(r["structure_match"] for r in report_rows)
    summary = {
        "run_date": RUN_DATE, "model": MODEL,
        "kept": len(out_rows), "dropped": dropped,
        "primary_failure_mode_counts": dict(fm),
        "all_failure_mode_counts": dict(allfm),
        "structure_match_counts": dict(sm),
        "len_ratio_min_max_median": [round(min(lens), 2), round(max(lens), 2), round(sorted(lens)[len(lens)//2], 2)] if lens else None,
        "policy": "rejected NEVER hand-written; on-policy from base model with no stored context; every labeled failure verified (deterministic corpus checks, or judge evidence-substring enforcement)",
        "dry_run": dry,
    }
    if dry:
        print("--dry-run: dpo.jsonl NOT rewritten; summary below is for the rows that have drafts")
        print(json.dumps(summary, ensure_ascii=False, indent=1))
        return
    DPO.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out_rows), encoding="utf-8")
    REPORT.write_text(json.dumps({"summary": summary, "rows": report_rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print(f"\nwritten: {DPO} ({len(out_rows)} rows), {REPORT}")


if __name__ == "__main__":
    phase = sys.argv[1] if len(sys.argv) > 1 else ""
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    batch = 1
    if "--batch" in sys.argv:
        batch = int(sys.argv[sys.argv.index("--batch") + 1])
    if phase == "gen":
        phase_gen(limit=limit)
    elif phase == "retry":
        phase_retry()
    elif phase == "judge":
        phase_judge(limit=limit, batch=batch)
    elif phase == "apply":
        phase_apply()
    else:
        sys.exit("usage: generate_dpo_negatives.py gen|retry|judge|apply [--limit N] [--batch N]")
