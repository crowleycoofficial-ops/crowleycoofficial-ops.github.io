# CONVERGENTIA I — public aggregate exchange

Producer: MINERS public `observatory/latest.json` schema 1. Consumer: OCULUS observatory only. No change to MINERS, no crawler, no raw publications, no training or retrieval-index ingestion.

## Contract
- Input fixture is the original public report at a pinned upstream commit, checked against its Git blob SHA-1.
- Output `oculus.convergentia.v1` has the upstream commit, blob identity, SHA-256 of original bytes, run ID, timezone-aware collection time, source-local counters, response statuses and reported response digests.
- The manifest binds the normalized JSON to its byte count and SHA-256. These hashes are integrity checks, not signatures or scientific validation.
- Failed responses keep cumulative totals; absent values remain null. Counts are not cross-source deduplicated.
- Same-time identical replay is unchanged; older or conflicting same-time snapshots are rejected by the comparison function.
- Only aggregate metadata is exported. Publication bodies, URLs of individual records, queries and code are not copied to the public exchange or the model.
- Publication review, reproduction and evidence admission are separate processes. No automatic transition from collected metadata to a scientific claim.
- The initial fixture is pinned; there is no scheduled synchronization. Future snapshots require a new verified upstream source and review.

Run:
```sh
python3 -m unittest discover -s artifex/convergentia -v
python3 artifex/convergentia/exchange.py convergentia-output
```
