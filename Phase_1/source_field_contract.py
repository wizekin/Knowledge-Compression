"""Deterministic field-preservation contracts for machine-readable sources."""
from __future__ import annotations


class ContractError(ValueError):
    pass


def pointer_get(document, pointer):
    if pointer == "":
        return document
    if not isinstance(pointer, str) or not pointer.startswith("/"):
        raise ContractError(f"invalid JSON Pointer: {pointer!r}")
    value = document
    for raw in pointer[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        try:
            if isinstance(value, list):
                if token == "-" or not token.isdigit():
                    raise KeyError(token)
                value = value[int(token)]
            elif isinstance(value, dict):
                value = value[token]
            else:
                raise KeyError(token)
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise KeyError(pointer) from exc
    return value


def typed_value(value):
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "boolean", "value": value}
    if isinstance(value, int):
        return {"type": "integer", "value": value}
    if isinstance(value, str):
        return {"type": "string", "value": value}
    raise ContractError(f"unsupported source primitive: {type(value).__name__}")


def validate_field_contract(source, canonical_projection, contract):
    """Compare every declared field with its target; missing fields need explicit state."""
    if contract.get("contract_version") != "1.0.0":
        raise ContractError("unsupported contract version")
    fields, mappings = contract.get("source_fields"), contract.get("mappings")
    if not isinstance(fields, list) or not isinstance(mappings, list):
        raise ContractError("source_fields and mappings must be arrays")
    ids = [row.get("id") for row in fields]
    mapped = [row.get("source_field_id") for row in mappings]
    if len(ids) != len(set(ids)) or len(mapped) != len(set(mapped)) or set(ids) != set(mapped):
        raise ContractError("each declared source field must have exactly one mapping")
    results = []
    for mapping in mappings:
        source_field = next(row for row in fields if row["id"] == mapping["source_field_id"])
        source_pointer, target_pointer = source_field["source_pointer"], mapping["canonical_pointer"]
        try:
            value = pointer_get(source, source_pointer)
            present = True
        except KeyError:
            value, present = None, False
        try:
            target = pointer_get(canonical_projection, target_pointer)
        except KeyError as exc:
            raise ContractError(f"canonical target missing: {target_pointer}") from exc
        transform = mapping.get("transform")
        if not present:
            state = mapping.get("missing_state")
            if state not in ("unknown", "unresolved", "unsupported", "explicit_empty"):
                raise ContractError(f"missing field {source_field['id']} needs explicit missing_state")
            passed = target == {"state": state}
            detail = f"missing source field represented as {state}"
            applied = "explicit_missing_state"
        elif transform == "identity":
            passed, detail, applied = target == value, "exact JSON value comparison", transform
        elif transform == "typed_value":
            passed, detail, applied = target == typed_value(value), "exact typed-value comparison", transform
        elif transform == "stateful_typed_value":
            passed = target == {"state": "present", "value": typed_value(value)}
            detail, applied = "exact present-state and typed-value comparison", transform
        else:
            raise ContractError(f"unsupported transform: {transform!r}")
        results.append({
            "source_field_id": source_field["id"],
            "source_pointer": source_pointer,
            "canonical_pointer": target_pointer,
            "transform": applied,
            "passed": bool(passed),
            "detail": detail,
        })
    return {
        "contract_version": contract["contract_version"],
        "total": len(results),
        "passed": sum(row["passed"] for row in results),
        "all_passed": all(row["passed"] for row in results),
        "results": results,
        "classification": "DECLARED_FIELD_PRESERVATION_ONLY",
    }
