import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phase03q_analyse_pixels import (
    analyse_pixels, canonical, digest_valid, make_p4, object_sha,
    parse_p4, sha256, validate_inputs,
)

def make_fixture():
    width, height = 10, 6
    pixels = bytearray(width * height)
    for x, y in ((1,1), (2,1), (2,2), (8,4)):
        pixels[y*width+x] = 1
    pbm = make_p4(width, height, pixels)
    model = {"phase":"0.3N", "model_sha256":"", "payload":"source snapshot"}
    model["model_sha256"] = object_sha({k:v for k,v in model.items() if k!="model_sha256"})
    spec = {"phase":"0.3O", "specification_sha256":"", "source_model_snapshot":model}
    spec["specification_sha256"] = object_sha({k:v for k,v in spec.items() if k!="specification_sha256"})
    side = {
        "phase":"0.3P", "schema_version":"0.3P-1",
        "pbm_sha256":sha256(pbm),
        "pbm_dimensions":{"width":width,"height":height},
        "pbm_row_stride_bytes":(width+7)//8,
        "source_visual_spec_snapshot":spec,
        "sidecar_sha256":""
    }
    side["sidecar_sha256"] = object_sha({k:v for k,v in side.items() if k!="sidecar_sha256"})
    return pbm, side

class Phase03QTests(unittest.TestCase):
    def test_p4_header_dimensions_and_payload(self):
        pbm, _ = make_fixture()
        self.assertEqual(parse_p4(pbm)[:3], (10,6,2))
        self.assertEqual(len(parse_p4(pbm)[3]), 12)

    def test_non_p4_rejected(self):
        with self.assertRaisesRegex(ValueError, "P4"):
            parse_p4(b"P1\n1 1\n0\n")

    def test_malformed_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            parse_p4(b"P4\nx y\n")

    def test_truncated_payload_rejected(self):
        with self.assertRaisesRegex(ValueError, "payload"):
            parse_p4(b"P4\n8 2\n\x00")

    def test_nonzero_padding_bits_rejected(self):
        with self.assertRaisesRegex(ValueError, "padding"):
            parse_p4(b"P4\n9 1\n\x00\x01")

    def test_fixture_sidecar_integrity(self):
        pbm, side = make_fixture()
        self.assertEqual(validate_inputs(pbm, side)[:2], (10,6))

    def test_sidecar_digest_tampering_rejected(self):
        pbm, side = make_fixture()
        side["pbm_dimensions"]["width"] = 99
        with self.assertRaisesRegex(ValueError, "sidecar digest"):
            validate_inputs(pbm, side)

    def test_pbm_tampering_rejected(self):
        pbm, side = make_fixture()
        changed = pbm[:-1] + bytes([pbm[-1] ^ 1])
        with self.assertRaisesRegex(ValueError, "raster digest"):
            validate_inputs(changed, side)

    def test_wrong_sidecar_phase_rejected(self):
        pbm, side = make_fixture()
        side["phase"] = "0.3O"
        side["sidecar_sha256"] = object_sha({k:v for k,v in side.items() if k!="sidecar_sha256"})
        with self.assertRaisesRegex(ValueError, "0.3P"):
            validate_inputs(pbm, side)

    def test_source_specification_tampering_rejected(self):
        pbm, side = make_fixture()
        side["source_visual_spec_snapshot"]["tampered_field"] = "changed"
        side["sidecar_sha256"] = object_sha({k:v for k,v in side.items() if k!="sidecar_sha256"})
        with self.assertRaisesRegex(ValueError, "specification digest"):
            validate_inputs(pbm, side)

    def test_source_model_tampering_rejected(self):
        pbm, side = make_fixture()
        side["source_visual_spec_snapshot"]["source_model_snapshot"]["payload"] = "changed"
        side["source_visual_spec_snapshot"]["specification_sha256"] = object_sha({
            k:v for k,v in side["source_visual_spec_snapshot"].items()
            if k!="specification_sha256"})
        side["sidecar_sha256"] = object_sha({k:v for k,v in side.items() if k!="sidecar_sha256"})
        with self.assertRaisesRegex(ValueError, "model digest"):
            validate_inputs(pbm, side)

    def test_pixel_analyser_has_no_sidecar_argument(self):
        import inspect
        self.assertEqual(len(inspect.signature(analyse_pixels).parameters), 1)

    def test_foreground_pixel_count(self):
        pbm, _ = make_fixture()
        result = analyse_pixels(pbm)
        self.assertEqual(result["foreground_pixels"], 4)
        self.assertEqual(result["background_pixels"], 56)

    def test_horizontal_run_count(self):
        pbm, _ = make_fixture()
        self.assertEqual(analyse_pixels(pbm)["horizontal_run_count"], 3)

    def test_eight_connected_components(self):
        pbm, _ = make_fixture()
        result = analyse_pixels(pbm)["connected_components_8"]
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["components_top_200"][0]["area_pixels"], 3)
        self.assertEqual(result["components_top_200"][1]["area_pixels"], 1)

    def test_diagonal_pixels_are_eight_connected(self):
        pixels = bytearray(4*4)
        pixels[0] = 1
        pixels[1*4+1] = 1
        pbm = make_p4(4,4,pixels)
        result = analyse_pixels(pbm)["connected_components_8"]
        self.assertEqual(result["count"], 1)

    def test_projection_arrays_match_pixel_counts(self):
        pbm, _ = make_fixture()
        result = analyse_pixels(pbm)
        self.assertEqual(sum(result["row_projection"]), 4)
        self.assertEqual(sum(result["column_projection"]), 4)
        self.assertEqual(result["row_projection"][1], 2)
        self.assertEqual(result["column_projection"][2], 2)

    def test_multiscale_occupancy_is_monotonic(self):
        pbm, _ = make_fixture()
        levels = analyse_pixels(pbm)["multiscale_occupancy"]
        self.assertEqual(set(levels), {"1","2","4","8"})
        self.assertGreaterEqual(levels["1"]["occupied_cells"], levels["2"]["occupied_cells"])
        self.assertGreaterEqual(levels["2"]["occupied_cells"], levels["4"]["occupied_cells"])
        self.assertGreaterEqual(levels["4"]["occupied_cells"], levels["8"]["occupied_cells"])

    def test_empty_image_has_zero_features(self):
        pbm = make_p4(5,3,bytearray(15))
        result = analyse_pixels(pbm)
        self.assertEqual(result["foreground_pixels"], 0)
        self.assertEqual(result["connected_components_8"]["count"], 0)
        self.assertEqual(result["horizontal_run_count"], 0)

if __name__ == "__main__":
    unittest.main()
