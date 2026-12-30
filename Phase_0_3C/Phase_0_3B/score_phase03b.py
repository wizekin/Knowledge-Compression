#!/usr/bin/env python3
"""Score Phase 0.3B sentence interpretations against the annotation file."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
pred = json.loads((HERE / "interpretations.json").read_text(encoding="utf-8"))
gold = json.loads((HERE / "gold_annotations.json").read_text(encoding="utf-8"))
sentences = json.loads((HERE / "blind_sentences.json").read_text(encoding="utf-8"))

rows = []
for item in sentences:
    sid = item["id"]
    p, g = pred[sid], gold[sid]
    keys = sorted((set(p) | set(g)) - {"evidence_assessment"})
    mismatches = [k for k in keys if p.get(k) != g.get(k)]
    rows.append({"id": sid, "matched_slots": len(keys)-len(mismatches),
                 "total_slots": len(keys), "mismatches": mismatches,
                 "exact": not mismatches})

matched = sum(r["matched_slots"] for r in rows)
total = sum(r["total_slots"] for r in rows)
report = {
    "sentence_count": len(sentences),
    "exact_sentence_interpretations": sum(r["exact"] for r in rows),
    "slot_matches": matched,
    "slot_total": total,
    "slot_accuracy": round(matched/total, 4) if total else None,
    "per_sentence": rows,
    "limitations": [
        "This runner scores supplied interpretations; it does not perform NLP or extract meaning.",
        "Predictions and gold labels were authored in one development exercise, not independently.",
        "Exact slot scoring is brittle for legitimate paraphrases of entity labels.",
        "Source truth and sentence meaning are separate: a sentence can be interpreted correctly yet be false or unsupported."
    ]
}
(HERE / "evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
