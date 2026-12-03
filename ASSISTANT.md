# Documentary assistant v0.7.0

Static, extractive assistant. The build generates a bilingual passage corpus from public historical articles, selected scientific records, project sections, methodology and book descriptions. It never imports private books or manuscripts. Ranking uses token matching, limited bilingual synonyms, inverse document frequency, title weighting and coverage thresholds. Returned passages are original contiguous sentences. Coverage is a retrieval heuristic, not confidence in truth. Sources link to dossier sections and their associated bibliographies; external papers are not fetched or independently evaluated at query time.

The browser checks corpus bytes and SHA-256 against the public unsigned manifest. Integrity is not authentication. Questions remain in memory until cleared or tab closes. No API credentials, telemetry, third-party model, network search, autonomous actions or server MCP. Session export is explicit and local. No automatic conversational coreference or generative synthesis. Build validates bilingual citation anchors; Node tests exercise actual corpus retrieval and abstention.

Run python3 build.py then node --test assistant.test.js.