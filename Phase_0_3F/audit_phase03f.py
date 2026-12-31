#!/usr/bin/env python3
"""Automated structural/provenance audit for frozen Phase 0.3E development outputs.

This audit verifies record integrity and evidence offsets only. It does not score
semantic correctness, factual truth, or natural-language understanding.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any

SOURCE_SHA256 = "86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583"
PREDICTIONS_SHA256 = "fbb7e6fe6c3de192f1e9e39814793f0fc5dc30ea1101258b64dd8cba106937fb"
EXTRACTOR_SHA256 = "5deb309c58b84561813cdef7f30fc14f4dc0cda51a4b05f1b1cfe755b9131696"
SUMMARY_SHA256 = "e45bc21b0aaab0d26a8d48c64c9e333e0987158819022f12599180c1c15bd308"

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def validate_records(sentences: list[dict[str, Any]], predictions: list[dict[str, Any]]) -> dict[str, Any]:
    if not isinstance(sentences, list) or not isinstance(predictions, list):
        raise ValueError("Sentences and predictions must both be JSON arrays.")
    source_ids = [x.get("id") for x in sentences]
    pred_ids = [x.get("id") for x in predictions]
    if any(not isinstance(x, str) or not x for x in source_ids + pred_ids):
        raise ValueError("Every record must have a non-empty string ID.")
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("Source sentence IDs are not unique.")
    if len(set(pred_ids)) != len(pred_ids):
        raise ValueError("Prediction IDs are not unique.")
    if source_ids != pred_ids:
        raise ValueError("Prediction IDs/order do not exactly match the source corpus.")

    source_by_id = {x["id"]: x.get("text") for x in sentences}
    if any(not isinstance(x, str) for x in source_by_id.values()):
        raise ValueError("Every source sentence must contain text.")

    counts = {"CANDIDATE_MATCH": 0, "UNSUPPORTED": 0}
    frame_counts: dict[str, int] = {}
    evidence_spans = 0
    candidate_slots = 0
    for prediction in predictions:
        sid = prediction["id"]
        sentence = source_by_id[sid]
        if prediction.get("sentence") != sentence:
            raise ValueError(f"{sid}: prediction sentence differs from frozen input.")
        status = prediction.get("status")
        if status not in counts:
            raise ValueError(f"{sid}: unknown prediction status {status!r}.")
        proposition = prediction.get("proposition")
        if not isinstance(proposition, dict) or not isinstance(proposition.get("slots"), dict):
            raise ValueError(f"{sid}: proposition/slots structure is invalid.")
        evidence = prediction.get("evidence")
        if not isinstance(evidence, list):
            raise ValueError(f"{sid}: evidence must be a list.")

        if status == "CANDIDATE_MATCH":
            counts[status] += 1
            frame = prediction.get("frame_id")
            predicate = proposition.get("predicate")
            if not isinstance(frame, str) or not frame:
                raise ValueError(f"{sid}: candidate has no frame ID.")
            if not isinstance(predicate, str) or not predicate:
                raise ValueError(f"{sid}: candidate has no predicate.")
            if not evidence:
                raise ValueError(f"{sid}: candidate has no source-text spans.")
            frame_counts[frame] = frame_counts.get(frame, 0) + 1
            candidate_slots += len(proposition["slots"])
            seen_spans = set()
            for index, span in enumerate(evidence):
                if not isinstance(span, dict):
                    raise ValueError(f"{sid}: evidence span {index} is not an object.")
                start, end, text = span.get("start"), span.get("end"), span.get("text")
                if not isinstance(span.get("slot"), str) or not span["slot"]:
                    raise ValueError(f"{sid}: evidence span {index} has no slot name.")
                if span["slot"] not in proposition["slots"]:
                    raise ValueError(f"{sid}: evidence span {index} points to an absent proposition slot.")
                if not isinstance(start, int) or not isinstance(end, int):
                    raise ValueError(f"{sid}: evidence span {index} has invalid offsets.")
                if start < 0 or end <= start or end > len(sentence):
                    raise ValueError(f"{sid}: evidence span {index} is out of bounds.")
                if not isinstance(text, str) or sentence[start:end] != text:
                    raise ValueError(f"{sid}: evidence span {index} does not match exact source text.")
                span_key = (span["slot"], start, end, text)
                if span_key not in seen_spans:
                    seen_spans.add(span_key)
                    evidence_spans += 1
        else:
            counts[status] += 1
            if prediction.get("frame_id") is not None:
                raise ValueError(f"{sid}: unsupported record must not claim a frame.")
            if proposition.get("predicate") is not None or proposition["slots"]:
                raise ValueError(f"{sid}: unsupported record must abstain with empty proposition.")
            if evidence:
                raise ValueError(f"{sid}: unsupported record must not claim evidence spans.")

    return {
        "sentence_count": len(sentences),
        "status_counts": counts,
        "candidate_frame_counts": dict(sorted(frame_counts.items())),
        "candidate_slot_count": candidate_slots,
        "exact_source_text_spans_verified": evidence_spans,
        "all_prediction_ids_and_order_match": True,
        "all_candidate_spans_are_exact_substrings": True,
        "all_unsupported_records_abstain_cleanly": True,
    }

def audit_files(sentences_path: Path, predictions_path: Path,
                extractor_path: Path, summary_path: Path) -> dict[str, Any]:
    raw_sentences = sentences_path.read_bytes()
    raw_predictions = predictions_path.read_bytes()
    raw_extractor = extractor_path.read_bytes()
    raw_summary = summary_path.read_bytes()
    hashes = {
        "sentences_sha256": digest(raw_sentences),
        "predictions_sha256": digest(raw_predictions),
        "extractor_sha256": digest(raw_extractor),
        "run_summary_sha256": digest(raw_summary),
    }
    expected = {
        "sentences_sha256": SOURCE_SHA256,
        "predictions_sha256": PREDICTIONS_SHA256,
        "extractor_sha256": EXTRACTOR_SHA256,
        "run_summary_sha256": SUMMARY_SHA256,
    }
    if hashes != expected:
        raise ValueError(f"Frozen Phase 0.3E input/hash mismatch: actual={hashes}")
    sentences = json.loads(raw_sentences)
    predictions = json.loads(raw_predictions)
    prior_summary = json.loads(raw_summary)
    if prior_summary.get("phase") != "0.3E":
        raise ValueError("Frozen run summary has the wrong phase.")
    if prior_summary.get("gold_annotations_read") is not False:
        raise ValueError("Phase 0.3E run summary does not confirm gold isolation.")
    if prior_summary.get("accuracy_scored") is not False or prior_summary.get("independent_validation") is not False:
        raise ValueError("Phase 0.3E development-only status is inconsistent.")
    structural = validate_records(sentences, predictions)
    if structural["status_counts"] != {"CANDIDATE_MATCH": 14, "UNSUPPORTED": 10}:
        raise ValueError("Frozen candidate/abstention counts differ from the recorded Phase 0.3E run.")
    return {
        "phase": "0.3F",
        "audit_type": "AUTOMATED_STRUCTURAL_AND_PROVENANCE_AUDIT",
        "input_hashes": hashes,
        "checks": structural,
        "semantic_correctness_assessed": False,
        "factual_truth_assessed": False,
        "accuracy_scored": False,
        "independent_annotation_required": False,
        "interpretation": (
            "This audit confirms frozen-input integrity, record alignment, exact sentence text, "
            "and evidence-span offsets. It does not establish that extracted predicates or slots "
            "correctly represent sentence meaning, nor that source statements are true."
        ),
    }

def main() -> int:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Audit frozen Phase 0.3E output structure and provenance.")
    parser.add_argument("--sentences", type=Path, default=root/"inputs"/"development_sentences.json")
    parser.add_argument("--predictions", type=Path, default=root/"inputs"/"phase03e_predictions.json")
    parser.add_argument("--extractor", type=Path, default=root/"inputs"/"phase03e_extractor.py")
    parser.add_argument("--run-summary", type=Path, default=root/"inputs"/"phase03e_run_summary.json")
    parser.add_argument("--output-dir", type=Path, default=root/"output")
    args = parser.parse_args()
    report = audit_files(args.sentences, args.predictions, args.extractor, args.run_summary)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir/"phase03f_automated_audit.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    lines = [
        "# Phase 0.3F — Automated structural and provenance audit", "",
        f"- Sentences: {report['checks']['sentence_count']}",
        f"- Candidate matches: {report['checks']['status_counts']['CANDIDATE_MATCH']}",
        f"- Unsupported/abstained: {report['checks']['status_counts']['UNSUPPORTED']}",
        f"- Exact evidence spans checked: {report['checks']['exact_source_text_spans_verified']}",
        f"- Candidate slots present: {report['checks']['candidate_slot_count']}",
        "- Semantic accuracy scored: no",
        "- Independent annotation required: no",
        "", "## What this audit establishes", "",
        "- Frozen Phase 0.3E input, prediction, extractor and run-summary hashes match.",
        "- Prediction IDs and order exactly match the source sentence file.",
        "- Prediction sentence text is unchanged.",
        "- Every candidate evidence span is an exact substring at its recorded offsets.",
        "- Unsupported records contain no guessed predicate, slots or evidence.",
        "", "## What this audit does not establish", "",
        "- Whether candidate predicates or slots correctly interpret sentence meaning.",
        "- Whether the source statements are factually true.",
        "- Whether the extractor generalizes beyond this development corpus.",
        "- Any natural-image understanding, image encoding or compression.",
        "", "This is an automated structural/provenance audit, not an accuracy benchmark."
    ]
    (args.output_dir/"phase03f_automated_audit.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
