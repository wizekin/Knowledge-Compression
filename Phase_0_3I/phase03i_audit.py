from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_H_REPORT = ROOT / "inputs" / "phase03h_refinements.json"
DEFAULT_SOURCE_DIR = ROOT / "inputs" / "Phase_0_3G" / "Phase_0_3E"
DEFAULT_OUTPUT_DIR = ROOT / "output"
EXPECTED_SOURCE_SHA256 = "86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583"

# Qualifier vocabulary is deliberately explicit. Unknown wording is not guessed.
QUALIFIER_RULES = [
    ("APPROX", re.compile(r"\b(?:around|approximately|approx\.?|about)\b", re.I)),
    ("GT", re.compile(r"\b(?:more than|over|greater than)\b", re.I)),
    ("LTE", re.compile(r"\b(?:up to|at most|no more than)\b", re.I)),
    ("GTE", re.compile(r"\b(?:at least|no less than)\b", re.I)),
    ("STARTING_FROM", re.compile(r"\bfrom\s+\d{4}\b", re.I)),
    ("END_OF_YEAR", re.compile(r"\bat the end of\s+\d{4}\b", re.I)),
    ("MID_YEAR", re.compile(r"\bmid[- ]\d{4}\b", re.I)),
    ("CONDITION", re.compile(r"\bat full capacity\b", re.I)),
]


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip()).casefold()


def add_check(checks: list[dict], code: str, severity: str, status: str,
              sentence_id: str | None, message: str, details: dict | None = None) -> None:
    checks.append({
        "code": code,
        "severity": severity,
        "status": status,
        "sentence_id": sentence_id,
        "message": message,
        "details": details or {},
    })


def exact_span(sentence: str, ev: dict) -> bool:
    if not isinstance(ev, dict):
        return False
    text = ev.get("text")
    start, end = ev.get("start"), ev.get("end")
    if not isinstance(text, str) or not isinstance(start, int) or not isinstance(end, int):
        return False
    return 0 <= start <= end <= len(sentence) and sentence[start:end] == text


def walk_qualifiers(value: Any, path: str = ""):
    if isinstance(value, dict):
        if "operator" in value and "source_phrase" in value:
            yield path, value
        for key, child in value.items():
            yield from walk_qualifiers(child, f"{path}.{key}" if path else str(key))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from walk_qualifiers(child, f"{path}[{i}]")


def expected_operator(phrase: str) -> str | None:
    for operator, pattern in QUALIFIER_RULES:
        if pattern.search(phrase):
            return operator
    return None


def audit_qualifier(row: dict, path: str, item: dict, evidence: list[dict], checks: list[dict]) -> None:
    sid = str(row.get("id"))
    sentence = row.get("source_sentence", "")
    phrase = item.get("source_phrase")
    operator = item.get("operator")
    if not isinstance(phrase, str) or phrase not in sentence:
        add_check(checks, "QUALIFIER_SOURCE_ANCHOR", "ERROR", "FAIL", sid,
                  "Qualifier phrase is not an exact substring of its sentence.", {"path": path, "phrase": phrase})
        return
    phrase_spans = [ev for ev in evidence if isinstance(ev, dict) and ev.get("text") == phrase and exact_span(sentence, ev)]
    if not phrase_spans:
        add_check(checks, "QUALIFIER_EVIDENCE_SPAN", "ERROR", "FAIL", sid,
                  "Qualifier phrase is not bound to an exact evidence span.", {"path": path, "phrase": phrase, "evidence": evidence})
        return
    expected = expected_operator(phrase)
    if expected is None:
        add_check(checks, "QUALIFIER_OPERATOR_UNCLASSIFIED", "WARNING", "REVIEW", sid,
                  "Qualifier wording is anchored but is outside the evaluator's explicit operator vocabulary.",
                  {"path": path, "phrase": phrase, "declared_operator": operator})
    elif expected != operator:
        add_check(checks, "QUALIFIER_OPERATOR_MISMATCH", "ERROR", "FAIL", sid,
                  "Declared qualifier operator conflicts with the operator indicated by the source phrase.",
                  {"path": path, "phrase": phrase, "expected_operator": expected, "declared_operator": operator})
    else:
        add_check(checks, "QUALIFIER_OPERATOR_MATCH", "PASS", "PASS", sid,
                  "Declared qualifier operator matches the explicit source wording.",
                  {"path": path, "phrase": phrase, "operator": operator})


