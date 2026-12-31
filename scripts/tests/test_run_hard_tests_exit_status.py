import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

RUNNER = pathlib.Path(__file__).resolve().parents[1] / "run_hard_tests.py"

class RunnerExitStatusTests(unittest.TestCase):
    def run_fixture(self, body):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            suite = root / "suite"; suite.mkdir()
            (suite / "test_fixture.py").write_text(body, encoding="utf-8")
            out_json, out_md = root / "out.json", root / "out.md"
            p = subprocess.run([sys.executable, str(RUNNER), str(suite), str(out_json), str(out_md)], capture_output=True, text=True)
            self.assertTrue(out_json.exists())
            self.assertTrue(out_md.exists())
            return p, json.loads(out_json.read_text(encoding="utf-8"))["summary"]

    def test_all_pass_returns_zero(self):
        p, summary = self.run_fixture("import unittest\nclass T(unittest.TestCase):\n def test_ok(self): self.assertTrue(True)\n")
        self.assertEqual(p.returncode, 0); self.assertEqual(summary.get("PASS"), 1)

    def test_failure_returns_nonzero(self):
        p, summary = self.run_fixture("import unittest\nclass T(unittest.TestCase):\n def test_bad(self): self.fail('expected')\n")
        self.assertNotEqual(p.returncode, 0); self.assertEqual(summary.get("FAIL"), 1)

    def test_error_returns_nonzero(self):
        p, summary = self.run_fixture("import unittest\nclass T(unittest.TestCase):\n def test_error(self): raise RuntimeError('expected')\n")
        self.assertNotEqual(p.returncode, 0); self.assertEqual(summary.get("ERROR"), 1)

if __name__ == "__main__": unittest.main()
