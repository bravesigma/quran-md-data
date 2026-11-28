#!/usr/bin/env python3
"""
Register the rijal grounding in sources/manifest.json for the 6:74 isnad
evaluation, and append the LICENSE_AUDIT.md addendum + NOTICE.md section.

Five sources touched:
  rijal_al_najashi        (eshia 14028, Islamic Publications Institute, ed. Zanjani)
  rijal_tusi              (eshia 86760)
  rijal_taqrib_al_tahdhib (shamela.ws 8609, Dar al-Rashid, ed. 'Awwama)
  rijal_tahdhib_al_kamal  (shamela.ws 3722, ed. Bashshar 'Awwad Ma'ruf)
  rijal_tahdhib_al_tahdhib (shamela.ws 1293, al-Risala ed.) — NEW manifest entry
    (previously only named inside rijal_tahdhib_al_kamal's summary; it now
    carries its own per-work identity per the one-source-id-per-work policy)

Classification for all five: **use_with_notice** — the classical base texts are
public domain by duration (al-Najashi d. 450 AH, al-Tusi d. 460 AH, al-Mizzi
d. 742 AH, Ibn Hajar d. 852 AH); the digital transcriptions are served by the
two hosts inspected 2026-11-28 (no terms forbidding scholarly extraction, no
explicit license grant). TARGETED entry-level retrieval only (22 entries, 31
pages); NOT bulk; permission requested; removal pledged on host request; the
hosts' AI widgets were not used. Edition tahqiq/footnote apparatus is never
presented as the classical author's words.

Pipeline order: fetch_rijal_entries.py -> THIS -> ground_narrators_rijal.py
              -> verify.py
Idempotent: field-set equality + markers checked before writing.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "sources" / "manifest.json"
AUDIT = ROOT / "docs" / "LICENSE_AUDIT.md"
NOTICE = ROOT / "NOTICE.md"

AUDIT_MARK = "<!-- rijal-addendum-2026-11-28 -->"
NOTICE_MARK = "<!-- rijal-notice-2026-11-28 -->"

def access_block(urls, notes):
    return {
        "method": "programmatic_page_fetch",
        "urls": urls,
        "terms_verified": True,
        "rate_or_key": None,
        "notes": notes,
    }


def lic_block(host_summary, editions_note):
    return {
        "value": "public_domain_underlying_text_transcription_hosted",
        "verified": "legal_analysis",
        "evidence_urls": [],
        "summary": ("Base classical text PD by duration (" + editions_note + "). "
                    "Digital transcription " + host_summary + " Pages inspected "
                    "2026-11-28: no terms forbidding scholarly extraction, no "
                    "explicit license granted -> use_with_notice. The edition's "
                    "tahqiq and footnote apparatus are NOT presented as the "
                    "classical author's words; editorial bracketed variants/inline "
                    "markers inside slices are retained verbatim and flagged."),
    }


SHAMELA_BASE = (
    "acquired from shamela.ws (al-Maktaba al-Shamela); the host itself distributes "
    "the full library for free download (shamela.ws/page/download); footer carries "
    "no terms page; no terms forbidding scholarly extraction, no explicit license "
    "granted."
)
ESHIA_BASE = (
    "acquired from ar.lib.eshia.ir (Madrasat al-Fiqahah library), the free-access "
    "host already classified use_with_notice for books 86854, 12015 and 11005; the "
    "permission letter chain is extended to these two books."
)

ENTRIES_NOTE = (
    "Retrieval scope: TARGETED entry-level only for the 6:74 isnad evaluation "
    "(5 sanad legs of Bukhari 3350 + 6 sanad legs of Al-Kafi 558); 22 biographical "
    "entries / 31 page fetches total across the five rijal sources; NOT bulk; no "
    "collection snapshot; the hosts' AI widgets (translation/summary/i'rab) were "
    "not used; shamela's ajax search used only to locate entry pages."
)

NEW_SOURCE = {
    "id": "rijal_tahdhib_al_tahdhib",
    "category": "rijal",
    "traditions": ["sunni"],
    "title_ar": "تهذيب التهذيب",
    "title_en": "Tahdhib al-Tahdhib (Ibn Hajar's reworking of Tahdhib al-Kamal for "
                "Kutub al-Sitta narrators)",
    "author": "Ibn Hajar al-Asqalani",
    "author_death": "852 AH / 1449 CE",
    "work_class": "classical",
    "license": lic_block(SHAMELA_BASE, "Ibn Hajar d. 852 AH / 1449 CE"),
    "redistribution": {
        "huggingface": "allowed",
        "basis": "use_with_notice: PD base Arabic text via scholarly verbatim "
                 "entry-level extraction from the shamela transcription with "
                 "attribution; permission requested; removal pledged on host "
                 "request; edition apparatus not published as classical text.",
    },
    "access": access_block(
        ["https://shamela.ws/book/1293", "https://shamela.ws/book/1293/712",
         "https://shamela.ws/book/1293/713", "https://shamela.ws/book/1293/1167"],
        "Pages inspected 2026-11-28: no terms forbidding scholarly extraction, no "
        "explicit license granted -> use_with_notice. " + ENTRIES_NOTE),
    "format": "shamela.ws digital library, book 1293 (al-Risala ed., 'Izzat "
              "al-Zibaq/'Adil Murshid); G2-discipline substrate = anchor-verified "
              "entry slices from stored page captures, sha256 sidecar",
    "provenance_plan": {
        "recorded_fields": ["source_id", "edition", "volume", "page", "sha256",
                            "char_offsets", "retrieval_url", "retrieval_date"],
        "retrieval_date": None,
        "sha256": None,
    },
    "planned_use": [
        "Sunni criteria-set biographical evaluations for the Bukhari 3350 isnad "
        "audit ('Abd al-Hamid b. 'Abd Allah b. Uways; Sa'id b. Abi Sa'id al-Maqburi)",
    ],
    "proposed_state": "use",
    "blocking_phases": [],
    "flags": [],
}

PATCHES = {
    "rijal_al_najashi": {
        "access": access_block(
            ["https://ar.lib.eshia.ir/14028",
             "https://ar.lib.eshia.ir/14028/1/16", "https://ar.lib.eshia.ir/14028/1/260",
             "https://ar.lib.eshia.ir/14028/1/326", "https://ar.lib.eshia.ir/14028/1/327",
             "https://ar.lib.eshia.ir/14028/1/434", "https://ar.lib.eshia.ir/14028/1/441",
             "https://ar.lib.eshia.ir/14028/1/455"],
            "Pages inspected 2026-11-28: no terms forbidding scholarly extraction, "
            "no explicit license granted -> use_with_notice. The served copy is "
            "marked 'نسخة غير مصححة' (uncorrected) by the host — anomalies stored "
            "verbatim and flagged. " + ENTRIES_NOTE),
        "license": lic_block(ESHIA_BASE, "al-Najashi d. 450 AH / 1058 CE"),
        "redistribution": {
            "huggingface": "allowed",
            "basis": "use_with_notice: PD base Arabic text via scholarly verbatim "
                     "entry-level extraction from the eshia transcription with "
                     "attribution; permission requested (letter chain extended to "
                     "books 14028 and 86760); removal pledged on host request; "
                     "edition apparatus not published as classical text.",
        },
        "format": "eshia digital library, book 14028 (Islamic Publications Institute "
                  "ed., tahqiq Zanjani); G2-discipline substrate = anchor-verified "
                  "entry slices from stored page captures, sha256 sidecar",
        "flags": ["Served copy 'نسخة غير مصححة': entry [٨٨٧] (محمد بن أبي عمير) opens "
                  "with 'زياد بن عيسى أبو أحمد الازدي' while its body carries the "
                  "classical Ibn Abi 'Umayr biography (94 books, d. 217); stored "
                  "verbatim, identity candidates recorded as unresolved, never "
                  "silently normalized."],
    },
    "rijal_tusi": {
        "access": access_block(
            ["https://ar.lib.eshia.ir/86760",
             "https://ar.lib.eshia.ir/86760/1/329", "https://ar.lib.eshia.ir/86760/1/333",
             "https://ar.lib.eshia.ir/86760/1/342", "https://ar.lib.eshia.ir/86760/1/363",
             "https://ar.lib.eshia.ir/86760/1/364"],
            "Pages inspected 2026-11-28: no terms forbidding scholarly extraction, "
            "no explicit license granted -> use_with_notice. " + ENTRIES_NOTE),
        "license": lic_block(ESHIA_BASE, "al-Tusi d. 460 AH / 1067 CE"),
        "format": "eshia digital library, book 86760; serving carries inline "
                  "editorial footnotes (apparatus) — flagged per quote, never "
                  "presented as al-Tusi's words; G2-discipline substrate = "
                  "anchor-verified entry slices, sha256 sidecar",
    },
    "rijal_taqrib_al_tahdhib": {
        "access": access_block(
            ["https://shamela.ws/book/8609",
             "https://shamela.ws/book/8609/34", "https://shamela.ws/book/8609/162",
             "https://shamela.ws/book/8609/259", "https://shamela.ws/book/8609/260",
             "https://shamela.ws/book/8609/389", "https://shamela.ws/book/8609/419",
             "https://shamela.ws/book/8609/605", "https://shamela.ws/book/8609/606"],
            "Pages inspected 2026-11-28: no terms forbidding scholarly extraction, "
            "no explicit license granted -> use_with_notice. Host notes the edition "
            "text source as al-Dorar al-Saniya site (recorded in NOTICE attribution). "
            + ENTRIES_NOTE),
        "license": lic_block(SHAMELA_BASE, "Ibn Hajar d. 852 AH / 1449 CE"),
        "redistribution": {
            "huggingface": "allowed",
            "basis": "use_with_notice: PD base Arabic text via scholarly verbatim "
                     "entry-level extraction from the shamela transcription with "
                     "attribution; permission requested; removal pledged on host "
                     "request; edition apparatus not published as classical text.",
        },
        "format": "shamela.ws digital library, book 8609 (Dar al-Rashid ed., tahqiq "
                  "Muhammad 'Awwama, 1406/1986); bracketed editorial variants [...] "
                  "retained verbatim and flagged; G2-discipline substrate = "
                  "anchor-verified entry slices, sha256 sidecar",
    },
    "rijal_tahdhib_al_kamal": {
        "access": access_block(
            ["https://shamela.ws/book/3722",
             "https://shamela.ws/book/3722/1139", "https://shamela.ws/book/3722/1140",
             "https://shamela.ws/book/3722/1141", "https://shamela.ws/book/3722/1142",
             "https://shamela.ws/book/3722/1143", "https://shamela.ws/book/3722/1144",
             "https://shamela.ws/book/3722/13724", "https://shamela.ws/book/3722/13733"],
            "Pages inspected 2026-11-28: no terms forbidding scholarly extraction, "
            "no explicit license granted -> use_with_notice. " + ENTRIES_NOTE),
        "license": lic_block(SHAMELA_BASE, "al-Mizzi d. 742 AH / 1341 CE"),
        "redistribution": {
            "huggingface": "allowed",
            "basis": "use_with_notice: PD base Arabic text via scholarly verbatim "
                     "entry-level extraction from the shamela transcription with "
                     "attribution; permission requested; removal pledged on host "
                     "request; edition apparatus not published as classical text.",
        },
        "format": "shamela.ws digital library, book 3722 (ed. Bashshar 'Awwad "
                  "Ma'ruf); footnote markers (n) inside slices retained verbatim; "
                  "G2-discipline substrate = anchor-verified entry slices, sha256 "
                  "sidecar",
    },
}


def main() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))

    # 1) new source rijal_tahdhib_al_tahdhib
    if not any(s["id"] == "rijal_tahdhib_al_tahdhib" for s in m["sources"]):
        m["sources"].append(NEW_SOURCE)
        print("manifest: rijal_tahdhib_al_tahdhib added (26th source)")
    else:
        print("manifest: rijal_tahdhib_al_tahdhib already present — skipped")

    # 2) patches
    for sid, patch in PATCHES.items():
        s = next((x for x in m["sources"] if x["id"] == sid), None)
        if s is None:
            raise SystemExit(f"FAIL: {sid} not in manifest")
        changed = False
        for k, v in patch.items():
            if s.get(k) != v:
                s[k] = v
                changed = True
        print(f"manifest: {sid} {'patched' if changed else 'already patched — skipped'}")

    # 3) summary_counts
    counts = {"use": 0, "use_with_notice": 0, "exclude_until_resolved": 0,
              "exclude_entirely": 0}
    for s in m["sources"]:
        counts[s["proposed_state"]] += 1
    m["summary_counts"] = {
        "total_sources": len(m["sources"]),
        "proposed_use": counts["use"],
        "proposed_use_with_notice": counts["use_with_notice"],
        "exclude_until_resolved": counts["exclude_until_resolved"],
        "exclude_entirely": counts["exclude_entirely"],
        "note": m["summary_counts"].get("note", ""),
    }
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8")
    print(f"manifest: summary_counts updated "
          f"(total {counts['use'] + counts['use_with_notice'] + counts['exclude_until_resolved'] + counts['exclude_entirely']}, "
          f"use {counts['use']}, use_with_notice {counts['use_with_notice']})")

    if AUDIT_MARK not in AUDIT.read_text(encoding="utf-8"):
        with AUDIT.open("a", encoding="utf-8") as f:
            f.write(AUDIT_MARK + AUDIT_ADDENDUM)
        print("LICENSE_AUDIT.md: rijal addendum appended")
    else:
        print("LICENSE_AUDIT.md: rijal addendum marker present — skipped")

    if NOTICE_MARK not in NOTICE.read_text(encoding="utf-8"):
        with NOTICE.open("a", encoding="utf-8") as f:
            f.write(NOTICE_MARK + NOTICE_SECTION)
        print("NOTICE.md: rijal section appended")
    else:
        print("NOTICE.md: rijal section marker present — skipped")


AUDIT_ADDENDUM = """
## Addendum 2026-11-28 — rijal grounding (Najashi / Tusi / Taqrib / Tahdhib al-Kamal / Tahdhib al-Tahdhib)

