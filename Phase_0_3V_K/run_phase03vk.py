from __future__ import annotations
import hashlib,json
from pathlib import Path
from knowledge_patterns import build_model,encode_claims,decode_claims,canonical_bytes,compression_baselines,encode_cost
ROOT=Path(__file__).resolve().parents[1];HERE=Path(__file__).resolve().parent
FIX=ROOT/"Phase_0_3S"/"fixtures";OUT=HERE/"output"
def load(name):
 raw=(FIX/name).read_bytes();return json.loads(raw),raw
def main():
 train,traw=load("phase0_migrated.json");held,hraw=load("phase02_migrated.json")
 known={x["id"] for x in train["records"]["claims"]}
 test=[x for x in held["records"]["claims"] if x["id"] not in known]
 if not test: raise RuntimeError("no new Phase 0.2 claims after leakage exclusion")
 model=build_model(train);preds={p["id"]:p for p in held["records"]["predicates"]}
 enc=encode_claims(test,preds,model);decoded=decode_claims(enc)
 if decoded!=test: raise AssertionError("held-out object reconstruction mismatch")
 raw=canonical_bytes(test);cost=encode_cost(enc);base=compression_baselines(raw);total=cost["total_bytes"]
 savings={"vs_raw":round((1-total/base["raw_bytes"])*100,4),"vs_xz":round((1-total/base["xz_bytes"])*100,4),"vs_repair":round((1-total/base["repair_bytes"])*100,4)}
 if base["zstandard_bytes"] is not None: savings["vs_zstandard"]=round((1-total/base["zstandard_bytes"])*100,4)
 matched=sum(r["mode"]=="pattern" for r in enc["records"]);encoded=canonical_bytes(enc)
 report={"phase":"0.3V-K","status":"PASS","classification":"STRUCTURAL_KNOWLEDGE_PATTERN_REUSE_BENCHMARK",
 "training":{"source":"Phase_0_3S/fixtures/phase0_migrated.json","sha256":hashlib.sha256(traw).hexdigest(),"claims":len(train["records"]["claims"]),"patterns":len(model),"pattern_frequencies":[p["training_frequency"] for p in model]},
 "held_out":{"source":"Phase_0_3S/fixtures/phase02_migrated.json","sha256":hashlib.sha256(hraw).hexdigest(),"split":"new claim IDs only; all IDs present in Phase 0 excluded","claims":len(test),"pattern_encoded":matched,"raw_fallback":len(test)-matched,"coverage_percent":round(100*matched/len(test),4),"exact_reconstruction":decoded==test},
 "cost":{**cost,"baselines":base,"savings_percent_positive_means_smaller":savings,"schema_and_decoder_runtime":"excluded as shared preinstalled infrastructure"},
 "integrity":{"encoded_sha256":hashlib.sha256(encoded).hexdigest(),"decoded_sha256":hashlib.sha256(canonical_bytes(decoded)).hexdigest(),"heldout_sha256":hashlib.sha256(raw).hexdigest(),"exact_hash_match":canonical_bytes(decoded)==raw},
 "scope_limits":["The capsules are cumulative; earlier Phase 0 claim IDs are excluded from held-out data.","This is one small single-topic incremental corpus, not independent-domain validation.","Patterns are structural templates, not inferred semantic equivalence classes.","Residuals preserve claim IDs, references, typed values, evidence links and glosses.","Full pattern model, payload and framing are counted; shared canonical schema and decoder runtime are excluded.","No pixels or natural images are processed; visual usefulness and image decoding remain unmeasured."]}
 OUT.mkdir(parents=True,exist_ok=True);(OUT/"phase03vk_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 (OUT/"heldout_encoded.json").write_bytes(encoded+b"\n");print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
