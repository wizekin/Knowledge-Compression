"""Build a source-stratified, machine-labelled three-source WiC candidate."""
from __future__ import annotations
import argparse,hashlib,json,re
from collections import Counter,defaultdict
from pathlib import Path
SOURCES={"Wikidata-Lexemes":"wikidata-lexicographical-data","Simple-Wiktionary-Wiktextract":"simple-english-wiktionary","DANTE":"dante-foras-na-gaeilge"}
SEED="KC-LS110-global-lemma-split-v1"; NEAR_THRESHOLD=0.90; COMMON_SHINGLE_POSTING_CAP=1500
MIN_TEST_PER_LABEL=30; MIN_TEST_LEMMAS=10
PLACEHOLDER=re.compile(r"(?i)(?<!\w)(?:x|y|z|sth|sb|someone|something)(?!\w)|\.{3,}|…|\[\s*(?:name|place|person|something)\s*\]")
def sha(text): return hashlib.sha256(text.encode("utf-8")).hexdigest()
def norm(text): return re.sub(r"\s+"," ",str(text).casefold()).strip()
def split_for(lemma):
 value=int(sha(SEED+"\n"+lemma)[:8],16)%100
 return "train" if value<80 else "validation" if value<90 else "test"
def stable_pick(items,limit,key): return sorted(items,key=lambda x:sha(key+"\n"+x["example_id"]))[:limit]
def read_examples(path,registry):
 rows=[]
 with Path(path).open(encoding="utf-8") as stream:
  for line_no,line in enumerate(stream,1):
   if not line.strip(): continue
   try: row=json.loads(line)
   except json.JSONDecodeError as exc: raise ValueError(f"{path}:{line_no}: invalid JSON") from exc
   required=("source","source_family","sense_id","lemma","pos","example","source_record_id","example_id")
   if any(not row.get(k) for k in required): raise ValueError(f"{path}:{line_no}: missing normalized fields")
   if row["source"] not in SOURCES or row["source_family"]!=SOURCES[row["source"]]: raise ValueError(f"{path}:{line_no}: unregistered source/family")
   if not registry.get("sources",{}).get(row["source"],{}).get("license"): raise ValueError(f"{path}:{line_no}: missing source license")
   rows.append(row)
 if not rows: raise ValueError("No normalized examples")
 if {r["source"] for r in rows}!=set(SOURCES): raise ValueError("All three source families must be represented")
 ids=[r["example_id"] for r in rows]
 if len(ids)!=len(set(ids)): raise ValueError("Duplicate example_id in normalized input")
 return rows