def audit_route_arithmetic(row: dict, checks: list[dict]) -> None:
    sid = str(row.get("id"))
    for item in row.get("refinements", []):
        if item.get("type") != "ROUTE_COMPONENT_RELATION":
            continue
        fields = item.get("fields", {})
        a, b, total = fields.get("converted_component_km"), fields.get("newly_constructed_component_km"), fields.get("component_sum_km")
        op, threshold = fields.get("reported_total_operator"), fields.get("reported_total_threshold_km")
        numeric = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b, total, threshold))
        if not numeric:
            add_check(checks, "ROUTE_ARITHMETIC_INPUTS", "ERROR", "FAIL", sid,
                      "Route arithmetic fields are missing or non-numeric.", {"fields": fields})
            continue
        computed = a + b
        if computed != total:
            add_check(checks, "ROUTE_COMPONENT_SUM", "ERROR", "FAIL", sid,
                      "Stored component sum does not equal the sum of its components.",
                      {"converted_km": a, "new_km": b, "stored_sum_km": total, "computed_sum_km": computed})
        elif op == "GT" and computed > threshold:
            add_check(checks, "ROUTE_LOWER_BOUND_COMPATIBILITY", "PASS", "PASS", sid,
                      "Component sum is compatible with the reported strict lower bound; it does not establish the exact total.",
                      {"component_sum_km": computed, "reported_operator": op, "threshold_km": threshold})
        elif op == "LTE" and computed <= threshold:
            add_check(checks, "ROUTE_UPPER_BOUND_COMPATIBILITY", "PASS", "PASS", sid,
                      "Component sum is compatible with the reported upper bound.",
                      {"component_sum": computed, "threshold": threshold})
        else:
            add_check(checks, "ROUTE_BOUND_COMPATIBILITY", "ERROR", "FAIL", sid,
                      "Component sum conflicts with the declared total constraint or uses an unsupported operator.",
                      {"component_sum": computed, "operator": op, "threshold": threshold})


