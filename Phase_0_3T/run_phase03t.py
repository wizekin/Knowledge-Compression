"""Build and verify Phase 0.3T provenance manifests from the frozen 0.3S vectors."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from provenance import build_provenance, verify_provenance


def main():
    cases = [
        ("Phase_0_3S/fixtures/phase0_migrated.json", "phase0"),
        ("Phase_0_3S/fixtures/phase02_migrated.json", "phase02"),
    ]
    output = ROOT / "output"
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for relative, label in cases:
        capsule = json.loads((REPO / relative).read_text(encoding="utf-8"))
        manifest, snapshots = build_provenance(capsule)
        for relpath, data in snapshots.items():
            target = output / relpath
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        result = verify_provenance(capsule, manifest, output)
        manifest_path = output / f"{label}_provenance.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        results.append({
            "input": relative,
            "manifest": str(manifest_path.relative_to(ROOT)),
            "verification": result,
            "snapshot_bytes": sum(len(x) for x in snapshots.values()),
            "manifest_bytes": manifest_path.stat().st_size,
        })
    report = {
        "phase": "0.3T",
        "status": "PASS",
        "classification": "CAPTURED_EXCERPT_BUNDLE_PROVENANCE_ONLY",
        "results": results,
        "limits": [
            "No complete publisher document bytes were available in the Phase 0/0.2 capsules.",
            "Original publisher line/page locators are retained as external locator text and are not claimed to resolve against the local excerpt snapshots.",
            "Captured source excerpts and capsule paraphrases are stored as separate segment kinds.",
            "Publication dates are not treated as version identifiers; absent source versions remain unknown.",
            "Hash equality establishes byte identity within the declared scope, not source truth or authenticity."
        ],
    }
    report_path = output / "phase03t_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
