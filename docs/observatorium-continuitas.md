# OBSERVATORIUM — CONTINUITAS (exploitation)

Proposed weekly scientific metadata cycle, Monday 04:17 UTC; five existing civil scholarly topics (materials, renewable energy, measurement uncertainty, manufacturing robotics, public health epidemiology). Three existing connectors, maximum 150 records per cycle. No arbitrary search, new source or individual monitoring. No publication or external integration. Workflow runs offline tests on PR; live collection only from main, after merge, on schedule or manual dispatch.

## State and review queue

First run replays the original OPERATIO metrology batch from run 47551516483 and verifies its original ledger hash. That artifact expires December 12, 2026; bootstrap must occur before expiry or be explicitly restored from a retained, verified copy. Subsequent runs recover the previous successful collection artifact from this workflow on main. If unavailable, the run fails; no silent reset. State contains original normalized batches, stable DOI-based replay, review queue and status summary. Deduplication is exact DOI or namespaced catalogue identity, not proof of independence. A later DOI can change a provisional document ID. New-to-registry is not publication recency or relevance. Notice and identity conflict flags are for review, not confirmed retractions. No automated claims or ranking by truth.

## Limits and maintenance

100 batches maximum, no silent eviction. Initial batch + five per week = 19 complete weekly cycles before capacity blocks the next cycle. Artifacts retained 30 days; download regularly into separately controlled storage. No permanent database or offsite backup is installed. No write permission to repository, no public publication. A degraded source result is explicitly reported and retained; job success indicates persisted valid state, not successful response from every source. If an artifact cannot be retrieved or replayed, do not advance. Before capacity is exhausted, archive the state and plan a reviewed migration; never discard provenance implicitly.

## Current receipt

PR 126: all three CI workflows successful; new note still awaits editorial review. Main deployment run 47555548723 built 34 Observatory HTML pages and uploaded the artifact, but Pages deployment failed; failed job retriggered. CONTINUITAS itself is a release candidate until CI and the first scheduled/manual real run are observed. No claim that the schedule is active before merge.
