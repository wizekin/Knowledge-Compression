from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT / 'development' / 'development_sentences.json'
DEFAULT_OUT = ROOT / 'output'

# Experimental generalized frame patterns. These are development rules, not a
# validated English grammar. The Phase 0.3D sentences are now development data
# because their structures have been inspected to design these frames.
FRAMES: list[tuple[str, re.Pattern[str], str, dict[str, str]]] = [
 ('TRANSPORTED_TO', re.compile(r'(?P<subject>They|It|Hydrogen|renewable hydrogen) are transported through a (?P<mode>pipeline network) spanning (?:around|approximately|about) (?P<distance>\d+(?:\.\d+)?) (?P<distance_unit>kilometres|kilometers|km).*? to (?P<destination>[^,.;]+)', re.I), 'TRANSPORTED_TO', {'subject':'subject','mode':'transport_mode','destination':'destination','distance':'distance','distance_unit':'distance_unit'}),
 ('SCHEDULED_OPERATION_CAPACITY', re.compile(r'From (?P<time>\d{4}), the (?P<subject>entire plant|plant|facility) is scheduled to operate at a capacity of (?P<quantity>\d+(?:\.\d+)?)\s*(?P<unit>megawatts|MW)', re.I), 'SCHEDULED_TO_OPERATE_AT_CAPACITY', {'subject':'subject','time':'time','quantity':'quantity','unit':'unit'}),
 ('BEGIN_STORAGE_ACTIVITY', re.compile(r'At the end of (?P<time>\d{4}), (?P<actor>[^,]+?) will begin (?P<action>filling) the (?P<object>[^.]+?storage facility)', re.I), 'BEGIN_ACTIVITY', {'actor':'actor','action':'action','object':'object','time':'time','modality':'will'}),
 ('SCHEDULED_START_OPERATIONS', re.compile(r'The (?P<subject>facility|plant|system) is scheduled to start operations in (?P<time>mid-\d{4}|early-\d{4}|late-\d{4}|\d{4})', re.I), 'SCHEDULED_TO_START_OPERATIONS', {'subject':'subject','time':'time','modality':'scheduled'}),
 ('CONVERT_PIPELINE_BETWEEN', re.compile(r'(?:To connect [^,]+, )?(?P<actor>[^,]+?) are also converting an existing pipeline between (?P<origin>[^,]+?) and (?P<destination>[^,]+?) to carry (?P<commodity>hydrogen) by (?P<time>\d{4})', re.I), 'CONVERTING_PIPELINE', {'actor':'actor','origin':'origin','destination':'destination','commodity':'commodity','time':'time','temporal_status':'ongoing_or_planned'}),
 ('COMPLETED_PIPELINE_LINK', re.compile(r'A further pipeline linking (?P<origin>.+?) with (?P<destination>.+?) has already been completed', re.I), 'PIPELINE_COMPLETED', {'origin':'origin','destination':'destination','temporal_status':'completed'}),
 ('BUILD_PIPELINE_FROM_TO', re.compile(r'(?P<actor>[^.]+?) will build a new pipeline from (?P<origin>.+?) to (?P<destination>.+?) to connect (?P<object>.+)', re.I), 'WILL_BUILD_PIPELINE', {'actor':'actor','origin':'origin','destination':'destination','object':'object','modality':'will'}),
 ('CONNECTION_VIA_PIPELINES', re.compile(r'connect (?P<object>[^.]+?) via existing gas pipelines', re.I), 'CONNECT_VIA_EXISTING_PIPELINES', {'object':'object','infrastructure':'existing gas pipelines'}),
 ('PLANT_STAGED_CAPACITY', re.compile(r'The plant will be built in (?P<stages>\w+) stages with a total capacity of (?P<quantity>\d+(?:\.\d+)?)\s*(?P<unit>megawatts|MW)', re.I), 'PLANT_BUILT_IN_STAGES', {'subject':'plant','stages':'stages','quantity':'quantity','unit':'unit','modality':'will'}),
 ('PRODUCTION_RATE', re.compile(r'At full capacity, the plant will produce (?P<quantity>\d+(?:\.\d+)?) (?P<unit>tonnes|tons) of (?P<object>.+?) per (?P<period>hour|day|year)', re.I), 'PRODUCES_PER_TIME', {'subject':'plant','quantity':'quantity','unit':'unit','object':'object','period':'period','condition':'at_full_capacity','modality':'will'}),
 ('ROUTE_COMPOSITION', re.compile(r'The total route comprises more than (?P<total>\d+(?:\.\d+)?) (?P<unit>kilometers|kilometres|km) of operational pipeline, (?P<converted>\d+(?:\.\d+)?) (?P<unit2>kilometers|kilometres|km) of which were converted from an existing natural gas pipeline to hydrogen, (?P<new>\d+(?:\.\d+)?) (?P<unit3>kilometers|kilometres|km) were newly constructed', re.I), 'ROUTE_HAS_COMPONENTS', {'total':'total_route_distance','converted':'converted_distance','new':'newly_constructed_distance','unit':'distance_unit'}),
 ('ANNUAL_TRANSPORT_LIMIT', re.compile(r'enables the transport of up to (?P<quantity>[\d,]+(?:\.\d+)?) (?P<unit>tons|tonnes) of (?P<object>hydrogen) per (?P<period>year)', re.I), 'ENABLES_TRANSPORT_UP_TO', {'quantity':'quantity','unit':'unit','object':'object','period':'period','quantity_operator':'up_to'}),
 ('PIPELINE_ENTERED_OPERATION', re.compile(r'In (?P<time>[^,]+), (?P<quantity>[\d,]+(?:\.\d+)?)\s*(?P<unit>km|kilometers|kilometres) of (?P<object>hydrogen pipeline) went into operation', re.I), 'PIPELINE_ENTERED_OPERATION', {'time':'time','quantity':'quantity','unit':'unit','object':'object'}),
 ('EXISTING_ROUTE_CONVERSION', re.compile(r'Of the approximately (?P<total>\d+(?:\.\d+)?)[- ](?P<unit>kilometre|kilometer|km) route, (?P<existing>\d+(?:\.\d+)?)\s*(?P<unit2>kilometres|kilometers|km) are existing pipelines currently transporting natural gas, which will be converted for hydrogen transport', re.I), 'ROUTE_CONVERSION_PLAN', {'total':'route_distance','existing':'existing_pipeline_distance','unit':'distance_unit','modality':'will'}),
]

