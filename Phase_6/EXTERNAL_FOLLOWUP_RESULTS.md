# Phase 6 external-source follow-up — verified NASA-backed run

- PR #18 head: `4c3fbe8f121f6590ba86301cdb37372be980a10e`.
- Phase 6 workflow run [53022391060](https://github.com/wizekin/Knowledge-Compression/actions/runs/53022391060) completed successfully, including tests, the synthetic benchmark, the NASA-backed external benchmark, and report upload.
- Phase 6 report artifact: `Phase_6-reports`, artifact ID `18353376869`.
- Phase 6 tests: 14/14 passed, including deterministic JPEG decoding/patch feature extraction.
- External source: 1,057 Wikidata result rows, 1,057 unique claims, 781 entities, 4 predicates; 2,114 queries (1,057 positive and 1,057 negative). Raw response: 452,404 bytes; SHA-256 `506428a3b7efeb4fae6f39762f48b6bb688c766c68ae726db47b9951e1c01f28`.
- Natural image: official NASA Science Apollo 8 Earthrise photograph, credit NASA/Bill Anders. NASA-hosted JPEG: 80,048 bytes, 1,280 × 1,280 pixels; SHA-256 `28abd6a32f8d3a0f848072e32c7a1c268e4fe21e68d81ce5b49e74586f1dea22`. The run records NASA's media-use guidance URL and attribution in the JSON report.

## Results

All eight strategies achieved 1.0 exact structured-query accuracy (2,114/2,114) by returning exact claim/evidence IDs. This is expected for the deterministic exact-ID task and is not semantic retrieval evidence.

| Strategy | Mean navigation operations/query | Serialized index bytes |
|---|---:|---:|
| Numeric ID | 1.00 | 106,229 |
| Knowledge graph | 5.99 | 68,868 |
| Flat synthetic canvas | 25.34 | 99,271 |
| Seeded-random address | 17.81 | 99,272 |
| Synthetic forest | 12.00 | 139,629 |
| Random forest | 12.00 | 139,630 |
| Natural-image patch address | 37.45 | 178,214 |
| Natural-image forest | 16.00 | 220,181 |

The natural-image storage figures include the full 80,048-byte JPEG plus the corresponding address/index representation. Common source-capsule bytes are excluded consistently across strategies.

## Decision

The natural-image patch strategy was worse than numeric lookup, graph traversal, the synthetic grid, and the seeded-random address layout in navigation operations. Its serialized cost was also higher than those four controls after including the complete image file. The natural-image forest reduced operations relative to the flat natural-image layout, but still required more operations than the synthetic/random forests and had the largest storage cost.

This is a negative result for the tested non-semantic image-feature ranking and assignment policy. Do not promote natural-image addressing or forest navigation as an adopted retrieval method. Any future attempt needs a different, pre-specified address assignment mechanism and must beat graph/numeric controls after including full image cost.

## Scope limits

- Wikidata is one structured source; statements were not independently fact-checked or corroborated across independent sources.
- The benchmark uses exact structured entity/property/entity queries, not natural-language questions.
- 100% exact retrieval reflects correct record lookup and evidence-link return, not the truth of imported statements.
- Image pixels supply non-semantic spatial addresses only; no semantic image decoding, image-carried text, or compression advantage is established.
- Timings are machine-specific and descriptive, not used as the primary ranking criterion.