def audit_filter(rows):
 audit={"input_records":len(rows),"same_sense_exact_duplicates_collapsed":0,"exact_duplicate_groups_removed":0,
  "exact_duplicate_records_removed":0,"exact_duplicate_groups_cross_source":0,"template_records_removed":0,
  "near_duplicate_pairs_removed":0,"near_duplicate_records_removed":0,"near_duplicate_threshold":NEAR_THRESHOLD,
  "common_shingles_skipped":0,"common_shingle_posting_cap":COMMON_SHINGLE_POSTING_CAP}
 dedup={}
 for row in sorted(rows,key=lambda r:r["example_id"]):
  key=(row["source"],row["lemma"],row["pos"],row["sense_id"],norm(row["example"]))
  if key in dedup: audit["same_sense_exact_duplicates_collapsed"]+=1
  else: dedup[key]=row
 rows=list(dedup.values()); by_text=defaultdict(list)
 for row in rows: by_text[norm(row["example"])].append(row)
 remove=set(); exact_groups=[]
 for text,items in by_text.items():
  contexts={(r["source"],r["lemma"],r["pos"],r["sense_id"]) for r in items}
  if len(contexts)>1:
   remove.update(r["example_id"] for r in items); sources=sorted({r["source"] for r in items})
   exact_groups.append({"text_sha256":sha(text),"record_count":len(items),"context_count":len(contexts),"sources":sources})
   audit["exact_duplicate_groups_removed"]+=1; audit["exact_duplicate_records_removed"]+=len(items)
   if len(sources)>1: audit["exact_duplicate_groups_cross_source"]+=1
 rows=[r for r in rows if r["example_id"] not in remove]
 audit["exact_duplicate_groups"]=sorted(exact_groups,key=lambda x:x["text_sha256"])
 templated=[r for r in rows if PLACEHOLDER.search(r["example"])]
 audit["template_records_removed"]=len(templated); rows=[r for r in rows if not PLACEHOLDER.search(r["example"])]
 # Index the smaller Wikidata/Wiktionary side, then stream DANTE candidates
 # through that index. Avoid retaining token sets for all ~500k DANTE examples.
 base_rows=[r for r in rows if r["source"]!="DANTE"]
 dante_rows=[r for r in rows if r["source"]=="DANTE"]
 token_sets={r["example_id"]:set(norm(r["example"]).split()) for r in base_rows}
 lookup={r["example_id"]:r for r in base_rows}
 inverted=defaultdict(set)
 for r in base_rows:
  tokens=sorted(token_sets[r["example_id"]])
  if len(tokens)<3: continue
  for shingle in {tuple(tokens[i:i+3]) for i in range(len(tokens)-2)}: inverted[shingle].add(r["example_id"])
 candidates=set()
 for ids in inverted.values():
  if len(ids)>COMMON_SHINGLE_POSTING_CAP: audit["common_shingles_skipped"]+=1; continue
  ids=sorted(ids)
  for i,left in enumerate(ids):
   for right in ids[i+1:]:
    if lookup[left]["source"]!=lookup[right]["source"]: candidates.add((left,right))
 near_pairs=[]; near_remove=set()
 def check_pair(left,right,left_tokens,right_tokens):
  score=len(left_tokens&right_tokens)/len(left_tokens|right_tokens) if left_tokens|right_tokens else 1.0
  if score>=NEAR_THRESHOLD:
   near_remove.update((left,right))
   near_pairs.append({"left_example_id":left,"right_example_id":right,"jaccard":round(score,6),
    "sources":sorted({lookup[left]["source"],lookup[right]["source"] if right in lookup else "DANTE"})})
 for left,right in sorted(candidates):
  check_pair(left,right,token_sets[left],token_sets[right])
 for row in dante_rows:
  right=row["example_id"]; right_tokens=set(norm(row["example"]).split())
  if len(right_tokens)<3: continue
  candidate_ids=set()
  tokens=sorted(right_tokens)
  for shingle in {tuple(tokens[i:i+3]) for i in range(len(tokens)-2)}:
   posting=inverted.get(shingle,set())
   if len(posting)>COMMON_SHINGLE_POSTING_CAP:
    audit["common_shingles_skipped"]+=1; continue
   candidate_ids.update(posting)
  for left in candidate_ids:
   check_pair(left,right,token_sets[left],right_tokens)
 audit["near_duplicate_pairs_removed"]=len(near_pairs); audit["near_duplicate_records_removed"]=len(near_remove)
 audit["near_duplicate_pairs"]=near_pairs
 filtered=[r for r in rows if r["example_id"] not in near_remove]
 audit["retained_records"]=len(filtered); audit["retained_by_source"]=dict(Counter(r["source"] for r in filtered))
 return filtered,audit
