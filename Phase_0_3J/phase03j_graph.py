
#!/usr/bin/env python3
"""
Phase 0.3J
Provenance-Preserving Candidate Proposition Graph

Inputs:
    phase03h_refinements.json
    phase03i_audit.json

Output:
    output/phase03j_candidate_graph.json

Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ACCEPTED_AUDIT_RESULTS = {
    "STRUCTURAL_CONSISTENCY_PASS_WITH_REVIEW_ITEMS",
    "NO_ERRORS_RECORDED",
}


class InputError(ValueError):
    pass


def load_json(path: str) -> dict:
    """Load and validate a JSON object."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise InputError(f"Cannot read {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise InputError(f"Expected a JSON object: {path}")

    return data


def canonical_hash(data: Any) -> str:
    """Stable SHA-256 for JSON-compatible data."""
    raw = json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(raw).hexdigest()


def exact_span(sentence: str, span: dict) -> bool:
    """Check whether a recorded span exactly matches its source offsets."""
    start = span.get("start")
    end = span.get("end")
    text = span.get("text")

    return (
        isinstance(start, int)
        and isinstance(end, int)
        and isinstance(text, str)
        and 0 <= start <= end <= len(sentence)
        and sentence[start:end] == text
    )


def find_qualifiers(value: Any, path: str = ""):
    """Recursively find explicitly represented qualifier structures."""
    if isinstance(value, dict):

        if (
            "operator" in value
            and (
                "source_phrase" in value
                or "numeric_threshold" in value
                or "numeric_limit" in value
            )
        ):
            yield path, value

        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            yield from find_qualifiers(child, child_path)

    elif isinstance(value, list):

        for index, child in enumerate(value):
            yield from find_qualifiers(
                child,
                f"{path}[{index}]",
            )


def validate_inputs(h: dict, audit: dict) -> None:
    """Block graph generation when the audit or input identity is invalid."""

    if h.get("phase") != "0.3H":
        raise InputError("Expected a Phase 0.3H report.")

    if audit.get("phase") != "0.3I":
        raise InputError("Expected a Phase 0.3I audit.")

    if audit.get("audit_result") not in ACCEPTED_AUDIT_RESULTS:
        raise InputError(
            "Phase 0.3I did not produce an accepted structural result."
        )

    saved_audit_hash = audit.get("audit_content_sha256")
    audit_body = dict(audit)
    audit_body.pop("audit_content_sha256", None)
    actual_audit_hash = hashlib.sha256(json.dumps(audit_body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    if not isinstance(saved_audit_hash, str) or saved_audit_hash != actual_audit_hash:
        raise InputError("Phase 0.3I audit content digest is missing or invalid.")

    checks = audit.get("checks")
    if not isinstance(checks, list) or not checks or any(not isinstance(row, dict) for row in checks):
        raise InputError("Phase 0.3I audit checks are missing or malformed.")

    severity_counts = {}
    status_counts = {}
    for row in checks:
        severity = row.get("severity")
        status = row.get("status")
        if not isinstance(severity, str) or not isinstance(status, str):
            raise InputError("Phase 0.3I check rows require severity and status strings.")
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
        status_counts[status] = status_counts.get(status, 0) + 1

    actual_errors = sum(1 for row in checks if row.get("severity") == "ERROR" or row.get("status") == "FAIL")
    actual_warnings = sum(1 for row in checks if row.get("severity") == "WARNING" or row.get("status") == "REVIEW")
    actual_info = sum(1 for row in checks if row.get("severity") == "INFO" or row.get("status") == "INFO")
    if audit.get("check_count") != len(checks):
        raise InputError("Phase 0.3I check_count disagrees with actual check rows.")
    if audit.get("severity_counts") != severity_counts or audit.get("status_counts") != status_counts:
        raise InputError("Phase 0.3I severity/status summaries disagree with actual checks.")
    if audit.get("error_count") != actual_errors or audit.get("warning_count") != actual_warnings or audit.get("info_count") != actual_info:
        raise InputError("Phase 0.3I severity counts disagree with actual checks.")
    expected_result = "STRUCTURAL_CONSISTENCY_PASS_WITH_REVIEW_ITEMS" if actual_warnings else "NO_ERRORS_RECORDED"
    if actual_errors != 0 or audit.get("audit_result") != expected_result:
        raise InputError("Phase 0.3I declared result does not match its actual checks.")


    if h.get("input_sha256") != audit.get("source_sha256"):
        raise InputError("Source corpus hashes do not match.")

    if h.get("input_sentence_count") != audit.get(
        "source_sentence_count"
    ):
        raise InputError("Source sentence counts do not match.")

    records = h.get("records")

    if not isinstance(records, list):
        raise InputError("Phase 0.3H records array is missing.")

    if len(records) != audit.get("h_record_count"):
        raise InputError("Phase 0.3H record count disagrees with audit.")

    if len(records) != h.get("input_sentence_count"):
        raise InputError("Incomplete Phase 0.3H record coverage.")

    ids = [r.get("id") for r in records]

    if any(not isinstance(x, str) or not x for x in ids):
        raise InputError("Every record must have a non-empty ID.")

    if len(ids) != len(set(ids)):
        raise InputError("Duplicate record IDs found.")


def build_graph(h: dict, audit: dict) -> dict:
    """Construct the candidate proposition graph."""

    validate_inputs(h, audit)

    records = h["records"]
    record_lookup = {r["id"]: r for r in records}

    nodes = []
    edges = []
    review_items = []

    counts = {
        "source_sentences": 0,
        "candidate_propositions": 0,
        "unsupported_sentences": 0,
        "exact_evidence_spans": 0,
        "qualifier_constraints": 0,
        "context_references": 0,
        "derived_checks": 0,
    }

    for record in records:

        sid = record["id"]
        sentence = record.get("source_sentence", "")
        status = record.get("phase03e_status")

        sentence_id = f"sentence:{sid}"

        # -------------------------------------------------
        # 1. Source sentence node
        # -------------------------------------------------

        nodes.append({
            "id": sentence_id,
            "type": "source_sentence",
            "sentence_id": sid,
            "text": sentence,
            "extraction_status": status,
        })

        counts["source_sentences"] += 1

        # -------------------------------------------------
        # 2. Candidate proposition node
        # -------------------------------------------------

        if status == "CANDIDATE_MATCH":

            prediction = (
                record.get("original_prediction_preserved") or {}
            )

            proposition = prediction.get("proposition") or {}
            predicate = proposition.get("predicate")

            if not predicate:

                review_items.append({
                    "code": "CANDIDATE_WITHOUT_PREDICATE",
                    "sentence_id": sid,
                    "message": (
                        "Candidate record has no predicate. "
                        "No proposition node was created."
                    ),
                })

            else:

                proposition_id = f"proposition:{sid}"

                nodes.append({
                    "id": proposition_id,
                    "type": "candidate_proposition",
                    "sentence_id": sid,
                    "predicate": predicate,
                    "frame_id": record.get("phase03e_frame_id"),
                    "slots": proposition.get("slots", {}),
                    "epistemic_status": (
                        "SOURCE_EXTRACTED_CANDIDATE_NOT_FACT_VERIFIED"
                    ),
                })

                edges.append({
                    "from": proposition_id,
                    "to": sentence_id,
                    "type": "EXTRACTED_FROM_SENTENCE",
                })

                counts["candidate_propositions"] += 1

                # -----------------------------------------
                # 3. Original prediction evidence
                # -----------------------------------------

                base_evidence = prediction.get("evidence", [])

                for index, span in enumerate(base_evidence):

                    if not isinstance(span, dict):
                        continue

                    if not exact_span(sentence, span):

                        review_items.append({
                            "code": "BASE_EVIDENCE_NOT_EXACT",
                            "sentence_id": sid,
                            "span_index": index,
                        })
                        continue

                    evidence_id = (
                        f"evidence:{sid}:base:{index}"
                    )

                    nodes.append({
                        "id": evidence_id,
                        "type": "source_text_span",
                        "sentence_id": sid,
                        "slot": span.get("slot"),
                        "text": span["text"],
                        "start": span["start"],
                        "end": span["end"],
                        "origin": "PHASE_0_3E_ORIGINAL_PREDICTION",
                        "exact_source_match": True,
                    })

                    edges.extend([
                        {
                            "from": proposition_id,
                            "to": evidence_id,
                            "type": "TEXT_ANCHOR_FOR_SLOT",
                        },
                        {
                            "from": sentence_id,
                            "to": evidence_id,
                            "type": "CONTAINS_EXACT_SPAN",
                        },
                    ])

                    counts["exact_evidence_spans"] += 1

                # -----------------------------------------
                # 4. Phase 0.3H refinement evidence
                # -----------------------------------------

                refinements = record.get("refinements", [])

                for ri, refinement in enumerate(refinements):

                    for si, span in enumerate(
                        refinement.get("evidence", [])
                    ):

                        if not isinstance(span, dict):
                            continue

                        if not exact_span(sentence, span):

                            review_items.append({
                                "code": "REFINEMENT_EVIDENCE_NOT_EXACT",
                                "sentence_id": sid,
                                "refinement_index": ri,
                                "span_index": si,
                            })
                            continue

                        evidence_id = (
                            f"evidence:{sid}:ref:{ri}:{si}"
                        )

                        nodes.append({
                            "id": evidence_id,
                            "type": "source_text_span",
                            "sentence_id": sid,
                            "slot": span.get("slot"),
                            "text": span["text"],
                            "start": span["start"],
                            "end": span["end"],
                            "origin": "PHASE_0_3H_REFINEMENT",
                            "exact_source_match": True,
                        })

                        edges.extend([
                            {
                                "from": proposition_id,
                                "to": evidence_id,
                                "type": "REFINEMENT_TEXT_ANCHOR",
                            },
                            {
                                "from": sentence_id,
                                "to": evidence_id,
                                "type": "CONTAINS_EXACT_SPAN",
                            },
                        ])

                        counts["exact_evidence_spans"] += 1

                    # -------------------------------------
                    # 5. Qualifier constraints
                    # -------------------------------------

                    for qpath, qualifier in find_qualifiers(
                        refinement.get("fields", {})
                    ):

                        counts["qualifier_constraints"] += 1

                        qualifier_id = (
                            f"qualifier:{sid}:{ri}:"
                            f"{counts['qualifier_constraints']}"
                        )

                        nodes.append({
                            "id": qualifier_id,
                            "type": "qualifier_constraint",
                            "sentence_id": sid,
                            "path": qpath,
                            "operator": qualifier.get("operator"),
                            "source_phrase": qualifier.get(
                                "source_phrase"
                            ),
                            "numeric_threshold": qualifier.get(
                                "numeric_threshold"
                            ),
                            "numeric_limit": qualifier.get(
                                "numeric_limit"
                            ),
                            "unit": qualifier.get("unit"),
                            "period": qualifier.get("period"),
                            "epistemic_status": (
                                "SOURCE_QUALIFIER_PRESERVED"
                            ),
                        })

                        edges.append({
                            "from": qualifier_id,
                            "to": proposition_id,
                            "type": "QUALIFIES_PROPOSITION",
                        })

                    # -------------------------------------
                    # 6. Derived numerical checks
                    # -------------------------------------

                    if refinement.get("type") == (
                        "ROUTE_COMPONENT_RELATION"
                    ):

                        check_id = f"derived_check:{sid}:{ri}"

                        nodes.append({
                            "id": check_id,
                            "type": "derived_consistency_check",
                            "sentence_id": sid,
                            "fields": refinement.get("fields", {}),
                            "epistemic_status": (
                                "DERIVED_CHECK_NOT_SOURCE_ASSERTION"
                            ),
                        })

                        edges.append({
                            "from": check_id,
                            "to": proposition_id,
                            "type": "CHECKS_NUMERIC_COMPATIBILITY",
                        })

                        counts["derived_checks"] += 1

        # -------------------------------------------------
        # 7. Unsupported sentences
        # -------------------------------------------------

        elif status == "UNSUPPORTED":

            counts["unsupported_sentences"] += 1

            review_items.append({
                "code": "UNSUPPORTED_SENTENCE_RETAINED",
                "sentence_id": sid,
                "message": (
                    "Source sentence retained without "
                    "creating a proposition."
                ),
            })

        else:

            review_items.append({
                "code": "UNKNOWN_EXTRACTION_STATUS",
                "sentence_id": sid,
                "status": status,
            })

        # -------------------------------------------------
        # 8. Context references
        # -------------------------------------------------

        for ci, context in enumerate(
            record.get("context_references", [])
        ):

            counts["context_references"] += 1

            context_id = f"context:{sid}:{ci}"
            target_id = context.get("antecedent_sentence_id")
            context_status = context.get("status")

            nodes.append({
                "id": context_id,
                "type": "context_reference",
                "sentence_id": sid,
                "reference_text": context.get("reference"),
                "status": context_status,
                "candidate_antecedent_text": context.get(
                    "candidate_antecedent"
                ),
                "candidate_antecedents": context.get(
                    "candidate_antecedents"
                ),
                "epistemic_status": (
                    "CONTEXT_LINK_NOT_GENERAL_COREFERENCE_RESOLUTION"
                ),
            })

            edges.append({
                "from": sentence_id,
                "to": context_id,
                "type": "CONTAINS_CONTEXT_REFERENCE",
            })

            if target_id and target_id in record_lookup:

                edge_type = (
                    "CANDIDATE_CONTEXT_ANTECEDENT"
                    if context_status in {
                        "RESOLVED_CONTEXTUAL_CANDIDATE",
                        "CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW",
                    }
                    else "TRACEABLE_CONTEXT_ANTECEDENT_UNRESOLVED"
                )

                edges.append({
                    "from": context_id,
                    "to": f"sentence:{target_id}",
                    "type": edge_type,
                })

            else:

                review_items.append({
                    "code": "CONTEXT_REFERENCE_HAS_NO_TARGET",
                    "sentence_id": sid,
                    "context_reference_id": context_id,
                    "message": "No antecedent target was invented.",
                })

            if context_status in {
                "UNRESOLVED_MISSING_PRIOR_CONTEXT",
                "UNRESOLVED_ATTACHMENT",
                "CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW",
            }:

                review_items.append({
                    "code": "CONTEXT_REQUIRES_REVIEW",
                    "sentence_id": sid,
                    "context_reference_id": context_id,
                    "status": context_status,
                })

    # -----------------------------------------------------
    # 9. Preserve Phase 0.3I review findings
    # -----------------------------------------------------

    for check in audit.get("checks", []):

        if check.get("severity") in {
            "WARNING", "ERROR", "INFO"
        }:

            review_items.append({
                "code": check.get("code"),
                "sentence_id": check.get("sentence_id"),
                "severity": check.get("severity"),
                "message": check.get("message"),
                "details": check.get("details", {}),
                "origin": "PHASE_0_3I_AUDIT",
            })

    # -----------------------------------------------------
    # 10. Final graph
    # -----------------------------------------------------

    graph = {
        "phase": "0.3J",
        "implementation": (
            "deterministic_provenance_preserving_candidate_graph"
        ),
        "schema_version": "0.3J-1",

        "source_corpus_sha256": h["input_sha256"],

        "input_phase03i_audit_result": audit["audit_result"],

        "nodes": nodes,
        "edges": edges,
        "review_items": review_items,

        "summary": {
            **counts,
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "total_review_items": len(review_items),
        },

        "interpretation_limits": [
            "Candidate propositions are not verified facts.",
            "Exact evidence spans prove textual anchoring, not semantic correctness.",
            "Context edges preserve candidate or unresolved status.",
            "Unsupported sentences are not promoted into propositions.",
            "Derived arithmetic checks are not source assertions.",
            "No natural-image encoding or compression is performed.",
        ],

        "natural_image_connection": (
            "Typed proposition nodes, qualifier constraints, and "
            "provenance edges form a text-side semantic structure. "
            "In a later phase, these structures may constrain the "
            "assignment of semantic landmarks and paths to patterns "
            "in natural images. This phase does not perform that mapping."
        ),
    }

    graph["graph_sha256"] = canonical_hash(graph)

    return graph


def main():

    parser = argparse.ArgumentParser(
        description="Build the Phase 0.3J proposition graph."
    )

    parser.add_argument(
        "--h-report",
        required=True,
        help="Path to phase03h_refinements.json",
    )

    parser.add_argument(
        "--i-audit",
        required=True,
        help="Path to phase03i_audit.json",
    )

    parser.add_argument(
        "--output",
        default="output/phase03j_candidate_graph.json",
    )

    args = parser.parse_args()

    try:

        h = load_json(args.h_report)
        audit = load_json(args.i_audit)

        graph = build_graph(h, audit)

        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)

        output.write_text(
            json.dumps(graph, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        print(json.dumps({
            "phase": "0.3J",
            "result": "GRAPH_BUILT",
            "output": str(output),
            **graph["summary"],
            "graph_sha256": graph["graph_sha256"],
        }, indent=2, ensure_ascii=False))

        return 0

    except InputError as exc:

        print(f"INPUT ERROR: {exc}")
        return 2

    except Exception as exc:

        print(f"UNEXPECTED ERROR: {type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
