# Permission Requests — drafts (Phase 0 follow-up)

Two sources are blocked solely on rights (see `sources/manifest.json`,
`docs/LICENSE_AUDIT.md`). Sendable drafts below; fill in sender details before sending.

## 1. Al-Mizan fi Tafsir al-Qur'an — Arabic original

**To:** Islamic Publications (Jami'at al-Mudarrisin / community of teachers), Qom — or the
author's heirs ('Allamah Tabataba'i (d. 1401 AH / 1981 CE)).

> Subject: Permission request — scholarly digital knowledge base (non-commercial)
>
> Peace be upon you.
>
> I am building a non-commercial research knowledge base ("quran.md", published as open
> data on Hugging Face) that indexes canonical Quranic commentary — Sunni and Imami —
> with strict provenance: every stored Arabic quotation is verified verbatim against a
> stored copy, with edition, volume, page and hash recorded.
>
> We request written permission to:
> 1. store the Arabic text of *Al-Mizan fi Tafsir al-Qur'an* (Islamic Publications
>    edition) in our private research repository for verification purposes;
> 2. publish, within the dataset, short attributed excerpts (commentary units with
>    volume/page citations) and derived structured data (section segmentation,
>    cross-references);
> 3. (optional, please state) store full Arabic text for redistribution.
>
> No English translation is involved (we are aware the almizan.org translation is under
> separate copyright and will not be used). The database explicitly presents Imami and
> Sunni positions side by side with sources and does not adjudicate between them.
>
> We will follow any conditions you set (attribution format, scope, embargo). Thank you.

## 2. Mu'jam Rijal al-Hadith — al-Khoei (Mu'assasat al-Khoei al-Islamiyya)

> Subject: Permission request — narrator-evaluation index (facts, not full text)
>
> We are compiling an open, non-commercial narrator graph for hadith chains cited in
> classical tafsir. For each narrator we record name variants, death range, and
> evaluations per rijal source — citing work, volume and page — and never merge
> evaluations into a single score.
>
> We request written permission to:
> 1. consult *Mu'jam Rijal al-Hadith* and record structured factual entries (narrator
>    name, death date, verdict summary) drawn from it, each with volume/page citation;
> 2. store short attributed quotations where a verdict requires the exact wording.
>
> We will not redistribute the work's full text or reproduce its editorial content.

## 3. sunnah.com API key (sanctioned structured access)

Request an API key at sunnah.com (Developers), stating: non-commercial research,
grounded hadith cross-referencing, respect for the published terms (no scraping, no mass
reproduction of collections; individual hadith citation only). Store the key outside the
repos (environment variable), never commit it.

## 4. Status after responses

| Source | Now | If granted |
|---|---|---|
| tafsir_al_mizan | exclude_until_resolved | `use` (per granted scope) → Phase 4 Imami ingestion begins (pages 1–6, then 6:74) |
| rijal_mujam_al_khoei | exclude_until_resolved | `use` (facts-only or text per scope) → Phase 5 evaluations grounded |
| hadith_kutub_sittah | use (independent PD text) | add sanctioned API access for structured lookups |
<!-- majma-permission-2026-11-27 -->

### ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah) — Majma' al-Bayan, Dar al-Ma'rifa edition (book 86854)

To: the Madrasat al-Fiqahah library team (contact via eshia.ir)

We (the quran.md project) have stored per-page Arabic text of Majma' al-Bayan fi Tafsir al-Qur'an
(Tabrisi, d. 548 AH), Dar al-Ma'rifa edition, as served by your library at ar.lib.eshia.ir/86854,
for a non-profit scholarly dataset whose every quote is verified verbatim against the stored substrate
and attributed to your library in every record (source field `retrieval_url`).

The underlying work is a public-domain classical text. We found no terms on your site forbidding such
extraction, but since no explicit license is stated either, we are asking for your explicit permission
to keep and redistribute this transcription within an openly licensed research dataset. We commit to
remove it promptly on your request and to keep your attribution regardless.

Fetch profile: 289 pages on 2026-11-27 + 35 pages (vol 8 pp.646-680, surah-36 span TOC-pinned) on
2026-12-08, 0.65 s between requests, generic research user-agent, no account/key bypass, no
AI-derived paraphrase of your text (verbatim storage only).
<!-- qummi-permission-2026-11-27 -->

### ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah) — Tafsir al-Qummi, Najaf: Maktabat al-Huda 1387/1967 edition (book 12015)

To: the Madrasat al-Fiqahah library team (contact via eshia.ir) — extends the request above to a
second work hosted in the same library.

We (the quran.md project) have stored per-page Arabic text of Tafsir al-Qummi (attributed to Ali ibn
Ibrahim al-Qummi, d. 307/329 AH), Najaf: Maktabat al-Huda 1387 AH / 1967 edition, as served by your
library at ar.lib.eshia.ir/12015, for a non-profit scholarly dataset whose every quote is verified
verbatim against the stored substrate and attributed to your library in every record (source field
`retrieval_url`).

The underlying work is a public-domain classical text. We found no terms on your site forbidding such
extraction, but since no explicit license is stated either, we are asking for your explicit permission
to keep and redistribute this transcription within an openly licensed research dataset. We commit to
remove it promptly on your request and to keep your attribution regardless.

