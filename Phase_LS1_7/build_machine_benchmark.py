"""Build deterministic sense-ID-labelled pairs and audit cross-source overlap."""
from __future__ import annotations
import argparse, hashlib, json, re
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

def _norm(text): return re.sub(r"\s+"," ",text.casefold()).strip()

def _stable_pick(items, limit, key):
    return sorted(items,key=lambda x:hashlib.sha256((key+"\n"+x["example_id"]).encode()).hexdigest())[:limit]

def audit_and_filter_cross_source(rows, threshold=0.90):
    """Remove examples with exact or high-overlap text shared across source families."""
    by_text=defaultdict(list)
    for row in rows: by_text[_norm(row["example"])].append(row)
    remove=set(); exact=[]
    for text,items in by_text.items():
        src={r["source"] for r in items}
        if len(src)>1:
            remove.update(r["example_id"] for r in items)
            exact.append({"text_sha256":hashlib.sha256(text.encode()).hexdigest(),"sources":sorted(src)})
    # Candidate generation by word trigrams; compare only cross-source examples.
    indexed=[r for r in rows if r["example_id"] not in remove]
    token_sets={r["example_id"]:set(_norm(r["example"]).split()) for r in indexed}
    inverted=defaultdict(set)
    for r in indexed:
        tokens=sorted(token_sets[r["example_id"]])
        shingles={tuple(tokens[i:i+3]) for i in range(max(1,len(tokens)-2))} if tokens else set()
        for sh in shingles: inverted[sh].add(r["example_id"])
    lookup={r["example_id"]:r for r in indexed}; candidates=set()
    for ids in inverted.values():
        ids=sorted(ids)
        for i,left in enumerate(ids):
            for right in ids[i+1:]:
                if lookup[left]["source"]!=lookup[right]["source"]: candidates.add((left,right))
    near=[]
    for left,right in sorted(candidates):
        a,b=token_sets[left],token_sets[right]
        sim=len(a&b)/len(a|b) if a|b else 1.0
        if sim>=threshold:
            remove.update((left,right))
            near.append({"left_example_id":left,"right_example_id":right,"jaccard":sim,
                         "sources":sorted({lookup[left]["source"],lookup[right]["source"]})})
    kept=[r for r in rows if r["example_id"] not in remove]
    return kept,{"exact_cross_source_groups":exact,"near_cross_source_pairs":near,
                 "exact_removed_examples":sum(len(x["sources"]) for x in exact),
                 "near_removed_examples":len({i for x in near for i in (x["left_example_id"],x["right_example_id"])}),
                 "near_duplicate_threshold":threshold,
                 "cross_source_overlap_examples_removed":len(remove)}

def build(rows, registry, per_sense_cap=8, per_lemma_cap=80):
    sources=registry.get("sources",{})
    if set(SOURCES)-set(sources): raise ValueError("Both registered machine-labelled sources are required")
    for name,family in SOURCES.items():
        rec=sources[name]
        if not rec.get("machine_labelled") or rec.get("source_family")!=family or not rec.get("license"):
            raise ValueError(f"Source {name} lacks machine-label/license/family declaration")
    rows, overlap=audit_and_filter_cross_source(rows)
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
            positive=[]; negative=[]
            for sid,examples in senses:
                for i,left in enumerate(examples):
                    for right in examples[i+1:]:
                        if _norm(left["example"])!=_norm(right["example"]):
                            positive.append((left,right,sid,True))
            for i,(sid_a,ex_a) in enumerate(senses):
                for sid_b,ex_b in senses[i+1:]:
                    for left in ex_a:
                        for right in ex_b:
                            if _norm(left["example"])!=_norm(right["example"]):
                                negative.append((left,right,sid_a+"|"+sid_b,False))
            # Enforce exact class balance within every lemma/source/POS group.
            if not positive or not negative: continue
            cap=min(max(1,per_lemma_cap//2),len(positive),len(negative))
            selected=[]
            for label,candidates in ((True,positive),(False,negative)):
                wrapped=[{"example_id":hashlib.sha256((a["example_id"]+"|"+b["example_id"]).encode()).hexdigest(),
                          "_pair":(a,b,sid,label)} for a,b,sid,label in candidates]
                selected.extend(_stable_pick(wrapped,cap,source+":"+lemma+":"+pos+":"+str(label)))
            for item in selected:
                a,b,sid,label=item["_pair"]
                output.append({"id":"ls17-"+item["example_id"][:24],"source":source,
                  "source_family":SOURCES[source],"domain":"lexicography","split":split,
                  "lemma":lemma,"pos":pos,"sentence1":a["example"],"sentence2":b["example"],
                  "label":label,"label_method":"same_sense_id" if label else "different_sense_ids",
                  "sense_evidence_ids":[a["example_id"],b["example_id"]],
                  "sense_ids":[a["sense_id"],b["sense_id"]]})
    output.sort(key=lambda r:(r["source"],r["split"],r["lemma"],r["id"]))
    source_counts=Counter(r["source"] for r in output)
    if set(source_counts)!=set(SOURCES): raise ValueError(f"Both sources must contribute polysemous pairs; got {dict(source_counts)}")
    split_counts=Counter(r["split"] for r in output)
    if any(split_counts[s]==0 for s in ("train","validation","test")):
        raise ValueError(f"All three splits must be non-empty; got {dict(split_counts)}")
    labels=Counter(r["label"] for r in output)
    if not labels[True] or not labels[False]: raise ValueError("Both positive and negative labels are required")
    return output,overlap

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",required=True); p.add_argument("--registry",required=True)
    p.add_argument("--output",required=True); p.add_argument("--manifest",required=True); p.add_argument("--provenance",required=True)
    p.add_argument("--per-sense-cap",type=int,default=8); p.add_argument("--per-lemma-cap",type=int,default=80)
    a=p.parse_args(); rows=read_examples(a.input); registry=json.loads(Path(a.registry).read_text(encoding="utf-8"))
    pairs,overlap=build(rows,registry,a.per_sense_cap,a.per_lemma_cap)
    provenance=json.loads(Path(a.provenance).read_text(encoding="utf-8"))
    if set(provenance.get("sources",{})) != set(SOURCES): raise ValueError("Raw archive provenance for both sources is required")
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    payload="".join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n" for r in pairs)
    out.write_text(payload,encoding="utf-8",newline="\n")
    manifest={"format":"KC-LS17-CANDIDATE","status":"candidate_not_frozen","seed":SEED,
      "split_policy":"Global lemma SHA-256 split; 80/10/10; assigned before pair generation; never resample test.",
      "benchmark_sha256":hashlib.sha256(payload.encode()).hexdigest(),"instances":len(pairs),
      "split_counts":dict(Counter(r["split"] for r in pairs)),
      "source_counts":dict(Counter(r["source"] for r in pairs)),
      "label_counts":dict(Counter(str(r["label"]).lower() for r in pairs)),
      "source_example_count":len(rows),"duplicate_audit":overlap,
      "source_provenance":provenance,"source_provenance_sha256":hashlib.sha256(Path(a.provenance).read_bytes()).hexdigest(),
      "label_provenance":"Deterministically generated from explicit sense identity in source records; no human annotation/adjudication."}
    Path(a.manifest).write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__": main()
