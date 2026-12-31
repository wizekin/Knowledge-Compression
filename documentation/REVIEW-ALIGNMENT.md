# Alignment Review — Knowledge Compression Review Notes vs Repository

> **Current-status note (31 December 2026):** This document records an earlier review of the repository and its then-current roadmap; it is not the current phase-status authority. The lexical-semantic track has since advanced through LS-1.6 and LS-EVAL-1 on the consolidated `phase-ls-eval-foundation` branch. PRs #11–#16 remain open and unmerged. Use [the authoritative roadmap](ROADMAP.md), [phase index](PHASES/README.md), and [current LS track overview](LEXICAL-SEMANTIC-TRACK.md) for current status and evidence.

**Review date:** 30 December 2026  
**Source reviewed:** Library file `Knowledge compression review.txt` (123,244 bytes; 1,986 rendered lines) and the referenced `templates.py` (2,993 bytes).  
**Repository reviewed:** `wizekin/Knowledge-Compression`, branch `main`, before this alignment change.  
**Purpose:** reconcile the review's competing recommendations with the actual code, recorded evidence, and active roadmap.

## Executive decision

> **Supersession note (30 December 2026):** This preliminary reconciliation treated E001 as the next critical-path experiment. That was too strong. The later comparative assessment weighs proposals against the actual implementation and project objective and selects a minimal 0.3S schema/validator before pattern benchmarking. See [RECOMMENDATION-ASSESSMENT.md](RECOMMENDATION-ASSESSMENT.md); it takes precedence wherever this preliminary note conflicts.

The review correctly identifies the largest research gap: **the repository has not tested whether automatically discovered, reusable patterns reduce the cost of encoding unseen information.** Existing phases have primarily transformed manually prepared or bounded records, while the natural-image branch analyses a synthetic drawing.

The recommended correction is not to replace the Knowledge Capsule idea with a log compressor, and not to discard every planned phase. It is to insert one tightly bounded, reproducible pattern-learning preflight and then make the remaining Phase 0 work earn its place.

The alignment decision is:

1. **Keep the knowledge-first architecture and the four separate scorecards.**
2. **Do not treat the existing `templates.py` as a validated compressor.** Preserve it as a baseline prototype; its cost accounting and fixed-width token model need correction before its results can guide the roadmap.
3. **Add E001 as a preliminary experiment, not as another numbered Phase 0.3 letter.** It tests automatic pattern induction and exact reconstruction without changing the canonical model.
4. **Retain 0.3S–0.3X, but revise their dependencies.** S produces a minimal schema and conformance parser; T supplies verifiable source snapshots; a knowledge-pattern benchmark can run after S/T without waiting for visual paths; U becomes a conditional geometry experiment; W supplies the stronger independent decoder; X makes separate go/no-go decisions.
5. **Freeze the 0.3O–0.3R visual branch.** Do not add more pixel-analysis phases before the knowledge-pattern experiment and Phase 0 exit gate.
6. **Do not use human annotation, human review, manual correction loops, or LLMs as project gates or fallback mechanisms.** They are excluded from this aligned plan. The replacement is deterministic processing, exact reconstruction checks, and machine-readable structured reference data whose scope is stated honestly.

The revised plan does not declare a compression win. It turns the central reuse hypothesis into an experiment capable of failing.

## 1. What the review establishes, and what it does not

The source file is an archive assembled from several review passes. It contains recommendations that conflict with one another, and its later sections correct some earlier conclusions.

| Review topic | Alignment decision |
|---|---|
| “Replace S–X with R1–R6” | Do not adopt as a replacement. R1–R6 identify useful experiment themes, but the later review returns to S–X. Keep S–X as the Phase 0 closure sequence and add E001 as a bounded preflight. |
| Schema and provenance before all pattern work | Keep a minimal S/T contract for knowledge-pattern experiments, but do not make text-only template induction wait for a knowledge schema. E001 has no schema dependency. |
| Move pattern reuse earlier | Accept. The knowledge-pattern benchmark must not depend on geometry from U. |
| Merge Phase 3 acquisition into Phase 4 | Do not merge the main roadmap phases yet. E001 tests form-level self-learning; later acquisition of typed knowledge remains a separate and harder problem. |
| Delay all visual work | Accept for new work. O–R remain frozen, U is conditional, and Phase 5/6 visual work waits for measured reusable patterns and a defined task. |
| Make the decoder independent earlier | Accept. S must define a small parser/conformance skeleton; W remains the full independent decoder package. |
| Use human annotation/review or LLM-assisted acquisition | Excluded from this plan, per project constraint. No human annotation templates, manual adjudication, correction burden, or LLM pipeline is an acceptance dependency. |
| Claim a 23% storage improvement from a shared registry | Do not claim it yet. The later review calls it a preliminary signal, but the referenced like-for-like serialization and cost calculations are not included as reproducible code/data in the Library or repository. It is a hypothesis for a controlled benchmark. |
| Treat the earlier 27% Phase 0 size loss as definitive for every representation | Do not overgeneralize. It is a result for the committed artifacts and settings. The later lean comparison suggests that baseline composition matters. Preserve the old result and run a new like-for-like experiment rather than overwriting history. |

