"""Independent Phase 0 conformance decoders.

This module deliberately imports none of the Phase 0.3S/T/V-K/O/P producer
modules. It implements the published wire contracts independently.
"""
from __future__ import annotations
import copy
import datetime
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

CAPSULE_FORMAT = "KC-CANONICAL-CAPSULE"
CAPSULE_VERSION = "0.3S.1"
PROVENANCE_FORMAT = "KC-SOURCE-PROVENANCE"
PROVENANCE_VERSION = "0.3T.1"
PATTERN_FORMAT = "KC-KNOWLEDGE-PATTERN-CODEC"
PATTERN_VERSION = "0.3V-K.1"
VISUAL_VERSION = "0.3O-1"
PBM_SIDECAR_VERSION = "0.3P-1"
COLLECTIONS = ("sources", "entities", "predicates", "claims", "evidence", "excerpts", "contexts")
NAMESPACES = {"SOURCE":"sources","ENTITY":"entities","PREDICATE":"predicates","CLAIM":"claims","EVIDENCE":"evidence","EXCERPT":"excerpts","CONTEXT":"contexts"}
WHITESPACE = b" \t\r\n\v\f"


class ConformanceError(ValueError):
    def __init__(self, code: str, message: str = ""):
        self.code = code
        self.message = message
        super().__init__(f"{code}: {message}" if message else code)


def _fail(code: str, message: str = ""):
    raise ConformanceError(code, message)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _fail("JSON_DUPLICATE_KEY", key)
        result[key] = value
    return result


def parse_json(data: bytes | str) -> Any:
    try:
        return json.loads(data, object_pairs_hook=_pairs,
                          parse_constant=lambda value: _fail("JSON_INVALID_NUMBER", value))
    except ConformanceError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        _fail("JSON_INVALID", str(exc))


def canonical_json_bytes(value: Any) -> bytes:
    def inspect(item, path="$"):
        if isinstance(item, float):
            _fail("FLOAT_NOT_CANONICAL", path)
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str):
                    _fail("NONSTRING_OBJECT_KEY", path)
                inspect(child, path + "." + key)
        elif isinstance(item, list):
            for index, child in enumerate(item):
                inspect(child, f"{path}[{index}]")
    inspect(value)
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        _fail("CANONICAL_SERIALIZATION_ERROR", str(exc))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _object(value, code="EXPECTED_OBJECT"):
    if not isinstance(value, dict):
        _fail(code)


def _array(value, code="EXPECTED_ARRAY"):
    if not isinstance(value, list):
        _fail(code)


def _string(value, code="EXPECTED_NONEMPTY_STRING"):
    if not isinstance(value, str) or not value:
        _fail(code)


def _stateful(value, path, allowed):
    _object(value)
    state = value.get("state")
    if state not in allowed:
        _fail("INVALID_STATE", path)
    if state == "present" and "value" not in value:
        _fail("MISSING_STATE_VALUE", path)
    if state != "present" and "value" in value:
        _fail("UNEXPECTED_STATE_VALUE", path)