def audit_context(row: dict, source_by_id: dict, manifest_by_id: dict, order: dict, checks: list[dict]) -> None:
    sid = str(row.get("id"))
    sentence = row.get("source_sentence", "")
    for ref in row.get("context_references", []):
        phrase = ref.get("reference")
        status = ref.get("status")
        if not isinstance(phrase, str) or phrase not in sentence:
            add_check(checks, "CONTEXT_REFERENCE_ANCHOR", "ERROR", "FAIL", sid,
                      "Context reference phrase is not found exactly in the current sentence.", {"reference": phrase})
            continue
        antecedent_id = ref.get("antecedent_sentence_id")
        if status in {"RESOLVED_CONTEXTUAL_CANDIDATE", "CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW"}:
            prior = source_by_id.get(str(antecedent_id))
            ev = ref.get("antecedent_evidence", {})
            if prior is None:
                add_check(checks, "CONTEXT_ANTECEDENT_EXISTS", "ERROR", "FAIL", sid,
                          "Context candidate points to a sentence ID absent from the source corpus.", {"antecedent_id": antecedent_id})
                continue
            if not exact_span(prior.get("text", ""), ev):
                add_check(checks, "CONTEXT_ANTECEDENT_SPAN", "ERROR", "FAIL", sid,
                          "Antecedent evidence does not match its referenced source sentence at the recorded offsets.",
                          {"antecedent_id": antecedent_id, "evidence": ev})
            else:
                add_check(checks, "CONTEXT_ANTECEDENT_SPAN", "PASS", "PASS", sid,
                          "Context candidate has an exact antecedent evidence span.", {"antecedent_id": antecedent_id})
            if ref.get("candidate_antecedent") == ev.get("text"):
                add_check(checks, "CONTEXT_CANDIDATE_EVIDENCE_MATCH", "PASS", "PASS", sid,
                          "Candidate antecedent text matches its cited antecedent evidence.", {"antecedent_id": antecedent_id})
            else:
                add_check(checks, "CONTEXT_CANDIDATE_EVIDENCE_MATCH", "ERROR", "FAIL", sid,
                          "Candidate antecedent text differs from its cited antecedent evidence.",
                          {"antecedent_id": antecedent_id, "candidate": ref.get("candidate_antecedent"), "evidence_text": ev.get("text")})
            if order.get(str(antecedent_id), 10**9) >= order.get(sid, -1):
                add_check(checks, "CONTEXT_PRECEDENCE", "WARNING", "REVIEW", sid,
                          "Candidate antecedent is not earlier than the referring sentence in corpus order.", {"antecedent_id": antecedent_id})
            m1, m2 = manifest_by_id.get(sid, {}), manifest_by_id.get(str(antecedent_id), {})
            same = m1.get("source") == m2.get("source") and m1.get("locator") == m2.get("locator")
            if same:
                add_check(checks, "CONTEXT_SOURCE_LOCATOR", "PASS", "PASS", sid,
                          "Context candidate and antecedent share the same source and locator.", {"antecedent_id": antecedent_id})
            else:
                add_check(checks, "CONTEXT_SOURCE_LOCATOR", "ERROR", "FAIL", sid,
                          "Context candidate crosses a source or locator boundary.",
                          {"antecedent_id": antecedent_id, "current_source": m1.get("source"), "antecedent_source": m2.get("source"),
                           "current_locator": m1.get("locator"), "antecedent_locator": m2.get("locator")})
            if status == "CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW":
                add_check(checks, "CONTEXT_EVENT_UNCERTAINTY", "WARNING", "REVIEW", sid,
                          "Event-deictic antecedent remains a candidate requiring review, not a resolved fact.", {"antecedent_id": antecedent_id})
        elif status in {"UNRESOLVED_MISSING_PRIOR_CONTEXT", "UNRESOLVED_ATTACHMENT", "UNRESOLVED"}:
            add_check(checks, "CONTEXT_UNRESOLVED", "WARNING", "REVIEW", sid,
                      "Context reference is explicitly unresolved; no antecedent is invented.", {"reference": phrase, "status": status})
        else:
            add_check(checks, "CONTEXT_STATUS", "WARNING", "REVIEW", sid,
                      "Context status is not recognized by this audit version.", {"reference": phrase, "status": status})