def build(rows,registry,per_sense_cap=8,per_lemma_cap=80):
 if per_sense_cap<2 or per_lemma_cap<2: raise ValueError("pair caps must be at least 2")
 rows,audit=audit_filter(rows); groups=defaultdict(lambda:defaultdict(list))
 for row in rows: groups[(row["source"],row["lemma"],row["pos"])][row["sense_id"]].append(row)
 output=[]
 for (source,lemma,pos),sense_map in sorted(groups.items()):
  senses=[]
  for sid,examples in sorted(sense_map.items()):
   examples=stable_pick(examples,per_sense_cap,source+":"+sid)
   if examples: senses.append((sid,examples))
  if len(senses)<2: continue
  positives=[]
  for sid,examples in senses:
   for i,left in enumerate(examples):
    for right in examples[i+1:]:
     if norm(left["example"])!=norm(right["example"]): positives.append((left,right,sid,True))
  negatives=[]
  for i,(sid_a,examples_a) in enumerate(senses):
   for sid_b,examples_b in senses[i+1:]:
    for left in examples_a:
     for right in examples_b:
      if norm(left["example"])!=norm(right["example"]): negatives.append((left,right,sid_a+"|"+sid_b,False))
  if not positives or not negatives: continue
  cap=min(per_lemma_cap//2,len(positives),len(negatives))
  for label,candidates in ((True,positives),(False,negatives)):
   wrapped=[]
   for left,right,sense_pair,_ in candidates:
    pair_id=sha(left["example_id"]+"|"+right["example_id"])
    wrapped.append({"example_id":pair_id,"_pair":(left,right,sense_pair,label)})
   for item in stable_pick(wrapped,cap,source+":"+lemma+":"+pos+":"+str(label)):
    left,right,sense_pair,label_value=item["_pair"]
    output.append({"id":"ls110-"+item["example_id"][:24],"source":source,"source_family":SOURCES[source],
     "license":registry["sources"][source]["license"],"split":split_for(lemma),"lemma":lemma,"pos":pos,
     "sentence1":left["example"],"sentence2":right["example"],"label":label_value,
     "label_method":"same_sense_id" if label_value else "different_sense_ids",
     "sense_ids":[left["sense_id"],right["sense_id"]],
     "sense_id_kinds":[left.get("sense_id_kind","unspecified"),right.get("sense_id_kind","unspecified")],
     "sense_evidence_ids":[left["example_id"],right["example_id"]],
     "source_record_ids":[left["source_record_id"],right["source_record_id"]]})
 output.sort(key=lambda r:(r["source"],r["split"],r["lemma"],r["id"]))
 return output,audit
def report(rows,audit):
 per_source=defaultdict(lambda:{"pairs":0,"splits":defaultdict(Counter),"pos":Counter()})
 for row in rows:
  item=per_source[row["source"]]; item["pairs"]+=1; item["splits"][row["split"]][row["label"]]+=1; item["pos"][row["pos"]]+=1
 source_report={}; reasons=[]
 for source in SOURCES:
  item=per_source[source]
  source_report[source]={"pairs":item["pairs"],"lemmas":len({r["lemma"] for r in rows if r["source"]==source}),
   "pos_pair_counts":dict(sorted(item["pos"].items())),
   "splits":{s:{"pairs":sum(c.values()),"positive":c[True],"negative":c[False],
    "lemmas":len({r["lemma"] for r in rows if r["source"]==source and r["split"]==s})}
    for s,c in item["splits"].items()}}
  for split in ("train","validation","test"):
   c=item["splits"].get(split,Counter())
   if not c[True] or not c[False]: reasons.append(f"{source}: {split} lacks positive or negative pairs")
  test=item["splits"].get("test",Counter())
  if test[True]<MIN_TEST_PER_LABEL or test[False]<MIN_TEST_PER_LABEL: reasons.append(f"{source}: test has fewer than {MIN_TEST_PER_LABEL} pairs per label")
  test_lemmas=len({r["lemma"] for r in rows if r["source"]==source and r["split"]=="test"})
  if test_lemmas<MIN_TEST_LEMMAS: reasons.append(f"{source}: test has fewer than {MIN_TEST_LEMMAS} distinct lemmas")
 return source_report,sorted(set(reasons))
def build_files(input_path,registry_path,provenance_path,output_path,manifest_path,per_sense_cap=8,per_lemma_cap=80):
 registry=json.loads(Path(registry_path).read_text(encoding="utf-8")); provenance=json.loads(Path(provenance_path).read_text(encoding="utf-8"))
 if set(provenance.get("sources",{}))!=set(SOURCES): raise ValueError("Three-source provenance required")
 rows=read_examples(input_path,registry); pairs,audit=build(rows,registry,per_sense_cap,per_lemma_cap)
 source_report,reasons=report(pairs,audit)
 payload="".join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n" for r in pairs)
 output=Path(output_path); output.parent.mkdir(parents=True,exist_ok=True); output.write_text(payload,encoding="utf-8",newline="\n")
 manifest={"format":"KC-LS110-THREE-SOURCE-CANDIDATE","status":"candidate_not_frozen","seed":SEED,
  "split_policy":"Global lemma SHA-256 split, 80/10/10; same lemma is assigned to one split across all three sources.",
  "label_policy":"Pairs are labelled only by equality/inequality of explicit source sense identifiers.",
  "benchmark_sha256":sha(payload),"benchmark_bytes":len(payload.encode("utf-8")),"instances":len(pairs),
  "normalized_examples":len(rows),"normalized_input_sha256":provenance["normalized_sha256"],
  "source_provenance":provenance,"source_registry_sha256":sha(Path(registry_path).read_text(encoding="utf-8")),
  "source_report":source_report,"duplicate_and_template_audit":audit,
  "qualification":{"qualified":not reasons,"status":"eligible_for_freeze" if not reasons else "not_qualified",
   "minimum_test_pairs_per_label":MIN_TEST_PER_LABEL,"minimum_test_lemmas_per_source":MIN_TEST_LEMMAS,"reasons":reasons},
  "limitations":["Distinct source families do not prove independent underlying evidence.",
   "Exact repeated examples across different sense contexts are removed; same-sense exact copies are collapsed.",
   "High-overlap near-duplicate removal is cross-source only; within-source near duplicates across different lemmas remain a limitation.",
   "Placeholder templates (x/y/z/sth/sb/someone/something/ellipsis) are excluded from the primary usage-context candidate.",
   "DANTE sense IDs are project-generated structural IDs, not upstream identifiers.",
   "Pooled scores must not conceal per-source results or source imbalance.",
   "This measures source-inventory same/different-sense discrimination, not broad semantic understanding.",
   "Source-specific licensing applies; the aggregate is not covered by one blanket license."]}
 Path(manifest_path).parent.mkdir(parents=True,exist_ok=True)
 Path(manifest_path).write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return manifest
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ("input","registry","provenance","output","manifest"): p.add_argument("--"+arg,required=True)
 p.add_argument("--per-sense-cap",type=int,default=8);p.add_argument("--per-lemma-cap",type=int,default=80)
 a=p.parse_args();m=build_files(a.input,a.registry,a.provenance,a.output,a.manifest,a.per_sense_cap,a.per_lemma_cap)
 print(json.dumps({k:m[k] for k in ("status","instances","source_report","qualification","duplicate_and_template_audit")},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
