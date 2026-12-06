# CERTIFICATIO — clôture de développement, 2026-12-06

Baseline: audit of 5 December 2026, commit b2769a2, subjective 51/100, 467 HTML pages, 17 pages tested. This is a remediation register, not a new independent score or legal/security certification.

Prior PR 159 merged. PR 160 merged at 9605de1d977716ee41e06dd628e2047fa515387a after all three workflows succeeded (47585238112, 47585238228, 47585238117). Production deployment must be checked separately. Final PR pins direct official actions in pages, oculus-master, oculus-validatio, oculus-motus to commits resolved from the upstream tags. Write permissions restricted to deploy job. Other workflows remain outside this pinning pass; transitive dependencies not audited. README updated. Shared navigation on Observatory, legal/privacy footer links, bilingual home titles, contact intent, new Chromium regressions.

| Audit ID | Disposition |
|---|---|
| A1/A2 | Site generation blocks unapproved PDFs and derived text; four withheld. Public Git history and current files remain accessible, rights unresolved. |
| A3 | SSRN notice follows actual publication and provides download when approved. |
| A4 | Instagram and email; noncommercial portfolio scope, no invented phone or response SLA. |
| A5 | Partial legal/privacy pages; actual legal classification, font/data flow and retention still open. |
| A6 | Opt-in MASTER, verified preview <=256 KiB; actual device performance, model compression and memory not yet measured. |
| A7 | Five primary nav entries, 11 destinations; shared Observatory nav in final PR, Chromium checks pending. |
| A8 | Short workshop overview; full original corpus and anchors preserved. |
| A9 | Eleven empty topics moved to a collapsed, explicitly labelled disclosure on both language homepages; all routes preserved. |
| A10 | Registry labels independent review not established; external Zenodo record/version remains unresolved. |
| A11 | Contact/price/training intent, no claim of current sales; final tests pending. |
| B1 | Social images remain incomplete. |
| B2 | Descriptive localized home titles in final PR. |
| B3 | No invented lastmod; complete sitemap exclusion review outstanding. |
| B4 | Contextual human/agent llms.txt. |
| B5 | Corrected FR/EN article, category, homepage and RSS summaries to attribute the distinction to editorial analysis; Executive Order 14434 verified on the official White House source (2026-09-29). Article v1.1, original publication date preserved. |
| B6 | Pinned MINERS revision and dated successful CI link; historical counters not independently recomputed. |
| B7 | Large binary migration and workflow consolidation deferred, no risky destructive changes. |
| B8 | README updated; no blanket LICENSE without owner permission. |
| B9 | Four critical workflows pinned; no site-wide CSP until resource/inline-script inventory and browser validation. |
| B10 | Navigation targets >=44px; full axe/mobile/screen reader re-audit pending. |
| B11 | Public profile separation still requires decision and architecture review; not changed. |

No new score claimed. Repeat independent audit after final successful deployment; evaluate live CWV and full 3D/audio on actual hardware. Do not equate green CI with scientific validity.
