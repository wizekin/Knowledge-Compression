# Phase 0.2 Execution Report — Incremental Knowledge Integration

**Run date:** 28 December 2026  
**Status:** PASS for incremental structural integration and exact round-trip; semantic extraction remains manual.  
**Capsule ID:** `KC-PHASE0-GETH2-001`  
**Updated format:** `Knowledge-Capsule/0.1-demo` plus `KC-P0-NUMERIC-1` data stream.

## 1. Objective

Test whether a fourth real source can be added to the existing three-source capsule without duplicating already represented knowledge, losing evidence provenance, overwriting earlier claims, or breaking the independent numeric/PBM decoder path.

This is not a test of automatic extraction from raw prose. Incoming propositions were manually curated from the source page, then passed through deterministic structural matching and integrity checks.

## 2. Fourth source

- **ID:** S004
- **Publisher:** FNB Gas e.V.
- **Title:** GET H2 Nukleus — Integrated hydrogen project in Lower Saxony and NRW
- **URL:** https://fnb-gas.de/en/h2-projects/get-h2-nucleus/
- **Publication date:** Not stated on the page. The ©2021 footer was not treated as a publication date.
- **Accessed:** 28 December 2026
- **Source role:** transmission-network and project-infrastructure overview
- **Independence:** distinct publisher from RWE, Evonik and ACER, but FNB Gas is an industry association representing transmission-system operators. It is not an independent regulator or audit.

The source names bp, Evonik, Nowega, OGE, Thyssengas and RWE as project partners; describes a 300 MW electrolysis plant and an approximately 130 km network from Lingen to Gelsenkirchen; and describes a cavern storage facility at Gronau-Epe. It also describes planned pipeline connections from Dorsten to Marl and Hamborn, a connection to the Dutch HYNETWORK via Vlieghuis, a later connection to Salzgitter, and potential CO2 reductions of up to 16 million tonnes by 2030. Evidence locators are retained separately for lines 17–19 and 20–21.

**Scope cautions:**
- The approximately 130 km Lingen–Gelsenkirchen network is not merged with RWE's approximately 120 km description; the route scopes may differ.
- The emissions-reduction potential is attributed to the overall GET H2 project, not solely the Lingen–Marl segment.
- The pipeline and storage statements are kept as described plans/statuses, not silently converted into verified completion events.

## 3. Incremental integration method

1. Load the existing Phase 0 capsule unchanged as the baseline.
2. Manually curate 14 candidate propositions from S004: one overlap candidate plus 13 new propositions.
3. Compare each candidate using a deterministic structural key: predicate ID plus argument-role/value pairs.
4. Attach new evidence to an existing claim when the structural key matches; otherwise append a new claim with a new ID.
5. Preserve old claim content and existing evidence links; add new source/context references.
6. Serialize, independently decode, and verify the capsule through both the numeric stream and the data-bearing PBM P4 file.

### Matching outcome

- Candidate overlap: the 300 MW project-capacity proposition matched existing claim **CL023**.
- The S004 evidence was attached to CL023; no duplicate capacity claim was created.
- The FNB Gas evidence supports the 300 MW capacity component only. The existing RWE evidence remains the support for the 2027 planned-capacity timing also mentioned in CL023's human-readable gloss.
- **13 new claims** were added: partner identities, route scope, storage, planned pipeline connections, import-network connection, Salzgitter connection, and emissions-reduction potential.
- All **27 prior claims** were preserved; only the matched claim received an additional evidence link.

This demonstrates exact-structure duplicate detection, not semantic equivalence detection across differently modeled or differently worded claims.

## 4. Updated capsule

| Record type | Before | After | Change |
|---|---:|---:|---:|
| Sources | 3 | 4 | +1 |
| Contexts | 1 | 1 | 0 |
| Concepts | 37 | 54 | +17 |
| Predicate definitions | 21 | 28 | +7 |
| Claims | 27 | 40 | +13 |
| Evidence records | 11 | 25 | +14 |

The fourth source therefore contributed 13 new claim instances and one new evidence record on an existing claim, alongside 13 new evidence records for the 13 new claims.

## 5. Integrity and decoding tests

**All checks passed:**

- All claim predicate IDs resolve.
- Every claim's argument roles exactly match its predicate definition.
- Every string-valued argument resolves to a concept ID (numeric role values remain allowed where the schema uses them).
- Every claim evidence ID resolves.
- Every evidence source ID resolves.
- Context source and claim references resolve.
- All 27 prior claims remain unchanged apart from the additional evidence link on CL023.
- The independent numeric decoder reconstructs the canonical capsule exactly.
- The PBM P4 raster is byte-for-byte identical to the numeric payload.
- Decoding the PBM-extracted stream reconstructs the same canonical capsule exactly.

### Data-bearing PBM

`capsule_phase02_data.pbm` is a P4 bitmap carrying the numeric stream—not a graph drawing.

- Numeric stream: **20,577 bytes** = **164,616 bits**.
- PBM dimensions: **8 × 20,577 pixels**.
- One pixel per bit; black = 1, white = 0.
- Raster bytes are identical to `capsule_phase02.kcnum`.
- PBM header: **11 bytes**; complete PBM: **20,588 bytes**.
- No padding pixels.

The PBM and `.kcnum` are alternate representations of the same payload; do not add their sizes together.

## 6. Storage measurement

| Representation | Raw bytes | XZ-9 bytes |
|---|---:|---:|
| Full readable baseline with source metadata, registries, context, claims and evidence | 22,579 | 5,716 |
| Numeric string-table + tagged-value stream | 20,577 | 7,360 |
| Data-bearing PBM P4 file | 20,588 | Not separately relevant |

The numeric stream is smaller than the readable baseline in raw bytes, but after XZ-9 it is **larger**. This is not a compression win. The PBM adds only its header to the numeric stream; it does not reduce the payload.

For scale context, the numeric stream grew from 13,796 bytes in Phase 0 to 20,577 bytes here as the capsule grew from 27 to 40 claims. This is a growth measurement, not a compression ratio.

## 7. What Phase 0.2 demonstrates

- A fourth source can be integrated without replacing the original capsule.
- A structurally matching proposition can reuse an existing claim and receive new evidence instead of being duplicated.
- New facts can be added with stable IDs, typed predicates, qualifiers and source locators.
- Time/status and project-scope qualifiers can be retained rather than flattened.
- The expanded capsule survives independent numeric and PBM round-trips exactly.

## 8. What it does not demonstrate

- Automatic semantic extraction from natural-language articles.
- Reliable semantic duplicate detection when two claims use different predicates, roles, entity identities or qualifiers.
- Autonomous learning or general language understanding.
- Independent verification of all project-partner claims; FNB Gas is a sector association.
- A storage advantage after conventional compression.
- The final mathematical path/symbol encoding envisioned for the Knowledge Forest.

## 9. Phase 0.2 decision

**Structural integration passes.** The prototype can extend a source-linked capsule while preserving its earlier records and decoding path. The next meaningful test should challenge the limits of the current exact-structure matcher: use a source that expresses an existing fact with different wording or a different level of specificity, plus at least one genuine disagreement or time-qualified status change. That will test whether the model can avoid both false duplicates and missed overlaps.
