# Phase 7.1 — External Wikidata held-out codec results

**CI:** [GitHub Actions run 52839352407](https://github.com/wizekin/Knowledge-Compression/actions/runs/52839352407) — successful.  
**Test suite:** 9 tests passed (5 Phase 7 foundation tests + 4 external-wrapper tests).  
**External experiment:** completed successfully; independent decoding passed for every codec.

## Frozen source snapshot

- Endpoint: Wikidata Query Service `query-next.wikidata.org`
- Query family: same four country properties as Phase 6 (P36, P30, P37, P38)
- SPARQL result rows: 1,057
- Unique `(QID, PID, QID)` triples: 1,057
- Snapshot bytes: 227,869
- Snapshot SHA-256: `67815dfffb0cb615f7411e519447cef923bedf29f4d38450e8ddef6e5994781b`

This is a fresh capture, not the earlier Phase 6 response (which had a different byte count/hash).

## Deterministic split

SHA-256 of each ASCII `QID\0PID\0QID` tuple; first 32 bits modulo 5; bucket zero held out.

- Training diagnostic: 839 triples (79.38%)
- Held out: 218 triples (20.62%)

No learned model or dictionary was trained from the training partition. The split measures codec behavior on a disjoint deterministic subset, not learned generalization.

## Held-out complete byte costs

All codec totals include KC7W wrapper/version, metadata length, Q/P namespace prefixes, field order/schema, inner codec header, payload and final byte padding. Baselines include the complete canonical JSON triple array and compressor framing.

| Representation | Complete bytes |
|---|---:|
| Field delta + zigzag + fixed-width | 2,568 |
| Field delta + zigzag + varint | 1,260 |
| Field delta + zigzag + Elias gamma | 1,373 |
| **Field delta + zigzag + Elias delta** | **1,148** |
| Canonical JSON | 5,118 |
| zlib-9 | 1,155 |
| **bzip2-9** | **1,030** |
| XZ-9 | 1,176 |

The best tested numerical codec is 7 bytes (0.61%) smaller than zlib-9, but 118 bytes (11.46%) larger than bzip2-9. It is also smaller than XZ-9. Therefore, this experiment does **not** demonstrate an advantage over the strongest tested general-purpose baseline.

## Training-partition diagnostic

| Representation | Complete bytes |
|---|---:|
| Field delta + zigzag + fixed-width | 9,322 |
| Field delta + zigzag + varint | 4,192 |
| Field delta + zigzag + Elias gamma | 4,301 |
| **Field delta + zigzag + Elias delta** | **3,497** |
| Canonical JSON | 19,668 |
| zlib-9 | 3,866 |
| **bzip2-9** | **3,209** |
| XZ-9 | 3,388 |

The same pattern appears: the numerical codec is smaller than zlib but loses to bzip2 and XZ.

## Decision

**Do not promote field-delta + Elias delta as the project compression method.** Keep it as an exact, independently decodable candidate representation and preserve this negative comparison. The result is useful because it rejects the assumption that a compact mathematical code necessarily beats a mature compressor.

## Scope limits

- Only the three identifier fields are encoded. Evidence, excerpts, labels, qualifiers, provenance and full capsule framing are excluded.
- The train/held-out split is deterministic but not temporal or cross-domain.
- No shared dictionary, unknown-value residual model, or dictionary cost is tested.
- This is one Wikidata source and one query family; it does not establish factual correctness or semantic understanding.
- The exact frozen SPARQL response and four held-out `.kc7w` streams are retained in the Actions artifact for replay.
- PBM carrier cost is not measured.

## Connection to natural-image visual-carrier objective

The measured codec produces an exact binary stream that can later be passed through the Phase 5 PBM carrier. This result says the tested integer transform does not beat bzip2 on held-out triples; it says nothing about whether a raster or natural-image carrier can improve the result. That must remain a separate end-to-end measurement.
