# Source findings — specific websites for the missing Qummi info (2026-12-05)

Task: "search for more specific websites for missing info, learn from قران نور"
(the قرآن نور ecosystem = پژوهشگاه نور / مرکز تحقیقات کامپیوتری علوم اسلامی —
noorlib.ir, quran.inoor.ir, noorsoft.org).

Question: can the 37 ayat with NO Tafsir al-Qummi pericope in our registered
edition (Najaf: Maktabat al-Huda 1387/1967, ed. Tayyib al-Musawi al-Jaza'iri,
eshia book 12015) be recovered from a DIFFERENT online edition or portal?

## Sites probed (all tested live 2026-12-05)

| Site | URL pattern | What it is | Verdict |
| --- | --- | --- | --- |
| noorlib.ir (کتابخانه دیجیتال نور) | `https://noorlib.ir/book/view/1446?pageNumber=N&volumeNumber=V&viewType=html` | Tafsir al-Qummi book 1446, SAME Jazayeri edition (پدیدآوران: قمی، علی بن ابراهیم - جزایری، طیب) | EXCLUDED for bulk extraction: page footer states «حقوق مادی و معنوی این پایگاه متعلق به مرکز تحقیقات کامپیوتری علوم اسلامی است و نشر غیر مجاز محتوای …» (rights reserved, unauthorized republication forbidden). Page body also served through a limited/authenticated viewer, not static HTML. Same posture class as almizan.org (excluded). Legitimate for a targeted permission request (docs/PERMISSION_REQUESTS.md) or single-quote cross-checks. |
| quran.inoor.ir (پایگاه جامع قرآنی) | SPA (`/fa/ay/55/14` returns a Nuxt 404; real routes are JS-driven) | The Noor institute's per-ayah Quran portal (تفسیر tab aggregates classical tafsirs) | EXCLUDED for bulk extraction: authored/served by the same RCIS rights holder; content behind a JS API. Candidate for a formal permission request if per-ayah Qummi text there derives from a DIFFERENT edition that includes the 37 missing ayat — unverified (could not inspect text without executing JS). |
| pdf.lib.eshia.ir book 94787 | `https://pdf.lib.eshia.ir/94787/{vol}/{page}` | A SECOND Qummi print in eshia's image library (کتابخانه تصویری) | UNUSABLE for extraction: scanned images, no text layer (fetching `94787/1/343` returns image-viewer chrome only). Usable only as a VISUAL cross-check for individual pages (e.g., to confirm a gap is real in a second print). |
| archive.org | `https://archive.org/details/mohd_ali110_hotmail_2` (TafsirAlqomi1/2_djvu.txt) | Scanned 2-volume print + community OCR | EXCLUDED: OCR text cannot satisfy the G1/G2 verbatim gates reliably (silent orthographic corruption); usable only as a fuzzy cross-check. |
| hubeali.com | `https://hubeali.com/books/English-Books/TafseerQummi/TafsirQummi-Vol1.pdf` | ENGLISH translation of Tafsir Qummi (with Farsi notes) | EXCLUDED: translation layer, rights not verified → unknown → excluded by the standing policy (same rule that excludes the almizan.org / WOFIS Al-Mizan translations). |
| lib.eshia.ir book 12015 | `https://lib.eshia.ir/12015/{vol}/{page}` | Our registered Qummi source (Madrasat al-Fiqahah text library) | CONFIRMED as the best machine-readable source; use_with_notice precedent already recorded in sources/manifest.json. |

## What this means for the 37 no-pericope ayat

1. The noorlib transcription is the SAME Jazayeri edition — it cannot add
   pericopes the print does not contain. A different print (eshia 94787) exists
   but is image-only; a visual spot-check of 2-3 gap pages is the cheap follow-up
   to confirm the gaps are edition-independent.
2. The Noor ecosystem sites are rights-reserved (unlike eshia's open
   free-access posture, which we classified use_with_notice with permission
   request + removal pledge). Bulk extraction from them would contradict the
   license posture this project has enforced since day one.
3. Honest conclusion: the 37 gaps stand as WORK gaps (Qummi comments on these
   ayat in no pericope of the canonical print), not access gaps. They are
   recorded in `raw/sources/tafsir_al_qummi/extraction_report.json`
   `uncovered_verses` and asserted green by `tests/test_imami_qummi.py`.
4. The 154-verse headline gap was NOT an access problem: 117 of those ayat had
   pericopes all along and are now recovered as merged pericope-bounded units
   from the registered source (Phase 4c, same session).

## Next expansion candidates found while searching (recorded, not ingested)

- **Noor al-Thaqalayn** (حویلی on ~14,000 hadiths; complements Qummi's gaps
  hadith-by-hadith) — listed by community source guides as fully hosted
  online; needs a license-classification pass (20th-century compilation →
  likely in-copyright: verify editor/publisher before any ingestion).
- **Tafsir al-Ayyashi** (early Imami hadith tafsir, d. ~320 AH) — classical
  PD text; check eshia availability (same host family as 12015/12016/86854).
- **Tafsir al-Sadi / Fath al-Rahman** (Sunni side) for Sunni-side gap fills.

## Tool-chrome traps for future probes (learned this session)

- noorlib without the Persian slug in the URL serves a server-error page
  ("با عرض پوزش مشکلی در سرور پیش آمده"); the plain `/book/view/{id}` form works.
- quran.inoor.ir is a Nuxt SPA: naive `/fa/ay/{s}/{a}` paths 404; text needs
  the JS bundle's API routes (out of scope for a static pipeline).
