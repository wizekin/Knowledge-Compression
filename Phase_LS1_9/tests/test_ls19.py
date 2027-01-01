import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from extract_dante_examples import extract_dante


class DanteSenseExampleExtractionTests(unittest.TestCase):
    def write_xml(self, root, body):
        source = root / "dante.xml"
        source.write_text(
            '<?xml version="1.0"?><dps-data><Entry level="1"><DEnt>'
            '<HwdGp><HWD>bank</HWD></HwdGp>' + body +
            '</DEnt></Entry></dps-data>', encoding="utf-8")
        return source

    def run_extract(self, source, root):
        output, provenance = root / "examples.jsonl", root / "provenance.json"
        report = extract_dante(source, output, provenance, "fixture-commit")
        rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
        return report, rows, json.loads(provenance.read_text(encoding="utf-8"))

    def test_maps_examples_to_containing_senses_and_preserves_markup(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.write_xml(root,
                '<FwkSenCnt><POS code="noun"/><MEANING>a financial institution</MEANING>'
                '<GRAM code="countable"/><ExCnt><EX>She went to the <b>bank</b>.</EX></ExCnt></FwkSenCnt>'
                '<FwkSenCnt><POS code="verb"/><MEANING>to rely on something</MEANING>'
                '<ExCnt><EX>You can bank on her help.</EX></ExCnt></FwkSenCnt>')
            report, rows, provenance = self.run_extract(source, root)
            self.assertEqual(len(rows), 2)
            self.assertNotEqual(rows[0]["sense_id"], rows[1]["sense_id"])
            self.assertEqual(rows[0]["pos"], "noun")
            self.assertEqual(rows[0]["meaning"], "a financial institution")
            self.assertEqual(rows[0]["example"], "She went to the bank.")
            self.assertEqual(rows[0]["marked_spans"], [{"start": 16, "end": 20, "text": "bank"}])
            self.assertEqual(rows[1]["pos"], "verb")
            self.assertIn("FwkSenCnt[2]", rows[1]["source_locator"])
            self.assertEqual(report["counts"]["examples_extracted"], 2)
            self.assertEqual(provenance["source"]["commit"], "fixture-commit")
            self.assertEqual(provenance["output"]["sha256"], report["output"]["sha256"])

    def test_nested_excnt_examples_keep_structural_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.write_xml(root,
                '<FwkSenCnt><POS code="verb"/><MEANING>to abandon</MEANING>'
                '<FwkSupPrepCnt><SUPPREP>in</SUPPREP><ExCnt>'
                '<EX>They left him <b>in</b> trouble.</EX></ExCnt></FwkSupPrepCnt></FwkSenCnt>')
            _, rows, _ = self.run_extract(source, root)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["example_path"], "FwkSupPrepCnt/ExCnt/EX")

    def test_rejects_ambiguous_or_incomplete_sense(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.write_xml(root,
                '<FwkSenCnt><POS code="noun"/><POS code="verb"/><MEANING>ambiguous</MEANING>'
                '<ExCnt><EX>Example one.</EX></ExCnt></FwkSenCnt>'
                '<FwkSenCnt><POS code="noun"/><ExCnt><EX>Example two.</EX></ExCnt></FwkSenCnt>')
            report, rows, _ = self.run_extract(source, root)
            self.assertEqual(rows, [])
            self.assertEqual(report["counts"]["examples_rejected"], 2)
            self.assertEqual(report["rejected_examples_by_reason"]["pos_count_not_one_or_empty"], 1)
            self.assertEqual(report["rejected_examples_by_reason"]["meaning_count_not_one_or_empty"], 1)

    def test_structural_ids_are_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.write_xml(root,
                '<FwkSenCnt><POS code="noun"/><MEANING>a place</MEANING>'
                '<ExCnt><EX>Meet me at the bank.</EX></ExCnt></FwkSenCnt>')
            _, first, _ = self.run_extract(source, root)
            _, second, _ = self.run_extract(source, root)
            self.assertEqual(first[0]["sense_id"], second[0]["sense_id"])
            self.assertEqual(first[0]["source_record_id"], second[0]["source_record_id"])

    def test_ignores_ex_outside_excnt_and_rejects_malformed_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.write_xml(root,
                '<FwkSenCnt><POS code="noun"/><MEANING>a place</MEANING>'
                '<EX>Not in an ExCnt.</EX></FwkSenCnt>')
            _, rows, _ = self.run_extract(source, root)
            self.assertEqual(rows, [])
            source.write_text("<dps-data><Entry>", encoding="utf-8")
            with self.assertRaises(ValueError):
                extract_dante(source, root / "bad.jsonl")


if __name__ == "__main__":
    unittest.main()
