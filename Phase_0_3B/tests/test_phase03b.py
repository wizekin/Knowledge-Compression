import sys, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from score_phase03b import score, write_report

class Phase03BTests(unittest.TestCase):
    def test_same_author_consistency_counts(self):
        result=score()
        self.assertEqual(result["sentence_count"],15)
        self.assertEqual(result["exact_sentence_interpretations"],15)
        self.assertEqual(result["slot_matches"],114)
        self.assertEqual(result["slot_total"],114)
        self.assertEqual(result["slot_accuracy"],1.0)

    def test_report_never_labels_consistency_as_independent_accuracy(self):
        result=score()
        self.assertIn("same-author",result["interpretation_status"])
        self.assertIn("not an independent accuracy estimate",result["interpretation_status"])
        self.assertTrue(any("not independently" in x for x in result["limitations"]))

    def test_all_sentence_ids_have_prediction_and_gold_records(self):
        import json
        sentences=json.loads((ROOT/"blind_sentences.json").read_text(encoding="utf-8"))
        predictions=json.loads((ROOT/"interpretations.json").read_text(encoding="utf-8"))
        gold=json.loads((ROOT/"gold_annotations.json").read_text(encoding="utf-8"))
        ids={x["id"] for x in sentences}
        self.assertEqual(ids,set(predictions))
        self.assertEqual(ids,set(gold))


    def test_report_writer_uses_output_directory(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            result=write_report(Path(td))
            output=Path(td)/"evaluation.json"
            self.assertTrue(output.is_file())
            saved=__import__("json").loads(output.read_text(encoding="utf-8"))
            self.assertEqual(saved["interpretation_status"],result["interpretation_status"])
\nif __name__=="__main__":
    unittest.main(verbosity=2)
