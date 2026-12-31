import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from predict_ls16 import pair_decision, target_result_or_abstain


class PredictionTests(unittest.TestCase):
    def test_same_sense_requires_two_selected_targets(self):
        a = {"status": "selected_by_lexical_overlap",
             "ranked_senses": [{"synset_id": "n0001"}]}
        b = {"status": "selected_by_lexical_overlap",
             "ranked_senses": [{"synset_id": "n0001"}]}
        self.assertEqual(pair_decision(a, b, "selected_by_lexical_overlap"),
                         (True, "n0001", "n0001"))

    def test_different_senses_are_false(self):
        a = {"status": "selected", "ranked_senses": [{"synset_id": "n0001"}]}
        b = {"status": "selected", "ranked_senses": [{"synset_id": "n0002"}]}
        self.assertEqual(pair_decision(a, b, "selected"), (False, "n0001", "n0002"))

    def test_missing_exact_target_span_becomes_explicit_abstention(self):
        result = target_result_or_abstain(None)
        self.assertEqual(result["status"], "abstained_target_span_not_tokenized")
        self.assertEqual(result["ranked_senses"], [])

    def test_any_abstention_propagates_to_pair(self):
        a = {"status": "selected", "ranked_senses": [{"synset_id": "n0001"}]}
        b = {"status": "abstained_ambiguous_tie", "ranked_senses": []}
        self.assertEqual(pair_decision(a, b, "selected"), (None, "n0001", None))


if __name__ == "__main__":
    unittest.main()
