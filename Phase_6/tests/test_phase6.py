from __future__ import annotations
import copy
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from retrieval_benchmark import _build_knowledge_forest, _forest_lookup, _evaluate_strategy, decode_png_rgb, image_patch_features, load_claims, make_queries, run_benchmark


def png_chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xffffffff)


def make_test_png(width=64, height=64):
    # Deterministic synthetic RGB PNG, deliberately not represented as a natural photograph.
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            raw.extend(((x * 3 + y) % 256, (x + y * 5) % 256, (x * 7 + y * 11) % 256))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", zlib.compress(bytes(raw))) + png_chunk(b"IEND", b"")


class Phase6Tests(unittest.TestCase):
    def setUp(self):
        self.capsules = [
            REPO / "Phase_3/output/capsule.json",
            REPO / "Phase_3/output/structured/capsule.json"
        ]

    def test_capsules_load_with_evidence_links(self):
        claims, entities = load_claims(self.capsules)
        self.assertEqual(len(claims), 6)
        self.assertEqual(len(entities), 9)
        self.assertTrue(all(c["evidence"] for c in claims))
        self.assertTrue(all(c["evidence"][0]["text"] for c in claims))

    def test_positive_and_negative_queries_are_balanced(self):
        claims, entities = load_claims(self.capsules)
        queries = make_queries(claims, entities)
        self.assertEqual(len(queries), 12)
        self.assertEqual(sum(q["kind"] == "positive" for q in queries), 6)
        self.assertEqual(sum(q["kind"] == "negative" for q in queries), 6)

    def test_png_decoder_and_patch_features(self):
        data = make_test_png()
        width, height, pixels = decode_png_rgb(data)
        self.assertEqual((width, height), (64, 64))
        self.assertEqual(len(pixels), 4096)
        iw, ih, features = image_patch_features(data)
        self.assertEqual((iw, ih), (64, 64))
        self.assertEqual(len(features), 16)
        self.assertTrue(all(len(f) == 5 for f in features))

    def test_non_image_strategies_retrieve_claims_and_evidence(self):
        report = run_benchmark(self.capsules, repeats=2)
        self.assertEqual(report["status"], "PARTIAL_NATURAL_IMAGE_INPUT_REQUIRED")
        self.assertEqual(report["natural_image"]["status"], "NOT_RUN_NO_NATURAL_IMAGE_INPUT")
        self.assertEqual(
            [x["strategy"] for x in report["strategies"]],
            ["numeric_id", "knowledge_graph", "synthetic_canvas", "random_address", "synthetic_forest", "random_forest"]
        )
        for result in report["strategies"]:
            self.assertEqual(result["accuracy"], 1.0)
            self.assertEqual(result["positive_recall"], 1.0)
            self.assertEqual(result["negative_specificity"], 1.0)
            self.assertEqual(len(result["returned_evidence_ids"]), 12)
            self.assertGreaterEqual(result["index_construction_time_ns"], 0)
            self.assertGreaterEqual(result["layout_construction_time_ns"], 0)
            if result["strategy"].endswith("_forest"):
                self.assertIsNotNone(result["hierarchy"])
                self.assertGreater(result["hierarchy"]["node_count"], 1)
                self.assertGreaterEqual(result["hierarchy"]["depth"], 1)

    def test_image_arm_runs_on_synthetic_test_fixture_only(self):
        image_path = ROOT / "tests" / "_temporary_test_image.png"
        image_path.write_bytes(make_test_png())
        try:
            report = run_benchmark(self.capsules, image_path, repeats=2)
        finally:
            image_path.unlink(missing_ok=True)
        self.assertEqual(report["status"], "NATURAL_IMAGE_MEASURED")
        natural = next(x for x in report["strategies"] if x["strategy"] == "natural_image")
        self.assertEqual(natural["accuracy"], 1.0)
        self.assertGreaterEqual(natural["serialized_index_bytes"], len(make_test_png()))
        natural_forest = next(x for x in report["strategies"] if x["strategy"] == "natural_forest")
        self.assertEqual(natural_forest["accuracy"], 1.0)
        self.assertIsNotNone(natural_forest["hierarchy"])
        self.assertGreater(natural_forest["serialized_index_bytes"], natural["serialized_index_bytes"])
        self.assertIn("no semantic image recognition", report["natural_image"]["metadata"]["mapping_policy"])

    def test_quadtree_forest_paths_reach_each_entity(self):
        positions = {"e0": (0, 0), "e1": (1, 0), "e2": (2, 1), "e3": (3, 3)}
        forest, paths, depth, node_count, side = _build_knowledge_forest(positions)
        self.assertEqual(depth, 2)
        self.assertEqual(side, 4)
        self.assertGreater(node_count, 1)
        for entity_id, path in paths.items():
            self.assertEqual(_forest_lookup(forest, path, entity_id), depth + 1)

    def test_degenerate_spatial_layout_cannot_claim_perfect_retrieval(self):
        import retrieval_benchmark as rb
        original = rb._layout_maps
        rb._layout_maps = lambda ids, img, seed=6042026: (
            {entity: (0, 0) for entity in ids},
            {entity: (0, 0) for entity in ids},
            None, None, {"synthetic_canvas": 0, "random_address": 0, "natural_image": 0}
        )
        try:
            report = rb.run_benchmark(self.capsules, repeats=1)
        finally:
            rb._layout_maps = original
        spatial = next(row for row in report["strategies"] if row["strategy"] == "synthetic_canvas")
        self.assertFalse(spatial["accuracy"] == 1.0 and spatial["positive_recall"] == 1.0)

    def test_missing_evidence_reference_is_not_silently_dropped(self):
        source = json.loads(self.capsules[0].read_text(encoding="utf-8"))
        source["records"]["claims"][0]["evidence_refs"] = ["EVIDENCE_DOES_NOT_EXIST"]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "capsule.json"
            path.write_text(json.dumps(source), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "MISSING_EVIDENCE_REFERENCE"):
                load_claims([path])

    def test_rejects_corrupt_png(self):
        with self.assertRaises(ValueError):
            decode_png_rgb(b"not a png")


if __name__ == "__main__":
    unittest.main()
