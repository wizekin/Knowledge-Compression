import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
for folder in ("Phase_LS1", "Phase_LS1_2", "Phase_LS1_3", "Phase_LS1_5"):
    sys.path.insert(0, str(ROOT / folder))
from contrastive_wsd import analyze_contrastive_senses
from evaluate_ls15 import validate_frozen_benchmark, EXPECTED_BENCHMARK_SHA256
import tempfile

class FakeLexicon:
    def __init__(self, senses): self.senses = senses
    def lookup(self, surface, pos=None): return {"senses": self.senses.get(surface.casefold(), [])}
    def lemmatize(self, surface, pos=None): return [{"lemma": surface.casefold()}]
    def metadata(self): return {"resource": "fixture"}

def sense(identifier, gloss):
    return {"sense_id": identifier, "synset_id": identifier, "pos": "n",
            "definition_gloss": gloss, "members_same_sense": []}

class ContrastiveScoringTests(unittest.TestCase):
    def test_shared_terms_do_not_discriminate(self):
        lex = FakeLexicon({"bank": [sense("s1", "institution money"), sense("s2", "river money")]})
        row = analyze_contrastive_senses("bank money", lex)["results"][0]
        self.assertEqual(row["status"], "abstained_no_discriminative_evidence")

    def test_unique_term_selects_candidate(self):
        lex = FakeLexicon({"bank": [sense("s1", "financial institution"), sense("s2", "river shore")]})
        row = analyze_contrastive_senses("bank financial", lex)["results"][0]
        self.assertEqual(row["selected_sense_id"], "s1")

    def test_tie_abstains(self):
        lex = FakeLexicon({"bank": [sense("s1", "financial"), sense("s2", "river")]})
        row = analyze_contrastive_senses("bank financial river", lex)["results"][0]
        self.assertEqual(row["status"], "abstained_ambiguous_tie")

    def test_single_candidate_uses_lexical_support(self):
        lex = FakeLexicon({"bank": [sense("s1", "financial institution")]})
        row = analyze_contrastive_senses("bank financial", lex)["results"][0]
        self.assertEqual(row["selected_sense_id"], "s1")

    def test_repeated_terms_do_not_inflate_score(self):
        lex = FakeLexicon({"bank": [sense("s1", "financial"), sense("s2", "river")]})
        a = analyze_contrastive_senses("bank financial", lex)["results"][0]
        b = analyze_contrastive_senses("bank financial financial financial", lex)["results"][0]
        self.assertEqual(a["ranked_senses"][0]["score"], b["ranked_senses"][0]["score"])

    def test_role_diagnostics_do_not_change_score(self):
        lex = FakeLexicon({"bank": [sense("s1", "financial"), sense("s2", "river")],
                           "financial": [sense("s3", "related to finance")]})
        row = next(r for r in analyze_contrastive_senses("financial bank", lex)["results"] if r["surface"] == "bank")
        self.assertIn("grammatical_roles", row)
        self.assertEqual(row["ranked_senses"][0]["score"], 1.0)

    def test_frozen_benchmark_digest_is_pinned(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "benchmark.jsonl"
            path.write_text("fixture", encoding="utf-8")
            with self.assertRaises(ValueError):
                validate_frozen_benchmark(path)
            self.assertEqual(len(EXPECTED_BENCHMARK_SHA256), 64)

    def test_non_string_rejected(self):
        with self.assertRaises(TypeError): analyze_contrastive_senses(None, FakeLexicon({}))

if __name__ == "__main__": unittest.main()