def _typed(value, indexes, path="$"):
    _object(value, "INVALID_TYPED_VALUE")
    kind = value.get("type")
    allowed_fields = {
        "reference": {"type", "target_namespace", "target_id"},
        "string": {"type", "value"}, "integer": {"type", "value"},
        "decimal": {"type", "value"}, "boolean": {"type", "value"},
        "null": {"type"}, "quantity": {"type", "amount", "unit", "approximate", "operator"},
        "date": {"type", "value", "precision"}, "date_range": {"type", "start", "end"},
        "polarity": {"type", "value"}, "modality": {"type", "value"},
        "uncertainty": {"type", "kind", "value"}, "scope": {"type", "kind", "value"},
        "array": {"type", "items"}, "object": {"type", "entries"},
    }
    if kind not in allowed_fields:
        _fail("UNKNOWN_VALUE_TYPE", str(kind))
    if set(value) - allowed_fields[kind]:
        _fail("UNKNOWN_TYPED_VALUE_FIELD", path)
    if kind == "reference":
        namespace, target = value.get("target_namespace"), value.get("target_id")
        if namespace not in NAMESPACES:
            _fail("UNKNOWN_REFERENCE_NAMESPACE", path)
        _string(target)
        if target not in indexes[namespace]:
            _fail("UNRESOLVED_REFERENCE", path)
    elif kind == "string":
        if not isinstance(value.get("value"), str): _fail("INVALID_TYPED_VALUE", path)
    elif kind == "integer":
        if type(value.get("value")) is not int: _fail("INVALID_TYPED_VALUE", path)
    elif kind == "decimal":
        if not isinstance(value.get("value"), str) or not re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value["value"]):
            _fail("INVALID_TYPED_VALUE", path)
    elif kind == "boolean":
        if type(value.get("value")) is not bool: _fail("INVALID_TYPED_VALUE", path)
    elif kind == "null":
        if set(value) != {"type"}: _fail("INVALID_TYPED_VALUE", path)
    elif kind == "quantity":
        amount = value.get("amount")
        if not isinstance(amount, dict) or amount.get("type") not in ("integer", "decimal"):
            _fail("INVALID_QUANTITY", path)
        _typed(amount, indexes, path + ".amount")
        _string(value.get("unit"))
        if "approximate" in value and type(value["approximate"]) is not bool: _fail("INVALID_QUANTITY", path)
        if value.get("operator") not in (None, "exact", "approximately", "at_least", "at_most", "less_than", "greater_than", "range"):
            _fail("INVALID_QUANTITY", path)
    elif kind == "date":
        v = value.get("value")
        if not isinstance(v, str) or not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", v):
            _fail("INVALID_DATE", path)
        precision = {4: "year", 7: "month", 10: "day"}[len(v)]
        if value.get("precision", precision) != precision: _fail("INVALID_DATE", path)
        try:
            if len(v) == 4:
                if int(v) < 1: raise ValueError()
            elif len(v) == 7:
                y, m = map(int, v.split("-"))
                if y < 1 or not 1 <= m <= 12: raise ValueError()
            else:
                datetime.date.fromisoformat(v)
        except ValueError:
            _fail("INVALID_DATE", path)
    elif kind == "date_range":
        _typed({"type": "date", "value": value.get("start")}, indexes, path + ".start")
        _typed({"type": "date", "value": value.get("end")}, indexes, path + ".end")
        if value["start"] > value["end"]: _fail("INVALID_DATE_RANGE", path)
    elif kind == "polarity":
        if value.get("value") not in ("positive", "negative", "both", "unspecified"): _fail("INVALID_POLARITY", path)
    elif kind == "modality":
        if value.get("value") not in ("asserted", "possible", "probable", "necessary", "required", "planned", "intended", "conditional", "counterfactual", "unspecified"):
            _fail("INVALID_MODALITY", path)
    elif kind == "uncertainty":
        if value.get("kind") not in ("qualitative", "probability", "interval", "confidence", "epistemic"):
            _fail("INVALID_UNCERTAINTY", path)
        if "value" in value: _typed(value["value"], indexes, path + ".value")
    elif kind == "scope":
        if value.get("kind") not in ("temporal", "geographic", "epistemic", "source", "project", "population", "process", "other"):
            _fail("INVALID_SCOPE", path)
        _string(value.get("value"))
    elif kind == "array":
        _array(value.get("items"))
        for i, child in enumerate(value["items"]): _typed(child, indexes, f"{path}[{i}]")
    elif kind == "object":
        _array(value.get("entries"))
        seen = set()
        for i, entry in enumerate(value["entries"]):
            _object(entry)
            key = entry.get("key"); _string(key)
            if key in seen: _fail("DUPLICATE_TYPED_KEY", path)
            seen.add(key); _typed(entry.get("value"), indexes, f"{path}.entries[{i}]")
    else:
        _fail("UNKNOWN_VALUE_TYPE", str(kind))


