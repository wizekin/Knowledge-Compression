import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Phase_LS1"))
sys.path.insert(0,str(ROOT/"Phase_LS1_3"))
from compositional_context import analyze_compositional_context

class FakeLexicon:
    def lemmatize(self,word,pos=None):
        forms={"deposited":"deposit","walked":"walk","approved":"approve","loans":"loan","banks":"bank"}
        lemma=forms.get(word.casefold(),word.casefold())
        rows=[]
        for p in ("n","v","a","r"):
            if p=="v" and lemma in {"deposit","walk","approve","be"}: rows.append({"lemma":lemma,"pos":p})
            elif p=="n" and lemma in {"bank","river","money","loan","she","they"}: rows.append({"lemma":lemma,"pos":p})
            elif p=="a" and lemma in {"solvent","large"}: rows.append({"lemma":lemma,"pos":p})
        return rows
    def lookup(self,word):
        lemma={"deposited":"deposit","walked":"walk","approved":"approve","loans":"loan"}.get(word.casefold(),word.casefold())
        pos=self.lemmatize(word)
        senses=[]
        if lemma=="bank":
            senses=[
             {"sense_id":"financial","synset_id":"s1","pos":"n","definition_gloss":"financial institution that accepts deposits and lends money","members_same_sense":["depository"]},
             {"sense_id":"river","synset_id":"s2","pos":"n","definition_gloss":"sloping land beside a river","members_same_sense":["riverside"]}]
        return {"possible_lemmas":pos,"senses":senses}

class CompositionalContextTests(unittest.TestCase):
    def test_subject_role_is_traceable(self):
        r=analyze_compositional_context("The bank approved loans.",FakeLexicon())
        toks=r["sentences"][0]["tokens"]
        bank=next(x for x in toks if x["surface"]=="bank")
        self.assertIn("subject",{x["role"] for x in bank["grammatical_roles"]})
        self.assertEqual(r["sentences"][0]["predicate_frames"][0]["subject_token_index"],1)
    def test_direct_object_role_is_traceable(self):
        r=analyze_compositional_context("She approved loans.",FakeLexicon())
        loan=next(x for x in r["sentences"][0]["tokens"] if x["surface"]=="loans")
        self.assertIn("direct_object",{x["role"] for x in loan["grammatical_roles"]})
    def test_preposition_object_and_noun_modifier(self):
        r=analyze_compositional_context("They walked beside the river bank.",FakeLexicon())
        toks=r["sentences"][0]["tokens"]
        bank=next(x for x in toks if x["surface"]=="bank")
        river=next(x for x in toks if x["surface"]=="river")
        self.assertIn("preposition_object",{x["role"] for x in bank["grammatical_roles"]})
        self.assertIn("noun_modifier",{x["role"] for x in river["grammatical_roles"]})
    def test_role_weighted_context_prefers_river_sense(self):
        r=analyze_compositional_context("They walked beside the river bank.",FakeLexicon())
        bank=next(x for x in r["sentences"][0]["tokens"] if x["surface"]=="bank")
        self.assertEqual(bank["selected_sense_id"],"river")
        self.assertEqual(bank["status"],"selected_by_role_weighted_overlap")
    def test_financial_context_prefers_financial_sense(self):
        r=analyze_compositional_context("The bank approved loans and deposits.",FakeLexicon())
        bank=next(x for x in r["sentences"][0]["tokens"] if x["surface"]=="bank")
        self.assertEqual(bank["selected_sense_id"],"financial")
    def test_ambiguous_or_missing_context_abstains(self):
        r=analyze_compositional_context("bank",FakeLexicon())
        bank=r["sentences"][0]["tokens"][0]
        self.assertEqual(bank["status"],"abstained_no_role_evidence")
    def test_deterministic_and_source_spans(self):
        text="The bank approved loans."
        a=analyze_compositional_context(text,FakeLexicon())
        self.assertEqual(a,analyze_compositional_context(text,FakeLexicon()))
        token=next(x for x in a["sentences"][0]["tokens"] if x["surface"]=="bank")
        self.assertEqual(text[token["char_start"]:token["char_end"]],"bank")

if __name__=="__main__": unittest.main()
