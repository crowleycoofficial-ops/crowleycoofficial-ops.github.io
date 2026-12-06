# ARCHIVA PUBLICA — fixed six-phase roadmap

1. FONTES PUBLICAE: verified institutional directory, reference-only status, tests and site entry points.
2. PROVENIENTIA: document-level review of public release, provenance, reuse and privacy; exact edition approval, no private shared content.
3. ACQUISITIO: small reviewed batch of non-sensitive public archival documents, exact bytes and checksum; no bulk harvesting or private storage imports.
4. BIBLIOTHECA: bilingual cataloguing and approved-document navigation, separate from third-party references.
5. CONVERGENTIA: controlled bibliographic exchange with OCULUS and MINERS, no automatic inference or operational analysis.
6. VALIDATIO FINALIS: end-to-end rights tests, reproducibility, deployment and documented limitations.

No additional development phases by default. Maintenance is separate. Phase I is a source directory only; the URLs were checked through public web search on 2026-12-06. No document was downloaded or cleared. Official provenance is not proof of permission to reproduce. No private data or restricted documents may enter public Git. Historical/documentary research only; no operational collection or technical weapons corpus.

## II — PROVENIENTIA

Official PDF admission now requires both the existing library sidecar and a matching record in data/archiva-publica-provenance.json. The registry begins empty: no real record has been reviewed. The record must identify a registered institutional source, accession, exact edition, public official document URL, release evidence and date, rights basis and evidence, privacy and annex review, review date and SHA-256/byte size. Approved records are limited to historical-administrative material. The exact registered institutional host is required; alternate legitimate hosts must be reviewed separately. Reference-only and revoked records never authorize copying or extraction. An official sidecar alone is insufficient. New fields on the sidecar: archive_record_id and edition; URL, release kind, digest and file size must match. Existing author-owned admissions remain unchanged. The public summary contains only aggregate counts, bound to the release and data manifests. Review is editorial, not an automated legal determination or authentication. Never commit private dossiers or uncleared files to public Git, even for review. Actual review and acquisition are separate tasks. Synthetic fixtures only.

## III — ACQUISITIO (partial, 2026-12-06)

Two candidate administrative statistical report references from NARA are registered as reference-only. Exact editions, release dates and edition-specific reuse permissions are unverified. Direct binary retrieval failed. No original files, SHA-256 digests or byte counts are available; reviews remain pending. 

The offline acquisition audit reconciles the provenance registry with exact local approved files, checking the sidecar, edition, PDF header, size and digest. Missing, mismatching and revoked records never count as preserved. The output is an aggregate report in the existing manifests. No private file import or automatic network harvesting. No PDF was added in this revision. The acquisition milestone remains partial until the exact originals are available and reviewed.

## IV — BIBLIOTHECA

Bilingual catalogue at /fr/archives/publica/ and /en/archives/publica/, linked from Archives and Library. Local search and filters for institution, declared period/edition, release type and preservation state. The catalogue exposes only allowlisted public reference fields and exact original links for matching admitted files. Revoked records are omitted; missing originals are clearly identified. The build rejects ambiguous/mismatching official acquisitions before extraction and verifies generated original bytes against the approved registry. No review notes, raw document text, or unapproved files are exported. No external document retrieval, no private import, no new originals. Two administrative references remain reference-only. Catalogue JSON and pages are integrity-bound in the release manifest. Tests use synthetic PDFs only.

## V — CONVERGENTIA

The public exchange projects the generated catalogue to a strict metadata-only schema, with bibliography-only evidence scope, no PDF paths, text, file hashes or review notes. OCULUS and the extractive assistant link to the distinct locally searchable archive catalogue, without changing assistant-corpus.json or the evaluated E5 vectors. MINERS page links the exchange. No new document texts are indexed. A separate MINERS reference registry consumes only this exchange after deployment. No operational data or private corpus integration. No automatic evidence promotion.

## VI — VALIDATIO FINALIS

Final build consistency checks recompute the catalogue and metadata exchange from the admission and acquisition records, compare published projections, validate provenance counts and confirm both catalogue interfaces. The final JSON report is included in both integrity manifests. Passing checks establish software consistency, not legal clearance, source authenticity, successful production import or a complete archive. No new originals were acquired in this cycle. Maintenance must separately review and acquire exact eligible documents. Existing public Git files are not made confidential by withholding generated pages. Six development phases only; no additional campaign is planned.

## Maintenance — 2026-12-06

Add the publicly indexed initial PURSUE institutional announcement as a reference-only communication pointer. The supplied portal could not be opened directly, and no document content was acquired or assessed. This pointer is not a new permitted intake host or document source. No private notebook URLs or content are included in Git. The existing document catalogue and MINERS exchange remain unchanged.

## Maintenance — civilian bibliography

