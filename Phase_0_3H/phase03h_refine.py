from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / 'inputs' / 'Phase_0_3G' / 'Phase_0_3E'
OUTPUT = ROOT / 'output'
EXPECTED_SHA256 = '86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583'


def load(path):
    with path.open('r', encoding='utf-8-sig') as f:
        return json.load(f)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def span(sentence: str, phrase: str, slot: str) -> dict:
    start = sentence.find(phrase)
    if start < 0:
        return {'slot': slot, 'text': phrase, 'start': None, 'end': None, 'trace_status': 'NOT_FOUND'}
    return {'slot': slot, 'text': phrase, 'start': start, 'end': start + len(phrase), 'trace_status': 'EXACT_SOURCE_SPAN'}


def find_first(sentence: str, pattern: str, slot: str, flags=re.I):
    m = re.search(pattern, sentence, flags)
    if not m:
        return None
    return {'slot': slot, 'text': m.group(0), 'start': m.start(), 'end': m.end(), 'trace_status': 'EXACT_SOURCE_SPAN'}


def source_index(manifest):
    return {str(x['id']): x for x in manifest}


def context_link(sid, phrase, prior_id, prior_sentence, prior_phrase, relation, confidence_label):
    ev = span(prior_sentence, prior_phrase, 'antecedent_evidence')
    return {
        'reference': phrase,
        'status': confidence_label,
        'candidate_antecedent': prior_phrase,
        'antecedent_sentence_id': prior_id,
        'antecedent_evidence': ev,
        'relation': relation,
        'note': 'Contextual candidate only; this is not independent semantic validation.'
    }


