"""Run the integrated Phase 0 evidence gate from frozen upstream phases."""
from __future__ import annotations
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from phase03x_decision import assess_phase0, evaluate_fixed_queries

UPSTREAM = [
    ("Phase_0_3S", "Phase_0_3S/run_phase03s.py", "Phase_0_3S/tests"),
    ("Phase_0_3T", "Phase_0_3T/run_phase03t.py", "Phase_0_3T/tests"),
    ("Phase_0_3V_K", "Phase_0_3V_K/run_phase03vk.py", "Phase_0_3V_K/tests"),
    ("Phase_0_3W", "Phase_0_3W/run_phase03w.py", "Phase_0_3W/tests"),
]


def run_checked(command: list[str], label: str) -> dict:
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    output = result.stdout + result.stderr
    if result.returncode:
        raise RuntimeError(f"{label} failed (exit {result.returncode}):\n{output[-12000:]}")
    match = re.search(r"Ran (\d+) tests?", output)
    return {
        "label": label,
        "command": command,
        "status": "PASS",
        "tests_run": int(match.group(1)) if match else None,
    }


def read_json(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def digest(relative: str) -> str:
    return hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()


def main() -> None:
    fixed_queries = {
        "Phase_0/capsule.json": evaluate_fixed_queries(read_json("Phase_0/capsule.json")),
        "Phase_0_2/capsule_phase02.json": evaluate_fixed_queries(read_json("Phase_0_2/capsule_phase02.json")),
    }
    if any(result["passed"] != 10 for result in fixed_queries.values()):
        raise RuntimeError(f"legacy fixed query checks failed: {fixed_queries}")
    executions = []
    for phase, runner, tests in UPSTREAM:
        executions.append(run_checked(
            [sys.executable, "-m", "unittest", "discover", "-s", tests, "-v"],
            f"{phase} test suite",
        ))
        executions.append(run_checked([sys.executable, runner], f"{phase} runner"))

    schema = read_json("Phase_0_3S/output/phase03s_report.json")
    provenance = read_json("Phase_0_3T/output/phase03t_report.json")
    patterns = read_json("Phase_0_3V_K/output/phase03vk_report.json")
    decoder = read_json("Phase_0_3W/output/phase03w_report.json")
    report = assess_phase0(schema, provenance, patterns, decoder)
    report["reproduction"] = {
        "legacy_fixed_queries": fixed_queries,
        "all_legacy_fixed_queries_passed": all(result["passed"] == result["total"] for result in fixed_queries.values()),
        "upstream_executions": executions,
        "all_upstream_commands_passed": all(item["status"] == "PASS" for item in executions),
        "frozen_input_sha256": {
            path: digest(path) for path in [
                "Phase_0_2/capsule.json",
                "Phase_0_2/capsule_phase02.json",
                "Phase_0_3S/fixtures/phase0_migrated.json",
                "Phase_0_3S/fixtures/phase02_migrated.json",
                "Phase_0_3O/output/phase03o_visual_spec.json",
                "Phase_0_3P/output/phase03p_reference.pbm",
                "Phase_0_3P/output/phase03p_sidecar.json",
            ]
        },
        "report_sha256": {
            path: digest(path) for path in [
                "Phase_0_3S/output/phase03s_report.json",
                "Phase_0_3T/output/phase03t_report.json",
                "Phase_0_3V_K/output/phase03vk_report.json",
                "Phase_0_3W/output/phase03w_report.json",
            ]
        },
    }
    if not report["reproduction"]["all_upstream_commands_passed"]:
        raise RuntimeError("one or more upstream reproductions did not pass")
    output = HERE / "output" / "phase03x_decision.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
