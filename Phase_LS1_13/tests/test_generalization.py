import json
import tempfile
import unittest
from pathlib import Path

from Phase_LS1_13.build_generalization_report import (
    build_slices, jaccard, read_predictions, stable_tail, validate_prediction_rows,
)


def row(identifier, split, label, sense_ids, sentence1, sentence2,
        source="DANTE", lemma="bank"):
    return {
        "id": identifier, "split": split, "label": label,
        "sense_ids": sense_ids, "sentence1": sentence1, "sentence2": sentence2,
        "source": source, "lemma": lemma, "pos": "noun",
    }


class GeneralizationSliceTests(unittest.TestCase):
    def fixture_rows(self):
        return [
            row("tr1", "train", True, ["s1", "s1"], "bank money", "bank cash"),
            row("tr2", "train", False, ["s1", "s2"], "bank money", "river bank"),
            row("tr3", "train", True, ["s1", "s1"], "bank funds", "bank account"),
            row("tr4", "train", False, ["s2", "s3"], "river bank", "river shore"),
            row("tr5", "train", True, ["s1", "s1"], "bank capital", "bank finance"),
            row("tr6", "train", True, ["s1", "s1"], "bank funds", "bank assets"),
            row("tr7", "train", True, ["s1", "s1"], "bank lender", "bank deposits"),
            row("te1", "test", False, ["s1", "s2"], "bank money", "bank money"),
            row("te2", "test", True, ["s2", "s2"], "river bank", "financial institution"),
            row("te3", "test", False, ["s2", "s3"], "river bank", "river shore"),
            row("te4", "test", True, ["s1", "s1"], "bank money", "bank cash"),
            row("te5", "test", True, ["s9", "s9"], "rare word", "uncommon expression",
                source="Simple-Wiktionary-Wiktextract", lemma="rare"),
        ]

    def test_jaccard_is_token_set_similarity(self):
        self.assertAlmostEqual(jaccard("A bank, by the river", "bank near river"), 1 / 3)
        self.assertEqual(jaccard("", ""), 1.0)

    def test_slice_membership_is_deterministic_and_labels_unchanged(self):
        rows = self.fixture_rows()
        first = build_slices(rows)
        second = build_slices(rows)
        self.assertEqual(
            {key: [r["id"] for r in value] for key, value in first.items()},
            {key: [r["id"] for r in value] for key, value in second.items()},
        )
        by_id = {r["id"]: r for r in rows}
        for values in first.values():
            for item in values:
                self.assertEqual(item["label"], by_id[item["id"]]["label"])
                self.assertEqual(item["sense_ids"], by_id[item["id"]]["sense_ids"])

    def test_source_held_out_slices_are_source_separated(self):
        slices = build_slices(self.fixture_rows())
        dante = slices["source_held_out__DANTE"]
        wiktionary = slices["source_held_out__Simple-Wiktionary-Wiktextract"]
        self.assertTrue(dante)
        self.assertTrue(wiktionary)
        self.assertEqual({r["source"] for r in dante}, {"DANTE"})
        self.assertEqual({r["source"] for r in wiktionary},
                         {"Simple-Wiktionary-Wiktextract"})

    def test_high_overlap_negative_and_low_overlap_positive_are_correctly_selected(self):
        slices = build_slices(self.fixture_rows())
        self.assertTrue(slices["high_overlap_different_sense"])
        self.assertTrue(slices["low_overlap_same_sense"])
        self.assertTrue(all(r["label"] is False
                            for r in slices["high_overlap_different_sense"]))
        self.assertTrue(all(r["label"] is True
                            for r in slices["low_overlap_same_sense"]))

    def test_rare_sense_uses_training_frequency_not_test_frequency(self):
        slices = build_slices(self.fixture_rows())
        rare_ids = {r["id"] for r in slices["rare_sense"]}
        self.assertIn("te5", rare_ids)  # sense never observed in train
        self.assertNotIn("te4", rare_ids)  # common s1 in train

    def test_positive_training_pair_counts_each_sense_once(self):
        slices = build_slices(self.fixture_rows())
        common = next(r for r in slices["all_test"] if r["id"] == "te4")
        self.assertEqual(common["training_sense_pair_frequency"], [6, 6])

    def test_polysemous_lemma_uses_distinct_training_sense_ids(self):
        slices = build_slices(self.fixture_rows())
        poly_ids = {r["id"] for r in slices["polysemous_lemma"]}
        self.assertIn("te1", poly_ids)  # bank has s1, s2, s3
        self.assertNotIn("te5", poly_ids)  # rare has one training sense

    def test_read_predictions_requires_exact_test_id_coverage(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in (
                "ls12", "ls13", "ls15",
                "validation_global_majority", "validation_source_majority",
            ):
                (root / f"{name}.jsonl").write_text(
                    json.dumps({"id": "a", "gold": True, "prediction": True}) + "\n",
                    encoding="utf-8",
                )
            loaded = read_predictions(root, {"a"})
            self.assertEqual(set(loaded), {
                "ls12", "ls13", "ls15",
                "validation_global_majority", "validation_source_majority",
            })
            with self.assertRaises(ValueError):
                read_predictions(root, {"a", "b"})

    def test_stable_tail_uses_id_tie_break(self):
        values = [
            {"id": "b", "surface_jaccard": 0.5},
            {"id": "a", "surface_jaccard": 0.5},
            {"id": "c", "surface_jaccard": 0.2},
        ]
        self.assertEqual(
            [r["id"] for r in stable_tail(values, largest=True, fraction=0.33)],
            ["b"],
        )


    def test_prediction_rows_validate_gold_and_reject_non_boolean_decisions(self):
        benchmark = [row("a", "test", True, ["s1", "s1"],
                         "bank funds", "bank capital")]
        good = {"system": [{
            "id": "a", "gold": True, "prediction": None,
            "source": "DANTE", "lemma": "bank", "pos": "noun",
        }]}
        validate_prediction_rows(good, benchmark)
        bad_gold = {"system": [{**good["system"][0], "gold": False}]}
        with self.assertRaises(ValueError):
            validate_prediction_rows(bad_gold, benchmark)
        bad_value = {"system": [{**good["system"][0], "prediction": 1}]}
        with self.assertRaises(ValueError):
            validate_prediction_rows(bad_value, benchmark)


if __name__ == "__main__":
    unittest.main()
