import hashlib,json,tempfile,unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_phase03d
from score_phase03d import score_records
ROOT=Path(__file__).resolve().parents[1]
class Phase03DTests(unittest.TestCase):
 def test_all_heldout_sentences_are_processed(self):
  with tempfile.TemporaryDirectory() as td:
   s=run_phase03d.run(ROOT/'blind'/'heldout_sentences.json',Path(td))
   self.assertEqual(s['sentences'],24)
   self.assertEqual(s['status_counts'],{'UNSUPPORTED':24})
 def test_runner_does_not_read_gold_or_source_manifest(self):
  with tempfile.TemporaryDirectory() as td:
   s=run_phase03d.run(ROOT/'blind'/'heldout_sentences.json',Path(td))
   self.assertFalse(s['gold_annotations_read'])
   self.assertFalse(s['source_manifest_read'])
 def test_input_hash_matches_exact_bytes(self):
  raw=(ROOT/'blind'/'heldout_sentences.json').read_bytes()
  with tempfile.TemporaryDirectory() as td:
   s=run_phase03d.run(ROOT/'blind'/'heldout_sentences.json',Path(td))
   self.assertEqual(s['input_sha256'],hashlib.sha256(raw).hexdigest())
 def test_predictions_are_abstentions_not_guesses(self):
  with tempfile.TemporaryDirectory() as td:
   out=Path(td); run_phase03d.run(ROOT/'blind'/'heldout_sentences.json',out)
   preds=json.loads((out/'predictions.json').read_text(encoding='utf8'))
   self.assertTrue(all(x['status']=='UNSUPPORTED' and x['proposition']['predicate'] is None for x in preds))
 def test_gold_template_is_not_frozen(self):
  template=json.loads((ROOT/'annotations'/'gold_annotations_template.json').read_text(encoding='utf8'))
  self.assertEqual(template['annotation_status'],'NOT_ANNOTATED')
  self.assertTrue(all(x['annotation_status']=='NOT_ANNOTATED' for x in template['sentences']))
 def test_phase03c_rule_count_unchanged(self):
  self.assertEqual(len(run_phase03d.run_phase03c.PATTERNS),15)

 def test_optional_scorer_compares_predicate_and_nested_slots(self):
  preds=[{'id':'S1','status':'EXTRACTED','proposition':{'predicate':'ARRIVE_AT','slots':{'destination':'Marl','subject':'hydrogen'}}}]
  gold=[{'id':'S1','proposition_units':[{'predicate':'ARRIVE_AT','slots':{'destination':'Marl','subject':'hydrogen'}}]}]
  result=score_records(preds,gold)
  self.assertEqual(result['slot_scores']['predicate']['correct'],1)
  self.assertEqual(result['slot_scores']['destination']['correct'],1)
  self.assertEqual(result['slot_scores']['subject']['correct'],1)
  self.assertEqual(result['single_proposition_exact_match']['correct'],1)

 def test_optional_scorer_penalizes_extra_and_missing_slots(self):
  preds=[{'id':'S1','status':'EXTRACTED','proposition':{'predicate':'ARRIVE_AT','slots':{'destination':'Marl','origin':'Lingen'}}}]
  gold=[{'id':'S1','proposition_units':[{'predicate':'ARRIVE_AT','slots':{'destination':'Marl','subject':'hydrogen'}}]}]
  result=score_records(preds,gold)
  self.assertEqual(result['slot_scores']['destination']['correct'],1)
  self.assertEqual(result['slot_scores']['origin']['incorrect'],1)
  self.assertEqual(result['slot_scores']['subject']['incorrect'],1)
  self.assertEqual(result['single_proposition_exact_match']['incorrect'],1)

 def test_optional_scorer_marks_multi_proposition_rows_unscorable(self):
  preds=[{'id':'S1','status':'UNSUPPORTED','proposition':{'predicate':None,'slots':{}}}]
  gold=[{'id':'S1','proposition_units':[{'predicate':'A','slots':{}},{'predicate':'B','slots':{}}]}]
  result=score_records(preds,gold)
  self.assertEqual(result['single_proposition_exact_match']['unscorable'],1)
  self.assertEqual(result['slot_scores']['predicate']['unscorable'],1)

if __name__=='__main__': unittest.main(verbosity=2)
