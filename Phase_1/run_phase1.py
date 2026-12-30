"""Execute Main Phase 1 migration and field-contract conformance vectors."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from knowledge_capsule import canonical_bytes, migrate_03s_capsule, validate_capsule
from source_field_contract import validate_field_contract


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    migrations = []
    for label, relative in (
        ("phase0", "Phase_0_3S/fixtures/phase0_migrated.json"),
        ("phase02", "Phase_0_3S/fixtures/phase02_migrated.json"),
    ):
        old = read(relative)
        migrated = migrate_03s_capsule(old)
        validation = validate_capsule(migrated)
        migrations.append({
            "label": label,
            "status": "PASS",
            "schema_version": migrated["schema_version"],
            "counts": validation["counts"],
            "preserved_existing_records": all(
                migrated["records"][key] == rows for key, rows in old["records"].items()
            ),
            "canonical_sha256": digest(canonical_bytes(migrated)),
        })

    contract = validate_field_contract(
        read("Phase_1/fixtures/structured_source.json"),
        read("Phase_1/fixtures/canonical_projection.json"),
        read("Phase_1/fixtures/field_contract.json"),
    )
    if not contract["all_passed"]:
        raise RuntimeError("source-field fidelity contract failed")

    report = {
        "phase": "Phase_1",
        "status": "PASS",
        "classification": "ARCHITECTURE_AND_CANONICAL_MODEL_CONFORMANCE",
        "schema_version": "1.0.0",
        "migrations": migrations,
        "source_field_contract": contract,
        "scope": {
            "source_fixture": "synthetic machine-readable conformance fixture; not real-world evidence",
            "fidelity_claim": "only the seven declared fields in this fixture were compared",
            "structural_validation": "does not establish source truth or open-domain prose understanding",
            "compression": "not measured and not claimed",
            "visual_carrier": "PATTERN and VISUAL_BINDING are optional model records; no image encoding or decoding is implemented",
        },
    }
    output = HERE / "output" / "phase1_report.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
