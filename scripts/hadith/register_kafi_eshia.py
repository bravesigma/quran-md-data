#!/usr/bin/env python3
"""
Update hadith_al_kafi in sources/manifest.json for the eshia individual-page
grounding (book 11005, al-Islamiyyah ed.), and append the LICENSE_AUDIT.md
addendum + NOTICE.md attribution section.

The entry previously declared manual_transcription (no digital host used). The
grounding now uses TWO individual print pages of ar.lib.eshia.ir book 11005 —
the SAME host already classified use_with_notice for Majma' al-Bayan (86854)
and Tafsir al-Qummi (12015). Classification: use_with_notice (scholarly
verbatim extraction with attribution; permission requested; removal pledged on
host request). NOT bulk; the host's AI widgets are not used.

Pipeline order: build_audit_mvp.py -> fetch_kafi_v8_azar.py -> THIS
              -> ground_imami_6_74.py -> verify.py

Idempotent: markers / field-set equality checked before writing.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "sources" / "manifest.json"
AUDIT = ROOT / "docs" / "LICENSE_AUDIT.md"
NOTICE = ROOT / "NOTICE.md"

AUDIT_MARK = "<!-- kafi-addendum-2026-11-27 -->"
NOTICE_MARK = "<!-- kafi-notice-2026-11-27 -->"

ENTRY_PATCH = {
    "license": {
        "value": "public_domain_underlying_text_transcription_hosted",
        "verified": "legal_analysis",
        "evidence_urls": [
            "https://ar.lib.eshia.ir/11005",
            "https://ar.lib.eshia.ir/11005/8/366",
        ],
        "summary": (
            "Base classical text PD (al-Kulayni d. 329 AH / 941 CE). Digital "
            "transcription acquired from ar.lib.eshia.ir book 11005 (al-Kafi, "
            "al-Islamiyyah edition, Ghaffari/Akhundi), the free-access Madrasat "
            "al-Fiqahah library already classified use_with_notice for books 86854 "
            "and 12015. Pages inspected 2026-11-27: no terms forbidding scholarly "
            "extraction, no explicit license granted. The edition's tahqiq and "
            "footnote apparatus are NOT presented as al-Kulayni's words; inline "
            "footnote markers inside quotes are retained verbatim and flagged. "
            "Edition choice is recorded on every grounded hadith (variant readings "
            "differ between the al-Islamiyyah and Khoei editions)."
        ),
    },
    "redistribution": {
        "huggingface": "allowed",
        "basis": "use_with_notice: PD base Arabic text via scholarly verbatim "
                 "extraction from the eshia transcription with attribution; "
                 "permission requested (letter chain extended to book 11005); "
                 "removal pledged on host request; edition apparatus not published "
                 "as hadith text.",
    },
    "access": {
        "method": "programmatic_page_fetch",
        "urls": [
            "https://ar.lib.eshia.ir/11005/8/366",
            "https://ar.lib.eshia.ir/11005/8/367",
        ],
        "terms_verified": True,
        "rate_or_key": None,
        "notes": "Pages inspected 2026-11-27: no terms forbidding scholarly "
                 "extraction, no explicit license granted -> use_with_notice. "
                 "TWO individual print pages fetched for hadith 558 grounding "
                 "(v8 pp 366-367); NOT bulk; shiaonlinelibrary.com (ToS unknown) "
                 "and al-islam.org (permission-based) remain unused. The host's "
                 "AI widgets (translation/i'rab/summary) were not used.",
    },
    "format": "eshia digital library, book 11005 (al-Islamiyyah ed.); G2 gate "
              "substrate = normalized main-text extraction with sha256 sidecar",
    "flags": [
        "Numbering policy: hadith numbers recorded from the chosen print edition "
        "(al-Islamiyyah, Ghaffari/Akhundi) — edition choice must be recorded on "
        "every hadith record so variant text is never silently normalized; any "
        "future Khoei-edition transcription must record its own edition.",
    ],
}


def main() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    s = next((x for x in m["sources"] if x["id"] == "hadith_al_kafi"), None)
    if s is None:
        raise SystemExit("FAIL: hadith_al_kafi not in manifest — run order wrong")
    changed = False
    for k, v in ENTRY_PATCH.items():
        if s.get(k) != v:
            s[k] = v
            changed = True
    if changed:
        MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n",
                            encoding="utf-8")
        print("manifest: hadith_al_kafi access/license fields updated")
    else:
        print("manifest: hadith_al_kafi already patched — skipped")

    if AUDIT_MARK not in AUDIT.read_text(encoding="utf-8"):
        with AUDIT.open("a", encoding="utf-8") as f:
            f.write(AUDIT_MARK + AUDIT_ADDENDUM)
        print("LICENSE_AUDIT.md: addendum appended")
    else:
        print("LICENSE_AUDIT.md: addendum marker present — skipped")

    if NOTICE_MARK not in NOTICE.read_text(encoding="utf-8"):
        with NOTICE.open("a", encoding="utf-8") as f:
            f.write(NOTICE_MARK + NOTICE_SECTION)
        print("NOTICE.md: section 3d appended")
    else:
        print("NOTICE.md: notice marker present — skipped")


AUDIT_ADDENDUM = """
## Addendum 2026-11-27 — al-Kafi grounding from eshia individual pages

