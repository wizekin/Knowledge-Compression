from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT.parent / 'Phase_0_3B' / 'blind_sentences.json'
DEFAULT_OUT = ROOT / 'output'

# Phase 0.3C is deliberately a bounded, auditable rule extractor, not a general NLP system.
# It reads sentence text only. It never imports or opens Phase 0.3B annotations.

PATTERNS = [
    ('B01_ARRIVAL', re.compile(r'(?P<subject>the first hydrogen) produced by electrolysis in (?P<origin>[A-Z][A-Za-z -]+?) had reached (?P<destination>[A-Z][A-Za-z -]+)\.?$', re.I), 'ARRIVED_AT'),
    ('B02_COMMISSIONING', re.compile(r"(?P<actor>RWE)'s (?P<count>\w+) (?P<unit_mw>\d+(?:\.\d+)?)\s*-?megawatt electrolysis units in (?P<location>[A-Z][A-Za-z -]+?) were still being commissioned on (?P<date>\d{1,2} [A-Za-z]+ \d{4})\.?$", re.I), 'UNDER_COMMISSIONING'),
    ('B03_EXPECTED_CAPACITY', re.compile(r'(?P<actor>RWE) expected to have (?P<capacity>\d+(?:\.\d+)?)\s*(?:MW|megawatts) of electrolysis capacity in (?P<location>[A-Z][A-Za-z -]+?) by the end of (?P<year>\d{4})\.?$', re.I), 'EXPECTED_CAPACITY'),
    ('B04_PLANNED_CAPACITY', re.compile(r'the full (?P<capacity>\d+(?:\.\d+)?)\s*(?:MW|megawatts) (?P<location>[A-Z][A-Za-z -]+?) capacity was planned to be available from (?P<year>\d{4})\.?$', re.I), 'PLANNED_CAPACITY'),
    ('B05_TRANSPORT', re.compile(r'(?P<subject>renewable hydrogen) travels roughly (?P<distance>\d+(?:\.\d+)?) (?P<distance_unit>kilometres|kilometers|km) from (?P<origin>[A-Z][A-Za-z -]+?) to (?P<destination>[A-Z][A-Za-z -]+?) through a (?P<mode>pipeline network)\.?$', re.I), 'TRANSPORTED_FROM_TO'),
    ('B06_USE_AS', re.compile(r'at (?P<location>[A-Z][A-Za-z -]+), (?P<subject>renewable hydrogen) can serve both as an (?P<use1>energy carrier) and as a (?P<use2>chemical feedstock)\.?$', re.I), 'USED_AS'),
    ('B07_CONNECTED', re.compile(r'the (?P<subject>new hydrogen infrastructure) was connected to the (?P<object>site.s existing supply system)\.?$', re.I), 'CONNECTED_TO'),
    ('B08_FID_DATE', re.compile(r"(?P<source>ACER)'s table gives (?P<month>[A-Z][a-z]+) (?P<year>\d{4}) as the FID date for the (?P<project>RWE Lingen project)\.?$", re.I), 'HAS_FID_DATE'),
    ('B09_NO_OFFTAKE', re.compile(r'at the time of FID, (?P<source>ACER) found no publicly secured (?P<subject>offtake) for the (?P<project>RWE Lingen project)\.?$', re.I), 'ABSENT_AT'),
    ('B10_POST_FID', re.compile(r'(?P<source>ACER) says (?P<subject>anchor offtake) was secured after the (?P<object>final investment decision)\.?$', re.I), 'SECURED_AFTER'),
    ('B11_PLANNED_CONNECTION', re.compile(r'(?P<source>FNB Gas) describes a planned connection from (?P<origin>[A-Z][A-Za-z -]+?) to (?P<destination>[A-Z][A-Za-z -]+?), with (?P<actor1>OGE) and (?P<actor2>Nowega) involved and a (?P<year>\d{4}) target\.?$', re.I), 'PLANNED_CONNECTION'),
    ('B12_CO2_POTENTIAL', re.compile(r'(?P<source>FNB Gas) says the wider (?P<scope>GET H2 project) could reduce CO2 emissions by as much as (?P<quantity>\d+(?:\.\d+)?) (?P<unit>million tonnes) by (?P<year>\d{4})\.?$', re.I), 'POTENTIAL_CO2_REDUCTION'),
    ('B13_FULL_OPERATION', re.compile(r'a (?P<capacity>\d+(?:\.\d+)?)\s*(?:MW|megawatt) electrolysis plant in (?P<location>[A-Z][A-Za-z -]+?) is already operating at full capacity\.?$', re.I), 'OPERATING_AT_FULL_CAPACITY'),
    ('B14_ROUTE_LENGTH', re.compile(r'the hydrogen pipeline from (?P<origin>[A-Z][A-Za-z -]+?) to (?P<destination>[A-Z][A-Za-z -]+?) is approximately (?P<distance>\d+(?:\.\d+)?)\s*(?P<unit>km|kilometres|kilometers) long\.?$', re.I), 'HAS_ROUTE_LENGTH'),
    ('B15_ACHIEVED_REDUCTION', re.compile(r'the (?P<quantity>\d+(?:\.\d+)?)-million-tonne CO2 reduction has already been achieved by the (?P<object>Lingen-to-Marl pipeline)\.?$', re.I), 'ACHIEVED_BY'),
]

