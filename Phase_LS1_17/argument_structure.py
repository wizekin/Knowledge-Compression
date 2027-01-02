"""Deterministic shallow argument-structure hypotheses over Penn-tagged sentences."""
from __future__ import annotations
import argparse, hashlib, json, re
from collections import Counter
from pathlib import Path
from typing import Any
FORMAT="KC-LS117-ARGUMENT-STRUCTURE"; VERSION="1.1.0"
NOUN={"NN","NNS","NNP","NNPS","PRP","PRP$"}; VERB={"VB","VBD","VBG","VBN","VBP","VBZ"}
AUX={"be","am","is","are","was","were","been","being","get","gets","got","have","has","had","having","do","does","did"}
MODAL={"can","could","may","might","must","shall","should","will","would"}
NEG={"not","n't","never","no"}; COORD={"and","or","but","nor","yet"}
PREP=set("about above across after against along among around at before behind below beneath beside between beyond by despite down during for from in inside into near of off on onto over through to toward under until upon with within".split())
BREAK={",",";",":",".","?","!"}; DET={"a","an","the","this","that","these","those","each","every","some","any","no"}
def norm(x): return str(x or "").casefold().replace("’","'")
def head(ids,tags):
 x=[i for i in ids if tags[i] in NOUN]; return x[-1] if x else None
def is_auxiliary(i,end,w,lem,tags):
 form=lem[i] or w[i]
 lookahead=range(i+1,min(end,i+5))
 if form in {"be","am","is","are","was","were","been","being","get","gets","got"}:
  return any(tags[j] in {"VBG","VBN"} for j in lookahead)
 if form in {"have","has","had","having"}:
  return any(tags[j]=="VBN" for j in lookahead)
 if form in {"do","does","did"}:
  return any(tags[j]=="VB" for j in lookahead)
 return False
def add(roles,i,role,predicate,rule):
 roles[i].append({"role":role,"predicate_token_index":predicate,"rule":rule,"confidence":"heuristic_candidate"})
def clauses(words):
 bounds=[-1]+[i for i,w in enumerate(words) if w in BREAK or w in COORD]+[len(words)]
 return [(a+1,b) for a,b in zip(bounds,bounds[1:]) if a+1<b and any(re.search(r"[A-Za-z]",w) for w in words[a+1:b])]
def analyze_sentence(text,spans,lemmas,penn_pos):
 if not isinstance(text,str) or not(len(spans)==len(lemmas)==len(penn_pos)): raise ValueError("sentence and token/lemma/Penn-POS layers must align")
 if any(not isinstance(s,list) or len(s)!=2 or not isinstance(s[0],int) or not isinstance(s[1],int) or s[0]<0 or s[1]<=s[0] or s[1]>len(text) for s in spans): raise ValueError("invalid token character span")
 words=[text[a:b] for a,b in spans]
 if any(text[a:b]!=w for (a,b),w in zip(spans,words)): raise ValueError("token spans do not reproduce source text")
 w=[norm(x) for x in words]; lem=[norm(x) for x in lemmas]; tags=[str(x or "") for x in penn_pos]
 roles=[[] for _ in words]; frames=[]; clause_ids={}
 ranges=clauses(w)
 for cid,(start,end) in enumerate(ranges):
  for i in range(start,end): clause_ids[i]=cid
  verbs=[i for i in range(start,end) if tags[i] in VERB
   and w[i] not in PREP and lem[i] not in PREP
   and not is_auxiliary(i,end,w,lem,tags)]
  for vi in verbs:
   prev=max((v for v in verbs if v<vi),default=start-1); nxt=min((v for v in verbs if v>vi),default=end)
   left=[i for i in range(prev+1,vi) if tags[i] in NOUN and w[i] not in DET]
   subj=head(left,tags)
   aux=any((lem[i] in AUX or w[i] in AUX) for i in range(max(start,vi-3),vi))
   passive_aux={"be","am","is","are","was","were","been","being","get","gets","got"}
   passive=tags[vi]=="VBN" and any((lem[i] in passive_aux or w[i] in passive_aux) for i in range(max(start,vi-3),vi))
   copular=(lem[vi]=="be" or w[vi] in {"am","is","are","was","were","be","been","being"}) and not passive
   if subj is not None: add(roles,subj,"passive_patient" if passive else "subject",vi,"nearest_preverbal_nominal_head")
   add(roles,vi,"predicate",vi,"Penn_verb_tag")
   boundary=next((i for i in range(vi+1,nxt) if w[i] in PREP or w[i] in COORD),nxt)
   right=[i for i in range(vi+1,boundary) if tags[i] in NOUN and w[i] not in DET]
   obj=head(right,tags)
   complement=obj if copular else None
   if complement is not None:
    add(roles,complement,"predicative_complement",vi,"nominal_complement_after_copula")
   elif obj is not None and not passive:
    add(roles,obj,"direct_object",vi,"nearest_postverbal_nominal_head")
   frames.append({"predicate_token_index":vi,"predicate":words[vi],"lemma":lem[vi],"clause_index":cid,
    "subject_token_index":subj,"object_token_index":obj if not passive and not copular else None,
    "predicative_complement_token_index":complement,
    "passive_patient_token_index":subj if passive else None,
    "voice":"passive_candidate" if passive else ("copular_candidate" if copular else "active_or_unknown"),
    "modal_token_indices":[i for i in range(start,vi) if w[i] in MODAL],
    "negation_token_indices":[i for i in range(start,end) if w[i] in NEG],
    "coordination_status":"clause_split_at_coordinator" if any(x in COORD for x in w[start:end]) else "none_detected",
    "evidence":"Penn POS tags and local token order; no dependency parse"})
  for pi in range(start,end):
   if w[pi] not in PREP: continue
   stop=next((j for j in range(pi+1,end) if w[j] in PREP or w[j] in COORD or tags[j] in VERB),end)
   obj=head([j for j in range(pi+1,stop) if tags[j] in NOUN and w[j] not in DET],tags)
   if obj is None: continue
   prior=[f for f in frames if f["clause_index"]==cid and f["predicate_token_index"]<pi]
   passive_frame=next((f for f in reversed(prior) if f["voice"]=="passive_candidate"),None)
   if w[pi]=="by" and passive_frame:
    add(roles,obj,"agent_candidate",passive_frame["predicate_token_index"],"by_phrase_after_passive_candidate"); passive_frame["agent_token_index"]=obj
   else: add(roles,obj,"preposition_object",None,"preposition_followed_by_nominal_head")
 return {"tokens":[{"token_index":i,"surface":words[i],"lemma":lem[i],"penn_pos":tags[i],"char_start":spans[i][0],"char_end":spans[i][1],"clause_index":clause_ids.get(i),"roles":sorted(roles[i],key=lambda x:(x["role"],x["predicate_token_index"] if x["predicate_token_index"] is not None else -1))} for i in range(len(words))],
 "predicate_frames":frames,"clause_ranges":[{"clause_index":i,"token_start":a,"token_end_exclusive":b} for i,(a,b) in enumerate(ranges)]}
