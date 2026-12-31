from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_step(label: str, *args: str) -> None:
    command = [sys.executable, *args]
    print(f"\n=== {label} ===", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    run_step(
        "Phase 0.3H — regenerate contextual refinements from frozen Phase 0.3E inputs",
        "Phase_0_3H/phase03h_refine.py",
        "--input-dir", "Phase_0_3H/inputs/Phase_0_3G/Phase_0_3E",
        "--output-dir", "Phase_0_3H/output",
    )
    run_step(
        "Phase 0.3I — regenerate content-audited traceability report",
        "Phase_0_3I/phase03i_audit.py",
        "--h-report", "Phase_0_3H/output/phase03h_refinements.json",
        "--source-dir", "Phase_0_3I/inputs/Phase_0_3G/Phase_0_3E",
        "--output-dir", "Phase_0_3I/output",
    )
    run_step(
        "Phase 0.3J — rebuild graph from current H/I evidence",
        "Phase_0_3J/phase03j_graph.py",
        "--h-report", "Phase_0_3H/output/phase03h_refinements.json",
        "--i-audit", "Phase_0_3I/output/phase03i_audit.json",
        "--output", "Phase_0_3J/output/phase03j_candidate_graph.json",
    )
    run_step(
        "Phase 0.3K — validate graph and bind report to graph digest",
        "Phase_0_3K/phase03k_validate.py",
        "--graph", "Phase_0_3J/output/phase03j_candidate_graph.json",
        "--output-dir", "Phase_0_3K/output",
    )
    run_step(
        "Phase 0.3L — decompose only the exact validated graph",
        "Phase_0_3L/phase03l_decompose.py",
        "--graph", "Phase_0_3J/output/phase03j_candidate_graph.json",
        "--validation", "Phase_0_3K/output/phase03k_validation.json",
        "--output-dir", "Phase_0_3L/output",
    )
    run_step(
        "Phase 0.3M — rebuild coordinate-free spatial model",
        "Phase_0_3M/phase03m_spatial_model.py",
        "--input", "Phase_0_3L/output/phase03l_decomposition.json",
        "--output-dir", "Phase_0_3M/output",
    )
    run_step(
        "Phase 0.3N — bind measurements and qualifiers to exact components",
        "Phase_0_3N/phase03n_refine.py",
        "--decomposition", "Phase_0_3L/output/phase03l_decomposition.json",
        "--spatial-model", "Phase_0_3M/output/phase03m_spatial_model.json",
        "--output-dir", "Phase_0_3N/output",
    )
    print("\nPhase 0.3J–0.3N pipeline completed successfully.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
