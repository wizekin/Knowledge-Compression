import json, hashlib, subprocess, sys, shutil, struct, math, lzma
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
base=json.loads((ROOT/'capsule.json').read_text(encoding='utf-8'))
# Add the fourth source as a distinct, sector-association source. Its page has no visible publication date.
excerpt=("FNB Gas describes GET H2 as a joint project of bp, Evonik, Nowega, OGE, Thyssengas and RWE. "
"It describes a 300 MW electrolysis plant connected to industrial customers over an approximately 130 km network from Lingen to Gelsenkirchen, with a cavern storage facility at Gronau-Epe. "
"It also describes planned network extensions: Dorsten-Marl, Dorsten-Hamborn for Duisburg steelworks, conversion of a Thyssengas pipeline to Vlieghuis and the Dutch HYNETWORK, and a later connection to Salzgitter. "
"The page states that the overall project has potential to reduce CO2 emissions by up to 16 million tonnes by 2030.")
source={
 "id":"S004", "publisher":"FNB Gas e.V.", "publisher_type":"industry_association_for_german_gas_transmission_system_operators",
 "title":"GET H2 Nukleus — Integrated hydrogen project in Lower Saxony and NRW",
 "url":"https://fnb-gas.de/en/h2-projects/get-h2-nucleus/", "publication_date":None,
 "accessed_date":"2026-12-28", "source_role":"transmission_network_and_project_infrastructure_overview",
 "relationship_to_project":"Sector association describing a project built by transmission-system operators and project partners; a distinct publisher, but not an independent regulator or audit.",
 "capture_scope":"selected_evidence_excerpt_and_claim_locators_only",
 "locator_scope":"web_page_line_ranges", "captured_excerpt":excerpt,
 "capture_note":"The page does not expose a publication date; ©2021 footer is not treated as a publication date. Its planned milestones are preserved as plans, not asserted as completed. The page may be maintained; access date is recorded.",
 "evidence_notes_sha256":hashlib.sha256(excerpt.encode()).hexdigest()
}
base['sources'].append(source)
# Stable IDs for genuinely new entities; existing concepts are reused by label.
new_concepts=[
 ('E039','bp','organisation'),('E040','Thyssengas','organisation'),('E041','Gelsenkirchen','location'),
 ('E042','Hydrogen cavern storage facility','infrastructure'),('E043','Gronau-Epe','location'),
 ('E044','Dorsten','location'),('E045','Hamborn','location'),('E046','Duisburg steelworks','industrial_facility'),
 ('E047','Vlieghuis','import_point'),('E048','HYNETWORK (Dutch hydrogen network)','hydrogen_network'),
 ('E049','Salzgitter AG','organisation'),('E050','up to 16 million tonnes CO2','quantity'),('E051','2030','date'),('E052','approximately 130 km','distance'),('E053','conversion of existing gas pipelines','connection_method'),('E054','OGE and Nowega (joint operators)','organisation_group'),('E055','OGE and Thyssengas (joint operators)','organisation_group')]
existing_labels={c['label'].casefold() for c in base['concepts']}
for cid,label,kind in new_concepts:
 if label.casefold() not in existing_labels:
  base['concepts'].append({'id':cid,'label':label,'kind':kind})
# New reusable predicate definitions.
new_preds=[
 ('P022','PROJECT_PARTNER',['project','partner']),
 ('P023','NETWORK_SPANS',['network','origin','destination','distance']),
 ('P024','PROJECT_INCLUDES_STORAGE',['project','facility','location']),
 ('P025','PLANS_PIPELINE_CONNECTION',['operator','origin','destination','deadline']),
 ('P026','PIPELINE_CONNECTS_TO_IMPORT_NETWORK',['operator','import_point','foreign_network']),
 ('P027','PLANNED_NETWORK_CONNECTION_FOR',['company','network','connection_mode']),
 ('P028','HAS_EMISSIONS_REDUCTION_POTENTIAL',['project','amount','deadline'])]
for pid,label,roles in new_preds:
 base['predicates'].append({'id':pid,'label':label,'ordered_roles':roles})
# Candidate propositions curated from S004. These are not claimed to be machine-extracted.
new_claims=[]
def add(cid,pid,args,gloss,qualifiers=None):
 new_claims.append({'id':cid,'context_id':'CTX001','predicate':pid,'arguments':args,'qualifiers':qualifiers or {},'evidence_ids':[],'human_gloss':gloss})
