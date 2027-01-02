# Phase status

Historical user-reported test results are labelled as such; they are not represented as independently retrieved Actions logs.

| Phase | Evidence previously inspected or reported | Current status |
|---|---|---|
| LS-1.17 | Version 1.1.0 adds preposition-as-verb suppression, have/do and be-progressive auxiliary suppression, and a separate nominal copular-complement role after auditing the first full pinned SemCor output. Twelve fixture tests cover active/passive roles, copulas, auxiliary handling, anomalous POS tags, coordination, prepositional objects, offsets, determinism, and malformed spans. First production run (Actions 53306403829) completed over 37,176 sentences and 778,773 tokens; first-run output inspection identified the three heuristic defects now under repair. | **Refinement submitted; fresh CI and production rerun pending. All role labels remain heuristic machine-generated candidates; no gold argument labels or semantic-role accuracy are claimed.** |\n| LS-1.16 | Corrected production run 53295429595 and post-merge main run 53298159504 succeeded; corrected artifact 18466357257 inspected. Pinned SemCor/OEWN document split: 174,904 train, 28,356 reserved validation, 26,311 test annotations. Of 26,311 test annotations, 21,489 were eligible (81.67% coverage); MFS 64.78% (13,920/21,489), gloss-Lesk 52.34% (11,247/21,489). Alignment audit: 26,108 fully mapped, 203 with unmapped aliases, zero confirmed database-absent IDs, 16 global-ID/lemma-POS mismatches. Exact McNemar probability retained as a rational (log10 p = -350.1763862348762; float underflow explicitly flagged). | **Complete for the bounded one-source contextual-WSD baseline. PR #51 auto-merged; post-merge LS-1.16 workflow passed; repository-wide checks passed (53 suites), frozen hard-test archive passed (140 tests). No broad semantic-understanding or cross-domain claim.** |
| 0 | Three-source source-linked knowledge capsule: 27 claims, 11 evidence records, 10/10 deterministic lookup checks, exact independent numeric and PBM bitstream round-trips. The XZ-compressed numeric stream (5,388 B) was larger than the plain-language baseline (4,244 B); no compression advantage. Manual curation. | **Partial pass; historical baseline, not a compression result** |
| 0.2 | Integrated fourth source S004: 13 new claims, one overlap attached to CL023, all 27 prior claims preserved; 4 sources and 40 claims; exact numeric/PBM round-trips. XZ numeric stream (7,360 B) exceeded text baseline (5,716 B). Manual curation. | **Pass for incremental structural integration only** |
| 0.3 | Qualifier-aware proposition identity stress test: 12 manually structured pairs; legacy key 5/12, qualifier-aware key 12/12; 7 legacy false merges avoided. GitHub Actions run 21: 4/4 portability tests passed and experiment executed. No NLP evaluated. | **Complete for the defined structural-matching test** |
| 0.3B | 15 sentence-only inputs; same-author interpretations/gold produce 15/15 exact sentence agreements and 114/114 slot agreements. GitHub Actions run 25: 4/4 tests passed and output committed. Explicitly a development consistency check, not independent accuracy or held-out evaluation. | **Complete for the same-author consistency fixture** |
| 0.3C | 15 deterministic rules; 15/15 development sentences matched, 0 abstentions. GitHub Actions run 14: 8/8 tests passed and execution succeeded. Rules target the supplied development forms; no general English performance. Uses the canonical sibling Phase 0.3B input. | **Complete for the bounded demonstration** |
| 0.3D | Unchanged Phase 0.3C extractor: 0/24 held-out sentences matched; 24/24 abstained. GitHub Actions run 17: 9/9 tests passed and execution succeeded. No accuracy score. Optional scorer corrected to compare predicate and nested slots properly. | **Complete negative coverage/generalization probe** |
| 0.3E | 14 experimental frames; 14/24 development sentences yielded candidate matches and 10/24 abstained. GitHub Actions run 18: 8/8 tests passed and execution succeeded. Frames were designed after inspecting this corpus; no accuracy or generalization claim. | **Complete for the development prototype** |
| 0.3F | Automated structural/provenance audit: 24 records, 14 candidates, 10 abstentions, 52 exact source-text spans verified. GitHub Actions run 15: 15/15 tests passed; audit outputs committed. Semantic correctness and accuracy are not assessed; independent annotation is not required. | **Complete for the automated audit scope** |
| 0.3G | Automated structural audit of 24 records: 14 candidates, 10 unsupported, 52 evidence spans, 0 unanchored slots; 16 review items. Test status was not confirmed in the inspected record. | Historical audit; no accuracy claim |
| 0.3H | Refinement of referents, slots and qualifiers while preserving evidence offsets; user reported 12 tests passed. D01 remained unresolved; D17 was a candidate; D18 remained unresolved. | Historical user-reported result |
| 0.3I | Structural audit: 157 checks, 147 passed, 3 warnings, 7 informational, 0 structural errors; user reported 14 tests passed. | Historical user-reported result |
| 0.3J | Candidate proposition graph: 125 nodes, 177 edges, 25 review items; IDs, edge endpoints and digests checked. No J test result was located. | Historical graph artifact; not semantic validation |
| 0.3K | Graph structural validator: 10 checks passed, 0 errors, 0 warnings, 1 informational review item; user reported tests OK. | Historical structural validation result |
| 0.3L | Decomposition JSON and report are present in the repository; user reported tests passed. | Historical user-reported test result; artifacts retained |
| 0.3M | Spatial model JSON and report are present in the repository; user reported 12 tests passed. | Historical user-reported test result; artifacts retained |
| 0.3N | Corrected implementation with component-bound measurement identities and exact qualifier-path checks. Historical run 3: 14/14 tests; current suite contains 17 regression cases and the J–N pipeline regenerates dependent reports. | **Complete for the defined Phase 0.3N scope** |
| 0.3O | Deterministic visual-structure specification generated from the corrected Phase 0.3N model. GitHub Actions run 5: 18/18 unittest tests passed; implementation succeeded; generated JSON/report committed; run artifact uploaded. | **Complete for the defined Phase 0.3O scope** |
| 0.3P | Deterministic synthetic PBM P4 rendering of the Phase 0.3O scene. GitHub Actions run 7: 21/21 unittest tests passed; implementation succeeded; 28 primitives rendered; PBM and provenance sidecar committed; run artifact uploaded. | **Complete for the defined Phase 0.3P scope** |
| 0.3Q | Pixel-only PBM analysis: foreground statistics, horizontal runs, 8-connected components, projections, multiscale occupancy and downsampled occupancy PBM. GitHub Actions run 9: 19/19 unittest tests passed; execution succeeded; outputs committed and artifact uploaded. | **Complete for the defined Phase 0.3Q scope** |
| 0.3R | Pixel-only Hough line detection: 180 one-degree angle bins, deterministic peak suppression, pixel-supported segments, endpoints/orientations and input hash. GitHub Actions run 11: 11/11 unittest tests passed; execution succeeded; outputs committed and artifact uploaded. Hough peak cap reached (80 peaks; 79 yielded segments), so candidate set is truncated. | **Complete for the defined Phase 0.3R scope** |
| 0.3S | Versioned canonical capsule schema, conservative migration of Phase 0 and 0.2, typed values, deterministic serialization, stable parser errors, reference/role/context/evidence checks. GitHub Actions run 33: 29/29 unittest tests passed; both migration vectors reproduced and validated; execution report committed. | **Complete for the defined Phase 0.3S scope; structural validity only** |
| 0.3T | Versioned provenance sidecar; three snapshots for Phase 0 and four for Phase 0.2; exact UTF-8 excerpt bundles, internal byte locators, evidence spans, snapshot identity/content hashes and canonical-record hashes. GitHub Actions run 39: 19/19 tests passed; both manifests and all snapshot hashes verified; outputs committed. Full publisher-document bytes were unavailable and are not claimed. | **Complete for the available excerpt-bundle provenance scope** |
| 0.3V-K | Deterministic structural pattern learner trained on 27 Phase 0 claims; 3 patterns found. Held out 13 new Phase 0.2 claims after excluding cumulative IDs; 0/13 reused a pattern. Exact reconstruction and hash equality passed. Full codec 15,015 B versus 11,076 B raw, 1,388 B XZ, 1,336 B Zstandard and 5,034 B Re-Pair. GitHub Actions run 43: 10/10 tests passed; generated report and encoded output committed. | **Complete negative reuse/compression result for this bounded corpus; no generalization claim** |
| 0.3W | Independent Python decoder (no imports from 0.3S/T/V-K/O/P producer modules). GitHub Actions run 46: 26/26 tests passed. Both canonical capsules validated; 7 snapshots, 29 locators, 36 evidence spans and 274 canonical-record hashes verified; all 13 V-K held-out records reconstructed exactly; 28 O geometry primitives validated; P4 raster 2608×3214, stride 326 B and sidecar hashes verified. | **Complete for frozen cross-representation conformance; not cross-language or pixel-to-vector semantic decoding** |
| 0.3X | Integrated decision runner re-executes S/T/V-K/W tests and runners, fingerprints frozen inputs/reports, and assigns five separate scorecards. See Phase 0.3X output report and CI record below. | **Complete: Phase 0 exit decision; authorised Main Phase 1 architecture specification only. Main Phase 1 has since completed (see its execution record below).** |

## Phase 0.3S automated execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52742336111 (run 33), conclusion success.
- Tests: 29 passed, 0 failed; Python 3.12 standard-library unittest.
- Phase runner: both legacy capsule migrations reproduced their committed canonical vectors byte-for-byte after canonical serialization; both outputs passed structural validation.
- Phase 0 source: 3 sources, 37 entities, 21 predicates, 27 claims, 11 evidence records, 10 excerpts, 1 context.
- Phase 0.2 source: 4 sources, 54 entities, 28 predicates, 40 claims, 25 evidence records, 12 excerpts, 1 context.
- Generated report: Phase_0_3S/output/phase03s_report.json. Output commit: 386c6ff596b7dc83f24d381556af501223988fa2. Actions artifact: Phase_0_3S-52742336111, artifact ID 18238040385, SHA-256 0dffc0e54f32c04928f16a778a48ff438b76c4d77d02e789b7816e8b86dd8aad.
- Migration preserves all non-record top-level fields, including list-valued metadata. Legacy qualifiers are retained as untyped; unsupported semantics remain unknown rather than inferred.
- Scope limit: this establishes structural validity and deterministic migration, not factual truth, source completeness, semantic accuracy, compression, or storage advantage.

