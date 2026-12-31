#!/usr/bin/env python3
"""Run every repository-local unittest suite and repository-wide static checks."""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", ".venv", "venv", "__pycache__", ".external_cache", "node_modules", "site-packages", "output", "outputs"}

def excluded(path):
    return any(part in EXCLUDED for part in path.parts)

def iter_repo_files(root, wanted):
    """Walk without descending into virtualenvs, generated output, or Git internals."""
    for current, directories, filenames in os.walk(root):
        directories[:] = sorted(d for d in directories if d not in EXCLUDED)
        for filename in filenames:
            if wanted(filename):
                yield Path(current) / filename

def discover_test_suites(root=ROOT):
    suites = {path.parent for path in iter_repo_files(root, lambda n: n.startswith("test") and n.endswith(".py"))}
    return sorted(suites, key=lambda p: p.relative_to(root).as_posix().lower())

def validate_phase_manifests(root=ROOT):
    errors = []
    for manifest in sorted(iter_repo_files(root, lambda n: n == "phase.json")):
        if excluded(manifest.relative_to(root)):
            continue
        rel = manifest.relative_to(root).as_posix()
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append({"path": rel, "error": f"invalid JSON: {exc}"})
            continue
        if not isinstance(data, dict):
            errors.append({"path": rel, "error": "manifest root must be an object"})
            continue
        tests_dir = data.get("tests_dir")
        if not isinstance(tests_dir, str) or not tests_dir.strip():
            errors.append({"path": rel, "error": "tests_dir must be a non-empty string"})
        else:
            candidate = (root / tests_dir).resolve()
            try:
                candidate.relative_to(root.resolve())
            except ValueError:
                errors.append({"path": rel, "error": "tests_dir escapes repository root"})
            else:
                if not candidate.is_dir():
                    errors.append({"path": rel, "error": f"tests_dir does not exist: {tests_dir}"})
        command = data.get("run_command")
        if not isinstance(command, list) or not command or not all(isinstance(x, str) and x for x in command):
            errors.append({"path": rel, "error": "run_command must be a non-empty array of non-empty strings"})
        elif any(Path(token).name.lower() in {"pytest", "py.test"} for token in command):
            errors.append({"path": rel, "error": "pytest is disabled; use unittest"})
    return errors

def compile_python_sources(root=ROOT):
    checked, errors = 0, []
    for path in sorted(iter_repo_files(root, lambda n: n.endswith(".py"))):
        rel = path.relative_to(root)
        if excluded(rel):
            continue
        try:
            compile(path.read_bytes(), rel.as_posix(), "exec", dont_inherit=True)
            checked += 1
        except Exception as exc:
            errors.append({"path": rel.as_posix(), "error": f"{type(exc).__name__}: {exc}"})
    return checked, errors

def run_suite(directory, root, timeout):
    started = time.monotonic()
    rel = directory.relative_to(root).as_posix() or "."
    command = [sys.executable, "-m", "unittest", "discover", "-s", str(directory), "-p", "test*.py", "-v"]
    try:
        result = subprocess.run(command, cwd=root, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=timeout, check=False,
                                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        return {"suite": rel, "status": "PASS" if result.returncode == 0 else "FAIL",
                "return_code": result.returncode, "duration_seconds": round(time.monotonic()-started, 3),
                "output": result.stdout}
    except subprocess.TimeoutExpired as exc:
        output = exc.stdout or ""
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        return {"suite": rel, "status": "TIMEOUT", "return_code": None,
                "duration_seconds": round(time.monotonic()-started, 3),
                "output": str(output) + f"\nSuite exceeded timeout of {timeout} seconds."}
    except Exception as exc:
        return {"suite": rel, "status": "ERROR", "return_code": None,
                "duration_seconds": round(time.monotonic()-started, 3),
                "output": f"{type(exc).__name__}: {exc}"}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-dir", type=Path, default=ROOT/"output_test"/"repository-tests")
    parser.add_argument("--suite-timeout", type=int, default=600)
    args = parser.parse_args(argv)
    if args.suite_timeout < 1:
        parser.error("--suite-timeout must be positive")
    report_dir = args.report_dir if args.report_dir.is_absolute() else ROOT/args.report_dir
    report_dir.mkdir(parents=True, exist_ok=True)
    print("== Python syntax check ==", flush=True)
    source_count, syntax_errors = compile_python_sources()
    print(f"Python files compiled: {source_count}; errors: {len(syntax_errors)}", flush=True)
    print("\n== Phase manifest validation ==", flush=True)
    manifest_errors = validate_phase_manifests()
    manifest_count = sum(1 for _ in iter_repo_files(ROOT, lambda n: n == "phase.json"))
    print(f"Phase manifests checked: {manifest_count}; errors: {len(manifest_errors)}", flush=True)
    suites = discover_test_suites()
    print(f"\n== unittest discovery: {len(suites)} suites ==", flush=True)
    results = []
    for index, suite in enumerate(suites, 1):
        print(f"\n[{index}/{len(suites)}] {suite.relative_to(ROOT).as_posix()}", flush=True)
        item = run_suite(suite, ROOT, args.suite_timeout)
        results.append(item)
        print(item["output"], end="" if item["output"].endswith("\n") else "\n", flush=True)
        print(f"SUITE {item['status']} ({item['duration_seconds']}s)", flush=True)
    counts = {s: sum(x["status"] == s for x in results) for s in ("PASS", "FAIL", "TIMEOUT", "ERROR")}
    report = {"format": "knowledge-compression-repository-test-report-v1",
              "repository": "wizekin/Knowledge-Compression", "python_version": sys.version,
              "checks": {"python_files_compiled": source_count, "syntax_errors": syntax_errors,
                         "phase_manifests_checked": manifest_count, "manifest_errors": manifest_errors,
                         "test_suites_discovered": len(suites), "suite_counts": counts},
              "suites": results}
    json_path, md_path = report_dir/"repository_test_report.json", report_dir/"repository_test_report.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    lines = ["# Repository-wide test report", "",
             f"- Python files compiled: {source_count}",
             f"- Phase manifests checked: {manifest_count}",
             f"- Test suites: {len(suites)}",
             f"- Suite results: {counts['PASS']} passed, {counts['FAIL']} failed, {counts['TIMEOUT']} timed out, {counts['ERROR']} errors",
             f"- Syntax errors: {len(syntax_errors)}", f"- Manifest errors: {len(manifest_errors)}", "",
             "## Static-check problems", ""]
    for heading, errors in (("Python syntax", syntax_errors), ("Phase manifests", manifest_errors)):
        lines += [f"### {heading}", ""]
        lines += ([f"- {x['path']}: {x['error']}" for x in errors] if errors else ["None."])
        lines.append("")
    lines += ["## Test suites", "", "| Suite | Result | Duration |", "|---|---:|---:|"]
    for item in results:
        lines.append(f"| {item['suite']} | {item['status']} | {item['duration_seconds']} s |")
    for item in results:
        if item["status"] != "PASS":
            lines += ["", f"### Failure output: {item['suite']}", "", "Failure output follows:", "", item["output"].rstrip()]
    md_path.write_text("\n".join(lines)+"\n", encoding="utf-8")
    print("\n== Summary ==", flush=True)
    print(json.dumps(report["checks"], indent=2), flush=True)
    print(f"Reports: {json_path} and {md_path}", flush=True)
    failed = bool(syntax_errors or manifest_errors or any(v for k,v in counts.items() if k != "PASS") or not suites)
    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
