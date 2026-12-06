# CI map — ECONOMIA

- pages.yml: validates PRs and publishes main; only superseded PR runs may be cancelled. Production remains serialized and post-deployment checks remain mandatory.
- oculus-master.yml: assembles and verifies the unchanged original GLB, deterministic gzip transport (level 9 with level 6 fallback if larger), actual WebGL cache/morph/eyelid review, loading stage timings. No claim of a measured physical-device FPS gain.
- OCULUS thematic workflows: retain targeted tests, VOX and COGNITIO independently.
- Observatorium PERENNITAS: shared automatic source validation and unittest discovery covering ACQUISITIO, VERIFICATIO, ANALYTICA, EDITORIA, CONVERGENTIA and FONTES. Legacy workflow files remain manually dispatchable, including acquisition pilot; specialized reports and scheduled/persistent workflows unchanged. No scientific validation removed. Main branch protection reported disabled when audited; check new required-status settings before changing workflow names.

## Performance baseline
Original 84,985,048 bytes; prior gzip 63,172,647 bytes; preview 83,572 bytes from NEXUS MASTER review. Fixed chassis index buffer 23,830,548 bytes (1,985,879 triangles × 3 × 4). ECONOMIA avoids the prior boxed array/copy, coalesces pointer transforms to animation frames, and prevents redundant raw-model retry on parser failure. GPU frame time and real device memory remain unmeasured; review timings are CPU/wall-clock diagnostics, not hardware FPS. Original SHA-256 and exact geometry remain unchanged.

VOX audition on PR: compare the serialized spoken bank against the merge base and generation-script changes. If unchanged, skip dependency install, model retrieval, generation and artifact upload. Manual runs and indeterminate comparisons still audition. Production voice verification remains unchanged.