def validate_capsule(capsule: dict) -> dict:
    _object(capsule)
    if set(capsule) - {"format", "schema_version", "metadata", "records", "migration"}: _fail("UNKNOWN_CAPSULE_FIELD")
    if capsule.get("format") != CAPSULE_FORMAT: _fail("UNSUPPORTED_FORMAT")
    if capsule.get("schema_version") != CAPSULE_VERSION: _fail("UNSUPPORTED_VERSION", str(capsule.get("schema_version")))
    _object(capsule.get("metadata"))
    records = capsule.get("records"); _object(records)
    if set(records) != set(COLLECTIONS): _fail("INVALID_COLLECTION_SET")
    indexes = {}
    for collection in COLLECTIONS:
        _array(records[collection])
        namespace = next(ns for ns, name in NAMESPACES.items() if name == collection)
        index = {}
        for item in records[collection]:
            _object(item)
            rid = item.get("id"); _string(rid)
            if rid in index: _fail("DUPLICATE_ID", namespace + "/" + rid)
            if item.get("record_type") != namespace: _fail("RECORD_TYPE_MISMATCH", namespace + "/" + rid)
            index[rid] = item
        indexes[namespace] = index

    for pid, pred in indexes["PREDICATE"].items():
        roles = pred.get("ordered_roles")
        _array(roles)
        if not roles: _fail("EMPTY_ROLE_LIST", pid)
        if any(not isinstance(r, str) or not r for r in roles) or len(set(roles)) != len(roles):
            _fail("INVALID_ROLE_LIST", pid)

    for cid, claim in indexes["CLAIM"].items():
        pred_id = claim.get("predicate_ref")
        if pred_id not in indexes["PREDICATE"]: _fail("UNRESOLVED_REFERENCE", "claim predicate " + cid)
        roles = indexes["PREDICATE"][pred_id]["ordered_roles"]
        args = claim.get("arguments"); _array(args)
        actual_roles = []
        for i, arg in enumerate(args):
            _object(arg); _string(arg.get("role"))
            if arg.get("ordinal") != i: _fail("INVALID_ROLE_ORDER", cid)
            actual_roles.append(arg["role"])
            if "value" not in arg: _fail("MISSING_ARGUMENT_VALUE", cid)
            _typed(arg["value"], indexes, cid + ".arguments")
        if actual_roles != roles: _fail("INVALID_ROLE_ORDER", cid)
        if claim.get("context_ref") not in indexes["CONTEXT"]: _fail("UNRESOLVED_REFERENCE", "claim context " + cid)
        evidence_refs = claim.get("evidence_refs"); _array(evidence_refs)
        for ref in evidence_refs:
            _string(ref)
        if len(evidence_refs) != len(set(evidence_refs)): _fail("DUPLICATE_REFERENCE", cid)
        for ref in evidence_refs:
            if ref not in indexes["EVIDENCE"]: _fail("UNRESOLVED_REFERENCE", "claim evidence " + cid)
        qualifiers = claim.get("qualifiers"); _array(qualifiers)
        keys = []
        for q in qualifiers:
            _object(q); _string(q.get("key")); keys.append(q["key"])
            _stateful(q, cid + ".qualifier", {"present", "explicit_empty", "unknown", "unresolved", "unsupported"})
            if q.get("state") == "present": _typed(q["value"], indexes, cid + ".qualifier")
        if len(keys) != len(set(keys)): _fail("DUPLICATE_QUALIFIER", cid)
        for field in ("polarity", "modality", "uncertainty"):
            if field in claim:
                _stateful(claim[field], cid + "." + field, {"present", "explicit_empty", "unknown", "unresolved", "unsupported"})
                if claim[field]["state"] == "present": _typed(claim[field]["value"], indexes, cid + "." + field)

    for eid, evidence in indexes["EVIDENCE"].items():
        source_id, excerpt_id = evidence.get("source_id"), evidence.get("excerpt_ref")
        if source_id not in indexes["SOURCE"] or excerpt_id not in indexes["EXCERPT"]:
            _fail("UNRESOLVED_REFERENCE", "evidence " + eid)
        if evidence.get("stance") not in ("supports", "contradicts", "mentions", "neutral", "unknown"):
            _fail("INVALID_EVIDENCE_STANCE", eid)
        if indexes["EXCERPT"][excerpt_id].get("source_id") != source_id: _fail("EVIDENCE_SOURCE_MISMATCH", eid)
    for xid, excerpt in indexes["EXCERPT"].items():
        if excerpt.get("source_id") not in indexes["SOURCE"]: _fail("UNRESOLVED_REFERENCE", "excerpt " + xid)
    for context_id, context in indexes["CONTEXT"].items():
        for field, namespace in (("source_refs", "SOURCE"), ("claim_refs", "CLAIM")):
            refs = context.get(field); _array(refs)
            if len(refs) != len(set(refs)): _fail("DUPLICATE_REFERENCE", context_id)
            for ref in refs:
                if ref not in indexes[namespace]: _fail("UNRESOLVED_REFERENCE", context_id + "." + field)
    for claim_id, claim in indexes["CLAIM"].items():
        if claim_id not in indexes["CONTEXT"][claim["context_ref"]]["claim_refs"]:
            _fail("CONTEXT_MEMBERSHIP_MISMATCH", claim_id)
    for context_id, context in indexes["CONTEXT"].items():
        for claim_id in context["claim_refs"]:
            if indexes["CLAIM"][claim_id]["context_ref"] != context_id:
                _fail("CONTEXT_MEMBERSHIP_MISMATCH", context_id)
    if "migration" in capsule: _object(capsule["migration"])
    return {"status": "PASS", "schema_version": CAPSULE_VERSION,
            "counts": {name: len(records[name]) for name in COLLECTIONS},
            "canonical_sha256": sha256(canonical_json_bytes(capsule))}


