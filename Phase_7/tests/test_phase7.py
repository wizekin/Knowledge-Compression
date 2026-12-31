import unittest
from Phase_7.phase7_codec import artifact, CODECS, field_delta, decode_artifact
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
        self.assertEqual(decode(artifact(encoded,"gamma",transform=1,arity=3)),[v for row in rows for v in row])
    def test_mutations_fail_closed(self):
        good=bytearray(artifact([1,2,3],"gamma"))
        for bad in (bytes(good[:3]),bytes(good[:-1]),bytes(good[:4]+b"\xff"+good[5:])):
            with self.assertRaises(ValueError): decode(bad)
    def test_negative_and_non_integer_rejected(self):
        from Phase_7.phase7_codec import encode_values
        for vals in ([-1],[1.5],[True]):
            with self.assertRaises(ValueError): encode_values(vals,"gamma")

    def test_new_strict_decoder_matches_existing_decoder_for_all_codecs(self):
        values = [0, 1, 2, 3, 7, 127, 128, 255, 16384, 2**40]
        for name in CODECS:
            with self.subTest(codec=name):
                blob = artifact(values, name)
                self.assertEqual(decode_artifact(blob), values)
                self.assertEqual(decode_artifact(blob), decode(blob))

    def test_new_strict_decoder_rejects_invalid_header_and_bit_length(self):
        blob = bytearray(artifact([1, 2, 3], "gamma"))
        cases = []
        bad_magic = bytearray(blob); bad_magic[0] ^= 1; cases.append(bad_magic)
        bad_codec = bytearray(blob); bad_codec[4] = 255; cases.append(bad_codec)
        bad_bits = bytearray(blob); bad_bits[12:16] = (999).to_bytes(4, "big"); cases.append(bad_bits)
        bad_transform = bytearray(blob); bad_transform[5] = 2; cases.append(bad_transform)
        for bad in cases:
            with self.subTest(frame=bytes(bad)):
                with self.assertRaises(ValueError):
                    decode_artifact(bytes(bad))

    def test_new_strict_decoder_rejects_nonzero_padding(self):
        blob = bytearray(artifact([0], "gamma"))
        blob[-1] |= 1
        with self.assertRaisesRegex(ValueError, "NONZERO_PADDING_BITS"):
            decode_artifact(bytes(blob))

    def test_new_strict_decoder_reverses_fieldwise_delta(self):
        rows = [(5, 36, 9), (8, 30, 3), (2, 38, 10)]
        encoded = field_delta(rows)
        blob = artifact(encoded, "delta", transform=1, arity=3)
        self.assertEqual(decode_artifact(blob), [v for row in rows for v in row])
if __name__=="__main__": unittest.main()
