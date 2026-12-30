from __future__ import annotations
import hashlib,json,sys,lzma
from pathlib import Path
ROOT=Path(__file__).resolve().parent; REPO=ROOT.parent; OUT=ROOT/"output"; OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(REPO/"Phase_1"))
from visual_language import encode_capsule
from independent_decoder import decode_pbm
from knowledge_capsule import canonical_bytes,validate_capsule
inputs={"literal_surface_rules":REPO/"Phase_4/output/pattern_registry/literal_surface_rules_capsule.json","structured_json":REPO/"Phase_4/output/pattern_registry/structured_json_capsule.json"}
tracks={}
for name,path in inputs.items():
 source=path.read_bytes(); capsule=json.loads(source); validate_capsule(capsule)
 pbm=encode_capsule(capsule); decoded=decode_pbm(pbm)
 if canonical_bytes(decoded)!=canonical_bytes(capsule): raise SystemExit("EXACT_RECONSTRUCTION_FAILED:"+name)
 target=OUT/(name+".pbm"); target.write_bytes(pbm)
 raw=canonical_bytes(capsule); xz=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=9)
 try:
  import zstandard
  zstd=len(zstandard.ZstdCompressor(level=19).compress(raw)); zstatus="measured_zstandard_level_19"
 except ImportError: zstd=None; zstatus="NOT_AVAILABLE_IN_STANDARD_LIBRARY_RUNNER"
 height=int(pbm.split(b"\n",2)[1].split()[1])
 tracks[name]={"source_sha256":hashlib.sha256(source).hexdigest(),"canonical_sha256":hashlib.sha256(raw).hexdigest(),"decoded_sha256":hashlib.sha256(canonical_bytes(decoded)).hexdigest(),"exact_reconstruction":True,
  "record_counts":{k:len(v) for k,v in capsule["records"].items()},"pbm":{"path":str(target.relative_to(REPO)),"width":8,"height":height,"file_bytes":len(pbm),"sha256":hashlib.sha256(pbm).hexdigest()},
  "baselines":{"canonical_json_bytes":len(raw),"xz_preset_9_bytes":len(xz),"zstandard_level_19_bytes":zstd,"zstandard_status":zstatus},
  "pbm_minus_raw_bytes":len(pbm)-len(raw),"pbm_minus_xz_bytes":len(pbm)-len(xz),"proposed_patterns_not_promoted":all(p["status"]=="proposed" for p in capsule["records"]["patterns"]),"visual_bindings_added":len(capsule["records"]["visual_bindings"])}
report={"phase":"Phase_5","status":"PASS_EXACT_PBM_CARRIER_ROUNDTRIP","grammar":"KC-VISUAL-LANGUAGE 1.0.0; nine distinct 8x8 glyphs identify canonical record collections",
 "carrier":"PBM P4 width=8; each stream byte is one raster row; header height gives exact raster byte count; no sidecar",
 "tracks":tracks,"visual_usefulness":"NOT_MEASURED_NO_TASK_OR_ADVANTAGE_ESTABLISHED","natural_image_semantics":"NOT_IMPLEMENTED",
 "pattern_gate":"Phase 4 candidates remain proposed; Phase 5 maps canonical record types only and does not claim learned-pattern visualisation.",
 "interpretation":"Exact decode establishes a reversible PBM carrier for canonical capsule records, not visual comprehension, natural-photo semantic decoding or compression advantage.",
 "limitations":["two small synthetic Phase 4 capsules only","glyphs identify record collections, not concepts or meanings","record bodies remain canonical JSON payloads represented as raster rows","PBM cost includes in-band grammar descriptor, envelope, lengths, glyphs and header; decoder implementation is assumed shared","no natural photographs or independent-domain patterns","no visual task comparing glyph navigation with IDs or graph navigation"]}
(OUT/"phase5_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps(report,indent=2,ensure_ascii=False))
