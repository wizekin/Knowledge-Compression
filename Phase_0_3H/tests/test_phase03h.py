import json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import phase03h_refine as h

class Phase03HTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d=ROOT/'inputs'/'Phase_0_3G'/'Phase_0_3E'
        cls.sources=h.load(d/'development'/'development_sentences.json')
        cls.preds=h.load(d/'output'/'predictions.json')
        cls.manifest=h.load(d/'docs'/'source_manifest_for_development.json')
        cls.src={x['id']:x for x in cls.sources}
        cls.pred={x['id']:x for x in cls.preds}
        cls.man={x['id']:x for x in cls.manifest}
        cls.rows={x['id']:h.enrich_sentence(x,cls.pred[x['id']],cls.src,cls.man) for x in cls.sources}

    def test_d08_resolves_facility_as_contextual_candidate(self):
        ref=self.rows['D08']['context_references'][0]
        self.assertEqual(ref['status'],'RESOLVED_CONTEXTUAL_CANDIDATE')
        self.assertEqual(ref['antecedent_sentence_id'],'D07')
        self.assertEqual(ref['antecedent_evidence']['trace_status'],'EXACT_SOURCE_SPAN')

    def test_d17_event_reference_is_not_asserted_as_definite(self):
        ref=self.rows['D17']['context_references'][0]
        self.assertEqual(ref['status'],'CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW')

    def test_d01_pronoun_remains_unresolved(self):
        self.assertEqual(self.rows['D01']['context_references'][0]['status'],'UNRESOLVED_MISSING_PRIOR_CONTEXT')

    def test_d18_relative_attachment_remains_unresolved(self):
        self.assertEqual(self.rows['D18']['context_references'][0]['status'],'UNRESOLVED_ATTACHMENT')

    def test_d01_destination_isolated_from_where_clause(self):
        item=self.rows['D01']['refinements'][0]
        self.assertEqual(item['fields']['transport_destination'],'Evonik’s Marl Chemical Park')
        self.assertEqual(item['fields']['availability_statement'],'hydrogen is available for industrial production processes')

    def test_d09_actor_is_separated_from_purpose(self):
        item=self.rows['D09']['refinements'][0]
        self.assertEqual(item['fields']['actors'],'OGE and Nowega')
        self.assertEqual(item['fields']['purpose'],'connect additional industrial customers')

    def test_d16_pipeline_destination_differs_from_customer_location(self):
        item=self.rows['D16']['refinements'][0]
        self.assertEqual(item['fields']['pipeline_destination'],'Hamborn')
        self.assertEqual(item['fields']['connection_purpose'],'connect the steelworks in Duisburg')

    def test_d21_preserves_lower_bound_and_component_sum(self):
        item=next(x for x in self.rows['D21']['refinements'] if x['type']=='ROUTE_COMPONENT_RELATION')
        self.assertEqual(item['fields']['component_sum_km'],54)
        self.assertEqual(item['fields']['reported_total_operator'],'GT')
        self.assertIn('not asserted',item['fields']['arithmetic_status'])

    def test_d22_preserves_upper_bound(self):
        item=next(x for x in self.rows['D22']['refinements'] if x['type']=='QUALIFIER_PRESERVATION')
        self.assertEqual(item['fields']['annual_transport_quantity']['operator'],'LTE')

    def test_unsupported_status_is_preserved(self):
        row=self.rows['D02']
        self.assertEqual(row['phase03e_status'],'UNSUPPORTED')
        self.assertTrue(any(x['code']=='EXTRACTOR_ABSTENTION_PRESERVED' for x in row['review_flags']))

    def test_original_prediction_is_preserved_byte_semantically(self):
        self.assertEqual(self.rows['D01']['original_prediction_preserved'],self.pred['D01'])

    def test_all_new_spans_are_exact(self):
        for row in self.rows.values():
            for refinement in row['refinements']:
                for ev in refinement['evidence']:
                    self.assertEqual(ev['trace_status'],'EXACT_SOURCE_SPAN',msg=(row['id'],ev))
                    self.assertEqual(row['source_sentence'][ev['start']:ev['end']],ev['text'])

if __name__=='__main__': unittest.main(verbosity=2)
