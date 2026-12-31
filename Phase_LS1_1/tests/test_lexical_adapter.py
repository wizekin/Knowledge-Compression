import hashlib, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
for folder in ("Phase_3","Phase_LS1","Phase_LS1_2","Phase_LS1_3"):
    sys.path.insert(0,str(ROOT/folder))
from lexical_adapter import analyze_source

class FakeLexicon:
    def metadata(self): return {"resource":"synthetic-test-lexicon","source_sha256":"fixture"}
    def lemmatize(self,word,pos=None):
        forms={"deposited":"deposit","approved":"approve","loans":"loan"}
        return [{"lemma":forms.get(word.casefold(),word.casefold()),"pos":"n","method":"fixture"}]
    def lookup(self,surface,pos=None):
        table={
          "Dogs":{"possible_lemmas":[{"lemma":"dog","pos":"n","method":"rule"}],"senses":[
            {"sense_id":"dog-sense","synset_id":"dog-synset","lemma":"dog","pos":"n","definition_gloss":"domesticated animal"}],"ambiguity_status":"single_sense_returned"},
          "running":{"possible_lemmas":[{"lemma":"run","pos":"v","method":"rule"},{"lemma":"running","pos":"n","method":"exact"}],"senses":[
            {"sense_id":"run-sense","synset_id":"run-synset","lemma":"run","pos":"v","definition_gloss":"move fast"},
            {"sense_id":"running-sense","synset_id":"running-synset","lemma":"running","pos":"n","definition_gloss":"act of running"}],"ambiguity_status":"multiple_senses_returned"},
          "bank":{"possible_lemmas":[{"lemma":"bank","pos":"n","method":"exact"}],"senses":[
            {"sense_id":"financial","synset_id":"s1","lemma":"bank","pos":"n","definition_gloss":"financial institution accepting deposits"},
            {"sense_id":"river","synset_id":"s2","lemma":"bank","pos":"n","definition_gloss":"sloping land beside a river"}],"ambiguity_status":"multiple_senses_returned"},
          "approved":{"possible_lemmas":[{"lemma":"approve","pos":"v","method":"fixture"}],"senses":[],"ambiguity_status":"no_senses"},
          "loans":{"possible_lemmas":[{"lemma":"loan","pos":"n","method":"fixture"}],"senses":[],"ambiguity_status":"no_senses"},
          "The":{"possible_lemmas":[],"senses":[],"ambiguity_status":"not_in_lexicon"},
          "the":{"possible_lemmas":[],"senses":[],"ambiguity_status":"not_in_lexicon"},
        }
        result=table.get(surface,{"possible_lemmas":[],"senses":[],"ambiguity_status":"not_in_lexicon"})
        if pos is None:
            return result
        lemmas=[row for row in result["possible_lemmas"] if row.get("pos")==pos]
        senses=[row for row in result["senses"] if row.get("pos")==pos]
        status=("multiple_senses_returned" if len(senses)>1 else
                "single_sense_returned" if len(senses)==1 else
                "no_senses" if lemmas else "not_in_lexicon")
        return {**result,"possible_lemmas":lemmas,"senses":senses,"ambiguity_status":status}

class LexicalAdapterTests(unittest.TestCase):
    def test_morphology_and_all_senses_are_reported_without_selection(self):
        rows=analyze_source(b"Dogs are running.\n",FakeLexicon())["lines"][0]["tokens"]
        self.assertEqual(rows[0]["lemmas"][0]["lemma"],"dog")
        running=next(x for x in rows if x["surface"]=="running")
        self.assertEqual(len(running["senses"]),2)
        self.assertEqual(running["lexical_status"],"multiple_senses_returned")
    def test_utf8_byte_offsets_are_exact(self):
        raw="München, dogs!\n".encode()
        rows=analyze_source(raw,FakeLexicon())["lines"][0]["tokens"]
        self.assertEqual(raw[rows[0]["byte_start"]:rows[0]["byte_end"]].decode(),"München")
        self.assertEqual(raw[rows[1]["byte_start"]:rows[1]["byte_end"]].decode(),"dogs")
    def test_unknown_tokens_remain_visible(self):
        result=analyze_source(b"unlistedword.\n",FakeLexicon())
        self.assertEqual(result["lines"][0]["tokens"][0]["lexical_status"],"not_in_lexicon")
        self.assertEqual(result["counts"]["tokens_without_lexical_candidates"],1)
    def test_original_source_and_hash_are_preserved(self):
        raw="Dogs, München!\r\n".encode(); result=analyze_source(raw,FakeLexicon())
        self.assertEqual(result["source_sha256"],hashlib.sha256(raw).hexdigest())
        self.assertEqual("".join(x["raw_text"] for x in result["lines"]).encode(),raw)
    def test_crlf_lf_cr_and_unterminated_lines_are_preserved(self):
        raw=b"Dogs\r\nDogs\nDogs\rDogs"; result=analyze_source(raw,FakeLexicon())
        self.assertEqual("".join(x["raw_text"] for x in result["lines"]).encode(),raw)
        self.assertEqual([x["line_number"] for x in result["lines"]],[1,2,3,4])
        self.assertEqual([x["byte_start"] for x in result["lines"]],[0,6,11,16])
    def test_empty_source_has_no_lines_or_tokens(self):
        result=analyze_source(b"",FakeLexicon())
        self.assertEqual(result["lines"],[])
        self.assertEqual(result["counts"]["word_tokens"],0)
    def test_adapter_does_not_emit_claims_or_rewrite_tokens(self):
        result=analyze_source(b"Dogs are running.\n",FakeLexicon())
        self.assertNotIn("claims",result)
        self.assertEqual([x["surface"] for x in result["lines"][0]["tokens"]],["Dogs","are","running"])
    def test_phase3_adapter_exposes_grammatical_role_hypotheses(self):
        result=analyze_source(b"The bank approved loans.\n",FakeLexicon())
        bank=next(x for x in result["lines"][0]["tokens"] if x["surface"]=="bank")
        roles={row["role"] for row in bank["grammatical_context_analysis"]["grammatical_roles"]}
        self.assertIn("subject",roles)
        approved=next(x for x in result["lines"][0]["tokens"] if x["surface"]=="approved")
        approved_roles={row["role"] for row in approved["grammatical_context_analysis"]["grammatical_roles"]}
        self.assertIn("predicate",approved_roles)
        self.assertGreater(result["compositional_context_summary"]["role_hypotheses"]["subject"],0)

if __name__=="__main__": unittest.main()
