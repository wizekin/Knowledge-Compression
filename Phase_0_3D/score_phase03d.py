from __future__ import annotations
import argparse, json
from pathlib import Path

def exact_equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(exact_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(exact_equal(x, y) for x, y in zip(a, b))
    return a == b


def score_records(preds, gold_rows):
    """Score single-proposition rows; explicitly abstain from multi-unit exact scoring."""
    goldmap={x["id"]:x for x in gold_rows}
    pred_ids=[x.get("id") for x in preds]
    if len(set(pred_ids)) != len(pred_ids):
        raise ValueError("Prediction IDs must be unique.")
    if set(goldmap) != set(pred_ids):
        raise ValueError("Gold/prediction IDs do not match exactly.")

    totals={"predicate":{"correct":0,"incorrect":0,"unscorable":0}}
    exact={"correct":0,"incorrect":0,"unscorable":0}
    for pred in preds:
        sid=pred["id"]
        gold_row=goldmap[sid]
        units=gold_row.get("proposition_units",[])
        if len(units) != 1:
            exact["unscorable"] += 1
            totals["predicate"]["unscorable"] += 1
            for field in totals:
                if field != "predicate":
                    totals[field]["unscorable"] += 1
            continue

        expected=units[0]
        expected_predicate=expected.get("predicate")
        expected_slots={k:v for k,v in (expected.get("slots") or {}).items() if v is not None}
        proposition=pred.get("proposition") or {}
        actual_predicate=proposition.get("predicate")
        actual_slots=proposition.get("slots") or {}
        if not isinstance(actual_slots,dict):
            raise ValueError(f"{sid}: predicted slots must be an object.")
        extracted=pred.get("status")=="EXTRACTED"

        predicate_ok=extracted and actual_predicate==expected_predicate
        totals["predicate"]["correct" if predicate_ok else "incorrect"] += 1

        for field in sorted(set(expected_slots)|set(actual_slots)):
            totals.setdefault(field,{"correct":0,"incorrect":0,"unscorable":0})
            if field in expected_slots and field in actual_slots and exact_equal(actual_slots[field], expected_slots[field]) and extracted:
                totals[field]["correct"] += 1
            else:
                totals[field]["incorrect"] += 1

        exact_ok=predicate_ok and exact_equal(actual_slots, expected_slots)
        exact["correct" if exact_ok else "incorrect"] += 1

    return {
        "sentences":len(preds),
        "slot_scores":totals,
        "single_proposition_exact_match":exact,
        "scoring_semantics":"Exact predicate and slot-value equality. Extra and missing predicted slots count as errors. Multi-proposition gold rows are marked unscorable.",
        "warning":"A score measures agreement with supplied annotations, not source truth or general language understanding."
    }

def main():
    p=argparse.ArgumentParser(description="Optional Phase 0.3D scorer for explicitly frozen annotations.")
    p.add_argument('--gold',type=Path,default=Path(__file__).parent/'annotations'/'gold_annotations.json')
    p.add_argument('--predictions',type=Path,default=Path(__file__).parent/'output'/'predictions.json')
    p.add_argument('--out',type=Path,default=Path(__file__).parent/'output'/'evaluation.json')
    a=p.parse_args()
    if not a.gold.exists(): raise SystemExit(f'Gold file missing: {a.gold}')
    gold=json.loads(a.gold.read_text(encoding='utf8'))
    if gold.get('annotation_status')!='FROZEN_INDEPENDENT':
        raise SystemExit('STOP: optional human-annotation scorer requires a file explicitly marked FROZEN_INDEPENDENT.')
    preds=json.loads(a.predictions.read_text(encoding='utf8'))
    goldmap={x['id']:x for x in gold.get('sentences',[])}
    if set(goldmap)!={x.get('id') for x in preds}:
        raise SystemExit('Gold/prediction IDs do not match exactly.')
    for row in gold['sentences']:
        if row.get('annotation_status')!='ANNOTATED':
            raise SystemExit(f"STOP: {row.get('id')} is not annotated.")
        if not isinstance(row.get('proposition_units'),list) or not row['proposition_units']:
            raise SystemExit(f"STOP: {row.get('id')} needs at least one proposition unit.")
    report=score_records(preds,gold['sentences'])
    report.update({
        "phase":"0.3D",
        "gold_annotation_status":gold["annotation_status"],
        "scoring_mode":"OPTIONAL_ANNOTATION_AGREEMENT_ONLY",
        "natural_image_encoding_demonstrated":False
    })
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(report,indent=2,ensure_ascii=False))

if __name__=='__main__':
    main()
