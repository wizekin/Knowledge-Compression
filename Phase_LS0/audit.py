from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(REPO / "Phase_3"))
sys.path.insert(0, str(REPO / "Phase_1"))

from acquisition import acquire  # noqa: E402


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_audit() -> dict:
    spec = json.loads((REPO / "Phase_3/fixtures/acquisition_spec.json").read_text(encoding="utf-8"))
    probes_doc = json.loads((ROOT / "fixtures/probes.json").read_text(encoding="utf-8"))
    rows = []
    for probe in probes_doc["probes"]:
        raw = (probe["text"] + "\n").encode("utf-8")
        capsule, _manifest, residuals, report = acquire(raw, spec)
        claims = capsule["records"]["claims"]
        rows.append({
            "id": probe["id"],
            "category": probe["category"],
            "input": probe["text"],
            "purpose": probe["purpose"],
            "matched_claim_count": len(claims),
            "residual_count": len(residuals),
            "residual_classification": [r["classification"] for r in residuals],
            "candidate_rule_ids": sorted({rid for r in residuals for rid in r["candidate_rule_ids"]}),
            "outcome": "matched_declared_rule" if claims else "preserved_as_residual",
            "source_line_count": report["source_lines"],
        })

    matched = sum(row["matched_claim_count"] > 0 for row in rows)
    residual = sum(row["residual_count"] > 0 for row in rows)
    capabilities = [
        {"capability": "exact configured surface-pattern matching", "status": "implemented_bounded", "evidence": "Phase_3/acquisition.py: compiled full-line regex rules; exactly one match required"},
        {"capability": "explicit entity aliases", "status": "implemented_bounded", "evidence": "Phase_3/acquisition.py: aliases declared in acquisition_spec.json; alias collisions rejected"},
        {"capability": "structured JSON field mapping", "status": "implemented_bounded", "evidence": "Phase_3/structured_import.py: explicit source-field mapping and JSON Pointer provenance"},
        {"capability": "canonical semantic record representation", "status": "representation_only", "evidence": "Phase_1 capsule schema: typed entities, predicates, ordered roles, claims, qualifiers, polarity and modality"},
        {"capability": "lemmatization and stemming", "status": "not_implemented_in_audited_text_path", "evidence": "No morphological normalization in Phase_3/acquisition.py"},
        {"capability": "part-of-speech tagging", "status": "not_implemented_in_audited_text_path", "evidence": "No POS analysis in Phase_3/acquisition.py"},
        {"capability": "synonym and lexical-relation lookup", "status": "not_implemented_in_audited_text_path", "evidence": "Only configured aliases are consulted; no lexical database"},
        {"capability": "word-sense disambiguation", "status": "not_implemented_in_audited_text_path", "evidence": "No sense inventory or contextual sense selection"},
        {"capability": "coreference resolution", "status": "not_implemented_in_audited_text_path", "evidence": "Entity mentions are matched only against explicit aliases"},
        {"capability": "compositional negation and modality detection", "status": "not_implemented_in_audited_text_path", "evidence": "Polarity and modality are copied from rule declarations, not inferred from sentence composition"},
        {"capability": "paraphrase and semantic-equivalence recognition", "status": "not_implemented_in_audited_text_path", "evidence": "Exact literal connector and full-line matching"},
        {"capability": "automatic relation or role inference", "status": "not_implemented_in_audited_text_path", "evidence": "Predicate and ordered roles are declared in the rule specification"}
    ]
    source = (REPO / "Phase_3/acquisition.py").read_bytes()
    probe_bytes = (ROOT / "fixtures/probes.json").read_bytes()
    return {
        "phase": "LS-0",
        "title": "Lexical-Semantic Baseline Audit",
        "status": "completed",
        "method": "deterministic execution of the existing Phase 3 text acquisition adapter against fixed synthetic diagnostic probes",
        "python_compatibility": "3.12+",
        "inputs": {
            "phase3_rule_spec_sha256": sha256((REPO / "Phase_3/fixtures/acquisition_spec.json").read_bytes()),
            "probe_fixture_sha256": sha256(probe_bytes),
            "phase3_acquisition_source_sha256": sha256(source)
        },
        "summary": {
            "probe_count": len(rows),
            "exact_rule_matches": matched,
            "preserved_residuals": residual,
            "other_outcomes": len(rows) - matched - residual,
            "interpretation": "Observed outcomes characterize exact-rule coverage only; residuals do not establish semantic equivalence or non-equivalence."
        },
        "capability_inventory": capabilities,
        "probe_results": rows,
        "limitations": [
            "synthetic probes, not an external benchmark or semantic gold dataset",
            "one existing rule specification and one-statement-per-line acquisition path",
            "no human annotation, human adjudication, LLM, embeddings or neural extractor",
            "no factual truth evaluation",
            "no lexical or semantic subsystem is implemented by LS-0",
            "structured JSON import is assessed by code inspection and existing tests, not semantic interpretation"
        ],
        "visual_carrier_connection": "LS-0 audits the upstream language-to-knowledge step. Better lexical-semantic interpretation is a prerequisite for mapping meaningful canonical structures to a mathematical visual carrier; this phase does not alter PBM or image handling."
    }


def main() -> None:
    result = run_audit()
    out = ROOT / "output"
    out.mkdir(parents=True, exist_ok=True)
    (out / "ls0_report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