def analyze_document(root:Path,output:Path):
 try: import yaml
 except ImportError as e: raise RuntimeError("PyYAML==6.0.2 is required") from e
 files=sorted(root.rglob("*.yaml"))
 if not files: raise ValueError(f"no SemCor YAML files under {root}")
 digest=hashlib.sha256(); hashes={}; counts=Counter(); examples=[]; sentences=0
 for path in files:
  rel=path.relative_to(root).as_posix(); raw=path.read_bytes(); hashes[rel]=hashlib.sha256(raw).hexdigest()
  rb=rel.encode(); digest.update(len(rb).to_bytes(8,"big")+rb+len(raw).to_bytes(8,"big")+raw)
  payload=yaml.safe_load(raw)
  if not isinstance(payload,dict): raise ValueError(f"{rel}: expected Teanga YAML mapping")
  for sid,item in payload.items():
   if sid=="_meta": continue
   if not isinstance(item,dict) or not isinstance(item.get("text"),str): raise ValueError(f"{rel}/{sid}: malformed sentence")
   spans,lemmas,pos=item.get("tokens"),item.get("lemmas"),item.get("pos")
   if not all(isinstance(x,list) for x in (spans,lemmas,pos)) or not(len(spans)==len(lemmas)==len(pos)): raise ValueError(f"{rel}/{sid}: token/lemma/POS mismatch")
   result=analyze_sentence(item["text"],spans,lemmas,pos); sentences+=1
   counts["sentences"]+=1; counts["tokens"]+=len(spans); counts["predicate_frames"]+=len(result["predicate_frames"])
   for token in result["tokens"]:
    for role in token["roles"]: counts["role_"+role["role"]]+=1
   if len(examples)<20 and result["predicate_frames"]: examples.append({"document":rel,"sentence_id":str(sid),"text":item["text"],"analysis":result})
 report={"format":FORMAT,"version":VERSION,"status":"completed" if sentences else "invalid_empty_corpus",
 "source":{"url":"https://github.com/globalwordnet/semcor","commit":"8512d600358e22e383a777d22872b42f4487bcaf","license":"CC BY 4.0","attribution":"Princeton WordNet and Open English Wordnet team","yaml_file_count":len(files),"sentence_count":sentences,"dataset_tree_sha256":digest.hexdigest(),"file_sha256":hashes},
 "method":"Penn-tag/local-order clause and argument candidate extraction with preposition, auxiliary and copular guards; deterministic, no trained parser","counts":dict(sorted(counts.items())),"examples":examples,
 "limitations":["Roles are rule-derived hypotheses, not gold argument annotations or verified syntax.","Nearest-nominal attachment does not robustly handle nested clauses, control, raising, ellipsis, coordination scope, long-distance dependencies, or complex noun phrases.","Passive morphology can misclassify adjectival participles.","Copular nominal complements are separated from direct objects; adjective complements and complex copular constructions remain unmodelled.","Auxiliary detection is local and can miss long-distance or unusual auxiliary chains.","Prepositional objects are not assigned semantic roles except a candidate agent in a local passive by-phrase.","No role accuracy, semantic accuracy, or causal/entailment interpretation is measured.","SemCor labels are inherited; this phase adds no human annotation, adjudication, participants, or LLM labels."]}
 output.mkdir(parents=True,exist_ok=True); (output/"ls117_argument_structure_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--semcor-root",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
 r=analyze_document(a.semcor_root,a.output_dir)
 print(json.dumps({"status":r["status"],"source":{k:r["source"][k] for k in ("yaml_file_count","sentence_count","dataset_tree_sha256")},"counts":r["counts"]},indent=2))
 if r["status"]!="completed": raise SystemExit("LS-1.17 produced no sentence analyses")
if __name__=="__main__": main()
