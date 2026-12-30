from __future__ import annotations
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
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


if __name__ == "__main__":
    unittest.main()
