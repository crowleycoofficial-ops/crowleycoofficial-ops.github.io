# OBSERVATORIUM VII — CONVERGENTIA

## Interoperability boundaries

Existing OCULUS CONVERGENTIA I (artifex/convergentia) consumes pinned MINERS aggregate reports, schema oculus.convergentia.v1; it explicitly excludes individual record URLs, raw publications and automatic evidence admission. EPISTEME I (artifex/episteme) is a synthetic educational claim ledger, not an external evidence importer. Both contracts remain unchanged. The new observatorium.convergentia.v1 is a separate offline scholarly reference envelope for manual exchange, not a compatible replacement for either existing schema. MINERS and OCULUS may consume it only through a future reviewed adapter; no live integration, scheduling, external system write, private repository access or ingestion of SkyWatch data is implemented.

## Contract

Input: VERIFICATIO v0.4 ledger, ANALYTICA v0.5-draft and dossier. Recompute dossier from ledger/draft and require exact equality. Export only DOI references in the five fixed civil scholarly topics already supported by ACQUISITIO. DOI-less or conflicting identities are excluded and counted. No author/person metadata, query, title, abstract, location, free-text claims, full text or arbitrary URLs exported. The DOI is a document pointer, not evidence. Envelope contains producer, topic, ledger and dossier digests, sorted DOI references, source catalogue labels, observation and response digests, retrieval timestamps, explicit notice flags and unverified review states. Independent evidence count is null. The canonical JSON exchange SHA-256 binds structure; it does not authenticate the producer. Consumer validation checks structural contract and digest, not actual source contents. A malicious party could recompute hashes. No signature or trusted registry is claimed.

Compare two explicitly supplied snapshots of the same topic to report added references, missing references, changed observation IDs and changes to notice flags. Snapshot difference does not establish chronological succession, retraction, correction validity, independent corroboration or deletion. Retain both input envelopes. No automatic changes to a scientific claim or published article. This is a review-only handoff.

## Commands

```sh
python3 scripts/test_observatorium_convergentia.py
python3 scripts/observatorium_convergentia.py export --ledger ledger.json --draft draft.json --dossier dossier.json --output references.json
python3 scripts/observatorium_convergentia.py validate references.json
python3 scripts/observatorium_convergentia.py compare previous.json references.json --output differences.json
```

All files local, no network. Output path must be new. Limit 600 distinct references plus excluded identities, 3000 observations per reference, 8 MB envelope. Input ledger and draft retain upstream limits. No Python dependencies outside stdlib.

## Reception

19 new offline tests plus 69 upstream tests. CI required before merge. Tests use synthetic fixtures, no real publication or external import. Cross-system live integration, live acquisition and editorial publication are not certified by these tests. PERENNITAS must separately document the actual operational boundaries and remaining acceptance checks.
