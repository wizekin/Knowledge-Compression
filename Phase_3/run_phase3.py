from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "Phase_1"))
from acquisition import acquire, verify_text_provenance, write_outputs
from structured_import import acquire_structured, verify_structured_provenance, write_structured_outputs
from knowledge_capsule import validate_capsule

out = ROOT / "output"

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
    "visual_carrier_connection": "both acquisition tracks emit source-traceable typed entities and ordered relations as candidate units for a later mathematical visual grammar; no image encoding/decoding is implemented",
    "overall_limitations": [
        "both fixtures are synthetic and small",
        "no general natural-language understanding",
        "no external-source fidelity or semantic truth is established",
        "no compression advantage or visual usefulness was measured"
    ]
}
(out / "phase3_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2, ensure_ascii=False))