Fetch profile: 63 pages on 2026-11-27 (plus the two TOC pages the host serves as out-of-range ids),
0.65 s between requests, generic research user-agent, no account/key bypass, no AI-derived paraphrase
of your text (verbatim storage only).

<!-- al-mizan-permission-2026-12-05 -->
### Al-Mizan (tafsir_al_mizan) — permission request note 2026-12-05

- Host: ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah), book 12016 — added to the existing
  permission chain for books 86854/12015/11005/71429.
- Request: confirm that scholarly verbatim extraction with attribution and a removal pledge is
  acceptable for the digital transcription of the Ismailian print (marked نسخة غير مصححة).
- Rights-holder track (unchanged): publisher/heirs of the Arabic original may be contacted for
  an explicit blessing; until then the US no-restoration PD analysis (see LICENSE_AUDIT
  al-mizan addendum) carries the use, and removal is pledged on a verified claim.

<!-- kenz-permission-2026-12-05 -->

### ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah) — Tafsir Kenz al-Daqa'iq, Qom: Mu'assasat al-Nashr al-Islami 1407 AH edition (book 12022)

To: the Madrasat al-Fiqahah library team (contact via eshia.ir) — extends the request above to a
third work hosted in the same library.

We (the quran.md project) have stored per-page Arabic text of Tafsir Kenz al-Daqa'iq wa-Bahr
al-Ghara'ib (Mirza Muhammad al-Mashhadi al-Qummi, d. 1125 AH / 1713 CE), Qom: Mu'assasat al-Nashr
al-Islami 1407 AH edition, as served by your library at ar.lib.eshia.ir/12022, for a non-profit
scholarly dataset whose every quote is verified verbatim against the stored substrate and attributed
to your library in every record (source field `retrieval_url`).

The underlying work is a public-domain classical text (author dead 1713). We found no terms on your
site forbidding such extraction, but since no explicit license is stated either, we are asking for
your explicit permission to keep and redistribute this transcription within an openly licensed
research dataset. We commit to remove it promptly on your request and to keep your attribution
regardless.

Fetch profile: 1,404 pages on 2026-12-05 (both hosted volumes, full linear probe walk for span
location), 0.65 s between requests, generic research user-agent, no account/key bypass, no
AI-derived paraphrase of your text (verbatim storage only).
<!-- ayyashi-permission-2026-12-06 -->

### ar.lib.eshia.ir (Maktabat Madrasat al-Fiqahah) — Tafsir al-Ayyashi, Tehran: al-Matba'a al-Ilmiyya 1380 AH edition (book 12013)

To: the Madrasat al-Fiqahah library team (contact via eshia.ir) — extends the request above to a
fourth work hosted in the same library.

We (the quran.md project) have stored per-page Arabic text of Tafsir al-Ayyashi (Muhammad ibn Mas'ud
al-Ayyashi, d. ~320 AH / ~932 CE), Tehran: al-Matba'a al-Ilmiyya 1380 AH edition (ed. Sayyid Hashim
Rasuli Mahallati), as served by your library at ar.lib.eshia.ir/12013, for a non-profit scholarly
dataset whose every quote is verified verbatim against the stored substrate and attributed to your
library in every record (source field `retrieval_url`).

The underlying work is a public-domain classical text (author dead over ten centuries). We found no
terms on your site forbidding such extraction, but since no explicit license is stated either, we
are asking for your explicit permission to keep and redistribute this transcription within an openly
licensed research dataset. We commit to remove it promptly on your request and to keep your
attribution regardless.

Fetch profile: 773 pages on 2026-12-06 (both volumes, full linear probe walk for span location),
0.65 s between requests, generic research user-agent, no account/key bypass, no AI-derived
paraphrase of your text (verbatim storage only).

<!-- noorlib-permission-2026-12-08 -->

### noorlib.ir (Noor Creative & Research Int'l Services) — Tafsir al-Qummi, Al-A'lami Foundation editorial-committee print (book 143433)

To: the noorlib.ir rights/contact desk (via the site's contact channel)

Purpose: **SECOND-WITNESS CROSS-CHECK ONLY, not bulk extraction.** We request permission to
consult the Al-A'lami Foundation editorial-committee print of Tafsir al-Qummi (noorlib book
143433) in order to cross-check, per discrepancy, the commentary units the quran.md dataset
already ingests from the Jazayeri Najaf print (Maktabat al-Huda 1387 AH, via ar.lib.eshia.ir
book 12015) — specifically for verses where the Najaf print's orthography yields no matchable
anchor (the honestly-recorded residual gaps: 1:2, 1:5, 2:5/7/21/22/24/139/141, 55:14/15,
60:2/5/6/9, 67:9, 71:16, 72:5, and the 37 genuine work gaps with no pericope in the Najaf TOC).

Commitments we make:

- verbatim-only short quotes, each attributed with edition, volume and page;
- no bulk download or scraping of viewer content (the HTML view is a JS-loaded viewer; we will
  respect any technical access boundaries the site applies);
- removal pledge on request; attribution of noorlib/Al-A'lami in every record that uses the
  cross-check.

If granted, the expected outcome is a per-verse discrepancy ledger (variant readings between
the two prints, anchor feasibility per verse) — a data-quality improvement for the dataset,
not a redistribution of noorlib's transcription. We note the companion noorlib book 1446 (the
same Jazayeri Najaf print) exists on the same service; this request does not seek to copy it.