# One exact structural overlap with existing claim CL023 (300 MW total capacity).
# Attach evidence to the existing claim rather than creating a duplicate.
# New partner facts.
for i,(cid,partner,label) in enumerate([
 ('CL028','E039','bp'),('CL029','E012','Evonik'),('CL030','E009','Nowega'),
 ('CL031','E010','OGE'),('CL032','E040','Thyssengas'),('CL033','E002','RWE Generation SE')], start=1):
 add(cid,'P022',{'project':'E001','partner':partner},f'{label} is named as a GET H2 project partner.',{'source_scope':'FNB Gas project overview'})
add('CL034','P023',{'network':'E008','origin':'E003','destination':'E041','distance':'E052'},
    'FNB Gas describes an approximately 130 km hydrogen network from Lingen to Gelsenkirchen.',
    {'distance_is_approximate':True,'route_scope':'Lingen to Gelsenkirchen','source_scope':'FNB Gas project overview'})
add('CL035','P024',{'project':'E001','facility':'E042','location':'E043'},
    'The GET H2 infrastructure plan includes a cavern storage facility at Gronau-Epe.',
    {'status':'planned / being built at the time described by the page','site_basis':'existing storage field'})
add('CL036','P025',{'operator':'E054','origin':'E044','destination':'E004','deadline':'E038'},
    'OGE and Nowega are named jointly as the operators planning a new pipeline connection from Dorsten to Marl by 2027.',
    {'status':'planned in source wording','deadline':'by 2027'})
add('CL037','P025',{'operator':'E055','origin':'E044','destination':'E045','deadline':'E038'},
    'OGE and Thyssengas are named jointly as the operators planning a pipeline from Dorsten to Hamborn to connect the Duisburg steelworks.',
    {'status':'planned in source wording','purpose':'connect Duisburg steelworks','purpose_concept':'E046','deadline':'by 2027'})
add('CL038','P026',{'operator':'E040','import_point':'E047','foreign_network':'E048'},
    'A Thyssengas pipeline conversion is described as connecting the project infrastructure to the Vlieghuis import point and the Dutch HYNETWORK.',
    {'status':'planned / future connection in source wording','method':'conversion of an existing natural-gas pipeline'})
add('CL039','P027',{'company':'E049','network':'E008','connection_mode':'E053'},
    'A later project step is described as connecting Salzgitter AG using existing gas pipelines converted for hydrogen transport.',
    {'status':'planned future step'})
add('CL040','P028',{'project':'E001','amount':'E050','deadline':'E051'},
    'FNB Gas states that the overall GET H2 project has potential to reduce CO2 emissions by up to 16 million tonnes by 2030.',
    {'epistemic_status':'potential, not measured outcome','scope':'overall GET H2 project, not solely the Lingen-to-Marl segment'})
# Deterministic candidate dedup: compare predicate + canonical argument mapping, ignoring evidence/wording.
def key(c):
 # Include the semantic scope qualifier that distinguishes the 300 MW total
 # capacity claim from the time-qualified 2027 project claim.
 return (c['predicate'], tuple(sorted(c['arguments'].items())), c.get('qualifiers', {}).get('capacity_scope'))
existing={key(c):c for c in base['claims']}
overlap_candidate={'id':'CANDIDATE_300MW','predicate':'P016','arguments':{'capacity':'E032','project':'E001'},'qualifiers':{'capacity_scope':'total planned plant capacity'},'human_gloss':'GET H2 Nukleus has a total planned capacity of 300 MW.'}
matched=[]
if key(overlap_candidate) in existing:
 matched.append({'candidate_id':overlap_candidate['id'],'existing_claim_id':existing[key(overlap_candidate)]['id']})
else:
 new_claims.insert(0,overlap_candidate)