def verify_provenance(capsule: dict, manifest: dict, snapshot_root: Path) -> dict:
    if manifest.get("format") != PROVENANCE_FORMAT or manifest.get("version") != PROVENANCE_VERSION:
        _fail("UNSUPPORTED_PROVENANCE_VERSION")
    if manifest.get("capsule", {}).get("canonical_capsule_sha256") != sha256(canonical_json_bytes(capsule)):
        _fail("CAPSULE_HASH_MISMATCH")
    entries = manifest.get("snapshots")
    _array(entries)
    by_id = {}
    root = Path(snapshot_root).resolve()
    for entry in entries:
        _object(entry)
        sid = entry.get("snapshot_id")
        _string(sid)
        if sid in by_id: _fail("DUPLICATE_SNAPSHOT_ID", sid)
        rel = PurePosixPath(entry.get("path", ""))
        if rel.is_absolute() or ".." in rel.parts or not rel.parts: _fail("UNSAFE_SNAPSHOT_PATH", str(rel))
        path = (root / Path(*rel.parts)).resolve()
        if not path.is_relative_to(root): _fail("UNSAFE_SNAPSHOT_PATH", str(rel))
        try: data = path.read_bytes()
        except OSError: _fail("SNAPSHOT_MISSING", str(rel))
        if len(data) != entry.get("content_size_bytes") or sha256(data) != entry.get("content_sha256"):
            _fail("SNAPSHOT_HASH_MISMATCH", sid)
        identity_hash = sha256(canonical_json_bytes(entry.get("identity")) + b"\0" + data)
        if identity_hash != entry.get("identity_sha256") or sid != "SNAP-" + identity_hash:
            _fail("SNAPSHOT_IDENTITY_MISMATCH", sid)
        by_id[sid] = (entry, data)

    source_map = {x["id"]: x for x in capsule["records"]["sources"]}
    excerpt_map = {x["id"]: x for x in capsule["records"]["excerpts"]}
    evidence_map = {x["id"]: x for x in capsule["records"]["evidence"]}
    locators = manifest.get("locators"); _array(locators)
    locator_by_excerpt = {}
    for loc in locators:
        sid = loc.get("snapshot_id")
        if sid not in by_id: _fail("LOCATOR_SNAPSHOT_MISSING", str(sid))
        data = by_id[sid][1]
        start, end = loc.get("start_byte"), loc.get("end_byte_exclusive")
        if type(start) is not int or type(end) is not int or start < 0 or end < start or end > len(data):
            _fail("INVALID_BYTE_RANGE", str(loc.get("locator_id")))
        selected = data[start:end]
        if sha256(selected) != loc.get("text_sha256"): _fail("LOCATOR_TEXT_HASH_MISMATCH", str(loc.get("locator_id")))
        try: selected_text = selected.decode("utf-8")
        except UnicodeDecodeError: _fail("LOCATOR_NOT_UTF8_BOUNDARY", str(loc.get("locator_id")))
        if loc.get("kind") == "capsule_excerpt_text":
            excerpt = excerpt_map.get(loc.get("item_id"))
            if excerpt is None or excerpt.get("source_id") != loc.get("source_id") or excerpt.get("text") != selected_text:
                _fail("LOCATOR_CAPSULE_TEXT_MISMATCH", str(loc.get("locator_id")))
            if excerpt.get("locator") != loc.get("publisher_locator"): _fail("PUBLISHER_LOCATOR_MISMATCH", str(loc.get("locator_id")))
            locator_by_excerpt[loc["item_id"]] = loc
        elif loc.get("kind") == "captured_source_excerpt":
            source = source_map.get(loc.get("source_id"))
            if source is None or source.get("captured_excerpt") != selected_text:
                _fail("CAPTURED_SOURCE_TEXT_MISMATCH", str(loc.get("locator_id")))
        else: _fail("UNKNOWN_LOCATOR_KIND", str(loc.get("kind")))

    if set(locator_by_excerpt) != set(excerpt_map):
        _fail("EXCERPT_LOCATOR_COVERAGE_MISMATCH", "every capsule excerpt must have exactly one locator")

    spans = manifest.get("evidence_spans"); _array(spans)
    span_evidence_ids = [span.get("evidence_id") for span in spans]
    if len(span_evidence_ids) != len(set(span_evidence_ids)) or set(span_evidence_ids) != set(evidence_map):
        _fail("EVIDENCE_SPAN_COVERAGE_MISMATCH", "every evidence record must have exactly one source span")
    for span in spans:
        loc = locator_by_excerpt.get(span.get("excerpt_id"))
        evidence = evidence_map.get(span.get("evidence_id"))
        if loc is None or evidence is None: _fail("EVIDENCE_SPAN_LOCATOR_MISSING", str(span.get("evidence_id")))
        if evidence.get("source_id") != span.get("source_id") or evidence.get("excerpt_ref") != span.get("excerpt_id"):
            _fail("EVIDENCE_RECORD_LINK_MISMATCH", str(span.get("evidence_id")))
        for field in ("snapshot_id", "start_byte", "end_byte_exclusive", "text_sha256"):
            if span.get(field) != loc.get(field): _fail("EVIDENCE_SPAN_MISMATCH", str(span.get("evidence_id")))

    declared = {}
    hashes = manifest.get("canonical_record_hashes"); _array(hashes)
    for item in hashes:
        key = (item.get("collection"), item.get("record_id"))
        if key in declared: _fail("DUPLICATE_RECORD_HASH", str(key))
        declared[key] = item.get("sha256")
    actual = {}
    for collection in COLLECTIONS:
        for record in capsule["records"][collection]:
            actual[(collection, record["id"])] = sha256(canonical_json_bytes(record))
    if declared != actual: _fail("CANONICAL_RECORD_HASH_MISMATCH", "record hash inventory differs")
    return {"status": "PASS", "snapshots_verified": len(by_id),
            "locators_verified": len(locators), "evidence_spans_verified": len(spans),
            "canonical_records_verified": len(actual), "full_document_hashes": 0}


