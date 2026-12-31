# Phase 0 Execution Report — GET H2 Nukleus

**Run date:** 28 December 2026  
**Status:** PARTIAL PASS — the first end-to-end slice and the direct PBM bitstream round-trip work, but Phase 0 is not complete.  
**Capsule ID:** `KC-PHASE0-GETH2-001`  
**Format:** `Knowledge-Capsule/0.1-demo`

## 1. What this experiment is testing

The purpose is to test whether the project can transform a few overlapping real-world sources into one inspectable symbolic knowledge object, serialize it as a deterministic bitstream, place those bits into a PBM P4 black-and-white pixel raster, and reconstruct the original canonical object through independent decoders.

This is **not** a test of ordinary word compression. It tests a first semantic representation: shared concepts and typed relations are defined once; claims instantiate those relations; source evidence remains separate; context groups related claims without removing their time scope.

## 2. Sources selected

The sources concern the same GET H2 Nukleus production-to-use chain from Lingen to Marl, but provide different perspectives.

| ID | Publisher | Publication date | Source role | Evidence locator | Source relationship / independence |
|---|---|---:|---|---|---|
| S001 | RWE Generation SE | 4 August 2026 | Producer / project announcement | Lines 18–29 | Project participant; the release is a joint partner announcement. |
| S002 | Evonik / C4-Verbund | 9 December 2026 | Industrial site / downstream-use announcement | Lines 57–75 | Evonik group companies participate in the project/site chain; useful customer-side perspective, not a fully independent audit. |
| S003 | ACER — EU Agency for the Cooperation of Energy Regulators | 13 November 2026 | Independent market and FID-monitoring report | Page 12, Figure 7, lines 400–409 | Institutional monitoring source independent of the project operators. |

Source pages:

