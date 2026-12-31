import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from import_wic import import_wic, _target_span


class WiCImportTests(unittest.TestCase):
    def test_target_span_uses_whitespace_token_index(self):
        sentence = "the river bank was steep"
        self.assertEqual(_target_span(sentence, 2, "bank"), (10, 14))
        with self.assertRaises(ValueError):
            _target_span(sentence, 99, "bank")

    def test_import_preserves_official_splits_and_offsets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "wic.zip"
            with zipfile.ZipFile(archive, "w") as z:
                for split in ("train", "dev", "test"):
                    z.writestr(f"WiC_dataset/{split}.data.txt",
                               "bank\tN\t1-2\tthe bank closed\tthe river bank eroded\n")
                    z.writestr(f"WiC_dataset/{split}.gold.txt", "F\n")
            output = root / "normalized.jsonl"
            report = import_wic(archive, output)
            self.assertEqual(report["normalized_instances"], 3)
            self.assertEqual(report["splits"],
                             {"train": 1, "validation": 1, "test": 1})
            lines = output.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 3)
            self.assertIn('"target1_start": 4', lines[0])
            self.assertIn('"label": false', lines[0])

    def test_inflected_target_surface_is_accepted(self):
        self.assertEqual(_target_span("the worker carries boxes", 2, "carry"), (11, 18))

    def test_import_fails_closed_on_out_of_range_target_index(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "bad.zip"
            with zipfile.ZipFile(archive, "w") as z:
                for split in ("train", "dev", "test"):
                    z.writestr(f"{split}.data.txt",
                               "bank\tN\t99-0\tthe bank closed\tthe river bank eroded\n")
                    z.writestr(f"{split}.gold.txt", "T\n")
            with self.assertRaises(ValueError):
                import_wic(archive, root / "out.jsonl")


if __name__ == "__main__":
    unittest.main()
