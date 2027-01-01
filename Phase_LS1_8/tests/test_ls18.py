import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from inspect_dante_xml import inspect_xml

class DanteXmlInspectionTests(unittest.TestCase):
    def test_reports_namespaced_paths_attributes_and_examples(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "dante.xml"
            output = root / "report.json"
            source.write_text(
                '<?xml version="1.0"?><lexicon xmlns="urn:test">'
                '<entry id="e1"><lemma>bank</lemma><sense id="s1">'
                '<example>She deposited money at the bank.</example>'
                '</sense></entry></lexicon>', encoding="utf-8")
            report = inspect_xml(source, output)
            self.assertEqual(report["xml_root"], "lexicon")
            self.assertEqual(report["path_counts"]["/lexicon/entry/sense/example"], 1)
            self.assertIn("/lexicon/entry/sense", report["id_like_attribute_paths"])
            self.assertEqual(report["status"], "schema_inspection_only")
            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(saved["source"]["sha256"], report["source"]["sha256"])
            self.assertEqual(saved["samples"]["/lexicon/entry/sense/example"][0]["text"],
                             "She deposited money at the bank.")

    def test_rejects_empty_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "empty.xml"
            source.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                inspect_xml(source, Path(directory) / "report.json")

    def test_rejects_malformed_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "broken.xml"
            source.write_text("<lexicon><entry></lexicon>", encoding="utf-8")
            with self.assertRaises(ValueError):
                inspect_xml(source, Path(directory) / "report.json")

if __name__ == "__main__":
    unittest.main()
