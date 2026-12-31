"""Phase 0.3T source snapshot and locator provenance.

Hashes are always scoped to exact bytes. This module does not claim that a
stored excerpt bundle is a full publisher document snapshot.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from typing import Any

FORMAT = "KC-SOURCE-PROVENANCE"
VERSION = "0.3T.1"
RECORD_COLLECTIONS = ("sources", "entities", "predicates", "claims", "evidence", "excerpts", "contexts")


class ProvenanceError(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(f"{code}: {message}")


def canonical_json_bytes(value: Any) -> bytes:
    def reject_float(item: Any, path: str = "$") -> None:
        if isinstance(item, float):
            raise ProvenanceError("FLOAT_NOT_CANONICAL", f"binary float at {path}")
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str):
                    raise ProvenanceError("NONSTRING_KEY", path)
                reject_float(child, path + "." + key)
        elif isinstance(item, list):
            for index, child in enumerate(item):
                reject_float(child, f"{path}[{index}]")
    reject_float(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _record_id(record: dict) -> str:
    value = record.get("id")
    if not isinstance(value, str) or not value:
        raise ProvenanceError("INVALID_RECORD_ID", repr(value))
    return value


def _snapshot_payload(source: dict, excerpts: list[dict]) -> tuple[bytes, list[dict], dict]:
    segments: list[tuple[str, str, str, str | None]] = []
    captured = source.get("captured_excerpt")
    if isinstance(captured, str):
        segments.append(("captured_source_excerpt", "CAPTURED-" + source["id"], captured, None))
    for excerpt in excerpts:
        text = excerpt.get("text")
        if not isinstance(text, str):
            raise ProvenanceError("INVALID_EXCERPT_TEXT", _record_id(excerpt))
        segments.append(("capsule_excerpt_text", _record_id(excerpt), text, excerpt.get("locator")))

    content = bytearray()
    locators = []
    for kind, item_id, text, publisher_locator in segments:
        if content:
            content.extend(b"\n")
        start = len(content)
        encoded = text.encode("utf-8")
        content.extend(encoded)
        end = len(content)
        locators.append({
            "locator_id": f"LOC-{source['id']}-{item_id}",
            "source_id": source["id"],
            "item_id": item_id,
            "kind": kind,
            "snapshot_id": None,
            "locator_type": "utf8_byte_range",
            "start_byte": start,
            "end_byte_exclusive": end,
            "text_sha256": sha256(encoded),
            "publisher_locator": publisher_locator,
            "publisher_locator_status": (
                "not_resolved_against_local_snapshot" if publisher_locator else "not_supplied"
            ),
        })

    source_identity = {k: v for k, v in source.items()
                       if k not in ("captured_excerpt", "record_type")}
    publication_date = source.get("publication_date")
    identity = {
        "source_id": source["id"],
        "work": {
            "work_id": "WORK-" + source["id"],
            "title": source.get("title"),
            "identity_basis": "one source record; cross-publisher work equivalence is not inferred",
        },
        "edition": {
            "publication_date": publication_date,
            "state": "declared" if publication_date is not None else "unknown",
        },
        "version": {
            "value": source.get("version"),
            "state": "declared" if source.get("version") is not None else "unknown",
        },
        "manifestation": {
            "url": source.get("url"),
            "state": "declared_url_only" if source.get("url") else "unknown",
        },
        "source_record_identity_fields": source_identity,
        "capture_scope": source.get("capture_scope", "unspecified"),
        "capture_completeness": "partial_excerpt_bundle",
        "publisher_document_bytes_included": False,
    }
    return bytes(content), locators, identity


def build_provenance(capsule: dict) -> tuple[dict, dict[str, bytes]]:
    records = capsule.get("records")
    if not isinstance(records, dict):
        raise ProvenanceError("MISSING_RECORDS", "canonical capsule has no records object")
    sources = records.get("sources", [])
    excerpts = records.get("excerpts", [])
    evidence = records.get("evidence", [])
    if not isinstance(sources, list) or not isinstance(excerpts, list) or not isinstance(evidence, list):
        raise ProvenanceError("INVALID_COLLECTION", "sources, excerpts and evidence must be arrays")

    snapshots: dict[str, bytes] = {}
    snapshot_entries = []
    locators = []
    excerpt_to_locator = {}

    for source in sources:
        source_id = _record_id(source)
        source_excerpts = sorted(
            [e for e in excerpts if e.get("source_id") == source_id],
            key=lambda e: _record_id(e),
        )
        content, source_locators, identity = _snapshot_payload(source, source_excerpts)
        content_digest = sha256(content)
        identity_digest = sha256(canonical_json_bytes(identity) + b"\x00" + content)
        snapshot_id = "SNAP-" + identity_digest
        path = f"snapshots/{snapshot_id}.txt"
        snapshots[path] = content
        for locator in source_locators:
            locator["snapshot_id"] = snapshot_id
            locators.append(locator)
            if locator["kind"] == "capsule_excerpt_text":
                excerpt_to_locator[locator["item_id"]] = locator
        snapshot_entries.append({
            "snapshot_id": snapshot_id,
            "source_id": source_id,
            "path": path,
            "content_sha256": content_digest,
            "content_size_bytes": len(content),
            "content_hash_scope": "exact UTF-8 bytes in the referenced .txt file",
            "identity_sha256": identity_digest,
            "identity_hash_scope": "canonical identity JSON bytes + NUL byte + exact snapshot content bytes",
            "identity": identity,
        })

    evidence_spans = []
    for item in evidence:
        evidence_id = _record_id(item)
        source_id = item.get("source_id")
        excerpt_id = item.get("excerpt_ref")
        locator = excerpt_to_locator.get(excerpt_id)
        if locator is None or locator["source_id"] != source_id:
            raise ProvenanceError("EVIDENCE_LOCATOR_MISMATCH", evidence_id)
        evidence_spans.append({
            "evidence_id": evidence_id,
            "source_id": source_id,
            "excerpt_id": excerpt_id,
            "snapshot_id": locator["snapshot_id"],
            "start_byte": locator["start_byte"],
            "end_byte_exclusive": locator["end_byte_exclusive"],
            "text_sha256": locator["text_sha256"],
            "span_hash_scope": "exact UTF-8 bytes selected by the byte range in the snapshot",
        })

    record_hashes = []
    for collection in RECORD_COLLECTIONS:
        for record in records.get(collection, []):
            encoded = canonical_json_bytes(record)
            record_hashes.append({
                "collection": collection,
                "record_id": _record_id(record),
                "sha256": sha256(encoded),
                "hash_scope": "canonical JSON UTF-8 bytes of this one canonical record",
            })

    manifest = {
        "format": FORMAT,
        "version": VERSION,
        "capsule": {
            "schema_version": capsule.get("schema_version"),
            "canonical_capsule_sha256": sha256(canonical_json_bytes(capsule)),
            "canonical_capsule_hash_scope": "canonical JSON UTF-8 bytes of the complete capsule object",
        },
        "snapshot_policy": {
            "description": "Stores only source-record captured_excerpt text and the capsule's associated excerpt text.",
            "not_a_full_document_archive": True,
            "publisher_document_bytes_included": False,
            "paraphrases_are_labelled_separately_from_captured_source_excerpt": True,
            "missing_source_version_remains_unknown": True,
        },
        "snapshots": snapshot_entries,
        "locators": locators,
        "evidence_spans": evidence_spans,
        "canonical_record_hashes": record_hashes,
        "uncomputed_hashes": [
            {"scope": "complete_publisher_document_bytes", "reason": "publisher document bytes are not present in the source capsule"},
        ],
    }
    return manifest, snapshots


def verify_provenance(capsule: dict, manifest: dict, snapshot_root: Path) -> dict:
    if manifest.get("format") != FORMAT or manifest.get("version") != VERSION:
        raise ProvenanceError("UNSUPPORTED_PROVENANCE_VERSION", "format/version mismatch")
    expected_capsule_hash = sha256(canonical_json_bytes(capsule))
    if manifest.get("capsule", {}).get("canonical_capsule_sha256") != expected_capsule_hash:
        raise ProvenanceError("CAPSULE_HASH_MISMATCH", "canonical capsule bytes changed")

    snapshot_by_id = {s["snapshot_id"]: s for s in manifest.get("snapshots", [])}
    if len(snapshot_by_id) != len(manifest.get("snapshots", [])):
        raise ProvenanceError("DUPLICATE_SNAPSHOT_ID", "snapshot IDs must be unique")
    loaded: dict[str, bytes] = {}
    for snapshot_id, entry in snapshot_by_id.items():
        relative_path = Path(entry.get("path", ""))
        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ProvenanceError("UNSAFE_SNAPSHOT_PATH", str(relative_path))
        root_resolved = snapshot_root.resolve()
        path = (root_resolved / relative_path).resolve()
        if not path.is_relative_to(root_resolved):
            raise ProvenanceError("UNSAFE_SNAPSHOT_PATH", str(relative_path))
        try:
            data = path.read_bytes()
        except OSError as exc:
            raise ProvenanceError("SNAPSHOT_MISSING", str(path)) from exc
        if len(data) != entry["content_size_bytes"] or sha256(data) != entry["content_sha256"]:
            raise ProvenanceError("SNAPSHOT_HASH_MISMATCH", snapshot_id)
        identity_digest = sha256(canonical_json_bytes(entry["identity"]) + b"\x00" + data)
        if identity_digest != entry["identity_sha256"] or snapshot_id != "SNAP-" + identity_digest:
            raise ProvenanceError("SNAPSHOT_IDENTITY_MISMATCH", snapshot_id)
        loaded[snapshot_id] = data

    capsule_sources = {_record_id(x): x for x in capsule.get("records", {}).get("sources", [])}
    capsule_excerpts = {_record_id(x): x for x in capsule.get("records", {}).get("excerpts", [])}
    capsule_evidence = {_record_id(x): x for x in capsule.get("records", {}).get("evidence", [])}
    locator_by_item = {}
    locator_ids = set()
    for locator in manifest.get("locators", []):
        locator_id = locator.get("locator_id")
        if not isinstance(locator_id, str) or not locator_id or locator_id in locator_ids:
            raise ProvenanceError("DUPLICATE_OR_INVALID_LOCATOR_ID", str(locator_id))
        locator_ids.add(locator_id)
        snapshot_id = locator.get("snapshot_id")
        if snapshot_id not in loaded:
            raise ProvenanceError("LOCATOR_SNAPSHOT_MISSING", str(snapshot_id))
        data = loaded[snapshot_id]
        start, end = locator.get("start_byte"), locator.get("end_byte_exclusive")
        if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end < start or end > len(data):
            raise ProvenanceError("INVALID_BYTE_RANGE", locator.get("locator_id", "?"))
        selected = data[start:end]
        if sha256(selected) != locator.get("text_sha256"):
            raise ProvenanceError("LOCATOR_TEXT_HASH_MISMATCH", locator.get("locator_id", "?"))
        try:
            selected_text = selected.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ProvenanceError("LOCATOR_NOT_UTF8_BOUNDARY", locator.get("locator_id", "?")) from exc
        if locator.get("kind") == "capsule_excerpt_text":
            excerpt = capsule_excerpts.get(locator.get("item_id"))
            if excerpt is None or excerpt.get("source_id") != locator.get("source_id") or excerpt.get("text") != selected_text:
                raise ProvenanceError("LOCATOR_CAPSULE_TEXT_MISMATCH", locator.get("locator_id", "?"))
            if excerpt.get("locator") != locator.get("publisher_locator"):
                raise ProvenanceError("PUBLISHER_LOCATOR_MISMATCH", locator.get("locator_id", "?"))
            item_id = locator.get("item_id")
            if item_id in locator_by_item:
                raise ProvenanceError("DUPLICATE_EXCERPT_LOCATOR", str(item_id))
            locator_by_item[item_id] = locator
        elif locator.get("kind") == "captured_source_excerpt":
            source = capsule_sources.get(locator.get("source_id"))
            if source is None or source.get("captured_excerpt") != selected_text:
                raise ProvenanceError("CAPTURED_SOURCE_TEXT_MISMATCH", locator.get("locator_id", "?"))
        else:
            raise ProvenanceError("UNKNOWN_LOCATOR_KIND", str(locator.get("kind")))

    if set(locator_by_item) != set(capsule_excerpts):
        raise ProvenanceError("EXCERPT_LOCATOR_COVERAGE_MISMATCH", "every capsule excerpt must have exactly one verified locator")

    evidence_span_rows = manifest.get("evidence_spans", [])
    evidence_span_ids = [row.get("evidence_id") for row in evidence_span_rows]
    if len(evidence_span_ids) != len(set(evidence_span_ids)) or set(evidence_span_ids) != set(capsule_evidence):
        raise ProvenanceError("EVIDENCE_SPAN_COVERAGE_MISMATCH", "every evidence record must have exactly one verified source span")

    for span in manifest.get("evidence_spans", []):
        locator = locator_by_item.get(span.get("excerpt_id"))
        evidence = capsule_evidence.get(span.get("evidence_id"))
        if locator is None or evidence is None:
            raise ProvenanceError("EVIDENCE_SPAN_LOCATOR_MISSING", span.get("evidence_id", "?"))
        if evidence.get("source_id") != span.get("source_id") or evidence.get("excerpt_ref") != span.get("excerpt_id"):
            raise ProvenanceError("EVIDENCE_RECORD_LINK_MISMATCH", span.get("evidence_id", "?"))
        for field in ("snapshot_id", "start_byte", "end_byte_exclusive", "text_sha256"):
            if span.get(field) != locator.get(field):
                raise ProvenanceError("EVIDENCE_SPAN_MISMATCH", span.get("evidence_id", "?"))

    actual_record_hashes = []
    for collection in RECORD_COLLECTIONS:
        for record in capsule.get("records", {}).get(collection, []):
            actual_record_hashes.append((collection, _record_id(record), sha256(canonical_json_bytes(record))))
    declared = {(x["collection"], x["record_id"]): x["sha256"]
                for x in manifest.get("canonical_record_hashes", [])}
    if len(declared) != len(manifest.get("canonical_record_hashes", [])):
        raise ProvenanceError("DUPLICATE_RECORD_HASH", "duplicate collection/record key")
    if len(declared) != len(actual_record_hashes):
        raise ProvenanceError("RECORD_HASH_INVENTORY_MISMATCH", "record hash count differs")
    for collection, record_id, digest in actual_record_hashes:
        if declared.get((collection, record_id)) != digest:
            raise ProvenanceError("CANONICAL_RECORD_HASH_MISMATCH", f"{collection}/{record_id}")

    return {
        "status": "PASS",
        "snapshots_verified": len(snapshot_by_id),
        "locators_verified": len(manifest.get("locators", [])),
        "evidence_spans_verified": len(manifest.get("evidence_spans", [])),
        "canonical_records_verified": len(actual_record_hashes),
        "full_publisher_document_hashes": 0,
    }
