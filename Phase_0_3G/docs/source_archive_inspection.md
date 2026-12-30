# Phase 0.3E archive inspection record

The Phase 0.3E archive was located in the Library and materialized for inspection.

- Archive: `Knowledge_Compression_Phase_0_3E.zip`
- Archive size: 17,895 bytes
- Actual sentence input: `Phase_0_3E/development/development_sentences.json`
- Actual candidate output: `Phase_0_3E/output/predictions.json`
- Actual unsupported output: `Phase_0_3E/output/unsupported.json`
- Actual summary: `Phase_0_3E/output/run_summary.json`
- Input SHA-256 recorded by Phase 0.3E: `86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583`

The Phase 0.3G package preserves the actual relative filenames. It does not expect `phase03e_predictions.json`.

Important schema detail verified during inspection: `output/predictions.json` contains 24 rows, not only the 14 matches. Its 24 rows have 14 `CANDIDATE_MATCH` statuses and 10 `UNSUPPORTED` statuses. `output/unsupported.json` repeats the 10 unsupported rows as a secondary convenience list. Phase 0.3G audits this actual relationship and does not treat these two files as disjoint classes.
