# LS-EVAL-1 — Implementation Results

**Code status:** implemented; real external capture pending.

- Standard-library unittest: 13 tests are included.
- No pytest dependency or invocation.
- Tests cover source-record validation, deterministic document splits, reproducible sampling/hashes, split leakage, prior-phase exact overlap, Wilson intervals, paired exact tests, prediction validation, Wikipedia link spans and weak-label provenance.

No real Wikipedia snapshot, external benchmark size, ambiguity/domain balance, held-out count, frozen external benchmark hash, model score or cross-source generalization score is claimed. Those require a successful manual Actions capture and evaluation. The existing OEWN benchmark remains historical intrinsic evidence, not a new independent test.

The Wikipedia track is entity disambiguation, not WordNet WSD. It cannot be used to claim direct LS-1.2–LS-1.6 accuracy. An independent WSD-compatible source remains a required gate before LS-1.7.

**Decision:** the source-capture and benchmark-construction pipeline is implemented. Do not claim independent generalization or start LS-1.7 until the capture passes its adequacy gates and an independent WSD-compatible dataset is available.