## Phase 0.3T automated execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52757171909 (run 39), conclusion success.
- Tests: 19 passed, 0 failed; Python 3.12 standard-library unittest.
- Runner: both frozen 0.3S capsules produced provenance manifests and verified every declared local snapshot, byte-range locator, evidence span, canonical record hash and canonical capsule hash.
- Phase 0 capsule: 3 snapshots, 1,254 snapshot bytes, 13 local locators, 11 evidence spans and 110 canonical records verified.
- Phase 0.2 capsule: 4 snapshots, 2,414 snapshot bytes, 16 local locators, 25 evidence spans and 164 canonical records verified.
- Report: Phase_0_3T/output/phase03t_report.json. Manifests: phase0_provenance.json and phase02_provenance.json. Snapshot files are under Phase_0_3T/output/snapshots/.
- Generated output commit: 4eb5877d2b90b406441394d7150b23481c00b6db. Actions artifact: Phase_0_3T-52757171909, artifact ID 18242289574, 28,337 bytes, ZIP SHA-256 085fb1a67da2b3d0b8f0de852376a78583dc302f3c9d0266021bda577f546fa2. The generated phase outputs were unchanged from the prior successful run and remain committed at 4eb5877d2b90b406441394d7150b23481c00b6db.
- Version and publication date remain separate; missing versions remain unknown. A changed declared version or captured text creates a new snapshot identity. Publisher line/page locators are preserved as external locator text and are not claimed to resolve against the local excerpt bundle.
- Scope limit: no complete publisher page/PDF bytes were present in the frozen inputs. Full-document hashes are uncomputed. The phase verifies byte identity and links, not authenticity, source truth, paraphrase accuracy, or compression advantage.

## Phase 0.3N outstanding issue

The prior output incorrectly marked approximate measurements D01 (~120 km) and D24 (~130 km) as exact. The corrected output assigns both the role `APPROXIMATE_SOURCE_VALUE`, sets `exact_value_asserted: false`, and records the matching approximation qualifier IDs. Regression tests cover both cases. The `GT` threshold for D21 remains a lower-bound reference with `exact_value_asserted: false`.

D21 (>50 km) is represented as a lower-bound threshold reference, not an exact assertion.


## Main Phase 6 external natural-image follow-up — verified 31 December 2026

