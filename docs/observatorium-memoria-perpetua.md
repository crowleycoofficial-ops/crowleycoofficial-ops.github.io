# MEMORIA PERPETUA — daily civil scientific bibliography

Supersedes the weekly prototype in PR 127; do not activate both. Daily at 04:17 UTC (05:17 winter / 06:17 summer in France), plus initial run on merge and manual dispatch. The five existing civil scientific topics and three connectors are unchanged; at most 150 notices per day. No publication, arbitrary queries, personal profiling, or external system linkage.

## Persistence

Dedicated public Git branch `observatorium-memory` holds normalized original scholarly metadata batches (no author fields or full text), one immutable-by-convention file per UTC day, original metrology seed, derived index, and latest review/health summary. Git history is the durable primary storage, not expiring Actions artifacts. This branch is not deployed by Pages. Public visibility is intentional; never put private data, secrets, unpublished manuscripts or internal dossiers there. No force push. If history or integrity checks fail, no push. The initial seed is downloaded from the original OPERATIO artifact and pinned by ledger digest, available until 2026-12-12. First run must succeed before expiration, or a separately retained original seed must be verified and restored. GitHub token must allow contents writes to the dedicated branch; no write to main from the script. If branch permissions block it, report the failure rather than bypassing protection.

## Integrity and identity

Each daily archive is chained to its predecessor and fully revalidated. Index is rebuilt from the seed and daily batches before and after each collection; changes to persisted index or archive chain block execution. Exact DOI deduplication, separate namespaced source IDs for DOI-less documents (may double-count a later DOI match), cross-day alias conflicts exposed. No title similarity, scientific truth or independent evidence inference. Correction/retraction flags are source type labels only. The queue contains new registry identifiers and changed notice flags; no automatic drafting. The original seed and archived normalized metadata are retained, not raw HTTP bodies. Git commit history and hashes are not an independent backup or cryptographic signature.

## Capacity

366 daily archives per segment (up to 54,900 new raw notices, plus seed). Explicit stop before next collection if full; migrate with a separately verified archive before extending. No automatic deletion or rollover. Daily reruns skip an already committed UTC date. Degraded source reports are retained and labelled; storage success is not source success. Download/clone the dedicated branch independently for backup and test replay: `python3 scripts/observatorium_memoria.py --memory /path/to/observatorium-memory --verify-only`. A separate physical backup is not installed. No claim of indefinite availability.

## Receipt

Eight portal HTTP checks passed in OPERATIO rerun, job 145791015547. PR 127 had 118 passing tests; this branch includes a distinct archive implementation and 10 tests beyond the 108 baseline. CI, initial live daily collection, branch write and verified restoration must be confirmed before operational acceptance. The previous note in PR 126 still awaits editorial review. This workflow does not modify it.
