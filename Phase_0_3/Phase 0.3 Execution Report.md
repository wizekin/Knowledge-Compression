# Knowledge Compression — Phase 0.3 Execution Report

**Status:** PASS for qualifier-aware structural matching on the authored test set; natural-language semantic matching remains untested.

## 1. Objective

Stress-test the Phase 0.2 duplicate matcher. The Phase 0.2 matcher defines identity using only:

`(predicate ID, argument-role/value pairs)`

It ignores qualifiers. Consequently, statements about different dates, statuses, scopes, or polarities can be merged if their predicate and arguments are identical.

## 2. Test design

- Reused the Phase 0.2 GET H2 capsule as the real-world knowledge context.
- Created 12 paired test cases covering equivalent paraphrases and materially different propositions.
- Manually supplied the structured gold annotations for each sentence: predicate, arguments, and qualifiers.
- Compared the legacy key with a candidate key that includes qualifiers.
- Kept the natural-language sentences visible in the test file so that the next phase can evaluate extraction separately.

**Important:** The sentences were not automatically parsed. Human-authored structured annotations were supplied to both matchers. This is a test of proposition identity after annotation, not a demonstration of natural-language understanding.

## 3. Results

| Metric | Legacy matcher | Qualifier-aware matcher |
|---|---:|---:|
| Correct pair decisions | 5/12 | 12/12 |
| False merges | 7 | 0 |
| False splits | 0 | 0 |

The test set contains three equivalent pairs and nine non-equivalent pairs. The legacy matcher merged all seven non-equivalent pairs whose predicate and arguments matched but whose qualifiers differed. The candidate matcher kept these distinctions.

## 4. Finding in the real capsule

The existing capsule contains a legacy-key collision between **CL006** and **CL023**:

- Both use predicate `P016` and arguments `capacity=E032`, `project=E001`.
- CL006 says the 300 MW project has full capacity scheduled for 2027.
- CL023 says RWE and ACER identify the project as 300 MW and adds the 2027 milestone in its human-readable gloss.
- Their qualifier structures differ, and CL023's evidence links include more than one source.

This is not proof that the records are wholly different facts. It exposes a modelling issue: CL023 combines capacity and a time-bound milestone, while CL006 already represents much of that proposition. The next data-cleanup step should split the compound statement into atomic propositions, then consolidate overlapping capacity records without losing provenance.

## 5. Interpretation and limits

The 12/12 score is a narrow controlled result, not a general accuracy estimate:

1. The test set is small and manually authored.
2. The gold annotations already contain the intended semantic interpretation.
3. The candidate matcher uses strict qualifier equality. This prevents some false merges but can create false splits when equivalent qualifiers are expressed differently, omitted, or represented with different granularity.
4. The matcher does not detect or resolve contradictions. It keeps different values separate.
5. It does not assess whether evidence truly supports a claim or whether sources are reliable.

## 6. Phase 0.3 conclusion

The test confirms a specific and actionable weakness in Phase 0.2: predicate-plus-arguments alone is insufficient for proposition identity. Qualifiers must participate in matching, but they need a canonical representation and explicit rules for which qualifier differences are identity-defining.

**Do not describe this as semantic understanding yet.** The system has not demonstrated that it can read two raw sentences and infer that they express the same fact.

## 7. Required next test

The next meaningful experiment should evaluate sentence-to-proposition extraction on held-out sentences. For each sentence, an independent annotation should specify:

- predicate;
- entities and argument roles;
- quantities and units;
- time and temporal scope;
- status and modality (planned, operating, completed, potential, etc.);
- polarity;
- geographic/project scope;
- evidence span and source.

Measure extraction accuracy separately from duplicate matching. Include paraphrases, omissions, ambiguous references, contradictions, and compound sentences. Do not tune on the held-out set.

## Files

- `run_phase03.py` — reproducible test runner.
- `output/phase03_test_cases.json` — paired cases and per-case decisions.
- `output/phase03_report.json` — machine-readable results and limitations.