def _slot_indices(template, found):
    if isinstance(template, dict):
        if set(template) == {"$slot"}:
            index = template["$slot"]
            if type(index) is not int or index < 0: _fail("INVALID_SLOT_REFERENCE")
            found.append(index); return
        for value in template.values(): _slot_indices(value, found)
    elif isinstance(template, list):
        for value in template: _slot_indices(value, found)


def _substitute(template, slots):
    if isinstance(template, dict):
        if set(template) == {"$slot"}:
            index = template["$slot"]
            if type(index) is not int or index < 0 or index >= len(slots): _fail("INVALID_SLOT_REFERENCE")
            return copy.deepcopy(slots[index])
        return {key: _substitute(value, slots) for key, value in template.items()}
    if isinstance(template, list): return [_substitute(value, slots) for value in template]
    return copy.deepcopy(template)


def decode_patterns(encoded: dict) -> list[dict]:
    if encoded.get("format") != PATTERN_FORMAT or encoded.get("version") != PATTERN_VERSION:
        _fail("UNSUPPORTED_PATTERN_VERSION")
    patterns = encoded.get("patterns"); rows = encoded.get("records")
    _array(patterns); _array(rows)
    by_id = {}
    for pattern in patterns:
        _object(pattern)
        pid, count = pattern.get("pattern_id"), pattern.get("slot_count")
        if type(pid) is not int or pid < 0 or pid in by_id: _fail("INVALID_PATTERN_ID")
        if type(count) is not int or count < 0: _fail("INVALID_SLOT_COUNT")
        found = []; _slot_indices(pattern.get("template"), found)
        if sorted(found) != list(range(count)): _fail("INVALID_PATTERN_TEMPLATE")
        by_id[pid] = pattern
    result = []
    for row in rows:
        _object(row)
        mode = row.get("mode")
        if mode == "raw":
            record = row.get("record")
        elif mode == "pattern":
            pattern = by_id.get(row.get("pattern_id"))
            if pattern is None: _fail("UNKNOWN_PATTERN_ID", str(row.get("pattern_id")))
            slots = row.get("slots")
            if not isinstance(slots, list) or len(slots) != pattern["slot_count"]:
                _fail("INVALID_SLOT_COUNT")
            record = _substitute(pattern["template"], slots)
        else: _fail("UNKNOWN_RECORD_MODE", str(mode))
        if not isinstance(record, dict): _fail("INVALID_DECODED_RECORD")
        result.append(record)
    return result


