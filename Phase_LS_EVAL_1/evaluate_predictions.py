"""Source-stratified metrics, deterministic random baseline and paired test."""
import argparse, hashlib, json, math
from collections import defaultdict
from pathlib import Path

def wilson(k,n):
    if not n: return None
    z=1.959963984540054; p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0,c-r),min(1,c+r)]
def metric(rows):
    chosen=[x for x in rows if x["prediction"] is not None]; good=sum(x["prediction"]==x["gold_label"] for x in chosen)
    return {"instances":len(rows),"selected":len(chosen),"abstained":len(rows)-len(chosen),
      "coverage":len(chosen)/len(rows) if rows else None,"correct":good,"incorrect":len(chosen)-good,
      "selective_accuracy":good/len(chosen) if chosen else None,
      "all_instance_accuracy_abstentions_wrong":good/len(rows) if rows else None,"wilson_95":wilson(good,len(chosen))}
def group(rows,key):
    d=defaultdict(list)
    for x in rows: d[str(x.get(key,"unknown"))].append(x)
    return {k:metric(v) for k,v in sorted(d.items())}
def mcnemar(a,b):
    if [x["id"] for x in a]!=[x["id"] for x in b]: raise ValueError("paired IDs differ")
    left=right=0
    for x,y in zip(a,b):
        xc=x["prediction"]==x["gold_label"]; yc=y["prediction"]==y["gold_label"]
        left+=xc and not yc; right+=yc and not xc
    n=left+right
    p=1.0 if not n else min(1.0,2*sum(math.comb(n,k) for k in range(min(left,right)+1))/(2**n))
    return {"system_only_correct":left,"baseline_only_correct":right,"discordant":n,"exact_two_sided_p":p}
def evaluate(benchmark,predictions,output,seed):
    b=[json.loads(x) for x in Path(benchmark).read_text().splitlines() if x.strip()]
    ps=[json.loads(x) for x in Path(predictions).read_text().splitlines() if x.strip()]
    by={x["id"]:x for x in ps}
    if len(by)!=len(ps) or set(by)!={x["id"] for x in b}: raise ValueError("prediction IDs must match benchmark exactly")
    system=[]; random=[]
    for x in b:
        pred=by[x["id"]].get("prediction")
        if pred is not None and pred not in x["candidate_labels"]: raise ValueError("prediction outside candidate set")
        system.append({**x,"prediction":pred})
        idx=int.from_bytes(hashlib.sha256(f"{seed}\0{x['id']}".encode()).digest()[:8],"big")%len(x["candidate_labels"])
        random.append({**x,"prediction":x["candidate_labels"][idx]})
    report={"format":"KC-LEXSEM-EVALUATION-REPORT","version":"1.0.0","seed":seed,
      "benchmark_sha256":hashlib.sha256(Path(benchmark).read_bytes()).hexdigest(),
      "predictions_sha256":hashlib.sha256(Path(predictions).read_bytes()).hexdigest(),
      "system":{"overall":metric(system),**{f"by_{k}":group(system,k) for k in ("source_id","domain","ambiguity","length_bucket","split")}},
      "random_candidate_baseline":{"overall":metric(random),**{f"by_{k}":group(random,k) for k in ("source_id","domain","ambiguity","length_bucket","split")}},
      "paired_system_vs_random":mcnemar(system,random),
      "limitations":["Random baseline is uniform over the supplied candidate set.","Weak labels are not independent human gold.","Paired p-value is unadjusted and does not correct for multiple comparisons."]}
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--benchmark",required=True); p.add_argument("--predictions",required=True); p.add_argument("--output",required=True); p.add_argument("--seed",type=int,default=20261231); a=p.parse_args()
    r=evaluate(a.benchmark,a.predictions,a.output,a.seed); print(json.dumps(r["system"]["overall"],indent=2))