- Works: five classical rijal works, all PD by duration — Rijal al-Najashi (d. 450 AH),
  Rijal al-Tusi (d. 460 AH), Taqrib al-Tahdhib (Ibn Hajar, d. 852 AH), Tahdhib al-Kamal
  (al-Mizzi, d. 742 AH), Tahdhib al-Tahdhib (Ibn Hajar, d. 852 AH).
- Acquisition channels: ar.lib.eshia.ir books 14028 and 86760 (Madrasat al-Fiqahah
  library — the SAME host already classified use_with_notice for books 86854, 12015
  and 11005; the permission letter chain is extended); shamela.ws books 8609, 3722
  and 1293 (al-Maktaba al-Shamela — the host itself distributes the full library for
  free download at /page/download; footer carries no terms page; pages inspected
  2026-11-28: no terms forbidding scholarly extraction, no explicit license granted).
  Classification for all five: **use_with_notice**.
- Scope of retrieval: TARGETED entry-level only for the 6:74 isnad evaluation —
  22 biographical entries / 31 page fetches across the five sources (5 sanad legs of
  Bukhari 3350; 6 sanad legs of Al-Kafi 558). NOT bulk; no collection snapshot; the
  hosts' AI widgets (translation/summary/i'rab) were not used; shamela's ajax search
  was used only to locate entry pages. The previous 'manual_transcription' access
  plans for these sources are superseded for these entries only; the rest of each
  work remains ungrounded.
