# Phase 6 external-source follow-up — verified run

- GitHub Actions run 29: https://github.com/wizekin/Knowledge-Compression/actions/runs/52831977787 — success.
- Offline Phase 6 tests passed; the original synthetic-fixture benchmark also completed.
- External experiment fetched **1,057 Wikidata result rows**, yielding **1,057 unique claims**, **781 entities**, and **4 predicates**. Exact query-response snapshot: 452,404 bytes; SHA-256 \`9763ba536709b5e8d03af2efd189d187f1e30a93b28cc7407db52b627c0633ab\`.
- Natural image: Earthrise - Apollo 8 (39292646471).png, CC BY 2.0; 1,294,464 bytes; SHA-256 \`944b12b5f1b824ade26340a008c7e249bb330880636a88c6f93b6730d2de7ef8\`.
- All eight strategies returned exact claim/evidence IDs for all generated structured queries (accuracy 1.0). This is expected from deterministic exact-ID indexing and is not semantic retrieval evidence.

| Strategy | Mean navigation operations/query | Serialized index bytes |
|---|---:|---:|
| Numeric ID | 1.00 | 104,115 |
| Knowledge graph | 4.74 | 68,868 |
| Flat synthetic canvas | 25.34 | 97,157 |
| Seeded-random address | 17.81 | 97,158 |
| Synthetic forest | 12.00 | 137,515 |
| Random forest | 12.00 | 137,516 |
| Natural-image patch address | 51.90 | 1,390,708 |
| Natural-image forest | 16.00 | 1,432,873 |

## Decision

The natural-image patch strategy was worse than every other strategy in both navigation operations and serialized storage on this 1,057-claim / 781-entity corpus. The natural-image forest reduced navigation operations relative to the flat natural-image layout, but still required more operations than the synthetic/random forests and had the largest storage cost. The quadtree result is consistent with the earlier finding that hierarchy adds overhead; this larger corpus shows the natural-image address mapping is not an advantage under the current feature ranking and assignment policy.

Do not promote natural-image addressing or forest navigation as an adopted retrieval method. Preserve this negative result. Any future attempt needs a different, pre-specified address assignment mechanism and must beat graph/numeric controls after including the full image cost.

## Scope limits

- The source corpus is independent of the Phase 3 synthetic fixtures, but all 1,057 statements come from one structured source (Wikidata); no independent multi-source fact checking was performed.
- The benchmark uses exact structured entity/property/entity queries, not natural-language questions.
- 100% exact retrieval reflects correct record lookup and evidence-link return, not the truth of the imported Wikidata statements.
- Image pixels supply non-semantic spatial addresses only; no semantic image decoding, image-carried text, or compression advantage is established.
- Timings are machine-specific and are not used to rank the strategies.
