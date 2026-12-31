"""Evidence-based, track-specific Phase 0 decision logic."""
from __future__ import annotations
from collections import Counter



def evaluate_fixed_queries(capsule: dict) -> dict:
    """Re-run the ten deterministic Phase 0 lookups on a legacy capsule."""
    sources = {item["id"]: item for item in capsule["sources"]}
    evidence_by_id = {item["id"]: item for item in capsule["evidence"]}
    claims = capsule["claims"]
    claims_by_id = {item["id"]: item for item in claims}

    def supporting_sources(claim: dict) -> list[str]:
        return sorted({evidence_by_id[eid]["source_id"] for eid in claim["evidence_ids"]})

    cl002, cl003, cl006 = (claims_by_id[key] for key in ("CL002", "CL003", "CL006"))
    cl025, cl027 = (claims_by_id[key] for key in ("CL025", "CL027"))
    cl012, cl013 = (claims_by_id[key] for key in ("CL012", "CL013"))
    cl008, cl009 = (claims_by_id[key] for key in ("CL008", "CL009"))
    predicate_counts = Counter(item["predicate"] for item in claims)
    checks = [
        ("Q01", cl002["arguments"]["producer"] == "E002"),
        ("Q02", cl003["arguments"]["destination"] == "E004"),
        ("Q03", cl006["arguments"]["capacity"] == "E032" and cl006["qualifiers"].get("effective_by") == "E038"),
        ("Q04", cl025["arguments"]["status"] == "E027" and cl025["qualifiers"].get("temporal_scope") == "at FID in 2024"),
        ("Q05", cl027["arguments"]["status"] == "E029" and cl027["qualifiers"].get("temporal_scope") == "after FID"),
        ("Q06", cl012["arguments"]["use"] == "E023" and cl013["arguments"]["use"] == "E024"),
        ("Q07", cl025["qualifiers"].get("temporal_scope") == "at FID in 2024" and cl027["qualifiers"].get("temporal_scope") == "after FID"),
        ("Q08", cl008["arguments"]["operator"] == "E009" and cl009["arguments"]["operator"] == "E010"
         and all(len(supporting_sources(item)) == 2 for item in (cl008, cl009))),
        ("Q09", len(capsule["contexts"]) == 1
         and len(capsule["contexts"][0]["claim_ids"]) == len(claims)
         and set(capsule["contexts"][0]["source_ids"]) == set(sources)),
        ("Q10", predicate_counts.get("P006") == 3 and predicate_counts.get("P007") == 3
         and predicate_counts.get("P008") == 3 and predicate_counts.get("P016") == 2),
    ]
    return {
        "total": len(checks),
        "passed": sum(1 for _, passed in checks if passed),
        "tests": [{"id": test_id, "passed": bool(passed)} for test_id, passed in checks],
    }


