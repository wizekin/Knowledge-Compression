from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT_DIR = ROOT / "inputs" / "Phase_0_3E"
DEFAULT_OUTPUT_DIR = ROOT / "output"
EXPECTED_INPUT_SHA256 = "86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def issue(code: str, severity: str, sentence_id: str | None, message: str, **details: Any) -> dict[str, Any]:
    row = {"code": code, "severity": severity, "sentence_id": sentence_id, "message": message}
    if details:
        row["details"] = details
    return row


def norm_text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value)).strip().casefold()


def parse_number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        s = value.strip().replace(",", "")
        if re.fullmatch(r"[-+]?\d+(?:\.\d+)?", s):
            return float(s)
    return None


def scalar_values(value: Any) -> list[Any]:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return [value]
    if isinstance(value, dict):
        selected = [child for key, child in value.items() if key in {"text", "value", "normalized", "raw"}]
        children = selected if selected else list(value.values())
        return [leaf for child in children for leaf in scalar_values(child)]
    if isinstance(value, list):
        return [leaf for child in value for leaf in scalar_values(child)]
    return []


def audit_span(sentence: str, ev: dict[str, Any], sid: str, issues: list[dict[str, Any]]) -> None:
    slot = ev.get("slot")
    start, end, text = ev.get("start"), ev.get("end"), ev.get("text")
    if not isinstance(start, int) or not isinstance(end, int):
        issues.append(issue("SPAN_OFFSETS_NOT_INTEGERS", "ERROR", sid, "Evidence offsets must be integer character offsets.", evidence=ev))
        return
    if start < 0 or end < start or end > len(sentence):
        issues.append(issue("SPAN_OUT_OF_RANGE", "ERROR", sid, "Evidence span falls outside the source sentence.", start=start, end=end, sentence_length=len(sentence), slot=slot))
        return
    actual = sentence[start:end]
    if actual != text:
        issues.append(issue("SPAN_TEXT_MISMATCH", "ERROR", sid, "Evidence text does not equal the source sentence slice at the recorded offsets.", slot=slot, expected_slice=actual, recorded_text=text, start=start, end=end))


def value_matches_evidence(value: Any, evidence_text: str) -> bool:
    if value is None:
        return False
    a, b = parse_number(value), parse_number(evidence_text)
    if a is not None and b is not None:
        return a == b
    return norm_text(value) == norm_text(evidence_text)


