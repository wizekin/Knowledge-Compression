from __future__ import annotations
import argparse,json
from pathlib import Path
FIELDS=['actor','subject','predicate','objects','location','origin','destination','quantity','unit','time','modality','polarity','attribution','scope','temporal_status']
def main():
 p=argparse.ArgumentParser(description='Score Phase 0.3D only after independent gold annotations are frozen.')
 p.add_argument('--gold',type=Path,default=Path(__file__).parent/'annotations'/'gold_annotations.json')
 p.add_argument('--predictions',type=Path,default=Path(__file__).parent/'output'/'predictions.json')
 p.add_argument('--out',type=Path,default=Path(__file__).parent/'output'/'evaluation.json')
 a=p.parse_args()
 if not a.gold.exists(): raise SystemExit(f'Gold file missing: {a.gold}')
 gold=json.loads(a.gold.read_text(encoding='utf8'))
 if gold.get('annotation_status')!='FROZEN_INDEPENDENT': raise SystemExit('STOP: gold annotation file must have annotation_status="FROZEN_INDEPENDENT" after independent annotation and adjudication.')
 preds=json.loads(a.predictions.read_text(encoding='utf8'))
 goldmap={x['id']:x for x in gold['sentences']}
 if set(goldmap)!={x['id'] for x in preds}: raise SystemExit('Gold/prediction IDs do not match exactly.')
 totals={f:{'correct':0,'incorrect':0,'unscorable':0} for f in FIELDS}; exact={'correct':0,'incorrect':0,'unscorable':0}
 for pred in preds:
  g=goldmap[pred['id']]
  if g.get('annotation_status')!='ANNOTATED': raise SystemExit(f"STOP: {pred['id']} is not independently annotated.")
  # Gold may contain multiple proposition units. Exact proposition matching requires one
  # normalized proposition in gold; multi-proposition cases are scored slot-wise only.
  units=g.get('proposition_units',[])
  if len(units)!=1:
   exact['unscorable']+=1
   for f in FIELDS: totals[f]['unscorable']+=1
   continue
  expected=units[0]
  actual=pred.get('proposition',{}).get('slots',{})
  same=pred.get('status')=='EXTRACTED' and pred.get('proposition',{}).get('predicate')==expected.get('predicate') and all(actual.get(f)==expected.get(f) for f in FIELDS if f in expected)
  exact['correct' if same else 'incorrect']+=1
  for f in FIELDS:
   if f not in expected: totals[f]['unscorable']+=1; continue
   got=pred.get('proposition',{}).get('predicate') if f=='predicate' else actual.get(f)
   totals[f]['correct' if got==expected[f] else 'incorrect']+=1
 report={'phase':'0.3D','gold_annotation_status':gold['annotation_status'],'sentences':len(preds),'slot_scores':totals,'single_proposition_exact_match':exact,'warning':'This scorer is a first-pass exact-value scorer. Multi-proposition sentences and normalization disagreements require adjudication; report precision/recall/F1 per slot in a later version.'}
 a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
