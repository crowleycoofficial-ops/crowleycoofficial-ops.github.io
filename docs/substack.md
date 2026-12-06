# Substack / Lux Ferox

Public RSS source: https://francoismathieu.substack.com/feed. No login or subscriber-only article retrieval. Historical full bodies are supplied by the author in the filtered public ZIP. Titles and short RSS descriptions retain their original language. Bilingual directory and per-record notices link to the original source. Records enter the documentary index and OCULUS as editorial notes, not scientific evidence. The public JSON is also consumable by MINERS; the separate MINERS editorial importer is implemented in its own repository.

The existing Pages pipeline runs every six hours and on push/manual dispatch. It restores the prior public JSON and Actions cache, merges by canonical URL, and preserves the last archive on RSS failure. If no previous archive or feed is available, the deployment fails rather than publishing an empty replacement. The author supplied a Substack export containing 76 newsletter records, of which 71 were published and available to everyone. The initial data/substack-archive.json contains the 71 public titles, subtitles, calendar dates and original URL slugs (2024-01-19 to 2026-11-25). Five drafts and the subscriber list were excluded. The 71 filtered public HTML bodies are included in data/substack-public.zip. The cache may be evicted; the published JSON is the primary retained snapshot. Removal of older records requires explicit archive maintenance.

Tests: python3 -m unittest -v test_substack_pages.py. Refresh: python3 substack_pages.py --refresh. Build: python3 build.py.

## Full public HTML import

The prepared `substack-public.zip` is committed at `data/substack-public.zip`. The filtered package contains only the 71 public HTML fragments and their checksum manifest. It excludes subscribers and drafts, active widgets and scripts. The build verifies IDs, provenance, SHA-256, file list, size limits and a strict HTML allowlist. It preserves original-language text and references, loads public image URLs lazily, and links to external video and original audio rather than embedding active third-party players. No arbitrary external document download occurs. References are not locally archived binaries. Historical full bodies enter the assistant corpus as original-language editorial passages. Review publication rights and content before merging.

## Documentary phase

Public original-language full-text search, deterministic multi-topic classification, assistant passage indexing, and a provenance-preserving MINERS metadata exchange. Topic-based book associations are suggestions, not citations. DOI/link matches and external references are labelled separately. Substack mirrors use original publisher canonicals and are excluded from the local sitemap; bilingual collection hubs remain indexable. No independent review is asserted.

## Local image preservation

Deployment attempts only public images already present in the approved archive, from the exact Substack S3 origin. No redirects, 8 MiB per object, 100 MiB published budget, format and pixel checks, SHA-256 manifest and cache reuse. Failed or over-budget images retain their original URL. The manifest reports actual archives, not attempted downloads. External PDFs and other documents remain references; rights and availability require separate verification.

## BIBLIOTHECA

Typed reference graph, DOI extraction, arXiv/Zenodo/SSRN identifiers, and bilingual reference library. Crossref/DataCite and Zenodo metadata resolution, HEAD probes only on exact approved origins with no redirects, 32 checks per deployment, cached results. HTTP denial or timeout is not classified as a dead link. Identifier resolution does not validate scientific claims. No external document binaries are copied automatically; the inventory identifies candidates for separately approved archival. The original article remains canonical. Regression fix: focused numeric queries require an indexed adjacent subject identifier.

BIBLIOTHECA reuses only explicitly publication-approved local PDF editions whose byte hash and source identifier match the existing technical library. The SSRN reference can therefore link directly to the existing approved copy. Other external documents remain candidates, without uncontrolled copying. SEO adds Dataset/DataDownload, breadcrumb and explicit mentions (not invented citations).

## SUBSTACK IV — CONVERGENTIA

Unified typed cross-platform catalogue from Substack, existing research notices (including Zenodo index and SSRN), book catalogue, approved local PDF editions and the BIBLIOTHECA reference graph. Strong shared identifiers group records without destructive merging; exact title matches are review candidates. The graph includes OCULUS passage counts and MINERS exchange IDs, not claims that remote ingestion has occurred. Existing collective repository index URLs do not identify individual Zenodo publications. All records retain their original scope and versions. No new external binary downloads in this phase.

## SUBSTACK V — PROPAGATIO

Public RSS 2.0 and JSON Feed 1.1, original publication URL as stable identifier, calendar-day precision retained, metadata only, no duplicate language items. Feed autodiscovery on generated pages. Crawlable FR/EN thematic hubs require at least three source records; the original Substack article remains canonical, mirrors excluded from sitemap. Reciprocal book links are explicitly thematic; research/library/AI/archive hubs link to the corpus and bibliographic graph. Local build audits feed order, canonical URLs, and sitemap uniqueness. No social account posting or search engine submission is implied. Discovery is not guaranteed indexing or traffic. Six-hour refresh remains the existing Pages schedule.

## SUBSTACK VI — PERFECTIO

Cross-artifact build audit: historical full-text coverage, normalized text equality, exact OCULUS passage/source consistency, MINERS metadata exchange parity, graph referential integrity, actual media and approved PDF SHA-256 verification, feed counts. Public report `substack-perfectio.json` is covered by both integrity and release manifests. Plain archived metadata is never reinterpreted as HTML; image rewriting uses constant-time lookup per match. Deployment still requires successful CI and verification of public release bytes. Media download outcomes, external reference resolution, and remote MINERS import are not inferred from offline tests. Future RSS records remain metadata unless an approved full-text package is supplied.
