import copy, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from pattern_discovery import (PatternError,benchmark,byte_pair_grammar,byte_pair_grammar_decode,
 canonical_bytes,decode_claims,discover_patterns,encode_claims,make_pattern_records)

def claim(cid,entity,evidence,predicate="P-LOC",role0="subject",polarity="positive",qualifiers=None):
 return {"id":cid,"record_type":"CLAIM","predicate_ref":predicate,
  "arguments":[{"role":role0,"ordinal":0,"value":{"type":"reference","target_namespace":"ENTITY","target_id":entity}},
   {"role":"location","ordinal":1,"value":{"type":"reference","target_namespace":"ENTITY","target_id":"E-COUNTRY"}}],
  "context_ref":"CTX-1","evidence_refs":[evidence],"qualifiers":qualifiers or [],
  "polarity":{"state":"present","value":{"type":"polarity","value":polarity}},
  "modality":{"state":"present","value":{"type":"modality","value":"asserted"}}}

class Phase4Tests(unittest.TestCase):
 def setUp(self):
  self.train=[claim("C1","E-A","V1"),claim("C2","E-B","V2")]
  self.held=claim("C3","E-C","V3")
 def test_repeated_training_skeleton_discovered(self):
  m=discover_patterns(self.train); self.assertEqual(len(m["patterns"]),1); self.assertEqual(m["patterns"][0]["training_frequency"],2)
 def test_singleton_not_promoted(self): self.assertEqual(discover_patterns(self.train[:1])["patterns"],[])
 def test_minimum_frequency_at_least_two(self):
  with self.assertRaises(PatternError): discover_patterns(self.train,1)
 def test_heldout_same_skeleton_reuses_pattern(self):
  b=encode_claims([self.held],discover_patterns(self.train)); self.assertEqual(b["records"][0]["kind"],"pattern"); self.assertEqual(decode_claims(b),[self.held])
 def test_unseen_skeleton_is_residual(self):
  x=claim("C4","E-D","V4",predicate="P-OPERATES",role0="operator")
  b=encode_claims([x],discover_patterns(self.train)); self.assertEqual(b["records"][0]["kind"],"residual"); self.assertEqual(decode_claims(b),[x])
 def test_role_order_is_invariant(self):
  x=claim("C4","E-D","V4",role0="asset")
  self.assertNotEqual(discover_patterns(self.train)["patterns"][0]["signature"],discover_patterns([x,x])["patterns"][0]["signature"])
 def test_predicate_is_invariant(self):
  x=claim("C4","E-D","V4",predicate="P-OTHER")
  self.assertNotEqual(discover_patterns(self.train)["patterns"][0]["signature"],discover_patterns([x,x])["patterns"][0]["signature"])
 def test_polarity_is_invariant(self):
  x=claim("C4","E-D","V4",polarity="negative")
  self.assertNotEqual(discover_patterns(self.train)["patterns"][0]["signature"],discover_patterns([x,x])["patterns"][0]["signature"])
 def test_qualifier_shape_is_invariant(self):
  x=claim("C4","E-D","V4",qualifiers=[{"key":"active","state":"present","value":{"type":"boolean","value":False}}])
  self.assertNotEqual(discover_patterns(self.train)["patterns"][0]["signature"],discover_patterns([x,x])["patterns"][0]["signature"])
 def test_exact_all_record_reconstruction(self):
  rows=self.train+[self.held]; b=encode_claims(rows,discover_patterns(self.train))
  self.assertEqual([canonical_bytes(x) for x in decode_claims(b)],[canonical_bytes(x) for x in rows])
 def test_residual_mutation_detectable(self):
  x=claim("C5","E-Z","V5",predicate="P-UNKNOWN"); b=encode_claims([x],discover_patterns(self.train))
  b["records"][0]["claim"]["id"]="CHANGED"
  with self.assertRaisesRegex(PatternError, "RESIDUAL_HASH_MISMATCH"):
   decode_claims(b)
 def test_unknown_pattern_id_fails(self):
  b=encode_claims([self.held],discover_patterns(self.train)); b["records"][0]["pattern_id"]="PAT-MISSING"
  with self.assertRaisesRegex(PatternError,"UNKNOWN_PATTERN_ID"): decode_claims(b)
 def test_missing_slot_fails(self):
  b=encode_claims([self.held],discover_patterns(self.train)); b["records"][0]["slots"].pop(next(iter(b["records"][0]["slots"])))
  with self.assertRaises(PatternError): decode_claims(b)
 def test_changed_slot_value_fails_hash(self):
  bundle=encode_claims([self.held],discover_patterns(self.train))
  key=next(k for k in bundle["records"][0]["slots"] if k.endswith("target_id"))
  bundle["records"][0]["slots"][key]="E-TAMPERED"
  with self.assertRaisesRegex(PatternError,"SLOT_HASH_MISMATCH"): decode_claims(bundle)
 def test_changed_model_template_fails_hash(self):
  bundle=encode_claims([self.held],discover_patterns(self.train))
  bundle["model"]["patterns"][0]["template"]["predicate_ref"]="P-TAMPERED"
  with self.assertRaisesRegex(PatternError,"MODEL_HASH_MISMATCH"): decode_claims(bundle)
 def test_version_fails_closed(self):
  b=encode_claims([self.held],discover_patterns(self.train)); b["version"]="9"
  with self.assertRaisesRegex(PatternError,"UNSUPPORTED_CODEC_VERSION"): decode_claims(b)
 def test_float_rejected(self):
  x=copy.deepcopy(self.train[0]); x["qualifiers"]=[{"x":1.25}]
  with self.assertRaisesRegex(PatternError,"FLOAT_NOT_CANONICAL"): canonical_bytes(x)
 def test_byte_pair_grammar_roundtrip(self):
  raw=b"knowledge pattern reuse "*30+bytes(range(32)); m,p=byte_pair_grammar(raw)
  self.assertEqual(byte_pair_grammar_decode(m,p),raw)
 def test_byte_pair_grammar_empty(self):
  m,p=byte_pair_grammar(b""); self.assertEqual(byte_pair_grammar_decode(m,p),b"")
 def test_train_and_heldout_are_separate(self):
  r=benchmark(self.train+[self.held],{"C1","C2"})
  self.assertEqual((r["training_count"],r["heldout_count"]),(2,1)); self.assertEqual(r["heldout_pattern_reuse_count"],1)
  self.assertTrue(r["exact_reconstruction_all"]); self.assertTrue(r["byte_pair_grammar_decode_verified"])
 def test_proposed_canonical_pattern_record_shape(self):
  rows=make_pattern_records(discover_patterns(self.train),self.train,1,True)
  self.assertEqual(rows[0]["record_type"],"PATTERN"); self.assertEqual(rows[0]["status"],"proposed")
  self.assertEqual(rows[0]["member_claim_refs"],["C1","C2"])
 def test_pattern_codec_preserves_literal_slot_marker_extension(self):
  rows=copy.deepcopy(self.train)
  rows[0]["annotation"]={"$slot":"S0000"}
  rows[1]["annotation"]={"$slot":"S0000"}
  model=discover_patterns(rows)
  bundle=encode_claims(rows,model)
  self.assertEqual([canonical_bytes(x) for x in decode_claims(bundle)],[canonical_bytes(x) for x in rows])
 def test_malformed_pattern_table_fails_with_pattern_error(self):
  bundle=encode_claims([self.held],discover_patterns(self.train))
  bundle["model"]["patterns"]=None
  bundle["model_sha256"]=__import__("hashlib").sha256(canonical_bytes(bundle["model"])).hexdigest()
  with self.assertRaisesRegex(PatternError,"INVALID_PATTERN_TABLE"): decode_claims(bundle)
 def test_noncanonical_grammar_varint_rejected(self):
  with self.assertRaisesRegex(PatternError,"NONCANONICAL_VARINT"):
   from pattern_discovery import _read_varints
   _read_varints(b"\\x81\\x00")
 def test_raw_grammar_fallback_is_not_reported_as_compression(self):
  raw=bytes(range(256))
  model,payload=byte_pair_grammar(raw)
  self.assertEqual(byte_pair_grammar_decode(model,payload),raw)
  self.assertEqual(len(payload),len(raw))
  self.assertEqual(__import__("json").loads(model)["encoding"],"raw")
 def test_model_deterministic_under_training_order(self):
  self.assertEqual(canonical_bytes(discover_patterns(self.train)),canonical_bytes(discover_patterns(list(reversed(self.train)))))

if __name__=="__main__": unittest.main()
