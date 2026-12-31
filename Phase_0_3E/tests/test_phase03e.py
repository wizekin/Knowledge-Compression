import json, unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_phase03e as e
ROOT=Path(__file__).resolve().parents[1]
class Phase03ETests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.items=json.loads((ROOT/'development'/'development_sentences.json').read_text(encoding='utf8'))
    def test_all_inputs_processed(self):
        out=[e.extract_one(x) for x in self.items]
        self.assertEqual(len(out),24)
        self.assertEqual({x['id'] for x in out},{x['id'] for x in self.items})
    def test_matched_spans_point_to_original_text(self):
        for item in self.items:
            p=e.extract_one(item)
            for span in p['evidence']:
                self.assertEqual(item['text'][span['start']:span['end']],span['text'])
    def test_quantity_normalization(self):
        p=e.extract_one(next(x for x in self.items if x['id']=='D20'))
        self.assertEqual(p['proposition']['slots']['quantity'],5.6)
    def test_multi_digit_comma_quantity(self):
        p=e.extract_one(next(x for x in self.items if x['id']=='D22'))
        self.assertEqual(p['proposition']['slots']['quantity'],50000)
    def test_unmatched_input_abstains(self):
        p=e.extract_one({'id':'X','text':'A completely unrelated sentence about a blue bicycle.'})
        self.assertEqual(p['status'],'UNSUPPORTED')
    def test_does_not_claim_validation(self):
        s=e.run(ROOT/'development'/'development_sentences.json',ROOT/'output_test')
        self.assertFalse(s['independent_validation'])
        self.assertFalse(s['accuracy_scored'])
    def test_no_rule_import_from_phase03c(self):
        self.assertFalse(any('Phase_0_3C' in str(x) for x in e.FRAMES))
if __name__=='__main__': unittest.main(verbosity=2)
