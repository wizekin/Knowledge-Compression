"""Freeze only when all three sources meet predeclared held-out gates."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
def file_hash(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as stream:
  for block in iter(lambda:stream.read(1024*1024),b""): h.update(block)
 return h.hexdigest()
def freeze(manifest_path,benchmark_path,registry_path,output_path):
 m=json.loads(Path(manifest_path).read_text(encoding="utf-8"))
 reasons=list(m.get("qualification",{}).get("reasons",[]))
 if m.get("status")!="candidate_not_frozen": reasons.append("candidate manifest status is not candidate_not_frozen")
 if not Path(benchmark_path).is_file() or file_hash(benchmark_path)!=m.get("benchmark_sha256"):
  reasons.append("candidate benchmark file hash mismatch")
 if not Path(registry_path).is_file() or file_hash(registry_path)!=m.get("source_registry_sha256"):
  reasons.append("source registry hash mismatch")
 if not m.get("source_provenance",{}).get("normalized_sha256"): reasons.append("normalized source hash missing")
 if set(m.get("source_report",{}))!={"Wikidata-Lexemes","Simple-Wiktionary-Wiktextract","DANTE"}:
  reasons.append("all three source-level reports are required")
 result={"format":"KC-LS110-FREEZE-GATE","status":"frozen" if not reasons else "not_frozen","qualified":not reasons,
  "benchmark_sha256":m.get("benchmark_sha256"),"source_registry_sha256":m.get("source_registry_sha256"),
  "source_provenance":m.get("source_provenance"),"source_report":m.get("source_report"),
  "split_policy":m.get("split_policy"),"label_policy":m.get("label_policy"),
  "duplicate_and_template_audit":m.get("duplicate_and_template_audit"),
  "qualification":m.get("qualification"),"reasons":sorted(set(reasons)),"limitations":m.get("limitations",[])}
 if not reasons:
  result["frozen_manifest_sha256"]=hashlib.sha256(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
 Path(output_path).parent.mkdir(parents=True,exist_ok=True)
 Path(output_path).write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return result
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--manifest",required=True);p.add_argument("--benchmark",required=True)
 p.add_argument("--registry",required=True);p.add_argument("--output",required=True)
 a=p.parse_args();print(json.dumps(freeze(a.manifest,a.benchmark,a.registry,a.output),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
