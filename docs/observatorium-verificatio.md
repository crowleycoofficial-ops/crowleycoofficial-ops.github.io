# OBSERVATORIUM IV — VERIFICATIO

Offline processing of ACQUISITIO v0.3 scholarly metadata only. Ledger version 0.4. No new acquisition, no personal monitoring, no automatic publication.

## Contract

- Validate source report, timestamp, count, DOI, public document identity and review state.
- Exact normalized DOI identifies a document, not a claim. Without DOI, identity is namespaced by catalogue. A later unambiguous DOI associates an earlier catalogue observation; conflicting DOI aliases remain flagged and are not used to merge DOI-less records. IDs of provisional catalogue-only groups can change once a DOI is known.
- Retain source record, response SHA-256, observation SHA-256, input batch IDs and failed report status. Identical observations and batches are idempotent.
- Replay from retained input batches yields a deterministic output independent of input order. Historical observations remain available; metadata disagreements are explicit. No arbitrary choice of a true title or date.
- Catalogue count is not independent evidence count. The latter remains unknown (null).
- CORRECTIO flags explicit publication-type labels only. Retraction/correction notices may refer to another work; no target relationship is inferred. No live retraction database query; retraction status always unverified. Missing flag is not evidence that a work is valid.
- Hashes establish byte-level consistency only if compared with trusted references; they do not prove source authenticity. Raw HTTP bytes are not retained by ACQUISITIO, so response hashes cannot be independently recomputed here. Ledger digest excludes itself; no signature or immutable chain is claimed.

## Usage

```sh
python3 scripts/test_observatorium_verificatio.py
python3 scripts/observatorium_verificatio.py batch1.json batch2.json --output ledger.json
```

100 batches maximum, 4 MB per file, existing ACQUISITIO per-source limits. Retain the original batch files to replay history. Output is local and review-only. No persistent storage or automated ingestion added in IV. Synthetic tests do not establish live acquisition or real-world retraction coverage.

## Reception

17 offline tests plus 14 upstream tests. CI required before merge. Live acquisition acceptance remains outstanding. ANALYTICA consumes reviewed references and distinguishes facts, hypotheses and uncertainty; it must not treat this ledger as scientific verification of claims.
