# Knowledge Compression — Phase 0.3I
## Automated Semantic-Consistency Audit

### Purpose

Phase 0.3I audits the actual Phase 0.3H refinement output against the frozen Phase 0.3E source sentences, original predictions, and source manifest. It checks a bounded set of explicit invariants instead of adding more sentence-specific extraction patterns.

The central question is: **do the structured records preserve the source, evidence, qualifiers, provenance, and declared numerical relationships without contradicting their own constraints?**

### What it checks

1. **Input identity and coverage** — frozen Phase 0.3E SHA-256, Phase 0.3H report version, and one-to-one sentence IDs.
2. **Prediction preservation** — embedded Phase 0.3E prediction and status must match the original prediction artifact; unsupported records must remain unsupported.
3. **Evidence traceability** — every new Phase 0.3H refinement span must match the exact source substring at the recorded character offsets.
4. **Qualifier consistency** — explicit source phrases such as `around`, `more than`, `up to`, `From 2027`, `at the end of`, and `mid-2027` are checked against their declared operators (`APPROX`, `GT`, `LTE`, `STARTING_FROM`, `END_OF_YEAR`, `MID_YEAR`). Unknown qualifier wording is flagged for review rather than guessed.
5. **Numerical consistency** — route component sums are recomputed and checked against the declared lower/upper-bound operator. For D21, 41 + 13 = 54 is checked against the statement `more than 50`; the result is compatibility, not proof that the actual route total is exactly 54 km.
6. **Context-reference integrity** — current reference phrases and antecedent spans are checked; contextual candidates must point to an earlier source record with the same source and locator. Unresolved references remain unresolved.
7. **Review preservation** — Phase 0.3H clause-boundary review prompts remain visible.

### What it does not claim

- It is not a general semantic parser, coreference resolver, or factual verifier.
- A passing evidence span proves only that the quoted text occurs at the recorded offsets; it does not prove that the associated field has the correct meaning.
- The qualifier vocabulary is explicit and limited. It does not infer the meaning of arbitrary language.
- A compatible arithmetic relation does not establish the source's factual truth.
- Context candidates are checked for provenance and traceability, not independently validated as the correct antecedent.
- No accuracy, precision, recall, or generalization score is produced. The 24 sentences are development data, not a held-out set.
- No natural-image encoding, semantic path discovery, or compression is demonstrated.

### Required input: actual Phase 0.3H execution report

The Phase 0.3H JSON report is intentionally not fabricated or regenerated here. Copy the report produced by your successful Phase 0.3H run:

`Phase_0_3H/output/phase03h_refinements.json`

to:

`Phase_0_3I/inputs/phase03h_refinements.json`

Alternatively, pass its actual path with `--h-report`.

The package includes the exact Phase 0.3E source sentences, original predictions, and source manifest used by Phase 0.3H.

### Requirements

- Python 3.10 or newer
- Python standard library only; no pip installation required

### Run on Windows / VS Code

Open a terminal in the extracted `Phase_0_3I` folder. First run the tests. If your extracted Phase 0.3H folder is alongside Phase 0.3I, run the audit by pointing directly to its report:

```powershell
python -m unittest discover -s tests -v
python phase03i_audit.py --h-report "..\Phase_0_3H\output\phase03h_refinements.json"
```

Alternatively, copy the actual H report into `inputs` and use the default command:

```powershell
Copy-Item "..\Phase_0_3H\output\phase03h_refinements.json" ".\inputs\phase03h_refinements.json"
python phase03i_audit.py
```

If your folder layout differs, provide the full path:

```powershell
python phase03i_audit.py --h-report "D:\path\to\phase03h_refinements.json"
```

### Outputs

- `output/phase03i_audit.json` — complete machine-readable checks, findings, and limitations.
- `output/phase03i_report.md` — readable audit report.

Severity meanings:

- `ERROR`: a declared invariant failed (for example, an invalid span or operator mismatch).
- `WARNING`: unresolved ambiguity or a condition requiring human review.
- `INFO`: a limitation or review prompt retained without asserting an error.
- `PASS`: a specific programmed check passed. It is not an overall semantic accuracy score.

### Relationship to the main Knowledge Compression idea

The longer-term natural-image approach needs semantic nodes and relationships that mean something, rather than arbitrary pixel groups. Phase 0.3I checks whether selected text-side propositions, qualifiers, evidence, and contextual links are internally traceable and constraint-consistent. If this representation becomes reliable, it may later serve as a source of candidate semantic nodes and edges for mapping onto meaningful natural-image landmarks and paths. **This phase does not yet perform that mapping.**

### Execution status

The implementation, documentation, and test cases are prepared. The tests have **not** been run in the user's environment or by the assistant. Do not treat the package as tested until the user runs the commands and shares the results.