def audit_prediction(pred: dict[str, Any], source: dict[str, Any], issues: list[dict[str, Any]], stats: Counter[str]) -> None:
    sid = str(source.get("id"))
    sentence = source.get("text", "")
    proposition = pred.get("proposition") or {}
    slots = proposition.get("slots") or {}
    evidence = pred.get("evidence") or []
    if not isinstance(slots, dict):
        issues.append(issue("SLOTS_NOT_OBJECT", "ERROR", sid, "proposition.slots must be a JSON object."))
        return
    if not isinstance(evidence, list):
        issues.append(issue("EVIDENCE_NOT_ARRAY", "ERROR", sid, "evidence must be a JSON array."))
        return

    by_slot: dict[str, list[dict[str, Any]]] = defaultdict(list)
    valid_spans: list[tuple[int, int, str]] = []
    for ev in evidence:
        if not isinstance(ev, dict):
            issues.append(issue("EVIDENCE_ITEM_NOT_OBJECT", "ERROR", sid, "Each evidence item must be an object."))
            continue
        slot = str(ev.get("slot", ""))
        by_slot[slot].append(ev)
        audit_span(sentence, ev, sid, issues)
        if isinstance(ev.get("start"), int) and isinstance(ev.get("end"), int):
            if 0 <= ev["start"] <= ev["end"] <= len(sentence):
                valid_spans.append((ev["start"], ev["end"], slot))
        if slot not in slots:
            issues.append(issue("EVIDENCE_SLOT_NOT_IN_PROPOSITION", "ERROR", sid, "Evidence names a slot that is absent from proposition.slots.", evidence_slot=slot, proposition_slots=list(slots)))

    for slot, rows in by_slot.items():
        if len(rows) > 1:
            issues.append(issue("MULTIPLE_EVIDENCE_SPANS_FOR_SLOT", "INFO", sid, "A slot has multiple evidence spans; inspect whether this is intentional.", slot=slot, count=len(rows)))

    for i, (a0, a1, slot_a) in enumerate(valid_spans):
        for b0, b1, slot_b in valid_spans[i + 1:]:
            if max(a0, b0) < min(a1, b1):
                issues.append(issue("OVERLAPPING_EVIDENCE_SPANS", "WARNING", sid, "Two evidence spans overlap.", first={"slot": slot_a, "start": a0, "end": a1}, second={"slot": slot_b, "start": b0, "end": b1}))

    for slot, value in slots.items():
        values = scalar_values(value)
        spans = by_slot.get(str(slot), [])
        if not spans:
            stats["unanchored_slots"] += 1
            issues.append(issue("SLOT_HAS_NO_SOURCE_SPAN", "WARNING", sid, "The proposition slot has no direct evidence span; it may be a rule-supplied constant or an inferred value.", slot=slot, value=value, interpretation="not directly source-anchored"))
            continue
        for scalar in values:
            if scalar is None:
                continue
            if not any(value_matches_evidence(scalar, str(ev.get("text", ""))) for ev in spans):
                # A source span may represent a phrase while the slot is a normalized value.
                joined = " ".join(str(ev.get("text", "")) for ev in spans)
                if parse_number(scalar) is None and norm_text(scalar) in norm_text(joined):
                    continue
                issues.append(issue("SLOT_VALUE_DIFFERS_FROM_EVIDENCE", "WARNING", sid, "The normalized slot value is not an exact textual/numeric match for its linked evidence span.", slot=slot, value=scalar, evidence_texts=[ev.get("text") for ev in spans]))

    # Heuristic context warnings: these are alerts, not semantic resolution.
    if re.search(r"\b(?:they|them|their|it|its|this|these|those|which|who)\b", sentence, re.I):
        pronouns = re.findall(r"\b(?:they|them|their|it|its|this|these|those|which|who)\b", sentence, re.I)
        issues.append(issue("POTENTIAL_REFERENCE_DEPENDENCY", "WARNING", sid, "Sentence contains pronouns or demonstratives that may require context; this audit does not resolve their referents.", terms=pronouns))
    if re.search(r"\b(?:and|while|whereas|but|which|who|that)\b", sentence, re.I) or sentence.count(",") >= 2:
        issues.append(issue("POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE", "INFO", sid, "Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units."))
    if re.search(r"\b(?:approximately|around|about|more than|at least|up to|as much as|no later than|by the end of)\b", sentence, re.I):
        issues.append(issue("QUANTITY_OR_TIME_QUALIFIER_PRESENT", "INFO", sid, "A bound, approximation, or deadline qualifier occurs in the source; verify that the proposition preserves it."))

    # Known arithmetic consistency check for route-composition style slots.
    keys = {str(k): v for k, v in slots.items()}
    converted = keys.get("converted_distance")
    newly = keys.get("newly_constructed_distance")
    total = keys.get("total_route_distance")
    if all(parse_number(v) is not None for v in (converted, newly, total)):
        subtotal = parse_number(converted) + parse_number(newly)
        if subtotal < parse_number(total):
            issues.append(issue("ROUTE_COMPONENTS_BELOW_REPORTED_TOTAL", "WARNING", sid, "The sum of captured route components is below the captured total/bound.", component_sum=subtotal, total_or_bound=total))
        elif subtotal > parse_number(total):
            # If source says 'more than', components exceeding the numeric lower bound are consistent.
            if re.search(r"\bmore than\b", sentence, re.I):
                issues.append(issue("ROUTE_COMPONENTS_EXCEED_LOWER_BOUND", "INFO", sid, "Component sum exceeds the stated lower bound; this is not inherently contradictory.", component_sum=subtotal, lower_bound=total))
            else:
                issues.append(issue("ROUTE_COMPONENTS_EXCEED_REPORTED_TOTAL", "WARNING", sid, "Captured route components sum to more than the reported total.", component_sum=subtotal, reported_total=total))


