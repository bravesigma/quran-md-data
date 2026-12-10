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

## Addendum 2026-12-06 (drift diagnosis + second-witness round)

- **ROOT CAUSE of the original Qummi gap is TOC-page DRIFT, not edition-genuine
  absence for the pages missed:** eshia book 12015's DIGITAL page ids diverge from
  the Najaf PRINT page numbers the edition TOC cites, growing through vol 2
  (cached `pages/2_378.html` carries at-Tahrim 66:12 tail while the TOC puts
  al-Mulk 67:1-8 at print 378; cached `pages/2_387.html` opens with Qalam 68:32
  while the TOC puts Nuh 71:1-14 at print 387). TOC-planned spans therefore
  fetched wrong/insufficient pages and the anchor scanner never saw the
  commentary. `scripts/fetch_qummi_gap2.py` (this session) formalizes the fix:
  estimate windows [TOC_lo-3, TOC_hi+8], tightened content-groundedly to pages
  whose OWN text carries a surah anchor by the segmenter's exact machinery — a
  match_refs-based tightening (25-char floor) was tried first and REGRESSED five
  surahs because Qummi quotes verses as short glossed fragments below that floor;
  the segmenter's scan_anchors (12-char ns-runs) is mandatory for page relevance.
  The phase4c recovery (superseding design, `recover_qummi_merged.py`) reached 402
  units with ayah-aware windows on the TOC-planned spans; drift-aware spans are
  the retained tool for any future full re-extraction.
- **hodaalquran.com Tafsir Qummi PDFs (vol 2 tested, 11.7 MB):** image-only scan
  ("Adobe Acrobat Image Conversion Plug-in", zero text layer via pdftotext).
  REJECTED for quote extraction — OCR text can never satisfy G1/G2 verbatim
  anchoring under the no-recall rule; also same class as the already-rejected
  eshia 94787 image scan.
- **noorlib.ir book 143433** = a SECOND noorlib-hosted Qummi edition (Al-A'lami
  Foundation editorial-committee print, لجنة التحقيق والتصحيح في المؤسسة
  العلمية للمطبوعات) alongside book 1446 (same Jazayeri Najaf print we ingest
  from eshia). HTML view is a JS-loaded viewer (no static text) — candidate for
  a future rights-request / second-witness cross-check, not bulk extraction.
- **quran.inoor.ir (the قران نور portal, Noor CRCIS)** confirmed as the hub of
  the Noor ecosystem (noormags/noorlib/noor hadith/ wiki noor); its per-verse
  commentary entries carry noorlib book/page anchors — exactly the lead that
  located Kenz al-Daqa'iq (book 12022) in phase4d. Bulk extraction stays
  excluded (rights posture documented above); value = locator metadata only.

## Re-verification 2026-12-10 (session 22): noorlib.ir formal terms fetched

The 2026-12-05 probe relied on the site footer notice; the formal terms page
(`https://noorlib.ir/en/view/terms`, fetched live 2026-12-10, 118 KB HTML) is
now on record and CONFIRMS the exclusion with primary evidence:

- Verbatim: "The content of the Website cannot be wholly or partly, online or
  offline published, translated or edited without the written permission of
  Computer Research Center of Islamic Sciences, as well as the owners of the
  works (in accordance with the laws of intellectual property)."
- Verbatim: "Attempt to infiltrate into the Website, reverse engineering,
  implementation, assembly or processing of any software or technology of this
  Website and its subsets is prohibited and is subject to prosecution."
- Download quotas: "There are restrictions in the numbers of downloading
  sources of the Website." Accounts: single-account rule, "Any violation of
  copyright laws and the Website rules will lead to cancellation of
  subscription." Governing law: "The Website has been designed and launched
  based on the current laws of the Islamic Republic of Iran..."
- Book bodies additionally login-walled (2026-12-10 probe of book 1446 HTML
  view): «جهت مشاهده محتوای کتاب لطفا وارد سایت شوید» ("please log in to view
  the book content").
- Book 1446 confirmed as the Dar al-Kitab (دار الکتاب) 2-volume Qummi print,
  878 pages (book info page metadata) — a DIFFERENT print from our registered
  Najaf Maktabat al-Huda 1387 edition, but unusable regardless: same rights
  holder, formal prohibition, login wall.

Verdict unchanged but now evidence-backed at the formal-terms level: EXCLUDED
for bulk extraction and redistribution. No AI/ML clause exists (silence), but
the publication/processing clauses cover dataset construction. eshia.ir
(Maktabat Madrasat al-Fiqahah) remains the sole frictionless host with the
recorded use_with_notice posture; the standing permission-request +
removal-pledge chain covers all eshia-hosted books.
