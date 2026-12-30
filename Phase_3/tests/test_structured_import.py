import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "Phase_1"))
from structured_import import StructuredImportError, acquire_structured, verify_structured_provenance, write_structured_outputs
from knowledge_capsule import validate_capsule

RAW = (ROOT / "fixtures/structured_source.json").read_bytes()


class StructuredImportTests(unittest.TestCase):
    def build(self, raw=RAW):
        return acquire_structured(raw)

    def test_structured_json_import_builds_valid_capsule(self):
        capsule, manifest, report = self.build()
        result = validate_capsule(capsule)
        self.assertTrue(result["valid"])
        self.assertEqual(report["source_entities_imported"], 3)
        self.assertEqual(report["predicate_definitions_imported"], 1)
        self.assertEqual(report["relations_imported"], 2)
        self.assertEqual(report["evidence_links_created"], 2)

    def test_false_zero_and_null_remain_distinct(self):
        capsule, _, _ = self.build()
        claim = capsule["records"]["claims"][0]
        values = {row["key"]: row["value"] for row in claim["qualifiers"]}
        self.assertEqual(values["active"], {"type": "boolean", "value": False})
        self.assertEqual(values["count"], {"type": "integer", "value": 0})
        self.assertEqual(values["note"], {"type": "null"})
        self.assertEqual(capsule["records"]["claims"][1]["modality"], {"state": "unknown"})

    def test_exact_json_pointer_provenance_and_canonical_mapping(self):
        capsule, manifest, _ = self.build()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_structured_outputs(capsule, manifest, {}, RAW, root)
            result = verify_structured_provenance(manifest, root, capsule)
        self.assertTrue(result["valid"])
        self.assertEqual(result["relation_links_verified"], 2)

    def test_snapshot_mutation_rejected(self):
        capsule, manifest, _ = self.build()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_structured_outputs(capsule, manifest, {}, RAW, root)
            p = root / manifest["snapshot"]["path"]
            p.write_bytes(p.read_bytes() + b" ")
            with self.assertRaisesRegex(StructuredImportError, "STRUCTURED_SNAPSHOT_MISMATCH"):
                verify_structured_provenance(manifest, root, capsule)

    def test_unknown_relation_field_fails_closed(self):
        doc = json.loads(RAW)
        doc["relations"][0]["invented_field"] = "not mapped"
        with self.assertRaisesRegex(StructuredImportError, "UNKNOWN_OR_MISSING_RELATION_FIELD"):
            self.build(raw=json.dumps(doc).encode("utf-8"))

    def test_unknown_entity_reference_rejected(self):
        doc = json.loads(RAW)
        doc["relations"][0]["arguments"]["asset"] = "ENT-NOT-DECLARED"
        with self.assertRaisesRegex(StructuredImportError, "UNKNOWN_RELATION_ENTITY"):
            self.build(raw=json.dumps(doc).encode("utf-8"))

    def test_missing_role_rejected(self):
        doc = json.loads(RAW)
        del doc["relations"][0]["arguments"]["location"]
        with self.assertRaisesRegex(StructuredImportError, "RELATION_ROLE_SET_MISMATCH"):
            self.build(raw=json.dumps(doc).encode("utf-8"))

    def test_duplicate_json_keys_rejected(self):
        raw = b'{"source":{},"source":{},"context_id":"x","entities":[],"predicates":[],"relations":[]}'
        with self.assertRaisesRegex(StructuredImportError, "DUPLICATE_JSON_KEY"):
            self.build(raw=raw)

    def test_float_source_value_rejected(self):
        doc = json.loads(RAW)
        doc["relations"][0]["qualifiers"]["measurement"] = 1.25
        with self.assertRaisesRegex(StructuredImportError, "FLOAT_NOT_CANONICAL"):
            self.build(raw=json.dumps(doc).encode("utf-8"))

    def test_import_is_deterministic(self):
        self.assertEqual(self.build(), self.build())


if __name__ == "__main__":
    unittest.main()