def _unique(values, code):
    if len(values) != len(set(values)): _fail(code)


def decode_visual_spec(spec: dict) -> dict:
    if spec.get("phase") != "0.3O" or spec.get("schema_version") != VISUAL_VERSION:
        _fail("UNSUPPORTED_VISUAL_VERSION")
    saved = spec.get("specification_sha256")
    body = dict(spec); body.pop("specification_sha256", None)
    if saved != sha256(canonical_json_bytes(body)): _fail("VISUAL_SPEC_HASH_MISMATCH")
    if spec.get("coordinate_space") != "ABSTRACT_CANVAS_PIXELS_NOT_GEOGRAPHIC_COORDINATES":
        _fail("UNSUPPORTED_COORDINATE_SPACE")
    snapshot = spec.get("source_model_snapshot")
    _object(snapshot)
    snap_hash = snapshot.get("model_sha256")
    snap_body = dict(snapshot); snap_body.pop("model_sha256", None)
    if snapshot.get("phase") != "0.3N" or snap_hash != spec.get("input_spatial_model_sha256") or snap_hash != sha256(canonical_json_bytes(snap_body)):
        _fail("SOURCE_MODEL_SNAPSHOT_MISMATCH")
    layout = spec.get("layout"); _object(layout)
    panel = layout.get("graph_panel"); _object(panel)
    width, height = panel.get("width"), panel.get("height")
    if type(width) is not int or type(height) is not int or width <= 0 or height <= 0:
        _fail("INVALID_GEOMETRY_DIMENSIONS")

    groups = (
        ("location_primitives", "LOCATION_NODE", "CIRCLE"),
        ("edge_primitives", "DIRECTED_RELATION", "ARROW"),
        ("measurement_primitives", "MEASUREMENT_ANNOTATION", "TEXT_CALLOUT"),
        ("qualifier_primitives", "QUALIFIER_CONSTRAINT", None),
        ("incomplete_relationship_primitives", "INCOMPLETE_RELATIONSHIP", "OPEN_ENDPOINT_CALLOUT"),
        ("context_reference_primitives", "CONTEXT_REFERENCE_CALLOUT", "DASHED_CALLOUT"),
    )
    all_ids = set()
    arrays = {}
    for field, kind, shape in groups:
        values = spec.get(field); _array(values)
        arrays[field] = values
        for item in values:
            _object(item)
            pid = item.get("primitive_id"); _string(pid)
            if pid in all_ids: _fail("DUPLICATE_PRIMITIVE_ID", pid)
            all_ids.add(pid)
            if item.get("kind") != kind: _fail("INVALID_PRIMITIVE_KIND", pid)
            if shape is not None and item.get("shape") != shape: _fail("INVALID_PRIMITIVE_SHAPE", pid)
            if "x" in item or "y" in item:
                # The graph panel is 620x590; annotation primitives occupy a reserved
                # right/bottom margin in the same abstract canvas.
                canvas_width, canvas_height = width + 200, height + 500
                if type(item.get("x")) is not int or type(item.get("y")) is not int or not (0 <= item["x"] <= canvas_width and 0 <= item["y"] <= canvas_height):
                    _fail("INVALID_GEOMETRY_COORDINATE", pid)

    locations = {}
    for item in arrays["location_primitives"]:
        source_id = item.get("source_location_id")
        _string(source_id)
        if source_id in locations: _fail("DUPLICATE_SOURCE_LOCATION", source_id)
        if item.get("shape") != "CIRCLE": _fail("INVALID_PRIMITIVE_SHAPE", item["primitive_id"])
        if type(item.get("x")) is not int or type(item.get("y")) is not int or not (0 <= item["x"] <= width and 0 <= item["y"] <= height):
            _fail("INVALID_GEOMETRY_COORDINATE", item["primitive_id"])
        locations[source_id] = item
    for edge in arrays["edge_primitives"]:
        for side in ("from", "to"):
            loc_id = edge.get(side + "_location_id")
            if loc_id not in locations: _fail("UNKNOWN_GEOMETRY_ENDPOINT", edge["primitive_id"])
            xy = edge.get(side + "_xy"); _object(xy)
            if xy != {"x": locations[loc_id]["x"], "y": locations[loc_id]["y"]}:
                _fail("GEOMETRY_ENDPOINT_COORDINATE_MISMATCH", edge["primitive_id"])
        if edge.get("arrow_direction") != "FROM_TO": _fail("INVALID_ARROW_DIRECTION", edge["primitive_id"])
    measurements = {x.get("measurement_id") for x in arrays["measurement_primitives"]}
    qualifiers = set()
    for item in arrays["qualifier_primitives"]:
        qid = item.get("qualifier_id"); _string(qid)
        if qid in qualifiers: _fail("DUPLICATE_QUALIFIER_ID", qid)
        qualifiers.add(qid)
        mids = item.get("measurement_ids", []); _array(mids)
        if any(mid not in measurements for mid in mids): _fail("UNKNOWN_MEASUREMENT_REFERENCE", qid)
        if item.get("binding_status") == "BOUND_EXACT_PATH" and len(mids) != 1:
            _fail("INVALID_QUALIFIER_BINDING", qid)
    for item in arrays["incomplete_relationship_primitives"]:
        if item.get("no_edge_created") is not True: _fail("INCOMPLETE_RELATIONSHIP_PROMOTED", item["primitive_id"])
    for item in arrays["context_reference_primitives"]:
        if not isinstance(item.get("status"), str): _fail("INVALID_CONTEXT_STATUS", item["primitive_id"])

    summary = spec.get("summary"); _object(summary)
    expected = {
        "locations": len(arrays["location_primitives"]), "directed_relations": len(arrays["edge_primitives"]),
        "measurements": len(arrays["measurement_primitives"]), "qualifier_constraints": len(arrays["qualifier_primitives"]),
        "incomplete_relationships": len(arrays["incomplete_relationship_primitives"]),
        "context_references": len(arrays["context_reference_primitives"]),
    }
    if any(summary.get(k) != v for k, v in expected.items()): _fail("VISUAL_SUMMARY_MISMATCH")
    registry = spec.get("round_trip_registry"); _object(registry)
    registry_expect = {
        "location_ids": [x["location_id"] for x in snapshot.get("locations", [])],
        "edge_ids": [x["edge_id"] for x in snapshot.get("directed_edges_preserved", [])],
        "measurement_ids": [x["measurement_id"] for x in snapshot.get("measurements", [])],
        "qualifier_ids": [x["node_id"] for x in snapshot.get("qualifier_constraints", [])],
        "context_reference_ids": [x["id"] for x in snapshot.get("context_references_preserved", [])],
    }
    for key, values in registry_expect.items():
        actual_values = registry.get(key)
        if not isinstance(actual_values, list) or sorted(actual_values) != sorted(values) or len(actual_values) != len(set(actual_values)):
            _fail("VISUAL_REGISTRY_MISMATCH", key)
    if sorted(x["source_location_id"] for x in arrays["location_primitives"]) != sorted(registry["location_ids"]):
        _fail("VISUAL_LOCATION_REGISTRY_MISMATCH")
    if sorted(x["measurement_id"] for x in arrays["measurement_primitives"]) != sorted(registry["measurement_ids"]):
        _fail("VISUAL_MEASUREMENT_REGISTRY_MISMATCH")
    if sorted(x["qualifier_id"] for x in arrays["qualifier_primitives"]) != sorted(registry["qualifier_ids"]):
        _fail("VISUAL_QUALIFIER_REGISTRY_MISMATCH")
    if sorted(x["context_reference_id"] for x in arrays["context_reference_primitives"]) != sorted(registry["context_reference_ids"]):
        _fail("VISUAL_CONTEXT_REGISTRY_MISMATCH")
    edge_ids = [x["primitive_id"].removeprefix("visual:edge:") for x in arrays["edge_primitives"]]
    if sorted(edge_ids) != sorted(registry["edge_ids"]): _fail("VISUAL_EDGE_REGISTRY_MISMATCH")
    # Reconstruct a fresh object through the canonical byte representation after
    # validating every primitive, reference, geometry constraint and registry.
    return json.loads(canonical_json_bytes(spec).decode("utf-8"))


