
#!/usr/bin/env python3
"""
Phase 0.3K — Candidate Graph Validation

Validates the structural and provenance integrity of a Phase 0.3J graph.

Input:
    phase03j_candidate_graph.json

Outputs:
    output/phase03k_validation.json
    output/phase03k_report.md

Python: 3.10+
Dependencies: standard library only.

This program does not verify factual truth or general semantic correctness.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


ALLOWED_EDGE_TYPES = {
    "EXTRACTED_FROM_SENTENCE",
    "TEXT_ANCHOR_FOR_SLOT",
    "REFINEMENT_TEXT_ANCHOR",
    "CONTAINS_EXACT_SPAN",
    "QUALIFIES_PROPOSITION",
    "CHECKS_NUMERIC_COMPATIBILITY",
    "CONTAINS_CONTEXT_REFERENCE",
    "CANDIDATE_CONTEXT_ANTECEDENT",
    "TRACEABLE_CONTEXT_ANTECEDENT_UNRESOLVED",
}

ALLOWED_QUALIFIERS = {
    "APPROX",
    "GT",
    "GTE",
    "LT",
    "LTE",
    "STARTING_FROM",
    "END_OF_YEAR",
    "MID_YEAR",
    "CONDITION",
}

EXPECTED_NODE_TYPES = {
    "source_sentence",
    "candidate_proposition",
    "source_text_span",
    "qualifier_constraint",
    "context_reference",
    "derived_consistency_check",
}

EXPECTED_EDGE_ENDPOINTS = {
    "EXTRACTED_FROM_SENTENCE":
        ("candidate_proposition", "source_sentence"),

    "TEXT_ANCHOR_FOR_SLOT":
        ("candidate_proposition", "source_text_span"),

    "REFINEMENT_TEXT_ANCHOR":
        ("candidate_proposition", "source_text_span"),

    "CONTAINS_EXACT_SPAN":
        ("source_sentence", "source_text_span"),

    "QUALIFIES_PROPOSITION":
        ("qualifier_constraint", "candidate_proposition"),

    "CHECKS_NUMERIC_COMPATIBILITY":
        ("derived_consistency_check", "candidate_proposition"),

    "CONTAINS_CONTEXT_REFERENCE":
        ("source_sentence", "context_reference"),

    "CANDIDATE_CONTEXT_ANTECEDENT":
        ("context_reference", "source_sentence"),

    "TRACEABLE_CONTEXT_ANTECEDENT_UNRESOLVED":
        ("context_reference", "source_sentence"),
}


def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        value = json.load(handle)

    if not isinstance(value, dict):
        raise ValueError("Input must be a JSON object.")

    return value


def canonical_hash(value: Any) -> str:
    raw = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(raw).hexdigest()


class GraphValidator:

    def __init__(self, graph: dict):
        self.graph = graph
        self.errors = []
        self.warnings = []
        self.information = []

        self.nodes = graph.get("nodes", [])
        self.edges = graph.get("edges", [])

        self.node_map = {}
        self.edge_counts = Counter()
        self.node_counts = Counter()

    def error(self, code: str, message: str, **details):
        self.errors.append({
            "code": code,
            "message": message,
            "details": details,
        })

    def warning(self, code: str, message: str, **details):
        self.warnings.append({
            "code": code,
            "message": message,
            "details": details,
        })

    def info(self, code: str, message: str, **details):
        self.information.append({
            "code": code,
            "message": message,
            "details": details,
        })

    def validate_header(self):
        if self.graph.get("phase") != "0.3J":
            self.error(
                "WRONG_INPUT_PHASE",
                "Expected a Phase 0.3J graph.",
            )

        if self.graph.get("schema_version") != "0.3J-1":
            self.error(
                "UNEXPECTED_SCHEMA_VERSION",
                "Graph schema version is not 0.3J-1.",
                actual=self.graph.get("schema_version"),
            )

        if not isinstance(self.nodes, list):
            self.error("INVALID_NODES", "Nodes must be an array.")
            self.nodes = []

        if not isinstance(self.edges, list):
            self.error("INVALID_EDGES", "Edges must be an array.")
            self.edges = []

        if not isinstance(self.graph.get("review_items"), list):
            self.error(
                "INVALID_REVIEW_ITEMS",
                "review_items must be an array.",
            )

    def validate_node_ids(self):
        for index, node in enumerate(self.nodes):

            if not isinstance(node, dict):
                self.error(
                    "INVALID_NODE",
                    "Node must be an object.",
                    index=index,
                )
                continue

            node_id = node.get("id")
            node_type = node.get("type")

            if not isinstance(node_id, str) or not node_id:
                self.error(
                    "INVALID_NODE_ID",
                    "Node ID must be a non-empty string.",
                    index=index,
                )
                continue

            if node_id in self.node_map:
                self.error(
                    "DUPLICATE_NODE_ID",
                    "Duplicate node ID.",
                    node_id=node_id,
                )
                continue

            self.node_map[node_id] = node
            self.node_counts[node_type] += 1

            if node_type not in EXPECTED_NODE_TYPES:
                self.warning(
                    "UNKNOWN_NODE_TYPE",
                    "Node type is not part of the Phase 0.3J schema.",
                    node_id=node_id,
                    node_type=node_type,
                )

    def validate_edges(self):

        for index, edge in enumerate(self.edges):

            if not isinstance(edge, dict):
                self.error(
                    "INVALID_EDGE",
                    "Edge must be an object.",
                    index=index,
                )
                continue

            source_id = edge.get("from")
            target_id = edge.get("to")
            edge_type = edge.get("type")

            self.edge_counts[edge_type] += 1

            source = self.node_map.get(source_id)
            target = self.node_map.get(target_id)

            if source is None or target is None:
                self.error(
                    "MISSING_EDGE_ENDPOINT",
                    "Edge references a node that does not exist.",
                    index=index,
                    source=source_id,
                    target=target_id,
                )
                continue

            if edge_type not in ALLOWED_EDGE_TYPES:
                self.warning(
                    "UNKNOWN_EDGE_TYPE",
                    "Edge type is not part of the Phase 0.3J schema.",
                    index=index,
                    edge_type=edge_type,
                )
                continue

            expected = EXPECTED_EDGE_ENDPOINTS[edge_type]

            actual = (source.get("type"), target.get("type"))

            if actual != expected:
                self.error(
                    "INVALID_EDGE_ENDPOINT_TYPES",
                    "Edge connects incompatible node types.",
                    index=index,
                    edge_type=edge_type,
                    expected=list(expected),
                    actual=list(actual),
                )

    def validate_source_sentences(self):

        sentences = [
            node for node in self.nodes
            if node.get("type") == "source_sentence"
        ]

        sentence_ids = [node.get("sentence_id") for node in sentences]

        if len(sentence_ids) != len(set(sentence_ids)):
            self.error(
                "DUPLICATE_SOURCE_SENTENCE_ID",
                "Source sentence IDs are not unique.",
            )

        for node in sentences:

            if not isinstance(node.get("text"), str):
                self.error(
                    "INVALID_SOURCE_TEXT",
                    "Source sentence text must be a string.",
                    node_id=node.get("id"),
                )

            if not node.get("sentence_id"):
                self.error(
                    "MISSING_SENTENCE_ID",
                    "Source sentence has no sentence_id.",
                    node_id=node.get("id"),
                )

        declared_count = self.graph.get("summary", {}).get(
            "source_sentences"
        )

        if declared_count != len(sentences):
            self.error(
                "SOURCE_SENTENCE_COUNT_MISMATCH",
                "Summary count does not match actual source nodes.",
                declared=declared_count,
                actual=len(sentences),
            )

    def validate_propositions(self):

        propositions = [
            n for n in self.nodes
            if n.get("type") == "candidate_proposition"
        ]

        sentences = {
            n.get("sentence_id"): n
            for n in self.nodes
            if n.get("type") == "source_sentence"
        }

        for proposition in propositions:

            pid = proposition.get("id")
            sid = proposition.get("sentence_id")

            if not proposition.get("predicate"):
                self.error(
                    "MISSING_PREDICATE",
                    "Candidate proposition has no predicate.",
                    proposition_id=pid,
                )

            if sid not in sentences:
                self.error(
                    "PROPOSITION_SOURCE_MISSING",
                    "Proposition refers to a missing source sentence.",
                    proposition_id=pid,
                    sentence_id=sid,
                )
                continue

            source = sentences[sid]

            if source.get("extraction_status") != "CANDIDATE_MATCH":
                self.error(
                    "PROPOSITION_FROM_NONCANDIDATE",
                    "A proposition was created from a non-candidate sentence.",
                    proposition_id=pid,
                    sentence_id=sid,
                    source_status=source.get("extraction_status"),
                )

            links = [
                e for e in self.edges
                if e.get("from") == pid
                and e.get("to") == source.get("id")
                and e.get("type") == "EXTRACTED_FROM_SENTENCE"
            ]

            if len(links) != 1:
                self.error(
                    "PROPOSITION_SOURCE_LINK_COUNT",
                    "Each proposition must have exactly one source link.",
                    proposition_id=pid,
                    link_count=len(links),
                )

        unsupported = [
            n for n in self.nodes
            if n.get("type") == "source_sentence"
            and n.get("extraction_status") == "UNSUPPORTED"
        ]

        for source in unsupported:

            sid = source.get("sentence_id")

            linked = [
                p for p in propositions
                if p.get("sentence_id") == sid
            ]

            if linked:
                self.error(
                    "UNSUPPORTED_PROMOTED_TO_PROPOSITION",
                    "Unsupported sentence has a proposition node.",
                    sentence_id=sid,
                )

        actual_candidates = len(propositions)
        actual_unsupported = len(unsupported)

        summary = self.graph.get("summary", {})

        if summary.get("candidate_propositions") != actual_candidates:
            self.error(
                "PROPOSITION_COUNT_MISMATCH",
                "Candidate proposition summary is incorrect.",
                declared=summary.get("candidate_propositions"),
                actual=actual_candidates,
            )

        if summary.get("unsupported_sentences") != actual_unsupported:
            self.error(
                "UNSUPPORTED_COUNT_MISMATCH",
                "Unsupported sentence summary is incorrect.",
                declared=summary.get("unsupported_sentences"),
                actual=actual_unsupported,
            )

        if actual_candidates + actual_unsupported != len(sentences):
            self.warning(
                "UNCLASSIFIED_SOURCE_SENTENCES",
                "Some source sentences are neither candidate nor unsupported.",
                source_count=len(sentences),
                candidate_count=actual_candidates,
                unsupported_count=actual_unsupported,
            )

    def validate_evidence_spans(self):

        sentences = {
            n.get("sentence_id"): n
            for n in self.nodes
            if n.get("type") == "source_sentence"
        }

        for span in (
            n for n in self.nodes
            if n.get("type") == "source_text_span"
        ):

            sid = span.get("sentence_id")
            source = sentences.get(sid)

            if source is None:
                self.error(
                    "EVIDENCE_SOURCE_MISSING",
                    "Evidence span refers to a missing sentence.",
                    evidence_id=span.get("id"),
                    sentence_id=sid,
                )
                continue

            text = source.get("text", "")
            start = span.get("start")
            end = span.get("end")
            span_text = span.get("text")

            if (
                not isinstance(start, int)
                or not isinstance(end, int)
                or not isinstance(span_text, str)
                or start < 0
                or end < start
                or end > len(text)
            ):
                self.error(
                    "INVALID_EVIDENCE_OFFSETS",
                    "Evidence offsets are invalid.",
                    evidence_id=span.get("id"),
                    start=start,
                    end=end,
                )
                continue

            if text[start:end] != span_text:
                self.error(
                    "EVIDENCE_TEXT_MISMATCH",
                    "Evidence text does not match its source offsets.",
                    evidence_id=span.get("id"),
                    expected=text[start:end],
                    actual=span_text,
                )

            if span.get("exact_source_match") is not True:
                self.error(
                    "EVIDENCE_NOT_MARKED_EXACT",
                    "Evidence span is not marked as an exact source match.",
                    evidence_id=span.get("id"),
                )

            evidence_id = span.get("id")

            sentence_links = [
                e for e in self.edges
                if e.get("from") == source.get("id")
                and e.get("to") == evidence_id
                and e.get("type") == "CONTAINS_EXACT_SPAN"
            ]

            if len(sentence_links) != 1:
                self.error(
                    "EVIDENCE_SENTENCE_LINK_COUNT",
                    "Evidence span must have exactly one sentence link.",
                    evidence_id=evidence_id,
                    link_count=len(sentence_links),
                )

            proposition_links = [
                e for e in self.edges
                if e.get("to") == evidence_id
                and e.get("type") in {
                    "TEXT_ANCHOR_FOR_SLOT",
                    "REFINEMENT_TEXT_ANCHOR",
                }
            ]

            if not proposition_links:
                self.error(
                    "EVIDENCE_WITHOUT_PROPOSITION_LINK",
                    "Evidence span has no proposition anchor.",
                    evidence_id=evidence_id,
                )

    def validate_qualifiers(self):

        propositions = {
            n.get("id"): n
            for n in self.nodes
            if n.get("type") == "candidate_proposition"
        }

        for qualifier in (
            n for n in self.nodes
            if n.get("type") == "qualifier_constraint"
        ):

            operator = qualifier.get("operator")

            if operator not in ALLOWED_QUALIFIERS:
                self.error(
                    "UNKNOWN_QUALIFIER_OPERATOR",
                    "Qualifier operator is not recognized.",
                    qualifier_id=qualifier.get("id"),
                    operator=operator,
                )

            links = [
                e for e in self.edges
                if e.get("from") == qualifier.get("id")
                and e.get("type") == "QUALIFIES_PROPOSITION"
            ]

            if len(links) != 1:
                self.error(
                    "QUALIFIER_LINK_COUNT",
                    "Each qualifier must link to exactly one proposition.",
                    qualifier_id=qualifier.get("id"),
                    link_count=len(links),
                )
                continue

            target = propositions.get(links[0].get("to"))

            if target is None:
                self.error(
                    "QUALIFIER_TARGET_INVALID",
                    "Qualifier does not point to a proposition.",
                    qualifier_id=qualifier.get("id"),
                )

    def validate_context_references(self):

        sentences = {
            n.get("sentence_id"): n
            for n in self.nodes
            if n.get("type") == "source_sentence"
        }

        for context in (
            n for n in self.nodes
            if n.get("type") == "context_reference"
        ):

            cid = context.get("id")
            sid = context.get("sentence_id")
            status = context.get("status")

            if sid not in sentences:
                self.error(
                    "CONTEXT_SOURCE_MISSING",
                    "Context reference has no source sentence.",
                    context_id=cid,
                )
                continue

            source_links = [
                e for e in self.edges
                if e.get("from") == sentences[sid].get("id")
                and e.get("to") == cid
                and e.get("type") == "CONTAINS_CONTEXT_REFERENCE"
            ]

            if len(source_links) != 1:
                self.error(
                    "CONTEXT_SOURCE_LINK_COUNT",
                    "Context reference must have exactly one source link.",
                    context_id=cid,
                    link_count=len(source_links),
                )

            antecedent_edges = [
                e for e in self.edges
                if e.get("from") == cid
                and e.get("type") in {
                    "CANDIDATE_CONTEXT_ANTECEDENT",
                    "TRACEABLE_CONTEXT_ANTECEDENT_UNRESOLVED",
                }
            ]

            if status == "RESOLVED_CONTEXTUAL_CANDIDATE" and len(antecedent_edges) != 1:
                self.error("CONTEXT_ANTECEDENT_EDGE_REQUIRED", "Resolved context reference must have exactly one antecedent edge.", context_id=cid, edge_count=len(antecedent_edges))

            for edge in antecedent_edges:

                target = self.node_map.get(edge.get("to"))

                if target is None or target.get("type") != "source_sentence":
                    self.error(
                        "CONTEXT_ANTECEDENT_INVALID",
                        "Context antecedent must point to a source sentence.",
                        context_id=cid,
                    )

            allowed_statuses = {
                "RESOLVED_CONTEXTUAL_CANDIDATE",
                "UNRESOLVED",
                "UNRESOLVED_MISSING_PRIOR_CONTEXT",
                "UNRESOLVED_ATTACHMENT",
                "CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW",
            }
            if status not in allowed_statuses:
                self.error("CONTEXT_STATUS_INVALID", "Context reference has an unknown status.", context_id=cid, status=status)

            if status in {
                "UNRESOLVED",
                "UNRESOLVED_MISSING_PRIOR_CONTEXT",
                "UNRESOLVED_ATTACHMENT",
            } and antecedent_edges:
                self.error(
                    "UNRESOLVED_CONTEXT_HAS_ANTECEDENT_EDGE",
                    "An explicitly unresolved reference has an antecedent edge.",
                    context_id=cid,
                    status=status,
                )

            if status == "RESOLVED_CONTEXTUAL_CANDIDATE" and antecedent_edges:
                if any(edge.get("type") != "CANDIDATE_CONTEXT_ANTECEDENT" for edge in antecedent_edges):
                    self.error("RESOLVED_CONTEXT_EDGE_TYPE_INVALID", "Resolved candidate must use candidate antecedent edges.", context_id=cid)

            if status == "CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW":

                candidate_edges = [
                    e for e in antecedent_edges
                    if e.get("type") == "CANDIDATE_CONTEXT_ANTECEDENT"
                ]

                if candidate_edges:
                    self.info(
                        "CONTEXT_CANDIDATE_RETAINED",
                        "Candidate antecedent remains explicitly unconfirmed.",
                        context_id=cid,
                    )

    def validate_derived_checks(self):

        for node in (
            n for n in self.nodes
            if n.get("type") == "derived_consistency_check"
        ):

            if node.get("epistemic_status") != (
                "DERIVED_CHECK_NOT_SOURCE_ASSERTION"
            ):
                self.error(
                    "DERIVED_CHECK_LABEL_MISSING",
                    "Derived check is not clearly labelled.",
                    node_id=node.get("id"),
                )

            links = [
                e for e in self.edges
                if e.get("from") == node.get("id")
                and e.get("type") == "CHECKS_NUMERIC_COMPATIBILITY"
            ]

            if len(links) != 1:
                self.error(
                    "DERIVED_CHECK_LINK_COUNT",
                    "Derived check must link to exactly one proposition.",
                    node_id=node.get("id"),
                    link_count=len(links),
                )

    def validate_digest(self):

        stored = self.graph.get("graph_sha256")

        if not isinstance(stored, str):
            self.error(
                "GRAPH_DIGEST_MISSING",
                "Graph SHA-256 digest is missing.",
            )
            return

        content = dict(self.graph)
        content.pop("graph_sha256", None)

        calculated = canonical_hash(content)

        if stored != calculated:
            self.error(
                "GRAPH_DIGEST_MISMATCH",
                "Stored graph digest does not match graph contents.",
                stored=stored,
                calculated=calculated,
            )

    def validate_summary(self):

        summary = self.graph.get("summary", {})

        comparisons = {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "total_review_items": len(
                self.graph.get("review_items", [])
            ),
        }

        for key, actual in comparisons.items():

            if summary.get(key) != actual:
                self.error(
                    "SUMMARY_COUNT_MISMATCH",
                    f"Summary field {key} does not match actual data.",
                    declared=summary.get(key),
                    actual=actual,
                )

        for node_type in EXPECTED_NODE_TYPES:

            declared = summary.get({
                "source_sentence": "source_sentences",
                "candidate_proposition": "candidate_propositions",
                "source_text_span": "exact_evidence_spans",
                "qualifier_constraint": "qualifier_constraints",
                "context_reference": "context_references",
                "derived_consistency_check": "derived_checks",
            }[node_type])

            actual = self.node_counts.get(node_type, 0)

            if declared != actual:
                self.error(
                    "NODE_TYPE_COUNT_MISMATCH",
                    "Node-type count differs from graph summary.",
                    node_type=node_type,
                    declared=declared,
                    actual=actual,
                )

    def run(self) -> dict:

        self.validate_header()
        self.validate_node_ids()
        self.validate_edges()
        self.validate_source_sentences()
        self.validate_propositions()
        self.validate_evidence_spans()
        self.validate_qualifiers()
        self.validate_context_references()
        self.validate_derived_checks()
        self.validate_digest()
        self.validate_summary()

        result = (
            "STRUCTURAL_VALIDATION_FAIL"
            if self.errors
            else (
                "STRUCTURAL_VALIDATION_PASS_WITH_WARNINGS"
                if self.warnings
                else "STRUCTURAL_VALIDATION_PASS"
            )
        )

        report = {
            "phase": "0.3K",
            "implementation": "deterministic_candidate_graph_validator",
            "input_phase": self.graph.get("phase"),
            "input_schema_version": self.graph.get("schema_version"),
            "source_corpus_sha256": self.graph.get(
                "source_corpus_sha256"
            ),
            "graph_sha256": self.graph.get("graph_sha256"),
            "input_graph_sha256": self.graph.get("graph_sha256"),
            "validation_result": result,
            "validation_scope": [
                "Node identity and uniqueness",
                "Edge endpoint existence and node types",
                "Source sentence coverage and summary reconciliation",
                "Candidate proposition provenance",
                "Unsupported sentence preservation",
                "Exact evidence text and offsets",
                "Qualifier operators and proposition links",
                "Context reference status and links",
                "Derived-check epistemic labels",
                "Graph digest and summary reconciliation",
            ],
            "counts": {
                "nodes": len(self.nodes),
                "edges": len(self.edges),
                "node_types": dict(self.node_counts),
                "edge_types": dict(self.edge_counts),
                "errors": len(self.errors),
                "warnings": len(self.warnings),
                "information": len(self.information),
            },
            "errors": self.errors,
            "warnings": self.warnings,
            "information": self.information,
            "limitations": [
                "Structural consistency does not prove semantic correctness.",
                "Exact source anchoring does not prove correct interpretation.",
                "Context candidates are not independently resolved.",
                "No external source verification is performed.",
                "No natural-image pattern mapping or compression is performed.",
            ],
            "natural_image_connection": (
                "This phase tests whether the text-side graph is a "
                "reliable structured input for a later experiment that "
                "may map semantic relationships to landmarks and paths "
                "in natural-image patterns. It does not perform that mapping."
            ),
        }
        report["report_sha256"] = canonical_hash(report)
        return report


def make_markdown(report: dict) -> str:

    counts = report["counts"]

    lines = [
        "# Phase 0.3K — Candidate Graph Validation",
        "",
        f"**Result:** {report['validation_result']}",
        "",
        "## Counts",
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| Nodes | {counts['nodes']} |",
        f"| Edges | {counts['edges']} |",
        f"| Errors | {counts['errors']} |",
        f"| Warnings | {counts['warnings']} |",
        f"| Informational notices | {counts['information']} |",
        "",
        "## Node types",
        "",
    ]

    for key, value in sorted(counts["node_types"].items()):
        lines.append(f"- `{key}`: {value}")

    lines += ["", "## Edge types", ""]

    for key, value in sorted(counts["edge_types"].items()):
        lines.append(f"- `{key}`: {value}")

    for section in ("errors", "warnings", "information"):

        lines += ["", f"## {section.title()}", ""]

        items = report[section]

        if not items:
            lines.append("None.")
            continue

        for item in items:
            lines.append(
                f"- **{item['code']}** — {item['message']}"
            )

    lines += [
        "",
        "## Limitations",
        "",
    ]

    for limitation in report["limitations"]:
        lines.append(f"- {limitation}")

    lines += [
        "",
        "## Connection to natural-image representation",
        "",
        report["natural_image_connection"],
        "",
    ]

    return "\n".join(lines)


def main():

    parser = argparse.ArgumentParser(
        description="Validate a Phase 0.3J candidate graph."
    )

    parser.add_argument(
        "--graph",
        required=True,
        help="Path to phase03j_candidate_graph.json",
    )

    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory for Phase 0.3K reports.",
    )

    args = parser.parse_args()

    try:
        graph = load_json(args.graph)

        validator = GraphValidator(graph)
        report = validator.run()

        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        json_path = output_dir / "phase03k_validation.json"
        md_path = output_dir / "phase03k_report.md"

        json_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        md_path.write_text(
            make_markdown(report),
            encoding="utf-8",
        )

        print(json.dumps({
            "phase": "0.3K",
            "validation_result": report["validation_result"],
            "counts": report["counts"],
            "json_report": str(json_path),
            "markdown_report": str(md_path),
        }, ensure_ascii=False, indent=2))

        return 0 if not report["errors"] else 2

    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"INPUT ERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
