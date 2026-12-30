from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DEFAULT_INPUT=ROOT/'blind'/'heldout_sentences.json'
DEFAULT_OUT=ROOT/'output'
PHASE03C=ROOT.parent/'Phase_0_3C'
sys.path.insert(0,str(PHASE03C))
import run_phase03c

def run(input_path:Path, output_dir:Path):
    raw=input_path.read_bytes(); items=json.loads(raw)
    if not isinstance(items,list): raise ValueError('Blind input must be a JSON array.')
    predictions=[run_phase03c.extract_one(x) for x in items]
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/'predictions.json').write_text(json.dumps(predictions,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    counts={}
    for p in predictions: counts[p['status']]=counts.get(p['status'],0)+1
    summary={'phase':'0.3D','purpose':'held-out generalization probe of the unchanged Phase 0.3C extractor','extractor':'Phase 0.3C deterministic rules; no rule changes in this run','input_file':input_path.name,'input_sha256':hashlib.sha256(raw).hexdigest(),'sentences':len(items),'status_counts':counts,'gold_annotations_read':False,'source_manifest_read':False,'human_gold_available':False,'accuracy_scored':False,'interpretation':'Coverage/abstention diagnostic only; not an accuracy or semantic-understanding score.'}
    (output_dir/'run_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    return summary
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=DEFAULT_INPUT); p.add_argument('--output',type=Path,default=DEFAULT_OUT); a=p.parse_args(); print(json.dumps(run(a.input,a.output),indent=2))
