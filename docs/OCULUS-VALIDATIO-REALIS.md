# OCULUS VI — VALIDATIO REALIS

## Release decisions

The six-campaign programme ends with measured validation, not a claim of general intelligence. The extractive assistant remains the default. Qwen2.5-0.5B-Instruct q8 failed all ten attempted selections in INTELLIGENTIA (two of twelve cases were not attempted because retrieval abstained). Mean inference 3.87 s; deterministic known-passage coverage 40%, Qwen 0%. Remove the main-dialogue Qwen activation path; keep the research code and results for reproducibility. No conclusion about other Qwen versions or tasks.

E5-small q8 plus RRF improved known-label development Recall@5 from 74.375% to 79.375%, MRR from 0.703125 to 0.784375 and nDCG from 0.696116 to 0.770146. All fifteen negative development queries had dense candidate matches; a high cosine does not establish answerability. Keep E5 as separate candidate exploration only, on explicit click, never changing the default answer or abstention. Do not deploy a cosine acceptance threshold. The threshold sweep uses development data only and applies the selected threshold to the frozen new suite for diagnosis, not promotion.

The optional release index uses the exact INTELLIGENTIA artifact from run 47653101627, artifact 15989142198, vector SHA-256 96a0f26d0dab1dca8439cf872f393f9668f30240628b2ab6e62e2035443a74ec and corpus SHA-256 93f067aeb88d53a87f33a4949eb1eeb830c601c8d04a102ed177d940024c8193. The site build restores a cached copy or downloads the measured artifact, verifies both hashes and row mapping, and binds it into the data and release manifests. If the artifact expires, is evicted or the live corpus changes, the optional feature is disabled rather than promoting untested vectors or blocking ordinary publication. CI cache is not durable archival storage. A renewed corpus requires a newly measured artifact and review.

## Final evaluation protocol

Freeze questions.realis.v1.json before evaluation. 60 additional cases: 12 factual, 12 paraphrases, 8 cross-language, 8 multidisciplinary, 8 unsupported, 8 context and 4 comparisons. No tuning on this set. This is a new held-out candidate set constructed by the same assistant from public documents, not independently human-adjudicated or blind. The qrels specify minimum supporting passages and are not exhaustive. Dense evaluation uses 48 single-query cases (40 positive, 8 negative), dispatcher evaluates all 60. The 120-question development suite remains unchanged. Record failed targets explicitly; do not lower them after seeing results. Precision@5 cannot be certified without pooled exhaustive relevance judgments. Provenance matching is not scientific truth or external-source verification.

The release audit performs actual E5 CPU inference on the frozen vectors, measures the previous and current lexical/dense/fused candidate rankings, records development-only threshold diagnostics, and tests the actual browser worker in Chromium. Tests must preserve original answer text, block automatic neural requests and reject a tampered vector before model loading. Browser timing is CI timing, not a Chromebook measurement. Existing deterministic and educational regressions continue separately.

## Reproduction and independent review

- Retrieve the exact INTELLIGENTIA artifact from https://github.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/actions/runs/47653101627/artifacts/15989142198 .
- Run the commands in .github/workflows/oculus-realis.yml on the archived corpus and snapshot; record SHA-256 and environment.
- Review question relevance in a blinded pool of lexical, dense and fused candidates. Mark relevant, partially relevant, unrelated or insufficient context; identify all additional relevant passages and assess actual factual claims separately. Ask an independent reviewer to sign/date their own review, not merely approve the benchmark author.
- On the physical target Chromebook: record browser/OS, available RAM, model cold/warm activation time, 20 question timings, browser failures, memory pressure and source navigation. Repeat with local model disabled. Do not send private questions or telemetry. A human reader should judge factual coverage, citations, naturalness and abstention.
- Public release does not imply the above independent or physical device review has occurred. Keep the report and negative outcomes; publish only verified bytes and disclose unmet goals.
