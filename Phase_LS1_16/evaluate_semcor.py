"""Context-sensitive OEWN WSD evaluation on pinned, reannotated SemCor."""
from __future__ import annotations
import argparse, hashlib, json, math, re, sqlite3, sys
from collections import Counter, defaultdict
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from Phase_LS1.lexicon import normalize_lemma
SOURCE_COMMIT="8512d600358e22e383a777d22872b42f4487bcaf"
SOURCE_URL="https://github.com/globalwordnet/semcor"
SPLIT_SEED="KC-LS116-SEMCor-doc-split-v1"
STOP=frozenset("a an the and or but if as at by for from in into of on onto to with without is are was were be been being do does did have has had it its this that these those he she they we you i me my our your their".split())
TOKEN_RE=re.compile(r"[^\W_]+(?:['’][^\W_]+)?",re.UNICODE)
def sha256_file(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
 return h.hexdigest()
def split_document(document_id):
 n=int(hashlib.sha256((SPLIT_SEED+"|"+document_id).encode()).hexdigest()[:8],16)%100
 return "train" if n<80 else ("validation" if n<90 else "test")
def penn_to_oewn(pos):
 if not pos:return None
 return {"n":"n","v":"v","j":"a","r":"r"}.get(pos[0].casefold())


def inventory_synset_id(oewn_key):
 """Validate and retain a stable Global WordNet synset identifier.

 The numeric component is an OEWN synset ID, not a WNDB byte offset.
 A separately built, source-versioned alias table resolves it to the
 local WNDB storage key.
 """
 match=re.fullmatch(r"oewn-(\d{8}-[navrs])",str(oewn_key))
 if not match: raise ValueError(f"unsupported OEWN synset key: {oewn_key!r}")
 return f"oewn-{match.group(1)}"


def inventory_synset_ids(oewn_keys):
 """Return stable source IDs for a possibly multi-key gold annotation."""
 parts=[part.strip() for part in str(oewn_keys).split(";")]
 if not parts or any(not part for part in parts): raise ValueError(f"malformed multi-key OEWN annotation: {oewn_keys!r}")
 return tuple(sorted({inventory_synset_id(part) for part in parts}))


def words(text): return [x.casefold().replace("’","'") for x in TOKEN_RE.findall(text)]
def validate_sentence(doc_id,sentence_id,item):
 text=item.get("text"); tokens=item.get("tokens"); lemmas=item.get("lemmas"); poses=item.get("pos")
 annotations=item.get("oewn_key",[])
 if not isinstance(text,str) or not all(isinstance(x,list) for x in (tokens,lemmas,poses)): raise ValueError(f"{doc_id}/{sentence_id}: missing text/token layers")
 if not(len(tokens)==len(lemmas)==len(poses)): raise ValueError(f"{doc_id}/{sentence_id}: token/lemma/POS lengths differ")
 seen=set(); out=[]
 for pair in annotations:
  if not isinstance(pair,list) or len(pair)!=2: raise ValueError(f"{doc_id}/{sentence_id}: malformed OEWN annotation")
  index,synset=pair
  if not isinstance(index,int) or index<0 or index>=len(tokens) or index in seen: raise ValueError(f"{doc_id}/{sentence_id}: invalid/duplicate annotation index")
  seen.add(index); span=tokens[index]
  if not isinstance(span,list) or len(span)!=2: raise ValueError(f"{doc_id}/{sentence_id}: malformed token span")
  start,end=span
  if not isinstance(start,int) or not isinstance(end,int) or start<0 or end<=start or end>len(text): raise ValueError(f"{doc_id}/{sentence_id}: token span out of bounds")
  if not isinstance(synset,str) or not synset.startswith("oewn-"): raise ValueError(f"{doc_id}/{sentence_id}: invalid OEWN synset")
  pos=penn_to_oewn(poses[index]); lemma=normalize_lemma(str(lemmas[index]))
  if not lemma or pos is None: continue
  context=[normalize_lemma(str(x)) for j,x in enumerate(lemmas) if j!=index]
  context=[x for x in context if x and x not in STOP]
  out.append({"document_id":doc_id,"sentence_id":sentence_id,"genre":doc_id.split("/",1)[0],"split":split_document(doc_id),"sentence":text,"target_index":index,"target_start":start,"target_end":end,"target_surface":text[start:end],"lemma":lemma,"pos":pos,"gold_synset_id":synset,"gold_synset_aliases":list(inventory_synset_ids(synset)),"gold_inventory_synset_ids":list(inventory_synset_ids(synset)),"context_tokens":context})
 return out
def load_semcor(root):
 files=sorted(root.rglob("*.yaml"))
 if not files: raise ValueError(f"no SemCor YAML files under {root}")
 rows=[]; digest=hashlib.sha256(); hashes={}; sentence_count=0
 for path in files:
  rel=path.relative_to(root).as_posix(); raw=path.read_bytes(); hashes[rel]=hashlib.sha256(raw).hexdigest(); rel_bytes=rel.encode("utf-8"); digest.update(len(rel_bytes).to_bytes(8,"big")+rel_bytes+len(raw).to_bytes(8,"big")+raw)
  payload=yaml.safe_load(raw)
  if not isinstance(payload,dict) or not isinstance(payload.get("_meta"),dict): raise ValueError(f"{rel}: invalid Teanga YAML")
  for sid,item in payload.items():
   if sid=="_meta":continue
   if not isinstance(item,dict):raise ValueError(f"{rel}/{sid}: sentence must be a mapping")
   sentence_count+=1; rows.extend(validate_sentence(rel,str(sid),item))
 return rows,{"repository":SOURCE_URL,"commit":SOURCE_COMMIT,"license":"CC BY 4.0","attribution":"Princeton WordNet and Open English Wordnet team","yaml_file_count":len(files),"sentence_count":sentence_count,"annotated_token_count":len(rows),"dataset_tree_sha256":digest.hexdigest(),"file_sha256":hashes}
def inventory(db):
 result=defaultdict(dict)
 for r in db.execute("SELECT l.lemma,l.pos,l.synset_id,l.sense_order,s.gloss FROM lexemes l JOIN synsets s ON s.synset_id=l.synset_id ORDER BY l.lemma,l.pos,l.sense_order,l.synset_id"):
  gloss=r["gloss"] or ""
  result[(r["lemma"],r["pos"])][r["synset_id"]]={"sense_order":r["sense_order"],"gloss_tokens":[x for x in words(gloss) if x not in STOP]}
 return result
def audit_gold_alignment(rows, inventory_by_lemma_pos, database_synset_ids, alias_map):
 """Audit source-ID mapping, database presence and lemma/POS association separately."""
 global_ids=set(database_synset_ids)
 summary={"test_annotations":len(rows),"annotations_with_all_gold_aliases_mapped":0,
          "annotations_with_unmapped_gold_aliases":0,"gold_aliases_mapped":0,
          "gold_aliases_unmapped":0,"gold_id_found_anywhere_in_database":0,
          "gold_id_absent_from_database":0,
          "gold_id_not_resolved_due_to_unmapped_alias":0,
          "gold_id_found_but_not_associated_with_lemma_pos":0,
          "unmapped_alias_frequency":{},"by_pos":{},"missing_id_examples":[]}
 by_pos=defaultdict(Counter); unmapped_frequency=Counter()
 for row in rows:
  aliases=set(row.get("gold_synset_aliases",row.get("gold_inventory_synset_ids",[])))
  mapped={alias_map[x] for x in aliases if x in alias_map}
  unmapped=aliases-set(alias_map)
  complete=not unmapped and len(mapped)==len(aliases)
  global_match=complete and bool(mapped & global_ids)
  local_match=global_match and bool(mapped & set(inventory_by_lemma_pos.get((row["lemma"],row["pos"]),{})))
  pos=row["pos"]
  by_pos[pos]["annotations"]+=1
  by_pos[pos]["annotations_with_all_aliases_mapped"]+=int(complete)
  by_pos[pos]["annotations_with_unmapped_aliases"]+=int(not complete)
  by_pos[pos]["gold_aliases_mapped"]+=len(aliases & set(alias_map))
  by_pos[pos]["gold_aliases_unmapped"]+=len(unmapped)
  by_pos[pos]["global_id_match"]+=int(global_match)
  by_pos[pos]["global_id_absent"]+=int(complete and not global_match)
  by_pos[pos]["global_id_unresolved_due_to_unmapped_alias"]+=int(not complete)
  by_pos[pos]["global_but_lemma_pos_mismatch"]+=int(global_match and not local_match)
  summary["gold_aliases_mapped"]+=len(aliases & set(alias_map))
  summary["gold_aliases_unmapped"]+=len(unmapped)
  if complete: summary["annotations_with_all_gold_aliases_mapped"]+=1
  else:
   summary["annotations_with_unmapped_gold_aliases"]+=1
   summary["gold_id_not_resolved_due_to_unmapped_alias"]+=1
   unmapped_frequency.update(unmapped)
   if len(summary["missing_id_examples"])<25:
    summary["missing_id_examples"].append({"lemma":row["lemma"],"pos":pos,
      "source_gold_key":row["gold_synset_id"],"unmapped_aliases":sorted(unmapped)})
  if global_match: summary["gold_id_found_anywhere_in_database"]+=1
  elif complete: summary["gold_id_absent_from_database"]+=1
  if global_match and not local_match:
   summary["gold_id_found_but_not_associated_with_lemma_pos"]+=1
 summary["unmapped_alias_frequency"]=dict(sorted(unmapped_frequency.items()))
 summary["by_pos"]={pos:dict(counts) for pos,counts in sorted(by_pos.items())}
 return summary

def wilson(k,n):
 if not n:return None
 z=1.959963984540054;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;m=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/d
 return [round(c-m,6),round(c+m,6)]
def score(rows,inv,train_counts):
 evaluated=[]; excluded=Counter()
 for row in rows:
  key=(row["lemma"],row["pos"]); senses=inv.get(key,{})
  if not row.get("gold_alias_mapping_complete",True):excluded["gold_synset_alias_mapping_incomplete"]+=1;continue
  if not senses:excluded["lemma_pos_missing_from_oewn"]+=1;continue
  if len(senses)<2:excluded["unambiguous_in_oewn"]+=1;continue
  gold_ids=set(row["gold_inventory_synset_ids"])
  if not gold_ids.intersection(senses):excluded["gold_synset_missing_from_oewn_inventory"]+=1;continue
  counts=train_counts.get(key,Counter())
  ordered=sorted(senses,key=lambda sid:(-counts.get(sid,0),senses[sid]["sense_order"],sid))
  context=set(row["context_tokens"])
  lesk=sorted(senses,key=lambda sid:(-len(context.intersection(senses[sid]["gloss_tokens"])),-counts.get(sid,0),senses[sid]["sense_order"],sid))
  evaluated.append({**row,"candidate_count":len(senses),"mfs_prediction":ordered[0],"lesk_prediction":lesk[0],"gold_seen_in_training":any(counts.get(gold_id,0)>0 for gold_id in gold_ids)})
 def metric(field):
  n=len(evaluated);k=sum(x[field] in x["gold_inventory_synset_ids"] for x in evaluated)
  return {"instances":n,"correct":k,"accuracy":k/n if n else None,"wilson_95":wilson(k,n),"coverage":n/len(rows) if rows else 0.0}
 return {"input_instances":len(rows),"evaluated_ambiguous_instances":len(evaluated),"multi_gold_instances":sum(len(x["gold_inventory_synset_ids"])>1 for x in evaluated),"excluded":dict(sorted(excluded.items())),"gold_sense_seen_in_training":sum(x["gold_seen_in_training"] for x in evaluated),"gold_sense_unseen_in_training":sum(not x["gold_seen_in_training"] for x in evaluated),"mfs":metric("mfs_prediction"),"gloss_lesk":metric("lesk_prediction")},evaluated
def mcnemar(rows):
 a=sum(x["mfs_prediction"] in set(x.get("gold_inventory_synset_ids",[x["gold_synset_id"]])) and x["lesk_prediction"] not in set(x.get("gold_inventory_synset_ids",[x["gold_synset_id"]])) for x in rows)
 b=sum(x["mfs_prediction"] not in set(x.get("gold_inventory_synset_ids",[x["gold_synset_id"]])) and x["lesk_prediction"] in set(x.get("gold_inventory_synset_ids",[x["gold_synset_id"]])) for x in rows)
 n=a+b
 denominator=1 if not n else 1<<n
 numerator=1 if not n else min(denominator,2*sum(math.comb(n,k) for k in range(min(a,b)+1)))
 divisor=math.gcd(numerator,denominator)
 numerator//=divisor; denominator//=divisor
 log10_p=0.0 if not n else math.log10(numerator)-math.log10(denominator)
 p_value=10.0**log10_p if log10_p>=-323.0 else None
 return {"mfs_only_correct":a,"lesk_only_correct":b,
         "exact_two_sided_p":p_value,
         "exact_two_sided_p_fraction":f"{numerator}/{denominator}",
         "log10_exact_two_sided_p":log10_p,
         "float_p_value_underflow":p_value is None}
def evaluate(database,semcor_root,output_dir):
 rows,source=load_semcor(semcor_root);output_dir.mkdir(parents=True,exist_ok=True)
 with sqlite3.connect(str(database)) as db:
  db.row_factory=sqlite3.Row
  metadata={r["key"]:r["value"] for r in db.execute("SELECT key,value FROM metadata")}
  if not metadata.get("resource","").startswith("Open English WordNet 2026"):raise ValueError("requires pinned Open English WordNet 2026 database")
  inv=inventory(db)
  database_synset_ids={r[0] for r in db.execute("SELECT synset_id FROM synsets")}
  alias_map={r["alias_id"]:r["synset_id"] for r in db.execute("SELECT alias_id,synset_id FROM synset_aliases")}
  if not alias_map:raise ValueError("OEWN database has no stable synset-ID alias map; refusing WNDB-offset comparison")
  for row in rows:
   source_aliases=row["gold_synset_aliases"]
   mapped=[alias_map[x] for x in source_aliases if x in alias_map]
   row["gold_inventory_synset_ids"]=sorted(set(mapped))
   row["gold_alias_mapping_complete"]=len(mapped)==len(source_aliases)
  alignment_audit=audit_gold_alignment([r for r in rows if r["split"]=="test"],inv,database_synset_ids,alias_map)
  counts=defaultdict(Counter)
  for r in rows:
   if r["split"]=="train" and r["gold_alias_mapping_complete"]:
    key=(r["lemma"],r["pos"]); available=[sid for sid in r["gold_inventory_synset_ids"] if sid in inv.get(key,{})]
    if available:
     weight=1.0/len(available)
     for sid in available:counts[key][sid]+=weight
  train=[r for r in rows if r["split"]=="train"];dev=[r for r in rows if r["split"]=="validation"];test=[r for r in rows if r["split"]=="test"]
  test_report,scored=score(test,inv,counts)
  by_pos={p:score([r for r in test if r["pos"]==p],inv,counts)[0] for p in sorted({r["pos"] for r in test})}
  by_genre={g:score([r for r in test if r["genre"]==g],inv,counts)[0] for g in sorted({r["genre"] for r in test})}
  report={"format":"KC-LS116-CONTEXTUAL-WSD","version":"1.0.0","status":"completed" if test_report["evaluated_ambiguous_instances"]>0 else "invalid_zero_evaluation","source":source,
   "split":{"method":"SHA-256 document-level split; all sentences from a Brown document stay together","seed":SPLIT_SEED,"counts":{"train_annotations":len(train),"validation_annotations":len(dev),"test_annotations":len(test),"validation_role":"reserved holdout; not used for tuning or model selection in this fixed-baseline evaluation"},"documents_by_split":{s:len({r["document_id"] for r in rows if r["split"]==s}) for s in ("train","validation","test")}},
   "test":test_report,"gold_alignment_audit":alignment_audit,"by_pos":by_pos,"by_genre":by_genre,"paired_comparison":mcnemar(scored),
   "oewn":{"resource":metadata.get("resource"),"database_sha256":sha256_file(database),"inventory_lemma_pos_count":len(inv),
           "stable_synset_alias_count":len(alias_map),"synset_id_map_source":metadata.get("synset_id_map_source"),
           "synset_id_map_sha256":metadata.get("synset_id_map_sha256")},
   "methods":{"mfs":"Most-frequent training synset for lemma/POS; ties use OEWN sense_order then synset ID.","gloss_lesk":"Maximum overlap between context lemmas excluding target and OEWN gloss; ties use training frequency, sense_order, then synset ID."},
   "interpretation_limits":["SemCor labels are inherited upstream; this project creates or adjudicates no labels.","One source family only: secondary external-reference evaluation, not the multi-source machine-labelled primary benchmark.","The deterministic document split is new for this phase, not an official SemCor split.","Only ambiguous lemma/POS items with an OEWN inventory and an in-inventory gold sense enter accuracy.","Lesk is a deterministic overlap baseline, not a learned contextual model.","Results do not establish broad semantic understanding or performance outside Brown Corpus domains."]}
 (output_dir/"ls116_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--database",type=Path,required=True);p.add_argument("--semcor-root",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
 r=evaluate(a.database,a.semcor_root,a.output_dir)
 print(json.dumps({"status":r["status"],"source":{k:r["source"][k] for k in ("yaml_file_count","sentence_count","annotated_token_count","dataset_tree_sha256")},"split":r["split"],"test":r["test"],"gold_alignment_audit":r["gold_alignment_audit"]},indent=2))
 if r["status"]!="completed": raise SystemExit("LS-1.16 invalid: no ambiguous test instances matched the OEWN inventory")
if __name__=="__main__":main()