The review also reports local test totals and several measurements. Unless the underlying corpus, command, inputs, logs, and hashes are present, those remain **reviewer-reported observations**, not repository-verified results.

## 2. Inspection of `templates.py`

### What it actually does

The script tokenizes each line with `\w+|\W`, groups lines by token count, and greedily generalizes repeated same-length token sequences into templates. A wildcard position is stored as a column of replacement tokens. Lines that do not fit a learned template are kept verbatim. The decoder reconstructs the original line sequence from template IDs, slot columns, and raw residual lines.

This is a useful first experiment because:
- It discovers surface patterns without a domain-specific rule list.
- It separates repeated structure from variable token positions.
- It preserves an exact reconstruction target for its supported text input.
- It retains unmatched lines rather than guessing how to encode them.

It is **not** yet a general pattern learner or a reliable compression benchmark.

### Confirmed limitations in the script

1. **Fixed token count.** A line can match only a template with exactly the same number of tokens. A slot can hold one token at one position, not a variable-length or multiword span. This is the main reason it does not transfer cleanly from fixed-format logs to prose.
2. **Greedy, order-dependent induction.** Each line is compared with the currently best template in its token-count bucket. The first suitable cluster can absorb examples and change its wildcard positions. There is no global clustering or minimum-description-length choice.
3. **Generalization can stall.** The similarity score counts wildcard positions as non-matches, so a template that has accumulated many variable positions can become difficult to extend.
4. **Exact repeated lines are mixed with generalized templates.** A template with no wildcard positions is merely a repeated whole-line dictionary entry. Results must report exact-line reuse separately from variable-slot structure discovery.
5. **The held-out XZ comparison is not valid as labelled.** `xz(lines) - xz(train)` is not the compressed size of the held-out set and does not simulate a shared XZ dictionary. Report standalone XZ sizes for train/test/full corpus, or implement a clearly specified stateful baseline.
6. **The held-out template cost omits the model.** The script prints the learned model size but compares the encoded test payload alone with the XZ calculation. The complete held-out cost must include the template model, format metadata, and residuals. If the model is shared across documents, state how many documents share it and report both total and amortized cost.
7. **The in-sample result is not an unseen result.** `full_t` is learned from the entire file before that same file is encoded. It is a full-dictionary batch experiment, not a held-out generalization result.
8. **The model-cost serialization is inconsistent.** The separate model measurement uses default `json.dumps` settings, while the full model calculation uses compact separators. All representations must use one canonical serialization.
9. **Assertions are used for the reconstruction gate.** Python can remove `assert` statements under optimization. A failed reconstruction must raise an explicit exception.
10. **No malformed-stream or resource-limit tests.** The decoder does not define stable errors for invalid template IDs, exhausted slot columns, inconsistent IDs/raw rows, or resource-exhausting payloads.
11. **The format is UTF-8 text, not arbitrary bytes.** Its input contract should say so. It has no versioned model format or explicit file-level encoding metadata.
12. **The reported corpus table is not reproducible from the supplied files.** The LogHub inputs, input hashes, exact run command, and full output log are not bundled with `templates.py`.

I ran a small synthetic repeated-log fixture to check the basic code path: it learned one template, matched the held-out lines, and reconstructed them exactly. That fixture was generated to fit this algorithm; it is a smoke test, **not** evidence of generalization or a real-corpus compression result.

### Correct role for this script

Keep this script as the **E001 baseline implementation**. Do not call its previous LogHub percentages validated results until the corpora, commands, model costs, and baselines are reproducible. E001 should compare the baseline with a corrected variable-length-slot implementation and a grammar-induction alternative, while retaining the exact decoder.

## 3. Repository findings confirmed against the current implementation

