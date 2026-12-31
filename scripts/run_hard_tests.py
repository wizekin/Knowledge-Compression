#!/usr/bin/env python3
"""Run the claim-conformance suite and write machine-readable + markdown summaries.

Usage: python3 run_hard_tests.py <tests_dir> <out_json> <out_md>
Each test's docstring starts with CLAIM[<source>#L<line>]: <claim>.  FAIL = the implementation
does not uphold the documented claim; ERROR = the test itself could not execute; PASS = a hard
attempt to break the claim failed; SKIP = prerequisite (lexicon DB) absent.
"""
import io
import json
import pathlib
import sys
import unittest

sys.dont_write_bytecode = True
tests_dir, out_json, out_md = map(pathlib.Path, sys.argv[1:4])
sys.path.insert(0, str(tests_dir))

loader = unittest.TestLoader()
suite = loader.discover(str(tests_dir), pattern="test_*.py", top_level_dir=str(tests_dir))
records = []


class Result(unittest.TextTestResult):
    def _rec(self, test, status, detail=""):
        doc = (test.shortDescription() or test.id().split(".")[-1]).strip().splitlines()[0]
        records.append({"id": test.id().replace("__main__.", ""), "module": test.__class__.__module__.replace("__main__.", ""),
                        "status": status, "claim": doc, "detail": detail.strip()[:400]})

    def addSuccess(self, test):
        super().addSuccess(test); self._rec(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err); self._rec(test, "FAIL", self._exc_info_to_string(err, test).splitlines()[-1] if err else "")

    def addError(self, test, err):
        super().addError(test, err); self._rec(test, "ERROR", self._exc_info_to_string(err, test).splitlines()[-1] if err else "")

    def addSkip(self, test, reason):
        super().addSkip(test, reason); self._rec(test, "SKIP", reason)


runner = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0, resultclass=Result)
result = runner.run(suite)

summary = {}
for r in records:
    summary.setdefault(r["status"], 0); summary[r["status"]] += 1
out = {"repository": "wizekin/Knowledge-Compression", "summary": summary, "tests": records}
out_json.parent.mkdir(parents=True, exist_ok=True)
out_json.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

lines = ["# Knowledge Compression — hard test run summary", "",
         f"Total: {len(records)}  |  PASS (claim held): {summary.get('PASS', 0)}  |  FAIL (claim not upheld): {summary.get('FAIL', 0)}  |  "
         f"ERROR (test could not execute): {summary.get('ERROR', 0)}  |  SKIP: {summary.get('SKIP', 0)}", ""]
for status in ("FAIL", "ERROR", "PASS", "SKIP"):
    rows = [r for r in records if r["status"] == status]
    if not rows:
        continue
    lines += [f"## {status} ({len(rows)})", "", "| Module | Test | Claim / detail |", "|---|---|---|"]
    for r in rows:
        detail = (f" — *{r['detail']}*" if r["detail"] else "").replace("|", "\\|")
        lines.append(f"| {r['module']} | `{r['id'].split('.')[-1]}` | {r['claim']}{detail} |")
    lines.append("")
out_md.write_text("\n".join(lines), encoding="utf-8")
print(json.dumps(summary))
# unittest considers expected failures and skips successful; any failure/error must
# propagate to the shell/CI process status after reports have been written.
sys.exit(0 if result.wasSuccessful() else 1)
