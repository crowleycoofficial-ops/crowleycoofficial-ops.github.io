# OBSERVATORIUM V — ANALYTICA

Offline scientific dossier builder for the five ACQUISITIO scholarly pilot topics. No automatic claim extraction, live acquisition, individual monitoring, scoring or publication.

## Epistemic classes

FACTUM (candidate documented observation), ASSERTIO (attributed claim), HYPOTHESIS (testable hypothesis), INTERPRETATIO (interpretation), CONTRADICTIO (candidate disagreement), INCERTITUDO (uncertainty), REPRODUCTIO (candidate reproducibility assessment), FALSIFICATIO (potential falsification criterion). Labels are proposed by a human and do not establish truth. All assessments remain unassessed and require review.

## Contract

Draft v0.5-draft binds every reference to an exact document and observation in a VERIFICATIO v0.4 ledger. Roles: supports, challenges, context, method; locator is an editorial pointer, not a verified quotation. All claims need limitations; only uncertainty may lack a reference. Hypothesis/reproduction/falsification require a test condition. Fact candidates require a support reference; contradiction candidates require distinct supporting and challenging documents (not proof that their contents actually conflict); reproduction candidates require a method reference (not evidence that an experiment was reproduced).

Ledger and observation digests are recomputed. Dossier output v0.5 has a deterministic SHA-256 digest; no signature or source authenticity claim. Metadata conflict and publication notice flags are inherited. Full text and independent evidence remain unverified. Reference roles, statement content, locator and conditions require substantive human evaluation. The JSON Schema describes the draft shape; the runtime additionally checks unique IDs, reference existence, roles, topic and NFC. No numerical truth score.

## Usage

```sh
python3 scripts/test_observatorium_analytica.py
python3 scripts/observatorium_analytica.py --ledger ledger.json --draft draft.json --output dossier.json
```

Drafts are supplied manually and remain local. See synthetic test fixtures for a complete draft example. Limits: 50 claims, 12 references per claim, 1 MB draft, 64 MB ledger. No third-party Python dependencies. Output must never overwrite inputs. No generated dossiers committed or published by CI.

## Acceptance

19 new offline unit tests plus 31 upstream tests. CI required before merge. Live acquisition, independent factual verification, content review and editorial release remain separate acceptance items. EDITORIA will address reviewed bilingual publication; no automatic conversion from a structurally valid dossier to a published article.