Four exact public reference links verified at their institutional or publisher landing pages: ESA annual report index, ESA Annual Report 2023, IEEC transparency (annual reports), and Luce Des Aulniers, Rites de passage (Anthropen, 2023). No full texts or notebook contents copied. Names of authors, historical actors and institutional roles are preserved in bibliographic metadata. Existing redactions are not reversed; publication approval remains edition-specific. These exact reference links do not authorize any additional document intake. The PURSUE announcement landing page has now been verified; its underlying documents were not reviewed. Existing NARA references remain candidates pending source/edition verification. No new originals, no change to the two-record MINERS exchange.

## Maintenance — audit of three supplied bibliographic inventories (2026-12-06)

The original exports declare 150 sources. Direct counts of Markdown data rows yield 50, 50 and 42 (142 total; 84,353 Unicode characters). As-declared categories by export: institutional 15/30/34, scientific 8/3/4, third-party 26/13/1, other 1/4/3. The last export has 18 rows with non-eight-column layouts, and grouped or repeated entries. These are row counts, not a document-level deduplication or rights clearance. Exact URL strings occur in 44 rows of the second export (including placeholders); the other two provide domains or no URLs. No raw inventory or private notebook locator is committed.

Five additional public civilian bibliographic references are added: Douglas Thomas (JSTOR), Joseph Campbell (publisher, third edition, not the Wikipedia source), Michel Poitevin (original conference page), CJD (original article), and Jean-Bruno Renard (public republication on CESNUR, original OpenEdition landing page blocked by bot verification). ESA links updated to current official landing pages. Author names retained; no text copied. These are references only, not admitted PDFs, and not a comprehensive integration of all 150 declared sources. Military operational and private records are not consolidated or indexed; other unverified records are not published as verified. MINERS document exchange unchanged.

## Maintenance — additional public civilian bibliography

Eight exact public landing-page references added: four French encyclopaedia entries (archetype, Indo-European tripartite functions, hacker culture history and The Hero with a Thousand Faces), the IRIS video with Philippe Barbet, CNRS bibliographic listing for Loveluck and Holeindre (correcting the conflated author/title in the supplied export), the ESA/UNOOSA public education programme, and the EUSPA annual accounts register entry. No text or binary copies; links to publisher/host metadata only. The Campbell encyclopaedia entry is distinct from the previously linked publisher edition; neither is a second distinct notebook row. The EUSPA financial landing page and ESA outreach counterpart do not establish exact byte identity with the original notebook documents. The IEEC PDF direct open failed; the earlier directory reference remains a related pointer, not a verified exact report. The test mutation uses an invalid country ZZ rather than the unchanged US value for US records. The 142 rows are not 142 unique editions. No automatic import permissions or military/private aggregation were added; MINERS exchange unchanged.

## Maintenance — additional civilian references (2026-12-06)

Two article-level bibliographic matches from the AARO/DoD notebook export: Keech et al. (2017), DOI 10.1111/jace.14927, ORNL listing; Aytug et al. (2005), Journal of Applied Physics 98, 114309, CiNii record. NASA History mission transcript directory is a related civil historical source, not a byte-identical match to any notebook file. No full-text copies, additional acquisition permissions or change to the MINERS exchange. The third notebook now has 50 individual file names, including one repeated name; names alone cannot establish file identity. The directory count is not the number of matched notebook entries. No private notebook data or operational military records imported.

## Maintenance — civil historical bibliography (2026-12-06)

Added the NASA History Office Apollo 11 crew debriefing landing page (31 July 1969) and the USRA repository Apollo 17 scientific crew debriefing record (8 January 1973), as work-level bibliographic references. The exact notebook PDFs have not been compared; editions or excerpts must not be conflated. Also added the NASA September 2023 public announcement and CNES GEIPAN institutional history, explicitly related references rather than matches to notebook reports. Direct access to the IEEC 2023 PDF failed, so it remains unacquired. No documents were copied or indexed, no operational military records imported, and no change was made to the existing MINERS document exchange. The source-directory total is not an inventory coverage count.

## Maintenance — additional bibliographic verification (2026-12-06)

Added the NASA Science official publication page confirming the September 14, 2023 independent study report; a candidate NTRS bibliographic record for Skylab 1/2 Technical Crew Debriefing (June 30, 1973, indexed metadata only, direct open failed; exact notebook edition unknown); and the IFLScience article published September 18, 2024, correcting the notebook's erroneous author attribution to Russell Moul. The IEEC 2023 PDF direct open failed again. These are reference-only entries; no PDF acquisition, private notebook contents, operational military records, or new MINERS exchange entries. Directory size does not measure notebook coverage.

## Maintenance — first 50-entry inventory batch

The first supplied notebook export contains exactly 50 data rows, counted in original order. This editorial accounting covers each row once; it is not an acquisition count. Existing references: 9; related existing pointers: 5; added matching public references: 3; added related editions/transcriptions: 2; not published in this batch: 30; truncated/incomplete: 1. Total: 50. The 30 not published are not deemed legally restricted by this classification; they were not selected for the public civilian bibliography. No private notebook locator or operational archive inventory is committed.

