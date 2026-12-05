#!/usr/bin/env python3
"""
Phase 4c (Imami gap recovery): recover Tafsir al-Qummi ayat that the
edition's own TOC lists as pericopes but the text-anchor matcher could not
anchor, using the SAME merged-segment fallback that fetch_al_mizan_eshia.py
established for short/unmatchable ayahs (documented honest flag).

Why this is legitimate (no recall, no guessing):
  - Eligibility is bounded by the edition's OWN TOC: only verses whose
    extraction_report flag says "TOC lists a pericope" are candidates. The
    TOC (eshia out-of-range digital pages 400/457) is a deterministic,
    sha256-anchored artifact of this exact print — it is the edition's own
    claim about which verses it comments on, not our inference.
  - Verses with NO TOC pericope stay honestly uncovered: the work has real
    gaps (early hadith-tafsir) and we never invent coverage for them.
  - The window is cut at real text anchors in AYAH-NUMBER order, exactly
    like fetch_al_mizan_eshia.segment_surah's merged path (precedent
    commit a464557 / c19cd1e). Guards: end<=start inversion -> next anchor
    in blob order; start refined to the verse's own folded-text occurrence
    (>=10 folded chars, pure string matching) when one exists in the window.
  - quote_ar stays a verbatim substring of the stored per-verse file (G2),
    and G1 citation checks / G4-G6 run unchanged at ingest time.
  - Every recovered unit carries an honest merged flag: the ayah itself is
    never re-quoted in-span; attribution rides on the edition's own TOC
    pericope apparatus.

Run AFTER fetch_qummi_eshia.py (needs cached pages + substrate + report).
Then rerun ingest_qummi.py (idempotent replace semantics per work).

Usage:
  recover_qummi_merged.py --dry-run   # print per-surah recovery counts only
  recover_qummi_merged.py             # write segment files + update report
"""
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_qummi_eshia import (  # noqa: E402
    TEXT, OUT, load_pericopes, scan_anchors, tanzil_index,
    ingested_targets, mfold, fold_with_map,
)

ROOT = Path(__file__).resolve().parent.parent
REPORT = OUT / "extraction_report.json"
PAGE_MARK = re.compile(r"### PAGE \d+:\d+\n?")

MERGED_FLAG = (
    "short/unmatchable ayah; segment merged with neighboring verse "
    "discussion (detection limit); attribution rides on the edition's own "
    "TOC pericope apparatus (deterministic, string-matching only); quote "
    "verbatim from substrate"
)

# segments shorter than this are not useful windows (would only repeat the
# page separator); those verses stay honestly skipped
MIN_SEG_CHARS = 60


def find_folded_start(text: str, needle_folded: str):
    """Find needle (already mfold'ed) inside text via folded coordinates
    mapped back to raw coordinates. Same grounding class as the anchor
    matcher (pure string matching, mapping only)."""
    if len(needle_folded) < 10:
        return None
    folded, imap = fold_with_map(text)
    pos = folded.find(needle_folded)
    if pos < 0 or pos >= len(imap):
        return None
    return imap[pos]


def main(dry_run: bool):
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    tz = tanzil_index()
    pericopes = load_pericopes(cache_only=True)
    targets = ingested_targets()

    by_surah = {}
    for pc in pericopes:
        by_surah.setdefault(pc["surah"], []).append(pc)

    summary = []
    total_recovered = 0
    total_kept_gap = 0

    for S, ayat in sorted(targets.items()):
        rep_s = report["surahs"].get(str(S))
        if not rep_s:
            continue
        blob_file = TEXT / f"{S}_pages.txt"
        if not blob_file.exists():
            continue
        blob = blob_file.read_text(encoding="utf-8")
        flat = scan_anchors(blob, S, tz)
        pcs = by_surah.get(S, [])
        n_ok = 0
        n_kept = 0
        for v in rep_s["verses"]:
            if v.get("emit"):
                continue
            flag = v.get("flag") or ""
            if "TOC lists a pericope" not in flag:
                n_kept += 1
                continue
            a = int(v["ref"].split(":")[1])
            # double-confirm the TOC really carries a pericope covering a
            if not any(pc["a"] <= a <= pc["b"] for pc in pcs):
                n_kept += 1
                continue
            prev = [f for f in flat if f[1] < a]
            # start at the FIRST occurrence of the nearest anchored ayah
            # below a (ayah-number nearest, then earliest position) —
            # min-position alone would reach back to the surah head on
            # long surahs and swallow a hundred ayat of commentary
            if prev:
                near_a = max(f[1] for f in prev)
                start = min(f[0] for f in prev if f[1] == near_a)
            else:
                start = 0
            # end at the first anchor of a LATER ayah that is positioned
            # after start AND leaves a usable window; anchors of different
            # ayat can sit adjacent inside one group quote, so a plain
            # "next position" would collapse the window to a few chars
            nxt = sorted(f[0] for f in flat if f[1] > a and f[0] > start)
            end = len(blob)
            for p in nxt:
                if p - start >= MIN_SEG_CHARS:
                    end = p
                    break
            if end <= start:
                later = [f[0] for f in flat if f[0] > start]
                end = min(later) if later else len(blob)
            window = blob[start:end]
            occ = find_folded_start(window, mfold(tz.get(f"{S}:{a}", "")))
            if occ is not None:
                start = start + occ
                window = blob[start:end]
            seg = PAGE_MARK.sub("\u2033", window).strip()
            if len(seg) < MIN_SEG_CHARS or end <= start:
                n_kept += 1
                continue
            total_recovered += 1
            n_ok += 1
            if not dry_run:
                f = TEXT / f"{S}-{a:03d}.txt"
                f.write_text(seg + "\n", encoding="utf-8")
                v["emit"] = True
                v["method"] = "merged"
                v["flag"] = MERGED_FLAG
                v["segment_chars"] = len(seg)
                v["sha256"] = sha256(f.read_bytes()).hexdigest()
        summary.append(f"surah {S}: recovered {n_ok}, kept honest gap {n_kept}")

    for line in summary:
        print(line)
    print(f"TOTAL: recovered {total_recovered}, kept-honest-gap {total_kept_gap}")
    if not dry_run:
        REPORT.write_text(
            json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
        print("report updated:", REPORT)


if __name__ == "__main__":
    main(dry_run="--dry-run" in sys.argv)
