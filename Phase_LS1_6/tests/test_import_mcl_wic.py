import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from import_mcl_wic import import_mcl_wic


def data_row(identifier, sentence1, sentence2, start1, end1, start2, end2):
    return {"id": identifier, "lemma": "leave", "pos": "VERB",
            "sentence1": sentence1, "sentence2": sentence2,
            "start1": str(start1), "end1": str(end1), "start2": str(start2), "end2": str(end2)}


class MCLWiCImportTests(unittest.TestCase):
    def test_imports_english_pairs_and_source_splits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_zip, gold_zip = root / "data.zip", root / "gold.zip"
            with zipfile.ZipFile(data_zip, "w") as data, zipfile.ZipFile(gold_zip, "w") as gold:
                for split in ("training", "dev", "test"):
                    identifier = f"{split}.en-en.0"
                    row = data_row(identifier, "people usually left home", "it was left to them",
                                    15, 19, 7, 11)
                    data.writestr(f"{split}.en-en.data", json.dumps([row]))
                    gold.writestr(f"{split}.en-en.gold",
                                  json.dumps([{"id": identifier, "tag": "F"}]))
            output = root / "normalized.jsonl"
            report = import_mcl_wic(data_zip, gold_zip, output)
            self.assertEqual(report["normalized_instances"], 3)
            self.assertEqual(report["splits"],
                             {"train": 1, "validation": 1, "test": 1})
            records = [json.loads(line) for line in output.read_text().splitlines()]
            self.assertEqual({r["source"] for r in records}, {"MCL-WiC-2021"})
            self.assertEqual({r["label"] for r in records}, {False})
            self.assertEqual({r["pos"] for r in records}, {"verb"})

    def test_rejects_invalid_target_offsets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_zip, gold_zip = root / "data.zip", root / "gold.zip"
            with zipfile.ZipFile(data_zip, "w") as data, zipfile.ZipFile(gold_zip, "w") as gold:
                for split in ("training", "dev", "test"):
                    identifier = f"{split}.en-en.0"
                    row = data_row(identifier, "people left home", "it was left",
                                    99, 100, 7, 11)
                    data.writestr(f"{split}.en-en.data", json.dumps([row]))
                    gold.writestr(f"{split}.en-en.gold",
                                  json.dumps([{"id": identifier, "tag": "T"}]))
            with self.assertRaises(ValueError):
                import_mcl_wic(data_zip, gold_zip, root / "out.jsonl")


if __name__ == "__main__":
    unittest.main()
