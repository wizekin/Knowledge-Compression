from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from pattern_discovery import benchmark, canonical_bytes, discover_patterns, make_pattern_records, encode_claims

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
OUT=ROOT/"output"
sys.path.insert(0,str(REPO/"Phase_1"))
from knowledge_capsule import validate_capsule
OUT.mkdir(exist_ok=True)

inputs=[
 ("literal_surface_rules",REPO/"Phase_3/output/capsule.json",{"CLM-00001","CLM-00002","CLM-00003"}),
 ("structured_json",REPO/"Phase_3/output/structured/capsule.json",{"CLM-JSON-00001"}),
]
tracks={}; input_hashes={}
for name,path,train_ids in inputs:
 raw=path.read_bytes(); capsule=json.loads(raw); claims=capsule["records"]["claims"]
 if not train_ids.issubset({c["id"] for c in claims}): raise SystemExit(f"TRAINING_ID_NOT_FOUND:{name}")
 result=benchmark(claims,train_ids); tracks[name]=result
 train=[c for c in claims if c["id"] in train_ids]
 held=[c for c in claims if c["id"] not in train_ids]
 model=discover_patterns(train)
 reuse=sum(r["kind"]=="pattern" for r in encode_claims(held,model)["records"])
 capsule["records"]["patterns"]=make_pattern_records(model,train,reuse,True)
 valid=validate_capsule(capsule)
 registry=OUT/"pattern_registry"; registry.mkdir(exist_ok=True)
 (registry/f"{name}_capsule.json").write_bytes(canonical_bytes(capsule)+b"\n")
 tracks[name]["canonical_pattern_registry"]={"pattern_records":len(capsule["records"]["patterns"]),"capsule_valid":valid["valid"],"classification":"PROPOSED_PATTERNS_NOT_PROMOTED"}
 input_hashes[name]=hashlib.sha256(raw).hexdigest()

report={
 "phase":"Phase_4",
 "status":"PASS_BOUNDED_EXACT_RECONSTRUCTION" if all(x["exact_reconstruction_all"] and x["exact_reconstruction_heldout"] for x in tracks.values()) else "FAIL",
 "input_capsules":input_hashes,
 "split_policy":"PREDECLARED_CLAIM_IDS_IN_PHASE4_RUNNER; no held-out tuning",
 "tracks":tracks,
 "cross_track_interpretation":"Tracks remain separate because acquisition semantics and source scopes differ; counts are not pooled.",
 "visual_carrier_connection":"An accepted structural pattern could later receive a mathematical visual symbol while slot bindings preserve entity and provenance references. This phase tests symbolic structure only; no image/PBM encoding or visual usefulness is measured.",
 "limitations":[
  "only two small synthetic Phase 3 fixtures",
  "held-out examples are within the same fixture/source context, not independent domains",
  "structural recurrence is not semantic equivalence or generalization",
  "Phase 0.3V-K remains a negative result: 0/13 held-out reuse and a codec larger than raw/XZ/Zstandard/Re-Pair",
  "Zstandard is measured only when the optional zstandard package is installed; otherwise reported unavailable",
  "byte-pair grammar is an in-repository Re-Pair-style baseline, not the reference Re-Pair implementation",
  "codec cost includes model, payload, IDs, slots, residuals and framing; excludes shared schema and decoder runtime"
 ]}
(OUT/"phase4_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps(report,indent=2,ensure_ascii=False))
