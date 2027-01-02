import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Phase_LS1_17"))
from argument_structure import analyze_sentence
def make(text,specs):
 spans=[];lemmas=[];tags=[]
 for surface,lemma,tag in specs:
  start=text.index(surface,spans[-1][1] if spans else 0);spans.append([start,start+len(surface)]);lemmas.append(lemma);tags.append(tag)
 return analyze_sentence(text,spans,lemmas,tags)
class ArgumentStructureTests(unittest.TestCase):
 def test_active_subject_object(self):
  r=make("The bank approved loans.",[("The","the","DT"),("bank","bank","NN"),("approved","approve","VBD"),("loans","loan","NNS"),(".",".",".")]);f=r["predicate_frames"][0]
  self.assertEqual((f["subject_token_index"],f["object_token_index"]),(1,3))
  self.assertIn("subject",{x["role"] for x in r["tokens"][1]["roles"]})
  self.assertIn("direct_object",{x["role"] for x in r["tokens"][3]["roles"]})
 def test_passive_patient_and_agent(self):
  r=make("Loans were approved by banks.",[("Loans","loan","NNS"),("were","be","VBD"),("approved","approve","VBN"),("by","by","IN"),("banks","bank","NNS"),(".",".",".")]);f=r["predicate_frames"][0]
  self.assertEqual(f["voice"],"passive_candidate");self.assertEqual(f["passive_patient_token_index"],0);self.assertEqual(f["agent_token_index"],4)
 def test_copular_nominal_complement_is_not_direct_object(self):
  r=make("Northern liberals are chief supporters.",[("Northern","northern","JJ"),("liberals","liberal","NNS"),("are","be","VBP"),("chief","chief","JJ"),("supporters","supporter","NNS"),(".",".",".")]);f=r["predicate_frames"][0]
  self.assertEqual(f["voice"],"copular_candidate")
  self.assertEqual(f["subject_token_index"],1)
  self.assertEqual(f["predicative_complement_token_index"],4)
  self.assertIsNone(f["object_token_index"])
  self.assertIn("predicative_complement",{x["role"] for x in r["tokens"][4]["roles"]})
 def test_preposition_with_verb_pos_is_not_predicate(self):
  r=make("They derive from sources.",[("They","they","PRP"),("derive","derive","VBP"),("from","from","VB"),("sources","source","NNS"),(".",".",".")])
  self.assertEqual(len(r["predicate_frames"]),1)
  self.assertEqual(r["predicate_frames"][0]["lemma"],"derive")
  self.assertIn("preposition_object",{x["role"] for x in r["tokens"][3]["roles"]})
 def test_have_auxiliary_does_not_create_extra_predicate(self):
  r=make("They have also led nations.",[("They","they","PRP"),("have","have","VBP"),("also","also","RB"),("led","lead","VBN"),("nations","nation","NNS"),(".",".",".")])
  self.assertEqual(len(r["predicate_frames"]),1)
  f=r["predicate_frames"][0]
  self.assertEqual(f["lemma"],"lead")
  self.assertEqual(f["subject_token_index"],0)
  self.assertEqual(f["object_token_index"],4)
 def test_be_progressive_auxiliary_does_not_create_extra_predicate(self):
  r=make("They are running quickly.",[("They","they","PRP"),("are","be","VBP"),("running","run","VBG"),("quickly","quickly","RB"),(".",".",".")])
  self.assertEqual(len(r["predicate_frames"]),1)
  self.assertEqual(r["predicate_frames"][0]["lemma"],"run")
  self.assertEqual(r["predicate_frames"][0]["subject_token_index"],0)
 def test_modal_and_negation(self):
  r=make("She may not approve loans.",[("She","she","PRP"),("may","may","MD"),("not","not","RB"),("approve","approve","VB"),("loans","loan","NNS"),(".",".",".")]);f=r["predicate_frames"][0]
  self.assertEqual(f["modal_token_indices"],[1]);self.assertEqual(f["negation_token_indices"],[2])
 def test_coordination_segments(self):
  r=make("She approved loans and he rejected applications.",[("She","she","PRP"),("approved","approve","VBD"),("loans","loan","NNS"),("and","and","CC"),("he","he","PRP"),("rejected","reject","VBD"),("applications","application","NNS"),(".",".",".")])
  self.assertEqual(len(r["clause_ranges"]),2);self.assertEqual(len(r["predicate_frames"]),2);self.assertNotEqual(r["predicate_frames"][0]["clause_index"],r["predicate_frames"][1]["clause_index"])
 def test_prepositional_object_not_direct_object(self):
  r=make("They walked beside rivers.",[("They","they","PRP"),("walked","walk","VBD"),("beside","beside","IN"),("rivers","river","NNS"),(".",".",".")])
  self.assertIn("preposition_object",{x["role"] for x in r["tokens"][3]["roles"]});self.assertIsNone(r["predicate_frames"][0]["object_token_index"])
 def test_spans_and_determinism(self):
  text="The bank approved loans.";s=[("The","the","DT"),("bank","bank","NN"),("approved","approve","VBD"),("loans","loan","NNS"),(".",".",".")];a=make(text,s)
  self.assertEqual(a,make(text,s))
  for t in a["tokens"]: self.assertEqual(text[t["char_start"]:t["char_end"]],t["surface"])
 def test_invalid_span_fails_closed(self):
  with self.assertRaises(ValueError): analyze_sentence("bank",[[1,5]],["bank"],["NN"])
 def test_no_predicate_is_valid_empty_structure(self):
  r=make("The large bank.",[("The","the","DT"),("large","large","JJ"),("bank","bank","NN"),(".",".",".")]);self.assertEqual(r["predicate_frames"],[])
if __name__=="__main__": unittest.main()