# Add source evidence for the overlapping 300 MW proposition.
base['evidence_excerpts'].append({'id':'S004_EX1','source_id':'S004','locator':'lines 17-19','kind':'paraphrase','text':'FNB Gas identifies the GET H2 partners and describes the connection of production from a 300 MW electrolysis plant with industrial customers; the approximately 130 km network runs from Lingen to Gelsenkirchen. It also states that a cavern storage facility at Gronau-Epe will be connected.'})
base['evidence_excerpts'].append({'id':'S004_EX2','source_id':'S004','locator':'lines 20-21','kind':'paraphrase','text':'FNB Gas describes planned pipeline connections from Dorsten to Marl and Hamborn, conversion of an existing Thyssengas pipeline to Vlieghuis and the Dutch HYNETWORK, a later connection to Salzgitter, and potential CO2 reductions of up to 16 million tonnes by 2030.'})
base['evidence'].append({'id':'EV012','source_id':'S004','excerpt_id':'S004_EX1','locator':'lines 17-19','stance':'supports'})
existing[key(next(c for c in base['claims'] if c['id']=='CL023'))]['evidence_ids'].append('EV012')
# Add evidence for each genuinely new claim; all are from the same source locator, with stance retained separately.
for idx,c in enumerate(new_claims,start=13):
 evid=f'EV{idx:03d}'
 c['evidence_ids'].append(evid)
 later = c['id'] in {'CL036','CL037','CL038','CL039','CL040'}
 excerpt_id = 'S004_EX2' if later else 'S004_EX1'
 locator = 'lines 20-21' if later else 'lines 17-19'
 base['evidence'].append({'id':evid,'source_id':'S004','excerpt_id':excerpt_id,'locator':locator,'stance':'supports'})

