import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from audit_phase03g import build_report


class Phase03GTests(unittest.TestCase):
    def make_inputs(self, root: Path):
        base = root / "inputs"
        (base / "development").mkdir(parents=True)
        (base / "output").mkdir(parents=True)
        source = [{"id": "X01", "text": "Hydrogen reached Marl."}]
        predictions = [{
            "id": "X01",
            "sentence": "Hydrogen reached Marl.",
            "status": "CANDIDATE_MATCH",
            "proposition": {"predicate": "REACHED", "slots": {"subject": "Hydrogen", "destination": "Marl"}},
            "evidence": [
                {"slot": "subject", "text": "Hydrogen", "start": 0, "end": 8},
                {"slot": "destination", "text": "Marl", "start": 17, "end": 21},
            ],
        }]
        unsupported = []
        summary = {"sentences": 1, "status_counts": {"CANDIDATE_MATCH": 1, "UNSUPPORTED": 0}, "input_sha256": "placeholder"}
        import hashlib
        source_bytes = json.dumps(source, ensure_ascii=False, indent=2).encode("utf-8")
        summary["input_sha256"] = hashlib.sha256(source_bytes).hexdigest()
        (base / "development" / "development_sentences.json").write_bytes(source_bytes)
        (base / "output" / "predictions.json").write_text(json.dumps(predictions), encoding="utf-8")
        (base / "output" / "unsupported.json").write_text(json.dumps(unsupported), encoding="utf-8")
        (base / "output" / "run_summary.json").write_text(json.dumps(summary), encoding="utf-8")
        return base

    def test_valid_span_and_partition(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_report(self.make_inputs(Path(tmp)))
            self.assertTrue(report["integrity"]["all_inputs_have_prediction_records"])
            self.assertTrue(report["integrity"]["unsupported_ids_match_status_in_predictions"])
            self.assertFalse(any(x["code"] == "SPAN_TEXT_MISMATCH" for x in report["issues"]))

    def test_span_text_mismatch_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = self.make_inputs(Path(tmp))
            p = base / "output" / "predictions.json"
            rows = json.loads(p.read_text(encoding="utf-8"))
            rows[0]["evidence"][0]["text"] = "Hydro"
            p.write_text(json.dumps(rows), encoding="utf-8")
            report = build_report(base)
            self.assertTrue(any(x["code"] == "SPAN_TEXT_MISMATCH" for x in report["issues"]))

    def test_missing_input_output_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = self.make_inputs(Path(tmp))
            (base / "output" / "unsupported.json").write_text(json.dumps([{"id": "X99", "sentence": "unknown"}]), encoding="utf-8")
            report = build_report(base)
            codes = {x["code"] for x in report["issues"]}
            self.assertIn("UNKNOWN_UNSUPPORTED_ID", codes)
            self.assertIn("UNSUPPORTED_LIST_STATUS_MISMATCH", codes)

    def test_unanchored_slot_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = self.make_inputs(Path(tmp))
            p = base / "output" / "predictions.json"
            rows = json.loads(p.read_text(encoding="utf-8"))
            rows[0]["proposition"]["slots"]["modality"] = "asserted"
            p.write_text(json.dumps(rows), encoding="utf-8")
            report = build_report(base)
            self.assertTrue(any(x["code"] == "SLOT_HAS_NO_SOURCE_SPAN" and x.get("details", {}).get("slot") == "modality" for x in report["issues"]))


if __name__ == "__main__":
    unittest.main()
