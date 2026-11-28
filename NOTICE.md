# NOTICE — Attribution & License Notices (published dataset)

This file must ship with any published release of the quran.md dataset. It carries the
attribution notices required by the upstream licenses verified in `sources/manifest.json`
and `docs/LICENSE_AUDIT.md` (audit date 2026-11-26).

## 1. Quran text — Tanzil Project

Stored verbatim in `raw/sources/tanzil-quran-simple.xml` and
`raw/sources/tanzil-quran-uthmani.xml` (sha256 sidecars recorded).

```
Tanzil Quran Text
Copyright (C) 2007-2026 Tanzil Project
License: Creative Commons Attribution 3.0
```

Terms of use (per https://tanzil.net/docs/text_license): verbatim copies may be
distributed; the text is not modified by this project; the source (Tanzil Project) is
clearly indicated and a link to tanzil.net is provided here; this notice is reproduced
in all files derived from or containing substantial portions of the text.

## 2. Quranic Arabic Corpus (morphology), version 0.4

```
Quranic Arabic Corpus (Version 0.4)
Copyright (C) 2011 Kais Dukes
License: GNU General Public License
```

Terms of use (per https://corpus.quran.com/download): verbatim copies of the data file
are stored in `raw/sources/quranic-corpus-morphology-0.4.txt` with its license header
intact; the annotation is used in this application/database with its source clearly
indicated and a link to http://corpus.quran.com; this copyright notice is reproduced in
all works derived from or containing substantial portions of the data — including
`data/words_*.jsonl` and every `corpus_verified` root/lemma record.

Note: the corpus file itself embeds the Tanzil Uthmani text notice (CC BY-ND 3.0 as
labelled within the file); both notices are honored.

## 3. Classical Arabic tafsir (public domain)

Excerpts from Jami' al-Bayan (al-Tabari, d. 310 AH), Tafsir al-Qur'an al-'Azim
(Ibn Kathir, d. 774 AH), and al-Jami' li-Ahkam al-Qur'an (al-Qurtubi, d. 671 AH) are
public-domain classical Arabic texts. Text obtained via the public api.quran.com v4
API; retrieval URLs, dates and sha256 hashes are recorded per commentary unit in
`data/commentary_units.jsonl`.

## 3a. Majma' al-Bayan fi Tafsir al-Qur'an (al-Tabrisi, d. 548 AH) — Imami

The classical Arabic text is public domain by duration everywhere. The digital
transcription used is from the Dar al-Ma'rifa (Beirut) print served by the Madrasat
al-Fiqahah digital library (ar.lib.eshia.ir, book 86854); the host grants no explicit
license. Classification per `docs/LICENSE_AUDIT.md`: **use_with_notice** — scholarly
verbatim extraction with attribution; permission requested; removal pledged on host
request. Retrieval URLs, dates and sha256 hashes are recorded per page
(`raw/sources/tafsir_majma_albayan/pages/`) and per commentary unit in
`data/commentary_units.jsonl`. The host's AI tool widgets (translation/i'rab/summary)
were not used. Inline edition footnotes of the print are retained inside flagged
segments and are never presented as Tabrisi's own words.

## 3b. Tafsir al-Qummi (attributed to Ali ibn Ibrahim al-Qummi, d. 307/329 AH) — Imami

Same classification as 3a: the classical Arabic text is public domain by duration
everywhere; the digital transcription used is from the Najaf: Maktabat al-Huda 1387 AH /
1967 print (ed. Sayyid Tayyib al-Musawi al-Jaza'iri) served by the same Madrasat
al-Fiqahah digital library (ar.lib.eshia.ir, book 12015); the host grants no explicit
license. Classification per `docs/LICENSE_AUDIT.md`: **use_with_notice** — scholarly
verbatim extraction with attribution; permission requested (same letter chain, extended
to book 12015); removal pledged on host request. Retrieval URLs, dates and sha256
hashes are recorded per page (`raw/sources/tafsir_al_qummi/pages/`) and per commentary
unit in `data/commentary_units.jsonl`. The host's AI tool widgets
(translation/i'rab/summary) were not used. Inline edition footnote text/markers of the
print are retained inside flagged segments and are never presented as al-Qummi's own
words. The attribution of the work to al-Qummi is by transmission; unit-level flags
carry this data-quality note rather than presenting it as an autograph.

## 4. Restricted content — NOT for publication

The following are stored (or flagged) in the working repo for internal research only
and MUST NOT appear in any published release:

- **Saheeh International English translation** (`raw/*.json` field
  `translations.sahih_international`) — copyrighted modern translation.
- **Ibn Kathir (Abridged), English** (api.quran.com tafsir id 169) — copyrighted
  abridged translation; referenced in legacy `tafsir_summary` fields, flagged
  `restricted_translation` for quarantine/replacement.
- **Al-Mizan** (Arabic original and almizan.org English translation) and
  **Mu'jam Rijal al-Hadith** (al-Khoei) — see manifest states
  `exclude_until_resolved` / `exclude_entirely`.
- Legacy enrichment content marked `unverified_recall` must not be published as
  verified data.

## 5. Dataset code/schema license

Repository schema/scripts/plugin code: MIT (see repo LICENSE fields).
<!-- bukhari-notice-2026-11-27 -->
## 3c. Sahih al-Bukhari — sunnah.com individual-page grounding

The classical Arabic text of Sahih al-Bukhari (al-Bukhari, d. 256 AH / 870 CE) is
public domain. The hadith grounded in `data/hadith.jsonl` (`h_006-074_sunni`,
linked to 6:74) was retrieved from the individual page
<https://sunnah.com/bukhari:3350> on 2026-11-27 (sha256 sidecars recorded in
`raw/sources/hadith_sahih_bukhari/`). This is reproduction of an individual hadith
with attribution for research/teaching purposes, permitted by sunnah.com's terms of
use (section 8); no collection snapshot, no bulk/scraped retrieval, and no API
snapshot was used (the key-gated API returned 403 and was not used).
sunnah.com's English translations are not stored — they were removed from the page
captures before storage. Retrieval URL, date and sha256 hashes are recorded in
`raw/sources/hadith_sahih_bukhari/extraction_report.json` and in the hadith record's
provenance. Attribution: text via sunnah.com (https://sunnah.com).
<!-- kafi-notice-2026-11-27 -->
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
<!-- rijal-notice-2026-11-28 -->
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
<!-- takhrij-notice-2026-11-29 -->
## 3d. phase5-takhrij — Fath al-Bari and Mir'at al-'Uqul (classical commentaries)

Two classical hadith commentaries were used, in targeted per-chapter /
per-hadith windows only, to conclude the composite isnaad evaluations of the
6:74-linked hadith records:

- Fath al-Bari bi-Sharh Sahih al-Bukhari (Ibn Hajar al-'Asqalani, d. 852 AH /
  1449 CE) — public domain by duration. al-Salafiyya print as served by
  shamela.ws book 1673; windows j6 pp 386-391 and j8 pp 499-503 captured
  2026-11-29 (sha256 sidecars in `raw/sources/hadith_fath_al_bari/`). The
  print's cross-reference apparatus is modern editorial material, flagged per
  quote.
- Mir'at al-'Uqul fi Sharh Akhbar Al al-Rasul (al-Majlisi, d. 1110 AH /
  1699 CE) — public domain by duration. Dar al-Kutub al-Islamiyya ed. as
  served by ar.lib.eshia.ir book 71429; window j26 pp 548-551 captured
  2026-11-29 (sha256 sidecars in `raw/sources/hadith_mirat_al_uqul/`). The
  serving's tahqiq/inline footnote apparatus is modern editorial material,
  retained verbatim in captures but never cited as al-Majlisi's words.

Both retrievals are targeted page windows (no bulk retrieval, no collection
snapshot, host AI widgets not used), attributed per retrieval with URL, date
and sha256. Attribution: shamela.ws (al-Maktaba al-Shamela) and
ar.lib.eshia.ir (Madrasat al-Fiqahah library).