def enrich_sentence(src, pred, prior_by_id, manifest_by_id):
    sid, sentence = str(src['id']), src['text']
    result = {
        'id': sid,
        'source_sentence': sentence,
        'phase03e_status': pred.get('status'),
        'phase03e_frame_id': pred.get('frame_id'),
        'original_prediction_preserved': pred,
        'refinements': [],
        'context_references': [],
        'review_flags': [],
        'trace_check': {'checked_spans': 0, 'exact_spans': 0, 'missing_spans': 0}
    }

    def add_refinement(name, fields, evidence, note):
        result['refinements'].append({'type': name, 'fields': fields, 'evidence': evidence, 'note': note})

    def add_ev(ev):
        if ev:
            result['trace_check']['checked_spans'] += 1
            if ev.get('trace_status') == 'EXACT_SOURCE_SPAN': result['trace_check']['exact_spans'] += 1
            else: result['trace_check']['missing_spans'] += 1
        return ev

    # Safe contextual candidate: D08 follows D07 in the same source and exact source locator.
    if sid == 'D08':
        prior = prior_by_id.get('D07')
        m_current, m_prior = manifest_by_id.get('D08', {}), manifest_by_id.get('D07', {})
        same = bool(m_current.get('source') and m_prior.get('source') and m_current.get('locator') and m_prior.get('locator') and m_current.get('source') == m_prior.get('source') and m_current.get('locator') == m_prior.get('locator'))
        if prior and same:
            antecedent = 'first commercial cavern storage facility for hydrogen in Europe'
            result['context_references'].append(context_link(sid, 'The facility', 'D07', prior['text'], antecedent, 'nominal_anaphora_same_source_locator', 'RESOLVED_CONTEXTUAL_CANDIDATE'))
        else:
            result['context_references'].append({'reference':'The facility','status':'UNRESOLVED','note':'Prior context could not be verified within the same source locator.'})

    # Event-deictic reference: preserve as candidate rather than asserting a unique referent.
    if sid == 'D17':
        prior = prior_by_id.get('D16')
        m_current, m_prior = manifest_by_id.get('D17', {}), manifest_by_id.get('D16', {})
        same = bool(
            m_current.get('source') and m_prior.get('source')
            and m_current.get('locator') and m_prior.get('locator')
            and m_current.get('source') == m_prior.get('source')
            and m_current.get('locator') == m_prior.get('locator')
        )
        if prior and same:
            antecedent = 'build a new pipeline from Dorsten to Hamborn'
            result['context_references'].append(context_link(sid, 'This', 'D16', prior['text'], antecedent, 'event_deixis_same_source_locator', 'CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW'))
        else:
            result['context_references'].append({'reference':'This','status':'UNRESOLVED','note':'No verified same-locator antecedent.'})

    # Explicitly abstain where the necessary antecedent is absent or attachment is ambiguous.
    if sid == 'D01':
        result['context_references'].append({'reference':'They','status':'UNRESOLVED_MISSING_PRIOR_CONTEXT','note':'The antecedent is not present in the 24-sentence corpus. Do not substitute a guessed entity.'})
    if sid == 'D18':
        result['context_references'].append({'reference':'which','status':'UNRESOLVED_ATTACHMENT','candidate_antecedents':['Nowega','existing gas pipelines'],'note':'The relative clause attachment is not resolved by this deterministic phase.'})

    # D01: split a broad destination capture into distinct, source-grounded facts.
    if sid == 'D01':
        dest = add_ev(span(sentence, 'Evonik’s Marl Chemical Park', 'destination'))
        availability = add_ev(span(sentence, 'where the hydrogen is available for industrial production processes', 'availability_clause'))
        operators = add_ev(span(sentence, 'Nowega and OGE as well as SYNEQT', 'pipeline_operators'))
        subsidiary = add_ev(span(sentence, 'a subsidiary of Evonik', 'subsidiary_relation'))
        distance = add_ev(find_first(sentence, r'around\s+120\s+kilometres', 'approximate_distance'))
        add_refinement('CLAUSE_DECOMPOSITION', {
            'transport_destination': 'Evonik’s Marl Chemical Park',
            'availability_statement': 'hydrogen is available for industrial production processes',
            'pipeline_operators_text': 'Nowega and OGE as well as SYNEQT',
            'subsidiary_statement': 'SYNEQT is described as a subsidiary of Evonik'
        }, [dest, availability, operators, subsidiary, distance], 'Separates destination, downstream availability, named operators, subsidiary description and approximate distance. The transported subject remains unresolved.')

    # D09: distinguish the actors from the fronted purpose clause.
    if sid == 'D09':
        actor = add_ev(span(sentence, 'OGE and Nowega', 'actors'))
        purpose = add_ev(span(sentence, 'To connect additional industrial customers', 'purpose'))
        route = add_ev(span(sentence, 'between Legden and Dorsten', 'route'))
        add_refinement('PURPOSE_ACTOR_SEPARATION', {'actors':'OGE and Nowega','purpose':'connect additional industrial customers','route':'Legden to Dorsten'}, [actor,purpose,route], 'The purpose phrase is not part of the actor slot.')

    # D16: separate pipeline endpoints from the intended customer connection.
    if sid == 'D16':
        actors = add_ev(span(sentence, 'OGE and Thyssengas', 'actors'))
        origin = add_ev(span(sentence, 'from Dorsten', 'origin'))
        destination = add_ev(span(sentence, 'to Hamborn', 'destination'))
        purpose = add_ev(span(sentence, 'to connect the steelworks in Duisburg', 'purpose'))
        add_refinement('ROUTE_AND_PURPOSE_SEPARATION', {'actors':'OGE and Thyssengas','pipeline_origin':'Dorsten','pipeline_destination':'Hamborn','connection_purpose':'connect the steelworks in Duisburg'}, [actors,origin,destination,purpose], 'Keeps the pipeline endpoint Hamborn distinct from the industrial customer location Duisburg.')

    # Preserve temporal/quantitative operators rather than flattening to numbers.
    qualifier_specs = {
        'D01': (r'around\s+120\s+kilometres', 'distance', 'APPROX'),
        'D04': (r'From\s+2027', 'time', 'STARTING_FROM'),
        'D07': (r'At\s+the\s+end\s+of\s+2026', 'time', 'END_OF_YEAR'),
        'D08': (r'mid-2027', 'time', 'MID_YEAR'),
        'D20': (r'At\s+full\s+capacity', 'condition', 'CONDITION'),
        'D21': (r'more\s+than\s+50\s+kilometers', 'total_route_distance', 'GT'),
        'D22': (r'up\s+to\s+50,000\s+tons\s+of\s+hydrogen\s+per\s+year', 'annual_transport_quantity', 'LTE'),
        'D24': (r'approximately\s+130-kilometre', 'route_distance', 'APPROX'),
    }
    if sid in qualifier_specs:
        pattern, field, op = qualifier_specs[sid]
        ev = add_ev(find_first(sentence, pattern, field))
        if ev:
            value = {'source_phrase':ev['text'],'operator':op}
            if sid == 'D21': value['numeric_threshold'] = 50
            if sid == 'D22': value.update({'numeric_limit':50000,'unit':'tons','period':'year'})
            add_refinement('QUALIFIER_PRESERVATION', {field:value}, [ev], 'Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.')

    if sid == 'D21':
        c1 = add_ev(find_first(sentence, r'([0-9]+)\s+kilometers\s+of which were converted', 'converted_pipeline_distance'))
        c2 = add_ev(find_first(sentence, r'([0-9]+)\s+kilometers\s+were newly constructed', 'newly_constructed_distance'))
        def numeric_span(ev):
            if not ev or not ev.get('text'):
                return None
            match = re.search(r'[0-9]+', ev['text'])
            return int(match.group()) if match else None
        v1, v2 = numeric_span(c1), numeric_span(c2)
        if v1 is not None and v2 is not None:
            total = v1 + v2
            add_refinement('ROUTE_COMPONENT_RELATION', {
                'converted_component_km':v1, 'newly_constructed_component_km':v2,
                'component_sum_km':total, 'reported_total_operator':'GT', 'reported_total_threshold_km':50,
                'arithmetic_status':f'{total} km is a derived component sum; it is not asserted as the exact reported route total.'
            }, [c1,c2], 'Arithmetic is a derived consistency check, not a replacement for the source statement.')

    # Generic compound/relative-clause prompts retained as prompts, not automatic splits.
    if sid in {'D01','D09','D16','D18','D21','D22','D24'}:
        result['review_flags'].append({'code':'CLAUSE_BOUNDARY_REVIEW','status':'REVIEW_PROMPT','note':'Sentence contains coordinated, purpose, relative, or qualifier structure. The refinements above split only explicitly recognized spans; other clauses may remain unmodeled.'})
    if pred.get('status') == 'UNSUPPORTED':
        result['review_flags'].append({'code':'EXTRACTOR_ABSTENTION_PRESERVED','status':'UNCHANGED','note':'Phase 0.3H does not convert an unsupported Phase 0.3E record into an extracted proposition.'})
    return result


