import copy, unittest
from Phase_0_3V_K.knowledge_patterns import build_model,encode_claims,decode_claims,claim_signature,repair_encode,repair_decode,encode_cost

def capsule(claims):
 return {"records":{"claims":claims,"predicates":[{"id":"P1","label":"RELATES","ordered_roles":["a","b"]}]}}
def claim(cid,a="E1",b="E2",polarity=None):
 return {"id":cid,"record_type":"CLAIM","predicate_ref":"P1","context_ref":"CTX","arguments":[
 {"role":"a","ordinal":0,"value":{"type":"reference","target_namespace":"ENTITY","target_id":a}},
 {"role":"b","ordinal":1,"value":{"type":"reference","target_namespace":"ENTITY","target_id":b}}],
 "qualifiers":[],"polarity":polarity or {"state":"unknown"},"modality":{"state":"unknown"},
 "uncertainty":{"state":"unknown"},"evidence_refs":["EV1"],"human_gloss":"example"}

class PatternTests(unittest.TestCase):
 def test_repeated_shape_exact(self):
  train=capsule([claim("C1"),claim("C2","E3","E4")]);model=build_model(train)
  self.assertEqual(len(model),1)
  held=[claim("C3","E9","E8")]
  enc=encode_claims(held,{"P1":train["records"]["predicates"][0]},model)
  self.assertEqual(decode_claims(enc),held)
 def test_singleton_not_promoted(self): self.assertEqual(build_model(capsule([claim("C1")])),[])
 def test_role_order_matters(self):
  a=claim("C1");b=copy.deepcopy(a);b["arguments"].reverse()
  self.assertNotEqual(claim_signature(a,"RELATES",["a","b"]),claim_signature(b,"RELATES",["a","b"]))
 def test_polarity_matters(self):
  a=claim("C1");b=claim("C2",polarity={"state":"present","value":{"type":"polarity","value":"negative"}})
  self.assertNotEqual(claim_signature(a,"RELATES",["a","b"]),claim_signature(b,"RELATES",["a","b"]))
 def test_units_matter(self):
  a=claim("C1");b=claim("C2")
  a["arguments"][0]["value"]={"type":"quantity","amount":{"type":"integer","value":3},"unit":"MW"}
  b["arguments"][0]["value"]={"type":"quantity","amount":{"type":"integer","value":3},"unit":"GW"}
  self.assertNotEqual(claim_signature(a,"RELATES",["a","b"]),claim_signature(b,"RELATES",["a","b"]))
 def test_raw_fallback_exact(self):
  t=capsule([claim("C1"),claim("C2")]);novel=claim("C3")
  novel["arguments"].append({"role":"extra","ordinal":2,"value":{"type":"string","value":"x"}})
  enc=encode_claims([novel],{"P1":t["records"]["predicates"][0]},build_model(t))
  self.assertEqual(enc["records"][0]["mode"],"raw");self.assertEqual(decode_claims(enc),[novel])
 def test_mutated_slot_count_rejected(self):
  t=capsule([claim("C1"),claim("C2")]);enc=encode_claims([claim("C3")],{"P1":t["records"]["predicates"][0]},build_model(t))
  enc["records"][0]["slots"].pop()
  with self.assertRaises(ValueError): decode_claims(enc)
 def test_unknown_pattern_rejected(self):
  enc={"format":"KC-KNOWLEDGE-PATTERN-CODEC","version":"0.3V-K.1","patterns":[],"records":[{"mode":"pattern","pattern_id":99,"slots":[]}]}
  with self.assertRaises(ValueError): decode_claims(enc)
 def test_repair_round_trip(self):
  raw=b'{"a":[1,2,1,2],"b":"repeat","c":"repeat"}';self.assertEqual(repair_decode(repair_encode(raw)),raw)
 def test_full_cost_includes_model_and_framing(self):
  t=capsule([claim("C1"),claim("C2")]);e=encode_claims([claim("C3")],{"P1":t["records"]["predicates"][0]},build_model(t));c=encode_cost(e)
  self.assertGreater(c["total_bytes"],c["payload_bytes"]);self.assertGreater(c["total_bytes"],c["model_bytes"]);self.assertEqual(c["total_bytes"],c["model_bytes"]+c["payload_bytes"]+c["framing_bytes"]+c["container_overhead_bytes"])

if __name__=="__main__": unittest.main()