New references: GEIPAN public catalogue landing page (no case data collected); Condon Committee and GEPAN encyclopaedia entries; Texas A&M University Libraries' 1969 Dutton edition of the Condon report (related, not the exact Volume 1 edition); James E. McDonald's February 12, 1969 critique (third-party transcription, corrected author; not Kirk T. McDonald). No PDF acquired, no full-text ingestion or change to the MINERS exchange. Directory count does not equal source coverage. The earlier GEPAN history URL is now verified at its current official host.

## Maintenance — second 50-entry inventory batch

The second supplied notebook export has 50 data rows, counted directly. Aggregate editorial accounting: five existing work/catalogue matches; two existing related pointers; one new indexed official IEEC report reference; three repeated or third-party mirror records (byte equality not established); three private syntheses; one truncated row; and 35 other entries not selected in this civilian publication pass. Total 50. The new IEEC Annual Report 2023 pointer is the exact URL supplied in the inventory and indexed by the public search service. Direct PDF access failed, so it remains reference-only, not an acquired or verified original. Aytug et al. (2005) bibliographic label now includes DOI 10.1063/1.2138370, confirmed in published bibliographies. UK Parliament SPA0063 publication listing gives 16 June 2025, not 2023 as stated in the export; no new entry for that record. No operational archive or private corpus aggregation, no binary or full-text copies, no new MINERS exchange entries. These aggregate counts are not a claim that all 50 sources have been verified or published.

## Maintenance — second inventory follow-up

Added the association news page cited in the second inventory and the bibliographic record of Nick Cook's 2001 Century edition (the previously truncated last row). The latter is a candidate edition match, not a byte-verified copy. No full-text or operational archive ingestion. The 35 previously unselected entries are not all verified or published: one additional page is represented and 34 remain unselected in this pass. The incomplete last row now has a related book record. Neither the directory count nor these dispositions establish full inventory acquisition. MINERS exchange unchanged.

## Maintenance — parliamentary bibliography correction

Added UK Parliament written evidence SPA0063, Global Network on Sustainability in Space, as an official HTML bibliographic reference. The committee listing confirms publication on 16 June 2025 (not 2023 as stated in the supplied export). No PDF bytes, underlying datasets, or technical information were copied. The exact notebook PDF has not been compared. One of the 34 previously unselected entries now has a bibliographic reference; 33 remain unselected. No change to MINERS exchange. The Apollo 17 Technical Crew Debriefing dated 4 January 1973 was corroborated by the NASA bibliographic index, but the original notebook PDF was not identified; no replacement record was added.

## Maintenance — institutional bibliography follow-up

Added four public landing-page references: AARO encyclopaedia entry (matching the supplied title), ODNI publication announcements for FY2023 and FY2024, and the House committee's opening statements of 13 November 2024. The last three are related administrative/oversight communications, not copies of the report or hearing testimony listed in the notebook. No underlying report data, PDF, military mission archive or private corpus imported. One of the 33 previously unselected notebook II rows now has a matching bibliographic reference; three related pointers do not establish original-file matches. 32 rows remain without a matching published reference under that prior accounting. No MINERS exchange changes.

## Maintenance — corrected accounting of notebook II

The second supplied export was reopened and counted as 50 individual Markdown rows. Reconciliation supersedes earlier approximate remainder counts: 16 rows have a work/portal-level or candidate reference, 4 have only a related communication, 3 are repeated or mirror records, 3 are internal syntheses, and 24 remain without a selected bibliographic match. Some links are candidates (notably ORNL synopsis, IEEC PDF and Nick Cook edition). Row 11 repeats the title and URL of row 1; the two third-party mirror records do not establish file equality. A reference does not establish exact edition, rights or acquisition. Added five public scientific/administrative bibliographic pointers, including the 8 March 2024 historical-report announcement (related only). The original PDF for the ORNL synopsis was not directly verified; the annual report portals are distinct supplied URLs. No operational datasets, private material, full texts, or originals acquired, and MINERS exchange unchanged. No raw notebook metadata or private locator committed.

## Maintenance — follow-up on revised 24-entry list (2026-12-06)

The follow-up supplied by the author uses a different order than the original 50-row export; reconciliation is by title rather than row number. Nine entries already have work/portal-level or candidate references. Three additional public bibliographic pages were opened and added: DTIC institutional encyclopaedia entry, ORNL research library Technical Reports information page, and the Wikisource collaborative transcription of page 13 of the historical report. Four entries refer to reports, rehosting or testimony for which only related announcements are already listed. Eight other entries are not added in this pass, including the internal synthesis. These categories sum to 24 and do not imply file identity or rights verification. The supplied OSTI direct record URL failed to open; existing ORNL article-level reference retained. No full text, original bytes, private material or operational data aggregation; no change to MINERS exchange.
