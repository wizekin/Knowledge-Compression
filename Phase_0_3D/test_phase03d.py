import hashlib,json,tempfile,unittest
from pathlib import Path
import run_phase03d
ROOT=Path(__file__).resolve().parent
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
if __name__=='__main__': unittest.main(verbosity=2)
