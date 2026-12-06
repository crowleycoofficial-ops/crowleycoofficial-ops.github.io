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