- GitHub Actions run [53022391060](https://github.com/wizekin/Knowledge-Compression/actions/runs/53022391060) succeeded: 14/14 Phase 6 tests passed, the synthetic-fixture benchmark completed, and the NASA-backed external experiment completed with its report uploaded (artifact ID 18353376869).
- The external Wikidata snapshot contained 1,057 unique claims and 781 entities. The benchmark generated 2,114 exact structured queries (1,057 positive and 1,057 negative). All eight strategies returned exact claim/evidence IDs for all queries; this is exact lookup conformance, not semantic or factual validation.
- NASA Apollo 8 Earthrise photograph, credit NASA/Bill Anders: JPEG 80,048 bytes, 1,280×1,280 pixels, SHA-256 `28abd6a32f8d3a0f848072e32c7a1c268e4fe21e68d81ce5b49e74586f1dea22`. The benchmark records source page, asset URL, NASA media-use guidance and attribution. JPEG decoding uses pinned Pillow 11.1.0; PNG support remains standard-library.
- Natural-image patch addressing used 37.45 mean navigation operations/query and 178,214 serialized bytes including the complete image. Natural-image forest used 16.00 node visits/query and 220,181 bytes. Numeric ID used 1.00 operation/query and 106,229 bytes; graph adjacency used 5.99 and 68,868 bytes; synthetic canvas used 25.34 and 99,271 bytes; seeded-random address used 17.81 and 99,272 bytes. Synthetic/random forests used 12.00 node visits/query and 139,629/139,630 bytes.
- **Decision:** Phase 6 is complete for the defined machine-only exact structured-ID retrieval experiment. The tested natural-image address and forest variants did not outperform simpler controls in navigation cost or storage. Preserve this negative result; do not adopt image-derived addressing or forest navigation. No natural-language understanding, semantic image recognition, factual truth, or compression advantage is established. See `Phase_6/EXTERNAL_FOLLOWUP_RESULTS.md`.

## Completion rule

A phase becomes complete only after its phase-specific tests pass, its actual execution succeeds, output integrity and provenance are checked, and review items are honestly documented.


## Phase 0.3N automated execution record

- GitHub Actions run: `52680331308` (run number 3), conclusion `success`.
- Tests: 14 passed, 0 failed; standard-library `unittest` only.
- Phase implementation: executed successfully using the committed Phase 0.3L and 0.3M JSON inputs.
- Regenerated output commit: `aa11bb6693c0da6530a0524455ad98f8fad72b19`.
- Refined model SHA-256: `ba0f76fe481fd1b3ce105ee045240a0fd513323632be30846d16c390b29bbd72`; recomputation from canonical JSON matched.
- Summary retained: 6 measurements, 1 single explicit unit binding, 5 ambiguous unit bindings, 3 qualifiers bound, 5 unresolved, 1 location label refined, 0 identity merges, 1 derived check, 4 context references, 10 context-only sentences, 25 review items.
- Scope limit: this is structural refinement and provenance preservation. It does not demonstrate natural-image feature mapping, image encoding, compression, factual verification, or semantic accuracy.


## Phase 0.3O execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52681997508 (run number 5); conclusion: success.
- Tests: 18 passed, 0 failed; Python standard-library unittest; no pytest.
- Implementation executed successfully against the committed Phase 0.3N refined model.
- Generated output commit: 512d936 (Update generated outputs for Phase_0_3O).
- Input Phase 0.3N model SHA-256: ba0f76fe481fd1b3ce105ee045240a0fd513323632be30846d16c390b29bbd72.
- Visual specification SHA-256: dd1dda5d457b9ee1cfca70e4ad630d41bb5b925d37b021b6c71fd6b00acca0ae.
- Output summary: 6 location primitives, 3 directed relation arrows, 6 measurement annotations, 8 qualifier marks, 1 incomplete-path callout, 4 context-reference callouts, 10 context-only sentences retained outside the graph, 25 review items preserved, and 3 weakly connected components.
- The complete Phase 0.3N input JSON is embedded unchanged as source_model_snapshot; its model digest matches input_spatial_model_sha256, allowing exact recovery of the full upstream input.
- Coordinates are deterministic abstract canvas positions, not geographic coordinates. No natural-image pixels/features were processed; no image mapping, encoding, decoding, lossless recovery, compression ratio, or semantic accuracy was demonstrated.
- Actions artifact: Phase_0_3O-52681997508, artifact ID 18211529655, SHA-256 3fceaa77a3207a3093dce72a8aa3789e32da41de9f934b9f3dd2cc1fd6ffdd39.


## Phase 0.3P execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52683025907 (run number 7); conclusion: success.
- Tests: 21 passed, 0 failed; Python standard-library unittest; no pytest.
- Implementation: deterministic raster rendering completed successfully from the verified Phase 0.3O visual specification.
- Output commit: `e9cbd12` (`Update generated outputs for Phase_0_3P`); the run-7 generated PBM and sidecar hashes match the prior run because the bitmap font correction affected an unused glyph, so the raster bytes did not change.
- PBM: P4, 2608 × 3214 pixels, 326 bytes per row, SHA-256 `6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51`.
- Sidecar SHA-256: `b20d14dfefd8788e4ad0f74b9e691b326982b0037cc7b3020fc10d5aeb4b4ac1`; complete Phase 0.3O input specification is embedded unchanged and hash-linked.
- Rendered primitives: 28 (6 location markers, 3 directed relations, 6 measurements, 8 qualifiers, 1 incomplete relationship, 4 context references).
- Unsupported raster glyphs: curly apostrophe and `≤` rendered as question marks; original Unicode strings remain unchanged in the sidecar snapshot.
- Actions artifact: `Phase_0_3P-52683025907`, artifact ID `18212007845`, SHA-256 `434e05d1ea8cd583bf0ba11c2913038397aae540ec88f9541ca9b42bfb79d0b1`.
- Scope limit: this is a synthetic raster of an abstract scene, not a natural image. The PBM alone is not a lossless source-text/graph encoding; exact source specification is retained in the JSON sidecar. No natural-image detection, matching, decoding, compression, or semantic accuracy is demonstrated.


## Phase 0.3Q execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52683720206 (run number 9); conclusion: success.
- Tests: 19 passed, 0 failed; Python standard-library unittest; no pytest.
- Pixel-only analyser executed successfully. The feature extraction function accepts only PBM bytes; the sidecar is used by the driver for provenance/dimension validation and is not passed to the analyser.
- Input PBM SHA-256: `6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51` (Phase 0.3P output).
- Raster dimensions: 2608 × 3214; 8,382,112 pixels; 29,529 foreground pixels (0.352286%); 18,027 horizontal runs; 595 8-connected components; largest component 3,011 pixels.
- Multi-scale occupied cells: factor 1: 29,529; factor 2: 15,061; factor 4: 6,953; factor 8: 2,641. Factor-8 occupancy map: 326 × 402 pixels; PBM SHA-256 `d3a49b7bdbc2da96b5c323c09456a82cc10ff9b3f4b0417e75a164dc6d71ef07`.
- Feature report SHA-256: `285aae066aaadcb7e7c871b5c6ed92ef811e2d99eb1673f7966964efbbaf813d`.
- Output commit: `d8293b4` (`Update generated outputs for Phase_0_3Q`). Actions artifact: `Phase_0_3Q-52683720206`, artifact ID `18213875057`, ZIP SHA-256 `64275ff61c1158f408d0b7ddda367e187765e6cb1c6acd74b09bc97708612d06`.
- Scope limit: the source raster is synthetic. Components are connected pixel regions, not semantic objects; the analysis does not identify nodes/edges or read labels. No natural-image performance, OCR, graph reconstruction, decoding, lossless recovery, or compression is demonstrated.


## Phase 0.3R execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52685768098 (run number 11); conclusion: success.
- Tests: 11 passed, 0 failed; Python standard-library unittest; no pytest.
- Pixel-only Hough detector executed successfully using the Phase 0.3P PBM. Its detector function accepts PBM bytes and does not accept or inspect a sidecar, visual specification, or graph model.
- Input PBM SHA-256: `6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51`; dimensions 2608 × 3214; foreground pixels 29,529.
- Hough settings: 180 normal-angle bins at 1-degree resolution; minimum vote threshold 26; up to 80 peaks; 1.25-pixel point-to-line support tolerance; maximum segment projection gap 5 pixels; minimum segment length 16 pixels.
- Observed: 80 Hough peaks selected, 79 peaks produced one or more accepted line segments. The peak limit was reached (`peak_limit_reached: true`), so this is a capped candidate list, not an exhaustive line inventory. The strongest detected candidate is vertical at x=1332, with 3,011 supporting foreground pixels and a 3,011-pixel segment. Other strong candidates are horizontal alignments; text strokes and glyphs contribute votes.
- Feature report SHA-256: `c6c9a74447b2e0340deb5b8466f2ca5f46e15925bbaebd40a1e4a49e66fd9f54`.
- Output commit: `d1ec415580b1b98efc40a3dcda38e454f0d18edf` (`Update generated outputs for Phase_0_3R`). Actions artifact: `Phase_0_3R-52685768098`, artifact ID `18213373772`.
- Scope limit: source is the synthetic Phase 0.3P raster, not a natural photograph. Detected lines are geometric hypotheses, not semantic objects or graph relations. No natural-image generalization, OCR, graph reconstruction, decoding, lossless recovery, or compression is demonstrated.


## Repository review and corrections — 30 December 2026

- Reviewed the newly added `Phase_0`, `Phase_0_2`, `Phase_0_3`, and `Phase_0_3B` through `Phase_0_3F` folders. All eight are retained because each records a distinct stage or a necessary frozen input; none is an entire redundant phase.
- Removed the duplicate `Phase_0_3C/Phase_0_3B` copy and changed Phase 0.3C to read the canonical `../Phase_0_3B/blind_sentences.json` input. Added a regression test and automated phase manifest.
- Removed tracked Python bytecode caches across Phases 0.3F and 0.3G–0.3N; added root `.gitignore` rules for `__pycache__`, `.pyc`/related bytecode and local `output_test` folders.
- Replaced the Phase 0.3F required independent-annotation gate with an automated structural/provenance audit. Optional legacy annotation templates/scorer remain non-required. The audit verifies frozen hashes, ID/order alignment, exact sentence text and evidence offsets; 52 spans passed. It does not assess semantic correctness or factual truth.
- Corrected the Phase 0.3D optional scorer: predicate was previously compared against the nested slot map, and nested slots were not scored correctly. Added regression tests for exact matches, extra/missing slots and multi-proposition abstention.
- Corrected Phase 0.3's machine-specific `/mnt/data/...` baseline path to a repository-relative Phase 0.2 path. Moved generated report/test-case files into the standard `output/` directory so GitHub Actions can persist them. GitHub Actions run 21 passed 4/4 tests and committed outputs.
- Added automated manifests for Phases 0.3, 0.3C, 0.3D, 0.3E and 0.3F. These manifests run each phase's own tests and declared command.

- Phase 0.3B final CI run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52714805339 (run 25), 4/4 tests passed; regenerated `output/evaluation.json` uses `slot_agreement`, not an accuracy metric. Output commit `5e41e5f`.

## Phase 0.3S and remaining planned phases

The remaining packets are specified in the [Documentation Hub roadmap](../documentation/ROADMAP.md). Phase 0.3S, 0.3T and 0.3V-K have implementation folders, manifests and successful CI runs. Phase 0.3W remains planned; 0.3U-G is conditional.

| Phase | Scope | Status |
|---|---|---|
| 0.3S | Canonical capsule schema, conservative Phase 0/0.2 migration, typed values, parser and conformance tests | 29/29 CI tests passed; migration runner passed (run 33) |
| 0.3T | Versioned excerpt-bundle provenance sidecar, local UTF-8 byte locators, evidence spans, snapshot/content identity hashes and canonical-record hashes. GitHub Actions run 39: 19/19 tests passed; Phase 0 and 0.2 manifests verified. Full publisher-document bytes unavailable. | **Complete for available excerpt-bundle provenance scope** |
| 0.3V-K | Structural knowledge-pattern reuse benchmark, exact decoder, held-out cost and XZ/Zstandard/Re-Pair comparisons | **Complete negative result:** 10/10 tests; exact reconstruction; 0/13 held-out reuse; complete codec larger than all measured baselines (run 43) |
| 0.3U-G | Conditional mathematical geometry/path experiment | Conditional — not implemented |
| 0.3W | Independent decoder and cross-representation conformance | Implemented — bounded phase output and tests present |
| 0.3X | Integrated Phase 0 exit review and Phase 1 go/no-go | Implemented — bounded phase output and tests present |

The visual-analysis branch is currently at Phase 0.3R. Phases 0.3Q and 0.3R are parallel analyses of the Phase 0.3P synthetic PBM. The recorded Hough peak cap was reached, so the Phase 0.3R candidate list is truncated. See the [phase index](../documentation/PHASES/README.md) for the dependency map.

## Evidence grade and provenance snapshot

| Evidence grade | Meaning |
|---|---|
| **CI-observed** | A phase-specific Actions run is identified in this ledger with run number or URL and outcome. It proves that the declared tests/command ran, not semantic correctness. |
| **Repository artifact only** | Files/reports are present, but no verified CI run or complete execution record is linked here. |
| **User-reported** | The result was reported by the project owner; this ledger does not cite an independently inspected Actions log. |
| **Historical baseline** | A committed historical experiment/report exists but is not part of the current manifest-driven CI contract. |
| **Not measured** | The relevant property has no valid measurement in the repository. |

| Phase | Evidence grade | Source/semantic fidelity status |
|---|---|---|
| 0 | Historical baseline; committed report/scripts, not manifest-backed CI | Capsule was curated; exact decode does not verify source-to-capsule completeness |
| 0.2 | Historical baseline; committed report/scripts, not manifest-backed CI | Incremental record integration; no general acquisition result |
| 0.3 | CI-observed (run 21) | Manually structured pairs; not a prose fidelity test |
| 0.3B | CI-observed (run 25) | Same-author development agreement only |
| 0.3C | CI-observed (run 14) | Development-form rule coverage only |
| 0.3D | CI-observed (run 17) | Negative coverage/generalization probe; 24 abstentions |
| 0.3E | CI-observed (run 18) | Development coverage only; constant-mapping qualifier defect is documented in Review Alignment |
| 0.3F | CI-observed (run 15) | Hash/alignment/substring-offset audit; no semantic accuracy |
| 0.3G | Repository artifact only | Structural audit; CI/test status not recorded here |
| 0.3H | User-reported | Historical refinement; no independent semantic reference |
| 0.3I | User-reported | Historical structural audit |
| 0.3J | Repository artifact only | Candidate graph; no test result located |
| 0.3K | User-reported | Historical structural validator result |
| 0.3L | User-reported | Decomposition artifact/test result as reported |
| 0.3M | User-reported | Spatial-model artifact/test result as reported |
| 0.3N | CI-observed (run 3) | Structural refinement/digest checks only |
| 0.3O | CI-observed (run 5) | Abstract visual specification; not image semantics |
| 0.3P | CI-observed (run 7) | Synthetic raster; not natural-image encoding |
| 0.3Q | CI-observed (run 9) | Pixel measurements only |
| 0.3R | CI-observed (run 11) | Geometric candidates; not semantic objects; cap accounting needs correction |
| 0.3S | CI-observed (run 33) | Canonical structural validation and migration; not factual verification |
| 0.3T | CI-observed (run 39) | Excerpt-bundle byte provenance; no full publisher-document snapshot |
| 0.3V-K | CI-observed (run 43) | Exact held-out claim reconstruction; no pattern reuse or compression advantage on the bounded same-project corpus |
| 0.3W | CI-observed (run 46) | Independent Python contract implementation; exact structural reconstruction and corruption rejection on frozen inputs; no second-language or pixel-to-vector semantic decoding |

See [Review Alignment](../documentation/REVIEW-ALIGNMENT.md) for unresolved code and automation findings. Evidence grades must be updated from the run logs and reports, not inferred from folder presence.


## Phase 0.3V-K automated execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52759605427 (run 43), conclusion success.
- Tests: 10 passed, 0 failed; Python 3.12 standard-library unittest.
- Training input: 27 Phase 0 claims, SHA-256 `ad363a18603b289bc168ab8f2ada5da30cba344e7edbc2ac001b0d1b10087cd1`; three recurring structural patterns were learned, with training frequencies 2, 2 and 3.
- Held-out input: 13 new Phase 0.2 claim IDs, SHA-256 `1e880d274e8c30354652b8e1c628357d06da30032bfc75b3be7a74054f41ff86`. Existing Phase 0 claim IDs were excluded because Phase 0.2 is cumulative.
- Pattern coverage: 0/13 (0%); all 13 records used raw fallback. Exact canonical object reconstruction passed and decoded/held-out SHA-256 values matched: `9803e1f20ce162d286265ab1b6e64cb5f03245cc098f532eeba12804b59f5ecf`.
- Complete codec cost: 15,015 B (3,544 B model + 11,388 B payload + 60 B framing + 23 B container overhead). Baselines on the same held-out claim bytes: raw 11,076 B; XZ 1,388 B; Zstandard 1,336 B; Re-Pair 5,034 B (114 rules; 4,239 B vocabulary/rule model).
- The pattern codec was 35.5634% larger than raw, 981.7723% larger than XZ, 1,023.8772% larger than Zstandard and 198.2718% larger than Re-Pair. No compression advantage was demonstrated.
- Generated report: `Phase_0_3V_K/output/phase03vk_report.json`; exact encoded held-out records: `Phase_0_3V_K/output/heldout_encoded.json`. Output commit: `9fe1b0509dcccf20469f8c3cd13ddecaa0db1f02`. Actions artifact: `Phase_0_3V_K-52759605427`, artifact ID `18243279728`, 5,597 bytes, ZIP SHA-256 `1870f9848678bc81e3a7a831f961ee6e8a6617974dbf145a53d98528719cc962`.
- Scope limits: this is one small, single-topic incremental corpus sharing project/source history, not independent-domain validation. Patterns are structural templates, not semantic equivalence classes. Full model, payload, framing and container overhead are counted; shared schema and decoder runtime are excluded. No natural-image encoding or visual-usefulness measurement was performed.


## Phase 0.3W automated execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52771849171 (run 46), conclusion success.
- Tests: 26 passed, 0 failed; Python 3.12 standard-library unittest. The phase runner completed successfully.
- Independence: `Phase_0_3W/independent_decoder.py` implements the 0.3S canonical capsule, 0.3T provenance, 0.3V-K pattern, 0.3O geometry and 0.3P PBM contracts without importing their producer/validator modules. It is a separate Python implementation, not a second-language implementation.
- Canonical capsules: Phase 0 (27 claims; canonical SHA-256 `270b8815384aec77e8acf07eb0c729c4f22a0acf20ade8f9249bb4d5620bc6e4`) and Phase 0.2 (40 claims; canonical SHA-256 `2ca9b0848bdf882428901fd1602cbf7b3050574f669cfd53c58e0313693fe61a`) validated.
- Provenance: 7 excerpt-bundle snapshots, 29 byte locators, 36 evidence spans and 274 canonical-record hashes verified. Full publisher-document hashes: 0; those bytes are not present in the inputs.
- Pattern decoder: 13 held-out records reconstructed exactly; decoded and expected canonical SHA-256 both `9803e1f20ce162d286265ab1b6e64cb5f03245cc098f532eeba12804b59f5ecf`.
- Geometry grammar: 6 locations, 3 directed relations, 6 measurements, 8 qualifiers, 1 incomplete relationship and 4 context references validated; exact visual-specification object reconstruction passed.
- PBM P4: 2608×3214 pixels, 326-byte row stride, 1,047,764 raster bytes, no padding bits for this byte-aligned width, 28 primitive IDs; PBM and sidecar hashes verified. Separate tests cover non-byte-aligned row padding.
- Corruption vectors include duplicate JSON keys, unsupported schema versions, unknown references, qualifier state/value corruption, unsafe snapshot paths, capsule/snapshot hash changes, unknown pattern IDs, malformed slots, unknown geometry endpoints, changed endpoint coordinates, and truncated/extra PBM raster data.
- Generated report: `Phase_0_3W/output/phase03w_report.json`. Output commit: `3bef0865530cf21e6f86de28c80d2cdac9f93cd0`. Actions artifact: `Phase_0_3W-52771849171`, artifact ID `18250221291`, size 5,284 bytes, ZIP SHA-256 `101eb008a7b3533d83323a75ecc750cfe029864331fab25b50048b0b49d070fb`.
- Scope limits: structural validity and hashes do not establish source truth or semantic accuracy; 0.3T contains excerpt bundles, not full publisher documents; the V-K storage result remains negative; O coordinates are abstract layout coordinates; the P raster is synthetic. The sidecar carries the exact vector specification, so semantic pixel-to-vector decoding is not implemented. No natural-image semantic decoding or compression advantage is claimed.


## Phase 0.3X integrated decision record

- GitHub Actions run 52: https://github.com/wizekin/Knowledge-Compression/actions/runs/52774865468 — **success**.
- Phase 0.3X tests: **12/12 passed**. The runner re-ran the ten deterministic fixed queries on both Phase 0 and Phase 0.2 capsules (**20/20 passed**), then re-executed all upstream suites: 0.3S 29/29, 0.3T 19/19, 0.3V-K 10/10 and 0.3W 26/26 (**84/84 upstream tests**); all four upstream phase runners completed successfully.
- Integrated report: `Phase_0_3X/output/phase03x_decision.json`. It fingerprints both legacy source capsules, both canonical fixtures, the O geometry specification, the P PBM/sidecar, and the four upstream reports.
- Structural gates: schema/migration PASS; available excerpt provenance PASS; independent decoder conformance PASS. Provenance totals: 7 snapshots, 29 locators, 36 evidence spans; 0 full publisher-document hashes.
- Scorecards: knowledge-field fidelity **NOT ESTABLISHED** (manual curation; no complete independent source-field comparison); exact decoding **PASS, bounded** (independent Python, not cross-language); automatic reuse **NEGATIVE** (0/13 held-out pattern matches); storage **NEGATIVE** (15,015 B codec versus 11,076 B raw, 1,388 B XZ, 1,336 B Zstandard and 5,034 B Re-Pair); visual usefulness **UNMEASURED** (synthetic PBM; pixel-to-semantic-vector decoding not implemented).
- Decision: proceed to Main Phase 1 only as knowledge-architecture specification with explicit source-field fidelity contracts. Do not claim compression or advance new visual-language/natural-image work. U-G is deferred unless a specific geometry question emerges; E001 remains optional.
- Actions artifact: `Phase_0_3X-52774865468`, artifact ID `18249908376`, 7,109 bytes, ZIP SHA-256 `80e05aeaaa06dd422e3a41b8a85ec97a3c48f333c3184505cd38b37a772f7d82`.


## Main Phase 1 automated execution record

- GitHub Actions run 56: https://github.com/wizekin/Knowledge-Compression/actions/runs/52777539482 — **success**.
- Historical run 56: **19/19 passed**. The current Phase 1 suite contains 29 cases, including explicit predicate role types and malformed-reference regressions.
- Canonical model: KC-KNOWLEDGE-CAPSULE 1.0.0 with nine collections: SOURCE, ENTITY, PREDICATE, CLAIM, EVIDENCE, EXCERPT, CONTEXT, PATTERN and VISUAL_BINDING.
- Migration: both frozen 0.3S.1 capsules migrated. Phase 0 counts: 3 sources, 37 entities, 21 predicates, 27 claims, 11 evidence records, 10 excerpts and 1 context. Phase 0.2 counts: 4 sources, 54 entities, 28 predicates, 40 claims, 25 evidence records, 12 excerpts and 1 context. Existing seven collections and all record payloads/IDs were preserved; the two new optional collections are empty.
- Source-field contract: **7/7 declared fields passed** in the synthetic machine-readable fixture. The test includes an explicit null, false, and one absent field represented as unknown; deliberate value mutation and false-versus-zero confusion are detected.
- Report: `Phase_1/output/phase1_report.json`, report SHA-256 `df6d7ed71f5a7bf08c82e25d3e9e58214badfaef`.
- Actions artifact: `Phase_1-52777539482`, artifact ID `18252002827`, 3,557 bytes, ZIP SHA-256 `9c70e5cebc88781f335abf55c72977dd3f724f00feea7d34f77d1a45d89992f9`.
- Scope limits: the source-field fixture is synthetic and tests only seven declared mappings. It does not verify external source truth or field fidelity of the manually curated Phase 0/0.2 claims. No compression, open-domain prose extraction, visual encoding, or natural-image semantic decoding was attempted.
- **Next:** Main Phase 6 is conditional and not authorized without a named task demonstrating advantage over simpler alternatives.

## Main Phase 2 automated execution record

- GitHub Actions run 57: https://github.com/wizekin/Knowledge-Compression/actions/runs/52794141971 — **success**.
- Historical run 57: **14/14 passed**. The current Phase 2 suite contains 15 cases, including manifest-integrity and duplicate-key ingestion regressions. The phase runner completed successfully.
- Format: `KC-SOURCE-PROVENANCE` 1.0.0. The Phase 1 canonical capsule schema and historical 0.3T.1 sidecar were not modified.
- Identity dimensions: work, edition, version, manifestation, snapshot bytes and capture completeness are represented separately. Snapshot content hash covers exact stored bytes; identity hash covers canonical identity JSON bytes + NUL + exact snapshot bytes.
- Fixture: one synthetic structured JSON record; one snapshot; six field mappings (five present fields plus one missing field explicitly represented as unknown). `false`, `0`, and explicit `null` remain distinct.
- Verification: 1/1 snapshot and 6/6 field links passed; complete-document snapshot count **0**. Deliberate byte, field-value, canonical projection, source/snapshot association, path traversal and mapping-duplication mutations are rejected.
- Snapshot content SHA-256: `f11368148677fcaef34da07c02d4f88cb51a90120d123e23d79e8e27c85fade7`. Snapshot identity SHA-256: `150b4f53f70599b8454ad91bd16dd4b0c0744ea37f5ac054649311cc55ba8130`.
- Generated report: `Phase_2/output/phase2_report.json`. Provenance manifest and exact fixture snapshot are committed under `Phase_2/output/`.
- Actions artifact: `Phase_2-52794141971`, artifact ID `18258374963`, 4,087 bytes, ZIP SHA-256 `75a765aff8d77b31c13487ec5c2f6c3b0cf189a61bdf64dfb93ac55352454683`.
- Scope limits: synthetic fixture only; no external publisher document was captured. Field links verify declared source paths and value preservation, not semantic interpretation or source truth. No compression, natural-image encoding, or visual usefulness was measured.
- **Next:** Main Phase 6 is conditional and not authorized without a named task demonstrating advantage over simpler alternatives.

## Main Phase 3 automated execution record

GitHub Actions run 65 (https://github.com/wizekin/Knowledge-Compression/actions/runs/52798854668) succeeded on Python 3.12: **29/29 tests passed**, and the Phase 3 runner completed. Two separate bounded acquisition tracks were exercised.

- **Literal surface rules:** 5 source lines; 4 exact matches emitted 4 claims; 1 unmatched line preserved byte-for-byte as a residual; 0 ambiguous lines. Output: 1 source, 6 entities, 2 predicates, 4 claims, 4 evidence records, 4 excerpts, 1 context. The 163-byte UTF-8 snapshot and all 4 excerpt spans were verified, including multibyte UTF-8 and LF/CRLF/CR line-ending tests.
- **Structured JSON import:** 3 entities, 1 predicate definition, 2 relation records, 2 claims, 2 evidence records and 2 excerpts. The 1,029-byte exact JSON snapshot and both relation JSON Pointer links were verified. False, zero and explicit null remain distinct; missing polarity/modality remain unknown.
- Both outputs passed the Phase 1 KC-KNOWLEDGE-CAPSULE 1.0.0 structural validator. Mutation tests reject invalid snapshots, spans, role sets, alias collisions, unknown IDs/fields, duplicate JSON keys and unsupported floats.
- Text fixture SHA-256: `2e6ea16f94fcddce7992d1c26b063bb6c2090882b0d4457c5661eeb1d1f55685`. Structured JSON fixture SHA-256: `465e47e350130fc01e90b33d6455c34a8c4d2aac0c5d9fa443c14fcfe3e98ff5`.
- Generated report: `Phase_3/output/phase3_report.json`, GitHub file SHA `361b4095a79914488057cbb968877d829ade987a`. Output commit: `a989300`. Actions artifact `Phase_3-52798854668`, artifact ID `18259858862`, 10,453 bytes, ZIP SHA-256 `266bd89c43355ea9eb03371e37c8817365dcafc83f1edd492a02c54ed71ef74f`.
- Scope limits: both fixtures are synthetic and small. The text adapter is exact-template matching, not general NLP; the structured adapter requires a normalized explicit JSON representation. These tests do not establish external-source fidelity, semantic correctness, source truth, compression advantage, natural-image encoding, or visual usefulness.


## Main Phase 4 automated execution record

- GitHub Actions run 69: https://github.com/wizekin/Knowledge-Compression/actions/runs/52808640728 — **success**.
- Historical run 69: **22/22 passed**. The current Phase 4 suite contains 26 cases, including malformed grammar and extension-field regressions. Both augmented canonical capsules passed the Phase 1 validator. Additional mutation tests reject modified shared models and slot maps through digest checks.
- Split policy: predeclared claim IDs; training claims alone construct the pattern model. Text track: 3 training / 1 held out. Structured-JSON track: 1 training / 1 held out. Tracks were not pooled.
- Text track: one pattern learned from two training claims; 1/1 held-out claim reused it. Exact canonical reconstruction passed. Complete held-out codec including shared model/framing: **1,338 B**; raw: **557 B**; XZ preset 9: **360 B**; byte-pair grammar model + payload: **1,296 B**.
- Structured-JSON track: no pattern met the two-training-instance threshold; held-out reuse **0/1**, explicit residual fallback. Exact canonical reconstruction passed. Complete held-out codec: **993 B**; raw: **589 B**; XZ preset 9: **388 B**; byte-pair grammar: **1,403 B**.
- Zstandard was unavailable in the runner and is reported unavailable. The byte-pair grammar is an in-repository Re-Pair-style baseline, not reference Re-Pair.
- Proposed PATTERN records were added to separate capsule outputs; neither candidate was promoted to validated because the complete codec did not beat raw or XZ. Phase 0.3V-K remains a separate negative result (0/13 held-out reuse).
- Generated report: `Phase_4/output/phase4_report.json`. Actions artifact: `Phase_4-52808640728`, ID `18263644427`, 8,158 bytes, ZIP SHA-256 `87169a660496d0c52751611ff00c3aa836360b58662b7d2371a8a74c7721ca6d`.
- Scope limits: two small synthetic fixtures only; held-out records share their source/context with training and are not independent-domain validation. Structural recurrence is not semantic equivalence. No external-source fidelity, compression advantage, natural-image/PBM encoding, or visual usefulness was established.


## Main Phase 5 automated execution record

- Historical GitHub Actions run 71: **11/11 passed**. The current Phase 5 suite contains 13 cases; grammar 1.1.0 adds a SHA-256 stream digest and the independent decoder retains 1.0.0 read compatibility. The final test also rejects noncanonical or altered symbol tables.
- Grammar: KC-VISUAL-LANGUAGE 1.1.0. Nine unique 8×8 monochrome glyphs identify the nine canonical capsule collections. The encoder appends an in-band SHA-256 stream digest; the independent decoder verifies it before parsing and retains backward read compatibility with 1.0.0.
- Carrier: PBM P4 width 8; one serialized stream byte per raster row; raster byte count is represented by PBM height. No external sidecar.
- Independent decoder: separate module, does not import the encoder; both Phase 4 synthetic capsules reconstructed exactly and passed the Phase 1 validator.
- The 1.0.0 byte totals previously recorded below are historical and do not describe the 1.1.0 encoder. A fresh Phase 5 run is required before publishing new size comparisons.
- The 1.1.0 integrity digest adds storage overhead; no compression advantage is claimed.
- Zstandard unavailable in runner. Exact canonical hashes and full PBM digests are in Phase_5/output/phase5_report.json.
- No VISUAL_BINDING records were added. The Phase 4 candidate pattern remains proposed, not validated. The glyphs identify record collections only; record bodies remain canonical JSON bytes carried in the PBM raster.
- Visual usefulness and natural-image semantics are not measured. No natural photographs, object recognition, semantic image decoding or task comparison was performed. Main Phase 6 remains conditional and is not authorized without a named task and evidence of advantage over IDs/graphs/synthetic alternatives.
- Actions artifact: Phase_5-52811023846, ID 18265981420, 8,172 bytes, SHA-256 9b0e43c4c664a6acbf4f378f1a88d89cd61a4ba06aa715d9e66376f68c325041.


## Main Phase 6 implementation status

- **Status: partial implementation; GitHub Actions run 10 passed 6/6 tests and the runner.** The named task is machine-only retrieval of a claim together with its linked evidence. No human participants, human annotation, ratings, or adjudication are part of the design.
- Added a deterministic benchmark that compares numeric-ID lookup, knowledge-graph adjacency, synthetic-grid navigation, seeded-random address navigation, and an optional natural-image-derived patch address space.
- Each supported two-entity claim creates one positive query and one hard-negative query. A positive result is correct only when both the exact claim ID and linked evidence IDs are returned. Queries are exact structured IDs, not natural-language questions.
- The natural-image arm reads non-interlaced 8-bit PNG pixels and derives per-tile RGB/luminance/edge features. These features provide spatial addresses only; no semantic image recognition is implemented.
- The checked-in Phase 3 inputs contain six synthetic claims. A natural photograph is not part of the repository inputs, so the default runner explicitly marks NOT_RUN_NO_NATURAL_IMAGE_INPUT and the phase report PARTIAL_NATURAL_IMAGE_INPUT_REQUIRED.
- GitHub Actions run 10: https://github.com/wizekin/Knowledge-Compression/actions/runs/52816516069 — success, Python 3.12, 6/6 tests passed, runner completed, report artifact uploaded (artifact ID 18268206579; ZIP SHA-256 47b51c4b2bdb8fe9d7639d573c2d4058539bf0491e4c8a6db9c045591f43b023).
- Actual corpus: 6 claims, 9 entities, 12 queries (6 positive and 6 negative). All four executed strategies returned the exact claim and evidence IDs for all 12 queries. This perfect result is expected on a tiny synthetic fixture with exact structured IDs and does not demonstrate open-domain retrieval accuracy.
- Baseline measurements: numeric-ID lookup 1 operation/query and 787 serialized index bytes; graph adjacency 1 operation/query and 654 bytes; synthetic canvas 3.17 spatial cells/query and 876 bytes; seeded random address 3.17 cells/query and 876 bytes. Query timings and construction timings are recorded in the run artifact but are too small and machine-specific to support a performance conclusion. The common source capsules are excluded from each index-size figure.
- The natural-image arm was not run: the runner reports NOT_RUN_NO_NATURAL_IMAGE_INPUT. The synthetic PNG in tests checks PNG parsing and address-map mechanics only; it is not counted as a natural photograph or natural-image result.
- The implemented spatial representation is a flat 2D patch-address prototype, not yet a hierarchical Knowledge Forest; no forest/tree-learning result is claimed.
- No human-usability, factual-truth, semantic-generalization, natural-language-understanding, compression-advantage, or semantic-photo-decoding result is claimed.


### Phase 6 hierarchical Knowledge Forest extension (CI pending)

- Added a deterministic quadtree forest over occupied entity coordinates. Each entity has a root-to-leaf quadrant path; retrieval visits the source and target paths and then checks the exact claim index.
- Added synthetic-canvas and seeded-random forest controls, plus an optional natural-image forest arm. This separates the effect of hierarchical navigation from the choice of spatial layout.
- The flat canvas, random, and optional natural-image strategies remain as controls. The forest records depth, node count, construction cost and serialized forest/index size.
- This is a spatial quadtree, not a learned semantic/concept hierarchy. No semantic image interpretation is added.
- Tests were extended for path lookup, hierarchy metadata, and exact claim/evidence retrieval. The extension's CI status and measurements will be recorded only after the workflow completes.


### Phase 6 hierarchical Knowledge Forest extension — verified result

- GitHub Actions run 21: https://github.com/wizekin/Knowledge-Compression/actions/runs/52819810436 — success; 8/8 tests passed; benchmark runner completed and uploaded its report artifact.
- Corpus remains six synthetic claims, nine entities, 12 exact structured queries (six positive, six negative). All strategies returned exact claim/evidence results for all 12 queries.
- Flat synthetic canvas: 3.17 mean spatial operations/query; 900 serialized index/address-map bytes.
- Flat seeded-random layout: 3.17 mean spatial operations/query; 900 bytes.
- Synthetic quadtree forest: depth 2, 14 nodes, 6 mean node visits/query; 1,464 bytes; index/forest construction 25,157 ns in this run.
- Random quadtree forest: depth 2, 14 nodes, 6 mean node visits/query; 1,464 bytes; index/forest construction 17,437 ns in this run.
- On this tiny fixture, the quadtree is worse than flat spatial layouts in both navigation operations and serialized storage. These timings are machine-specific; operation counts and byte counts are deterministic for this fixture.
- The natural-image and natural-image-forest arms were not run because no natural photograph was supplied. The synthetic PNG test is only a parser/mechanics fixture.
- Conclusion: retain the quadtree as a negative experimental result, not as an adopted improvement. This does not establish that every possible hierarchy is ineffective.



## LS-0 — Lexical-semantic baseline audit (verified complete)

- Added a deterministic audit harness that invokes the existing Phase 3 exact surface-rule extractor against 12 synthetic diagnostic probes: two exact configured controls and ten lexical/syntactic/contextual variations.
- The code audit distinguishes bounded exact matching and explicit structured-field mapping from missing lexical interpretation. It records morphology, POS, synonym lookup, word-sense disambiguation, coreference, compositional negation/modality, paraphrase recognition and automatic relation inference as absent from the audited text path.
- Probe outcomes are diagnostics of the current extractor only. A residual is not a semantic judgment, and this is not an external semantic benchmark or accuracy score.
- No human annotation/adjudication, LLM, embeddings or neural extractor are used. LS-0 does not add a lexical/semantic subsystem.
- Source, probe and rule-spec SHA-256 digests are recorded in the generated report. See `Phase_LS0/README.md` and `Phase_LS0/output/ls0_report.json` after execution.
- GitHub Actions PR run 52844610735 succeeded; merged-main run 52844864426 succeeded; the selected-phase runner run 52844864348 also succeeded on the merge commit.
- Verified generated report: Phase_LS0/output/ls0_report.json (blob SHA 87f4c10361cfc6e24a535091beeb4bb0de59cede). It records 12 probes: 2 exact configured matches, 10 preserved residuals, 0 other outcomes. The two positive controls matched; all ten variation probes remained residuals.
- The report is deterministic for the frozen fixture/spec/source hashes. The result is a bounded diagnostic of exact-rule coverage, not semantic accuracy or generalization.
- **Status: complete for baseline characterization; no lexical-semantic improvement has yet been implemented.**


## LS-1 — Versioned lexical foundation (verified bounded WNDB import)

- Added a deterministic importer for the checksum-pinned Open English WordNet 2026 core WNDB release (9,620,739-byte release asset; SHA-256 `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`).
- The importer creates a local SQLite lexical index containing lemma/POS/sense ordering, synset definitions/glosses, same-synset members, typed WordNet pointers including lexical source/target indices, and irregular morphology exception mappings.
- Added Unicode NFKC/casefold lookup normalization, span-preserving tokenization, WordNet-style suffix candidate generation validated against known lemmas, and full sense enumeration. The API returns possible lexical POS categories, not a grammatical POS tag.
- Ambiguous words are not collapsed: all indexed senses are returned. Same-synset members are sense-bound and not treated as universal synonyms.
- Added isolated WNDB fixture tests for polysemy/POS ambiguity, relation preservation, regular and irregular morphology, normalization, exact token-span reconstruction, unknown-word abstention, digest enforcement and provenance.
- Full source archive is downloaded and checksum-verified at execution time; SQLite is an Actions artifact/local build output and is intentionally not committed to Git. The JSON report records resource and database hashes.
- No sentence-level semantics, contextual word-sense disambiguation, factual validation, human annotation, LLM or embedding model is introduced.
- Verified historical GitHub Actions run 52880368568 succeeded: its deterministic fixture suite passed; the pinned 2026 WNDB archive downloaded, passed SHA-256 verification, imported into SQLite, and uploaded as artifact 18294838041.
- Observed import: 135,338 distinct lemma/POS entries; 127,365 distinct lemmas; 185,181 lemma-sense links; 107,535 synsets; 185,133 synset memberships; 337,692 WNDB pointer records; 4,466 irregular exception mappings; 0 dangling relation targets. SQLite: 68,796,416 bytes, SHA-256 `2834d13249eeadaa0580904dbd6349f5b5d701bd2a23aa1d26d28494a012e4d9`.
- Functional probes: `bank` returned 18 senses across noun and verb; `dogs` resolved to `dog` by validated suffix rule; `went` to `go` and `mice` to `mouse` via source exception mappings; token spans reconstructed the exact probe text.
- The publisher reports 136,018 words and 348,517 relations for the core edition. Observed distinct lemma/POS entries and WNDB pointer counts are lower (135,338 and 337,692); this discrepancy is unresolved. Synset count matches. Zero dangling pointers establishes internal integrity, not completeness. See `Phase_LS1/RESULTS.md`.
- **Status: complete for the implemented WNDB lexical-index scope; source-count reconciliation remains open.**


## LS-1.1 — WNDB coverage audit and Phase 3 lexical integration

- Added `Phase_LS1_1/audit_wndb.py`, which independently recounts OEWN WNDB index/data records and compares six import measures against the LS-1 SQLite database: distinct lemmas, lemma/POS entries, lemma-sense links, synsets, member slots and pointer records. It also separates lexical and synset-level pointer counts.
- Added `Phase_3/lexical_adapter.py` and an optional `--lexicon-db` mode to the Phase 3 runner. The sidecar records all lexicon-returned lemma/POS candidates and senses for each word token, with exact character and UTF-8 byte offsets.
- The lexical sidecar is explicitly diagnostic: it does not alter canonical claims, residuals, source bytes or provenance; it does not select senses, parse sentences, or infer semantic relations.
- Added exact-byte/line-ending adapter tests and WNDB parser tests, including verb frames, omitted empty frame sections, adjective satellite records, duplicate normalized members and phase-manifest arguments.
- PR #10 remains merged to `main`. The audit/parser corrections and additional tests are carried in the open LS-1.2/LS-1.3 pull-request branches.
- GitHub Actions runs 52908195501 (LS-1.2 branch) and 52908198693 (LS-1.3 branch) both completed successfully. The LS-1.3 run passed Phase 3 29/29, LS-1.1 18/18, LS-1.2 7/7 and LS-1.3 7/7 tests; the historical LS-1 fixture suite also passed. It then completed the pinned full-resource import, WNDB source audit, real Phase 3 sidecar integration and artifact upload.
- The audit now compares distinct normalized synset-member rows, matching the importer’s unique `(synset_id, lemma)` storage. It separately reports raw word slots and duplicate normalized slots. WNDB-to-SQLite counts match; publisher cross-format totals remain unreconciled by 680 words and 10,825 relations.
- **Status: implementation and full-resource Actions validation passed; publisher cross-format count reconciliation remains open.**


## LS-1.2 — Context-sensitive word-sense analysis

- Added `Phase_LS1_2/contextual_wsd.py`: deterministic Lesk-style ranking compares sentence-context lemma terms with each candidate sense's definition gloss and same-synset members.
- Scores are transparent unique-term overlap counts, not probabilities. A sense is selected only when the top score is nonzero and exceeds the runner-up by at least one; otherwise the analyzer abstains.
- Each token-level result records context tokens/terms, candidate sense IDs, scores, overlap evidence, thresholds and decision status.
- Integrated the contextual result into the optional Phase 3 lexical sidecar. Canonical claims, residuals, source bytes and provenance are unchanged.
- Added seven synthetic-fixture tests for financial/river senses of "bank", tie abstention, absent evidence, unknown words, sentence-boundary isolation and deterministic output.
- The LS-1.1 GitHub Actions workflow includes LS-1.2 tests and full-resource Phase 3 integration. Run 52908198693 passed LS-1.2 8/8 tests and completed the full-resource audit and Phase 3 integration. This is conformance/integration evidence, not a real-corpus semantic accuracy result.
- Limitations: lexical-overlap baseline only; no syntax, compositional semantics, coreference, negation reasoning or factual verification. Scores are not calibrated confidence. Synthetic tests establish fixture behavior, not real-corpus semantic accuracy.
- **Status: implementation and Actions validation passed; semantic accuracy improvement remains unproven.**


## LS-1.3 — Grammatical roles and compositional context

- Added `Phase_LS1_3/compositional_context.py`, a deterministic shallow analyzer using LS-1 lexical POS candidates and local word order.
- It proposes subject, predicate, direct-object, prepositional-object, noun-modifier and simple copular-complement roles, preserving rule-level evidence and token indices.
- Added a role-weighted sense scorer. Gloss/member overlaps receive heuristic weights: predicate 3; subject/direct object/prepositional object/complement 2; noun modifier/other context 1. Scores are not probabilities or learned parameters.
- The optional Phase 3 lexical sidecar now carries the LS-1.3 analysis and summary alongside LS-1.2's unweighted baseline. Canonical claims, residuals, source bytes and provenance are unchanged.
- Seven deterministic fixture tests cover basic roles, role-weighted sense ranking, abstention, offsets and determinism.
- **Validation passed:** run 52908198693 passed the LS-1.3 suite (7/7), the other lexical/Phase 3 unit suites, the pinned full-resource WNDB import and source-to-SQLite audit, and the real Phase 3 lexical/compositional sidecar integration.
- **Frozen LS-1.4 benchmark comparison (all POS strata):** LS-1.3 emitted role-weighted selections on 298 instances; 168/298 (56.38%) matched the machine gold label. The most-frequent-sense baseline matched 202/298 (67.79%) on those same selected instances. The role-weighted heuristic underperformed by 11.41 percentage points; it does not beat this baseline.
- This all-strata comparison is distinct from the polysemous-only LS-1.4 result below (139/400 selected; 42 correct; 30.22% selective accuracy). Neither result establishes general semantic understanding or independent-domain accuracy.
- Limitations include weak handling of passive voice, coordination, relative/nested clauses and long-distance dependencies. The approach is not a dependency parser or full compositional semantic model.
- **Status: implementation and Actions validation passed; the current role-weighted scorer has a documented negative result against the MFS baseline.**


## LS-1.5 — Candidate-contrastive lexical evidence

- Added a separate candidate-contrastive scorer. A context term shared by every available candidate receives zero; a term unique to one candidate receives weight one; intermediate candidate frequencies receive proportional weight. Repeated context terms are deduplicated.
- LS-1.3 role hypotheses are retained for diagnostic breakdowns but do not influence LS-1.5 scores. This isolates lexical discrimination from the shallow role-weight heuristic implicated by LS-1.4's coverage/selectivity trade-off.
- The evaluator reuses LS-1.4's frozen benchmark and leakage-removing cached lexicon wrapper. It passes POS-specific candidate constraints per exact target span and asserts candidate counts match the frozen manifest records.
- Eight standard-library unittest cases cover shared evidence, unique evidence, ties, single-candidate support, repeated terms, diagnostic-only roles and invalid input. Full benchmark result pending CI.
- No broad semantic accuracy, external corpus validity, human agreement, compression gain or visual-carrier result is claimed.
- **Status: implementation committed; full-resource benchmark and evaluation completed in Actions.**


## LS-1.5 — Candidate-contrastive lexical evidence (verified)

- Added a separate scorer that deduplicates context terms and weights each by how selectively it occurs across the target's available candidate signatures. Terms shared by every candidate contribute zero; unique terms contribute one. LS-1.3 role hypotheses are diagnostics only, not score weights.
- Evaluator reuses LS-1.4's frozen 800-instance benchmark and leakage-removing cached lexicon wrapper, supplies exact POS-specific candidate sets and verifies candidate counts.
- GitHub Actions run 52913033854 succeeded. Its historical standard-library suites passed across Phase 3, LS-1.1 through LS-1.5, and the then-current LS-1 fixture suite — no pytest. The current LS-1 suite now has 15 tests after the stable synset-alias regression was added. Pinned OEWN import, WNDB audit, frozen benchmark build, both prior-system evaluation, LS-1.5 evaluation, Phase 3 integration and artifact upload passed.
- LS-1.5 overall: 86/800 selected (10.75%), 69 correct, 17 incorrect; selective accuracy 80.23%, all-instance accuracy 8.63%. The overall figure includes 51 single-sense selections whose only available candidate makes their correctness structurally forced.
- Polysemous-only: 35/400 selected (8.75%), 18 correct, 17 incorrect; selective accuracy 51.43%, all-instance accuracy 4.50%. LS-1.2: 40/400, 16 correct, 24 incorrect, 40.00% selective accuracy. LS-1.3: 139/400, 42 correct, 97 incorrect, 30.22% selective accuracy. LS-1.5 is more conservative and has higher observed selective accuracy on this subset, but coverage is lower; Wilson intervals overlap and no paired significance test was run.
- Adverb coverage is especially low (3/200, 1.50%). Predicate-target selection is 38/327 with 26 correct, 12 incorrect; roles are system-generated diagnostics, not independent gold.
- Interpretation: retain LS-1.5 as a conservative candidate scorer/abstention policy for further testing, not as a proven general WSD improvement. OEWN source-derived benchmark limitations remain. No compression or visual-carrier claim.
- **Status: implementation and full benchmark CI passed.** The final RESULTS.md and status/roadmap documentation updates after the run are documentation-only and were not separately rerun in CI.


## LS-1.6 — Independent lexical-semantic evaluation

- Implemented official archive importers for WiC v1.0 and MCL-WiC English-English; source-provided train/validation/test splits are preserved. Both source archives and normalized inputs are SHA-256 recorded in the frozen manifest.
- Combined frozen secondary external-reference benchmark: 17,466 pairs (13,428 train, 1,638 validation, 2,400 test); canonical SHA-256 `786c4d646e66a9719253485c2c3fb55c06a59d2173c2e92fd66ccd2b34fa28c8`. Duplicate audit found one exact duplicate group within WiC training, zero near duplicates at Jaccard 0.90, and no cross-split leakage.
- GitHub Actions run 53026600165 completed the full pipeline, including OEWN lexical database build, archive downloads, normalization, freeze gate, LS-1.2/1.3/1.5 predictions, evaluation and artifact upload. LS-1.6 standard-library suite: 25/25 tests passed.
- Overall held-out test (2,400 pairs): global-majority baseline 50.00%; lemma-majority baseline 48.79%; LS-1.2 2.96% all-instance accuracy (4.33% coverage; 68.27% selective accuracy); LS-1.3 20.17% (36.54% coverage; 55.19% selective); LS-1.5 2.88% (4.25% coverage; 67.65% selective).
- All three methods significantly underperformed the global-majority baseline under paired exact McNemar tests. LS-1.3 was better than LS-1.2/1.5 but still poor. LS-1.5 did not significantly differ from LS-1.2 (p=0.50). No model is accepted as a general lexical-semantic solution based on this test.
- **Label provenance limitation:** WiC and MCL-WiC have upstream human-curated/manual labels. The project used fixed labels without human annotation, adjudication, or participants. These results are secondary external-reference evidence only; they do not meet the machine-labelled primary benchmark requirement.
- **Status: secondary external-reference evaluation complete; primary machine-labelled benchmark from at least two independent licensed sources remains pending.** See `Phase_LS1_6/EXTERNAL_REFERENCE_RESULTS.md`.


## LS-1.7 — Primary machine-derived lexical benchmark

- Implementation scaffold added on branch `research/ls-1-7-machine-labelled-benchmark`: Wikidata Lexemes CC0 and Simple English Wiktionary/Wiktextract (upstream CC BY-SA 4.0/GFDL) source registry and acquisition adapters.
- Labels are deterministically derived from explicit sense IDs; same-sense example pairs are positive and different-sense pairs are negative. No human annotation, adjudication, or LLM-generated labels are performed by the project.
- Lemma-level SHA-256 splitting (80/10/10) occurs before pair generation. The same lemma cannot cross train, validation, and test. Per-lemma positive/negative pair selection is deterministic and balanced.
- Cross-source exact and high-overlap sentence duplicates are filtered and recorded. Distinct source publishers do not prove independent underlying evidence; the OEWN lexical-inventory familiarity risk remains.
- Standard-library unittest fixtures cover both source import formats, sense-derived labels, split isolation, exact overlap filtering, and freeze rejection for inconsistent labels.
- **Status: pending live source acquisition, benchmark yield/independence audit, frozen artifact, and model evaluation.** No live benchmark size or accuracy result is claimed.
- Initial external CI acquisition attempt: Simple English Wiktionary/Wiktextract download and gzip validation succeeded (4,793,193 bytes; 62,911 JSONL records; SHA-256 `30e7001b77150c775eaafefadfb5e3c3796bbe925d4fa0a9ad0ac7424d6c2739`). The following Wikidata WDQS request returned HTTP 429 during a service rate-limit/outage window, so normalization, pair generation, and freezing did not run; the downloaded archive was not retained as a workflow artifact. The acquisition adapter now tries the official QLever-backed endpoint and a public QLever endpoint before the legacy endpoint, but this fallback has not yet been validated by a successful live run.


### LS-1.7 live verification trigger

A fresh external acquisition/normalization run is required after the SPARQL Results XML parser fix. The LS-1.7 push workflow now watches `Phase_LS1_7/**` as well as its workflow file, so merging a phase-source update launches the live acquisition path. Do not treat the benchmark as frozen or evaluation-ready until that run and the source-quality audit succeed.


## LS-1.7 / LS-1.8 lexical-source adequacy checkpoint — 1 January 2027

- LS-1.7 live Actions run completed acquisition, normalization, benchmark generation and artifact upload. Candidate benchmark size: 10,920 pairs. Source contribution: Simple English Wiktionary/Wiktextract 10,808 pairs; Wikidata Lexemes 112 pairs. The held-out test contains 1,416 Wiktionary pairs and only 6 Wikidata pairs. This is a substantial source imbalance; a successful pipeline run is not evidence of balanced independent-source generalization. Preserve source-stratified reporting and do not pool this as a representative two-source test.
- LS-1.8 adds a DANTE source-qualification workflow and streaming XML structural inspector. DANTE is published by Foras na Gaeilge under CC BY 4.0; its repository uses Git LFS for the 138,822,981-byte XML object. The phase does not yet assert that DANTE's schema is understood or that it contributes benchmark-ready examples.
- LS-1.8 current evidence: three standard-library unittest fixtures are implemented; the actual external DANTE XML inspection runs only after the LS-1.8 branch is merged to main. No DANTE records, sense/example mapping, labels, or benchmark counts are claimed until that artifact is inspected.


## LS-1.9 implementation checkpoint — 1 January 2027

- Added a streaming DANTE extractor mapping headwords from `DEnt/HwdGp/HWD`, sense candidates from `DEnt/FwkSenCnt`, POS from `FwkSenCnt/POS @code`, meanings from `FwkSenCnt/MEANING`, and examples from `EX` descendants under `ExCnt` within the same sense node.
- No upstream sense/example ID attributes were observed in the LS-1.8 inspection. The extractor creates project-local structural IDs from the source SHA-256 and XML ordinals and explicitly labels them as non-upstream IDs.
- Ambiguous/incomplete senses are rejected; example paths, mixed text, and explicit `<b>` offsets are retained; duplicates are not removed at extraction time.
- Added five standard-library fixture tests and a PR/push workflow. GitHub Actions run 53139270195 passed 5/5 LS-1.9 tests. Repository-wide run 53139270067 passed 46/46 unittest suites, compiled 153 Python files, validated 34 manifests, and passed 140/140 frozen hard tests. The full DANTE extraction is intentionally skipped on pull requests and runs only after a push to main. Production extraction counts, rejected-record review, output hash, and duplicate/leakage audit remain pending.


## LS-1.9 production extraction and LS-1.10 checkpoint — 1 January 2027

- PR #27 was merged as bc2109e7c87945e4aa7b9226df1b65da4a505652. Its LS-1.9 tests passed and repository-wide CI passed.
- Push workflow run 53141022043 acquired DANTE commit 975bcae6bfc541a21d7b7903a162e16a634ba0d6, source SHA-256 f10ad12d0543a136ab63e86e8f6ade350f05cd5b22fb3bda5ade0715e669785b, and extracted 501,127 examples. Output SHA-256: 5ae44ddaadd14a58e46c5597b66c454dad2f9a7d67aaa4d634562dc39926f221.
- Reproducible production audit: 98,577 distinct structural sense IDs; 501,127 unique example record IDs; 4,718 exact strings reused across distinct sense contexts (12,102 records); 13,765 records match the explicit placeholder/template exclusion rule; no empty normalized examples or invalid marked-span offsets. See Phase_LS1_10/production_evidence/ls19_dante_audit.json.
- LS-1.10 adds source-specific licensing metadata, three-source normalization, exact duplicate removal across contexts, cross-source high-overlap filtering, template exclusion, globally deterministic lemma splits, per-source metrics, and a freeze gate requiring minimum held-out yield for every source. This is candidate generation, not a frozen benchmark or semantic-performance evaluation.
- The generic selected-phase runner failed on the LS-1.9 merge because its manifest selector incorrectly escaped the dot and newline. LS-1.10 includes a narrow selector correction; its behavior must be confirmed by CI on merge.

- LS-1.10 validation: Actions run 53143230308 passed 9/9 phase fixtures. Repository-wide run 53143230377 passed 47/47 unittest suites, compiled 158 Python files, validated 35 phase manifests, and passed 140/140 frozen hard tests. Live production run 53147688956 completed all acquisition, normalization, candidate, freeze-gate, and artifact-upload steps successfully; its three-source candidate remained not frozen because Wikidata failed the declared held-out minimums.


## LS-1.10 production qualification audit — 1 January 2027

- Merged license-download repair PR #29 (merge commit `651aea94622a9804177f15a2263cad49675537f8`) removed the earlier GNU license endpoint failure. In production run 53147688956, DANTE acquisition/extraction, production audit, Wiktionary/Wikidata acquisition, both license downloads, three-source normalization, candidate build, freeze gate, and evidence artifact upload all completed successfully.
- Candidate size: 874,850 pairs — DANTE 864,354 (18,252 pair-producing lemmas), Simple English Wiktionary/Wiktextract 10,402 (1,424 pair-producing lemmas), and Wikidata Lexemes 94 (26 pair-producing lemmas).
- Held-out yields: DANTE 82,856 pairs (41,428 positive / 41,428 negative; 1,776 lemmas); Wiktionary 1,038 (519 / 519; 140 lemmas); Wikidata 2 (1 / 1; 1 lemma). The declared minimum is 30 pairs per label and 10 lemmas per source. Wikidata fails; the three-source freeze report is correctly `candidate_not_frozen` / `not_qualified`.
- Duplicate/template audit: 529,012 input examples; 315 same-sense exact duplicates collapsed; 4,893 cross-context exact-duplicate groups and 12,457 records removed; 11,272 template records removed; zero near-duplicate pairs removed at Jaccard 0.90; 504,968 examples retained (DANTE 477,745; Wiktionary 26,007; Wikidata 1,216). A zero detector count is not proof of zero near-duplicate or paraphrase leakage.
- The Wikidata snapshot normalized to 1,319 usable examples and produced 94 pairs across 26 pair-producing lemmas. Its acquisition provenance row counter is not directly comparable with XML result counts. This is a task-specific observed yield limitation, not a claim about all Wikidata Lexemes.
- Repository-wide Actions run 53147688888 succeeded: 47/47 discovered unittest suites, 160 Python files compiled, 35 manifests validated, and 140/140 frozen hard tests passed. This run predates LS-1.11 additions.


## LS-1.11 — Source-qualified primary benchmark

- Purpose: retain the LS-1.10 minimums unchanged, include every source independently meeting them in a primary benchmark, and preserve underqualified source pairs in separate supplementary files. At least two source families must qualify or the phase fails closed.
- The observed snapshot supports DANTE and Simple English Wiktionary independently. Wikidata's 94 total candidate pairs and one held-out lemma are insufficient; it remains supplementary and must not be pooled into primary metrics.
- Implementation validates candidate/registry hashes, source-family/license consistency, label agreement with explicit sense IDs, unique pair IDs, evidence/source-record references, non-empty distinct sentences, and global lemma split isolation. It recomputes source/split metrics from candidate rows rather than trusting only the prior manifest.
- LS-1.11 Actions run 53151576846 passed all 8/8 standard-library unittest fixtures. The tests cover qualification, exclusion, fail-closed behavior, split leakage, candidate/registry hash mismatch, licensing, label integrity, and class presence across splits.
- Repository-wide Actions run 53151576840 passed: 48/48 unittest suites, 162 Python files compiled, 36 phase manifests validated, zero syntax/manifest errors, and 140/140 frozen hard tests. The run also completed the pinned OEWN resource build and benchmark step. The LS-1.11 live source qualification is intentionally skipped on pull requests and remains pending after merge.
- No semantic performance is measured by LS-1.11; this phase establishes a benchmark artifact and provenance boundary only.


## LS-1.11 production qualification and LS-1.12 evaluation foundation — 1 January 2027

- LS-1.11 PR #30 merged at `75323629a5f0be7fe5d3b20bcfe19d1d2527092a`. Production Actions run 53154059966 completed successfully; artifact 18407464625 was downloaded and inspected.
- The frozen primary benchmark contains 874,756 rows (SHA-256 `4312cdec5feeb6f2856af22a88d616ce55a430387617df24cc6f3e783870673e`): DANTE 864,354 and Simple English Wiktionary/Wiktextract 10,402. Their test portions contain 82,856 pairs (41,428 per label; 1,776 lemmas) and 1,038 pairs (519 per label; 140 lemmas), respectively.
- Wikidata Lexemes remains supplementary: 94 candidate pairs, including only one pair per label and one test lemma. The LS-1.10 three-source candidate remains not frozen; LS-1.11 did not lower any qualification threshold.
- Independent inspection recomputed the primary hash and row count, checked all IDs, label/sense-ID relations, label methods, evidence/source-record cardinality, non-identical sentence pairs, and global lemma split isolation. No violations were found. Source-specific licensing remains explicit (DANTE CC-BY-4.0; Wiktionary CC-BY-SA-4.0 and GFDL terms).
- Repository-wide Actions run 53154059960 completed successfully, including repository checks, pinned OEWN resource build and frozen hard tests. LS-1.11 phase tests also passed. The generic phase runner failed on the multi-manifest merge because it required exactly one manifest; LS-1.12 includes a safe skip for ambiguous multi-manifest pushes.
- LS-1.12 implements an evaluator for LS-1.2, LS-1.3 and LS-1.5 on the untouched LS-1.11 test split. It verifies the benchmark artifact, resolves only unique target occurrences, reports coverage and selective/all-instance metrics, Wilson intervals, per-source/per-POS results, validation-only majority baselines and paired exact McNemar tests.
- Predictions compare equality of OEWN synset IDs against equality of source-specific gold sense IDs. This is cross-inventory binary transfer, not direct sense-ID alignment. LS-1.12 Actions run 53156104134 passed 13/13 phase tests. Repository-wide run 53156104002 passed 49/49 unittest suites, compiled 164 Python files, validated 37 phase manifests, and passed 140/140 frozen hard tests. Production evaluation has not yet run; no semantic-performance result is claimed.


## LS-1.13 — Cross-source generalization and lexical stress evaluation

- Implementation added on branch `phase/ls1-13-cross-domain-adversarial`: deterministic source-held-out, rare-sense, polysemous-lemma, high-overlap different-sense, and low-overlap same-sense slices. Gold labels are unchanged LS-1.11 source-sense identity labels.
- The evaluator requires LS-1.12 prediction files to cover exactly the frozen LS-1.11 test IDs, then reports per-system metrics, per-source strata, paired exact McNemar comparisons, benchmark/prediction hashes, and slice-membership hashes.
- **Not measured:** semantic-domain generalization and syntactic-construction ambiguity. The frozen LS-1.11 benchmark has no licensed, source-attributed domain labels or construction labels. POS/source family are not used as substitute domain labels.
- No production result or test result is claimed until CI and the post-LS-1.12 production workflow complete.


## LS-1.13 production result and LS-1.14 implementation — 2 January 2027

- LS-1.13 production run 53275923162 completed successfully after PR #38 fixed the repository-root import path. Artifact `LS-1.13-generalization-evaluation` (ID 18455789993) contains the report and slice membership hashes; benchmark SHA-256 remains `4312cdec5feeb6f2856af22a88d616ce55a430387617df24cc6f3e783870673e`.
- The frozen test set contains 83,894 pairs: 82,856 DANTE and 1,038 Simple English Wiktionary. The rare-sense frequency proxy selected all 83,894; the polysemous-lemma slice contained zero rows. These two strata do not support rare/common or polysemy comparisons. Source outputs are per-source strata for zero-shot lexical methods, not training-based source-held-out transfer. Semantic-domain and grammatical-construction labels remain unavailable.
- Overall LS-1.12-derived results in LS-1.13: LS-1.2 coverage 3.08%, selective accuracy 62.62%; LS-1.3 coverage 40.60%, selective accuracy 51.47%; LS-1.5 coverage 3.05%, selective accuracy 62.59%. With abstentions counted as wrong, all-instance accuracy was 1.93%, 20.89%, and 1.91%, respectively. The validation majority baselines achieved 50% overall accuracy at 100% coverage. These are source-sense equality task results, not broad semantic understanding.
- LS-1.14 implementation adds exact lemma/POS resolution, ambiguity-preserving seed senses, typed OEWN pointer traversal up to three hops, deterministic output, and sampled exact-pointer conformance. Its production result is pending; structural conformance against the same OEWN graph is not independent semantic accuracy.


## LS-1.14 production result — 2 January 2027

- PR #39 merged automatically after LS-1.14 unit tests, repository-wide validation, and the required frozen hard-test archive passed. The LS-1.14 production workflow run 53276398411 completed successfully; artifact `LS-1.14-semantic-network-evaluation` ID 18457276629 was downloaded and inspected.
- The pinned OEWN 2026 graph contains 107,535 synsets, 185,181 lexeme-sense links, 185,133 memberships and 337,692 typed relation edges across 24 relation types. Dangling relation targets: zero.
- Deterministic sampled exact-pointer retrieval matched 1,500/1,500 edges (100%). This is structural conformance against the same resource, not independent semantic accuracy, contextual word-sense disambiguation, entailment, or factual truth.
- Source archive SHA-256: `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`. Built SQLite database SHA-256: `2834d13249eeadaa0580904dbd6349f5b5d701bd2a23aa1d26d28494a012e4d9`.

| LS-1.15 | Integrated LS-1.12 predictions with LS-1.14 typed graph diagnostics | Production run 53278276989 succeeded after direct-execution repair; artifact 18457976103. |
| LS-1.16 | Context-sensitive WSD on pinned SemCor/OEWN; deterministic MFS and gloss-Lesk baselines | PR #50 evaluator corrections and PR #51 documentation merged automatically. Corrected production run 53295429595 and post-merge main run 53298159504 succeeded; artifact 18466357257 inspected. 53/53 repository test suites and 140/140 frozen hard tests passed. Complete for one-source external-reference evaluation with inherited upstream labels. |
