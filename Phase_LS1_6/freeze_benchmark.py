"""Verify and mark a canonical LS-1.6 benchmark as frozen."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from benchmark_core import load_jsonl, canonicalize, audit_duplicates, sha256_file


def freeze(benchmark_path: Path, manifest_path: Path, registry_path: Path,
           output_path: Path) -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    actual_hash = sha256_file(benchmark_path)
    if manifest.get("canonical_sha256") != actual_hash:
        raise ValueError("Benchmark hash differs from build manifest")
    if manifest.get("status") != "built_not_yet_frozen":
        raise ValueError("Only a candidate benchmark can be frozen")
    registry_hash = sha256_file(registry_path)
    if manifest.get("source_registry_sha256") != registry_hash:
        raise ValueError("Source registry hash differs from build manifest")
    rows = canonicalize(load_jsonl(benchmark_path))
    audit = audit_duplicates(rows)
    source_names = {row["source"] for row in rows}
    registered = set(registry.get("sources", {}))
    if not source_names.issubset(registered):
        raise ValueError(f"Unregistered benchmark sources: {sorted(source_names - registered)}")
    provenance_records = [item.get("record", {}) for item in manifest.get("raw_source_provenance", [])]
    provenance_sources = {item.get("source") for item in provenance_records}
    if not source_names.issubset(provenance_sources):
        raise ValueError(f"Missing raw archive provenance for: {sorted(source_names - provenance_sources)}")
    for item in provenance_records:
        if item.get("source") in source_names:
            if item["source"] == "WiC-v1.0" and not item.get("archive_sha256"):
                raise ValueError("WiC raw archive SHA-256 missing")
            if item["source"] == "MCL-WiC-2021" and not (
                    item.get("data_archive_sha256") and item.get("gold_archive_sha256")):
                raise ValueError("MCL-WiC data/gold archive SHA-256 missing")
    if not any(row["split"] in ("train", "development", "validation") for row in rows):
        raise ValueError("A development set is required")
    if not any(row["split"] == "test" for row in rows):
        raise ValueError("A held-out test set is required")
    source_records = {name: registry["sources"][name] for name in sorted(source_names)}
    machine_flags = [bool(item.get("machine_labelled")) for item in source_records.values()]
    benchmark_class = ("machine_labelled_primary" if all(machine_flags)
                       else "human_annotated_external_reference" if not any(machine_flags)
                       else "mixed_label_provenance")
    frozen = {
        "format": "KC-LS16-FROZEN-MANIFEST",
        "benchmark_class": benchmark_class,
        "version": "1.0.0",
        "status": "frozen",
        "benchmark_filename": benchmark_path.name,
        "benchmark_sha256": actual_hash,
        "benchmark_bytes": benchmark_path.stat().st_size,
        "instance_count": len(rows),
        "source_registry_sha256": registry_hash,
        "source_registry_version": registry.get("version"),
        "sources": source_records,
        "normalized_source_files": manifest.get("sources", []),
        "raw_source_provenance": manifest.get("raw_source_provenance", []),
        "split_counts": {split: sum(row["split"] == split for row in rows)
                         for split in ("train", "development", "validation", "test")},
        "duplicate_audit": audit,
        "frozen_test_policy": "No test resampling, tuning, threshold selection, or label-dependent code changes after this manifest is created.",
        "label_provenance": "Inherited from registered source datasets; no project human annotation or adjudication."
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(frozen, indent=2, ensure_ascii=False,
                                      sort_keys=True) + "\n", encoding="utf-8")
    return frozen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--source-registry", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = freeze(args.benchmark, args.manifest, args.source_registry, args.output)
    print(json.dumps({"status": result["status"], "benchmark_sha256": result["benchmark_sha256"],
                      "instance_count": result["instance_count"],
                      "split_counts": result["split_counts"]}, indent=2))


if __name__ == "__main__":
    main()