| Finding from the review | Current repository state | Required treatment |
|---|---|---|
| No automatic template induction in the project | No E001 experiment or reusable pattern learner exists in the repository | Add E001 before treating the pattern-learning hypothesis as tested |
| 0.3E constants are lost | Confirmed: `extract_one()` writes slots only from regex capture groups; constant entries in a frame's mapping are omitted if no corresponding named group exists | Mark 0.3E output as historical development output; correct and regenerate it only as a scoped bug fix, with downstream frozen hashes handled explicitly |
| Phase 0 query checks are weak | Confirmed: query pass conditions compare hard-coded record IDs; the displayed answers are fixed strings rather than values resolved from the decoded object | Replace with actual query functions that resolve returned values and compare those values with separately stored expected fixtures |
| Phase 0 checks rely on `assert` | Confirmed in the runner for PBM round-trip, canonical round-trip, and integrity | Use explicit exceptions or a test harness that remains active under `python -O` |
| Numeric codec lacks decimal support | Confirmed: the Phase 0 encoder handles null, booleans, integers, strings, lists, and dictionaries, but not floats | Define typed decimal/scaled-integer behavior in the versioned format; do not silently cast decimal values |
| Numeric codec has no embedded integrity check | Confirmed: the current KC-P0-NUMERIC stream has magic/version and structure checks, but no payload checksum | Add corruption detection in the next format contract or a hash-authenticated wrapper; a checksum detects corruption but does not correct it |
| `zigzag()` is unused | The encoder defines the helper but uses an inline signed-integer transform instead | Remove or use it when the codec is next revised |
| 0.3R reports truncation imprecisely | Confirmed: `peak_limit_reached` is currently `len(peaks) >= max_peaks`; this says the selected count hit the cap, not that additional unsuppressed peaks were omitted | Report threshold candidates, selected peaks, omitted peaks, and define truncation as omitted candidates greater than zero |
| 0.3R uses rounded endpoints | Confirmed: segment coordinates are rounded to two decimals | Fine for descriptive reports; never use these rounded values as an exact codec source. Use integer source geometry or exact residual-bearing values |
| 0.3N default paths are platform-specific | Confirmed: its CLI defaults use Windows-style parent-relative paths; the current manifest avoids them by passing explicit repository paths | Replace defaults with paths derived from `__file__` or repository root before relying on local default execution |
| Shared implementation package is absent | Confirmed: no `kc/` or installable package exists; 0.3R imports PBM/hash functions from Phase 0.3Q | Introduce a small shared package only when the next phase needs it; start with canonical JSON, hashing, PBM parsing, and schema primitives |
| Phase status mixes evidence types | Confirmed: some rows have Actions run IDs, some are user-reported, and some are historical artifacts with no test record | Add explicit evidence grades; never turn a user report or artifact-presence into a CI result |
| Automation documentation and workflow disagree | Confirmed: the top of `docs/AUTOMATION.md` describes `phases/<ID>` and `outputs/<ID>`; the actual workflow also supports root-level `Phase_*` and commits generated files into `Phase_*/output` | Rewrite the operator guide to describe the actual workflow and its gaps |
| Workflow does not validate every code push | Confirmed: push paths filter only phase manifest files; there is no pull-request test trigger | Add a separate read-only PR validation workflow before relying on CI for repository-wide quality |
| Workflow accepts only one changed manifest per push | Confirmed: push selection exits unless exactly one phase manifest changed | Keep that constraint explicit or change to a safe matrix; do not expect a multi-manifest refactor to run successfully |
| Workflow writes to main | Confirmed: `contents: write` and a bot commit of regenerated phase outputs are used | Prefer artifacts as the default evidence; promote frozen outputs through a separately reviewed path |
| Run metadata omits input hashes | Confirmed: current metadata hashes generated log/output files but does not include manifest-declared input hashes or manifest revision | Record manifest revision and exact declared input hashes before execution |
| Workflow-dispatch input is interpolated into shell | Confirmed: the input is assigned through a direct GitHub expression in a shell script before validation | Pass dispatch input through an environment variable, then validate it before path use |

### CI coverage snapshot

At review time, there are 11 phase manifests: `0.3`, `0.3B–0.3F`, and `0.3N–0.3R`. Phases 0 and 0.2 are historical/manual baselines; 0.3G–0.3M have no current phase manifest. Therefore the manifest workflow is not a complete repository-wide test runner. The 193-test total in the review is not a current CI record in the repository.

