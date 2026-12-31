"""Reproducible, source-aware benchmark construction; standard library only."""
import argparse, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path

FORMAT, VERSION = "KC-LEXSEM-EVALUATION-FOUNDATION", "1.0.0"
LICENSES = {"CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0", "WordNet-3.0"}
WORD = re.compile(r"[\w]+(?:['’][\w]+)?", re.UNICODE)
REQUIRED = {"id","source_id","source_doc_id","domain","text","target_surface","target_start","target_end","candidate_labels","gold_label","label_origin","label_method","license","source_uri","source_revision","attribution"}

def digest(data): return hashlib.sha256(data).hexdigest()
def file_hash(path): return digest(Path(path).read_bytes())
def norm(text): return " ".join(text.casefold().split())
def stable(*parts): return int.from_bytes(hashlib.sha256("\0".join(map(str,parts)).encode()).digest()[:8],"big")
def bucket(text):
    n=len(WORD.findall(text))
    return "short_1_8" if n<=8 else "medium_9_20" if n<=20 else "long_21_plus"
def split_for(seed, source, doc):
    n=stable(seed,source,doc)%100
    return "development" if n<70 else "validation" if n<85 else "held_out_test"

def read_jsonl(path):
    rows=[]
    for no,line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(),1):
        if line.strip():
            try: row=json.loads(line)
            except json.JSONDecodeError as exc: raise ValueError(f"{path}:{no}: {exc}") from exc
            if not isinstance(row,dict): raise ValueError(f"{path}:{no}: row must be an object")
            rows.append(row)
    return rows

def validate(row):
    missing=REQUIRED-row.keys()
    if missing: raise ValueError(f"missing fields: {sorted(missing)}")
    if row["license"] not in LICENSES: raise ValueError("unsupported or undeclared license")
    text=row["text"]; a=row["target_start"]; b=row["target_end"]
    if not isinstance(text,str) or not text.strip() or not isinstance(a,int) or not isinstance(b,int) or not 0<=a<b<=len(text): raise ValueError("invalid text or target offsets")
    if text[a:b]!=row["target_surface"]: raise ValueError("target span mismatch")
    c=row["candidate_labels"]
    if not isinstance(c,list) or not c or len(set(c))!=len(c) or any(not isinstance(x,str) or not x for x in c): raise ValueError("invalid candidate labels")
    if row["gold_label"] not in c: raise ValueError("gold label outside candidate set")
    for key in ("source_id","source_doc_id","domain","label_origin","label_method","source_uri","source_revision","attribution"):
        if not isinstance(row[key],str) or not row[key].strip(): raise ValueError(f"missing provenance: {key}")

def shingles(text):
    t=[x.casefold() for x in WORD.findall(text)]
    if not t: return set()
    return {tuple(t[i:i+5]) for i in range(max(1,len(t)-4))}

def audit(rows):
    texts=defaultdict(list); text_splits=defaultdict(set); docs=defaultdict(set); inv=defaultdict(set); sh=[]
    for i,r in enumerate(rows):
        n=norm(r["text"]); texts[n].append(r["id"]); text_splits[n].add(r["split"])
        docs[(r["source_id"],r["source_doc_id"])].add(r["split"])
        ss=shingles(r["text"]); sh.append(ss)
        for gram in ss: inv[gram].add(i)
    pairs=set()
    for ids in inv.values():
        if len(ids)>200: continue  # suppress ubiquitous shingles to bound pair generation
        ordered=sorted(ids)
        for i,a in enumerate(ordered):
            for b in ordered[i+1:]: pairs.add((a,b))
    near=[]; cross_near=[]
    for a,b in sorted(pairs):
        union=len(sh[a]|sh[b]); score=len(sh[a]&sh[b])/union if union else 1
        if score>=.85 and norm(rows[a]["text"])!=norm(rows[b]["text"]):
            pair={"left_id":rows[a]["id"],"right_id":rows[b]["id"],"jaccard_5gram":round(score,6)}
            near.append(pair)
            if rows[a]["split"]!=rows[b]["split"]: cross_near.append(pair)
    leaks=[{"source_id":k[0],"source_doc_id":k[1],"splits":sorted(v)} for k,v in docs.items() if len(v)>1]
    return {"same_context_groups":[v for v in texts.values() if len(v)>1],"near_duplicate_pairs":near,
            "near_duplicates_shared_across_splits":cross_near,"document_split_leaks":leaks,
            "exact_texts_shared_across_splits":sum(len(v)>1 for v in text_splits.values()),
            "near_duplicate_threshold":.85,"near_duplicate_method":"Jaccard over token 5-gram sets; candidate buckets with document frequency over 200 are skipped"}

