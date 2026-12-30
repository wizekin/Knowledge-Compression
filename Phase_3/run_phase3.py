from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "Phase_1"))
from acquisition import acquire, verify_text_provenance, write_outputs
from knowledge_capsule import validate_capsule

source_bytes = (ROOT / "fixtures/source.txt").read_bytes()
spec = json.loads((ROOT / "fixtures/acquisition_spec.json").read_text(encoding="utf-8"))
capsule, manifest, residuals, report = acquire(source_bytes, spec)
validation = validate_capsule(capsule)
out = ROOT / "output"
write_outputs(capsule, manifest, residuals, report, source_bytes, out)
verification = verify_text_provenance(manifest, out, capsule)
report["canonical_validation"] = validation
report["provenance_verification"] = verification
report["limitations"] = [
    "synthetic fixture only",
    "exact literal templates; no general prose understanding",
    "no external publisher source or source-truth validation",
    "unmatched and ambiguous lines remain residuals",
    "no compression or visual encoding measured"
]
report["visual_carrier_connection"] = "emits source-traceable typed entities and ordered relations as candidate units for a later mathematical visual grammar; no image encoding/decoding is implemented"
(out / "phase3_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2, ensure_ascii=False))