The 0.3G import-path concern should be treated as an unverified execution-context risk until the test is run under the exact command and working directory intended for its future manifest; do not promote the reviewer's local failure to a repository fact without that reproduction.

## 4. Findings that must remain hypotheses

### The lean shared-registry size result

The final section reports a lean-text XZ size of 2,480 bytes, a marginal shared-registry skeleton size of 1,904 bytes, a 1,828-byte registry, and a break-even near 3.2 capsules. This is an interesting hypothesis about registry amortization.

However, the review itself notes that this result uses one small curated capsule and a chosen boundary between “knowledge” and “commentary.” The corresponding serialized files, generation program, baseline definition, and reproducible command are not in the supplied Library artifacts or current repository. Keep the result as a **reviewer-reported, unverified preliminary measurement**. Do not replace the recorded Phase 0 or 0.2 size results with it.

### LogHub and prose percentages

The script and review text do not include the corpus snapshots or hashes needed to reproduce the HDFS, Apache, OpenSSH, and prose table. Treat those percentages as reviewer-reported only. Re-run from frozen, license-compatible corpora under a shared measurement harness before using them in project claims.

### Semantic fidelity

An exact capsule-to-bytes-to-capsule round-trip proves serializer/decoder fidelity to the supplied capsule. It does not prove that the capsule preserves all information in the source, or that the encoded claims are true. Without human annotation or an LLM, the safe path is to use machine-readable structured source datasets with deterministic field-level reference checks. The resulting conclusion must be limited to the fields and transformations that those sources expose; it is not general understanding of arbitrary prose.

## 5. Reconciled roadmap and dependency changes

### E001 — automatic pattern-induction preflight (before 0.3S)

This is a bounded experiment, **not a new Phase 0.3 letter** and not a replacement for the Knowledge Capsule roadmap.

- Start with `templates.py` as the baseline, then add a variable-length slot method and a grammar-induction comparison.
- Use frozen, license-compatible corpora with checksums and a declared train/test split.
- Include at least one repetitive structured-text corpus and one natural-prose corpus. Keep results separate; success on logs is not success on prose.
- Compare exact reconstruction with XZ and Zstandard on the same byte-equivalent text. For pattern/grammar claims, include Re-Pair or Sequitur as algorithmic baselines.
- Report train, held-out, and whole-corpus costs separately.
- Count the full learned model, slot values, residuals, headers, dictionaries, schema, and any shared-resource assumptions. State the number of documents sharing each model and give total as well as amortized cost.
- Report held-out pattern coverage, raw residual rate, exact reconstruction, runtime, peak memory, and total bytes. Separate exact repeated-line reuse from generalized templates.
- Do not interpret exact reconstruction as semantic understanding.

**Proposed pass condition:** exact reconstruction on every supported test input, and a reproducible improvement of at least 5% in complete held-out cost over the strongest applicable baseline on the intended prose corpus, with the learned model included. If it only improves logs, classify it as a specialised log-pattern result, not evidence of natural-text or knowledge compression. If the prose condition fails after three materially different deterministic methods, stop describing this branch as a general text-compression route and preserve the negative result.

### Phase 0.3S — schema plus early conformance skeleton

Keep S, but scope it to the smallest schema that current Phase 0/0.2 records require. It must define versioned records, IDs, typed references, ordered predicate roles, numeric values/units, polarity, uncertainty, modality, time, scope, unresolved/absent/unknown states, and deterministic serialization.

**Move decoder thinking earlier:** S must include a small parser/validator skeleton and valid/invalid conformance vectors. This does not replace the independent decoder in W; it prevents later phases from relying on informal dictionaries.

### Phase 0.3T — reproducible source snapshots

Keep T. Store actual captured bytes or an explicitly bounded excerpt bundle; define snapshot and digest scope; distinguish whole-source, snapshot, excerpt, evidence-span, and record hashes; and make locators resolve deterministically. This phase must not imply that a matching hash proves source truth.

### Phase 0.3V-K — knowledge-pattern reuse benchmark

Move the knowledge-pattern benchmark ahead of geometry. It depends on S and T, **not** on U. Test repeated claim shapes, typed subgraphs, qualifiers, source references, and structured-record patterns over growing corpora. Include near-matches that differ in role, polarity, unit, time, scope, or evidence. Compare with XZ, Zstandard, and grammar-based pattern compressors. Count the complete model and shared-registry cost.

### Phase 0.3U-G — optional geometry/path experiment