def build_report(input_dir: Path) -> dict[str, Any]:
    source_path = input_dir / "development" / "development_sentences.json"
    predictions_path = input_dir / "output" / "predictions.json"
    unsupported_path = input_dir / "output" / "unsupported.json"
    summary_path = input_dir / "output" / "run_summary.json"
    for p in (source_path, predictions_path, unsupported_path, summary_path):
        if not p.is_file():
            raise FileNotFoundError(f"Required Phase 0.3E artifact not found: {p}")

    source_bytes = source_path.read_bytes()
    sources = load_json(source_path)
    predictions = load_json(predictions_path)
    unsupported = load_json(unsupported_path)
    source_summary = load_json(summary_path)
    issues: list[dict[str, Any]] = []
    stats: Counter[str] = Counter()

    if not all(isinstance(x, list) for x in (sources, predictions, unsupported)):
        raise ValueError("Expected development_sentences.json, predictions.json, and unsupported.json to contain JSON arrays.")

    source_by_id: dict[str, dict[str, Any]] = {}
    for row in sources:
        sid = str(row.get("id"))
        if sid in source_by_id:
            issues.append(issue("DUPLICATE_SOURCE_ID", "ERROR", sid, "The canonical source input contains a duplicate sentence ID."))
        source_by_id[sid] = row

    pred_by_id: dict[str, dict[str, Any]] = {}
    for row in predictions:
        sid = str(row.get("id"))
        if sid in pred_by_id:
            issues.append(issue("DUPLICATE_PREDICTION_ID", "ERROR", sid, "The prediction file contains a duplicate sentence ID."))
        pred_by_id[sid] = row

    unsupported_by_id: dict[str, dict[str, Any]] = {}
    for row in unsupported:
        sid = str(row.get("id"))
        if sid in unsupported_by_id:
            issues.append(issue("DUPLICATE_UNSUPPORTED_ID", "ERROR", sid, "The unsupported file contains a duplicate sentence ID."))
        unsupported_by_id[sid] = row

    src_ids, pred_ids, unsup_ids = set(source_by_id), set(pred_by_id), set(unsupported_by_id)
    for sid in sorted(pred_ids - src_ids):
        issues.append(issue("UNKNOWN_PREDICTION_ID", "ERROR", sid, "Prediction ID is not present in the canonical input."))
    for sid in sorted(unsup_ids - src_ids):
        issues.append(issue("UNKNOWN_UNSUPPORTED_ID", "ERROR", sid, "Unsupported-list ID is not present in the canonical input."))
    for sid in sorted(src_ids - pred_ids):
        issues.append(issue("INPUT_SENTENCE_MISSING_FROM_PREDICTIONS", "ERROR", sid, "Input sentence has no corresponding record in predictions.json."))
    for sid in sorted(pred_ids & src_ids):
        if pred_by_id[sid].get("sentence") != source_by_id[sid].get("text"):
            issues.append(issue("PREDICTION_SENTENCE_MISMATCH", "ERROR", sid, "Prediction sentence differs from the canonical development input."))

    # In Phase 0.3E, predictions.json contains ALL 24 records (both statuses).
    # unsupported.json is a secondary list containing the 10 UNSUPPORTED records.
    status_unsupported_ids = {sid for sid, row in pred_by_id.items() if row.get("status") == "UNSUPPORTED"}
    status_candidate_ids = {sid for sid, row in pred_by_id.items() if row.get("status") == "CANDIDATE_MATCH"}
    for sid, row in pred_by_id.items():
        if row.get("status") not in {"CANDIDATE_MATCH", "UNSUPPORTED"}:
            issues.append(issue("UNKNOWN_PREDICTION_STATUS", "ERROR", sid, "Prediction record has an unrecognized status.", status=row.get("status")))
    for sid in sorted(status_unsupported_ids - unsup_ids):
        issues.append(issue("UNSUPPORTED_RECORD_MISSING_FROM_UNSUPPORTED_LIST", "ERROR", sid, "Prediction is marked UNSUPPORTED but is absent from unsupported.json."))
    for sid in sorted(unsup_ids - status_unsupported_ids):
        issues.append(issue("UNSUPPORTED_LIST_STATUS_MISMATCH", "ERROR", sid, "unsupported.json contains an ID not marked UNSUPPORTED in predictions.json."))
    for sid in sorted(unsup_ids & status_unsupported_ids):
        if unsupported_by_id[sid].get("sentence") != pred_by_id[sid].get("sentence"):
            issues.append(issue("UNSUPPORTED_SENTENCE_TEXT_MISMATCH", "ERROR", sid, "unsupported.json sentence text differs from the matching predictions.json record."))
        if unsupported_by_id[sid].get("sentence") != source_by_id[sid].get("text"):
            issues.append(issue("UNSUPPORTED_SENTENCE_SOURCE_MISMATCH", "ERROR", sid, "unsupported.json sentence text differs from the canonical input sentence."))

    for sid in sorted(status_candidate_ids & src_ids):
        audit_prediction(pred_by_id[sid], source_by_id[sid], issues, stats)

    # Validate the summary's counts against statuses in predictions.json.
    declared_count = source_summary.get("sentences")
    if declared_count != len(sources):
        issues.append(issue("RUN_SUMMARY_SENTENCE_COUNT_MISMATCH", "ERROR", None, "Run summary sentence count differs from the input array.", declared=declared_count, actual=len(sources)))
    declared_status = source_summary.get("status_counts") or {}
    actual_status = {"CANDIDATE_MATCH": len(status_candidate_ids), "UNSUPPORTED": len(status_unsupported_ids)}
    if declared_status.get("CANDIDATE_MATCH") != actual_status["CANDIDATE_MATCH"] or declared_status.get("UNSUPPORTED") != actual_status["UNSUPPORTED"]:
        issues.append(issue("RUN_SUMMARY_STATUS_COUNTS_MISMATCH", "ERROR", None, "Run summary status counts differ from status counts in predictions.json.", declared=declared_status, actual=actual_status))

    input_hash = sha256_bytes(source_bytes)
    if input_hash != EXPECTED_INPUT_SHA256:
        issues.append(issue("INPUT_HASH_DIFFERS_FROM_PHASE03E_BUILD", "WARNING", None, "The input file hash differs from the hash recorded for the Phase 0.3E development corpus.", expected=EXPECTED_INPUT_SHA256, actual=input_hash))
    if source_summary.get("input_sha256") != input_hash:
        issues.append(issue("SUMMARY_INPUT_HASH_MISMATCH", "ERROR", None, "Phase 0.3E run summary hash does not match the supplied input file.", summary_hash=source_summary.get("input_sha256"), actual_hash=input_hash))

    severity_counts = Counter(x["severity"] for x in issues)
    return {
        "phase": "0.3G",
        "audit_type": "deterministic_artifact_and_trace_integrity_audit",
        "input_files": {
            "sentences": "development/development_sentences.json",
            "predictions": "output/predictions.json",
            "unsupported": "output/unsupported.json",
            "run_summary": "output/run_summary.json",
        },
        "input_sha256": input_hash,
        "expected_phase03e_input_sha256": EXPECTED_INPUT_SHA256,
        "counts": {
            "source_sentences": len(sources),
            "prediction_records": len(predictions),
            "candidate_predictions": len(status_candidate_ids),
            "unsupported_sentences": len(status_unsupported_ids),
            "evidence_spans": sum(len((p.get("evidence") or [])) for p in predictions if p.get("status") == "CANDIDATE_MATCH"),
            "unanchored_slots": stats["unanchored_slots"],
            "issues": len(issues),
            "by_severity": dict(severity_counts),
        },
        "integrity": {
            "prediction_ids_match_source_ids": pred_ids == src_ids,
            "unsupported_ids_match_status_in_predictions": unsup_ids == status_unsupported_ids,
            "all_inputs_have_prediction_records": pred_ids == src_ids,
            "input_hash_matches_phase03e_build": input_hash == EXPECTED_INPUT_SHA256,
            "run_summary_matches_artifacts": not any(x["code"].startswith("RUN_SUMMARY") or x["code"] == "SUMMARY_INPUT_HASH_MISMATCH" for x in issues),
        },
        "issues": issues,
        "interpretation_limits": [
            "A correct source span proves only that the recorded text occurs at the stated offsets; it does not prove that the slot is semantically correct.",
            "A slot without a span may be a rule-supplied constant or inference; this audit flags it but cannot decide whether it is justified.",
            "Heuristic pronoun, qualifier, and compound-sentence alerts are review prompts, not NLP resolution.",
            "The audit cannot discover missing propositions or omitted slots without a trusted reference annotation.",
            "The audit does not verify external source truth, factual accuracy, or independent generalization.",
            "The 24-sentence corpus is development data because Phase 0.3E rules were designed after inspection; no held-out accuracy claim is possible.",
        ],
        "natural_image_connection": "If later validated, proposition slots and relations may form candidate semantic graph nodes/edges that could be explored as landmarks for mathematical paths in natural images. This phase does not encode text into images or demonstrate image compression.",
    }