def extract_one(item: dict[str, Any]) -> dict[str, Any]:
    sid, sentence = str(item.get('id','UNKNOWN')), str(item.get('text',''))
    base = {'id':sid,'sentence':sentence,'status':'UNSUPPORTED','frame_id':None,'proposition':{'predicate':None,'slots':{}},'evidence':[], 'limitations':[]}
    for frame_id, pattern, predicate, mapping in FRAMES:
        m = pattern.search(sentence)
        if not m: continue
        slots: dict[str, Any] = {}
        evidence=[]
        gd=m.groupdict()
        for group, value in gd.items():
            if value is None: continue
            target=mapping.get(group,group)
            slots[target]=value.strip()
            a,b=m.span(group)
            evidence.append({'slot':target,'text':sentence[a:b],'start':a,'end':b})
        # Only safe surface normalizations; no hidden referent resolution.
        for key in ('quantity','distance','total_route_distance','converted_distance','newly_constructed_distance','route_distance','existing_pipeline_distance'):
            if key in slots:
                slots[key]=float(slots[key].replace(',','')) if '.' in slots[key] else int(slots[key].replace(',',''))
        if 'time' in slots and re.fullmatch(r'\d{4}', str(slots['time'])):
            slots['time']={'text':slots['time'],'kind':'year'}
        base.update({'status':'CANDIDATE_MATCH','frame_id':frame_id,'proposition':{'predicate':predicate,'slots':slots},'evidence':evidence})
        base['limitations']=['Experimental surface-frame match only; field completeness and semantic correctness are not independently validated.','Pronouns and omitted arguments are not resolved from surrounding context.','A matched pattern does not establish factual truth or source support.']
        return base
    base['limitations']=['No experimental frame matched; abstained rather than guessing.']
    return base

def run(input_path: Path, output_dir: Path) -> dict[str, Any]:
    raw=input_path.read_bytes(); items=json.loads(raw)
    if not isinstance(items,list): raise ValueError('Input must be a JSON array.')
    preds=[extract_one(x) for x in items]
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/'predictions.json').write_text(json.dumps(preds,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    counts={}
    by_frame={}
    for p in preds:
        counts[p['status']]=counts.get(p['status'],0)+1
        if p['frame_id']: by_frame[p['frame_id']]=by_frame.get(p['frame_id'],0)+1
    summary={'phase':'0.3E','mode':'development_only','input_file':input_path.name,'input_sha256':hashlib.sha256(raw).hexdigest(),'sentences':len(items),'status_counts':counts,'frame_count':len(FRAMES),'matched_frame_counts':by_frame,'gold_annotations_read':False,'accuracy_scored':False,'independent_validation':False,'interpretation':'Development coverage only. The Phase 0.3D corpus has been used to design these frames and is no longer a held-out test set.'}
    (output_dir/'run_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    unsupported=[{'id':p['id'],'sentence':p['sentence']} for p in preds if p['status']=='UNSUPPORTED']
    (output_dir/'unsupported.json').write_text(json.dumps(unsupported,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return summary

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--input',type=Path,default=DEFAULT_INPUT); ap.add_argument('--output',type=Path,default=DEFAULT_OUT); args=ap.parse_args(); print(json.dumps(run(args.input,args.output),indent=2))
