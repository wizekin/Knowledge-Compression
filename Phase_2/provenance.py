"""Main Phase 2 source identity, snapshot and field-level provenance.

Standard-library only. Hashes identify declared bytes/values; they do not prove
publisher authenticity, source truth, or completeness.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

FORMAT = "KC-SOURCE-PROVENANCE"
VERSION = "1.0.0"
DIGEST = "sha256"
ALLOWED_COMPLETENESS = {"complete_document", "partial_excerpt_bundle", "structured_record", "unknown"}
ALLOWED_STATES = {"present", "explicit_empty", "unknown", "unresolved", "unsupported"}


class ProvenanceError(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(f"{code}: {message}")


def canonical_json_bytes(value: Any) -> bytes:
    def check(v: Any, path: str = "$") -> None:
        if isinstance(v, float):
            raise ProvenanceError("FLOAT_NOT_CANONICAL", path)
        if isinstance(v, dict):
            for k, child in v.items():
                if not isinstance(k, str):
                    raise ProvenanceError("NONSTRING_KEY", path)
                check(child, path + "." + k)
        elif isinstance(v, list):
            for i, child in enumerate(v):
                check(child, f"{path}[{i}]")
    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _need(condition: bool, code: str, message: str) -> None:
    if not condition:
        raise ProvenanceError(code, message)


def pointer_get(document: Any, pointer: str) -> Any:
    if pointer == "":
        return document
    _need(isinstance(pointer, str) and pointer.startswith("/"), "INVALID_JSON_POINTER", repr(pointer))
    current = document
    for raw in pointer[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        try:
            if isinstance(current, dict):
                current = current[token]
            elif isinstance(current, list) and re.fullmatch(r"[0-9]+", token, flags=re.ASCII) and (token == "0" or not token.startswith("0")):
                current = current[int(token)]
            else:
                raise KeyError(token)
        except (KeyError, IndexError, TypeError) as exc:
            raise ProvenanceError("SOURCE_FIELD_NOT_FOUND", pointer) from exc
    return current


def _stateful(value: Any) -> dict:
    if value is None:
        return {"state": "present", "value": {"type": "null"}}
    if isinstance(value, bool):
        return {"state": "present", "value": {"type": "boolean", "value": value}}
    if isinstance(value, int):
        return {"state": "present", "value": {"type": "integer", "value": value}}
    if isinstance(value, str):
        return {"state": "present", "value": {"type": "string", "value": value}}
    if isinstance(value, list):
        return {"state": "present", "value": {"type": "array", "items": [_stateful(x)["value"] for x in value]}}
    if isinstance(value, dict):
        return {"state": "present", "value": {"type": "object", "entries": [{"key": k, "value": _stateful(value[k])["value"]} for k in sorted(value)]}}
    raise ProvenanceError("UNSUPPORTED_SOURCE_VALUE", type(value).__name__)


def _json_no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProvenanceError("JSON_DUPLICATE_KEY", key)
        result[key] = value
    return result


def _identity_digest(identity: dict, content: bytes) -> str:
    return sha256(canonical_json_bytes(identity) + b"\x00" + content)


def _manifest_digest(manifest: dict) -> str:
    unsigned = dict(manifest)
    unsigned.pop("manifest_sha256", None)
    return sha256(canonical_json_bytes(unsigned))


def _exact_equal(left: Any, right: Any) -> bool:
    """JSON structural equality without Python's bool/int equivalence."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_exact_equal(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(_exact_equal(a, b) for a, b in zip(left, right))
    return left == right


