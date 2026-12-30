import json, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'
OUT.mkdir(parents=True,exist_ok=True)
BASE=ROOT.parent / 'Phase_0_2' / 'capsule_phase02.json'
capsule=json.loads(BASE.read_text(encoding='utf-8'))

# Paired propositions have human-authored gold annotations. The sentence text is
# deliberately varied, but this experiment tests matching AFTER annotation,
# not automatic extraction from natural language.
CASES=[
('T01','equivalent_paraphrase','The Lingen electrolyser has a planned total capacity of 300 MW.','RWE says the Lingen plant is designed for 300 megawatts in total.',
 {'predicate':'P016','arguments':{'capacity':'E032','project':'E001'},'qualifiers':{'capacity_scope':'total planned plant capacity','project_label':'RWE Lingen'}},
 {'predicate':'P016','arguments':{'capacity':'E032','project':'E001'},'qualifiers':{'capacity_scope':'total planned plant capacity','project_label':'RWE Lingen'}},True),
('T02','different_time','The project is planned to reach full capacity in 2027.','The project is planned to reach full capacity in 2028.',
 {'predicate':'P016','arguments':{'capacity':'E032','project':'E001'},'qualifiers':{'milestone':'full_capacity','target_year':2027}},
 {'predicate':'P016','arguments':{'capacity':'E032','project':'E001'},'qualifiers':{'milestone':'full_capacity','target_year':2028}},False),
('T03','different_status','The hydrogen pipeline is planned.','The hydrogen pipeline is already operational.',
 {'predicate':'P030','arguments':{'asset':'E008','project':'E001'},'qualifiers':{'status':'planned'}},
 {'predicate':'P030','arguments':{'asset':'E008','project':'E001'},'qualifiers':{'status':'operational'}},False),
('T04','different_scope','The network from Lingen to Gelsenkirchen is approximately 130 km.','The Lingen-to-Marl transport route is approximately 120 km.',
 {'predicate':'P023','arguments':{'network':'E008','origin':'E003','destination':'E041','distance':'E052'},'qualifiers':{'route_scope':'Lingen to Gelsenkirchen','distance_is_approximate':True}},
 {'predicate':'P023','arguments':{'network':'E008','origin':'E003','destination':'E004','distance':'E052'},'qualifiers':{'route_scope':'Lingen to Marl','distance_is_approximate':True}},False),
('T05','different_polarity','The project has an emissions-reduction potential of up to 16 Mt by 2030.','The project has no emissions-reduction potential by 2030.',
 {'predicate':'P028','arguments':{'project':'E001','amount':'E050','deadline':'E051'},'qualifiers':{'polarity':'positive','modality':'potential','upper_bound':True}},
 {'predicate':'P028','arguments':{'project':'E001','amount':'E050','deadline':'E051'},'qualifiers':{'polarity':'negative','modality':'asserted'}},False),
('T06','different_modality','A pipeline connection is planned for a later phase.','A pipeline connection has been completed.',
 {'predicate':'P025','arguments':{'operator':'E054','origin':'E044','destination':'E004','deadline':'E038'},'qualifiers':{'status':'planned'}},
 {'predicate':'P025','arguments':{'operator':'E054','origin':'E044','destination':'E004','deadline':'E038'},'qualifiers':{'status':'completed'}},False),
('T07','different_quantity','The Lingen plant capacity is 300 MW.','The Lingen plant capacity is 200 MW.',
 {'predicate':'P016','arguments':{'capacity':'E032','project':'E001'},'qualifiers':{'capacity_mw':300}},
 {'predicate':'P016','arguments':{'capacity':'E032','project':'E001'},'qualifiers':{'capacity_mw':200}},False),
('T08','same_fact_word_order','FNB Gas lists Evonik as a GET H2 partner.','Evonik is named among the partners in the GET H2 project.',
 {'predicate':'P022','arguments':{'project':'E001','partner':'E012'},'qualifiers':{'source_scope':'FNB Gas project overview'}},
 {'predicate':'P022','arguments':{'partner':'E012','project':'E001'},'qualifiers':{'source_scope':'FNB Gas project overview'}},True),
('T09','different_attribution_scope','The overall GET H2 project could avoid up to 16 Mt CO2 by 2030.','The Lingen-to-Marl segment alone could avoid up to 16 Mt CO2 by 2030.',
 {'predicate':'P028','arguments':{'project':'E001','amount':'E050','deadline':'E051'},'qualifiers':{'scope':'overall_GET_H2_project','modality':'potential'}},
 {'predicate':'P028','arguments':{'project':'E001','amount':'E050','deadline':'E051'},'qualifiers':{'scope':'Lingen_to_Marl_segment_only','modality':'potential'}},False),
('T10','different_entity','RWE is a partner in GET H2.','bp is a partner in GET H2.',
 {'predicate':'P022','arguments':{'project':'E001','partner':'E002'},'qualifiers':{}},
 {'predicate':'P022','arguments':{'project':'E001','partner':'E039'},'qualifiers':{}},False),
('T11','equivalent_approximation','The network is about 130 kilometres long.','The network length is approximately 130 km.',
 {'predicate':'P023','arguments':{'network':'E008','origin':'E003','destination':'E041','distance':'E052'},'qualifiers':{'distance_is_approximate':True}},
 {'predicate':'P023','arguments':{'network':'E008','origin':'E003','destination':'E041','distance':'E052'},'qualifiers':{'distance_is_approximate':True}},True),
('T12','different_evidence_date','The first hydrogen had reached Marl by 4 August 2026.','The first hydrogen had reached Marl by 4 August 2025.',
 {'predicate':'P001','arguments':{'project':'E001','location':'E004'},'qualifiers':{'as_of':'2026-08-04'}},
 {'predicate':'P001','arguments':{'project':'E001','location':'E004'},'qualifiers':{'as_of':'2025-08-04'}},False),
]

