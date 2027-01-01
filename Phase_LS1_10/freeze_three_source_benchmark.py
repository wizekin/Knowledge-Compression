"""Freeze only when all three sources meet predeclared held-out gates."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
def freeze(manifest_path,output_path):
 m=json.loads(Path(manifest_path).read_text(encoding="utf-8")); reasons=list(m.get("qualification",{}).get("reasons",[]))
 if m.get("status")!="candidate_not_frozen": reasons.append("candidate manifest status is not candidate_not_frozen")
 if not m.get("benchmark_sha256") or not m.get("source_provenance",{}).get("normalized_sha256"): reasons.append("benchmark or normalized source hash missing")
 result={"format":"KC-LS110-FREEZE-GATE","status":"frozen" if not reasons else "not_frozen","qualified":not reasons,
  "benchmark_sha256":m.get("benchmark_sha256"),"source_registry_sha256":m.get("source_registry_sha256"),
  "source_provenance":m.get("source_provenance"),"source_report":m.get("source_report"),
  "split_policy":m.get("split_policy"),"label_policy":m.get("label_policy"),
  "duplicate_and_template_audit":m.get("duplicate_and_template_audit"),
  "qualification":m.get("qualification"),"reasons":sorted(set(reasons)),"limitations":m.get("limitations",[])}
 if not reasons: result["frozen_manifest_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 Path(output_path).parent.mkdir(parents=True,exist_ok=True)
 Path(output_path).write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return result
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--manifest",required=True);p.add_argument("--output",required=True)
 a=p.parse_args();print(json.dumps(freeze(a.manifest,a.output),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
