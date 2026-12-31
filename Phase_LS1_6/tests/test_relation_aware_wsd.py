import sys, unittest, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
for folder in ("Phase_LS1","Phase_LS1_2","Phase_LS1_3","Phase_LS1_6"): sys.path.insert(0,str(ROOT/folder))
from relation_aware_wsd import analyze_relation_aware, RELATION_WEIGHT

class FakeLexicon:
    def __init__(self,senses): self.senses=senses
    def lookup(self,surface,pos=None): return {"senses":self.senses.get(surface.casefold(),[])}
    def lemmatize(self,surface,pos=None): return [{"lemma":surface.casefold()}]

def sense(i,gloss): return {"sense_id":i,"synset_id":i,"pos":"n","definition_gloss":gloss,"members_same_sense":[]}

class RelationAwareTests(unittest.TestCase):
    def test_base_discriminative_evidence_still_selects(self):
        lex=FakeLexicon({"bank":[sense("a","financial institution"),sense("b","river shore")]})
        row=analyze_relation_aware("bank financial",lex)["results"][0]
        self.assertEqual(row["selected_sense_id"],"a")
    def test_relation_only_evidence_is_below_fixed_threshold(self):
        lex=FakeLexicon({"bank":[sense("a","institution"),sense("b","shore")]})
        rel={"a":[{"relation":"@","terms":["finance"]}],"b":[{"relation":"@","terms":["water"]}]}
        row=analyze_relation_aware("bank finance",lex,rel)["results"][0]
        self.assertIsNone(row["selected_sense_id"])
        self.assertEqual(row["ranked_senses"][0]["score"],RELATION_WEIGHT)
        self.assertEqual(row["status"],"abstained_no_discriminative_evidence")
    def test_relation_evidence_is_discounted_and_reported(self):
        lex=FakeLexicon({"bank":[sense("a","institution finance"),sense("b","shore water")]})
        rel={"a":[{"relation":"@","terms":["capital"]}],"b":[{"relation":"@","terms":["lake"]}]}
        row=analyze_relation_aware("bank finance capital",lex,rel)["results"][0]
        self.assertEqual(row["selected_sense_id"],"a")
        self.assertTrue(any(x["source"]=="typed_relation_neighbourhood" for x in row["ranked_senses"][0]["evidence"]))
    def test_shared_relation_terms_do_not_discriminate(self):
        lex=FakeLexicon({"bank":[sense("a","institution"),sense("b","shore")]})
        rel={"a":[{"relation":"@","terms":["money"]}],"b":[{"relation":"@","terms":["money"]}]}
        row=analyze_relation_aware("bank money",lex,rel)["results"][0]
        self.assertIsNone(row["selected_sense_id"])
    def test_repeated_context_terms_do_not_inflate_scores(self):
        lex=FakeLexicon({"bank":[sense("a","finance"),sense("b","river")]})
        a=analyze_relation_aware("bank finance",lex)["results"][0]
        b=analyze_relation_aware("bank finance finance finance",lex)["results"][0]
        self.assertEqual(a["top_score"],b["top_score"])
    def test_non_string_rejected(self):
        with self.assertRaises(TypeError): analyze_relation_aware(None,FakeLexicon({}))
if __name__=="__main__": unittest.main()