def write_markdown(report: dict[str, Any], path: Path) -> None:
    c = report["counts"]
    lines = [
        "# Phase 0.3G — Artifact and Evidence-Trace Audit", "",
        "## Scope", "",
        "This audit checks the actual Phase 0.3E JSON artifacts: input/prediction correspondence, IDs, run-summary consistency, source-text offsets, evidence-to-slot links, and heuristic review flags.", "",
        "It does **not** establish semantic correctness, factual truth, completeness, or generalization.", "",
        "## Counts", "",
        f"- Source sentences: {c['source_sentences']}",
        f"- Candidate predictions: {c['candidate_predictions']}",
        f"- Unsupported sentences: {c['unsupported_sentences']}",
        f"- Evidence spans: {c['evidence_spans']}",
        f"- Slots without direct source spans: {c['unanchored_slots']}",
        f"- Issues: {c['issues']} ({c['by_severity']})", "",
        "## Integrity", "",
    ]
    for k, v in report["integrity"].items():
        lines.append(f"- `{k}`: **{v}**")
    lines += ["", "## Issues", ""]
    if not report["issues"]:
        lines.append("No audit issues were detected by the implemented checks.")
    else:
        for row in report["issues"]:
            lines.append(f"- **{row['severity']} — {row['code']}** — {row.get('sentence_id') or 'GLOBAL'}: {row['message']}")
            if row.get("details"):
                lines.append(f"  - Details: `{json.dumps(row['details'], ensure_ascii=False, sort_keys=True)}`")
    lines += ["", "## Interpretation limits", ""]
    lines.extend(f"- {x}" for x in report["interpretation_limits"])
    lines += ["", "## Connection to the main Knowledge Compression idea", "", report["natural_image_connection"], ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit Phase 0.3E artifact integrity and evidence traces.")
    ap.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    ap.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = ap.parse_args()
    report = build_report(args.input_dir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "phase03g_audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_markdown(report, args.output_dir / "phase03g_audit.md")
    print(json.dumps({"phase": report["phase"], "counts": report["counts"], "integrity": report["integrity"]}, ensure_ascii=False, indent=2))
    print(f"Reports written to: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
