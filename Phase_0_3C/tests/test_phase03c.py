import json, tempfile, unittest
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run_phase03c import extract_one, run, DEFAULT_INPUT

class ExtractorTests(unittest.TestCase):
    def test_all_15_demo_sentences_are_handled_or_explicitly_abstained(self):
        data=json.loads(DEFAULT_INPUT.read_text(encoding='utf-8'))
        out=[extract_one(x) for x in data]
        self.assertEqual(len(out),15)
        self.assertTrue(all(x['status'] in {'EXTRACTED','UNSUPPORTED'} for x in out))
    def test_negation_is_preserved(self):
        x=extract_one({'id':'T','text':'At the time of FID, ACER found no publicly secured offtake for the RWE Lingen project.'})
        self.assertEqual(x['proposition']['slots']['polarity'],'negative')
    def test_potential_is_not_asserted_as_achieved(self):
        x=extract_one({'id':'T','text':'FNB Gas says the wider GET H2 project could reduce CO2 emissions by as much as 16 million tonnes by 2030.'})
        self.assertEqual(x['proposition']['slots']['modality'],'potential')
    def test_misleading_claim_is_interpreted_literally_not_verified(self):
        x=extract_one({'id':'T','text':'The 16-million-tonne CO2 reduction has already been achieved by the Lingen-to-Marl pipeline.'})
        self.assertEqual(x['proposition']['predicate'],'ACHIEVED_BY')
        self.assertEqual(x['proposition']['slots']['temporal_status'],'already_achieved')
        self.assertIn('no general semantic inference or evidence verification',x['limitations'][0])
    def test_unknown_sentence_abstains(self):
        x=extract_one({'id':'T','text':'The committee met in Berlin on Tuesday.'})
        self.assertEqual(x['status'],'UNSUPPORTED')
        self.assertIsNone(x['proposition']['predicate'])
    def test_default_input_uses_canonical_sibling_phase03b_dataset(self):
        self.assertEqual(DEFAULT_INPUT, Path(__file__).resolve().parents[2] / 'Phase_0_3B' / 'blind_sentences.json')
        self.assertTrue(DEFAULT_INPUT.is_file())

    def test_runner_does_not_read_gold(self):
        with tempfile.TemporaryDirectory() as td:
            s=run(DEFAULT_INPUT,Path(td))
            self.assertFalse(s['gold_annotations_read'])
            self.assertFalse(s['interpretations_read'])
            self.assertTrue((Path(td)/'predictions.json').exists())

if __name__=='__main__': unittest.main(verbosity=2)
