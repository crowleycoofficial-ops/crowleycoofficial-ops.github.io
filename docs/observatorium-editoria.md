# OBSERVATORIUM VI — EDITORIA

Offline bilingual staging renderer for the five scholarly pilot topics. No automatic translation, fact verification, scheduled publication, network access or Git write. Existing news articles, RSS and sitemap remain unchanged. Output is a separate, prospective /fr/news/editions/ and /en/news/editions/ tree with article pages, indexes, separate RSS feeds, sitemap and manifest. Before live release, an editor must review the staged output and integrate its links and sitemap into the main site through a PR.

## Contract

Each local JSON bundle contains ledger, draft, dossier, article and review. See test_observatorium_editoria.py for a complete synthetic example. Dossier is recomputed from ledger/draft and compared exactly. Article v0.6 has bilingual title, summary and every claim statement/limitation/test condition, fixed claim IDs and dossier hash, safe slug, dated sequential bilingual revision notes. Source reference roles and flags come from the dossier, and public bibliographic URLs are derived from document IDs. An identity conflict blocks staging.

Review decision approved_for_staging binds the exact article digest and dossier digest; requires explicit acknowledgement of flags and declarations of source content review, translation review, preservation of limitations, and publication rights. These are editor attestations, not authenticated signatures or independent verification. Semantic equivalence, factual accuracy, copyright and revision history must be checked by the human editor. Structural parity does not prove translation quality. Revision history is declared; no prior-release append-only comparison in this version. All rendered claims retain the proposed class and unverified evidence status. No numerical truth score.

## Usage

```sh
python3 scripts/test_observatorium_editoria.py
python3 scripts/observatorium_editoria.py --bundle article-bundle.json --output /tmp/observatorium-editions
```

Repeat --bundle for up to 25 articles, sorted by initial publication date. All bundles needed for the editions index must be supplied at each build; no implicit deletion/merge into the live site. Output must be a new directory. No raw ledger/draft/review is copied into output. Manifest hashes use the existing canonical JSON digest function on the rendered string, not raw file bytes. HTML and XML escaped, canonical/hreflang and Article JSON-LD generated. RSS dates use UTC midnight because only day precision is recorded. Corrections remain in the article history; RSS item identity stays stable.

## Acceptance

19 new offline unit tests plus 50 upstream tests. No synthetic fixtures published. Real editorial review and integration remain pending; live acquisition still not certified. CONVERGENTIA and PERENNITAS will address controlled interoperability and end-to-end operational acceptance.
