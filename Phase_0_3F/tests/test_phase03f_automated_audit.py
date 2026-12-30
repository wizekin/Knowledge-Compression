import json, sys, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from audit_phase03f import audit_files, validate_records, SOURCE_SHA256, PREDICTIONS_SHA256

class Phase03FAutomatedAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=ROOT/"inputs"
        cls.sentences=json.loads((cls.inputs/"development_sentences.json").read_text(encoding="utf-8"))
        cls.predictions=json.loads((cls.inputs/"phase03e_predictions.json").read_text(encoding="utf-8"))

    def test_frozen_input_hashes_are_recorded(self):
        import hashlib
        self.assertEqual(hashlib.sha256((self.inputs/"development_sentences.json").read_bytes()).hexdigest(),SOURCE_SHA256)
        self.assertEqual(hashlib.sha256((self.inputs/"phase03e_predictions.json").read_bytes()).hexdigest(),PREDICTIONS_SHA256)

    def test_prediction_ids_and_order_match(self):
        report=validate_records(self.sentences,self.predictions)
        self.assertTrue(report["all_prediction_ids_and_order_match"])
        self.assertEqual(report["sentence_count"],24)

    def test_all_candidate_evidence_spans_are_exact(self):
        report=validate_records(self.sentences,self.predictions)
        self.assertTrue(report["all_candidate_spans_are_exact_substrings"])
        self.assertGreater(report["exact_source_text_spans_verified"],0)

    def test_unsupported_records_abstain_cleanly(self):
        report=validate_records(self.sentences,self.predictions)
        self.assertEqual(report["status_counts"],{"CANDIDATE_MATCH":14,"UNSUPPORTED":10})
        self.assertTrue(report["all_unsupported_records_abstain_cleanly"])

    def test_changed_sentence_text_is_rejected(self):
        changed=json.loads(json.dumps(self.predictions))
        changed[0]["sentence"]="changed"
        with self.assertRaisesRegex(ValueError,"differs from frozen input"):
            validate_records(self.sentences,changed)

    def test_corrupted_evidence_offset_is_rejected(self):
        changed=json.loads(json.dumps(self.predictions))
        candidate=next(x for x in changed if x["status"]=="CANDIDATE_MATCH")
        candidate["evidence"][0]["start"] += 1
        with self.assertRaisesRegex(ValueError,"does not match exact source text"):
            validate_records(self.sentences,changed)

    def test_candidate_without_predicate_is_rejected(self):
        changed=json.loads(json.dumps(self.predictions))
        candidate=next(x for x in changed if x["status"]=="CANDIDATE_MATCH")
        candidate["proposition"]["predicate"]=None
        with self.assertRaisesRegex(ValueError,"no predicate"):
            validate_records(self.sentences,changed)

    def test_full_frozen_file_audit(self):
        report=audit_files(
            self.inputs/"development_sentences.json",
            self.inputs/"phase03e_predictions.json",
            self.inputs/"phase03e_extractor.py",
            self.inputs/"phase03e_run_summary.json")
        self.assertFalse(report["semantic_correctness_assessed"])
        self.assertFalse(report["accuracy_scored"])
        self.assertFalse(report["independent_annotation_required"])

if __name__=="__main__":
    unittest.main(verbosity=2)
