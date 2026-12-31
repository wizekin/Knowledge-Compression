import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Phase_LS1"))
sys.path.insert(0,str(ROOT/"Phase_LS1_2"))
from contextual_wsd import analyze_contextual_senses

class FakeLexicon:
    def lemmatize(self, word, pos=None):
        forms={"deposited":"deposit","deposits":"deposit","banks":"bank","rivers":"river"}
        lemma=forms.get(word.casefold(),word.casefold())
        return [{"lemma":lemma,"pos":"n","method":"fixture"}]
    def lookup(self, word, pos=None):
        if word.casefold()!="bank" or pos not in (None,"n"): return {"senses":[]}
        return {"senses":[
            {"sense_id":"bank-financial","synset_id":"s-fin","lemma":"bank","pos":"n",
             "definition_gloss":"a financial institution that accepts deposits and lends money",
             "members_same_sense":["depository financial institution"]},
            {"sense_id":"bank-river","synset_id":"s-riv","lemma":"bank","pos":"n",
             "definition_gloss":"sloping land beside a river or other body of water",
             "members_same_sense":["riverside"]},
        ]}

class ContextualWSDTests(unittest.TestCase):
    def test_financial_context_selects_financial_sense_with_trace(self):
        r=analyze_contextual_senses("She deposited money in the bank.",FakeLexicon())
        bank=next(x for x in r["results"] if x["surface"]=="bank")
        self.assertEqual(bank["selected_sense_id"],"bank-financial")
        self.assertIn("deposit",bank["ranked_senses"][0]["overlap_evidence"])
        self.assertEqual(bank["status"],"selected_by_lexical_overlap")
    def test_river_context_selects_river_sense(self):
        r=analyze_contextual_senses("They walked beside the river bank.",FakeLexicon())
        bank=next(x for x in r["results"] if x["surface"]=="bank")
        self.assertEqual(bank["selected_sense_id"],"bank-river")
        self.assertIn("river",bank["ranked_senses"][0]["overlap_evidence"])
    def test_equal_scores_abstain(self):
        r=analyze_contextual_senses("money river bank",FakeLexicon())
        bank=next(x for x in r["results"] if x["surface"]=="bank")
        self.assertEqual(bank["status"],"abstained_ambiguous_tie")
        self.assertIsNone(bank["selected_sense_id"])
    def test_no_contextual_overlap_abstains(self):
        r=analyze_contextual_senses("quietly bank",FakeLexicon())
        bank=next(x for x in r["results"] if x["surface"]=="bank")
        self.assertEqual(bank["status"],"abstained_no_contextual_evidence")
    def test_nonambiguous_or_unknown_word_does_not_invent_sense(self):
        r=analyze_contextual_senses("unlistedword",FakeLexicon())
        self.assertEqual(r["results"][0]["status"],"no_lexical_sense")
    def test_sentence_boundaries_keep_context_separate(self):
        r=analyze_contextual_senses("money. river bank",FakeLexicon())
        bank=next(x for x in r["results"] if x["surface"]=="bank")
        self.assertEqual(bank["selected_sense_id"],"bank-river")
        self.assertNotIn("money",bank["context_terms"])
    def test_deterministic_output(self):
        text="They walked beside the river bank."
        self.assertEqual(analyze_contextual_senses(text,FakeLexicon()),
                         analyze_contextual_senses(text,FakeLexicon()))

if __name__=="__main__": unittest.main()