U is not a prerequisite for the knowledge-pattern benchmark. Retain it only as an optional geometry experiment after the core model is stable.

Use authoritative source-known geometry from the 0.3O specification as exact fixtures. Treat 0.3R Hough detections as pixel-derived hypotheses/residuals, not as complete or authoritative geometry. If Hough data are ever used, first correct the peak-cap accounting. Do not use rounded segment endpoints in a reversible format.

### Phase 0.3W — full independent decoder/conformance

**Complete for the bounded frozen-input scope.** GitHub Actions run 46 passed 26/26 tests. The independent Python implementation (without imports from the 0.3S/T/V-K/O/P producer modules) verified both canonical capsules, 7 provenance snapshots, 29 locators, 36 evidence spans, 274 canonical-record hashes, exact decoding of 13 held-out pattern records, 28 geometry primitives, and the 0.3P PBM P4 raster/sidecar including dimensions, row stride and padding semantics.

This is a separate Python implementation, not a second-language interoperability test. The sidecar preserves the exact vector scene and is linked to the PBM raster by hashes; pixel-to-semantic-vector reconstruction is not implemented. Full publisher-document bytes are still unavailable.

### Phase 0.3X — Phase 0 exit decision

**Complete.** GitHub Actions run 52 passed 12/12 Phase X tests, re-ran all ten deterministic legacy lookups on both Phase 0 and Phase 0.2 capsules (20/20), and re-ran the 0.3S, 0.3T, 0.3V-K and 0.3W test suites (84/84) plus all four upstream runners.

The five scorecards resolve as follows:
- **Knowledge-field fidelity: NOT ESTABLISHED.** The capsules are manually curated; no complete independent source-field-to-capsule comparison was run.
- **Exact independent decoding: PASS, bounded.** Canonical objects, excerpt provenance, pattern stream, abstract geometry specification and synthetic PBM P4 raster/sidecar verify under an independent Python implementation, not a second-language implementation.
- **Automatic pattern reuse: NEGATIVE on the tested corpus.** 0/13 held-out claims reused a learned pattern; exact reconstruction passed.
- **Storage efficiency: NEGATIVE on the tested corpus.** The 15,015 B complete pattern codec is larger than raw (11,076 B), XZ (1,388 B), Zstandard (1,336 B) and Re-Pair (5,034 B).
- **Visual usefulness: UNMEASURED.** The raster is synthetic; pixel-to-semantic-vector decoding and a task advantage have not been demonstrated.

The decision authorises Main Phase 1 only as knowledge-architecture specification with explicit source-field fidelity contracts. It does not authorise compression claims or further visual/natural-image work. U-G is deferred unless a concrete geometry question emerges; E001 remains optional.

## 6. What is explicitly out of scope

The following review suggestions are not included in the active plan:
- independent or manual human annotation;
- manual adjudication, human correction ledgers, or human approval as phase gates;
- LLMs, embeddings, or neural extractors;
- treating human intervention as a measure of learning efficiency.

Learning efficiency is instead measured by automatic pattern reuse: held-out residual rate, learned-model growth, marginal bits per new record, and cost amortization as the training corpus grows.

## 7. Current implementation order

1. **0.3S:** canonical capsule schema and migration contract — complete for bounded scope.
2. **0.3T:** excerpt snapshot and locator provenance — complete for available excerpt bundles.
3. **0.3V-K:** knowledge-pattern reuse benchmark — complete; negative on tested corpus.
4. **0.3W:** independent Python decoder and frozen cross-representation conformance — complete for declared scope.
5. **0.3X:** integrated Phase 0 decision — complete; compression and visual work remain gated.
6. **Main Phase 1:** architecture and canonical Knowledge Capsule 1.0.0 — complete for declared specification and synthetic field-contract scope.
7. **Main Phase 2:** source identity and provenance — next.
8. **E001 and 0.3U-G:** optional; neither is a prerequisite unless a separately justified research question is activated.
9. **Main Phases 3–7:** proceed only within their evidence gates; Phase 6 remains conditional.

This alignment does not change historical phase results. Phase 0.3W passed its bounded scope, Phase 0.3X closed Phase 0, and Main Phase 1 has now implemented the 1.0.0 canonical architecture. Its 7/7 field checks use a synthetic fixture only; fidelity to external sources and manually curated Phase 0 claims remains unestablished. The negative V-K reuse/storage result and unmeasured visual scorecard remain binding.