def assess_phase0(schema: dict, provenance: dict, patterns: dict, decoder: dict) -> dict:
    migrations = schema.get("migration_vectors", [])
    schema_ok = (
        schema.get("status") == "PASS"
        and schema.get("canonical_repeatability") is True
        and len(migrations) == 2
        and all(item.get("validation", {}).get("valid") is True for item in migrations)
    )

    provenance_rows = provenance.get("results", [])
    provenance_ok = (
        provenance.get("status") == "PASS"
        and len(provenance_rows) == 2
        and all(row.get("verification", {}).get("status") == "PASS" for row in provenance_rows)
    )
    snapshot_count = sum(row.get("verification", {}).get("snapshots_verified", 0) for row in provenance_rows)
    locator_count = sum(row.get("verification", {}).get("locators_verified", 0) for row in provenance_rows)
    evidence_span_count = sum(row.get("verification", {}).get("evidence_spans_verified", 0) for row in provenance_rows)
    full_document_count = sum(row.get("verification", {}).get("full_publisher_document_hashes", 0) for row in provenance_rows)

    held = patterns.get("held_out", {})
    cost = patterns.get("cost", {})
    baselines = cost.get("baselines", {})
    exact_pattern_decode = (
        held.get("exact_reconstruction") is True
        and patterns.get("integrity", {}).get("exact_hash_match") is True
    )
    pattern_count = held.get("claims", 0)
    pattern_matches = held.get("pattern_encoded", 0)
    reuse_status = (
        "NEGATIVE_ON_TESTED_CORPUS"
        if pattern_count > 0 and pattern_matches == 0 and exact_pattern_decode
        else "POSITIVE_ON_TESTED_CORPUS"
        if pattern_count > 0 and pattern_matches > 0 and exact_pattern_decode
        else "NOT_ESTABLISHED"
    )
    total = cost.get("total_bytes")
    measured_baselines = {
        key: baselines.get(key)
        for key in ("raw_bytes", "xz_bytes", "zstandard_bytes", "repair_bytes")
    }
    storage_comparisons = {
        key: (total, value, total < value)
        for key, value in measured_baselines.items()
        if isinstance(total, int) and isinstance(value, int)
    }
    storage_status = (
        "NEGATIVE_ON_TESTED_CORPUS"
        if len(storage_comparisons) == 4 and not any(row[2] for row in storage_comparisons.values())
        else "ADVANTAGE_ON_TESTED_CORPUS"
        if len(storage_comparisons) == 4 and all(row[2] for row in storage_comparisons.values())
        else "MIXED_OR_INCOMPLETE"
    )

    canonical = decoder.get("canonical_capsules", {})
    pattern_stream = decoder.get("pattern_stream", {})
    visual = decoder.get("geometry", {})
    pbm = decoder.get("pbm_p4", {})
    decoding_ok = (
        decoder.get("status") == "PASS"
        and canonical.get("canonical_roundtrip_equal") is True
        and pattern_stream.get("exact_object_reconstruction") is True
        and pattern_stream.get("decoded_sha256") == pattern_stream.get("expected_sha256")
        and visual.get("exact_specification_reconstruction") is True
        and pbm.get("status") == "PASS"
    )
    source_fidelity = {
        "status": "NOT_ESTABLISHED",
        "reason": (
            "The capsule records are manually curated and the available phases do not "
            "perform a complete independent source-field-to-capsule comparison. "
            "Schema validation, hashes and excerpt provenance establish structure and byte identity, "
            "not that every source fact or distinction was faithfully captured."
        ),
    }
    visual_status = (
        "UNMEASURED"
        if "NOT_IMPLEMENTED" in str(visual.get("semantic_pixel_to_vector_reconstruction", ""))
        else "REQUIRES_TASK_EVIDENCE"
    )

    architecture_go = schema_ok and provenance_ok and decoding_ok
    return {
        "phase": "0.3X",
        "status": "PASS" if architecture_go else "FAIL",
        "classification": "INTEGRATED_PHASE_0_TRACK_DECISION",
        "scorecards": {
            "knowledge_field_fidelity": source_fidelity,
            "exact_decoding": {
                "status": "PASS_BOUNDED" if decoding_ok else "FAIL",
                "scope": "canonical objects, excerpt provenance, pattern stream, abstract geometry specification, and PBM P4 raster/sidecar",
                "independent_implementation": "separate Python implementation; not cross-language",
                "publisher_document_bytes_verified": full_document_count,
            },
            "automatic_pattern_reuse": {
                "status": reuse_status,
                "training_claims": patterns.get("training", {}).get("claims"),
                "learned_patterns": patterns.get("training", {}).get("patterns"),
                "held_out_claims": pattern_count,
                "held_out_pattern_matches": pattern_matches,
                "held_out_coverage_percent": held.get("coverage_percent"),
                "exact_reconstruction": exact_pattern_decode,
                "scope": "one small, single-topic incremental corpus; not independent-domain validation",
            },
            "storage_efficiency": {
                "status": storage_status,
                "complete_pattern_codec_bytes": total,
                "measured_baselines_bytes": measured_baselines,
                "codec_smaller_than_baseline": {key: row[2] for key, row in storage_comparisons.items()},
                "scope": "same 13 held-out claims; full pattern model, payload and framing counted; shared schema/runtime excluded",
            },
            "visual_usefulness": {
                "status": visual_status,
                "synthetic_pbm_dimensions": [pbm.get("width"), pbm.get("height")],
                "pixel_to_semantic_vector_decoding": visual.get("semantic_pixel_to_vector_reconstruction"),
                "scope": "no natural photograph task, no semantic pixel decoder, and no measured advantage over simpler representations",
            },
        },
        "structural_gates": {
            "canonical_schema_and_migration": "PASS" if schema_ok else "FAIL",
            "captured_excerpt_provenance": "PASS" if provenance_ok else "FAIL",
            "independent_decoder_conformance": "PASS" if decoding_ok else "FAIL",
            "provenance_totals": {
                "snapshots_verified": snapshot_count,
                "locators_verified": locator_count,
                "evidence_spans_verified": evidence_span_count,
                "full_publisher_document_hashes": full_document_count,
            },
        },
        "decisions": {
            "main_phase_1_knowledge_architecture": (
                "PROCEED_WITH_LIMITS" if architecture_go else "HOLD"
            ),
            "compression_claim": (
                "TESTED_ADVANTAGE_ONLY_ON_THIS_CORPUS; no general compression claim"
                if storage_status == "ADVANTAGE_ON_TESTED_CORPUS"
                else "DO_NOT_CLAIM_COMPRESSION; tested pattern codec loses to measured baselines"
                if storage_status == "NEGATIVE_ON_TESTED_CORPUS"
                else "NO_COMPRESSION_CONCLUSION; results are mixed or incomplete"
            ),
            "new_visual_language_or_natural_image_work": "HOLD; no demonstrated visual task advantage or pixel-to-semantic decoder",
            "phase_0_3U_G": "DEFER; no specific unresolved geometry question justifies making it a prerequisite",
            "E001": "OPTIONAL; not required to close Phase 0 and not run in this decision",
        },
        "next_scope": {
            "phase": "Main Phase 1",
            "allowed": [
                "specify and generalise the versioned Knowledge Capsule architecture",
                "define explicit source-field fidelity contracts and deterministic structured-source tests",
                "preserve unknown, absent, contradictory and unresolved states without inference",
            ],
            "not_authorised_by_this_decision": [
                "claiming automatic open-domain prose understanding",
                "claiming a compression advantage",
                "claiming natural-image semantic encoding or decoding",
                "treating manually curated capsules as independently validated source truth",
            ],
        },
        "visual_carrier_connection": (
            "The knowledge structures are potential symbolic inputs to a future visual carrier. "
            "The current PBM result verifies a synthetic raster and its sidecar only. Because "
            "held-out structural reuse was zero and no pixel-to-semantic decoder or task advantage "
            "exists, the evidence does not yet justify mapping these structures onto natural-image patterns."
        ),
    }