- [RWE — GET H2 Nukleus gains momentum: First hydrogen from Lingen reaches Marl](https://www.rwe.com/en/press/rwe-generation/2026-08-04-get-h2-nukleus-gains-momentum/)
- [Evonik — Hydrogen from Renewable Sources Now Available to Companies at Marl Chemical Park](https://c4-chemicals.evonik.com/en/hydrogen-from-renewable-sources-now-available-to-companies-at-marl-chemical-park-318385.html)
- [ACER — European hydrogen markets, 2026 Monitoring Report](https://www.acer.europa.eu/sites/default/files/documents/Publications/ACER-2026-Monitoring-Report-European-hydrogen-markets.pdf)

**Source independence warning:** RWE and Evonik are different publishers and provide useful producer/downstream perspectives, but they are project or site participants and should not be described as statistically independent verification. ACER is the independent institutional monitoring source. An OGE-hosted copy of the RWE/partner announcement was deliberately not counted as a separate source because it reproduces the same announcement.

## 3. Capsule created

| Record type | Count | Purpose |
|---|---:|---|
| Sources | 3 | Separate publisher/source identities |
| Contexts | 1 | One project value-chain context with a defined time scope |
| Concepts / entities | 37 | Stable IDs independent of display labels |
| Predicate definitions | 21 | Reusable typed relationship definitions with ordered roles |
| Claims | 27 | Individual propositions with arguments and qualifiers |
| Evidence records | 11 | Source + locator + stance, distinct from the claims they support |

Eight claims have supporting evidence records from at least two distinct source IDs. The count is deliberately strict: a source was attached only where its cited passage supports that exact proposition, not merely because it discusses the same project.

### Shared claims with multi-source support

| Claim ID | Proposition | Supporting source IDs |
|---|---|---|
| CL001 | GET H2 Nukleus is located at Lingen. | S001, S002 |
| CL002 | RWE produces renewable hydrogen at Lingen. | S001, S002 |
| CL008 | Nowega operates part of the pipeline network. | S001, S002 |
| CL009 | OGE operates part of the pipeline network. | S001, S002 |
| CL018 | Parts of GET H2 Nukleus receive funding from the German federal government. | S001, S002 |
| CL019 | Parts of GET H2 Nukleus receive funding from the state of Lower Saxony. | S001, S002 |
| CL020 | Parts of GET H2 Nukleus receive funding from North Rhine-Westphalia. | S001, S002 |
| CL023 | Both RWE and ACER identify the Lingen project at 300 MW; RWE gives 2027 as the planned date for full capacity. | S001, S003 |

### Reuse of relationship definitions

| Predicate definition | Number of claim instances |
|---|---:|
| NETWORK_OPERATED_BY | 3 |
| AVAILABLE_FOR_USE_AT | 3 |
| RECEIVES_FUNDING_FROM | 3 |
| HAS_TOTAL_PROJECT_CAPACITY | 2 |

This shows that several claim instances can reuse one relationship definition. These definitions were authored for this prototype; this is **not yet automatic pattern discovery**.

## 4. Example: what one semantic record looks like

```text
CLAIM CL002
  CONTEXT: CTX001
  PREDICATE: P002 — PRODUCES
  PRODUCER:  E002 — RWE Generation SE
  PRODUCT:   E006 — Renewable hydrogen
  LOCATION:  E003 — Lingen
  QUALIFIER: time scope = reported by 4 August 2026
  EVIDENCE:
    EV002 -> S001, RWE, line 21
    EV009 -> S002, Evonik, lines 73–75
```

The sentence wording is a human-readable gloss, not the canonical identity. The stable structure is the context ID, predicate ID, typed argument roles, concept IDs, qualifiers and evidence references.

### Time is not discarded

ACER's report records that demand/offtake was **not publicly secured at the September 2024 FID** and describes the network as committed/future at that point. The same table's FID interpretation says anchor offtake was secured after FID. The capsule stores these as separate time-qualified claims (`CL025`, `CL026`, `CL027`). It therefore does not treat a 2024 status and a later status as a contradiction.

## 5. Decoder and query tests

**Canonical round trip:** PASS. A standalone decoder reconstructed the capsule object and its canonical JSON comparison matched exactly.

**Query checks:** 10 / 10 passed. These are deterministic lookups over the structured records, not natural-language understanding.

1. **Who is the producer named for renewable hydrogen at Lingen?** — RWE Generation SE — PASS
2. **Where did the first reported Lingen hydrogen delivery reach?** — Marl — PASS
3. **What full project capacity is stated, and what is its planned timing?** — 300 MW; scheduled for 2027 — PASS
4. **What was ACER's reported offtake status at FID?** — Not publicly secured at FID — PASS
5. **What later offtake status did ACER identify?** — Anchor offtake secured after FID — PASS
6. **What two use cases does Evonik report for renewable hydrogen at Marl?** — Energy carrier; chemical feedstock for industrial processes — PASS
7. **Does ACER's FID statement conflict with later anchor offtake?** — No. The first status is explicitly at the September 2024 FID; the second is after FID. — PASS
8. **Which pipeline operators are named by both RWE and Evonik?** — Nowega and OGE — PASS
9. **What context groups these sources and claims?** — The GET H2 Nukleus production-to-industrial-use chain from Lingen to Marl, with FID and 2026 updates kept in their temporal scope. — PASS
10. **Which predicate definitions are reused most often?** — NETWORK_OPERATED_BY (3), AVAILABLE_FOR_USE_AT (3), RECEIVES_FUNDING_FROM (3), and HAS_TOTAL_PROJECT_CAPACITY (2). — PASS

**Structural integrity checks:** all passed. The run checks that every predicate, argument role, referenced concept, evidence ID, source ID and context reference resolves.

## 6. PBM data representation — corrected implementation

The primary PBM output is now `capsule_data.pbm`. It is **not a drawing of the knowledge graph**. It is a binary PBM P4 carrier for the actual `capsule.kcnum` serialized data:

- Each PBM pixel represents exactly one bit of the numeric stream.
- `1` is black and `0` is white, following PBM P4 convention.
- Bits are interpreted most-significant-bit first within each byte.
- The PBM P4 raster bytes are byte-for-byte identical to `capsule.kcnum`.
- The width is a multiple of eight and the image area equals the exact bit count, so there are no padding pixels and no extra payload-length comment. The P4 header dimensions determine the number of meaningful bits.

For this run, the numeric stream is 13,796 bytes = 110,368 bits. The PBM dimensions are 32 × 3,449 pixels. Its raster is exactly 13,796 bytes and the complete PBM file is 13,807 bytes: an 11-byte P4 header plus the original raster bytes.

A separate `decode_pbm_to_kcnum.py` program parses the PBM header and extracts the raster. The extracted bytes were compared byte-for-byte with `capsule.kcnum`, then passed to the independent `decode_phase0.py` decoder. The resulting canonical knowledge object matched the original. **Both PBM-to-byte-stream and PBM-to-canonical-object round trips pass.**

`knowledge_capsule_graph_preview.png` and `knowledge_capsule_graph_preview.pbm` are optional human-readable diagrams. They are previews only and must not be confused with the data-bearing PBM.

## 7. Storage measurement

All byte counts below include the capsule's internal string table and structure for the numeric codec. The baseline is a readable text serialization of the same selected source records, concepts, predicate definitions, context, claims, qualifiers and evidence locators—not the original full articles.

| Representation | Raw bytes | XZ-9 bytes |
|---|---:|---:|
| Plain-language baseline | 15,353 | 4,244 |
| Canonical JSON capsule | 20,373 | 5,152 |
| KC-P0-NUMERIC string-table + tagged-value serializer | 13,796 | 5,388 |
| PBM P4 data file (numeric raster + header) | 13,807 | Not separately relevant |
| Optional graph-preview PBM | 182,013 | Not included |

The PBM data file is the numeric stream carried as pixels, so **do not add the `.kcnum` and `capsule_data.pbm` sizes together**: they are two representations of the same payload. The PBM adds only its 11-byte header in this run. Its storage result is therefore effectively the same as the numeric serializer plus the PBM header.

The numeric serializer's XZ result is **27.0% larger** than the plain-language baseline and **4.6% larger** than the compressed JSON capsule. Therefore this prototype does not demonstrate a storage win. Its raw output is smaller than the raw JSON, but XZ compresses the text forms more effectively.

The encoder and standalone decoder source files are 2,866 and 3,189 bytes. Those program files are not counted in the per-capsule exchange size because this test assumes both endpoints already have compatible software; this assumption must be included in any future complete system-cost comparison.

## 8. What passed, and what remains open

### Demonstrated

- Three real, overlapping source records can be kept distinct.
- Concepts are referenced by stable IDs rather than repeated definitions.
- Predicate definitions and their argument roles are reused.
- Claims and their supporting evidence are separate records.
- One claim can carry evidence from multiple sources.
- A context groups the claims without collapsing their time scopes.
- A standalone decoder reconstructs the canonical capsule exactly.
- A fixed, deterministic query set can retrieve the expected answers.
- A PBM P4 data file stores the serialized capsule as one black/white pixel per bit.
- An independent PBM reader extracts a byte-for-byte identical numeric stream.
- The extracted stream passes the independent capsule decoder and reproduces the canonical object exactly.
- An optional graph preview is kept separate from the data-bearing PBM.
- The storage result is measured honestly, including a fair text baseline.

### Not demonstrated

- Automatic extraction of reliable semantic claims from raw ordinary prose.
- Autonomous semantic learning or general understanding.
- Automatic discovery and promotion of reusable patterns.
- Compression advantage over the plain-language baseline or conventional compression.
- A general-purpose mathematical visual grammar that maps higher-level knowledge patterns and paths to the pixel bitstream. The present PBM is a direct carrier for serialized bits, not yet the final mathematical pattern/path encoding.
- Any semantic or storage advantage from natural photographs or forest paths.
- Full versioned source snapshots; the current source records retain URLs, publication dates, selected locators and curated evidence-note bundles, not full captured HTML/PDF bytes.
- Contradiction, negation and uncertainty handling across conflicting sources.
- Visual usability testing with people.

The SHA-256 values in this prototype cover the curated paraphrase-and-locator bundles. They are **not hashes of complete source documents**.

## 9. Next Phase 0 work

Do not start the large Forest Atlas. The next Phase 0 tasks should be:

1. Formalize the capsule fields and role type constraints in a versioned schema.
2. Add negative, uncertain and contradictory claims, and verify that a decoder does not merge them.
3. Keep the direct PBM data-bitstream implementation as the baseline; next test mathematical symbol/path encodings against it without replacing the exact bitstream round-trip.
4. Run a repeated-pattern scale test that includes the definition, every instance, schema, dictionary and reference costs.
5. Add full source snapshot/version identifiers or clearly defined source excerpt hashes before expanding the corpus.

**Phase 0 decision:** keep the semantic-capsule direction and continue the small prototype. Do not claim semantic understanding, visual decoding or compression efficiency yet. The evidence supports the feasibility of a canonical, source-linked knowledge object—not the full project vision.
