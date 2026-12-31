from __future__ import annotations
import json
from pathlib import Path
from independent_decoder import (
    canonical_json_bytes, decode_patterns, decode_visual_spec, parse_json,
    sha256, validate_capsule, verify_p4_sidecar, verify_provenance,
)
ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve().parent
def read(path):
    return parse_json(path.read_bytes())
def main():
    f0=ROOT/"Phase_0_3S/fixtures/phase0_migrated.json"
    f2=ROOT/"Phase_0_3S/fixtures/phase02_migrated.json"
    c0,c2=read(f0),read(f2)
    capsule0,capsule2=validate_capsule(c0),validate_capsule(c2)
    prov0=verify_provenance(c0,read(ROOT/"Phase_0_3T/output/phase0_provenance.json"),ROOT/"Phase_0_3T/output")
    prov2=verify_provenance(c2,read(ROOT/"Phase_0_3T/output/phase02_provenance.json"),ROOT/"Phase_0_3T/output")
    known={x["id"] for x in c0["records"]["claims"]}
    expected=[x for x in c2["records"]["claims"] if x["id"] not in known]
    encoded=read(ROOT/"Phase_0_3V_K/output/heldout_encoded.json")
    decoded=decode_patterns(encoded)
    if canonical_json_bytes(decoded)!=canonical_json_bytes(expected):
        raise AssertionError("independent pattern decoder differs from frozen held-out claims")
    visual=read(ROOT/"Phase_0_3O/output/phase03o_visual_spec.json")
    decoded_visual=decode_visual_spec(visual)
    if canonical_json_bytes(decoded_visual)!=canonical_json_bytes(visual):
        raise AssertionError("geometry grammar decoder did not preserve exact visual specification")
    sidecar=read(ROOT/"Phase_0_3P/output/phase03p_sidecar.json")
    pbm=(ROOT/"Phase_0_3P/output/phase03p_reference.pbm").read_bytes()
    pbm_result=verify_p4_sidecar(visual,sidecar,pbm)
    report={
      "phase":"0.3W","status":"PASS","classification":"INDEPENDENT_DECODER_AND_CROSS_REPRESENTATION_CONFORMANCE",
      "implementation_independence":{"module":"Phase_0_3W/independent_decoder.py","imports_phase_producer_modules":False,
        "contract_implementations":["0.3S canonical capsule parser/validator","0.3T provenance manifest and snapshot verifier","0.3V-K pattern stream decoder","0.3O geometry grammar validator/decoder","0.3P PBM P4 parser and sidecar verifier"]},
      "canonical_capsules":{"phase0":capsule0,"phase02":capsule2,"canonical_roundtrip_equal":(canonical_json_bytes(capsule0)==canonical_json_bytes(parse_json(canonical_json_bytes(capsule0))) and canonical_json_bytes(capsule2)==canonical_json_bytes(parse_json(canonical_json_bytes(capsule2))))},
      "provenance":{"phase0":prov0,"phase02":prov2,"full_publisher_document_bytes_verified":0},
      "pattern_stream":{"encoded_sha256":sha256(canonical_json_bytes(encoded)),"records_decoded":len(decoded),
        "expected_new_claims":len(expected),"exact_object_reconstruction":True,
        "decoded_sha256":sha256(canonical_json_bytes(decoded)),"expected_sha256":sha256(canonical_json_bytes(expected))},
      "geometry":{"visual_spec_sha256":visual["specification_sha256"],"primitives":{
        "locations":visual["summary"]["locations"],"directed_relations":visual["summary"]["directed_relations"],
        "measurements":visual["summary"]["measurements"],"qualifiers":visual["summary"]["qualifier_constraints"],
        "incomplete_relationships":visual["summary"]["incomplete_relationships"],"context_references":visual["summary"]["context_references"]},
        "exact_specification_reconstruction":decoded_visual==visual,
        "semantic_pixel_to_vector_reconstruction":"NOT_IMPLEMENTED; sidecar supplies the exact vector specification"},
      "pbm_p4":pbm_result,
      "corruption_vectors":{"unit_tests_cover":["duplicate JSON keys","unsupported versions","unknown canonical references",
        "qualifier state/value corruption","provenance path traversal","capsule and snapshot hash mismatch",
        "unknown pattern IDs","invalid pattern slots","unknown geometry endpoints","geometry coordinate mismatch",
        "PBM truncated/extra raster bytes","PBM sidecar and raster hash mismatch"]},
      "determinism":{"canonical_serialization_repeatable":canonical_json_bytes(c0)==canonical_json_bytes(c0),
        "decoded_claim_digest_stable":sha256(canonical_json_bytes(decoded))==sha256(canonical_json_bytes(decode_patterns(encoded)))},
      "scope_limits":["The decoder is an independently written Python implementation of the declared contracts, not a second-language implementation.",
        "Canonical-object equality and hash verification do not establish source truth or semantic correctness.",
        "Phase 0.3T verifies available excerpt-bundle snapshots only; full publisher documents are absent.",
        "The 0.3V-K stream contains raw fallback records; decoder support for template slots is tested with synthetic corruption/conformance vectors.",
        "The 0.3O grammar is an abstract vector scene; its coordinates are not geographic facts.",
        "The PBM P4 raster is a synthetic visual reference. This phase verifies header, dimensions, row stride, pixels/padding and sidecar hashes; it does not infer vector semantics from pixels.",
        "The 0.3V-K experiment showed no held-out pattern reuse or storage advantage; independent decoding does not change that result."]}
    out=HERE/"output";out.mkdir(parents=True,exist_ok=True)
    (out/"phase03w_report.json").write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__": main()
