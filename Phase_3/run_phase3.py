from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(REPO / "Phase_1"))
sys.path.insert(0, str(REPO / "Phase_LS1"))
sys.path.insert(0, str(REPO / "Phase_LS1_2"))
sys.path.insert(0, str(REPO / "Phase_LS1_3"))
from acquisition import acquire, verify_text_provenance, write_outputs
from structured_import import acquire_structured, verify_structured_provenance, write_structured_outputs
from knowledge_capsule import validate_capsule

parser = argparse.ArgumentParser(description="Run bounded Phase 3 acquisition.")
parser.add_argument("--lexicon-db", type=Path, help="Optional LS-1 SQLite database for token-level lexical diagnostics.")
args = parser.parse_args()

out = ROOT / "output"
out.mkdir(parents=True, exist_ok=True)

# Track A: literal surface/relationship rules over supplied UTF-8 text.
text_bytes = (ROOT / "fixtures/source.txt").read_bytes()
spec = json.loads((ROOT / "fixtures/acquisition_spec.json").read_text(encoding="utf-8"))
text_capsule, text_manifest, residuals, text_report = acquire(text_bytes, spec)
text_validation = validate_capsule(text_capsule)
write_outputs(text_capsule, text_manifest, residuals, text_report, text_bytes, out)
text_verification = verify_text_provenance(text_manifest, out, text_capsule)

# Track B: explicit field mapping from a normalized structured JSON source.
structured_bytes = (ROOT / "fixtures/structured_source.json").read_bytes()
structured_capsule, structured_manifest, structured_report = acquire_structured(structured_bytes)
structured_validation = validate_capsule(structured_capsule)
structured_out = out / "structured"
write_structured_outputs(structured_capsule, structured_manifest, structured_report, structured_bytes, structured_out)
structured_verification = verify_structured_provenance(structured_manifest, structured_out, structured_capsule)
structured_report["canonical_validation"] = structured_validation
structured_report["provenance_verification"] = structured_verification
structured_report["limitations"] = [
    "synthetic structured JSON fixture only",
    "strict declared field mapping; unknown relation fields fail closed",
    "no external publisher source or source-truth validation",
    "no compression or visual encoding measured"
]
(structured_out / "report.json").write_text(json.dumps(structured_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

lexical_report = None
if args.lexicon_db:
    from lexicon import Lexicon
    from lexical_adapter import analyze_source
    with Lexicon(args.lexicon_db) as lexicon:
        lexical_report = analyze_source(text_bytes, lexicon)
    (out / "lexical_analysis.json").write_text(
        json.dumps(lexical_report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

report = {
    "phase": "Phase_3", "status": "PASS",
    "surface_rule_acquisition": {
        **text_report, "canonical_validation": text_validation,
        "provenance_verification": text_verification,
        "limitations": [
            "synthetic fixture only", "exact literal templates; no general prose understanding",
            "no external publisher source or source-truth validation",
            "unmatched and ambiguous lines remain residuals"
        ]
    },
    "structured_json_acquisition": structured_report,
    "lexical_analysis": ({
        "status": "completed_diagnostic_sidecar",
        "counts": lexical_report["counts"],
        "contextual_wsd_summary": lexical_report["contextual_wsd_summary"],
        "compositional_context_summary": lexical_report["compositional_context_summary"],
        "source_sha256": lexical_report["source_sha256"],
        "claim_generation": "disabled",
        "sense_selection": "all lexicon-returned senses preserved; LS-1.2 and LS-1.3 provide separate diagnostic rankings only"
    } if lexical_report else {
        "status": "not_requested", "claim_generation": "not_applicable"
    }),
    "visual_carrier_connection": "lexical annotations preserve candidate lemmas, distinct senses and source offsets as upstream units for a future mathematical visual grammar; no image encoding/decoding is implemented",
    "overall_limitations": [
        "both acquisition fixtures are synthetic and small",
        "no general natural-language understanding; contextual and role-aware sense ranking are limited lexical-overlap heuristics",
        "no external-source fidelity or semantic truth is established",
        "no compression advantage or visual usefulness was measured"
    ]
}
(out / "phase3_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2, ensure_ascii=False))