def run_audit(h_report: dict, source_records: list, predictions: list, manifest: list, source_bytes: bytes) -> dict:
    checks: list[dict] = []
    source_by_id = {str(x["id"]): x for x in source_records}
    pred_by_id = {str(x["id"]): x for x in predictions}
    manifest_by_id = {str(x["id"]): x for x in manifest}
    h_records = h_report.get("records", [])
    h_by_id = {str(x.get("id")): x for x in h_records}
    order = {str(x["id"]): i for i, x in enumerate(source_records)}

    actual_hash = sha256(source_bytes)
    if actual_hash == EXPECTED_SOURCE_SHA256 and h_report.get("input_sha256") == actual_hash:
        add_check(checks, "FROZEN_SOURCE_HASH", "PASS", "PASS", None,
                  "Phase 0.3E source corpus matches the frozen SHA-256 recorded by Phase 0.3H.", {"sha256": actual_hash})
    else:
        add_check(checks, "FROZEN_SOURCE_HASH", "ERROR", "FAIL", None,
                  "Source corpus hash does not match the frozen Phase 0.3E input and Phase 0.3H report.",
                  {"actual_sha256": actual_hash, "expected_sha256": EXPECTED_SOURCE_SHA256, "h_report_sha256": h_report.get("input_sha256")})

    if h_report.get("phase") == "0.3H":
        add_check(checks, "H_REPORT_VERSION", "PASS", "PASS", None, "Input report identifies itself as Phase 0.3H.")
    else:
        add_check(checks, "H_REPORT_VERSION", "ERROR", "FAIL", None, "Input report is not labelled Phase 0.3H.", {"phase": h_report.get("phase")})

    if len(source_by_id) == len(source_records) and len(h_by_id) == len(h_records) and set(source_by_id) == set(h_by_id):
        add_check(checks, "RECORD_COVERAGE", "PASS", "PASS", None,
                  "Phase 0.3H contains exactly one record for every source sentence ID.", {"source_records": len(source_records), "h_records": len(h_records)})
    else:
        add_check(checks, "RECORD_COVERAGE", "ERROR", "FAIL", None,
                  "Source and Phase 0.3H record IDs are missing, duplicated, or mismatched.",
                  {"source_ids": sorted(source_by_id), "h_ids": sorted(h_by_id), "h_record_count": len(h_records)})

    # Reconcile the Phase 0.3H report's declared totals against the actual records.
    all_refinement_spans = [
        ev for row in h_records for refinement in row.get("refinements", [])
        for ev in refinement.get("evidence", [])
    ]
    actual_exact_spans = sum(ev.get("trace_status") == "EXACT_SOURCE_SPAN" for ev in all_refinement_spans)
    actual_missing_spans = len(all_refinement_spans) - actual_exact_spans
    actual_refined_records = sum(bool(row.get("refinements") or row.get("context_references")) for row in h_records)
    actual_context_counts = Counter(
        ref.get("status") for row in h_records for ref in row.get("context_references", [])
    )
    declared_summary = {
        "new_evidence_spans": h_report.get("new_evidence_spans"),
        "new_evidence_spans_exact": h_report.get("new_evidence_spans_exact"),
        "new_evidence_spans_not_found": h_report.get("new_evidence_spans_not_found"),
        "refined_sentence_count": h_report.get("refined_sentence_count"),
        "context_reference_status_counts": h_report.get("context_reference_status_counts", {}),
    }
    actual_summary = {
        "new_evidence_spans": len(all_refinement_spans),
        "new_evidence_spans_exact": actual_exact_spans,
        "new_evidence_spans_not_found": actual_missing_spans,
        "refined_sentence_count": actual_refined_records,
        "context_reference_status_counts": dict(actual_context_counts),
    }
    if declared_summary == actual_summary:
        add_check(checks, "H_SUMMARY_RECONCILIATION", "PASS", "PASS", None,
                  "Phase 0.3H summary counts match the records and context references actually present.",
                  {"declared": declared_summary, "recomputed": actual_summary})
    else:
        add_check(checks, "H_SUMMARY_RECONCILIATION", "ERROR", "FAIL", None,
                  "Phase 0.3H summary counts do not match the records actually present.",
                  {"declared": declared_summary, "recomputed": actual_summary})

    for sid, row in h_by_id.items():
        source = source_by_id.get(sid)
        if source is None:
            continue
        sentence = source.get("text", "")
        if row.get("source_sentence") == sentence:
            add_check(checks, "SOURCE_SENTENCE_IDENTITY", "PASS", "PASS", sid,
                      "Phase 0.3H sentence text matches the frozen source record.")
        else:
            add_check(checks, "SOURCE_SENTENCE_IDENTITY", "ERROR", "FAIL", sid,
                      "Phase 0.3H sentence text differs from the frozen source record.")

        original = row.get("original_prediction_preserved")
        expected = pred_by_id.get(sid)
        if original == expected:
            add_check(checks, "ORIGINAL_PREDICTION_PRESERVED", "PASS", "PASS", sid,
                      "Embedded Phase 0.3E prediction matches the original prediction artifact.")
        else:
            add_check(checks, "ORIGINAL_PREDICTION_PRESERVED", "ERROR", "FAIL", sid,
                      "Embedded original prediction differs from the Phase 0.3E prediction artifact.")

        phase_status = row.get("phase03e_status")
        if expected and phase_status == expected.get("status"):
            add_check(checks, "ORIGINAL_STATUS_PRESERVED", "PASS", "PASS", sid,
                      "Original extraction status is preserved.", {"status": phase_status})
        else:
            add_check(checks, "ORIGINAL_STATUS_PRESERVED", "ERROR", "FAIL", sid,
                      "Original extraction status differs from the source prediction.", {"actual": phase_status, "expected": expected.get("status") if expected else None})

        if expected and expected.get("status") == "UNSUPPORTED" and phase_status != "UNSUPPORTED":
            add_check(checks, "UNSUPPORTED_NOT_PROMOTED", "ERROR", "FAIL", sid,
                      "An unsupported Phase 0.3E sentence was promoted to an extracted status.")
        elif expected and expected.get("status") == "UNSUPPORTED":
            add_check(checks, "UNSUPPORTED_NOT_PROMOTED", "PASS", "PASS", sid,
                      "Unsupported status remains unchanged; refinements are not treated as an extraction.")

        row_spans = [ev for refinement in row.get("refinements", []) for ev in refinement.get("evidence", [])]
        row_exact = sum(ev.get("trace_status") == "EXACT_SOURCE_SPAN" for ev in row_spans)
        declared_trace = row.get("trace_check", {})
        if (declared_trace.get("checked_spans") == len(row_spans)
                and declared_trace.get("exact_spans") == row_exact
                and declared_trace.get("missing_spans") == len(row_spans) - row_exact):
            add_check(checks, "ROW_TRACE_COUNTER_RECONCILIATION", "PASS", "PASS", sid,
                      "Per-sentence Phase 0.3H trace counters match the evidence spans in that record.",
                      {"actual_spans": len(row_spans), "actual_exact": row_exact})
        else:
            add_check(checks, "ROW_TRACE_COUNTER_RECONCILIATION", "ERROR", "FAIL", sid,
                      "Per-sentence Phase 0.3H trace counters do not match the evidence spans in that record.",
                      {"declared": declared_trace, "actual_spans": len(row_spans), "actual_exact": row_exact})

        for refinement in row.get("refinements", []):
            for ev in refinement.get("evidence", []):
                if exact_span(sentence, ev) and ev.get("trace_status") == "EXACT_SOURCE_SPAN":
                    add_check(checks, "REFINEMENT_EVIDENCE_SPAN", "PASS", "PASS", sid,
                              "Refinement evidence is an exact source substring at the recorded offsets.",
                              {"refinement_type": refinement.get("type"), "slot": ev.get("slot"), "start": ev.get("start"), "end": ev.get("end")})
                else:
                    add_check(checks, "REFINEMENT_EVIDENCE_SPAN", "ERROR", "FAIL", sid,
                              "Refinement evidence span is invalid or not exactly anchored.",
                              {"refinement_type": refinement.get("type"), "evidence": ev})
            for path, qualifier in walk_qualifiers(refinement.get("fields", {})):
                audit_qualifier(row, path, qualifier, refinement.get("evidence", []), checks)

        audit_route_arithmetic(row, checks)
        audit_context(row, source_by_id, manifest_by_id, order, checks)

        for flag in row.get("review_flags", []):
            if flag.get("status") == "REVIEW_PROMPT":
                add_check(checks, "CLAUSE_BOUNDARY_REVIEW_RETAINED", "INFO", "INFO", sid,
                          "Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.", {"code": flag.get("code")})

    counts = Counter(c["severity"] for c in checks)
    status_counts = Counter(c["status"] for c in checks)
    errors = [c for c in checks if c["severity"] == "ERROR"]
    warnings = [c for c in checks if c["severity"] == "WARNING"]
    infos = [c for c in checks if c["severity"] == "INFO"]
    report = {
        "phase": "0.3I",
        "implementation": "deterministic_semantic_consistency_audit",
        "input_phase": "0.3H",
        "source_sha256": actual_hash,
        "source_sentence_count": len(source_records),
        "h_record_count": len(h_records),
        "check_count": len(checks),
        "severity_counts": dict(counts),
        "status_counts": dict(status_counts),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "info_count": len(infos),
        "audit_result": "STRUCTURAL_CONSISTENCY_PASS_WITH_REVIEW_ITEMS" if not errors and warnings else ("STRUCTURAL_ERRORS_FOUND" if errors else "NO_ERRORS_RECORDED"),
        "checks": checks,
        "interpretation_limits": [
            "This is a deterministic consistency audit, not a general natural-language understanding system.",
            "A PASS means only that a specified structural or rule-based invariant passed.",
            "Exact source spans establish textual anchoring, not that a field has the correct meaning.",
            "Qualifier checks cover only the explicit operator vocabulary listed in the implementation.",
            "Context candidates are checked for traceability and provenance, not independently resolved semantically.",
            "No external source truth, factual accuracy, completeness, or independent validation is established.",
            "The 24 sentences are development data and are not a held-out generalization test.",
            "No natural-image encoding, semantic image path discovery, or compression is demonstrated."
        ],
        "natural_image_connection": (
            "A consistency-audited proposition graph could later provide candidate node and edge constraints "
            "for assigning semantic landmarks and paths in natural images. Phase 0.3I audits text-side "
            "relations and qualifiers only; it does not map them into image structures."
        )
    }
    report["audit_content_sha256"] = sha256(json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    return report


def render_markdown(report: dict) -> str:
    lines = [
        "# Phase 0.3I — Automated Semantic-Consistency Audit", "",
        "## Result", "",
        f"- Audit result: **{report['audit_result']}**",
        f"- Source sentences: {report['source_sentence_count']}",
        f"- Phase 0.3H records: {report['h_record_count']}",
        f"- Checks: {report['check_count']}",
        f"- Errors: {report['error_count']} | Warnings: {report['warning_count']} | Informational: {report['info_count']}",
        "", "Severity counts are counts of individual audit checks, not accuracy or correctness scores.", "",
        "## Checks by sentence", ""
    ]
    grouped: dict[str, list[dict]] = {}
    for check in report["checks"]:
        grouped.setdefault(check.get("sentence_id") or "GLOBAL", []).append(check)
    for sid, items in grouped.items():
        fails = sum(x["severity"] == "ERROR" for x in items)
        warns = sum(x["severity"] == "WARNING" for x in items)
        lines.append(f"### {sid} — {len(items)} checks, {fails} errors, {warns} warnings")
        for item in items:
            lines.append(f"- **{item['severity']} / {item['status']} — {item['code']}**: {item['message']}")
            if item.get("details"):
                lines.append(f"  - Details: `{json.dumps(item['details'], ensure_ascii=False, sort_keys=True)}`")
        lines.append("")
    lines += ["## Interpretation limits", ""]
    lines.extend(f"- {x}" for x in report["interpretation_limits"])
    lines += ["", "## Connection to natural-image representation", "", report["natural_image_connection"], ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit Phase 0.3H outputs for traceability and rule-based consistency.")
    parser.add_argument("--h-report", type=Path, default=DEFAULT_H_REPORT,
                        help="Path to phase03h_refinements.json")
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR,
                        help="Phase 0.3E input directory containing development/, output/, and docs/")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()

    required = {
        "Phase 0.3H report": args.h_report,
        "source sentences": args.source_dir / "development" / "development_sentences.json",
        "original predictions": args.source_dir / "output" / "predictions.json",
        "source manifest": args.source_dir / "docs" / "source_manifest_for_development.json",
    }
    missing = [f"{name}: {path}" for name, path in required.items() if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing required Phase 0.3I input(s):\n" + "\n".join(missing))

    source_path = required["source sentences"]
    report = run_audit(
        load_json(args.h_report),
        load_json(source_path),
        load_json(required["original predictions"]),
        load_json(required["source manifest"]),
        source_path.read_bytes(),
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "phase03i_audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "phase03i_report.md").write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "phase", "source_sentence_count", "h_record_count", "check_count",
        "severity_counts", "status_counts", "error_count", "warning_count", "info_count", "audit_result"
    )}, ensure_ascii=False, indent=2))
    print(f"Reports written to: {args.output_dir}")


if __name__ == "__main__":
    main()