def run(input_dir: Path):
    source_path = input_dir/'development'/'development_sentences.json'
    pred_path = input_dir/'output'/'predictions.json'
    manifest_path = input_dir/'docs'/'source_manifest_for_development.json'
    summary_path = input_dir/'output'/'run_summary.json'
    for p in (source_path,pred_path,manifest_path,summary_path):
        if not p.is_file(): raise FileNotFoundError(f'Missing required Phase 0.3E input: {p}')
    source_bytes = source_path.read_bytes()
    sources, predictions, manifest, source_summary = load(source_path), load(pred_path), load(manifest_path), load(summary_path)
    if not all(isinstance(x,list) for x in (sources,predictions,manifest)): raise ValueError('Expected source, prediction and manifest JSON arrays.')
    src_by = {str(x['id']):x for x in sources}
    pred_by = {str(x['id']):x for x in predictions}
    if set(src_by) != set(pred_by): raise ValueError('Source and prediction IDs do not match; refusing to refine mismatched artifacts.')
    if sha256(source_bytes) != EXPECTED_SHA256 or source_summary.get('input_sha256') != EXPECTED_SHA256:
        raise ValueError('Phase 0.3E source hash does not match the frozen development corpus.')
    man_by = source_index(manifest)
    if set(src_by) - set(man_by): raise ValueError('Source manifest is missing one or more sentence IDs.')
    ordered = [enrich_sentence(s,pred_by[str(s['id'])],src_by,man_by) for s in sources]
    counts = Counter(x['phase03e_status'] for x in ordered)
    context = Counter(ref['status'] for row in ordered for ref in row['context_references'])
    spans = [ev for row in ordered for ref in row['refinements'] for ev in ref['evidence']]
    exact = sum(ev.get('trace_status')=='EXACT_SOURCE_SPAN' for ev in spans)
    missing = sum(ev.get('trace_status')!='EXACT_SOURCE_SPAN' for ev in spans)
    return {
      'phase':'0.3H', 'implementation':'deterministic_context_and_proposition_refinement',
      'input_sha256':sha256(source_bytes), 'input_sentence_count':len(sources),
      'phase03e_status_counts':dict(counts), 'refined_sentence_count':sum(bool(x['refinements'] or x['context_references']) for x in ordered),
      'context_reference_status_counts':dict(context), 'new_evidence_spans':len(spans),
      'new_evidence_spans_exact':exact, 'new_evidence_spans_not_found':missing,
      'records':ordered,
      'limitations':[
        'All refinements are deterministic, corpus-specific rules, not general natural-language understanding.',
        'Contextual antecedents are labelled candidates and retain source-sentence traces; they are not independent human validation.',
        'The 24 sentences are development data, not a held-out evaluation set.',
        'No external source truth, factual accuracy, or completeness is verified.',
        'No text-to-natural-image encoding, image path semantics, or compression is demonstrated.'
      ],
      'natural_image_connection':'If later validated, refined propositions and their typed relations can supply candidate semantic nodes and edges. These may later be mapped to meaningful landmarks and paths in natural images; this phase only structures textual propositions and does not yet encode them into images.'
    }


