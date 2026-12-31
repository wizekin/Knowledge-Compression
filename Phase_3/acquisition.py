"""Bounded deterministic acquisition from explicitly declared surface rules.

This module extracts only literal, configured two-argument relationships from
one-statement-per-line UTF-8 text. It does not perform general NLP.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

FORMAT = "KC-TEXT-SOURCE-PROVENANCE"
VERSION = "1.0.0"
POLARITIES = {"positive", "negative", "both", "unspecified"}
MODALITIES = {"asserted", "possible", "probable", "necessary", "required", "planned", "intended", "conditional", "counterfactual", "unspecified"}


class AcquisitionError(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(f"{code}: {message}")


def _need(condition: bool, code: str, message: str) -> None:
    if not condition:
        raise AcquisitionError(code, message)


def canonical_json_bytes(value: Any) -> bytes:
    def check(node: Any, path: str = "$") -> None:
        if isinstance(node, float):
            raise AcquisitionError("FLOAT_NOT_CANONICAL", path)
        if isinstance(node, dict):
            for key, child in node.items():
                _need(isinstance(key, str), "NONSTRING_KEY", path)
                check(child, path + "." + key)
        elif isinstance(node, list):
            for i, child in enumerate(node):
                check(child, f"{path}[{i}]")
    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _typed_reference(entity_id: str) -> dict:
    return {"type": "reference", "target_namespace": "ENTITY", "target_id": entity_id}


def _validate_spec(spec: dict) -> tuple[dict[str, dict], dict[str, str], list[tuple[dict, re.Pattern]]]:
    _need(isinstance(spec, dict), "INVALID_SPEC", "spec must be an object")
    _need(spec.get("spec_version") == "1.0.0", "UNSUPPORTED_SPEC_VERSION", str(spec.get("spec_version")))
    source = spec.get("source")
    _need(isinstance(source, dict) and isinstance(source.get("id"), str) and source["id"], "INVALID_SOURCE", "source.id required")
    _need(isinstance(spec.get("context_id"), str) and spec["context_id"], "INVALID_CONTEXT", "context_id required")
    entity_rows = spec.get("entities")
    _need(isinstance(entity_rows, list) and entity_rows, "INVALID_ENTITIES", "entities must be a non-empty array")
    entities: dict[str, dict] = {}
    alias_to_entity: dict[str, str] = {}
    for row in entity_rows:
        _need(isinstance(row, dict), "INVALID_ENTITY", "entity entry must be an object")
        eid, label, kind = row.get("id"), row.get("label"), row.get("entity_type")
        _need(isinstance(eid, str) and eid and eid not in entities, "DUPLICATE_OR_INVALID_ENTITY_ID", str(eid))
        _need(isinstance(label, str) and label, "INVALID_ENTITY_LABEL", str(eid))
        _need(isinstance(kind, str) and kind, "INVALID_ENTITY_TYPE", str(eid))
        aliases = row.get("aliases", [label])
        _need(isinstance(aliases, list) and aliases, "INVALID_ENTITY_ALIASES", eid)
        clean = sorted(set(aliases))
        _need(all(isinstance(a, str) and a for a in clean), "INVALID_ENTITY_ALIAS", eid)
        entities[eid] = {"id": eid, "label": label, "entity_type": kind, "aliases": clean}
        for alias in clean:
            owner = alias_to_entity.get(alias)
            _need(owner is None or owner == eid, "ALIAS_COLLISION", f"{alias!r} maps to both {owner} and {eid}")
            alias_to_entity[alias] = eid

    rule_rows = spec.get("rules")
    _need(isinstance(rule_rows, list) and rule_rows, "INVALID_RULES", "rules must be a non-empty array")
    seen_rule_ids, predicates, compiled = set(), {}, []
    for row in rule_rows:
        _need(isinstance(row, dict), "INVALID_RULE", "rule entry must be an object")
        rid, pid = row.get("rule_id"), row.get("predicate_id")
        _need(isinstance(rid, str) and rid and rid not in seen_rule_ids, "DUPLICATE_OR_INVALID_RULE_ID", str(rid))
        seen_rule_ids.add(rid)
        roles = row.get("ordered_roles")
        subject_role, object_role = row.get("subject_role"), row.get("object_role")
        _need(isinstance(roles, list) and len(roles) == 2 and roles == [subject_role, object_role] and len(set(roles)) == 2,
              "INVALID_RULE_ROLE_ORDER", rid)
        _need(isinstance(pid, str) and pid, "INVALID_PREDICATE_ID", rid)
        label = row.get("predicate_label")
        _need(isinstance(label, str) and label, "INVALID_PREDICATE_LABEL", pid)
        polarity, modality = row.get("polarity"), row.get("modality")
        _need(polarity in POLARITIES, "INVALID_RULE_POLARITY", rid)
        _need(modality in MODALITIES, "INVALID_RULE_MODALITY", rid)
        subject_ids, object_ids = row.get("subject_entity_ids"), row.get("object_entity_ids")
        _need(isinstance(subject_ids, list) and subject_ids and all(x in entities for x in subject_ids), "UNKNOWN_SUBJECT_ENTITY", rid)
        _need(isinstance(object_ids, list) and object_ids and all(x in entities for x in object_ids), "UNKNOWN_OBJECT_ENTITY", rid)
        prefix, infix, suffix = row.get("prefix", ""), row.get("infix"), row.get("suffix", "")
        _need(all(isinstance(x, str) for x in (prefix, infix, suffix)) and infix, "INVALID_RULE_LITERALS", rid)
        def aliases(ids):
            return sorted({a for eid in ids for a in entities[eid]["aliases"]}, key=lambda a: (-len(a), a))
        s_aliases, o_aliases = aliases(subject_ids), aliases(object_ids)
        _need(s_aliases and o_aliases, "EMPTY_RULE_ALIASES", rid)
        pattern = re.compile(
            "^" + re.escape(prefix) +
            "(?P<subject>" + "|".join(re.escape(x) for x in s_aliases) + ")" +
            re.escape(infix) +
            "(?P<object>" + "|".join(re.escape(x) for x in o_aliases) + ")" +
            re.escape(suffix) + "$"
        )
        definition = {"id": pid, "record_type": "PREDICATE", "label": label, "ordered_roles": list(roles)}
        _need(pid not in predicates or predicates[pid] == definition, "PREDICATE_DEFINITION_CONFLICT", pid)
        predicates[pid] = definition
        compiled.append((row, pattern))
    return entities, alias_to_entity, compiled


def _line_rows(raw: bytes):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AcquisitionError("SOURCE_NOT_UTF8", str(exc)) from exc
    byte_offset = 0
    for line_number, raw_line in enumerate(text.splitlines(keepends=True), start=1):
        encoded = raw_line.encode("utf-8")
        separators = ("\r\n", "\n", "\r", "\u2028", "\u0085", "\u2029", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e")
        content = raw_line
        for separator in separators:
            if content.endswith(separator):
                content = content[:-len(separator)]
                break
        content_bytes = content.encode("utf-8")
        yield line_number, byte_offset, byte_offset + len(content_bytes), raw_line, content
        byte_offset += len(encoded)


def acquire(source_bytes: bytes, spec: dict) -> tuple[dict, dict, list[dict], dict]:
    _need(isinstance(source_bytes, bytes), "SOURCE_BYTES_REQUIRED", "source must be exact bytes")
    entities, alias_to_entity, rules = _validate_spec(spec)
    source = spec["source"]
    source_id, context_id = source["id"], spec["context_id"]
    capsule_entities = [
        {"id": eid, "record_type": "ENTITY", "label": row["label"], "entity_type": row["entity_type"],
         "surface_aliases": row["aliases"]}
        for eid, row in sorted(entities.items())
    ]
    claims, evidence, excerpts, residuals, locator_rows = [], [], [], [], []
    predicate_records = []
    predicate_seen = set()
    for rule, pattern in rules:
        pid = rule["predicate_id"]
        if pid not in predicate_seen:
            predicate_seen.add(pid)
            predicate_records.append({
                "id": pid, "record_type": "PREDICATE",
                "label": rule["predicate_label"], "ordered_roles": list(rule["ordered_roles"]),
                "role_types": {rule["ordered_roles"][0]: "ENTITY", rule["ordered_roles"][1]: "ENTITY"},
            })
    for line_number, byte_start, byte_end, raw_line, line_text in _line_rows(source_bytes):
        matches = []
        for rule, pattern in rules:
            match = pattern.fullmatch(line_text)
            if match:
                matches.append((rule, match))
        if len(matches) != 1:
            residuals.append({
                "line_number": line_number, "byte_start": byte_start,
                "byte_end": byte_start + len(raw_line.encode("utf-8")),
                "raw_text": raw_line, "classification": "unmatched" if not matches else "ambiguous",
                "candidate_rule_ids": sorted(rule["rule_id"] for rule, _ in matches),
            })
            continue
        rule, match = matches[0]
        subject_alias, object_alias = match.group("subject"), match.group("object")
        subject_id, object_id = alias_to_entity[subject_alias], alias_to_entity[object_alias]
        n = len(claims) + 1
        claim_id, evidence_id, excerpt_id = f"CLM-{n:05d}", f"EVD-{n:05d}", f"EXC-{n:05d}"
        excerpt_hash = sha256(line_text.encode("utf-8"))
        excerpts.append({
            "id": excerpt_id, "record_type": "EXCERPT", "source_id": source_id,
            "text": line_text, "sha256": excerpt_hash,
            "locator": {"kind": "utf8_byte_range", "byte_start": byte_start, "byte_end": byte_end, "line_number": line_number},
        })
        evidence.append({
            "id": evidence_id, "record_type": "EVIDENCE", "source_id": source_id,
            "excerpt_ref": excerpt_id, "stance": "mentions",
        })
        roles = rule["ordered_roles"]
        claims.append({
            "id": claim_id, "record_type": "CLAIM", "predicate_ref": rule["predicate_id"],
            "arguments": [
                {"role": roles[0], "ordinal": 0, "value": _typed_reference(subject_id)},
                {"role": roles[1], "ordinal": 1, "value": _typed_reference(object_id)},
            ],
            "context_ref": context_id, "evidence_refs": [evidence_id], "qualifiers": [],
            "polarity": {"state": "present", "value": {"type": "polarity", "value": rule["polarity"]}},
            "modality": {"state": "present", "value": {"type": "modality", "value": rule["modality"]}},
        })
        locator_rows.append({
            "claim_id": claim_id, "evidence_id": evidence_id, "excerpt_id": excerpt_id,
            "line_number": line_number, "byte_start": byte_start, "byte_end": byte_end,
            "excerpt_sha256": excerpt_hash,
        })
    context = {
        "id": context_id, "record_type": "CONTEXT",
        "source_refs": [source_id], "claim_refs": [row["id"] for row in claims],
    }
    source_record = {
        "id": source_id, "record_type": "SOURCE",
        "identity": source.get("identity", {"state": "declared", "value": source_id}),
        "capture_scope": source.get("capture_scope", "complete bytes of supplied UTF-8 fixture text"),
        "capture_kind": source.get("capture_kind", "supplied_text"),
        "snapshot_sha256": sha256(source_bytes), "snapshot_size_bytes": len(source_bytes),
    }
    capsule = {
        "format": "KC-KNOWLEDGE-CAPSULE", "schema_version": "1.0.0",
        "metadata": {
            "acquisition_method": "explicit_literal_surface_rules",
            "acquisition_version": VERSION,
            "source_encoding": "UTF-8",
            "scope": "one-statement-per-line; exact configured two-slot relationship templates",
            "semantic_interpretation": "rule-declared only; no general natural-language understanding",
        },
        "records": {
            "sources": [source_record], "entities": capsule_entities,
            "predicates": predicate_records, "claims": claims, "evidence": evidence,
            "excerpts": excerpts, "contexts": [context], "patterns": [], "visual_bindings": [],
        },
    }
    snapshot_id = "TXT-" + sha256(source_bytes)
    manifest = {
        "format": FORMAT, "version": VERSION, "digest_algorithm": "sha256",
        "source_id": source_id,
        "snapshot": {
            "snapshot_id": snapshot_id, "path": f"snapshots/{snapshot_id}.txt",
            "encoding": "UTF-8", "byte_length": len(source_bytes),
            "content_sha256": sha256(source_bytes),
            "hash_scope": "exact supplied source text bytes, including line endings",
            "capture_kind": source.get("capture_kind", "supplied_text"),
            "capture_scope": source.get("capture_scope", "complete bytes of supplied UTF-8 fixture text"),
        },
        "excerpt_locators": locator_rows,
        "locator_scope": "UTF-8 byte offsets, end-exclusive, relative to exact snapshot bytes",
    }
    report = {
        "source_lines": len(list(_line_rows(source_bytes))),
        "matched_statements": len(claims),
        "unmatched_lines": sum(row["classification"] == "unmatched" for row in residuals),
        "ambiguous_lines": sum(row["classification"] == "ambiguous" for row in residuals),
        "canonical_counts": {key: len(value) for key, value in capsule["records"].items()},
        "source_sha256": sha256(source_bytes),
        "classification": "DETERMINISTIC_RULE_EXTRACTION_NOT_GENERAL_NLP",
    }
    return capsule, manifest, residuals, report


def verify_text_provenance(manifest: dict, snapshot_root: Path, capsule: dict) -> dict:
    _need(manifest.get("format") == FORMAT and manifest.get("version") == VERSION, "UNSUPPORTED_PROVENANCE_VERSION", "format/version mismatch")
    snap = manifest.get("snapshot", {})
    rel = PurePosixPath(snap.get("path", ""))
    _need(not rel.is_absolute() and ".." not in rel.parts, "UNSAFE_SNAPSHOT_PATH", str(rel))
    root = snapshot_root.resolve()
    path = (root / Path(*rel.parts)).resolve()
    _need(path.is_relative_to(root), "UNSAFE_SNAPSHOT_PATH", str(rel))
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise AcquisitionError("SNAPSHOT_MISSING", str(rel)) from exc
    _need(len(raw) == snap.get("byte_length") and sha256(raw) == snap.get("content_sha256"), "SNAPSHOT_CONTENT_MISMATCH", str(rel))
    _need(snap.get("snapshot_id") == "TXT-" + sha256(raw), "SNAPSHOT_ID_MISMATCH", str(rel))
    source_rows = [r for r in capsule["records"]["sources"] if r.get("id") == manifest.get("source_id")]
    _need(len(source_rows) == 1, "UNKNOWN_SOURCE", str(manifest.get("source_id")))
    _need(source_rows[0].get("snapshot_sha256") == sha256(raw) and source_rows[0].get("snapshot_size_bytes") == len(raw), "CAPSULE_SNAPSHOT_MISMATCH", str(manifest.get("source_id")))
    excerpt_index = {r["id"]: r for r in capsule["records"]["excerpts"]}
    evidence_index = {r["id"]: r for r in capsule["records"]["evidence"]}
    claim_index = {r["id"]: r for r in capsule["records"]["claims"]}
    verified = 0
    locator_rows = manifest.get("excerpt_locators", [])
    locator_ids = [row.get("excerpt_id") for row in locator_rows]
    _need(len(locator_ids) == len(set(locator_ids)) and set(locator_ids) == set(excerpt_index), "DUPLICATE_OR_MISSING_EXCERPT_LOCATOR", "each excerpt must have exactly one locator")
    line_break = rb"\r\n|\r|\n|\xe2\x80\xa8|\xc2\x85|\xe2\x80\xa9|\x0b|\x0c|\x1c|\x1d|\x1e"
    for row in locator_rows:
        start, end = row.get("byte_start"), row.get("byte_end")
        _need(isinstance(start, int) and not isinstance(start, bool) and isinstance(end, int) and not isinstance(end, bool) and 0 <= start < end <= len(raw), "INVALID_BYTE_RANGE", str(row.get("excerpt_id")))
        _need(start == 0 or re.search(line_break + rb"$", raw[:start]) is not None, "LOCATOR_NOT_AT_LINE_START", str(row.get("excerpt_id")))
        _need(end == len(raw) or re.match(line_break, raw[end:]) is not None, "LOCATOR_NOT_AT_LINE_END", str(row.get("excerpt_id")))
        _need(re.search(line_break, raw[start:end]) is None, "LOCATOR_CROSSES_LINE", str(row.get("excerpt_id")))
        _need(len(re.findall(line_break, raw[:start])) + 1 == row.get("line_number"), "LOCATOR_LINE_NUMBER_MISMATCH", str(row.get("excerpt_id")))
        excerpt_id = row.get("excerpt_id")
        _need(excerpt_id in excerpt_index, "UNKNOWN_EXCERPT", str(excerpt_id))
        excerpt = excerpt_index[excerpt_id]
        data = raw[start:end]
        try:
            decoded = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise AcquisitionError("INVALID_UTF8_RANGE", excerpt_id) from exc
        _need(decoded == excerpt.get("text"), "EXCERPT_BYTES_MISMATCH", excerpt_id)
        _need(sha256(data) == row.get("excerpt_sha256") == excerpt.get("sha256"), "EXCERPT_HASH_MISMATCH", excerpt_id)
        _need(excerpt.get("source_id") == manifest["source_id"], "EXCERPT_SOURCE_MISMATCH", excerpt_id)
        evidence_id, claim_id = row.get("evidence_id"), row.get("claim_id")
        _need(evidence_id in evidence_index and claim_id in claim_index, "BROKEN_EXCERPT_LINK", excerpt_id)
        _need(evidence_index[evidence_id].get("excerpt_ref") == excerpt_id, "BROKEN_EVIDENCE_LINK", evidence_id)
        _need(evidence_id in claim_index[claim_id].get("evidence_refs", []), "BROKEN_CLAIM_LINK", claim_id)
        locator = excerpt.get("locator", {})
        _need(locator.get("byte_start") == start and locator.get("byte_end") == end and locator.get("line_number") == row.get("line_number"), "CAPSULE_LOCATOR_MISMATCH", excerpt_id)
        verified += 1
    _need(verified == len(excerpt_index) == len(evidence_index) == len(claim_index), "UNMAPPED_ACQUIRED_RECORD", "each extracted claim/evidence/excerpt must have one verified source span")
    return {"valid": True, "snapshot_bytes_verified": len(raw), "excerpt_spans_verified": verified,
            "classification": "EXACT_SOURCE_SPAN_AND_DECLARED_LINKS_VERIFIED"}


def write_outputs(capsule: dict, manifest: dict, residuals: list[dict], report: dict, source_bytes: bytes, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "capsule.json").write_bytes(canonical_json_bytes(capsule) + b"\n")
    (output_dir / "text_provenance.json").write_bytes(canonical_json_bytes(manifest) + b"\n")
    (output_dir / "residuals.json").write_bytes(canonical_json_bytes({"residuals": residuals}) + b"\n")
    snapshot_path = output_dir / manifest["snapshot"]["path"]
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    snapshot_path.write_bytes(source_bytes)
    (output_dir / "phase3_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