# Every source digest covers the exact ordered evidence-excerpt bundle used by
# its provenance records, not merely the source's prose summary.
for source_row in base['sources']:
 rel=[e for e in base['evidence_excerpts'] if e['source_id']==source_row['id']]
 source_row['evidence_notes_sha256']=hashlib.sha256(
  json.dumps(rel,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
 ).hexdigest()

# Append only candidates that do not match an existing structured proposition.
added=[]
for c in new_claims:
 if key(c) in existing:
  matched.append({'candidate_id':c['id'],'existing_claim_id':existing[key(c)]['id']})
 else:
  added.append(c); existing[key(c)]=c
base['claims'].extend(added)
# Update context provenance and claim list.
ctx=base['contexts'][0]
ctx['source_ids'].append('S004')
ctx['claim_ids'].extend(c['id'] for c in added)
ctx['temporal_scope'] += '; FNB Gas page accessed 2026-12-28 (publication date not stated; future milestones retained as plans)'
# Record integration methodology explicitly.
base.setdefault('design_notes',[]).append('Phase 0.2: S004 from FNB Gas was added incrementally. A deterministic structural key (predicate ID + ordered argument-role/value pairs) matched the 300 MW capacity candidate to existing CL023; new partner/infrastructure claims were appended without overwriting prior records. Candidate propositions were curated by a human from source lines, not automatically extracted from raw prose.')
# Save.
(ROOT/'capsule_phase02.json').write_text(json.dumps(base,ensure_ascii=False,indent=2,sort_keys=True),encoding='utf-8')
# Generate a fair readable baseline carrying the same source metadata, registries, context, evidence and claims.
lines=['KNOWLEDGE COMPRESSION PHASE 0.2 — PLAIN-LANGUAGE BASELINE',
       'Subject: GET H2 Nukleus and related GET H2 infrastructure',
       'Scope: same reviewed source records, concept and predicate registries, context, claims, qualifiers and evidence locators as the Knowledge Capsule.','']
for s in base['sources']:
 lines += [f"SOURCE {s['id']}: {s['title']}",f"Publisher: {s['publisher']}",f"Publication date: {s.get('publication_date') or 'not stated'}",f"Accessed: {s.get('accessed_date','not recorded')}",f"URL: {s['url']}",f"Role: {s['source_role']}",f"Project relationship: {s['relationship_to_project']}",f"Capture scope: {s['capture_scope']}",f"Evidence-note SHA-256 (not source snapshot hash): {s['evidence_notes_sha256']}",""]
lines += ['CONCEPT REGISTRY']
for c in base['concepts']: lines.append(f"{c['id']} [{c['kind']}]: {c['label']}")
lines += ['', 'PREDICATE DEFINITIONS (role order is significant)']
for p in base['predicates']: lines.append(f"{p['id']} {p['label']} ({', '.join(p['ordered_roles'])})")
lines += ['', 'EVIDENCE EXCERPTS']
for ex in base['evidence_excerpts']: lines.append(f"{ex['id']} {ex['source_id']} {ex['locator']}: {ex['text']}")
lines += ['', 'CONTEXTS']
for ctx in base['contexts']: lines.append(f"{ctx['id']} [{ctx['kind']}]: {ctx['label']}; time={ctx['temporal_scope']}; sources={', '.join(ctx['source_ids'])}; claims={', '.join(ctx['claim_ids'])}; purpose={ctx['purpose']}")
lines += ['', 'CLAIMS']
concept_labels={c['id']:f"{c['label']} [{c['id']}]" for c in base['concepts']}
pred_labels={p['id']:p['label'] for p in base['predicates']}
evidence_by_id={e['id']:e for e in base['evidence']}
for c in base['claims']:
 evdesc='; '.join(f"{evidence_by_id[eid]['source_id']} {evidence_by_id[eid]['locator']}" for eid in c['evidence_ids'])
 argdesc='; '.join(f"{role}={concept_labels.get(value,str(value))}" for role,value in c['arguments'].items())
 q='; '.join(f"{k}={v}" for k,v in sorted(c['qualifiers'].items())) or 'none'
 lines.append(f"{c['id']} (context {c['context_id']}): {c['human_gloss']} [predicate {pred_labels[c['predicate']]} {c['predicate']}; arguments {argdesc}; qualifiers {q}; evidence {evdesc}].")
(ROOT/'plain_language_baseline_phase02.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
# Run numeric encoder and independent decoder.
subprocess.run([sys.executable,str(ROOT/'encode_phase0.py'),str(ROOT/'capsule_phase02.json'),str(ROOT/'capsule_phase02.kcnum')],check=True)
subprocess.run([sys.executable,str(ROOT/'decode_phase0.py'),str(ROOT/'capsule_phase02.kcnum'),str(ROOT/'decoded_phase02.json')],check=True)
orig=json.loads((ROOT/'capsule_phase02.json').read_text(encoding='utf-8'))
dec=json.loads((ROOT/'decoded_phase02.json').read_text(encoding='utf-8'))
canon=lambda x: json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
assert canon(orig)==canon(dec)
# Create direct data-bearing P4 PBM: one pixel per bit, raster byte-identical to KCNUM.
payload=(ROOT/'capsule_phase02.kcnum').read_bytes(); bits=len(payload)*8
width=8
height=bits//width
assert width*height==bits and width%8==0
header=f'P4\n{width} {height}\n'.encode('ascii')
(ROOT/'capsule_phase02_data.pbm').write_bytes(header+payload)
# Decode PBM independently, then decode extracted KCNUM independently.
pbm=(ROOT/'capsule_phase02_data.pbm').read_bytes()
assert pbm.startswith(b'P4\n')
head, raster=pbm.split(b'\n',2)[0:2],None
# Header is three newline-separated chunks; robustly parse exact two dimensions lines.
parts=pbm.split(b'\n',2); assert parts[0]==b'P4'
dims=parts[1].split(); w,h=map(int,dims); raster=parts[2]
assert len(raster)==w*h//8 and raster==payload
(ROOT/'capsule_phase02_from_pbm.kcnum').write_bytes(raster)
subprocess.run([sys.executable,str(ROOT/'decode_phase0.py'),str(ROOT/'capsule_phase02_from_pbm.kcnum'),str(ROOT/'decoded_from_pbm_phase02.json')],check=True)
frompbm=json.loads((ROOT/'decoded_from_pbm_phase02.json').read_text(encoding='utf-8'))
assert canon(orig)==canon(frompbm)
# Structural integrity checks.
concept_ids={x['id'] for x in dec['concepts']}; pred={x['id']:x for x in dec['predicates']}; src={x['id'] for x in dec['sources']}; ev={x['id']:x for x in dec['evidence']}; claimids={x['id'] for x in dec['claims']}
integrity={
 'all_claim_predicates_resolve':all(c['predicate'] in pred for c in dec['claims']),
 'all_argument_roles_match_predicate':all(set(c['arguments'])==set(pred[c['predicate']]['ordered_roles']) for c in dec['claims']),
 'all_argument_concepts_resolve':all((not isinstance(v,str)) or v in concept_ids for c in dec['claims'] for v in c['arguments'].values()),
 'all_evidence_ids_resolve':all(eid in ev for c in dec['claims'] for eid in c['evidence_ids']),
 'all_evidence_sources_resolve':all(e['source_id'] in src for e in dec['evidence']),
 'all_context_refs_resolve':all(set(x['source_ids'])<=src and set(x['claim_ids'])<=claimids for x in dec['contexts']),
 'prior_claims_preserved_except_new_evidence_links':all(({k:v for k,v in next(c for c in dec['claims'] if c['id']==old['id']).items() if k!='evidence_ids'}=={k:v for k,v in old.items() if k!='evidence_ids'}) and set(old['evidence_ids'])<=set(next(c for c in dec['claims'] if c['id']==old['id'])['evidence_ids']) for old in json.loads((ROOT/'capsule.json').read_text(encoding='utf-8'))['claims'])
}
assert all(integrity.values()),integrity
# Source support counts and exact overlap.
ev_by={e['id']:e for e in dec['evidence']}
def support(c): return sorted({ev_by[e]['source_id'] for e in c['evidence_ids']})
multi=[{'claim_id':c['id'],'claim':c['human_gloss'],'source_ids':support(c)} for c in dec['claims'] if len(support(c))>=2]
# Report size; PBM and KCNUM are alternate representations, not additive.
report={
 'experiment':'Knowledge Compression Phase 0.2 — incremental integration of fourth source',
 'date':'2026-12-28','status':'PASS_FOR_INCREMENTAL_STRUCTURAL_INTEGRATION; SEMANTIC_EXTRACTION_REMAINS_MANUAL',
 'source_added':{'id':'S004','publisher':'FNB Gas e.V.','url':source['url'],'publication_date':'not stated on page','accessed_date':'2026-12-28','independence':'distinct sector-association publisher; not an independent regulator/audit'},
 'integration':{'baseline_sources':3,'updated_sources':len(dec['sources']),'baseline_claims':27,'candidate_claims_curated':len(new_claims)+1,'structural_matches_to_existing':matched,'new_claims_added':len(added),'new_claim_ids':[c['id'] for c in added],'existing_claims_preserved':27,'multi_source_claims_after_update':multi,
 'method':'Deterministic duplicate check by predicate ID plus role/value arguments. Only CL023 (300 MW capacity) matched an existing proposition. Candidate facts were manually curated from source lines; no raw-prose semantic extractor was tested.'},
 'counts':{'sources':len(dec['sources']),'contexts':len(dec['contexts']),'concepts':len(dec['concepts']),'predicate_definitions':len(dec['predicates']),'claims':len(dec['claims']),'evidence_records':len(dec['evidence'])},
 'roundtrip':{'kcnum_to_independent_decoder_exact':True,'pbm_raster_equals_kcnum_byte_for_byte':True,'pbm_to_independent_decoder_exact':True,'pbm_dimensions':[w,h],'payload_bits':bits,'padding_bits':0},
 'integrity_checks':integrity,
 'size_bytes':{'phase02_capsule_json':(ROOT/'capsule_phase02.json').stat().st_size,'phase02_numeric_payload':len(payload),'phase02_data_pbm_total':len(pbm),'pbm_header':len(header),'plain_language_baseline':(ROOT/'plain_language_baseline_phase02.txt').stat().st_size,'xz9_numeric':len(lzma.compress(payload,preset=9)),'xz9_plain_language':len(lzma.compress((ROOT/'plain_language_baseline_phase02.txt').read_bytes(),preset=9))},
 'limitations':['The incoming source propositions were manually curated; the experiment does not demonstrate automatic semantic extraction from prose.','FNB Gas is a sector association, not an independent regulator or audit.','The FNB Gas page does not state a publication date; planned connections are retained as plans, not treated as completed.','The approximately 130 km Lingen-Gelsenkirchen network and the approximately 120 km transport route described by RWE are not merged; their route scopes may differ.','The potential CO2 reduction refers to the overall GET H2 project, not solely the Lingen-to-Marl segment.','The PBM is a direct bit carrier for the numeric serialization, not the final mathematical path/symbol encoding.','No compression advantage is claimed; all size comparisons depend on the chosen baseline.']
}
(ROOT/'phase02_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'counts':report['counts'],'integration':report['integration'],'roundtrip':report['roundtrip'],'sizes':report['size_bytes'],'integrity':integrity},ensure_ascii=False,indent=2))
