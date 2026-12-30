# Phase 0.3V-K — Knowledge Pattern Reuse and Full-Cost Benchmark

**Status:** planned; not implemented.  
**Dependencies:** 0.3S and 0.3T.  
**Geometry dependency:** none. Geometry reuse is a separate optional experiment under 0.3U-G.

## Objective

Determine whether repeated canonical claim shapes, typed subgraphs, qualifier structures, provenance patterns, and registries can be stored once and reused across a growing corpus at lower total cost without changing the represented fields.

## Benchmark inputs

- Versioned 0.3S canonical records.
- 0.3T source/snapshot/locator records.
- Frozen machine-readable structured-source fixtures, with checksums and versioned field-selection rules.
- Increasing corpus sizes and a held-out set not used to discover patterns.

## Encoding variants

1. Independent record encoding.
2. Shared registry with direct references.
3. Automatically discovered structural patterns with variable slots and residuals.
4. Baselines: compact canonical JSON, XZ, Zstandard, and relevant grammar induction/compression such as Re-Pair or Sequitur.

Include difficult near-matches: reversed predicate roles, changed entity IDs, polarity, approximate/lower-bound values, units, temporal scope, evidence source, and contradictions.

## Full cost accounting

Count:
- Pattern definitions and identifiers.
- Schema, field names, code tables, and version metadata.
- Shared dictionaries and registries.
- Claim/entity IDs and references.
- Qualifiers, evidence, provenance, and residual data.
- Indexes, headers, and format overhead.
- Shared model cost, number of capsules/documents sharing it, and decoder-resource assumptions.

Report raw, compressed, one-capsule total, multi-capsule total, and amortized per-capsule costs. Do not call payload-only cost total compression.

## Required measurements

- Exact canonical reconstruction.
- Unique and reused pattern counts.
- Held-out coverage and residual rate.
- New model/registry bytes as the corpus grows.
- Marginal bits per new record.
- Break-even point for shared definitions.
- Runtime and peak memory.
- Cost vs XZ, Zstandard, and grammar baselines.

## Acceptance criteria

- Repeated runs reproduce exact totals.
- Exact decoding succeeds for all supported records.
- Near-matches preserve distinctions and do not silently merge.
- Any saving remains after all shared costs are included.
- Any pattern failing to reduce complete cost is not promoted as a compression mechanism.
- Source-to-record fidelity is measured only against deterministic source fields that the fixture can authoritatively expose; do not claim general semantic understanding.

## Decision rule

A repeated structure is not a compression result merely because it occurs more than once. The question is whether the full model plus held-out instances is cheaper than the best applicable baseline. If not, keep the result as a rejected compression hypothesis.
