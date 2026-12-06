# PROBATIO — final acceptance protocol

## Release gates
1. The final revision must pass the existing Pages build, MASTER real WebGL review, optical lifecycle tests and VALIDATIO browser regression.
2. The consolidated Observatorium source validator and deterministic test discovery must be observable in a successful CI job.
3. Before upload, extend the release manifest after MASTER, VOX and COGNITIO assembly. After deploy, compare the public manifest and each listed resource against exact build bytes. Fail closed on missing or changed resources.
4. Record the actual merge commit and public verification log; do not infer production from a PR result.

## Human/independent acceptance (not covered by CI)
- Real Chromebook, cold and warm activation: transfer, decode, initialization, GPU frame time, visible gaze and eyelid closure, voice.
- Keyboard, zoom 200%, 320px reflow, screen reader and contrast review in both languages.
- Twenty unscripted questions: topical shift, unclear pronouns, unknown concepts, comparison, numeric ambiguity, negative and scientific input, contradictions, sources and abstention. Assess relevance, not only syntactic citations.
- Explicit Qwen activation: model download, memory, latency, groundedness and citation relevance. No automatic download.
- Independent auditor checks the release hash, dates, methods and public behavior; no assumed score improvement, WCAG compliance or general intelligence claim.

No new public pages or cognitive features in this final verification extension.
