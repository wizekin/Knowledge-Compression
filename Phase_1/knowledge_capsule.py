"""Main Phase 1 canonical Knowledge Capsule parser, validator and deterministic serializer.

Standard-library only. Structural validity is not factual verification.
"""
from __future__ import annotations
import re
import copy
import json
from pathlib import Path
from typing import Any

SUPPORTED_VERSION = "1.0.0"
FORMAT = "KC-KNOWLEDGE-CAPSULE"
RECORD_COLLECTIONS = {
    "sources": ("SOURCE", "SOURCE"),
    "entities": ("ENTITY", "ENTITY"),
    "predicates": ("PREDICATE", "PREDICATE"),
    "claims": ("CLAIM", "CLAIM"),
    "evidence": ("EVIDENCE", "EVIDENCE"),
    "excerpts": ("EXCERPT", "EXCERPT"),
    "contexts": ("CONTEXT", "CONTEXT"),
    "patterns": ("PATTERN", "PATTERN"),
    "visual_bindings": ("VISUAL_BINDING", "VISUAL_BINDING"),
}
NAMESPACES = {
    "SOURCE": "sources", "ENTITY": "entities", "PREDICATE": "predicates",
    "CLAIM": "claims", "EVIDENCE": "evidence", "EXCERPT": "excerpts",
    "CONTEXT": "contexts", "PATTERN": "patterns", "VISUAL_BINDING": "visual_bindings",
}

class ValidationError(ValueError):
    def __init__(self, code: str, path: str, message: str):
        self.code, self.path, self.message = code, path, message
        super().__init__(f"{code} at {path}: {message}")

def _fail(code: str, path: str, message: str):
    raise ValidationError(code, path, message)

def _pairs_no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            _fail("JSON_DUPLICATE_KEY", "$", f"duplicate object key {key!r}")
        out[key] = value
    return out

def parse_json(data: str | bytes) -> dict:
    try:
        obj = json.loads(data, object_pairs_hook=_pairs_no_duplicates,
                         parse_constant=lambda x: _fail("JSON_INVALID_NUMBER", "$", x))
    except ValidationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        _fail("JSON_INVALID", "$", str(exc))
    if not isinstance(obj, dict):
        _fail("ROOT_NOT_OBJECT", "$", "capsule root must be an object")
    return obj

def canonical_bytes(obj: dict) -> bytes:
    # Decimal quantities are strings in the schema, never binary floats.
    def reject_float(value, path="$"):
        if isinstance(value, float):
            _fail("FLOAT_NOT_CANONICAL", path, "encode decimal values as typed base-10 strings")
        if isinstance(value, dict):
            for key, item in value.items():
                if not isinstance(key, str):
                    _fail("NONSTRING_OBJECT_KEY", path, "object keys must be strings")
                reject_float(item, path + "." + key)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                reject_float(item, f"{path}[{i}]")
    reject_float(obj)
    try:
        return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        _fail("CANONICAL_SERIALIZATION_ERROR", "$", str(exc))

def _object(value, path):
    if not isinstance(value, dict):
        _fail("EXPECTED_OBJECT", path, "expected object")
def _allowed_keys(value, allowed, path):
    extra=set(value)-set(allowed)
    if extra: _fail("UNKNOWN_FIELD",path,f"unexpected fields: {sorted(extra)!r}")
def _array(value, path):
    if not isinstance(value, list):
        _fail("EXPECTED_ARRAY", path, "expected array")
def _nonempty_string(value, path):
    if not isinstance(value, str) or not value:
        _fail("EXPECTED_NONEMPTY_STRING", path, "expected non-empty string")
def _unique_records(records, collection, namespace):
    _array(records, f"$.records.{collection}")
    index = {}
    for i, record in enumerate(records):
        path = f"$.records.{collection}[{i}]"
        _object(record, path)
        rid = record.get("id")
        _nonempty_string(rid, path + ".id")
        if rid in index:
            _fail("DUPLICATE_ID", path + ".id", f"duplicate {namespace} ID {rid!r}")
        if record.get("record_type") != namespace:
            _fail("RECORD_TYPE_MISMATCH", path + ".record_type", f"expected {namespace}")
        index[rid] = record
    return index

