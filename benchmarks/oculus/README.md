# OCULUS DIAGNOSTICA v1
Measurement only. Source snapshot: 02313e87be31a8792d22e58f7c5b4da16f821c9e. Production code unchanged.

Run:
```sh
python3 benchmarks/oculus/build_corpus.py diagnostica-corpus
node benchmarks/oculus/run.cjs diagnostica-corpus/assistant-corpus.json diagnostica-report.json
```
For a full site build use site/assistant-corpus.json instead. For a live measurement, archive the deployed corpus, manifest and exact deployed JS bytes separately and verify SHA-256; do not compare a live corpus and unrelated code as the same baseline.

120 manually drafted cases, eight strata. Expected IDs are minimum supporting records based on the committed source documents, NOT exhaustive independently adjudicated relevance judgments. All IDs must exist or the benchmark fails before scoring. The five-result precision is a lower bound and has a ceiling of 1/5 on single-known-positive cases; do not use 75% as a gate until candidate pools are judged. Recall and nDCG use only known labels. The benchmark is a candidate gold set pending human review; freeze a held-out partition before threshold tuning.

Raw focused lexical results are scored at K=5 on 95 cases (80 positive and 15 negative), excluding 15 contextual and 10 comparison cases. Dispatcher evidence is scored separately on all 120; context setup is executed through the real dispatcher, not injected into memory. The actual guide often returns at most three documents. Unknown/clarification/unavailable are separately visible in raw rows; abstention is a proxy, not a judgment of every claim. Unmapped or ambiguous excerpts are not credited. Semantic snapshot, console cards, browser/model loading and Qwen are NOT exercised; this is not browser/Chromebook latency or end-to-end linguistic quality. Substack questions target known metadata notices; full-body coverage is counted but body-level relevance must be separately annotated. MINERS/SkyWatch questions measure descriptions in the public corpus, not independent technical validation.

No threshold gate on baseline performance. Review false negatives, false positives and additional relevant candidates manually. Preserve corpus, code, fixture digests and raw report. The repository build may differ from live cached Substack content. No production modification, no telemetry.
