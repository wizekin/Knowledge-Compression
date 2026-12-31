import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from run_repository_tests import discover_test_suites, validate_phase_manifests, compile_python_sources, run_suite


class RepositoryRunnerTests(unittest.TestCase):
    def test_discovers_each_suite_once_and_ignores_generated_folders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Phase_A" / "tests").mkdir(parents=True)
            (root / "Phase_A" / "tests" / "test_a.py").write_text("import unittest\n", encoding="utf-8")
            (root / "Phase_B").mkdir()
            (root / "Phase_B" / "test_b.py").write_text("import unittest\n", encoding="utf-8")
            (root / "output" / "tests").mkdir(parents=True)
            (root / "output" / "tests" / "test_generated.py").write_text("import unittest\n", encoding="utf-8")
            found = [p.relative_to(root).as_posix() for p in discover_test_suites(root)]
            self.assertEqual(found, ["Phase_A/tests", "Phase_B"])

    def test_manifest_validator_accepts_valid_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Phase_A" / "tests").mkdir(parents=True)
            (root / "Phase_A" / "tests" / "test_a.py").write_text("", encoding="utf-8")
            (root / "Phase_A" / "phase.json").write_text(
                '{"tests_dir":"Phase_A/tests","run_command":["python","run.py"]}', encoding="utf-8")
            self.assertEqual(validate_phase_manifests(root), [])

    def test_manifest_validator_rejects_missing_paths_and_pytest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Phase_A").mkdir()
            (root / "Phase_A" / "phase.json").write_text(
                '{"tests_dir":"../outside","run_command":["pytest"]}', encoding="utf-8")
            errors = validate_phase_manifests(root)
            self.assertEqual(len(errors), 2)
            self.assertTrue(any("escapes repository root" in x["error"] for x in errors))
            self.assertTrue(any("pytest is disabled" in x["error"] for x in errors))

    def test_compiler_reports_syntax_errors_without_creating_bytecode(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "good.py").write_text("answer = 42\n", encoding="utf-8")
            (root / "bad.py").write_text("def broken(:\n", encoding="utf-8")
            count, errors = compile_python_sources(root)
            self.assertEqual(count, 1)
            self.assertEqual([x["path"] for x in errors], ["bad.py"])
            self.assertFalse((root / "__pycache__").exists())

    def test_suite_runner_propagates_test_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            suite = root / "tests"
            suite.mkdir()
            (suite / "test_failure.py").write_text(
                "import unittest\nclass T(unittest.TestCase):\n def test_bad(self): self.fail('expected')\n",
                encoding="utf-8")
            result = run_suite(suite, root, 30)
            self.assertEqual(result["status"], "FAIL")
            self.assertNotEqual(result["return_code"], 0)


if __name__ == "__main__":
    unittest.main()