def _validate_value(value, path, indexes):
    _object(value, path)
    kind = value.get("type")
    if not isinstance(kind, str):
        _fail("UNKNOWN_VALUE_TYPE", path + ".type", "typed value type must be a string")
    allowed={
      "reference":{"type","target_namespace","target_id"},
      "string":{"type","value"},"integer":{"type","value"},"decimal":{"type","value"},
      "boolean":{"type","value"},"null":{"type"},"quantity":{"type","amount","unit","approximate","operator"},
      "date":{"type","value","precision"},"date_range":{"type","start","end"},
      "polarity":{"type","value"},"modality":{"type","value"},"uncertainty":{"type","kind","value"},
      "scope":{"type","kind","value"},"array":{"type","items"},"object":{"type","entries"}
    }
    if kind in allowed: _allowed_keys(value,allowed[kind],path)
    if kind == "reference":
        ns, target = value.get("target_namespace"), value.get("target_id")
        if not isinstance(ns, str) or ns not in NAMESPACES:
            _fail("UNKNOWN_REFERENCE_NAMESPACE", path + ".target_namespace", str(ns))
        _nonempty_string(target, path + ".target_id")
        if target not in indexes[ns]:
            _fail("UNRESOLVED_REFERENCE", path, f"{ns} reference {target!r} does not resolve")
    elif kind == "string":
        if not isinstance(value.get("value"), str): _fail("INVALID_TYPED_VALUE", path, "string value required")
    elif kind == "integer":
        if isinstance(value.get("value"), bool) or not isinstance(value.get("value"), int):
            _fail("INVALID_TYPED_VALUE", path, "integer value required")
    elif kind == "decimal":
        # Canonical decimal is a base-10 string, avoiding float ambiguity.
        v=value.get("value")
        import re
        if not isinstance(v, str) or not re.fullmatch(r"(?:0(?:\.[0-9]*[1-9])?|-?[1-9][0-9]*(?:\.[0-9]*[1-9])?)", v):
            _fail("INVALID_TYPED_VALUE", path, "decimal value must be a normalized base-10 string without redundant trailing zeros or negative zero")
    elif kind == "boolean":
        if not isinstance(value.get("value"), bool): _fail("INVALID_TYPED_VALUE", path, "boolean value required")
    elif kind == "null":
        pass
    elif kind == "quantity":
        amount=value.get("amount")
        if not isinstance(amount, dict) or amount.get("type") not in ("integer","decimal"):
            _fail("INVALID_QUANTITY", path + ".amount", "quantity amount must be integer or decimal")
        _validate_value(amount, path + ".amount", indexes)
        _nonempty_string(value.get("unit"), path + ".unit")
        if not isinstance(value.get("approximate", False), bool):
            _fail("INVALID_QUANTITY", path + ".approximate", "approximate must be boolean")
        if value.get("operator") not in (None,"exact","approximately","at_least","at_most","less_than","greater_than","range"):
            _fail("INVALID_QUANTITY", path + ".operator", "unsupported quantity operator")
    elif kind == "date":
        v=value.get("value")
        if not isinstance(v,str) or len(v) not in (4,7,10):
            _fail("INVALID_DATE", path + ".value", "date must use YYYY, YYYY-MM, or YYYY-MM-DD")
        import re, datetime
        if not re.fullmatch(r"[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?",v):
            _fail("INVALID_DATE", path + ".value", "invalid date precision syntax")
        expected={4:"year",7:"month",10:"day"}[len(v)]
        if value.get("precision", expected) != expected:
            _fail("INVALID_DATE", path + ".precision", "precision must match date string")
        try:
            if len(v)==7:
                year,month=map(int,v.split("-"))
                if not 1 <= month <= 12 or year < 1: raise ValueError
            elif len(v)==10:
                datetime.date.fromisoformat(v)
            elif int(v) < 1: raise ValueError
        except ValueError:
            _fail("INVALID_DATE", path + ".value", "date is not a valid calendar date")
    elif kind == "date_range":
        _validate_value({"type":"date","value":value.get("start")},path+".start",indexes)
        _validate_value({"type":"date","value":value.get("end")},path+".end",indexes)
        if value.get("start") > value.get("end"):
            _fail("INVALID_DATE_RANGE",path,"start date must not follow end date")
    elif kind == "polarity":
        if value.get("value") not in ("positive","negative","both","unspecified"):
            _fail("INVALID_POLARITY",path+".value","unsupported polarity value")
    elif kind == "modality":
        if value.get("value") not in ("asserted","possible","probable","necessary","required","planned","intended","conditional","counterfactual","unspecified"):
            _fail("INVALID_MODALITY",path+".value","unsupported modality value")
    elif kind == "uncertainty":
        if value.get("kind") not in ("qualitative","probability","interval","confidence","epistemic"):
            _fail("INVALID_UNCERTAINTY",path+".kind","unsupported uncertainty kind")
        if "value" in value: _validate_value(value["value"],path+".value",indexes)
    elif kind == "scope":
        if value.get("kind") not in ("temporal","geographic","epistemic","source","project","population","process","other"):
            _fail("INVALID_SCOPE",path+".kind","unsupported scope kind")
        _nonempty_string(value.get("value"),path+".value")
    elif kind == "array":
        _array(value.get("items"), path + ".items")
        for i,item in enumerate(value["items"]): _validate_value(item,f"{path}.items[{i}]",indexes)
    elif kind == "object":
        _array(value.get("entries"), path + ".entries")
        seen=set()
        for i,entry in enumerate(value["entries"]):
            p=f"{path}.entries[{i}]"; _object(entry,p); key=entry.get("key")
            _nonempty_string(key,p+".key")
            if key in seen: _fail("DUPLICATE_TYPED_KEY",p+".key",key)
            seen.add(key); _validate_value(entry.get("value"),p+".value",indexes)
    else:
        _fail("UNKNOWN_VALUE_TYPE", path + ".type", f"unsupported typed value {kind!r}")

