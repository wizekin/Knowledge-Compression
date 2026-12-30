import unittest
from Phase_7.phase7_codec import artifact, CODECS, field_delta
from Phase_7.independent_decoder import decode
class Phase7Tests(unittest.TestCase):
    def test_all_codecs_round_trip_boundaries(self):
        values=[0,1,2,3,7,127,128,255,16384,2**40]
        for name in CODECS:
            with self.subTest(codec=name): self.assertEqual(decode(artifact(values,name)),values)
    def test_empty(self):
        for name in CODECS: self.assertEqual(decode(artifact([],name)),[])
    def test_field_delta_is_reversible(self):
        rows=[(5,36,9),(8,30,3),(2,38,10)]
        encoded=field_delta(rows)
        # signed zigzag inverse after independent unsigned decode
        signed=[(v//2 if v%2==0 else -(v//2)-1) for v in encoded]
        cols=[signed[i*3:(i+1)*3] for i in range(3)]
        restored=[] 
        for col in cols:
            prev=0; vals=[]
            for d in col: prev+=d; vals.append(prev)
            restored.append(vals)
        self.assertEqual(list(zip(*restored)),rows)
    def test_mutations_fail_closed(self):
        good=bytearray(artifact([1,2,3],"gamma"))
        for bad in (bytes(good[:3]),bytes(good[:-1]),bytes(good[:4]+b"\xff"+good[5:])):
            with self.assertRaises(ValueError): decode(bad)
    def test_negative_and_non_integer_rejected(self):
        from Phase_7.phase7_codec import encode_values
        for vals in ([-1],[1.5],[True]):
            with self.assertRaises(ValueError): encode_values(vals,"gamma")
if __name__=="__main__": unittest.main()