def build_provenance(source_records: list[dict], source_documents: dict[str, bytes], field_mappings: list[dict]) -> tuple[dict, dict[str, bytes]]:
    """Build snapshots and explicit source-field-to-capsule mappings."""
    _need(isinstance(source_records, list), "INVALID_SOURCES", "source_records must be an array")
    _need(isinstance(source_documents, dict), "INVALID_DOCUMENTS", "source_documents must be a mapping")
    _need(isinstance(field_mappings, list), "INVALID_MAPPINGS", "field_mappings must be an array")
    source_by_id = {}
    snapshots: dict[str, bytes] = {}
    snapshot_rows = []
    for source in source_records:
        _need(isinstance(source, dict), "INVALID_SOURCE_RECORD", repr(source))
        sid = source.get("id")
        _need(isinstance(sid, str) and sid and sid not in source_by_id, "DUPLICATE_OR_INVALID_SOURCE", repr(sid))
        source_by_id[sid] = source
        _need(sid in source_documents, "SOURCE_BYTES_MISSING", sid)
        raw = source_documents[sid]
        _need(isinstance(raw, bytes), "SOURCE_BYTES_NOT_BYTES", sid)
        completeness = source.get("capture_completeness", "unknown")
        _need(isinstance(completeness, str) and completeness in ALLOWED_COMPLETENESS, "INVALID_CAPTURE_COMPLETENESS", sid)
        identity = {
            "source_id": sid,
            "work": source.get("work", {"state": "unknown"}),
            "edition": source.get("edition", {"state": "unknown"}),
            "version": source.get("version", {"state": "unknown"}),
            "manifestation": source.get("manifestation", {"state": "unknown"}),
            "capture_completeness": completeness,
            "capture_scope": source.get("capture_scope", "unspecified"),
        }
        content_hash = sha256(raw)
        identity_hash = _identity_digest(identity, raw)
        snapshot_id = "SNAP-" + identity_hash
        path = f"snapshots/{snapshot_id}.bin"
        snapshots[path] = raw
        snapshot_rows.append({
            "snapshot_id": snapshot_id, "source_id": sid, "path": path,
            "content_size_bytes": len(raw), "content_sha256": content_hash,
            "content_hash_scope": "exact bytes stored at path",
            "identity_sha256": identity_hash,
            "identity_hash_scope": "canonical identity JSON UTF-8 bytes + NUL + exact snapshot bytes",
            "identity": identity, "capture_completeness": completeness,
            "publisher_document_bytes_included": completeness == "complete_document",
        })
    _need(set(source_documents) == set(source_by_id), "UNDECLARED_SOURCE_BYTES", "source document keys must match source IDs exactly")

    mapping_ids, field_rows = [], []
    for i, mapping in enumerate(field_mappings):
        _need(isinstance(mapping, dict), "INVALID_MAPPING", str(i))
        mid = mapping.get("mapping_id")
        _need(isinstance(mid, str) and mid, "INVALID_MAPPING_ID", str(i))
        mapping_ids.append(mid)
        sid = mapping.get("source_id")
        _need(isinstance(sid, str) and sid in source_by_id, "UNKNOWN_MAPPING_SOURCE", mid)
        snapshot = next(row for row in snapshot_rows if row["source_id"] == sid)
        try:
            source_obj = json.loads(snapshots[snapshot["path"]].decode("utf-8"), object_pairs_hook=_json_no_duplicate_keys)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProvenanceError("FIELD_SOURCE_NOT_JSON", mid) from exc
        source_pointer = mapping.get("source_pointer")
        canonical_pointer = mapping.get("canonical_pointer")
        _need(isinstance(canonical_pointer, str) and (canonical_pointer == "" or canonical_pointer.startswith("/")), "INVALID_CANONICAL_POINTER", mid)
        try:
            source_value = pointer_get(source_obj, source_pointer)
            present = True
        except ProvenanceError as exc:
            if exc.code != "SOURCE_FIELD_NOT_FOUND":
                raise
            source_value, present = None, False
        target_state = mapping.get("target_state", "present")
        _need(isinstance(target_state, str) and target_state in ALLOWED_STATES, "INVALID_TARGET_STATE", mid)
        if present:
            _need(target_state == "present", "PRESENT_SOURCE_NONPRESENT_TARGET", mid)
            expected = _stateful(source_value)
            source_locator = {"kind": "json_pointer", "pointer": source_pointer, "resolution": "present",
                              "value_sha256": sha256(canonical_json_bytes(source_value)),
                              "value_hash_scope": "canonical JSON UTF-8 bytes of selected source field"}
        else:
            missing_state = mapping.get("source_missing_state")
            _need(missing_state in {"unknown", "unresolved", "unsupported", "explicit_empty"}, "MISSING_SOURCE_STATE_REQUIRED", mid)
            _need(target_state == missing_state, "MISSING_SOURCE_TARGET_STATE_MISMATCH", mid)
            expected = {"state": missing_state}
            source_locator = {"kind": "json_pointer", "pointer": source_pointer, "resolution": "missing",
                              "missing_state": missing_state}
        field_rows.append({
            "mapping_id": mid, "source_id": sid, "snapshot_id": snapshot["snapshot_id"],
            "source_locator": source_locator,
            "canonical_target": {"pointer": canonical_pointer, "state": target_state, "expected_stateful_value": expected},
            "link_status": "declared_mapping_not_semantic_validation",
        })
    _need(len(mapping_ids) == len(set(mapping_ids)), "DUPLICATE_MAPPING_ID", "mapping IDs must be unique")
    source_keys = [(r["source_id"], r["source_locator"]["pointer"]) for r in field_rows]
    target_keys = [(r["source_id"], r["canonical_target"]["pointer"]) for r in field_rows]
    _need(len(source_keys) == len(set(source_keys)), "DUPLICATE_SOURCE_FIELD_MAPPING", "each source field may be mapped once per source")
    _need(len(target_keys) == len(set(target_keys)), "DUPLICATE_CANONICAL_TARGET", "each canonical target may be mapped once per source")
    manifest = {
        "format": FORMAT, "version": VERSION, "digest_algorithm": DIGEST,
        "identity_policy": "work_edition_version_manifestation_are_separate_declared_dimensions",
        "snapshot_policy": "hash_only_exact_captured_bytes; never infer complete-document capture",
        "snapshots": snapshot_rows, "field_provenance": field_rows,
        "uncomputed_hashes": [{"scope": "complete_publisher_document", "reason": "not captured unless explicitly supplied as complete_document bytes"}],
        "declared_snapshot_count": len(snapshot_rows),
        "declared_field_mapping_count": len(field_rows),
    }
    manifest["manifest_sha256"] = _manifest_digest(manifest)
    return manifest, snapshots