def parse_p4(data: bytes) -> dict:
    if not data.startswith(b"P4"): _fail("PBM_BAD_MAGIC")
    pos = 0
    def token(position):
        while position < len(data):
            if data[position] in WHITESPACE:
                position += 1
            elif data[position] == 35:
                end = data.find(b"\n", position)
                if end < 0: _fail("PBM_UNTERMINATED_COMMENT")
                position = end + 1
            else: break
        start = position
        while position < len(data) and data[position] not in WHITESPACE and data[position] != 35:
            position += 1
        if start == position: _fail("PBM_INCOMPLETE_HEADER")
        return data[start:position], position
    magic, pos = token(pos)
    if magic != b"P4": _fail("PBM_BAD_MAGIC")
    w_raw, pos = token(pos); h_raw, pos = token(pos)
    if not w_raw.isdigit() or not h_raw.isdigit(): _fail("PBM_INVALID_DIMENSIONS")
    width, height = int(w_raw), int(h_raw)
    if width <= 0 or height <= 0: _fail("PBM_INVALID_DIMENSIONS")
    if pos >= len(data) or data[pos] not in WHITESPACE: _fail("PBM_MISSING_RASTER_SEPARATOR")
    if data[pos:pos+2] == b"\r\n": pos += 2
    else: pos += 1
    stride = (width + 7) // 8
    expected = stride * height
    raster = data[pos:]
    if len(raster) != expected: _fail("PBM_RASTER_LENGTH_MISMATCH", f"expected {expected}, got {len(raster)}")
    padding = stride * 8 - width
    rows = []
    for y in range(height):
        row = raster[y*stride:(y+1)*stride]
        pixels = [1 if row[x//8] & (1 << (7-(x % 8))) else 0 for x in range(width)]
        rows.append(pixels)
    return {"width": width, "height": height, "stride_bytes": stride,
            "padding_bits_per_row": padding, "raster": raster, "rows": rows}


def verify_p4_sidecar(spec: dict, sidecar: dict, pbm_bytes: bytes) -> dict:
    if sidecar.get("phase") != "0.3P" or sidecar.get("schema_version") != PBM_SIDECAR_VERSION:
        _fail("UNSUPPORTED_PBM_SIDECAR_VERSION")
    saved = sidecar.get("sidecar_sha256")
    body = dict(sidecar); body.pop("sidecar_sha256", None)
    if saved != sha256(canonical_json_bytes(body)): _fail("PBM_SIDECAR_HASH_MISMATCH")
    parsed = parse_p4(pbm_bytes)
    dims = sidecar.get("pbm_dimensions", {})
    if parsed["width"] != dims.get("width") or parsed["height"] != dims.get("height"):
        _fail("PBM_DIMENSION_SIDECAR_MISMATCH")
    if parsed["stride_bytes"] != sidecar.get("pbm_row_stride_bytes"):
        _fail("PBM_STRIDE_SIDECAR_MISMATCH")
    if sha256(pbm_bytes) != sidecar.get("pbm_sha256"): _fail("PBM_CONTENT_HASH_MISMATCH")
    if sidecar.get("rendering") != "DETERMINISTIC_1BIT_PBM_P4": _fail("UNSUPPORTED_PBM_RENDERING")
    if sidecar.get("input_visual_specification_sha256") != spec.get("specification_sha256"):
        _fail("PBM_VISUAL_SPEC_REFERENCE_MISMATCH")
    if sidecar.get("source_model_sha256") != spec.get("input_spatial_model_sha256"):
        _fail("PBM_SOURCE_MODEL_REFERENCE_MISMATCH")
    if sidecar.get("source_visual_spec_snapshot") != spec: _fail("PBM_VISUAL_SPEC_SNAPSHOT_MISMATCH")
    expected_ids = []
    for field in ("location_primitives", "edge_primitives", "measurement_primitives",
                  "qualifier_primitives", "incomplete_relationship_primitives", "context_reference_primitives"):
        expected_ids.extend(x["primitive_id"] for x in spec[field])
    if sidecar.get("primitive_ids_rendered") != expected_ids or sidecar.get("primitive_count") != len(expected_ids):
        _fail("PBM_PRIMITIVE_REGISTRY_MISMATCH")
    if sidecar.get("pixel_polarity") != {"0": "white", "1": "black"}: _fail("PBM_PIXEL_POLARITY_MISMATCH")
    return {"status": "PASS", "width": parsed["width"], "height": parsed["height"],
            "stride_bytes": parsed["stride_bytes"], "padding_bits_per_row": parsed["padding_bits_per_row"],
            "raster_bytes": len(parsed["raster"]), "primitive_count": len(expected_ids),
            "pbm_sha256": sha256(pbm_bytes), "sidecar_sha256": saved}
