# PATRIMONIUM I — image discovery

Expand the existing caption-group notice generator to every admitted portfolio category, including metalwork and whipmaking. Existing routes and caption-based IDs stay unchanged. These are photographic notices, not independently authenticated objects. Grouped captions do not imply one object. No invented material, technique, client, date, photo authorship or licence.

Existing image URLs, source hashes and WebP files remain stable. Google image sitemap associations are added for each canonical bilingual notice alongside galleries. Standard HTML img/alt and gallery-to-record links are verified. Schema.org ImageObject uses consistent image IDs, credit and recorded rights, with primaryImageOfPage and rights-enquiry link. No licence URL is invented.

The build emits patrimonium-report.json and checks coverage, image format, source integrity, canonical/robots, image alt and internal links. Existing production INDEXATIO verification remains separate. Google Search Console image-search baseline (2026-11-09 through 2026-12-06): no reported impressions or clicks, no page rows. This is not a full inventory of Google's image index. After deployment verify public report and sitemap, then measure image search impressions and clicks; the Google sitemap submission and URL inspection UI remain separate. No ranking or appearance is guaranteed.

References:
https://developers.google.com/search/docs/appearance/google-images
https://developers.google.com/search/docs/crawling-indexing/sitemaps/image-sitemaps
https://developers.google.com/search/docs/appearance/structured-data/image-license-metadata

## PATRIMONIUM II — public certification
The report now binds WebP bytes to their SHA-256 digests. A read-only post-publish workflow verifies the exact release, sitemap and report hashes, all sitemap-associated image bytes, HTTP 200, MIME, canonical HTML, img/alt and robots directives. Four workers, globally rate-limited to four requests per second; no redirects or off-origin fetches. It runs after successful push deployments and can be dispatched manually. A newer release during the audit fails certification. This does not certify real Googlebot visits, actual Google Images inclusion or ranking.

Search Console inspection on 2026-12-09: 4 of 14 gallery/index URLs indexed, 10 unknown; image performance rows 0 for 2026-12-01 through 2026-12-08 (recent data provisional). Prioritize the existing gallery URLs before asking Google to discover more records. No submission performed by this repository code.
