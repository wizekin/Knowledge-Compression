import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from Phase_LS1_12.evaluate_primary import (
    BoundedCachedLexicon, majority_label, metrics, mcnemar_exact, normalize_pos,
    resolve_target, sha256_file, validate_primary, wilson,
)


class FakeLexicon:
    def __init__(self):
        self.lookup_calls = 0
        self.lemma_calls = 0
        self.last_pos = "not-called"

    def lemmatize(self, surface, pos=None):
        self.lemma_calls += 1
        self.last_pos = pos
        if pos not in (None, "n", "v", "a", "r"):
            raise ValueError("pos must be one of n, v, a, r or None")
        forms = {"banks": "bank", "ran": "run", "children": "child"}
        lemma = forms.get(surface.casefold())
        return [{"lemma": lemma}] if lemma else []

    def lookup(self, surface, pos=None):
        self.lookup_calls += 1
        return {"senses": [{"definition_gloss": 'definition "leaky example" tail'}]}

    def metadata(self):
        return {"format": "fake"}


class EvaluationFoundationTests(unittest.TestCase):
    def test_metrics_count_abstentions_as_wrong_for_all_instance_accuracy(self):
        rows = [
            {"id": "1", "gold": True, "prediction": True},
            {"id": "2", "gold": False, "prediction": False},
            {"id": "3", "gold": True, "prediction": None},
            {"id": "4", "gold": False, "prediction": True},
        ]
        result = metrics(rows)
        self.assertEqual(result["instances"], 4)
        self.assertEqual(result["selected"], 3)
        self.assertEqual(result["abstentions"], 1)
        self.assertEqual(result["correct_all_abstentions_wrong"], 2)
        self.assertEqual(result["accuracy_all_abstentions_wrong"], 0.5)
        self.assertAlmostEqual(result["balanced_accuracy_abstentions_wrong"], 0.5)

    def test_wilson_interval_bounds(self):
        interval = wilson(5, 10)
        self.assertEqual(len(interval), 2)
        self.assertLessEqual(interval[0], 0.5)
        self.assertGreaterEqual(interval[1], 0.5)
        self.assertIsNone(wilson(0, 0))

    def test_majority_tie_breaks_false(self):
        self.assertFalse(majority_label([
            {"label": True}, {"label": False}
        ]))
        self.assertTrue(majority_label([
            {"label": True}, {"label": True}, {"label": False}
        ]))

    def test_exact_mcnemar_uses_paired_correctness_and_abstentions_as_wrong(self):
        left = [
            {"id": "1", "gold": True, "prediction": True},
            {"id": "2", "gold": False, "prediction": None},
            {"id": "3", "gold": True, "prediction": False},
        ]
        right = [
            {"id": "1", "gold": True, "prediction": False},
            {"id": "2", "gold": False, "prediction": False},
            {"id": "3", "gold": True, "prediction": True},
        ]
        result = mcnemar_exact(left, right)
        self.assertEqual(result["left_correct_only"], 1)
        self.assertEqual(result["right_correct_only"], 2)
        self.assertAlmostEqual(result["two_sided_exact_p"], 1.0)


    def test_exact_mcnemar_handles_large_test_sets_without_integer_overflow(self):
        left = [
            {"id": str(i), "gold": True, "prediction": True}
            for i in range(40000)
        ]
        right = [
            {"id": str(i), "gold": True, "prediction": False}
            for i in range(40000)
        ]
        result = mcnemar_exact(left, right)
        self.assertEqual(result["discordant_pairs"], 40000)
        self.assertEqual(result["two_sided_exact_p"], 0.0)
        self.assertLess(result["two_sided_exact_p_log10"], -1000)

    def test_exact_mcnemar_rejects_unpaired_ids(self):
        with self.assertRaises(ValueError):
            mcnemar_exact(
                [{"id": "a", "gold": True, "prediction": True}],
                [{"id": "b", "gold": True, "prediction": True}],
            )


    def test_source_pos_aliases_normalize_to_oewn_codes(self):
        self.assertEqual(normalize_pos("noun"), "n")
        self.assertEqual(normalize_pos("verb"), "v")
        self.assertEqual(normalize_pos("adj"), "a")
        self.assertEqual(normalize_pos("adjective."), "a")
        self.assertEqual(normalize_pos("adv"), "r")
        self.assertIsNone(normalize_pos("unknown-source-tag"))

    def test_unknown_pos_uses_unconstrained_lemmatization_and_is_reported(self):
        base = FakeLexicon()
        span, status = resolve_target("The banks rose.", "bank", "unknown-tag", base)
        self.assertEqual(span, (4, 9))
        self.assertEqual(status, "unique_target_pos_unconstrained")
        self.assertIsNone(base.last_pos)

    def test_abbreviated_pos_uses_valid_oewn_code(self):
        base = FakeLexicon()
        span, status = resolve_target("The banks rose.", "bank", "adj.", base)
        self.assertEqual(span, (4, 9))
        self.assertEqual(status, "unique_target")
        self.assertEqual(base.last_pos, "a")

    def test_target_resolution_accepts_only_unique_lemma_match(self):
        span, status = resolve_target("The banks rose.", "bank", "noun", FakeLexicon())
        self.assertEqual(status, "unique_target")
        self.assertEqual(span, (4, 9))

    def test_target_resolution_abstains_on_repeated_occurrences(self):
        span, status = resolve_target("A bank beside the bank.", "bank", "noun", FakeLexicon())
        self.assertIsNone(span)
        self.assertEqual(status, "ambiguous_repeated_target")

    def test_target_resolution_reports_missing_target(self):
        span, status = resolve_target("The river flooded.", "bank", "noun", FakeLexicon())
        self.assertIsNone(span)
        self.assertEqual(status, "target_not_found")


    def test_bounded_lexicon_cache_strips_quoted_examples_and_evicts_old_entries(self):
        base = FakeLexicon()
        lexicon = BoundedCachedLexicon(base, max_entries=1)
        first = lexicon.lookup("bank")
        self.assertEqual(first["senses"][0]["definition_gloss"], "definition   tail")
        lexicon.lookup("bank")
        self.assertEqual(base.lookup_calls, 1)
        lexicon.lookup("river")
        lexicon.lookup("bank")
        self.assertEqual(base.lookup_calls, 3)

    def test_bounded_lexicon_caches_lemmatization(self):
        base = FakeLexicon()
        lexicon = BoundedCachedLexicon(base, max_entries=2)
        lexicon.lemmatize("banks")
        lexicon.lemmatize("banks")
        self.assertEqual(base.lemma_calls, 1)

    def test_primary_benchmark_hash_and_source_licences_are_checked(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            benchmark = root / "primary.jsonl"
            rows = []
            for source, license_name in (("A", "CC0"), ("B", "CC-BY")):
                for split in ("train", "validation", "test"):
                    rows.append({
                        "id": f"{source}-{split}", "source": source, "license": license_name,
                        "split": split, "lemma": f"{source}-{split}", "pos": "noun",
                        "sentence1": "A sample sentence.", "sentence2": "Another sample.",
                        "label": True, "sense_ids": ["sense-x", "sense-x"],
                    })
            benchmark.write_text("".join(json.dumps(x) + "\n" for x in rows), encoding="utf-8")
            report = {
                "format": "KC-LS111-SOURCE-QUALIFIED-BENCHMARK", "status": "frozen",
                "qualified": True,
                "primary_benchmark": {
                    "sha256": sha256_file(benchmark), "rows": 6, "sources": ["A", "B"],
                    "source_specific_licenses": {"A": "CC0", "B": "CC-BY"},
                },
                "source_report": {"A": {"qualified": True}, "B": {"qualified": True}},
            }
            report_path = root / "qualification.json"
            report_path.write_text(json.dumps(report), encoding="utf-8")
            loaded, verified = validate_primary(benchmark, report_path)
            self.assertEqual(len(loaded), 6)
            self.assertEqual(verified["status"], "frozen")

    def test_primary_benchmark_rejects_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            benchmark = root / "primary.jsonl"
            benchmark.write_text('{"id":"x"}\n', encoding="utf-8")
            report = {
                "format": "KC-LS111-SOURCE-QUALIFIED-BENCHMARK", "status": "frozen",
                "qualified": True,
                "primary_benchmark": {
                    "sha256": "0" * 64, "sources": ["A", "B"],
                    "source_specific_licenses": {"A": "CC0", "B": "CC-BY"},
                },
            }
            report_path = root / "qualification.json"
            report_path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                validate_primary(benchmark, report_path)


if __name__ == "__main__":
    unittest.main()