def markdown(report):
    lines=['# Phase 0.3H — Context and Proposition Refinement','',
      '## Scope','',
      'Adds deterministic, source-traced refinements to Phase 0.3E records. Original predictions are preserved. Contextual references are candidates or explicit unresolved items; unsupported records remain unsupported.','',
      '## Summary','',
      f"- Input sentences: {report['input_sentence_count']}",
      f"- Refined records: {report['refined_sentence_count']}",
      f"- Original Phase 0.3E statuses: `{report['phase03e_status_counts']}`",
      f"- Context-reference statuses: `{report['context_reference_status_counts']}`",
      f"- New source spans: {report['new_evidence_spans']} ({report['new_evidence_spans_exact']} exact; {report['new_evidence_spans_not_found']} not found)", '',
      '## Context and proposition refinements','']
    for row in report['records']:
      if not (row['refinements'] or row['context_references']): continue
      lines += [f"### {row['id']}",f"**Original status:** {row['phase03e_status']} — {row['phase03e_frame_id']}"]
      for ref in row['context_references']:
        lines.append(f"- Context `{ref['reference']}`: **{ref['status']}**; candidate: {ref.get('candidate_antecedent','not assigned')} (source sentence {ref.get('antecedent_sentence_id','n/a')}).")
        if ref.get('note'): lines.append(f"  - {ref['note']}")
      for item in row['refinements']:
        lines.append(f"- **{item['type']}**: `{json.dumps(item['fields'],ensure_ascii=False)}`")
        lines.append(f"  - {item['note']}")
    lines += ['', '## Limitations','']
    lines.extend('- '+x for x in report['limitations'])
    lines += ['', '## Connection to natural-image representation','',report['natural_image_connection'],'']
    return '\n'.join(lines)


def main():
    ap=argparse.ArgumentParser(description='Run Phase 0.3H contextual and proposition refinements.')
    ap.add_argument('--input-dir',type=Path,default=INPUT)
    ap.add_argument('--output-dir',type=Path,default=OUTPUT)
    args=ap.parse_args()
    report=run(args.input_dir)
    args.output_dir.mkdir(parents=True,exist_ok=True)
    (args.output_dir/'phase03h_refinements.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (args.output_dir/'phase03h_report.md').write_text(markdown(report),encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('phase','input_sentence_count','refined_sentence_count','phase03e_status_counts','context_reference_status_counts','new_evidence_spans','new_evidence_spans_exact','new_evidence_spans_not_found')},ensure_ascii=False,indent=2))
    print(f"Reports written to: {args.output_dir}")

if __name__=='__main__': main()
