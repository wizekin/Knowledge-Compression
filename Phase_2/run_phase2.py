from __future__ import annotations
import json
from pathlib import Path
from provenance import build_provenance, verify_provenance, write_bundle

ROOT = Path(__file__).resolve().parent
source = json.loads((ROOT / "fixtures/source_identity.json").read_text(encoding="utf-8"))
raw = (ROOT / "fixtures/source_record.json").read_bytes()
projection = json.loads((ROOT / "fixtures/canonical_projection.json").read_text(encoding="utf-8"))
mappings = [
    {"mapping_id": "F-PUBLISHER", "source_id": source["id"], "source_pointer": "/publisher", "canonical_pointer": "/publisher"},
    {"mapping_id": "F-ACTIVE", "source_id": source["id"], "source_pointer": "/record/active", "canonical_pointer": "/active"},
    {"mapping_id": "F-COUNT", "source_id": source["id"], "source_pointer": "/record/count", "canonical_pointer": "/count"},
    {"mapping_id": "F-NAME", "source_id": source["id"], "source_pointer": "/record/name", "canonical_pointer": "/name"},
    {"mapping_id": "F-NOTE", "source_id": source["id"], "source_pointer": "/record/note", "canonical_pointer": "/note"},
    {"mapping_id": "F-ALT-NAME", "source_id": source["id"], "source_pointer": "/record/alternate_name", "canonical_pointer": "/alternate_name", "source_missing_state": "unknown", "target_state": "unknown"},
]
manifest, snapshots = build_provenance([source], {source["id"]: raw}, mappings)
out = ROOT / "output"
write_bundle(manifest, snapshots, out)
verified = verify_provenance(manifest, out, {source["id"]: raw}, projection)
report = {
    "phase": "Phase_2", "status": "PASS", "format": manifest["format"], "version": manifest["version"],
    "verification": verified,
    "fixture_scope": "one synthetic structured JSON record; five present fields plus one explicitly unknown field",
    "limitations": [
        "synthetic fixture only",
        "no external publisher source was captured",
        "field links verify declared paths and values, not semantic interpretation",
        "no compression or visual encoding measured"
    ],
    "connection_to_visual_carrier_objective": "provides source-traceable canonical fields that could later be bound to mathematical visual symbols; this phase implements provenance only, not visual encoding or decoding"
}
(out / "phase2_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2, ensure_ascii=False))
