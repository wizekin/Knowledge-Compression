from __future__ import annotations
import json
import sys
import unittest
import io
import tempfile
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import external_retrieval_experiment as external
from external_retrieval_experiment import build_capsule


class ExternalCorpusTests(unittest.TestCase):
    def test_wikidata_rows_become_claims_with_evidence_and_provenance(self):
        rows = []
        for i in range(105):
            rows.append({
                "subject": {"type": "uri", "value": f"http://www.wikidata.org/entity/Q{i + 1}"},
                "subjectLabel": {"type": "literal", "value": f"Country {i + 1}"},
                "property": {"type": "uri", "value": "http://www.wikidata.org/entity/P36"},
                "propertyLabel": {"type": "literal", "value": "capital"},
                "object": {"type": "uri", "value": f"http://www.wikidata.org/entity/Q{i + 1000}"},
                "objectLabel": {"type": "literal", "value": f"Capital {i + 1}"}
            })
        raw = json.dumps({"results": {"bindings": rows}}).encode()
        capsule, stats = build_capsule(raw)
        records = capsule["records"]
        self.assertEqual(stats["unique_claims"], 105)
        self.assertEqual(len(records["entities"]), 210)
        self.assertEqual(len(records["evidence"]), 105)
        self.assertEqual(len(records["excerpts"]), 105)
        self.assertEqual(records["sources"][0]["snapshot_sha256"], stats["raw_response_sha256"])
        self.assertEqual(records["claims"][0]["evidence_refs"], [records["evidence"][0]["id"]])

    def test_duplicate_triples_are_deduplicated(self):
        row = {
            "subject": {"value": "http://www.wikidata.org/entity/Q1"},
            "subjectLabel": {"value": "A"},
            "property": {"value": "http://www.wikidata.org/entity/P36"},
            "propertyLabel": {"value": "capital"},
            "object": {"value": "http://www.wikidata.org/entity/Q2"},
            "objectLabel": {"value": "B"}
        }
        raw = json.dumps({"results": {"bindings": [row, row]}}).encode()
        capsule, stats = build_capsule(raw)
        self.assertEqual(stats["wikidata_result_rows"], 2)
        self.assertEqual(stats["unique_claims"], 1)
        self.assertEqual(len(capsule["records"]["claims"]), 1)


    def test_fetch_retries_http_429_and_caches_success(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b"cached payload"
        throttled = HTTPError("https://example.test/data", 429, "Too Many Requests",
                              {"Retry-After": "0"}, None)
        with tempfile.TemporaryDirectory() as td:
            with patch.object(external, "urlopen", side_effect=[throttled, response]) as opener, \
                 patch.object(external.time, "sleep") as sleep:
                first = external.fetch_bytes("https://example.test/data", cache_dir=Path(td), retries=2)
                second = external.fetch_bytes("https://example.test/data", cache_dir=Path(td), retries=2)
            self.assertEqual(first, b"cached payload")
            self.assertEqual(second, first)
            self.assertEqual(opener.call_count, 2)
            sleep.assert_called_once_with(0.0)

    def test_jpeg_image_is_decoded_into_deterministic_patch_features(self):
        from io import BytesIO
        from PIL import Image
        from retrieval_benchmark import decode_image_rgb, image_patch_features
        stream = BytesIO()
        Image.new("RGB", (64, 48), (20, 80, 140)).save(stream, format="JPEG", quality=90)
        payload = stream.getvalue()
        width, height, pixels = decode_image_rgb(payload)
        self.assertEqual((width, height), (64, 48))
        self.assertEqual(len(pixels), 64 * 48)
        self.assertEqual(len(image_patch_features(payload)[2]), 12)
        self.assertEqual(image_patch_features(payload), image_patch_features(payload))

    def test_fetch_raises_after_bounded_retries(self):
        throttled = HTTPError("https://example.test/data", 429, "Too Many Requests",
                              {"Retry-After": "0"}, None)
        with tempfile.TemporaryDirectory() as td, \
             patch.object(external, "urlopen", side_effect=throttled) as opener, \
             patch.object(external.time, "sleep"):
            with self.assertRaises(HTTPError):
                external.fetch_bytes("https://example.test/data", cache_dir=Path(td), retries=2)
        self.assertEqual(opener.call_count, 3)


if __name__ == "__main__":
    unittest.main()
