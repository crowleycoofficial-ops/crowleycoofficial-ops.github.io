# INTELLIGENTIA v1 — measured local neural components

Two distinct experiments: E5 retrieval and Qwen sentence selection. Model weights are not fetched at initial page load. Inference is local; remote access downloads pinned model assets only, not a hosted inference service. Model downloads may be large and browser memory usage must be measured on target devices.

## Dense retrieval

- Encoder: Xenova/multilingual-e5-small, revision 761b726dd34fb83930e26aab4e9ac3899aa1fa78, q8 ONNX, Transformers.js 3.8.1. Model card: https://huggingface.co/intfloat/multilingual-e5-small ; ONNX export: https://huggingface.co/Xenova/multilingual-e5-small .
- Use query/passage prefixes, mean pooling and L2 normalization. Encode both localized versions unless texts and titles are identical. Truncate input text to 2000 characters and model maximum 512 tokens. Quantize normalized vectors to signed int8 and renormalize for cosine ranking.
- Index metadata binds exact corpus SHA-256, binary SHA-256, row IDs/languages, model and revision. Deduplicate ranking by document ID. Fusion RRF uses lexical top 8 and dense top 20; weights 1 and 0.8, offset 30. The parameters are experimental, not calibrated for answerability.
- Dedicated CI actually loads E5, builds vectors and measures lexical, dense and fused ranking on the same 95 single-query development cases (80 positive, 15 negative). Dense similarity always proposes candidates; it is not an abstention test. Negative scores are reported, not used to invent a safety threshold.
- Existing dialogue has an opt-in exploration control, hidden unless an explicitly installed vector artifact is listed in the public data manifest. Worker verifies binary and manifest; main thread checks returned IDs and displays only links to original records in a separate candidate panel. The normal answer and abstention do not change.
- Optional deployment: after independent review, supply the artifact directory containing manifest.json and vectors.i8 as OCULUS_DENSE_INDEX during the normal build. The import fails if bytes, model or corpus mapping differ. No automatic promotion from CI. An ordinary build publishes no vectors and never enables the control.

## Qwen

Existing pinned Qwen2.5-0.5B-Instruct q8 worker no longer emits generated factual prose to the visitor. It selects 1–3 sentence IDs (the validator admits up to four distinct IDs) from up to four already retrieved excerpts, each capped at 1600 characters. Worker validates strict JSON IDs, then the main thread reconstructs and checks exact offsets against the same source input. Only original sentences are rendered. [] or invalid output abstains. This is textual provenance, not factual entailment, relevance or a full answer. No arbitrary generated assertion can be displayed. The original source documents and their limitations remain visible.

Real CPU inference experiment on a fixed 12-case stratified development sample compares Qwen against deterministic lexical sentence selection on the same documents. Report tracks valid outputs, known passage coverage, abstentions, and latency. It does not measure linguistic truth or prove general reasoning; unknown questions lacking candidates are not sent to Qwen. No fabricated model results. Real browser and independent relevance tests remain necessary.

## Validation

Standard CI exercises pure verification, exact source spans, index identity and prior retrieval/cognition regressions. Separate neural jobs retain vector artifacts and measured reports; they do not deploy, modify main or promote a model automatically. No model replacement before measured benefit. Qwen output safety comes from an exact extract-only contract, not similarity as an entailment proxy.