def build(inputs,out,seed=20261231,cap=None,prior=(),min_ambiguous=0,min_held=0,min_domains=0):
    rows=[]; ids=set(); input_meta=[]
    for path in sorted(map(Path,inputs)):
        raw=read_jsonl(path); input_meta.append({"file":path.name,"sha256":file_hash(path),"records":len(raw)})
        for r in raw:
            validate(r)
            if r["id"] in ids: raise ValueError("duplicate instance id")
            ids.add(r["id"]); r=dict(r); r["split"]=split_for(seed,r["source_id"],r["source_doc_id"])
            r["ambiguity"]="polysemous" if len(r["candidate_labels"])>1 else "single_candidate"
            r["length_bucket"]=bucket(r["text"]); rows.append(r)
    groups=defaultdict(list)
    for r in rows: groups[(r["source_id"],r["domain"],r["split"],r["ambiguity"],r["length_bucket"])].append(r)
    chosen=[]
    for key in sorted(groups):
        ordered=sorted(groups[key],key=lambda x:(stable(seed,x["id"]),x["id"]))
        chosen.extend(ordered if cap is None else ordered[:cap])
    chosen.sort(key=lambda x:x["id"])
    seen_instances={}; deduped=[]; removed_duplicates=[]
    for r in chosen:
        signature=(norm(r["text"]),r["target_start"],r["target_end"],r["target_surface"].casefold(),
                   r["gold_label"],tuple(r["candidate_labels"]))
        if signature in seen_instances:
            removed_duplicates.append({"kept_id":seen_instances[signature],"removed_id":r["id"]})
        else:
            seen_instances[signature]=r["id"]; deduped.append(r)
    chosen=deduped
    report=audit(chosen)
    if report["document_split_leaks"] or report["exact_texts_shared_across_splits"] or report["near_duplicates_shared_across_splits"]:
        raise ValueError("within-benchmark leakage detected: "+json.dumps(report))
    prior_report=[]
    for path in prior:
        prev=read_jsonl(path); old={norm(x.get("text","")):x.get("id") for x in prev}
        exact=[{"current_id":r["id"],"prior_id":old[norm(r["text"])]} for r in chosen if norm(r["text"]) in old]
        near=[]
        prior_sets=[(x.get("id"),shingles(x.get("text","")),norm(x.get("text",""))) for x in prev]
        for r in chosen:
            cur=shingles(r["text"]); n=norm(r["text"])
            for old_id,ss,old_text in prior_sets:
                u=len(cur|ss); score=len(cur&ss)/u if u else 1
                if score>=.85 and n!=old_text: near.append({"current_id":r["id"],"prior_id":old_id,"jaccard_5gram":round(score,6)})
        if exact or near: raise ValueError("cross-phase overlap detected: "+json.dumps({"exact":exact,"near":near}))
        prior_report.append({"file":Path(path).name,"exact_overlaps":0,"near_overlaps":0,"records":len(prev)})
    counts={k:dict(sorted(Counter(r[field] for r in chosen).items())) for k,field in
            [("by_source","source_id"),("by_domain","domain"),("by_split","split"),("by_ambiguity","ambiguity"),("by_length","length_bucket")]}
    ambiguous=sum(r["ambiguity"]=="polysemous" for r in chosen); held=counts["by_split"].get("held_out_test",0); domains=len(counts["by_domain"])
    adequacy={"ambiguous_minimum":min_ambiguous,"ambiguous_observed":ambiguous,"held_out_minimum":min_held,"held_out_observed":held,"domain_minimum":min_domains,"domain_observed":domains}
    if ambiguous<min_ambiguous or held<min_held or domains<min_domains: raise ValueError("benchmark adequacy gate failed: "+json.dumps(adequacy))
    out=Path(out); out.mkdir(parents=True,exist_ok=True); data=out/"benchmark.jsonl"
    data.write_text("".join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n" for r in chosen),encoding="utf-8")
    sources=sorted({r["source_id"] for r in chosen})
    manifest={"format":FORMAT,"version":VERSION,"status":"frozen_reproducible_machine_labelled_benchmark","seed":seed,
      "split_policy":{"unit":"source document","percentages":{"development":70,"validation":15,"held_out_test":15},"assignment":"SHA-256(seed,source_id,source_doc_id) modulo 100"},
      "sampling":{"strata":["source","domain","split","ambiguity","length_bucket"],"max_per_stratum":cap,"order":"SHA-256(seed,instance_id)"},
      "inputs":input_meta,"dataset_file":data.name,"dataset_sha256":file_hash(data),"instance_count":len(chosen),
      "counts":counts,"adequacy_gate":adequacy,"cross_source_folds":{s:{"train_sources":[x for x in sources if x!=s],"test_sources":[s]} for s in sources if len(sources)>1},
      "duplicate_audit":report,"deduplication":{"policy":"remove repeated normalized context + target span + gold label + candidate set within the same split",
        "removed_exact_target_instance_duplicates":len(removed_duplicates),"removed_instance_ids":removed_duplicates},
      "prior_dataset_checks":prior_report,
      "label_policy":"Machine-derived/inherited weak labels with per-record origin; no project human annotation/adjudication.",
      "limitations":["Labels inherit upstream editorial/structural choices; not independent human gold.","Cross-source folds are plans, not completed model evaluations.","Near-duplicate screen cannot prove absence of paraphrase leakage."]}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False,sort_keys=True)+"\n",encoding="utf-8")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--input",action="append",type=Path,required=True); p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--seed",type=int,default=20261231); p.add_argument("--max-per-stratum",type=int); p.add_argument("--prior-dataset",action="append",type=Path,default=[])
    p.add_argument("--min-ambiguous",type=int,default=0); p.add_argument("--min-held-out",type=int,default=0); p.add_argument("--min-domains",type=int,default=0)
    a=p.parse_args(); m=build(a.input,a.output_dir,a.seed,a.max_per_stratum,a.prior_dataset,a.min_ambiguous,a.min_held_out,a.min_domains)
    print(json.dumps({"status":m["status"],"instances":m["instance_count"],"sha256":m["dataset_sha256"],"counts":m["counts"]},indent=2))
