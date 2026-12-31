import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benchmark_core import (canonicalize, audit_duplicates, classification_metrics,
                            paired_comparison, build_report, parse_label)


def row(identifier, split, label, sentence1=None, sentence2=None, lemma="bank", source="S1"):
    return {"id": identifier, "source": source, "domain": "general", "split": split,
            "lemma": lemma, "sentence1": sentence1 or f"{lemma} context {identifier} alpha beta gamma",
            "sentence2": sentence2 or f"{lemma} second {identifier} delta epsilon zeta",
            "label": label}


class BenchmarkCoreTests(unittest.TestCase):
    def test_labels_are_strict(self):
        self.assertTrue(parse_label("True"))
        self.assertFalse(parse_label("False"))
        with self.assertRaises(ValueError):
            parse_label("yes")

    def test_canonicalization_normalizes_and_validates(self):
        result = canonicalize([row("a", "test", "True")])[0]
        self.assertEqual(result["lemma"], "bank")
        self.assertIs(result["label"], True)
        bad = row("b", "mystery", True)
        with self.assertRaises(ValueError):
            canonicalize([bad])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            canonicalize([row("same", "train", True), row("same", "test", False)])

    def test_target_spans_must_be_complete_and_in_bounds(self):
        bad = row("a", "test", True)
        bad["target1_start"] = 0
        with self.assertRaises(ValueError):
            canonicalize([bad])
        bad["target1_end"] = 9999
        with self.assertRaises(ValueError):
            canonicalize([bad])

    def test_exact_duplicate_across_splits_fails(self):
        a = row("a", "development", True, "the bank was closed today", "a river bank eroded")
        b = row("b", "test", True, "the bank was closed today", "a river bank eroded")
        with self.assertRaises(ValueError):
            audit_duplicates(canonicalize([a, b]))

    def test_exact_duplicate_same_split_is_reported(self):
        a = row("a", "test", True, "the bank was closed today", "a river bank eroded")
        b = row("b", "test", True, "the bank was closed today", "a river bank eroded", source="S2")
        result = audit_duplicates(canonicalize([a, b]))
        self.assertEqual(len(result["exact_duplicate_groups"]), 1)

    def test_near_duplicate_across_splits_fails(self):
        a = row("a", "development", True,
                "the bank branch opened near the river yesterday morning",
                "the river bank flooded after heavy rain yesterday morning")
        b = row("b", "test", True,
                "the bank branch opened near the river yesterday morning",
                "the river bank flooded after heavy rain yesterday evening")
        with self.assertRaises(ValueError):
            audit_duplicates(canonicalize([a, b]), near_threshold=0.75)

    def test_classification_metrics(self):
        m = classification_metrics([True, True, False, False], [True, False, True, False])
        self.assertEqual(m["correct"], 2)
        self.assertEqual(m["accuracy"], 0.5)
        self.assertEqual(m["tp"], 1)
        self.assertEqual(m["tn"], 1)

    def test_abstentions_reduce_coverage_and_count_wrong_for_accuracy(self):
        m = classification_metrics([True, False, True], [True, None, False])
        self.assertEqual(m["coverage"], 2 / 3)
        self.assertEqual(m["abstained"], 1)
        self.assertEqual(m["accuracy"], 1 / 3)
        self.assertEqual(m["selective_accuracy"], 0.5)

    def test_mcnemar_detects_discordant_pairs(self):
        result = paired_comparison([True, False, True, False],
                                   [True, False, False, False],
                                   [True, True, True, True])
        self.assertEqual(result["first_only_correct"], 2)
        self.assertEqual(result["second_only_correct"], 1)
        self.assertEqual(result["mcnemar_exact_two_sided_p"], 1.0)

    def test_report_uses_development_for_baseline_and_seals_test(self):
        rows = canonicalize([
            row("d1", "development", True), row("d2", "development", True),
            row("t1", "test", True, lemma="riverbank"),
            row("t2", "test", False, lemma="riverbank"),
        ])
        predictions = {"model": {"t1": True, "t2": False}}
        report = build_report(rows, predictions)
        self.assertEqual(report["counts"]["sealed_test"], 2)
        self.assertEqual(report["test_metrics"]["model"]["accuracy"], 1.0)
        self.assertEqual(report["test_metrics"]["development_majority"]["accuracy"], 0.5)
        self.assertIn("riverbank", report["by_lemma"])

    def test_missing_or_extra_test_predictions_fail(self):
        rows = canonicalize([row("d", "development", True), row("t", "test", True)])
        with self.assertRaises(ValueError):
            build_report(rows, {"model": {}})
        with self.assertRaises(ValueError):
            build_report(rows, {"model": {"t": True, "extra": False}})

    def test_no_test_or_no_development_fails(self):
        with self.assertRaises(ValueError):
            build_report(canonicalize([row("t", "test", True)]), {})
        with self.assertRaises(ValueError):
            build_report(canonicalize([row("d", "development", True)]), {})


if __name__ == "__main__":
    unittest.main()
