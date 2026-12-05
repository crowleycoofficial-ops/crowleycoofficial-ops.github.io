# Lux Ferox technical library / v0.8

## Import (Chromebook / browser)

1. Select the PDFs in the bilingual library's batch panel to compute local SHA-256 values.
2. Upload only files intended and authorized for public distribution, using [GitHub's authenticated upload page](https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/upload/main/library-input). The repository and site are public. Use unique filenames for editions; do not overwrite originals. No credentials in the portal.
3. Commit the batch. GitHub Actions builds the catalogue and publishes cleared original bytes and derived page indexes only. An unreadable PDF stays available with an explicit extraction failure status. An invalid file masquerading as a PDF blocks the build.
4. Browse the technical collection. Search notices, choose a document, search its indexed page text and follow an exact physical PDF page link. OCR fallback is French/English and can misread symbols.

Required publication metadata: upload a UTF-8 JSON sidecar named `example.pdf.json` alongside `example.pdf`:
```json
{"title":"Example materials research","author":"Author","language":"fr","edition":"2","version":"2026-01","date":"2026","provenance":"Source URL or accession","license":"License or rights statement","work_id":"example-materials","description":"Technical publication","publication_status":"approved","approved_sha256":"<actual SHA-256 of the cleared PDF>"}
```

Publication requires a nonblank author, provenance and license/rights statement, an explicit `publication_status` of `approved`, and `approved_sha256` matching the actual file SHA-256. Other fields are optional. Approval is an editorial attestation, not a legal verification. Missing or mismatched approval withholds the original and its derivatives from generated Pages; it does not make the underlying public Git repository private. Keep uncleared material outside public repositories. Revocation removes derivatives from the next successful build, not from Git history or third-party caches. The SHA identifies the byte-exact edition, while work_id can associate versions. Duplicate binaries share one published copy while all source records remain listed; no input is rewritten or removed. Git history retains previous commits but is not a substitute for a backup. Printed folio labels, semantic chapter parsing, structured tables and equation recognition are not implemented. Page text preserves layout when Poppler can extract it; the PDF remains authoritative.

## Boundaries and scaling

GitHub Pages is static, not an inference server or object store. GitHub browser upload allows at most 25 MiB per file and 100 files per batch. A conservative 850 MiB generated-site budget reserves space under the 1 GiB Pages limit. Large PDF libraries should use independent object storage with an explicit public catalogue and stable content-addressed links; migration is not configured in this release. OCR is bounded per page and expensive scans may exceed workflow runtime. Derived page data are cached by source digest and extraction schema; bump the schema when extraction behavior changes. No embedding model or inference endpoint is currently connected.

The separate v0.7 extractive assistant is unchanged. No uploaded PDF is automatically passed to a generative model. See `models/registry.json` for the intended independent model adapter boundary. The registry identifies a repository and its inspected revision, not a working inference service.

Run `python3 -m unittest -v technical_library_test.py`, `python3 build.py`, and `node --test assistant.test.js`. For PDF processing install Poppler and Tesseract with French and English language data.