def canon(x): return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def old_key(p): return (p['predicate'],canon(p['arguments']))
def new_key(p): return (p['predicate'],canon(p['arguments']),canon(p['qualifiers']))

results=[]
for tid,kind,s1,s2,p1,p2,expected in CASES:
 old=(old_key(p1)==old_key(p2)); new=(new_key(p1)==new_key(p2))
 results.append({'id':tid,'case':kind,'sentence_a':s1,'sentence_b':s2,'gold_same_fact':expected,'old_matcher_same':old,'qualifier_aware_same':new,
                 'old_correct':old==expected,'new_correct':new==expected})

# Report real-capsule qualifier collisions: distinct claims that the old key
# would collapse because their predicate and arguments match despite qualifiers.
claims=capsule['claims']
groups={}
for c in claims: groups.setdefault(old_key(c),[]).append(c)
collisions=[]
for group in groups.values():
 if len(group)>1:
  distinct={canon(c.get('qualifiers',{})) for c in group}
  if len(distinct)>1:
   collisions.append({'claim_ids':[c['id'] for c in group],'qualifiers':[c.get('qualifiers',{}) for c in group], 'glosses':[c.get('human_gloss','') for c in group]})

summary={}
for metric in ('old_correct','new_correct'):
 summary[metric]=sum(r[metric] for r in results)
summary['total_pairs']=len(results)
summary['gold_equivalent_pairs']=sum(r['gold_same_fact'] for r in results)
summary['old_false_merges']=sum(r['old_matcher_same'] and not r['gold_same_fact'] for r in results)
summary['old_false_splits']=sum((not r['old_matcher_same']) and r['gold_same_fact'] for r in results)
summary['new_false_merges']=sum(r['qualifier_aware_same'] and not r['gold_same_fact'] for r in results)
summary['new_false_splits']=sum((not r['qualifier_aware_same']) and r['gold_same_fact'] for r in results)

report={
 'experiment':'Knowledge Compression Phase 0.3 — structured proposition identity stress test',
 'status':'PASS_FOR_QUALIFIER_AWARE_STRUCTURAL_MATCHING_ONLY; NATURAL_LANGUAGE_SEMANTIC_MATCHING_NOT_TESTED',
 'source_capsule':'Phase_0_2/capsule_phase02.json',
 'method':'Twelve paired proposition cases. Gold structured annotations were manually prepared; two matchers compared them. Legacy matcher uses predicate + arguments. Candidate matcher uses predicate + arguments + all qualifiers. Sentence paraphrases are included as labels, but no sentence parser or semantic model is evaluated.',
 'summary':summary,
 'results':results,
 'existing_capsule_qualifier_collisions_under_legacy_key':collisions,
 'limitations':[
  'This test begins after a human has converted each sentence into a structured proposition; it does not show automatic language understanding or semantic extraction.',
  'The qualifier-aware key is deliberately strict: harmless differences in qualifier spelling or omitted qualifiers can create false splits.',
  'The test set is small and hand-authored, not an independent benchmark; results establish a regression test, not general accuracy.',
  'Contradiction detection is not implemented. Different polarity/status/time values are kept separate rather than adjudicated.',
  'No evidence truth or source reliability is evaluated by the matcher.'
 ],
 'next_required_test':'Evaluate an actual sentence-to-proposition parser on held-out sentences, with independently annotated gold predicates, arguments, qualifiers, and evidence spans; measure extraction and matching separately.'
}
(OUT/'phase03_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'phase03_test_cases.json').write_text(json.dumps({'cases':results},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'summary':summary,'capsule_qualifier_collisions':collisions,'status':report['status']},ensure_ascii=False,indent=2))
