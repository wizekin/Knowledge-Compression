"""Conservative migration from Phase 0 / 0.2 legacy capsule JSON."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from canonical_capsule import canonical_bytes, validate_capsule

def typed(value, entity_ids):
    if isinstance(value,str) and value in entity_ids:
        return {"type":"reference","target_namespace":"ENTITY","target_id":value}
    if isinstance(value,str): return {"type":"string","value":value}
    if isinstance(value,bool): return {"type":"boolean","value":value}
    if isinstance(value,int): return {"type":"integer","value":value}
    if value is None: return {"type":"null"}
    if isinstance(value,list): return {"type":"array","items":[typed(v,entity_ids) for v in value]}
    if isinstance(value,dict):
        return {"type":"object","entries":[{"key":k,"value":typed(value[k],entity_ids)} for k in sorted(value)]}
    raise TypeError(f"unsupported legacy value: {type(value).__name__}")

def migrate(old):
    entity_ids={x["id"] for x in old["concepts"]}
    pred={x["id"]:x for x in old["predicates"]}
    records={
      "sources":[dict(x,record_type="SOURCE") for x in old["sources"]],
      "entities":[dict(x,record_type="ENTITY") for x in old["concepts"]],
      "predicates":[dict(x,record_type="PREDICATE") for x in old["predicates"]],
      "claims":[],
      "evidence":[dict(x,record_type="EVIDENCE",excerpt_ref=x["excerpt_id"]) for x in old["evidence"]],
      "excerpts":[dict(x,record_type="EXCERPT") for x in old["evidence_excerpts"]],
      "contexts":[dict(x,record_type="CONTEXT",source_refs=list(x["source_ids"]),claim_refs=list(x["claim_ids"])) for x in old["contexts"]],
    }
    for claim in old["claims"]:
        roles=pred[claim["predicate"]]["ordered_roles"]
        arguments=[{"role":role,"ordinal":i,"value":typed(claim["arguments"][role],entity_ids)}
                   for i,role in enumerate(roles)]
        qualifiers=[{"key":k,"state":"present","value":typed(v,entity_ids),"origin":"legacy_untyped"}
                    for k,v in sorted(claim.get("qualifiers",{}).items())]
        records["claims"].append({
          "id":claim["id"],"record_type":"CLAIM","predicate_ref":claim["predicate"],
          "context_ref":claim["context_id"],"arguments":arguments,"qualifiers":qualifiers,
          "polarity":{"state":"unknown"},"modality":{"state":"unknown"},"uncertainty":{"state":"unknown"},
          "evidence_refs":list(claim["evidence_ids"]),"human_gloss":claim["human_gloss"]})
    migrated={
      "format":"KC-CANONICAL-CAPSULE","schema_version":"0.3S.1",
      "metadata":{k:v for k,v in old.items() if k not in {"sources","concepts","predicates","claims","evidence","evidence_excerpts","contexts"}},
      "records":records,
      "migration":{
       "source_format":old.get("format"),"source_capsule_id":old.get("capsule_id"),
       "policy":"Conservative structural migration. Legacy strings that resolve to concept IDs become typed ENTITY references; other JSON values are preserved as typed JSON literals. Legacy qualifiers are retained with origin=legacy_untyped. No polarity, modality, uncertainty, quantity, unit, date, or scope meaning is inferred.",
       "preserved_legacy_top_level_fields":[k for k in old if k not in {"sources","concepts","predicates","claims","evidence","evidence_excerpts","contexts"}],\n       "unresolved_semantic_inference":[
        "Legacy qualifier keys and values are preserved without semantic reinterpretation.",
        "Concept labels such as '100 MW' and 'approximately 120 km' remain ENTITY labels unless a source fixture explicitly supplies a typed quantity.",
        "Polarity, modality, and uncertainty are marked unknown where the legacy format did not encode those dimensions."
       ]}}
    validate_capsule(migrated)
    return migrated

def main():
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    old=json.loads(a.input.read_text(encoding="utf-8"))
    result=migrate(old)
    a.output.write_bytes(canonical_bytes(result)+b"\n")
    print(json.dumps({"status":"PASS","output":str(a.output),"counts":validate_capsule(result)["counts"]},sort_keys=True))
if __name__=="__main__": main()
