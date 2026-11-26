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
