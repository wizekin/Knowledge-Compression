import hashlib, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Phase_3"))
sys.path.insert(0, str(ROOT / "Phase_LS1"))
sys.path.insert(0, str(ROOT / "Phase_LS1_2"))
from lexical_adapter import analyze_source

class FakeLexicon:
    def metadata(self): return {"resource": "synthetic-test-lexicon", "source_sha256": "fixture"}
    def lemmatize(self, word, pos=None):
        forms = {"deposited": "deposit", "banks": "bank"}
        return [{"lemma": forms.get(word.casefold(), word.casefold()), "pos": "n", "method": "fixture"}]
    def lookup(self, surface):
        table = {
            "Dogs": {"possible_lemmas":[{"lemma":"dog","pos":"n","method":"rule"}],
                     "senses":[{"sense_id":"n:dog:1:n:00000001","synset_id":"n:00000001","lemma":"dog","pos":"n","definition_gloss":"a domesticated animal"}],
                     "ambiguity_status":"single_sense_returned"},
            "running": {"possible_lemmas":[{"lemma":"run","pos":"v","method":"rule"},{"lemma":"running","pos":"n","method":"exact"}],
                        "senses":[{"sense_id":"v:run:1:v:00000002","synset_id":"v:00000002","lemma":"run","pos":"v","definition_gloss":"move fast"},
                                  {"sense_id":"n:running:1:n:00000003","synset_id":"n:00000003","lemma":"running","pos":"n","definition_gloss":"the act of running"}],
                        "ambiguity_status":"multiple_senses_returned"}}
        return table.get(surface,{"possible_lemmas":[],"senses":[],"ambiguity_status":"not_in_lexicon"})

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
        raw="Dogs, München!\r\n".encode()
        result=analyze_source(raw,FakeLexicon())
        self.assertEqual(result["source_sha256"],hashlib.sha256(raw).hexdigest())
        self.assertEqual("".join(x["raw_text"] for x in result["lines"]).encode(),raw)
    def test_crlf_lf_cr_and_unterminated_lines_are_preserved(self):
        raw=b"Dogs\r\nDogs\nDogs\rDogs"
        result=analyze_source(raw,FakeLexicon())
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
if __name__=="__main__": unittest.main()
