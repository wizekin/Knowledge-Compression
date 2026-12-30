from __future__ import annotations
import argparse, hashlib, json, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

FIELDS = ('predicate', 'slot')
def sha(path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()
def norm(v):
    if v is None: return None
    if isinstance(v, bool): return v
    if isinstance(v, (int,float)): return v
    if isinstance(v, list): return tuple(norm(x) for x in v)
    if isinstance(v, dict): return tuple(sorted((str(k),norm(x)) for k,x in v.items()))
    return ' '.join(unicodedata.normalize('NFC',str(v)).split()).casefold()
def load(path): return json.loads(path.read_text(encoding='utf-8'))
def validate_annotation(doc, sentences, label):
    if doc.get('annotation_status') != 'FROZEN_INDEPENDENT':
        raise ValueError(f'{label}: annotation_status must be FROZEN_INDEPENDENT')
    if doc.get('independent_of_extractor') is not True or doc.get('predictions_seen') is not False or doc.get('rules_seen') is not False:
        raise ValueError(f'{label}: independence declarations are incomplete or invalid')
    if doc.get('source_sha256') != sha(sentences): raise ValueError(f'{label}: source SHA-256 mismatch')
    rows=doc.get('sentences')
    if not isinstance(rows,list): raise ValueError(f'{label}: sentences must be a list')
    source_rows=load(sentences)
    expected={x['id'] for x in source_rows}; got={x.get('id') for x in rows}
    if expected != got: raise ValueError(f'{label}: sentence IDs do not exactly match source corpus')
    source_by_id={x['id']:x['text'] for x in source_rows}
    if len(got) != len(rows): raise ValueError(f'{label}: duplicate sentence IDs')
    if not doc.get('annotator_id') or str(doc.get('annotator_id')).startswith('FILL_IN_'):
        raise ValueError(f'{label}: annotator_id must be completed')
    for row in rows:
        if row.get('text') != source_by_id[row['id']]: raise ValueError(f'{label}: sentence text changed for {row["id"]}')
        if row.get('annotation_status') not in ('ANNOTATED','ADJUDICATED'):
            raise ValueError(f'{label}: {row.get("id")} is not complete')
        units=row.get('proposition_units')
        if not isinstance(units,list) or not units: raise ValueError(f'{label}: {row.get("id")} needs at least one proposition unit (use an explicit NONE only if truly no proposition)')
        for i,u in enumerate(units):
            if not isinstance(u.get('predicate'),str) or not u['predicate'].strip(): raise ValueError(f'{label}: {row.get("id")} unit {i} missing predicate')
            if not isinstance(u.get('slots',{}),dict): raise ValueError(f'{label}: slots must be an object')
    return rows

def flatten_gold(rows):
    slots=Counter(); props=Counter()
    for row in rows:
        sid=row['id']
        for unit in row['proposition_units']:
            pred=norm(unit['predicate']); slot_items=[]
            for k,v in unit.get('slots',{}).items():
                if v is None: continue
                nv=norm(v); slots[(sid,pred,str(k),json.dumps(nv,ensure_ascii=False,sort_keys=True))]+=1
                slot_items.append((str(k),json.dumps(nv,ensure_ascii=False,sort_keys=True)))
            props[(sid,pred,tuple(sorted(slot_items)))]+=1
    return slots,props

def flatten_predictions(preds):
    slots=Counter(); props=Counter()
    for p in preds:
        if p.get('status') != 'CANDIDATE_MATCH': continue
        sid=p['id']; pr=p.get('proposition') or {}; pred=norm(pr.get('predicate')); slot_items=[]
        for k,v in (pr.get('slots') or {}).items():
            if v is None: continue
            nv=norm(v); slots[(sid,pred,str(k),json.dumps(nv,ensure_ascii=False,sort_keys=True))]+=1
            slot_items.append((str(k),json.dumps(nv,ensure_ascii=False,sort_keys=True)))
        props[(sid,pred,tuple(sorted(slot_items)))]+=1
    return slots,props

def metrics(gold:Counter,pred:Counter):
    gold=Counter(gold); pred=Counter(pred)
    tp=sum((gold & pred).values()); fp=sum((pred-gold).values()); fn=sum((gold-pred).values())
    precision=tp/(tp+fp) if tp+fp else (1.0 if not fn else 0.0)
    recall=tp/(tp+fn) if tp+fn else (1.0 if not fp else 0.0)
    f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
    return {'true_positive':tp,'false_positive':fp,'false_negative':fn,'precision':precision,'recall':recall,'f1':f1}

def score(pred_path, sentences_path, a_path, b_path, gold_path, out_path):
    a=load(a_path); b=load(b_path); gold=load(gold_path)
    a_rows=validate_annotation(a,sentences_path,'annotator A'); b_rows=validate_annotation(b,sentences_path,'annotator B')
    if a.get('annotator_id')==b.get('annotator_id'): raise ValueError('Annotator identifiers must differ')
    if gold.get('annotation_status')!='FROZEN_INDEPENDENT': raise ValueError('Adjudicated gold must be FROZEN_INDEPENDENT')
    if gold.get('source_sha256')!=sha(sentences_path): raise ValueError('Adjudicated gold source SHA-256 mismatch')
    if gold.get('annotator_a_file_sha256')!=sha(a_path) or gold.get('annotator_b_file_sha256')!=sha(b_path): raise ValueError('Frozen annotator file hashes do not match adjudication record')
    if gold.get('predictions_unseen_until_adjudication_frozen') is not True: raise ValueError('Gold must be frozen before predictions are revealed')
    gold_rows=gold.get('sentences',[])
    # Reuse the structural validator after adapting adjudication's status vocabulary.
    check=dict(gold); check['annotation_status']='FROZEN_INDEPENDENT'; check['annotator_id']=gold.get('adjudicator_id'); check['independent_of_extractor']=True; check['predictions_seen']=False; check['rules_seen']=False
    for r in check.get('sentences',[]):
        if r.get('annotation_status')=='ADJUDICATED': r['annotation_status']='ANNOTATED'
    g_rows=validate_annotation(check,sentences_path,'adjudicated gold')
    preds=load(pred_path)
    expected_ids={x['id'] for x in load(sentences_path)}
    if {x.get('id') for x in preds} != expected_ids: raise ValueError('Prediction IDs do not match the source corpus')
    gs,gp=flatten_gold(g_rows); ps,pp=flatten_predictions(preds)
    # Field-level scores plus a breakdown by field name.
    by_field={}
    for field in sorted({x[2] for x in gs}|{x[2] for x in ps}):
        by_field[field]=metrics(Counter({k:v for k,v in gs.items() if k[2]==field}),Counter({k:v for k,v in ps.items() if k[2]==field}))
    report={'phase':'0.3F','evaluation_status':'SCORED_DEVELOPMENT_SET_ONLY','dataset_id':gold.get('dataset_id'),'source_sha256':sha(sentences_path),'predictions_sha256':sha(pred_path),'annotator_a_sha256':sha(a_path),'annotator_b_sha256':sha(b_path),'adjudicated_gold_sha256':sha(gold_path),'sentence_count':len(expected_ids),'candidate_match_count':sum(1 for p in preds if p.get('status')=='CANDIDATE_MATCH'),'unsupported_count':sum(1 for p in preds if p.get('status')=='UNSUPPORTED'),'slot_metrics':metrics(gs,ps),'slot_metrics_by_field':by_field,'exact_proposition_metrics':metrics(gp,pp),'inter_annotator_agreement':{'slot_set_f1':metrics(*[flatten_gold(rows)[0] for rows in (a_rows,b_rows)])['f1'],'proposition_set_f1':metrics(flatten_gold(a_rows)[1],flatten_gold(b_rows)[1])['f1'],'chance_corrected':False},'limitations':['This corpus was used during Phase 0.3E rule development; scores are development-set results, not held-out generalization.','Exact canonical-label/value matching is strict; annotation normalization policy affects scores.','Inter-annotator F1 is set agreement, not Cohen kappa and not chance-corrected.','This scoring process cannot independently verify that annotators actually remained blind; it checks declarations and file hashes.','A correct literal extraction does not establish that the source claim is factually true.'],'natural_image_encoding_demonstrated':False}
    out_path.parent.mkdir(parents=True,exist_ok=True); out_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); return report

if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Score Phase 0.3E outputs against independently annotated and frozen gold.')
    ap.add_argument('--predictions',required=True,type=Path)
    ap.add_argument('--sentences',required=True,type=Path)
    ap.add_argument('--annotator-a',dest='annotator_a',required=True,type=Path)
    ap.add_argument('--annotator-b',dest='annotator_b',required=True,type=Path)
    ap.add_argument('--gold',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    x=ap.parse_args(); print(json.dumps(score(x.predictions,x.sentences,x.annotator_a,x.annotator_b,x.gold,x.out),indent=2))
