"""Build a deterministic canonical LS-1.6 benchmark from normalized JSONL sources."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from benchmark_core import canonicalize, audit_duplicates, sha256_file, FORMAT, VERSION


def build(inputs: list[Path], output: Path, manifest_path: Path,
          registry_path: Path | None = None,
          provenance_paths: list[Path] | None = None) -> dict:
    rows, sources = [], []
    for path in inputs:
        parsed = []
        with path.open("r", encoding="utf-8") as stream:
            for line_no, line in enumerate(stream, 1):
                if line.strip():
                    try:
                        parsed.append(json.loads(line))
                    except json.JSONDecodeError as exc:
                        raise ValueError(f"{path}:{line_no}: invalid JSONL") from exc
        canonical = canonicalize(parsed)
        rows.extend(canonical)
        sources.append({"path": path.name, "sha256": sha256_file(path),
                        "bytes": path.stat().st_size, "rows": len(canonical),
                        "source_names": sorted({r["source"] for r in canonical}),
                        "splits": {s: sum(r["split"] == s for r in canonical)
                                   for s in ("train", "development", "validation", "test")}})
    rows = canonicalize(rows)
    audit = audit_duplicates(rows)
    registry = None
    if registry_path is not None:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        source_names = {r["source"] for r in rows}
        registered = set(registry.get("sources", {}))
        if not source_names.issubset(registered):
            raise ValueError(f"Unregistered benchmark sources: {sorted(source_names - registered)}")
    raw_provenance = []
    for provenance_path in (provenance_paths or []):
        record = json.loads(provenance_path.read_text(encoding="utf-8"))
        if not record.get("source"):
            raise ValueError(f"{provenance_path}: source name missing from provenance")
        raw_provenance.append({"file": provenance_path.name,
                               "sha256": sha256_file(provenance_path),
                               "record": record})
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Instance IDs must be globally unique across source files")
    # Stable serialization is the frozen artifact; order is deterministic by source and id.
    rows.sort(key=lambda r: (r["source"], r["split"], r["id"]))
    payload = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True,
                                 separators=(",", ":")) + "\n" for r in rows)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(payload, encoding="utf-8", newline="\n")
    manifest = {"format": FORMAT, "version": VERSION, "status": "built_not_yet_frozen",
                "canonical_jsonl": output.name,
                "canonical_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
                "instances": len(rows), "sources": sources, "duplicate_audit": audit,
                "source_registry_sha256": sha256_file(registry_path) if registry_path else None,
                "source_registry_version": registry.get("version") if registry else None,
                "raw_source_provenance": raw_provenance,
                "split_policy": "Preserve source-provided split labels. Test rows are not sampled or shuffled by this builder.",
                "label_provenance": "Inherited from source dataset annotations; no project human annotation or adjudication."}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                             encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, action="append", required=True,
                        help="Normalized source JSONL; repeat for each independent source.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--source-registry", type=Path, required=True)
    parser.add_argument("--source-provenance", type=Path, action="append", required=True,
                        help="Provenance JSON emitted by a source importer; repeat per source.")
    args = parser.parse_args()
    print(json.dumps(build(args.input, args.output, args.manifest,
                           args.source_registry, args.source_provenance), indent=2))


if __name__ == "__main__":
    main()
