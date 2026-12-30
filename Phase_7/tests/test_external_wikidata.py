import unittest
from Phase_7.external_wikidata_experiment import encode_external,decode_external,split_triples,measure
class ExternalWikidataCodecTests(unittest.TestCase):
    def test_heldout_wrapper_round_trip_all_codecs(self):
        rows=[("Q10","P36","Q20"),("Q100","P30","Q2"),("Q3","P37","Q300")]
        from Phase_7.external_wikidata_experiment import CODEC_NAMES
        for codec in CODEC_NAMES:
            with self.subTest(codec=codec): self.assertEqual(decode_external(encode_external(rows,codec)),rows)
    def test_metadata_is_counted_and_corruption_rejected(self):
        blob=bytearray(encode_external([("Q1","P2","Q3")],"gamma"))
        self.assertEqual(decode_external(bytes(blob)),[("Q1","P2","Q3")])
        blob[0]=0
        with self.assertRaises(ValueError): decode_external(bytes(blob))
    def test_deterministic_nonempty_split(self):
        rows=[(f"Q{i}", "P36", f"Q{i+1}") for i in range(1,100)]
        a,b=split_triples(rows); c,d=split_triples(rows)
        self.assertEqual((a,b),(c,d))
        self.assertEqual(set(a).intersection(b),set())
        self.assertEqual(set(a).union(b),set(rows))
    def test_cost_report_has_complete_artifact_sizes(self):
        result=measure([("Q1","P36","Q2"),("Q2","P30","Q3")])
        self.assertEqual(len(result["codecs"]),4)
        self.assertTrue(all(x["exact_round_trip"] for x in result["codecs"]))
if __name__=="__main__": unittest.main()