- Text integrity: per-source substrate = anchor-verified entry slices from stored
  page captures (raw/sources/rijal_*/rijal_entries_*.txt with sha256 sidecars; each
  slice is a byte-level substring of its stored page captures). Edition tahqiq and
  footnote apparatus are NEVER presented as the classical author's words; the Tusi
  serving's inline editorial footnotes and the Taqrib edition's bracketed variants
  [...] are retained verbatim inside slices and flagged per quote. The Najashi
  served copy is host-marked 'نسخة غير مصححة' (uncorrected): entry [٨٨٧] opens with
  'زياد بن عيسى أبو أحمد الازدي' while its body carries the classical Ibn Abi 'Umayr
  biography (94 books, d. 217, carried 'علي بن إبراهيم عن أبيه عن ابن أبي عمير بجميع
  كتبه') — stored verbatim; identity candidates recorded as unresolved, never
  silently normalized.
"""

NOTICE_SECTION = """
## 4. Classical rijal works — targeted entry-level grounding (2026-11-28)

The classical Arabic texts of Rijal al-Najashi (d. 450 AH), Rijal al-Tusi
(d. 460 AH), Taqrib al-Tahdhib and Tahdhib al-Tahdhib (Ibn Hajar, d. 852 AH)
and Tahdhib al-Kamal (al-Mizzi, d. 742 AH) are public domain. The biographical
entries grounded in `data/narrators.jsonl` and `data/audits.jsonl` were
retrieved as individual entries from:

- <https://ar.lib.eshia.ir/14028> (Rijal al-Najashi, Islamic Publications
  Institute ed., tahqiq Zanjani) and <https://ar.lib.eshia.ir/86760>
  (Rijal al-Tusi) — Maktabat Madrasat al-Fiqahah;
- <https://shamela.ws/book/8609> (Taqrib al-Tahdhib, Dar al-Rashid ed.,
  tahqiq Muhammad 'Awwama; the host notes the edition text source as the
  al-Dorar al-Saniya site), <https://shamela.ws/book/3722> (Tahdhib al-Kamal,
  ed. Bashshar 'Awwad Ma'ruf) and <https://shamela.ws/book/1293>
  (Tahdhib al-Tahdhib, al-Risala ed.) — al-Maktaba al-Shamela.

Classification per `docs/LICENSE_AUDIT.md`: **use_with_notice** for both hosts;
permission requested; removal pledged on host request. 22 individual entries
(31 pages) were retrieved for the 6:74 isnad evaluation only — no bulk or
collection snapshot; the hosts' AI tool widgets were not used. The edition's
tahqiq/footnote apparatus is not presented as the classical authors' words;
editorial markers retained inside slices are flagged in the records. Text via
ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah) and shamela.ws (al-Maktaba
al-Shamela), editions as recorded per source in `sources/manifest.json`.
"""


if __name__ == "__main__":
    main()
