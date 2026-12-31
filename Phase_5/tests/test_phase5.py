import hashlib,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(REPO/"Phase_1"))
from visual_language import COLLECTIONS,CODES,encode_capsule,glyph
from independent_decoder import VisualDecodeError,decode_pbm
from knowledge_capsule import canonical_bytes
INPUTS=[REPO/"Phase_4/output/pattern_registry/literal_surface_rules_capsule.json",REPO/"Phase_4/output/pattern_registry/structured_json_capsule.json"]
class Phase5Tests(unittest.TestCase):
 def setUp(self): self.capsules=[json.loads(p.read_bytes()) for p in INPUTS]
 def reseal(self, encoded):
  header_end=encoded.index(b"\n",3)+1
  body=encoded[header_end:-32]
  raster=body+hashlib.sha256(body).digest()
  return b"P4\n8 "+str(len(raster)).encode()+b"\n"+raster
 def test_all_nine_glyphs_are_unique(self): self.assertEqual(len({glyph(i) for i in range(1,10)}),9)
 def test_codebook_covers_nine_collections(self): self.assertEqual((len(COLLECTIONS),len(CODES)),(9,9))
 def test_both_capsules_roundtrip_exactly(self):
  for c in self.capsules: self.assertEqual(canonical_bytes(decode_pbm(encode_capsule(c))),canonical_bytes(c))
 def test_pbm_header_height_equals_raster_bytes(self):
  p=encode_capsule(self.capsules[0]); head,raster=p.split(b"\n",2)[1:]
  self.assertEqual(int(head.split()[1]),len(raster)); self.assertEqual(head.split()[0],b"8")
 def test_no_sidecar_required(self):
  p=encode_capsule(self.capsules[0]); self.assertEqual(canonical_bytes(decode_pbm(p)),canonical_bytes(self.capsules[0]))
 def test_truncated_raster_rejected(self):
  with self.assertRaisesRegex(VisualDecodeError,"PBM_RASTER_LENGTH_MISMATCH"): decode_pbm(encode_capsule(self.capsules[0])[:-1])
 def test_invalid_header_rejected(self):
  with self.assertRaisesRegex(VisualDecodeError,"INVALID_PBM_HEADER"): decode_pbm(b"P4\n7 2\nxx")
 def test_unknown_glyph_rejected(self):
  p=bytearray(encode_capsule(self.capsules[0])); pos=p.index(b"KCVL5\x00\x00\x01")+8
  glen=int.from_bytes(p[pos:pos+4],"big"); pos+=4+glen
  elen=int.from_bytes(p[pos:pos+4],"big"); pos+=4+elen+4
  p[pos:pos+8]=b"\x00"*8
  with self.assertRaisesRegex(VisualDecodeError,"UNKNOWN_OR_CORRUPT_GLYPH"): decode_pbm(self.reseal(bytes(p)))
 def test_noncanonical_symbol_table_rejected(self):
  import re
  p=bytearray(encode_capsule(self.capsules[0])); m=re.match(rb"P4\n8 ([0-9]+)\n",p)
  raster=bytearray(p[m.end():]); pos=8
  glen=int.from_bytes(raster[pos:pos+4],"big"); pos+=4
  g=json.loads(raster[pos:pos+glen]); g["symbols"][0]["code"]=2
  changed=json.dumps(g,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
  self.assertEqual(len(changed),glen); raster[pos:pos+glen]=changed
  with self.assertRaisesRegex(VisualDecodeError,"NONCANONICAL_SYMBOL_TABLE"): decode_pbm(self.reseal(bytes(p[:m.end()]+raster)))
 def test_legacy_v1_pbm_remains_decodable(self):
  import json
  encoded=encode_capsule(self.capsules[0])
  header_end=encoded.index(b"\n",3)+1
  raster=encoded[header_end:-32]
  pos=8
  glen=int.from_bytes(raster[pos:pos+4],"big"); pos+=4
  grammar=json.loads(raster[pos:pos+glen]); pos+=glen
  grammar["version"]="1.0.0"
  grammar["envelope_layout"]="magic; grammar length+JSON; envelope length+JSON; record count; records"
  grammar_bytes=json.dumps(grammar,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
  legacy=b"KCVL5\x00\x00\x01"+len(grammar_bytes).to_bytes(4,"big")+grammar_bytes+raster[pos:]
  old=b"P4\\n8 "+str(len(legacy)).encode()+b"\n"+legacy
  self.assertEqual(canonical_bytes(decode_pbm(old)),canonical_bytes(self.capsules[0]))
 def test_single_bit_payload_corruption_is_detected(self):
  p=bytearray(encode_capsule(self.capsules[0])); p[-33]^=1
  with self.assertRaisesRegex(VisualDecodeError,"STREAM_INTEGRITY_MISMATCH"): decode_pbm(bytes(p))
 def test_noncanonical_grammar_json_rejected(self):
  import json
  import re
  encoded=encode_capsule(self.capsules[0]); header_end=encoded.index(b"\n",3)+1
  raster=bytearray(encoded[header_end:-32]); pos=8
  glen=int.from_bytes(raster[pos:pos+4],"big"); pos+=4
  grammar=json.loads(raster[pos:pos+glen])
  changed=json.dumps(grammar,ensure_ascii=False,sort_keys=False,indent=1).encode()
  out=bytes(raster[:pos-4])+len(changed).to_bytes(4,"big")+changed+bytes(raster[pos+glen:])
  frame=b"P4\n8 "+str(len(out)+32).encode()+b"\n"+out+hashlib.sha256(out).digest()
  with self.assertRaisesRegex(VisualDecodeError,"NONCANONICAL_JSON"): decode_pbm(frame)
 def test_noncanonical_envelope_json_rejected(self):
  import json
  encoded=encode_capsule(self.capsules[0]); header_end=encoded.index(b"\n",3)+1
  raster=bytearray(encoded[header_end:-32]); pos=8
  glen=int.from_bytes(raster[pos:pos+4],"big"); pos+=4+glen
  elen=int.from_bytes(raster[pos:pos+4],"big"); pos+=4
  envelope=json.loads(raster[pos:pos+elen])
  changed=json.dumps(envelope,ensure_ascii=False,sort_keys=False,indent=1).encode()
  out=bytes(raster[:pos-4])+len(changed).to_bytes(4,"big")+changed+bytes(raster[pos+elen:])
  frame=b"P4\n8 "+str(len(out)+32).encode()+b"\n"+out+hashlib.sha256(out).digest()
  with self.assertRaisesRegex(VisualDecodeError,"NONCANONICAL_JSON"): decode_pbm(frame)
 def test_patterns_remain_proposed(self):
  for c in self.capsules: self.assertTrue(all(x["status"]=="proposed" for x in c["records"]["patterns"]))
 def test_no_visual_bindings_fabricated(self):
  for c in self.capsules: self.assertEqual(c["records"]["visual_bindings"],[])
if __name__=="__main__": unittest.main()
