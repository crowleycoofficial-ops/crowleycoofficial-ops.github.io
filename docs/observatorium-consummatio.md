# CONSUMMATIO — clôture du cycle / operations runbook

## Réception / acceptance baseline

PERSISTENTIA PR 157 merged after five successful checks, 288 unit tests. Main push run 47581465008 verified and persisted the first scientific snapshot (398956 bytes, 11 files) at archive commit 742287f63e75bc526a795a3cf76c64d399e8cac0. Snapshot source 157b0aada7cb13f7be97d3737d07912182b13e5b, manifest 691a4632fcacfbfb8213b37b12b5d9e98e6f4d889b81920787c33969220c3e27. Memory branch observed on 2026-12-05: 1 day, 150 records, 145 identifiers, 115 new references in latest queue, 15/15 successful queries. These are historical observations, not live availability guarantees.

Final acceptance runs 300 expected cumulative unit tests, replays the existing memory and verifies latest summary and SPECULUM against the archive, checks initial scientific snapshot anchor and all archived snapshots, builds the 36 existing HTML pages and two RSS feeds in temporary storage, verifies 12 fixed public routes via bounded HTTPS GET. The HTTP probe is not a browser/rendering test and checks the currently deployed site, not unpublished PR HTML. Acceptance workflow is read-only and manual or PR-triggered, with 30-day report. Failed HTTP checks are retained as unverified, never treated as proof of absence. No additional collection or monitoring schedule. No new development campaign after this release; failures are maintenance issues.

## Exploitation / operation

- Public portal: https://crowleycoofficial-ops.github.io/fr/news/ and https://crowleycoofficial-ops.github.io/en/news/ ; SPECULUM under each /news/speculum/. Review status rather than trusting cached counts.
- MEMORIA PERPETUA: existing schedule 04:17 UTC daily, best effort GitHub Actions (not a guarantee). 366 archived days maximum; inspect workflow and degraded reports, calendar gaps and freshness. A daily count is metadata, not independent evidence. Missing branch currently requires original seed artifact to initialize; preserve branch and export an independent backup before expiry/deletion. Do not silently reset history. Editorial packets are review-only and expire after 30 days.
- PERSISTENTIA: manual workflow from main, one immutable-by-workflow snapshot per source commit; 64 snapshots maximum. Existing archive branch is public; no secrets or private information. Verify with scripts/observatorium_persistentia.py verify-archive <archive>/snapshots. Restore individual snapshot to new directory with restore --output. Recompute using matching checkout and Python runtime. Back up both branches independently; Git hashes are not signatures or offsite backup.
- Editorial review: prepare and verify source claims, translations, limitations and rights before staging. PUBLICATIO I remains a proposed metrology reading note, not human-approved. Do not merge as reviewed without actual editorial approval. No automatic scientific publication. The 12 public topics are not 12 automatically collected domains; live collection covers five fixed civil topics.
- Troubleshooting: distinguish acquisition degraded, archive integrity failure, stale snapshot, publication pipeline failure, and browser/client failure. Inspect logs; never invent missing values, waive checks, force push or discard evidence. If archive capacity reached, explicitly plan migration in maintenance, not a new build campaign.
- All causal and statistical reasoning fixtures are bounded educational models; no autonomous discovery, independent laboratory reproduction, general scientific truth adjudication or validated external integration. Archive retains selected chain reports, not all previous CI artifacts.

## Maintenance boundary

CONSUMMATIO closes the planned build cycle. Ongoing operation and corrective maintenance remain necessary. Final acceptance is conditional on actual workflow and deployment results. Any future substantial scope expansion is a separate version, not another required campaign.
