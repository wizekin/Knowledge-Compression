import json, tempfile, hashlib, unittest, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from scoring.score_phase03f import metrics, flatten_gold, validate_annotation, score
ROOT=Path(__file__).parent
class Phase03FTests(unittest.TestCase):
 def test_perfect_metrics(self):
  x=metrics({'a':1},{'a':1}); self.assertEqual((x['precision'],x['recall'],x['f1']),(1,1,1))
 def test_false_positive_and_negative(self):
  x=metrics({'gold':1},{'wrong':1}); self.assertEqual((x['true_positive'],x['false_positive'],x['false_negative']),(0,1,1))
 def test_slot_flattening_keeps_sentence_and_role(self):
  s,p=flatten_gold([{'id':'S1','proposition_units':[{'predicate':'ARRIVE','slots':{'destination':'Marl','time':None}}]}])
  self.assertEqual(sum(s.values()),1); self.assertEqual(sum(p.values()),1)
 def test_template_is_not_accepted_as_frozen(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d); src=d/'sent.json'; src.write_text('[{"id":"S1","text":"A sentence."}]')
   doc={'annotation_status':'NOT_ANNOTATED','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'independent_of_extractor':None,'predictions_seen':None,'rules_seen':None,'sentences':[]}
   with self.assertRaises(ValueError): validate_annotation(doc,src,'template')
 def test_changed_sentence_text_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d); src=d/'sent.json'; src.write_text('[{"id":"S1","text":"A sentence."}]')
   doc={'annotation_status':'FROZEN_INDEPENDENT','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'independent_of_extractor':True,'predictions_seen':False,'rules_seen':False,'annotator_id':'human-1','sentences':[{'id':'S1','text':'Altered sentence.','annotation_status':'ANNOTATED','proposition_units':[{'predicate':'STATE','slots':{}}]}]}
   with self.assertRaises(ValueError): validate_annotation(doc,src,'test')

 def test_end_to_end_score_with_frozen_fixture(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d); src=d/'sentences.json'; pred=d/'predictions.json'; a=d/'a.json'; b=d/'b.json'; gold=d/'gold.json'; out=d/'out.json'
   source=[{'id':'S1','text':'Hydrogen reached Marl.'}]
   src.write_text(json.dumps(source),encoding='utf8')
   def ann(who):
    return {'annotation_status':'FROZEN_INDEPENDENT','annotator_id':who,'independent_of_extractor':True,'predictions_seen':False,'rules_seen':False,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'sentences':[{'id':'S1','text':'Hydrogen reached Marl.','annotation_status':'ANNOTATED','proposition_units':[{'predicate':'ARRIVE_AT','slots':{'subject':'hydrogen','destination':'Marl'}}]}]}
   a.write_text(json.dumps(ann('A')),encoding='utf8'); b.write_text(json.dumps(ann('B')),encoding='utf8')
   pred.write_text(json.dumps([{'id':'S1','status':'CANDIDATE_MATCH','proposition':{'predicate':'ARRIVE_AT','slots':{'subject':'Hydrogen','destination':'Marl'}}}]),encoding='utf8')
   g={'annotation_status':'FROZEN_INDEPENDENT','adjudicator_id':'judge-1','dataset_id':'fixture','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'annotator_a_file_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'annotator_b_file_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),'predictions_unseen_until_adjudication_frozen':True,'sentences':[{'id':'S1','text':'Hydrogen reached Marl.','annotation_status':'ADJUDICATED','proposition_units':[{'predicate':'ARRIVE_AT','slots':{'subject':'hydrogen','destination':'Marl'}}]}]}
   gold.write_text(json.dumps(g),encoding='utf8')
   result=score(pred,src,a,b,gold,out)
   self.assertEqual(result['slot_metrics']['f1'],1.0); self.assertEqual(result['exact_proposition_metrics']['f1'],1.0)

 def test_incomplete_sentence_set_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d); src=d/'sent.json'; src.write_text('[{"id":"S1","text":"A sentence."}]')
   doc={'annotation_status':'FROZEN_INDEPENDENT','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'independent_of_extractor':True,'predictions_seen':False,'rules_seen':False,'sentences':[]}
   with self.assertRaises(ValueError): validate_annotation(doc,src,'test')
if __name__=='__main__': unittest.main(verbosity=2)
