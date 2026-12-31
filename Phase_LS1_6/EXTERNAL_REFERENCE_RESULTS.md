# LS-1.6 external reference benchmark results

**Run:** GitHub Actions `53026600165`  
**Benchmark class:** `human_annotated_external_reference` (not the machine-labelled primary benchmark)  
**Evaluation status:** complete for this frozen reference benchmark

## Frozen data and provenance

| Source | Total | Train | Validation | Test |
|---|---:|---:|---:|---:|
| WiC v1.0 | 7,466 | 5,428 | 638 | 1,400 |
| MCL-WiC English-English | 10,000 | 8,000 | 1,000 | 1,000 |
| **Combined** | **17,466** | **13,428** | **1,638** | **2,400** |

- Canonical benchmark SHA-256: `786c4d646e66a9719253485c2c3fb55c06a59d2173c2e92fd66ccd2b34fa28c8`.
- WiC archive SHA-256: `f1a2fb67d903c5b9b1180f1035d4228f7c0254e8f5f868d556235457046bd4b2`.
- MCL-WiC data archive SHA-256: `595008e12a88c701850ddd0ca1e42d2a3385d51a6bac451f358f2d770b0ce6e0`.
- MCL-WiC test-gold archive SHA-256: `e94a0acbf035610c86efa327dcf156159159e2c37627e78b64098a7242f11e62`.
- Duplicate audit: one exact duplicate group inside the WiC training split; zero near-duplicate pairs at Jaccard threshold 0.90; no cross-split leakage.
- Official source splits were preserved. No test resampling or threshold tuning was performed.
- Labels are upstream human-curated/manual. No project human annotation, adjudication, or participants were used. These data are secondary reference sets only.

## Overall held-out test results

Abstentions count as incorrect in all-instance accuracy. Selective accuracy is reported only on the subset where the method selected both target senses.

| System | Selected | Coverage | Selective accuracy (95% Wilson CI) | All-instance accuracy (95% Wilson CI) |
|---|---:|---:|---:|---:|
| Development global-majority baseline | 2,400 | 100.00% | 50.00% [48.00%, 52.00%] | 50.00% [48.00%, 52.00%] |
| Development lemma-majority baseline | 2,400 | 100.00% | 48.79% [46.80%, 50.79%] | 48.79% [46.80%, 50.79%] |
| LS-1.2 | 104 | 4.33% | 68.27% [58.81%, 76.43%] | 2.96% [2.35%, 3.72%] |
| LS-1.3 | 877 | 36.54% | 55.19% [51.88%, 58.45%] | 20.17% [18.61%, 21.82%] |
| LS-1.5 | 102 | 4.25% | 67.65% [58.07%, 75.94%] | 2.88% [2.28%, 3.62%] |

## Per-source results

| Source | System | Coverage | Selective accuracy | All-instance accuracy |
|---|---|---:|---:|---:|
| WiC | LS-1.2 | 3.07% | 67.44% | 2.07% |
| WiC | LS-1.3 | 26.07% | 58.36% | 15.21% |
| WiC | LS-1.5 | 3.07% | 67.44% | 2.07% |
| MCL-WiC | LS-1.2 | 6.10% | 68.85% | 4.20% |
| MCL-WiC | LS-1.3 | 51.20% | 52.93% | 27.10% |
| MCL-WiC | LS-1.5 | 5.90% | 67.80% | 4.00% |

## Paired comparisons

Exact two-sided McNemar tests were performed on identical test instances. Difference is the second named system minus the first.

| Comparison | Accuracy difference | Exact p-value |
|---|---:|---:|
| Global majority → LS-1.2 | -47.04 percentage points | 5.81 × 10⁻²⁹² |
| Global majority → LS-1.3 | -29.83 percentage points | 8.94 × 10⁻¹⁰⁰ |
| Global majority → LS-1.5 | -47.13 percentage points | 1.55 × 10⁻²⁹² |
| LS-1.2 → LS-1.3 | +17.21 percentage points | 7.50 × 10⁻⁹² |
| LS-1.2 → LS-1.5 | -0.08 percentage points | 0.50 |
| LS-1.5 → LS-1.3 | +17.29 percentage points | 5.99 × 10⁻⁹³ |

## Interpretation

1. **None of the three LS methods generalizes successfully on this binary WiC reference test.** Their all-instance accuracies are far below the 50% global-majority baseline.
2. LS-1.3 has the highest coverage (36.54%) and the best all-instance accuracy (20.17%), but still substantially underperforms both simple baselines. Its selected-only accuracy is only 55.19%.
3. LS-1.2 and LS-1.5 obtain higher selected-only accuracy (about 68%), but select only about 4% of pairs. This selectivity does not compensate for their extremely low coverage.
4. LS-1.5 does not significantly differ from LS-1.2 on this test (McNemar p = 0.50); no improvement claim is supported.
5. The source-specific results show the same pattern on both datasets. MCL-WiC is an inventory-independent task, while the evaluated systems rely on OEWN/WordNet synset identity; this inventory mismatch is an important limitation, not an excuse to reinterpret the poor scores as success.

**Decision:** do not adopt the LS-1.3 role-weighted scorer or LS-1.5 contrastive scorer as a general lexical-semantic solution on the basis of these results. The results support further research into candidate coverage, target alignment, sense inventory mapping, and contextual evidence. They do not establish general semantic understanding.

## Remaining LS-1.6 requirement

This is a human-annotated external reference benchmark. The project still needs at least two independent, licensed **machine-labelled** sources with labels deterministically derived from machine-readable sense associations. Those sources must be frozen and audited separately; do not merge their scores with the WiC/MCL-WiC reference results.
