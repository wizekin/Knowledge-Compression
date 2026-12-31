#!/usr/bin/env python3
"""Run the Phase-0 miniature Knowledge Capsule experiment."""
from __future__ import annotations
import argparse, bz2, hashlib, json, lzma, subprocess, sys, zlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def canonical_json(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", type=Path, default=ROOT)
    args = ap.parse_args()
    wd = args.workdir.resolve()
    capsule_path = wd / "capsule.json"
    numeric_path = wd / "capsule.kcnum"
    decoded_path = wd / "decoded_capsule.json"
    plain_path = wd / "plain_language_baseline.txt"
    data_pbm_path = wd / "capsule_data.pbm"
    pbm_recovered_numeric_path = wd / "capsule_from_pbm.kcnum"
    pbm_decoded_path = wd / "decoded_capsule_from_pbm.json"

    subprocess.run([sys.executable, str(wd / "encode_phase0.py"), str(capsule_path), str(numeric_path)], check=True)
    subprocess.run([sys.executable, str(wd / "decode_phase0.py"), str(numeric_path), str(decoded_path)], check=True)
    # The PBM is the actual data bitstream, not a drawing of the graph.
    subprocess.run([sys.executable, str(wd / "encode_kcnum_to_pbm.py"), str(numeric_path), str(data_pbm_path)], check=True)
    subprocess.run([sys.executable, str(wd / "decode_pbm_to_kcnum.py"), str(data_pbm_path), str(pbm_recovered_numeric_path)], check=True)
    subprocess.run([sys.executable, str(wd / "decode_phase0.py"), str(pbm_recovered_numeric_path), str(pbm_decoded_path)], check=True)
    # Keep only the PNG as an optional human-readable graph preview.
    subprocess.run([sys.executable, str(wd / "render_visual.py"), str(capsule_path), "--png", str(wd / "knowledge_capsule_graph_preview.png"), "--pbm", str(wd / "knowledge_capsule_graph_preview.pbm")], check=True)

    original = json.loads(capsule_path.read_text(encoding="utf-8"))
    decoded = json.loads(decoded_path.read_text(encoding="utf-8"))
    decoded_from_pbm = json.loads(pbm_decoded_path.read_text(encoding="utf-8"))
    numeric = numeric_path.read_bytes()
    pbm_recovered_numeric = pbm_recovered_numeric_path.read_bytes()
    pbm_roundtrip = numeric == pbm_recovered_numeric
    roundtrip = canonical_json(original) == canonical_json(decoded) == canonical_json(decoded_from_pbm)
    assert pbm_roundtrip, "PBM raster did not reproduce the numeric stream byte-for-byte"
    assert roundtrip, "Capsule round-trip mismatch"

    sources = {s["id"]: s for s in decoded["sources"]}
    evidence_by_id = {e["id"]: e for e in decoded["evidence"]}
    claims = decoded["claims"]
    claims_by_id = {c["id"]: c for c in claims}

    def supporting_sources(claim):
        return sorted({evidence_by_id[eid]["source_id"] for eid in claim["evidence_ids"]})

    # Query tests are deliberately simple deterministic traversals over typed records.
    cl002 = claims_by_id["CL002"]
    cl003 = claims_by_id["CL003"]
    cl006 = claims_by_id["CL006"]
    cl025 = claims_by_id["CL025"]
    cl027 = claims_by_id["CL027"]
    cl012 = claims_by_id["CL012"]
    cl013 = claims_by_id["CL013"]
    cl008 = claims_by_id["CL008"]
    cl009 = claims_by_id["CL009"]

    predicate_counts = Counter(c["predicate"] for c in claims)
    query_tests = [
        {"question":"Who is the producer named for renewable hydrogen at Lingen?","answer":"RWE Generation SE","passed":cl002["arguments"]["producer"] == "E002"},
        {"question":"Where did the first reported Lingen hydrogen delivery reach?","answer":"Marl","passed":cl003["arguments"]["destination"] == "E004"},
        {"question":"What full project capacity is stated, and what is its planned timing?","answer":"300 MW; scheduled for 2027","passed":cl006["arguments"]["capacity"] == "E032" and cl006["qualifiers"].get("effective_by") == "E038"},
        {"question":"What was ACER's reported offtake status at FID?","answer":"Not publicly secured at FID","passed":cl025["arguments"]["status"] == "E027" and cl025["qualifiers"].get("temporal_scope") == "at FID in 2024"},
        {"question":"What later offtake status did ACER identify?","answer":"Anchor offtake secured after FID","passed":cl027["arguments"]["status"] == "E029" and cl027["qualifiers"].get("temporal_scope") == "after FID"},
        {"question":"What two use cases does Evonik report for renewable hydrogen at Marl?","answer":"Energy carrier; chemical feedstock for industrial processes","passed":cl012["arguments"]["use"] == "E023" and cl013["arguments"]["use"] == "E024"},
        {"question":"Does ACER's FID statement conflict with later anchor offtake?","answer":"No. The first status is explicitly at the September 2024 FID; the second is after FID.","passed":cl025["qualifiers"].get("temporal_scope") == "at FID in 2024" and cl027["qualifiers"].get("temporal_scope") == "after FID"},
        {"question":"Which pipeline operators are named by both RWE and Evonik?","answer":"Nowega and OGE","passed":cl008["arguments"]["operator"] == "E009" and cl009["arguments"]["operator"] == "E010" and all(len(supporting_sources(c)) == 2 for c in (cl008,cl009))},
        {"question":"What context groups these sources and claims?","answer":"The GET H2 Nukleus production-to-industrial-use chain from Lingen to Marl, with FID and 2026 updates kept in their temporal scope.","passed":len(decoded["contexts"]) == 1 and len(decoded["contexts"][0]["claim_ids"]) == len(claims) and set(decoded["contexts"][0]["source_ids"]) == set(sources)},
        {"question":"Which predicate definitions are reused most often?","answer":"NETWORK_OPERATED_BY (3), AVAILABLE_FOR_USE_AT (3), RECEIVES_FUNDING_FROM (3), and HAS_TOTAL_PROJECT_CAPACITY (2).","passed":predicate_counts.get("P006") == 3 and predicate_counts.get("P007") == 3 and predicate_counts.get("P008") == 3 and predicate_counts.get("P016") == 2},
    ]

    # Validate referential integrity and exact role coverage in the decoded object.
    concept_ids = {x["id"] for x in decoded["concepts"]}
    predicate_by_id = {x["id"]: x for x in decoded["predicates"]}
    integrity = {
        "all_claim_predicates_resolve": all(c["predicate"] in predicate_by_id for c in claims),
        "all_argument_roles_match_predicate_definitions": all(set(c["arguments"]) == set(predicate_by_id[c["predicate"]]["ordered_roles"]) for c in claims),
        "all_string_arguments_resolve_to_concepts": all(v in concept_ids for c in claims for v in c["arguments"].values() if isinstance(v, str)),
        "all_evidence_ids_resolve": all(eid in evidence_by_id for c in claims for eid in c["evidence_ids"]),
        "all_evidence_sources_resolve": all(e["source_id"] in sources for e in decoded["evidence"]),
        "all_claim_contexts_resolve": all(c.get("context_id") in {x["id"] for x in decoded["contexts"]} for c in claims),
        "all_context_sources_and_claims_resolve": all(all(sid in sources for sid in ctx["source_ids"]) and all(cid in {c["id"] for c in claims} for cid in ctx["claim_ids"]) for ctx in decoded["contexts"]),
    }
    assert all(integrity.values()), f"Capsule integrity failure: {integrity}"

    # Count shared propositions supported by at least two distinct source records.
    multi_source = [c for c in claims if len(supporting_sources(c)) >= 2]
    source_overlap = {}
    for c in claims:
        srcs = supporting_sources(c)
        if len(srcs) >= 2:
            source_overlap[c["id"]] = srcs
    overlap_detail = [
        {"claim_id": c["id"], "predicate": c["predicate"], "claim": c["human_gloss"], "source_ids": supporting_sources(c)}
        for c in multi_source
    ]

    plain = plain_path.read_bytes()
    json_raw = capsule_path.read_bytes()
    pbm = data_pbm_path.read_bytes()
    graph_preview_pbm = (wd / "knowledge_capsule_graph_preview.pbm").read_bytes()
    pbm_parts = pbm.split(b"\n", 2)
    pbm_width, pbm_height = map(int, pbm_parts[1].split())
    pbm_raster = pbm_parts[2]
    encoder_bytes = (wd / "encode_phase0.py").stat().st_size
    decoder_bytes = (wd / "decode_phase0.py").stat().st_size
    renderer_bytes = (wd / "render_visual.py").stat().st_size
    pbm_encoder_bytes = (wd / "encode_kcnum_to_pbm.py").stat().st_size
    pbm_decoder_bytes = (wd / "decode_pbm_to_kcnum.py").stat().st_size

    def compress_sizes(data):
        return {
            "zlib_9_bytes": len(zlib.compress(data, 9)),
            "bz2_9_bytes": len(bz2.compress(data, 9)),
            "xz_9_bytes": len(lzma.compress(data, preset=9)),
        }

    report = {
        "experiment": "KC Phase 0 — miniature overlapping-source demonstration",
        "date": "2026-12-28",
        "status": "PARTIAL_PASS",
        "counts": {
            "sources": len(decoded["sources"]),
            "contexts": len(decoded["contexts"]),
            "concepts": len(decoded["concepts"]),
            "predicate_definitions": len(decoded["predicates"]),
            "claims": len(claims),
            "evidence_records": len(decoded["evidence"]),
            "claims_supported_by_2_or_more_sources": len(multi_source),
        },
        "roundtrip": {
            "independent_decoder": True,
            "canonical_object_exact_match": roundtrip,
            "pbm_bitstream_roundtrip_byte_exact": pbm_roundtrip,
            "pbm_decoded_canonical_object_exact_match": canonical_json(original) == canonical_json(decoded_from_pbm),
            "pbm_dimensions_pixels": {"width": pbm_width, "height": pbm_height, "pixel_count": pbm_width * pbm_height},
            "decoded_claims": len(decoded["claims"]),
            "query_tests_passed": sum(1 for q in query_tests if q["passed"]),
            "query_tests_total": len(query_tests),
            "query_tests": query_tests,
        },
        "source_overlap": source_overlap,
        "multi_source_claim_details": overlap_detail,
        "predicate_reuse_counts": {predicate_by_id[k]["label"]: v for k, v in sorted(predicate_counts.items()) if v > 1},
        "integrity_checks": integrity,
        "size_bytes": {
            "capsule_json_raw": len(json_raw),
            "capsule_json_compressed": compress_sizes(json_raw),
            "plain_language_baseline_raw": len(plain),
            "plain_language_baseline_compressed": compress_sizes(plain),
            "numeric_codec_raw_includes_its_string_table_and_structure": len(numeric),
            "numeric_codec_compressed": compress_sizes(numeric),
            "pbm_data_bitstream_total": len(pbm),
            "pbm_data_bitstream_raster_bytes": len(pbm_raster),
            "pbm_header_bytes": len(pbm) - len(pbm_raster),
            "pbm_graph_preview_visual_only": len(graph_preview_pbm),
            "encoder_source_code": encoder_bytes,
            "independent_decoder_source_code": decoder_bytes,
            "pbm_bitstream_encoder_source_code": pbm_encoder_bytes,
            "pbm_bitstream_decoder_source_code": pbm_decoder_bytes,
            "optional_graph_renderer_source_code": renderer_bytes,
        },
        "checks": {
            "concept_ids_independent_of_labels": (len({x["id"] for x in decoded["concepts"]}) == len(decoded["concepts"]) and all(x["id"] != x["label"] for x in decoded["concepts"])),
            "predicate_roles_explicit": all(isinstance(x.get("ordered_roles"), list) and bool(x["ordered_roles"]) for x in decoded["predicates"]),
            "claims_separate_from_predicates": (not ({x["id"] for x in decoded["claims"]} & {x["id"] for x in decoded["predicates"]}) and all(x.get("predicate") in {p["id"] for p in decoded["predicates"]} for x in decoded["claims"])),
            "evidence_separate_from_claims": (not ({x["id"] for x in decoded["evidence"]} & {x["id"] for x in decoded["claims"]}) and all(set(x.get("evidence_ids", [])) <= {e["id"] for e in decoded["evidence"]} for x in decoded["claims"])),
            "multi_source_support_preserved": any(len({next((e["source_id"] for e in decoded["evidence"] if e["id"] == eid), None) for eid in x.get("evidence_ids", [])}) > 1 for x in decoded["claims"]),
            "fid_status_and_later_status_separated_by_time": (any(x["id"] == "CL025" and x.get("qualifiers", {}).get("temporal_scope") == "at FID in 2024" for x in decoded["claims"]) and any(x["id"] == "CL027" and x.get("qualifiers", {}).get("temporal_scope") == "after FID" for x in decoded["claims"])),
            "evidence_note_hashes_present": all("evidence_notes_sha256" in s for s in decoded["sources"]),
            **integrity,
        },
        "limitations": [
            "Claims were curated manually from three real sources; automatic extraction from raw articles was not tested.",
            "The source capture stores selected excerpts and locators, not complete source snapshots or complete HTML/PDF bytes.",
            "The capsule_data.pbm file is the actual binary PBM P4 bitstream: each pixel is one bit of capsule.kcnum (1=black, 0=white), and the PBM raster reproduces the numeric stream byte-for-byte.",
            "The optional knowledge_capsule_graph_preview.pbm is only a human-readable graph drawing and is not the encoded data file.",
            "The numeric codec is a simple lossless string-table/varint serializer, not the final Unique Number Formula codec.",
            "This test does not establish general language understanding, autonomous semantic learning, natural-image semantic addressing, or a storage-efficiency win.",
            "The plain-language baseline is a hand-authored, provenance-bearing summary of the same propositions, not the original full source articles."
        ]
    }
    (wd / "phase0_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"roundtrip":roundtrip,"counts":report["counts"],"sizes":report["size_bytes"],"query_tests":report["roundtrip"]["query_tests_passed"]}, indent=2))

if __name__ == "__main__":
    main()
