"""Build deterministic sense-ID-labelled pairs; assign whole lemmas before pair generation."""
from __future__ import annotations
import argparse, hashlib, json
from collections import defaultdict, Counter
from pathlib import Path

SEED="KC-LS17-lemma-split-v1"
SOURCES={"Wikidata-Lexemes":"wikidata-lexicographical-data",
         "Simple-Wiktionary-Wiktextract":"simple-english-wiktionary"}

def split_for(lemma):
    value=int(hashlib.sha256((SEED+"\n"+lemma).encode()).hexdigest()[:8],16)%100
    return "train" if value<80 else "validation" if value<90 else "test"

def read_examples(path):
    rows=[]
    with Path(path).open(encoding="utf-8") as f:
        for n,line in enumerate(f,1):
            if line.strip():
                try: row=json.loads(line)
                except json.JSONDecodeError as e: raise ValueError(f"{path}:{n}: invalid JSON") from e
                required=("source","sense_id","lemma","pos","example","example_id")
                if any(not row.get(k) for k in required): raise ValueError(f"{path}:{n}: missing normalized field")
                if row["source"] not in SOURCES: raise ValueError(f"Unregistered source {row['source']}")
                rows.append(row)
    if not rows: raise ValueError("No normalized examples")
    return rows

def _stable_pick(items, limit, key):
    return sorted(items,key=lambda x:hashlib.sha256((key+"\n"+x["example_id"]).encode()).hexdigest())[:limit]

def build(rows, registry, per_sense_cap=8, per_lemma_cap=80):
    sources=registry.get("sources",{})
    if set(SOURCES)-set(sources): raise ValueError("Both registered machine-labelled sources are required")
    for name,family in SOURCES.items():
        rec=sources[name]
        if not rec.get("machine_labelled") or rec.get("source_family")!=family or not rec.get("license"):
            raise ValueError(f"Source {name} lacks machine-label/license/family declaration")
    # One global split per lemma prevents cross-source or cross-sense lemma leakage.
    groups=defaultdict(lambda:defaultdict(list))
    for row in rows: groups[(row["lemma"],row["pos"])][(row["source"],row["sense_id"])].append(row)
    output=[]
    for (lemma,pos),sense_groups in sorted(groups.items()):
        split=split_for(lemma)
        by_source=defaultdict(list)
        for (source,sense),examples in sense_groups.items():
            examples=_stable_pick(examples,per_sense_cap,source+":"+sense)
            by_source[source].append((sense,examples))
        for source,senses in sorted(by_source.items()):
            senses=[(sid,ex) for sid,ex in senses if ex]
            if len(senses)<2: continue
            positive=[]
            for sid,examples in senses:
                for i,left in enumerate(examples):
                    for right in examples[i+1:]:
                        if left["example"].casefold()!=right["example"].casefold():
                            positive.append((left,right,sid,True))
            negative=[]
            for i,(sid_a,ex_a) in enumerate(senses):
                for sid_b,ex_b in senses[i+1:]:
                    for left in ex_a:
                        for right in ex_b:
                            if left["example"].casefold()!=right["example"].casefold():
                                negative.append((left,right,sid_a+"|"+sid_b,False))
            candidates=_stable_pick([{"example_id":hashlib.sha256((a["example_id"]+"|"+b["example_id"]).encode()).hexdigest(),
                                      "_pair":(a,b,sid,label)} for a,b,sid,label in positive+negative],
                                    per_lemma_cap,source+":"+lemma+":"+pos)
            for item in candidates:
                a,b,sid,label=item["_pair"]
                output.append({"id":"ls17-"+item["example_id"][:24],"source":source,
                  "source_family":SOURCES[source],"domain":"lexicography","split":split,
                  "lemma":lemma,"pos":pos,"sentence1":a["example"],"sentence2":b["example"],
                  "label":label,"label_method":"same_sense_id" if label else "different_sense_ids",
                  "sense_evidence_ids":[a["example_id"],b["example_id"]],
                  "sense_ids":[a["sense_id"],b["sense_id"]]})
    output.sort(key=lambda r:(r["source"],r["split"],r["lemma"],r["id"]))
    if not output: raise ValueError("No pairable polysemous lemmas with examples in both sources")
    split_counts=Counter(r["split"] for r in output)
    if any(split_counts[s]==0 for s in ("train","validation","test")):
        raise ValueError(f"All three splits must be non-empty; got {dict(split_counts)}")
    return output

def audit(rows):
    # Exact sentence reuse across source families is an explicit overlap signal.
    sentence_sources=defaultdict(set)
    for r in rows:
        for key in ("sentence1","sentence2"): sentence_sources[" ".join(r[key].casefold().split())].add(r["source"])
    shared=[{"sentence_sha256":hashlib.sha256(s.encode()).hexdigest(),
             "sources":sorted(srcs)} for s,srcs in sentence_sources.items() if len(srcs)>1]
    # Pair/lemma split integrity.
    lemma_splits=defaultdict(set)
    for r in rows: lemma_splits[r["lemma"]].add(r["split"])
    leakage=[lemma for lemma,splits in lemma_splits.items() if len(splits)>1]
    if leakage: raise ValueError(f"Cross-split lemma leakage: {leakage[:5]}")
    return {"cross_source_exact_sentence_overlap_count":len(shared),
            "cross_source_exact_sentence_overlap":shared[:100],
            "cross_split_lemma_leakage_count":0,
            "near_duplicate_audit":"pending; exact sentence overlap is a lower-bound check and does not prove independence"}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",required=True); p.add_argument("--registry",required=True)
    p.add_argument("--output",required=True); p.add_argument("--manifest",required=True)
    p.add_argument("--per-sense-cap",type=int,default=8); p.add_argument("--per-lemma-cap",type=int,default=80)
    a=p.parse_args(); rows=read_examples(a.input); registry=json.loads(Path(a.registry).read_text(encoding="utf-8"))
    pairs=build(rows,registry,a.per_sense_cap,a.per_lemma_cap); report=audit(pairs)
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    payload="".join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n" for r in pairs)
    out.write_text(payload,encoding="utf-8",newline="\n")
    manifest={"format":"KC-LS17-CANDIDATE","status":"candidate_not_frozen","seed":SEED,
      "split_policy":"Global lemma hash split; 80/10/10; assigned before pair generation; never resample test.",
      "benchmark_sha256":hashlib.sha256(payload.encode()).hexdigest(),"instances":len(pairs),
      "split_counts":dict(Counter(r["split"] for r in pairs)),
      "source_counts":dict(Counter(r["source"] for r in pairs)),
      "label_counts":dict(Counter(str(r["label"]).lower() for r in pairs)),
      "source_example_count":len(rows),"duplicate_audit":report,
      "label_provenance":"Deterministically generated from explicit sense identity in source records; no human annotation/adjudication."}
    Path(a.manifest).write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__": main()
