#!/usr/bin/env bash
set -euo pipefail
npm install --prefix .cognitio-deps --ignore-scripts --no-audit --no-fund --save-exact @huggingface/transformers@3.8.1
pkg=.cognitio-deps/node_modules/@huggingface/transformers
mkdir -p site/cognitio/runtime
cp "$pkg/dist/transformers.min.js" site/cognitio/runtime/
find "$pkg/dist" -maxdepth 1 -type f \( -name 'ort-wasm*.wasm' -o -name 'ort-wasm*.mjs' \) -exec cp {} site/cognitio/runtime/ \;
test -n "$(find site/cognitio/runtime -name '*.wasm' -print -quit)"
cp "$pkg/LICENSE" site/cognitio/runtime/TRANSFORMERS-LICENSE.txt
ort=.cognitio-deps/node_modules/onnxruntime-web
if test -f "$ort/LICENSE"; then cp "$ort/LICENSE" site/cognitio/runtime/ONNXRUNTIME-LICENSE.txt; fi
du -sh site/cognitio/runtime
test "$(du -sb site | cut -f1)" -lt 1000000000
