# Phase 0.3V-K — Knowledge-Pattern Reuse Benchmark

**Purpose:** test whether recurring canonical claim structures can be learned from a training capsule and reused on new records, with exact reconstruction and full representation-cost accounting.

## Dataset and split

Phase 0 is the frozen training capsule. Phase 0.2 is cumulative and includes the earlier Phase 0 claims, so the runner excludes every held-out claim whose ID already occurs in Phase 0. Only newly introduced Phase 0.2 claims are tested. Exact fixture-byte SHA-256 digests are recorded in the report. This is an incremental same-project probe, not independent-domain validation. The held-out claims never update the model.

## Method

Pattern signatures include predicate label, ordered argument roles, typed value shapes, qualifier keys/states/origins, and polarity, modality and uncertainty. Units and structural distinctions are preserved. Only training signatures occurring at least twice become patterns.

A template stores variable claim identity, references, typed argument/qualifier values, evidence references and glosses in ordered residual slots. Unmatched claims use a raw fallback. The decoder reconstructs the complete claim object and rejects unknown pattern IDs and malformed slots.

The Re-Pair comparator works on JSON lexical tokens and stores its vocabulary, rules and stream. XZ and Zstandard compress the same held-out canonical claim bytes. Pattern codec cost includes its complete pattern model, payload and framing. The shared 0.3S schema and decoder runtime are excluded and disclosed as shared infrastructure.

## Results

The runner writes `output/phase03vk_report.json` and `output/heldout_encoded.json`. Positive savings percentages mean the pattern codec is smaller than the baseline; negative means larger.

## Connection to the image-pattern objective

This phase tests whether knowledge graphs contain recurring symbolic structures that can be represented once and instantiated repeatedly. Those structures are candidate abstractions for a later experiment mapping symbols and relations to natural-image patterns. No pixels, photographs, image features or PBM carrier are processed here; visual usefulness and natural-image decoding remain unmeasured.

## Limits

The corpus is small, single-topic and shares project history. The benchmark tests deterministic structure reuse, not automatic extraction from prose, semantic equivalence, factual truth or independent source validation. No compression advantage is assumed; a complete-cost loss is a valid result.

## Run

```sh
python -m unittest discover -s Phase_0_3V_K/tests -v
python -m pip install zstandard==0.23.0
python Phase_0_3V_K/run_phase03vk.py
```

## Verified run 43 results

- GitHub Actions run 43 passed all 10 tests and the phase runner.
- Training: 27 claims; 3 recurring patterns were found (frequencies 2, 2 and 3).
- Held-out: 13 new Phase 0.2 claims; 0 pattern matches (0% coverage); all used raw fallback.
- Exact reconstruction passed; decoded and held-out canonical SHA-256 hashes match.
- Complete codec: 15,015 B = 3,544 B pattern model + 11,388 B payload + 60 B framing + 23 B container overhead.
- Baselines for the same held-out claims: 11,076 B raw; 1,388 B XZ; 1,336 B Zstandard; 5,034 B Re-Pair (114 rules; 4,239 B vocabulary/rule model).
- The pattern codec was 35.5634% larger than raw, 981.7723% larger than XZ, 1,023.8772% larger than Zstandard and 198.2718% larger than Re-Pair.

**Conclusion:** exact reconstruction succeeded, but the new claims did not reuse any learned pattern and the complete model made the encoding larger than every baseline. This is a negative result for this small, single-topic incremental corpus, not a general impossibility result.