def _validate_stateful(value, path, allowed):
    _object(value,path)
    state=value.get("state")
    if not isinstance(state, str) or state not in allowed:
        _fail("INVALID_STATE",path+".state",f"expected one of {sorted(allowed)}")
    if state=="present" and "value" not in value:
        _fail("MISSING_STATE_VALUE",path,"present state requires value")
    if state!="present" and "value" in value:
        _fail("UNEXPECTED_STATE_VALUE",path,"non-present state must not carry a value")

def validate_capsule(obj: dict) -> dict:
    _object(obj,"$")
    def reject_floats(value, path="$", seen=None):
        if isinstance(value, float):
            _fail("FLOAT_NOT_CANONICAL", path, "decimal values must use typed base-10 strings")
        if isinstance(value, dict):
            for key, child in value.items():
                if not isinstance(key, str): _fail("NONSTRING_OBJECT_KEY", path, "object keys must be strings")
                reject_floats(child, path + "." + key)
        elif isinstance(value, list):
            for index, child in enumerate(value): reject_floats(child, f"{path}[{index}]")
    reject_floats(obj)
    _allowed_keys(obj,{"format","schema_version","metadata","records","migration"},"$")
    if obj.get("format") != FORMAT: _fail("UNSUPPORTED_FORMAT","$.format","unsupported capsule format")
    if obj.get("schema_version") != SUPPORTED_VERSION:
        _fail("UNSUPPORTED_VERSION","$.schema_version",f"supported version is {SUPPORTED_VERSION}")
    _object(obj.get("metadata"),"$.metadata")
    records=obj.get("records"); _object(records,"$.records")
    _allowed_keys(records,set(RECORD_COLLECTIONS),"$.records")
    if "migration" in obj: _object(obj["migration"],"$.migration")
    indexes={}
    for collection,(namespace,_) in RECORD_COLLECTIONS.items():
        if collection not in records: _fail("MISSING_COLLECTION",f"$.records.{collection}","collection required")
        indexes[namespace]=_unique_records(records[collection],collection,namespace)
    # SOURCE, ENTITY, PREDICATE and EXCERPT have stable IDs; payload-specific metadata is preserved.
    source_fields = {"id","record_type","snapshot_sha256","snapshot_size_bytes","accessed_date","identity","capture_scope","capture_kind","capture_note","captured_excerpt","evidence_notes_sha256","locator_scope","publication_date","publisher","publisher_type","relationship_to_project","source_role","title","url"}
    entity_fields = {"id","record_type","entity_type","label","surface_aliases","kind","aliases","description","name"}
    for sid, source in indexes["SOURCE"].items():
        _allowed_keys(source, source_fields, f"$.records.sources[{sid}]")
        if "snapshot_sha256" in source and (not isinstance(source["snapshot_sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", source["snapshot_sha256"])):
            _fail("INVALID_SNAPSHOT_DIGEST", f"$.records.sources[{sid}].snapshot_sha256", "expected lowercase SHA-256 hex")
        if "snapshot_size_bytes" in source and (type(source["snapshot_size_bytes"]) is not int or source["snapshot_size_bytes"] < 0):
            _fail("INVALID_SNAPSHOT_SIZE", f"$.records.sources[{sid}].snapshot_size_bytes", "expected non-negative integer")
    for eid, entity in indexes["ENTITY"].items():
        _allowed_keys(entity, entity_fields, f"$.records.entities[{eid}]")
        if "surface_aliases" in entity:
            _array(entity["surface_aliases"], f"$.records.entities[{eid}].surface_aliases")
            for i, alias in enumerate(entity["surface_aliases"]):
                _nonempty_string(alias, f"$.records.entities[{eid}].surface_aliases[{i}]")

    for pid, p in indexes["PREDICATE"].items():
        roles = p.get("ordered_roles")
        _array(roles, f"$.records.predicates[{pid}].ordered_roles")
        if not roles:
            _fail("EMPTY_ROLE_LIST", f"$.records.predicates[{pid}].ordered_roles", "predicate needs at least one role")
        if any(not isinstance(role, str) or not role for role in roles):
            _fail("INVALID_ROLE_LIST", f"$.records.predicates[{pid}].ordered_roles", "roles must be unique non-empty strings")
        if len(set(roles)) != len(roles):
            _fail("INVALID_ROLE_LIST", f"$.records.predicates[{pid}].ordered_roles", "roles must be unique non-empty strings")
        role_types = p.get("role_types")
        _object(role_types, f"$.records.predicates[{pid}].role_types")
        if set(role_types) != set(roles) or any(
            not isinstance(value_type, str)
            or (value_type not in NAMESPACES and value_type not in {"string", "integer", "decimal", "boolean", "null", "ANY"})
            for value_type in role_types.values()
        ):
            _fail("INVALID_ROLE_TYPES", f"$.records.predicates[{pid}].role_types",
                  "role_types must declare one supported namespace/value type for every ordered role")
    for cid,c in indexes["CLAIM"].items():
        p=f"$.records.claims[{cid}]"
        pred=c.get("predicate_ref")
        _nonempty_string(pred, p+".predicate_ref")
        if pred not in indexes["PREDICATE"]: _fail("UNRESOLVED_REFERENCE",p+".predicate_ref",f"predicate {pred!r} does not resolve")
        roles=indexes["PREDICATE"][pred]["ordered_roles"]
        role_types = indexes["PREDICATE"][pred]["role_types"]
        args=c.get("arguments"); _array(args,p+".arguments")
        got=[]
        for i,arg in enumerate(args):
            ap=f"{p}.arguments[{i}]"; _object(arg,ap)
            _allowed_keys(arg, {"role", "ordinal", "value"}, ap)
            _nonempty_string(arg.get("role"),ap+".role")
            if type(arg.get("ordinal")) is not int or arg.get("ordinal") != i: _fail("INVALID_ROLE_ORDER",ap+".ordinal",f"expected integer ordinal {i}")
            got.append(arg["role"])
            if "value" not in arg: _fail("MISSING_ARGUMENT_VALUE",ap+".value","argument value required")
            _validate_value(arg["value"],ap+".value",indexes)
            expected_type = role_types.get(arg["role"], "ANY")

            actual_value = arg["value"]
            actual_type = actual_value.get("target_namespace") if actual_value.get("type") == "reference" else actual_value.get("type")
            if expected_type != "ANY" and actual_type != expected_type:
                _fail("ROLE_VALUE_TYPE_MISMATCH", ap + ".value", f"role {arg['role']!r} expects {expected_type}, got {actual_type}")
        if got != roles: _fail("INVALID_ROLE_ORDER",p+".arguments",f"expected roles {roles!r}, got {got!r}")
        ctx=c.get("context_ref")
        _nonempty_string(ctx, p+".context_ref")
        if ctx not in indexes["CONTEXT"]: _fail("UNRESOLVED_REFERENCE",p+".context_ref",f"context {ctx!r} does not resolve")
        evs=c.get("evidence_refs"); _array(evs,p+".evidence_refs")
        for i, evidence_ref in enumerate(evs): _nonempty_string(evidence_ref, f"{p}.evidence_refs[{i}]")
        if len(evs)!=len(set(evs)): _fail("DUPLICATE_REFERENCE",p+".evidence_refs","duplicate evidence reference")
        for i,eid in enumerate(evs):
            if eid not in indexes["EVIDENCE"]: _fail("UNRESOLVED_REFERENCE",f"{p}.evidence_refs[{i}]",f"evidence {eid!r} does not resolve")
        qs=c.get("qualifiers"); _array(qs,p+".qualifiers")
        qkeys=[]
        for i,q in enumerate(qs):
            qp=f"{p}.qualifiers[{i}]"; _object(q,qp)
            _nonempty_string(q.get("key"),qp+".key"); qkeys.append(q["key"])
            _validate_stateful(q,qp,{"present","explicit_empty","unknown","unresolved","unsupported"})
            if q.get("state")=="present": _validate_value(q["value"],qp+".value",indexes)
        if len(qkeys)!=len(set(qkeys)): _fail("DUPLICATE_QUALIFIER",p+".qualifiers","qualifier keys must be unique")
        for dimension in ("polarity","modality","uncertainty"):
            if dimension in c: _validate_stateful(c[dimension],p+"."+dimension,{"present","explicit_empty","unknown","unresolved","unsupported"})
            if c.get(dimension,{}).get("state")=="present":
                _validate_value(c[dimension]["value"],p+"."+dimension+".value",indexes)
    for eid,e in indexes["EVIDENCE"].items():
        p=f"$.records.evidence[{eid}]"
        _nonempty_string(e.get("source_id"), p+".source_id")
        if e.get("source_id") not in indexes["SOURCE"]: _fail("UNRESOLVED_REFERENCE",p+".source_id","source does not resolve")
        _nonempty_string(e.get("excerpt_ref"), p+".excerpt_ref")
        if e.get("excerpt_ref") not in indexes["EXCERPT"]: _fail("UNRESOLVED_REFERENCE",p+".excerpt_ref","excerpt does not resolve")
        if not isinstance(e.get("stance"), str) or e.get("stance") not in ("supports","contradicts","mentions","neutral","unknown"):
            _fail("INVALID_EVIDENCE_STANCE",p+".stance","unsupported evidence stance")
        excerpt=indexes["EXCERPT"][e["excerpt_ref"]]
        if excerpt.get("source_id") != e["source_id"]:
            _fail("EVIDENCE_SOURCE_MISMATCH",p,"evidence and excerpt must identify the same source")
    for xid,x in indexes["EXCERPT"].items():
        if x.get("source_id") not in indexes["SOURCE"]: _fail("UNRESOLVED_REFERENCE",f"$.records.excerpts[{xid}].source_id","source does not resolve")
    for cid,c in indexes["CONTEXT"].items():
        p=f"$.records.contexts[{cid}]"
        for field,ns in (("source_refs","SOURCE"),("claim_refs","CLAIM")):
            refs=c.get(field); _array(refs,p+"."+field)
            for i, rid in enumerate(refs): _nonempty_string(rid, f"{p}.{field}[{i}]")
            if len(refs)!=len(set(refs)): _fail("DUPLICATE_REFERENCE",p+"."+field,"duplicate context reference")
            for i,rid in enumerate(refs):
                if rid not in indexes[ns]: _fail("UNRESOLVED_REFERENCE",f"{p}.{field}[{i}]",f"{ns} reference {rid!r} does not resolve")
    for context_id, context in indexes["CONTEXT"].items():
        for claim_id in context.get("claim_refs", []):
            if indexes["CLAIM"][claim_id].get("context_ref") != context_id:
                _fail("CONTEXT_MEMBERSHIP_MISMATCH", f"$.records.contexts[{context_id}].claim_refs",
                      f"claim {claim_id!r} points to a different context")

    for claim_id, claim in indexes["CLAIM"].items():
        context_id=claim["context_ref"]
        if claim_id not in indexes["CONTEXT"][context_id]["claim_refs"]:
            _fail("CONTEXT_MEMBERSHIP_MISMATCH",f"$.records.claims[{claim_id}].context_ref","claim is not listed in its context")
    for context_id, context in indexes["CONTEXT"].items():
        for claim_id in context["claim_refs"]:
            if indexes["CLAIM"][claim_id]["context_ref"] != context_id:
                _fail("CONTEXT_MEMBERSHIP_MISMATCH",f"$.records.contexts[{context_id}].claim_refs","claim points to a different context")
    for pattern_id, pattern in indexes["PATTERN"].items():
        p=f"$.records.patterns[{pattern_id}]"
        if pattern.get("status") not in ("proposed", "validated", "rejected"):
            _fail("INVALID_PATTERN_STATUS", p + ".status", "unsupported pattern status")
        members=pattern.get("member_claim_refs")
        _array(members, p + ".member_claim_refs")
        for i, ref in enumerate(members): _nonempty_string(ref, f"{p}.member_claim_refs[{i}]")
        if len(members) != len(set(members)):
            _fail("DUPLICATE_REFERENCE", p + ".member_claim_refs", "duplicate member claim")
        for ref in members:
            if ref not in indexes["CLAIM"]:
                _fail("UNRESOLVED_REFERENCE", p + ".member_claim_refs", f"claim {ref!r} missing")
        if pattern.get("status") == "validated":
            validation=pattern.get("validation")
            _object(validation, p + ".validation")
            required=("exact_reconstruction", "held_out_test", "full_cost_measured")
            if any(validation.get(key) is not True for key in required):
                _fail("PATTERN_VALIDATION_INCOMPLETE", p + ".validation",
                      "validated pattern requires exact reconstruction, held-out test and full-cost measurement")
    for binding_id, binding in indexes["VISUAL_BINDING"].items():
        p=f"$.records.visual_bindings[{binding_id}]"
        ns, target=binding.get("target_namespace"), binding.get("target_id")
        if not isinstance(ns, str) or ns not in ("ENTITY", "PREDICATE", "CLAIM", "PATTERN"):
            _fail("INVALID_VISUAL_TARGET", p + ".target_namespace", "unsupported target namespace")
        _nonempty_string(target, p + ".target_id")
        if target not in indexes[ns]:
            _fail("UNRESOLVED_REFERENCE", p + ".target_id", "visual target does not resolve")
        for field in ("symbol_id", "grammar_version", "decoder_id"):
            _nonempty_string(binding.get(field), p + "." + field)
    # Preserve claim identity: no canonical-key deduplication or contradiction merging.
    return {"valid":True,"classification":"STRUCTURAL_VALIDITY_ONLY","schema_version":SUPPORTED_VERSION,"counts":{k:len(records[k]) for k in RECORD_COLLECTIONS}}

def load_capsule(path: str | Path) -> dict:
    return validate_capsule(parse_json(Path(path).read_bytes()))


def migrate_03s_capsule(old: dict) -> dict:
    """Preserve all 0.3S.1 payloads while extending the envelope to 1.0.0."""
    if old.get("format") != "KC-CANONICAL-CAPSULE" or old.get("schema_version") != "0.3S.1":
        _fail("UNSUPPORTED_MIGRATION_SOURCE", "$", "only a 0.3S.1 capsule is accepted")
    expected={"sources","entities","predicates","claims","evidence","excerpts","contexts"}
    if set(old.get("records",{})) != expected:
        _fail("MIGRATION_COLLECTION_MISMATCH", "$.records", "unexpected legacy collection set")
    records=copy.deepcopy(old["records"])
    claims_by_predicate = {}
    for claim in records["claims"]:
        claims_by_predicate.setdefault(claim.get("predicate_ref"), []).append(claim)
    for predicate in records["predicates"]:
        roles = predicate.get("ordered_roles", [])
        existing = predicate.get("role_types")
        if isinstance(existing, dict) and set(existing) == set(roles):
            continue
        inferred = {}
        for role in roles:
            observed = set()
            for claim in claims_by_predicate.get(predicate.get("id"), []):
                for argument in claim.get("arguments", []):
                    if isinstance(argument, dict) and argument.get("role") == role:
                        value = argument.get("value", {})
                        if isinstance(value, dict):
                            observed.add(value.get("target_namespace") if value.get("type") == "reference" else value.get("type"))
            inferred[role] = next(iter(observed)) if len(observed) == 1 else "ANY"
        predicate["role_types"] = inferred
    records["patterns"]=[]
    records["visual_bindings"]=[]
    migration=dict(old.get("migration",{}))
    migration["architecture_upgrade"]={
        "from_schema":"0.3S.1",
        "to_schema":SUPPORTED_VERSION,
        "policy":"preserve_existing_record_payloads_and_ids; add_explicit_inferred_role_types; append_empty_optional_collections",
        "preserved_collections":sorted(expected),
        "added_empty_collections":["patterns","visual_bindings"],
    }
    result={
        "format":FORMAT,
        "schema_version":SUPPORTED_VERSION,
        "metadata":dict(old["metadata"]),
        "records":records,
        "migration":migration,
    }
    validate_capsule(result)
    return result