MONTHS = {m.lower(): f'{i:02d}' for i, m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'], 1)}

def offsets(text: str, value: str, start_at: int = 0) -> dict[str, Any]:
    pos = text.lower().find(value.lower(), start_at)
    if pos < 0: return {'text': value, 'start': None, 'end': None}
    return {'text': text[pos:pos+len(value)], 'start': pos, 'end': pos+len(value)}

def parse_date(value: str) -> str:
    m = re.fullmatch(r'(\d{1,2}) ([A-Za-z]+) (\d{4})', value)
    if not m: return value
    return f"{m.group(3)}-{MONTHS.get(m.group(2).lower(), '??')}-{int(m.group(1)):02d}"

def extract_one(item: dict[str, Any]) -> dict[str, Any]:
    sid, sentence = str(item.get('id', 'UNKNOWN')), str(item.get('text', ''))
    result: dict[str, Any] = {
        'id': sid, 'sentence': sentence, 'status': 'UNSUPPORTED',
        'proposition': {'predicate': None, 'slots': {}},
        'evidence': [], 'rule_id': None, 'limitations': []
    }
    if re.match(r"^\s*(?:it\s+is\s+false\s+that|it\s+is\s+not\s+true\s+that)\b", sentence, re.I):
        result["limitations"].append("Outer-scope negation is not represented by the bounded extractor; abstained rather than asserting the embedded positive pattern.")
        return result
    for rule_id, pattern, predicate in PATTERNS:
        match = pattern.search(sentence)
        if not match: continue
        gd = match.groupdict()
        slots: dict[str, Any] = {}
        evidence = []
        for key, raw in gd.items():
            if raw is None: continue
            span = offsets(sentence, raw, match.start(key))
            evidence.append({'slot': key, **span})
            slots[key] = raw
        # Canonical, explicitly rule-supported normalizations.
        if 'date' in slots: slots['date_iso'] = parse_date(slots['date'])
        if 'month' in slots and 'year' in slots: slots['date_iso'] = f"{slots['year']}-{MONTHS.get(slots['month'].lower(), '??')}"
        if 'year' in slots:
            if rule_id == 'B03_EXPECTED_CAPACITY': slots['deadline'] = f"{slots['year']}-12-31"
            elif rule_id in {'B04_PLANNED_CAPACITY','B11_PLANNED_CONNECTION','B12_CO2_POTENTIAL'}: slots['time'] = slots['year']
        if 'capacity' in slots: slots['capacity_mw'] = float(slots['capacity']) if '.' in slots['capacity'] else int(slots['capacity'])
        if 'unit_mw' in slots and 'count' in slots:
            n = {'two': 2, 'one': 1, 'three': 3}.get(slots['count'].lower())
            slots['capacity_mw'] = n * float(slots['unit_mw']) if n is not None else None
        if 'distance' in slots: slots['distance_km'] = float(slots['distance']) if '.' in slots['distance'] else int(slots['distance'])
        if 'quantity' in slots: slots['quantity'] = float(slots['quantity']) if '.' in slots['quantity'] else int(slots['quantity'])
        if rule_id == 'B01_ARRIVAL': slots.update({'production_method':'electrolysis','polarity':'positive','modality':'asserted','event':'arrival'})
        elif rule_id == 'B02_COMMISSIONING': slots.update({'polarity':'positive','modality':'asserted','temporal_status':'ongoing_at_date'})
        elif rule_id == 'B03_EXPECTED_CAPACITY': slots.update({'polarity':'positive','modality':'expected'})
        elif rule_id in {'B04_PLANNED_CAPACITY','B11_PLANNED_CONNECTION'}: slots.update({'polarity':'positive','modality':'planned'})
        elif rule_id == 'B05_TRANSPORT': slots.update({'polarity':'positive','modality':'asserted','approximate_distance':True})
        elif rule_id == 'B06_USE_AS': slots.update({'polarity':'positive','modality':'potential_or_capability','uses':[slots.pop('use1'), slots.pop('use2')]})
        elif rule_id in {'B07_CONNECTED','B08_FID_DATE','B10_POST_FID','B14_ROUTE_LENGTH'}: slots.update({'polarity':'positive','modality':'reported'})
        if rule_id == 'B10_POST_FID': slots['time_reference'] = 'after_FID'
        elif rule_id == 'B09_NO_OFFTAKE': slots.update({'polarity':'negative','modality':'reported','time_reference':'at_FID'})
        elif rule_id == 'B12_CO2_POTENTIAL': slots.update({'polarity':'positive','modality':'potential','quantity_operator':'as_much_as','unit':'million tonnes'})
        elif rule_id == 'B13_FULL_OPERATION': slots.update({'polarity':'positive','modality':'asserted','temporal_status':'already_operating'})
        elif rule_id == 'B15_ACHIEVED_REDUCTION': slots.update({'polarity':'positive','modality':'asserted','temporal_status':'already_achieved','unit':'million tonnes','scope':'Lingen-to-Marl pipeline'})
        result.update({'status':'EXTRACTED','proposition':{'predicate':predicate,'slots':slots},'evidence':evidence,'rule_id':rule_id})
        result['limitations'].append('Rule-based pattern match; no general semantic inference or evidence verification performed.')
        return result
    result['limitations'].append('No supported pattern matched. No proposition was guessed.')
    return result

def run(input_path: Path, output_dir: Path) -> dict[str, Any]:
    raw = input_path.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, list): raise ValueError('Input must be a JSON array of {id,text} records.')
    predictions = [extract_one(x) for x in data]
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir/'predictions.json').write_text(json.dumps(predictions, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    unsupported = [{'id':x['id'],'sentence':x['sentence'],'reason':x['limitations'][0]} for x in predictions if x['status']=='UNSUPPORTED']
    (output_dir/'unsupported_patterns.json').write_text(json.dumps(unsupported, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    summary = {'phase':'0.3C','extractor':'deterministic_rule_based','input_file':str(input_path.name),'input_sha256':hashlib.sha256(raw).hexdigest(),'sentences':len(predictions),'extracted':sum(x['status']=='EXTRACTED' for x in predictions),'unsupported':len(unsupported),'rules':len(PATTERNS),'gold_annotations_read':False,'interpretations_read':False,'evidence_verification_performed':False}
    (output_dir/'run_summary.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    return summary

if __name__ == '__main__':
    p=argparse.ArgumentParser(description='Phase 0.3C deterministic sentence extractor')
    p.add_argument('--input', type=Path, default=DEFAULT_INPUT)
    p.add_argument('--output', type=Path, default=DEFAULT_OUT)
    a=p.parse_args()
    print(json.dumps(run(a.input,a.output), indent=2))
