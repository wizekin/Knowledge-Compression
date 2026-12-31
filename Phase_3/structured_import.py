"""Strict, deterministic import of normalized JSON entity/relation records."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Any


class StructuredImportError(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(f"{code}: {message}")


def _need(ok: bool, code: str, message: str):
    if not ok:
        raise StructuredImportError(code, message)


def canonical_bytes(value: Any) -> bytes:
    def check(node, path="$"):
        if isinstance(node, float):
            raise StructuredImportError("FLOAT_NOT_CANONICAL", path)
        if isinstance(node, dict):
            for key, value in node.items():
                _need(isinstance(key, str), "NONSTRING_KEY", path)
                check(value, path + "." + key)
        elif isinstance(node, list):
            for i, value in enumerate(node):
                check(value, f"{path}[{i}]")
    check(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _pairs_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise StructuredImportError("DUPLICATE_JSON_KEY", key)
        result[key] = value
    return result


def _typed(value):
    if isinstance(value, float):
        raise StructuredImportError("FLOAT_NOT_CANONICAL", "use an exact integer or declared decimal string")
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "boolean", "value": value}
    if isinstance(value, int):
        return {"type": "integer", "value": value}
    if isinstance(value, str):
        return {"type": "string", "value": value}
    if isinstance(value, list):
        return {"type": "array", "items": [_typed(x) for x in value]}
    if isinstance(value, dict):
        return {"type": "object", "entries": [{"key": key, "value": _typed(value[key])} for key in sorted(value)]}
    raise StructuredImportError("UNSUPPORTED_VALUE_TYPE", type(value).__name__)


def _pointer_get(document, pointer):
    current = document
    for raw in pointer[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and token in current:
            current = current[token]
        elif isinstance(current, list) and token.isdigit():
            current = current[int(token)]
        else:
            raise StructuredImportError("SOURCE_POINTER_NOT_FOUND", pointer)
    return current


def acquire_structured(source_bytes: bytes):
    try:
        source_doc = json.loads(source_bytes.decode("utf-8"), object_pairs_hook=_pairs_no_duplicates,
                                parse_constant=lambda value: (_ for _ in ()).throw(StructuredImportError("INVALID_JSON_NUMBER", value)))
    except StructuredImportError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StructuredImportError("INVALID_SOURCE_JSON", str(exc)) from exc
    _need(isinstance(source_doc, dict), "INVALID_SOURCE_ROOT", "root must be an object")
    _need(set(source_doc) == {"source", "context_id", "entities", "predicates", "relations"},
          "UNKNOWN_OR_MISSING_TOP_LEVEL_FIELD", "expected source, context_id, entities, predicates and relations")
    source = source_doc["source"]
    _need(isinstance(source, dict) and isinstance(source.get("id"), str) and source["id"], "INVALID_SOURCE", "source.id required")
    source_id, context_id = source["id"], source_doc["context_id"]
    _need(isinstance(context_id, str) and context_id, "INVALID_CONTEXT", "context_id required")
    entity_rows, predicate_rows, relation_rows = source_doc["entities"], source_doc["predicates"], source_doc["relations"]
    _need(isinstance(entity_rows, list) and isinstance(predicate_rows, list) and isinstance(relation_rows, list),
          "INVALID_COLLECTION", "entities, predicates and relations must be arrays")
    entities, predicates = {}, {}
    for row in entity_rows:
        _need(isinstance(row, dict) and set(row) == {"id", "label", "entity_type"}, "INVALID_ENTITY_FIELDS", str(row))
        eid = row["id"]
        _need(isinstance(eid, str) and eid and eid not in entities, "DUPLICATE_ENTITY_ID", str(eid))
        _need(isinstance(row["label"], str) and row["label"] and isinstance(row["entity_type"], str) and row["entity_type"],
              "INVALID_ENTITY", eid)
        entities[eid] = {"id": eid, "record_type": "ENTITY", "label": row["label"], "entity_type": row["entity_type"]}
    for row in predicate_rows:
        _need(isinstance(row, dict) and set(row) == {"id", "label", "ordered_roles"}, "INVALID_PREDICATE_FIELDS", str(row))
        pid, roles = row["id"], row["ordered_roles"]
        _need(isinstance(pid, str) and pid and pid not in predicates, "DUPLICATE_PREDICATE_ID", str(pid))
        _need(isinstance(row["label"], str) and row["label"] and isinstance(roles, list) and len(roles) >= 2
              and all(isinstance(x, str) and x for x in roles) and len(roles) == len(set(roles)),
              "INVALID_PREDICATE", pid)
        predicates[pid] = {"id": pid, "record_type": "PREDICATE", "label": row["label"], "ordered_roles": list(roles), "role_types": {role: "ENTITY" for role in roles}}
    claims, evidence, excerpts, locators = [], [], [], []
    relation_ids = set()
    for index, row in enumerate(relation_rows):
        _need(isinstance(row, dict), "INVALID_RELATION", str(index))
        allowed = {"id", "predicate_id", "arguments", "qualifiers", "polarity", "modality"}
        _need(set(row).issubset(allowed) and {"id", "predicate_id", "arguments"}.issubset(row),
              "UNKNOWN_OR_MISSING_RELATION_FIELD", str(index))
        rid = row["id"]
        _need(isinstance(rid, str) and rid and rid not in relation_ids, "DUPLICATE_RELATION_ID", str(rid))
        relation_ids.add(rid)
        pid = row["predicate_id"]
        _need(pid in predicates, "UNKNOWN_RELATION_PREDICATE", str(pid))
        roles = predicates[pid]["ordered_roles"]
        args = row["arguments"]
        _need(isinstance(args, dict) and set(args) == set(roles), "RELATION_ROLE_SET_MISMATCH", rid)
        for role in roles:
            _need(isinstance(args[role], str) and args[role] in entities, "UNKNOWN_RELATION_ENTITY", f"{rid}:{role}")
        qualifiers = row.get("qualifiers", {})
        _need(isinstance(qualifiers, dict), "INVALID_RELATION_QUALIFIERS", rid)
        _need(all(isinstance(key, str) and key.strip() for key in qualifiers), "INVALID_RELATION_QUALIFIER_KEY", rid)
        typed_qualifiers = [{"key": key, "state": "present", "value": _typed(qualifiers[key])} for key in sorted(qualifiers)]
        for dimension, allowed_values in (
            ("polarity", {"positive", "negative", "both", "unspecified"}),
            ("modality", {"asserted", "possible", "probable", "necessary", "required", "planned", "intended", "conditional", "counterfactual", "unspecified"}),
        ):
            if dimension in row:
                _need(row[dimension] in allowed_values, "INVALID_RELATION_" + dimension.upper(), rid)
        n = index + 1
        claim_id, evidence_id, excerpt_id = f"CLM-JSON-{n:05d}", f"EVD-JSON-{n:05d}", f"EXC-JSON-{n:05d}"
        pointer = f"/relations/{index}"
        row_text = canonical_bytes(row).decode("utf-8")
        row_hash = hashlib.sha256(row_text.encode("utf-8")).hexdigest()
        excerpts.append({"id": excerpt_id, "record_type": "EXCERPT", "source_id": source_id,
                         "text": row_text, "sha256": row_hash, "source_pointer": pointer})
        evidence.append({"id": evidence_id, "record_type": "EVIDENCE", "source_id": source_id,
                         "excerpt_ref": excerpt_id, "stance": "mentions"})
        arguments = [{"role": role, "ordinal": ordinal,
                      "value": {"type": "reference", "target_namespace": "ENTITY", "target_id": args[role]}}
                     for ordinal, role in enumerate(roles)]
        claim = {"id": claim_id, "record_type": "CLAIM", "source_relation_id": rid,
                 "predicate_ref": pid, "arguments": arguments, "context_ref": context_id,
                 "evidence_refs": [evidence_id], "qualifiers": typed_qualifiers}
        for dimension in ("polarity", "modality"):
            claim[dimension] = ({"state": "present", "value": {"type": dimension, "value": row[dimension]}}
                                if dimension in row else {"state": "unknown"})
        claims.append(claim)
        locators.append({"relation_id": rid, "relation_pointer": pointer, "claim_id": claim_id,
                         "evidence_id": evidence_id, "excerpt_id": excerpt_id, "row_sha256": row_hash})
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    capsule = {
        "format": "KC-KNOWLEDGE-CAPSULE", "schema_version": "1.0.0",
        "metadata": {"acquisition_method": "explicit_structured_json_mapping", "acquisition_version": "1.0.0",
                     "source_encoding": "UTF-8", "semantic_interpretation": "declared source fields only; no inference"},
        "records": {
            "sources": [{"id": source_id, "record_type": "SOURCE",
                         "identity": source.get("identity", {"state": "declared", "value": source_id}),
                         "capture_kind": "structured_json_record", "snapshot_sha256": source_hash,
                         "snapshot_size_bytes": len(source_bytes)}],
            "entities": list(entities.values()), "predicates": list(predicates.values()),
            "claims": claims, "evidence": evidence, "excerpts": excerpts,
            "contexts": [{"id": context_id, "record_type": "CONTEXT", "source_refs": [source_id],
                          "claim_refs": [claim["id"] for claim in claims]}],
            "patterns": [], "visual_bindings": [],
        },
    }
    manifest = {"format": "KC-STRUCTURED-IMPORT-PROVENANCE", "version": "1.0.0", "digest_algorithm": "sha256",
                "source_id": source_id, "snapshot": {"path": "structured_snapshot/source.json",
                "byte_length": len(source_bytes), "content_sha256": source_hash,
                "hash_scope": "exact supplied structured JSON source bytes"},
                "relation_locators": locators}
    report = {"source_entities_imported": len(entities), "predicate_definitions_imported": len(predicates),
              "relations_imported": len(claims), "evidence_links_created": len(evidence),
              "canonical_counts": {key: len(value) for key, value in capsule["records"].items()},
              "source_sha256": source_hash, "classification": "EXPLICIT_STRUCTURED_FIELD_IMPORT_NOT_SEMANTIC_INFERENCE"}
    return capsule, manifest, report


def verify_structured_provenance(manifest: dict, root: Path, capsule: dict):
    _need(manifest.get("format") == "KC-STRUCTURED-IMPORT-PROVENANCE" and manifest.get("version") == "1.0.0",
          "UNSUPPORTED_STRUCTURED_PROVENANCE", "format/version mismatch")
    rel = PurePosixPath(manifest["snapshot"]["path"])
    _need(not rel.is_absolute() and ".." not in rel.parts, "UNSAFE_STRUCTURED_SNAPSHOT_PATH", str(rel))
    base = root.resolve()
    path = (base / Path(*rel.parts)).resolve()
    _need(path.is_relative_to(base), "UNSAFE_STRUCTURED_SNAPSHOT_PATH", str(rel))
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise StructuredImportError("STRUCTURED_SNAPSHOT_UNAVAILABLE", str(rel)) from exc
    snap = manifest["snapshot"]
    _need(len(raw) == snap["byte_length"] and hashlib.sha256(raw).hexdigest() == snap["content_sha256"],
          "STRUCTURED_SNAPSHOT_MISMATCH", str(rel))
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs_no_duplicates)
    except Exception as exc:
        raise StructuredImportError("INVALID_SNAPSHOT_JSON", str(exc)) from exc
    source_rows = [x for x in capsule["records"]["sources"] if x["id"] == manifest["source_id"]]
    _need(len(source_rows) == 1 and source_rows[0].get("snapshot_sha256") == snap["content_sha256"],
          "STRUCTURED_SOURCE_LINK_MISMATCH", manifest["source_id"])
    entities = {x["id"]: x for x in capsule["records"]["entities"]}
    predicates = {x["id"]: x for x in capsule["records"]["predicates"]}
    source_entities = {x["id"]: x for x in doc.get("entities", []) if isinstance(x, dict) and isinstance(x.get("id"), str)}
    source_predicates = {x["id"]: x for x in doc.get("predicates", []) if isinstance(x, dict) and isinstance(x.get("id"), str)}
    _need(set(entities) == set(source_entities), "STRUCTURED_ENTITY_COVERAGE_MISMATCH", "entity IDs differ from source snapshot")
    _need(set(predicates) == set(source_predicates), "STRUCTURED_PREDICATE_COVERAGE_MISMATCH", "predicate IDs differ from source snapshot")
    for entity_id, source_entity in source_entities.items():
        entity = entities[entity_id]
        _need(entity.get("label") == source_entity.get("label") and entity.get("entity_type") == source_entity.get("entity_type"),
              "STRUCTURED_ENTITY_MISMATCH", entity_id)
    for predicate_id, source_predicate in source_predicates.items():
        predicate = predicates[predicate_id]
        _need(predicate.get("label") == source_predicate.get("label") and predicate.get("ordered_roles") == source_predicate.get("ordered_roles"),
              "STRUCTURED_PREDICATE_DEFINITION_MISMATCH", predicate_id)
    claims = {x["id"]: x for x in capsule["records"]["claims"]}
    evidence = {x["id"]: x for x in capsule["records"]["evidence"]}
    excerpts = {x["id"]: x for x in capsule["records"]["excerpts"]}
    rows = manifest.get("relation_locators", [])
    _need(len(rows) == len(claims) == len(evidence) == len(excerpts), "STRUCTURED_LINK_COUNT_MISMATCH", "relation/claim/evidence/excerpt counts differ")
    _need({r.get("claim_id") for r in rows} == set(claims) and {r.get("evidence_id") for r in rows} == set(evidence) and {r.get("excerpt_id") for r in rows} == set(excerpts), "STRUCTURED_LINK_COVERAGE_MISMATCH", "each generated record must have one unique provenance link")
    seen = set()
    for locator in rows:
        pointer = locator["relation_pointer"]
        _need(pointer not in seen, "DUPLICATE_STRUCTURED_POINTER", pointer)
        seen.add(pointer)
        relation = _pointer_get(doc, pointer)
        row_bytes = canonical_bytes(relation)
        row_hash = hashlib.sha256(row_bytes).hexdigest()
        _need(row_hash == locator["row_sha256"], "STRUCTURED_ROW_HASH_MISMATCH", pointer)
        claim, ev, excerpt = claims[locator["claim_id"]], evidence[locator["evidence_id"]], excerpts[locator["excerpt_id"]]
        _need(claim.get("source_relation_id") == locator["relation_id"] == relation.get("id"), "STRUCTURED_RELATION_ID_MISMATCH", pointer)
        _need(claim.get("predicate_ref") == relation.get("predicate_id"), "STRUCTURED_PREDICATE_MISMATCH", pointer)
        pred = predicates[claim["predicate_ref"]]
        args = relation["arguments"]
        for i, role in enumerate(pred["ordered_roles"]):
            target = claim["arguments"][i]["value"].get("target_id")
            _need(claim["arguments"][i].get("role") == role and target == args.get(role) and target in entities,
                  "STRUCTURED_ARGUMENT_MISMATCH", pointer + "/" + role)
        expected_qualifiers = [{"key": key, "state": "present", "value": _typed(relation.get("qualifiers", {})[key])}
                               for key in sorted(relation.get("qualifiers", {}))]
        _need(claim.get("qualifiers") == expected_qualifiers, "STRUCTURED_QUALIFIER_MISMATCH", pointer)
        for dimension in ("polarity", "modality"):
            expected = ({"state": "present", "value": {"type": dimension, "value": relation[dimension]}}
                        if dimension in relation else {"state": "unknown"})
            _need(claim.get(dimension) == expected, "STRUCTURED_STATE_MISMATCH", pointer + "/" + dimension)
        _need(excerpt.get("source_pointer") == pointer and excerpt.get("text") == row_bytes.decode("utf-8")
              and excerpt.get("sha256") == row_hash, "STRUCTURED_EXCERPT_MISMATCH", pointer)
        _need(ev.get("excerpt_ref") == excerpt["id"] and ev.get("source_id") == manifest["source_id"]
              and ev["id"] in claim.get("evidence_refs", []), "STRUCTURED_EVIDENCE_LINK_MISMATCH", pointer)
    _need(seen == {f"/relations/{i}" for i in range(len(doc["relations"]))},
          "STRUCTURED_RELATION_COVERAGE_MISMATCH", "not every relation row has exactly one provenance link")
    return {"valid": True, "source_bytes_verified": len(raw), "relation_links_verified": len(rows),
            "classification": "STRUCTURED_SOURCE_FIELDS_AND_CANONICAL_MAPPINGS_VERIFIED"}


def write_structured_outputs(capsule: dict, manifest: dict, report: dict, source_bytes: bytes, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "capsule.json").write_bytes(canonical_bytes(capsule) + b"\n")
    (output_dir / "provenance.json").write_bytes(canonical_bytes(manifest) + b"\n")
    path = output_dir / manifest["snapshot"]["path"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(source_bytes)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
