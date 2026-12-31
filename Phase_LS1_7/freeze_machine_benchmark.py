"""Fail-closed LS-1.7 freeze gate."""
from __future__ import annotations
import argparse,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path

def freeze(benchmark,manifest,registry,output):
    rows=[json.loads(x) for x in Path(benchmark).read_text(encoding="utf-8").splitlines() if x.strip()]
    m=json.loads(Path(manifest).read_text(encoding="utf-8")); reg=json.loads(Path(registry).read_text(encoding="utf-8"))
    raw=Path(benchmark).read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    if m.get("status")!="candidate_not_frozen" or m.get("benchmark_sha256")!=digest: raise ValueError("Candidate status/hash mismatch")
    provenance=m.get("source_provenance",{})
    provenance_sources=provenance.get("sources",{})
    if set(provenance_sources)!={"Wikidata-Lexemes","Simple-Wiktionary-Wiktextract"}:
        raise ValueError("Raw source archive hashes for both sources are required")
    if not m.get("source_provenance_sha256"):
        raise ValueError("Source provenance file hash is missing")
    if provenance.get("normalized_sha256") is None:
        raise ValueError("Normalized source hash is missing")
    expected_provenance_hash=hashlib.sha256((json.dumps(provenance,indent=2,sort_keys=True)+"\n").encode("utf-8")).hexdigest()
    if m["source_provenance_sha256"] != expected_provenance_hash:
        raise ValueError("Source provenance content hash mismatch")
    for source_name,record in provenance_sources.items():
        if len(record.get("sha256","")) != 64 or record.get("bytes",0) <= 0:
            raise ValueError(f"Missing/invalid raw archive hash or byte count for {source_name}")
    sources={r["source"] for r in rows}
    if len(sources)<2 or not sources.issubset(reg["sources"]): raise ValueError("Two registered sources required")
    if any(not reg["sources"][s].get("machine_labelled") or not reg["sources"][s].get("license") for s in sources):
        raise ValueError("All sources must be licensed and machine-labelled")
    splits=defaultdict(set)
    for r in rows:
        splits[r["lemma"]].add(r["split"])
        if r.get("label_method") not in ("same_sense_id","different_sense_ids"): raise ValueError("Non-sense-derived label")
        if len(r.get("sense_evidence_ids",[]))!=2 or len(r.get("sense_ids",[]))!=2: raise ValueError("Missing source evidence")
        same=r["sense_ids"][0]==r["sense_ids"][1]
        if bool(r["label"])!=same: raise ValueError("Label contradicts explicit sense IDs")
        if r["split"] not in ("train","validation","test"): raise ValueError("Invalid split")
    if any(len(v)>1 for v in splits.values()): raise ValueError("Lemma leakage across splits")
    counts=Counter(r["split"] for r in rows)
    if any(not counts[s] for s in ("train","validation","test")): raise ValueError("Empty required split")
    if set(sources)!={"Wikidata-Lexemes","Simple-Wiktionary-Wiktextract"}: raise ValueError("Both independent source families must contribute")
    frozen={"format":"KC-LS17-FROZEN","version":"1.0.0","status":"frozen",
      "benchmark_sha256":digest,"benchmark_bytes":len(raw),"instances":len(rows),
      "source_registry_sha256":hashlib.sha256(Path(registry).read_bytes()).hexdigest(),
      "sources":{s:reg["sources"][s] for s in sorted(sources)},
      "split_counts":dict(counts),"source_counts":dict(Counter(r["source"] for r in rows)),
      "label_counts":dict(Counter(str(r["label"]).lower() for r in rows)),
      "split_policy":m["split_policy"],"duplicate_audit":m["duplicate_audit"],
      "source_provenance":provenance,"source_provenance_sha256":m["source_provenance_sha256"],
      "limitations":["Source-family distinction does not prove independence of underlying evidence.",
        "Exact and high-overlap cross-source sentence text is audited and removed; distinct source families still do not prove independent underlying evidence.",
        "Machine-derived labels reflect source sense inventories and example assignments, not independent human semantic judgments."]}
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    Path(output).write_text(json.dumps(frozen,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return frozen
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("benchmark","manifest","registry","output"): p.add_argument("--"+arg,required=True)
    a=p.parse_args(); print(json.dumps(freeze(a.benchmark,a.manifest,a.registry,a.output),indent=2))
if __name__=="__main__": main()
