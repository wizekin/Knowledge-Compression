import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent
sys.path.insert(0, str(HERE))
from independent_decoder import (
    ConformanceError, canonical_json_bytes, decode_patterns, decode_visual_spec,
    parse_json, parse_p4, sha256, validate_capsule, verify_p4_sidecar,
    verify_provenance,
)

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

class IndependentDecoderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.capsule0 = read_json(REPO/"Phase_0_3S/fixtures/phase0_migrated.json")
        cls.capsule2 = read_json(REPO/"Phase_0_3S/fixtures/phase02_migrated.json")
        cls.manifest0 = read_json(REPO/"Phase_0_3T/output/phase0_provenance.json")
        cls.manifest2 = read_json(REPO/"Phase_0_3T/output/phase02_provenance.json")
        cls.encoded = read_json(REPO/"Phase_0_3V_K/output/heldout_encoded.json")
        cls.visual = read_json(REPO/"Phase_0_3O/output/phase03o_visual_spec.json")
        cls.sidecar = read_json(REPO/"Phase_0_3P/output/phase03p_sidecar.json")
        cls.pbm = (REPO/"Phase_0_3P/output/phase03p_reference.pbm").read_bytes()

    def test_independent_capsule_parser_accepts_both_frozen_vectors(self):
        a, b = validate_capsule(self.capsule0), validate_capsule(self.capsule2)
        self.assertEqual(a["counts"]["claims"], 27)
        self.assertEqual(b["counts"]["claims"], 40)
        self.assertEqual(a["canonical_sha256"], sha256(canonical_json_bytes(self.capsule0)))

    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(ConformanceError) as cm:
            parse_json(b'{"format":"KC","format":"other"}')
        self.assertEqual(cm.exception.code, "JSON_DUPLICATE_KEY")

    def test_unsupported_capsule_version_rejected(self):
        bad = copy.deepcopy(self.capsule0); bad["schema_version"] = "9.9"
        with self.assertRaises(ConformanceError) as cm: validate_capsule(bad)
        self.assertEqual(cm.exception.code, "UNSUPPORTED_VERSION")

    def test_unknown_reference_rejected(self):
        bad = copy.deepcopy(self.capsule0)
        bad["records"]["claims"][0]["predicate_ref"] = "P999"
        with self.assertRaises(ConformanceError) as cm: validate_capsule(bad)
        self.assertEqual(cm.exception.code, "UNRESOLVED_REFERENCE")

    def test_qualifier_state_and_value_preserved(self):
        result = validate_capsule(self.capsule2)
        claim = next(x for x in self.capsule2["records"]["claims"] if x["id"] == "CL034")
        q = next(x for x in claim["qualifiers"] if x["key"] == "distance_is_approximate")
        self.assertEqual((q["state"], q["value"]), ("present", {"type":"boolean","value":True}))
        self.assertEqual(result["counts"]["claims"], 40)

    def test_invalid_present_qualifier_rejected(self):
        bad = copy.deepcopy(self.capsule0)
        bad["records"]["claims"][0]["qualifiers"].append({"key":"bad","state":"present"})
        with self.assertRaises(ConformanceError) as cm: validate_capsule(bad)
        self.assertEqual(cm.exception.code, "MISSING_STATE_VALUE")

    def test_duplicate_qualifier_rejected(self):
        bad = copy.deepcopy(self.capsule0)
        q = copy.deepcopy(bad["records"]["claims"][0]["qualifiers"][0])
        bad["records"]["claims"][0]["qualifiers"].append(q)
        with self.assertRaises(ConformanceError) as cm: validate_capsule(bad)
        self.assertEqual(cm.exception.code, "DUPLICATE_QUALIFIER")

    def test_float_rejected_by_canonical_serializer(self):
        with self.assertRaises(ConformanceError) as cm: canonical_json_bytes({"n":1.25})
        self.assertEqual(cm.exception.code, "FLOAT_NOT_CANONICAL")

    def test_provenance_verifies_both_frozen_capsules(self):
        root = REPO/"Phase_0_3T/output"
        a = verify_provenance(self.capsule0, self.manifest0, root)
        b = verify_provenance(self.capsule2, self.manifest2, root)
        self.assertEqual((a["snapshots_verified"], b["snapshots_verified"]), (3,4))
        self.assertGreater(a["evidence_spans_verified"],0)
        self.assertEqual(a["full_document_hashes"],0)

    def test_provenance_rejects_path_traversal(self):
        bad = copy.deepcopy(self.manifest0)
        bad["snapshots"][0]["path"] = "../../escape.txt"
        with self.assertRaises(ConformanceError) as cm:
            verify_provenance(self.capsule0,bad,REPO/"Phase_0_3T/output")
        self.assertEqual(cm.exception.code,"UNSAFE_SNAPSHOT_PATH")

    def test_provenance_rejects_changed_capsule(self):
        bad = copy.deepcopy(self.capsule0)
        bad["records"]["entities"][0]["label"] += "!"
        with self.assertRaises(ConformanceError) as cm:
            verify_provenance(bad,self.manifest0,REPO/"Phase_0_3T/output")
        self.assertEqual(cm.exception.code,"CAPSULE_HASH_MISMATCH")

    def test_provenance_rejects_snapshot_corruption(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for item in self.manifest0["snapshots"]:
                src=REPO/"Phase_0_3T/output"/item["path"]
                dst=root/item["path"]; dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(src.read_bytes())
            first=self.manifest0["snapshots"][0]
            target=root/first["path"]; target.write_bytes(target.read_bytes()+b"x")
            with self.assertRaises(ConformanceError) as cm:
                verify_provenance(self.capsule0,self.manifest0,root)
            self.assertEqual(cm.exception.code,"SNAPSHOT_HASH_MISMATCH")

    def test_pattern_decoder_reconstructs_all_heldout_claims(self):
        decoded=decode_patterns(self.encoded)
        known={x["id"] for x in self.capsule0["records"]["claims"]}
        expected=[x for x in self.capsule2["records"]["claims"] if x["id"] not in known]
        self.assertEqual(decoded,expected)
        self.assertEqual(canonical_json_bytes(decoded),canonical_json_bytes(expected))

    def test_pattern_unknown_id_rejected(self):
        bad={"format":"KC-KNOWLEDGE-PATTERN-CODEC","version":"0.3V-K.1","patterns":[],"records":[{"mode":"pattern","pattern_id":8,"slots":[]}]}
        with self.assertRaises(ConformanceError) as cm: decode_patterns(bad)
        self.assertEqual(cm.exception.code,"UNKNOWN_PATTERN_ID")

    def test_pattern_bad_slot_rejected(self):
        bad=copy.deepcopy(self.encoded)
        bad["patterns"][0]["template"]["id"]={"$slot":999}
        with self.assertRaises(ConformanceError) as cm: decode_patterns(bad)
        self.assertEqual(cm.exception.code,"INVALID_PATTERN_TEMPLATE")

    def test_pattern_slot_count_corruption_rejected(self):
        bad=copy.deepcopy(self.encoded)
        next((r for r in bad["records"] if r["mode"]=="pattern"),None)
        # Current held-out stream uses raw fallback; inject a pattern record to exercise its slot contract.
        pat=bad["patterns"][0]
        bad["records"].append({"mode":"pattern","pattern_id":pat["pattern_id"],"slots":[]})
        with self.assertRaises(ConformanceError) as cm: decode_patterns(bad)
        self.assertEqual(cm.exception.code,"INVALID_SLOT_COUNT")

    def test_visual_geometry_grammar_decodes_and_preserves_spec(self):
        decoded=decode_visual_spec(self.visual)
        self.assertEqual(decoded,self.visual)
        self.assertEqual(decoded["summary"]["locations"],6)
        self.assertEqual(decoded["summary"]["directed_relations"],3)
        self.assertEqual(decoded["summary"]["qualifier_constraints"],8)

    def test_visual_unknown_edge_endpoint_rejected(self):
        bad=copy.deepcopy(self.visual)
        bad["edge_primitives"][0]["from_location_id"]="missing"
        body=dict(bad);body.pop("specification_sha256")
        bad["specification_sha256"]=sha256(canonical_json_bytes(body))
        with self.assertRaises(ConformanceError) as cm: decode_visual_spec(bad)
        self.assertEqual(cm.exception.code,"UNKNOWN_GEOMETRY_ENDPOINT")

    def test_visual_coordinate_tampering_rejected(self):
        bad=copy.deepcopy(self.visual)
        edge = bad["edge_primitives"][0]
        source_location = next(x for x in bad["location_primitives"] if x["source_location_id"] == edge["from_location_id"])
        source_location["x"] += 1
        body=dict(bad);body.pop("specification_sha256")
        bad["specification_sha256"]=sha256(canonical_json_bytes(body))
        with self.assertRaises(ConformanceError) as cm: decode_visual_spec(bad)
        self.assertEqual(cm.exception.code,"GEOMETRY_ENDPOINT_COORDINATE_MISMATCH")

    def test_p4_reference_and_sidecar_verify(self):
        result=verify_p4_sidecar(self.visual,self.sidecar,self.pbm)
        self.assertEqual(result["width"],2608)
        self.assertEqual(result["height"],3214)
        self.assertEqual(result["stride_bytes"],326)
        self.assertEqual(result["padding_bits_per_row"],0)
        self.assertEqual(result["primitive_count"],28)

    def test_p4_comments_crlf_and_raster_hash_byte_are_parsed(self):
        self.assertEqual(parse_p4(b"P4\\r\\n# header comment\\r\\n8 1\\r\\n#")["raster"], b"#")
        self.assertEqual(parse_p4(b"P4\\n8 1\\n#")["rows"], [[0,0,1,0,0,0,1,1]])

    def test_p4_non_byte_aligned_rows_use_independent_stride(self):
        # Width 9 => two bytes per row; the seven low bits of each row are padding.
        parsed=parse_p4(b"P4\n9 2\n"+bytes([0xFF,0x80,0x80,0x00]))
        self.assertEqual(parsed["stride_bytes"],2)
        self.assertEqual(parsed["padding_bits_per_row"],7)
        self.assertEqual(parsed["rows"],[[1]*9,[1]+[0]*8])

    def test_p4_ignores_nonzero_padding_bits_as_padding(self):
        parsed=parse_p4(b"P4\n1 1\n"+bytes([0x7F]))
        self.assertEqual(parsed["rows"],[[0]])
        self.assertEqual(parsed["padding_bits_per_row"],7)

    def test_p4_truncated_raster_rejected(self):
        with self.assertRaises(ConformanceError) as cm: parse_p4(b"P4\n9 2\n\xff\x80\x80")
        self.assertEqual(cm.exception.code,"PBM_RASTER_LENGTH_MISMATCH")

    def test_p4_extra_raster_bytes_rejected(self):
        with self.assertRaises(ConformanceError) as cm: parse_p4(b"P4\n8 1\n\x00\x00")
        self.assertEqual(cm.exception.code,"PBM_RASTER_LENGTH_MISMATCH")

    def test_p4_corrupt_sidecar_or_raster_rejected(self):
        bad=copy.deepcopy(self.sidecar); bad["pbm_sha256"]="0"*64
        body=dict(bad);body.pop("sidecar_sha256")
        bad["sidecar_sha256"]=sha256(canonical_json_bytes(body))
        with self.assertRaises(ConformanceError) as cm: verify_p4_sidecar(self.visual,bad,self.pbm)
        self.assertEqual(cm.exception.code,"PBM_CONTENT_HASH_MISMATCH")

if __name__ == "__main__":
    unittest.main()
