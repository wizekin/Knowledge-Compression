#!/usr/bin/env python3
"""Reproduce the same-author Phase 0.3B interpretation consistency comparison."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE/'output'

def exact_equal(a, b):
    if type(a) is not type(b): return False
    if isinstance(a, dict): return a.keys() == b.keys() and all(exact_equal(a[k], b[k]) for k in a)
    if isinstance(a, list): return len(a) == len(b) and all(exact_equal(x, y) for x, y in zip(a, b))
    return a == b


def score():
    pred=json.loads((HERE/"interpretations.json").read_text(encoding="utf-8"))
    gold=json.loads((HERE/"gold_annotations.json").read_text(encoding="utf-8"))
    sentences=json.loads((HERE/"blind_sentences.json").read_text(encoding="utf-8"))
    rows=[]
    for item in sentences:
        sid=item["id"]
        p,g=pred[sid],gold[sid]
        keys=sorted((set(p)|set(g))-{"evidence_assessment"})
        mismatches=[k for k in keys if k not in p or k not in g or not exact_equal(p[k], g[k])]
        rows.append({"id":sid,"matched_slots":len(keys)-len(mismatches),
                     "total_slots":len(keys),"mismatches":mismatches,
                     "exact_agreement":not mismatches})
    matched=sum(r["matched_slots"] for r in rows)
    total=sum(r["total_slots"] for r in rows)
    return {
        "sentence_count":len(sentences),
        "exact_sentence_agreements":sum(r["exact_agreement"] for r in rows),
        "slot_matches":matched,
        "slot_total":total,
        "slot_agreement":round(matched/total,4) if total else None,
        "per_sentence":rows,
        "interpretation_status":"same-author development annotation; not an independent accuracy estimate",
        "limitations":[
            "This runner scores supplied interpretations; it does not perform NLP or extract meaning.",
            "Predictions and gold labels were authored in one development exercise, not independently.",
            "Exact slot scoring is brittle for legitimate paraphrases of entity labels.",
            "Source truth and sentence meaning are separate: a sentence can be interpreted correctly yet be false or unsupported."
        ]
    }

def write_report(output_dir=OUT):
    report=score()
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/"evaluation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    report=write_report()
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