- Work: al-Kafi fi al-Usul min al-Din (Muhammad ibn Ya'qub al-Kulayni, d. 329 AH /
  941 CE). The classical Arabic base text is public domain by duration everywhere.
- Acquisition channel: ar.lib.eshia.ir book 11005 (al-Kafi, al-Islamiyyah edition,
  Ghaffari/Akhundi) — the SAME host already classified use_with_notice for Majma'
  al-Bayan (book 86854, addendum above) and Tafsir al-Qummi (book 12015, addendum
  above); the permission letter chain is extended to book 11005; removal pledged on
  host request. Pages inspected 2026-11-27: no terms forbidding scholarly extraction,
  no explicit license granted. Classification: **use_with_notice**.
- Scope of retrieval: TWO individual print pages (v8 pp 366-367) for the grounding of
  hadith 558 (linked to 6:74). NOT bulk; no collection snapshot; the host's AI widgets
  (translation/i'rab/summary) were not used. The entry's previous state
  (manual_transcription, no digital host used) is superseded for this grounding only;
  the rest of al-Kafi remains ungrounded.
- Text integrity: substrate = normalized main-text of print pages 366-367
  (raw/sources/hadith_al_kafi/kafi_v8_p366-367.txt, sha256 sidecar), concatenated with
  a single space at the page join; the edition's trailing footnote apparatus blocks are
  excluded from the substrate (they remain in the stored raw HTML captures); inline
  footnote markers [1]/[2] inside the quote are retained verbatim and flagged.
  data/hadith.jsonl text_ar is a byte-level substring of the substrate (verify.py G2).
- Honesty finding recorded in the audit: hadith 558's verbatim matn states
  "أَنَّ آزَرَ أَبَا إِبْرَاهِيمَ ع" — Azar WAS Ibrahim's father in Al-Kafi's
  transmission — and narrates the Nimrud astrologer-birth story. The legacy memory-based
  summary claimed "Azar was Ibrahim's uncle"; the uncle wording exists in OTHER Imami
  transmissions (e.g. Qisas al-Anbiya' al-Rawandi via Abu Basir, per secondary sources —
  not stored), so the divergence between transmissions is recorded as UNRESOLVED, not
  adjudicated. The edition's own footnote [8] (editorial text, not hadith) remarks
  "هذا الخبر صريح في كون والده عليه السلام آزر فلعله ورد تقية".
"""

NOTICE_SECTION = """
## 3d. al-Kafi (al-Kulayni, d. 329 AH) — eshia individual-page grounding

The classical Arabic text of al-Kafi is public domain. The hadith grounded in
`data/hadith.jsonl` (`h_006-074_imami`, hadith 558 of the al-Islamiyyah edition,
vol 8 pp 366-367, linked to 6:74) was retrieved from the individual pages
<https://ar.lib.eshia.ir/11005/8/366> and <https://ar.lib.eshia.ir/11005/8/367>
on 2026-11-27 (sha256 sidecars recorded in `raw/sources/hadith_al_kafi/`).
Classification per `docs/LICENSE_AUDIT.md`: **use_with_notice** — the same
Madrasat al-Fiqahah digital library already used with notice for Majma' al-Bayan
and Tafsir al-Qummi; permission requested; removal pledged on host request.
Two individual pages were retrieved; no bulk or collection snapshot; the host's
AI tool widgets were not used. The edition's footnote apparatus is not presented
as al-Kulayni's words; inline footnote markers retained inside quotes are
flagged in the record. Attribution: text via ar.lib.eshia.ir (Maktabat Madrasat
al-Fiqahah), al-Islamiyyah edition (Ghaffari/Akhundi).
"""


if __name__ == "__main__":
    main()