def verify_provenance(manifest: dict, snapshot_root: Path, source_documents_expected: dict[str, bytes] | None = None,
                      canonical_projection: dict | None = None) -> dict:
    _need(isinstance(manifest, dict), "INVALID_MANIFEST", "manifest must be an object")
    _need(manifest.get("format") == FORMAT and manifest.get("version") == VERSION, "UNSUPPORTED_PROVENANCE_VERSION", "format/version mismatch")
    _need(manifest.get("digest_algorithm") == DIGEST, "UNSUPPORTED_DIGEST", "only sha256 is supported")
    _need(isinstance(manifest.get("manifest_sha256"), str) and manifest.get("manifest_sha256") == _manifest_digest(manifest),
          "MANIFEST_INTEGRITY_MISMATCH", "manifest contents do not match their declared digest")
    snapshot_rows = manifest.get("snapshots")
    _need(isinstance(snapshot_rows, list), "INVALID_SNAPSHOTS", "snapshots must be an array")
    _need(manifest.get("declared_snapshot_count") == len(snapshot_rows), "SNAPSHOT_COUNT_MISMATCH", "declared snapshot count differs")
    _need(all(isinstance(row, dict) for row in snapshot_rows), "INVALID_SNAPSHOT_ROW", "snapshot rows must be objects")
    for row in snapshot_rows:
        _need(isinstance(row.get("snapshot_id"), str) and row.get("snapshot_id"), "INVALID_SNAPSHOT_ID", "snapshot ID must be a non-empty string")
    by_id = {row.get("snapshot_id"): row for row in snapshot_rows}
    _need(len(by_id) == len(snapshot_rows), "DUPLICATE_SNAPSHOT_ID", "snapshot IDs must be unique")
    loaded = {}
    for sid, row in by_id.items():
        _need(isinstance(row.get("path"), str) and bool(row.get("path")), "INVALID_SNAPSHOT_PATH", sid)
        rel = PurePosixPath(row["path"])
        _need(not rel.is_absolute() and ".." not in rel.parts, "UNSAFE_SNAPSHOT_PATH", str(rel))
        root = snapshot_root.resolve()
        path = (root / Path(*rel.parts)).resolve()
        _need(path.is_relative_to(root), "UNSAFE_SNAPSHOT_PATH", str(rel))
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise ProvenanceError("SNAPSHOT_MISSING", sid) from exc
        _need(len(data) == row.get("content_size_bytes") and sha256(data) == row.get("content_sha256"), "SNAPSHOT_CONTENT_MISMATCH", sid)
        identity = row.get("identity")
        _need(isinstance(identity, dict), "INVALID_SNAPSHOT_IDENTITY", sid)
        _need(identity.get("source_id") == row.get("source_id"), "SNAPSHOT_IDENTITY_SOURCE_MISMATCH", sid)
        _need(_identity_digest(identity, data) == row.get("identity_sha256"), "SNAPSHOT_IDENTITY_MISMATCH", sid)
        _need(sid == "SNAP-" + row["identity_sha256"], "SNAPSHOT_ID_MISMATCH", sid)
        _need(row.get("capture_completeness") == identity.get("capture_completeness"), "CAPTURE_SCOPE_MISMATCH", sid)
        _need(row.get("publisher_document_bytes_included") is (row.get("capture_completeness") == "complete_document"), "COMPLETENESS_FLAG_MISMATCH", sid)
        loaded[sid] = data
    verified_fields = 0
    field_rows = manifest.get("field_provenance", [])
    _need(isinstance(field_rows, list), "INVALID_FIELD_PROVENANCE", "field_provenance must be an array")
    _need(manifest.get("declared_field_mapping_count") == len(field_rows), "FIELD_MAPPING_COUNT_MISMATCH", "declared field mapping count differs")
    _need(all(isinstance(row, dict) for row in field_rows), "INVALID_FIELD_ROW", "field provenance rows must be objects")
    mapping_ids = [r.get("mapping_id") for r in field_rows]
    _need(all(isinstance(mid, str) and mid for mid in mapping_ids), "INVALID_MAPPING_ID", "mapping IDs must be non-empty strings")
    _need(len(mapping_ids) == len(set(mapping_ids)), "DUPLICATE_MAPPING_ID", "mapping IDs must be unique")
    source_keys = [(r.get("source_id"), r.get("source_locator", {}).get("pointer")) for r in field_rows]
    target_keys = [(r.get("source_id"), r.get("canonical_target", {}).get("pointer")) for r in field_rows]
    _need(len(source_keys) == len(set(source_keys)), "DUPLICATE_SOURCE_FIELD_MAPPING", "source field mapped more than once")
    _need(len(target_keys) == len(set(target_keys)), "DUPLICATE_CANONICAL_TARGET", "canonical target mapped more than once")
    for row in field_rows:
        sid = row.get("snapshot_id")
        _need(sid in loaded, "FIELD_SNAPSHOT_MISSING", row.get("mapping_id", "?"))
        snapshot_row = by_id[sid]
        _need(row.get("source_id") == snapshot_row.get("source_id"), "FIELD_SOURCE_SNAPSHOT_MISMATCH", row.get("mapping_id", "?"))
        data = loaded[sid]
        if source_documents_expected is not None:
            _need(source_documents_expected.get(row.get("source_id")) == data, "SOURCE_BYTES_DIFFER", sid)
        try:
            source_obj = json.loads(data.decode("utf-8"), object_pairs_hook=_json_no_duplicate_keys)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProvenanceError("FIELD_SOURCE_NOT_JSON", row.get("mapping_id", "?")) from exc
        loc, target = row.get("source_locator", {}), row.get("canonical_target", {})
        if loc.get("resolution") == "present":
            value = pointer_get(source_obj, loc.get("pointer"))
            _need(sha256(canonical_json_bytes(value)) == loc.get("value_sha256"), "FIELD_VALUE_HASH_MISMATCH", row.get("mapping_id", "?"))
            expected = _stateful(value)
            _need(target.get("state") == "present" and target.get("expected_stateful_value") == expected, "FIELD_EXPECTED_VALUE_MISMATCH", row.get("mapping_id", "?"))
        elif loc.get("resolution") == "missing":
            try:
                pointer_get(source_obj, loc.get("pointer"))
            except ProvenanceError as exc:
                if exc.code != "SOURCE_FIELD_NOT_FOUND":
                    raise
            else:
                raise ProvenanceError("MISSING_FIELD_NOW_PRESENT", row.get("mapping_id", "?"))
            state = loc.get("missing_state")
            _need(state in {"unknown", "unresolved", "unsupported", "explicit_empty"} and target.get("state") == state, "FIELD_MISSING_STATE_MISMATCH", row.get("mapping_id", "?"))
            expected = {"state": state}
            _need(_exact_equal(target.get("expected_stateful_value"), expected), "FIELD_EXPECTED_VALUE_MISMATCH", row.get("mapping_id", "?"))
        else:
            raise ProvenanceError("INVALID_FIELD_RESOLUTION", row.get("mapping_id", "?"))
        if canonical_projection is not None:
            actual = pointer_get(canonical_projection, target.get("pointer"))
            _need(_exact_equal(actual, expected), "CANONICAL_FIELD_MISMATCH", row.get("mapping_id", "?"))
        verified_fields += 1
    return {"valid": True, "classification": "BYTE_AND_DECLARED_FIELD_PROVENANCE_VERIFIED",
            "snapshots_verified": len(loaded), "field_links_verified": verified_fields,
            "complete_document_snapshots": sum(r.get("capture_completeness") == "complete_document" for r in snapshot_rows),
            "partial_or_other_snapshots": sum(r.get("capture_completeness") != "complete_document" for r in snapshot_rows)}


def write_bundle(manifest: dict, snapshots: dict[str, bytes], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for rel, data in snapshots.items():
        path = output_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (output_dir / "provenance_manifest.json").write_bytes(canonical_json_bytes(manifest) + b"\n")
