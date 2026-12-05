# OBSERVATORIUM III — ACQUISITIO

Pilot scope: public scholarly metadata; five fixed civil scientific topics. No arbitrary search, personal dossiers, full-text downloads, private connectors or automatic publishing. The registry remains the original FONTES catalogue; pilot status is documented separately here.

## Interfaces

- Crossref: https://www.crossref.org/documentation/retrieve-metadata/rest-api
- Zenodo: https://developers.zenodo.org/
- Europe PMC: https://europepmc.org/RestfulWebService

Documentation consulted, live end-to-end execution not yet certified. Offline fixtures are synthetic, not evidence of live acquisition.

## Execution

```sh
python3 scripts/test_observatorium_acquisitio.py
python3 scripts/observatorium_acquisitio.py --topic materials --output /tmp/observatorium-batch.json
```

GitHub Actions has a manual dispatch with one of five topics. Read-only permissions, artifact retention 7 days, no commits or public news updates. No cron. Review outputs before any reuse.

## Limits

One page per source, at most 10 records per source, 30 records per run. Maximum 3 attempts per source, timeout 15 seconds per request, max 2 MB response, no redirects. Bounded retries for transient errors; long or date-based Retry-After stops this run. HTTP 403 is not retried. The status is degraded and exit code 2 if a source fails or records are malformed. Output saved atomically, no persistent resume cursor or cache yet. No authors, abstracts or personal identifiers copied. Hash identifies received bytes; raw payload is not retained and the hash alone does not establish authenticity. Metadata may contain errors and is unreviewed. Cross-source deduplication, corrections and evidence validation belong to IV.

## Acceptance

14 offline tests + successful CI. A manual live run is required before claiming live acquisition verified. No claim of live verification is made here.
