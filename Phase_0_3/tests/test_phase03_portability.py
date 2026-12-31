import ast
import unittest
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SCRIPT=ROOT/"run_phase03.py"
BASE=ROOT.parent/"Phase_0_2"/"capsule_phase02.json"

class Phase03PortabilityTests(unittest.TestCase):
    def test_baseline_capsule_exists_at_repo_relative_location(self):
        self.assertTrue(BASE.is_file(),str(BASE))

    def test_runner_has_no_machine_specific_mnt_data_path(self):
        source=SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn("/mnt/data/",source)
        self.assertIn("ROOT.parent / 'Phase_0_2' / 'capsule_phase02.json'",source)

    def test_runner_writes_generated_files_to_output_directory(self):
        source=SCRIPT.read_text(encoding='utf-8')
        self.assertIn("OUT=ROOT/'output'",source)
        self.assertIn("OUT/'phase03_report.json'",source)
        self.assertIn("OUT/'phase03_test_cases.json'",source)

    def test_runner_records_relative_provenance_path(self):
        source=SCRIPT.read_text(encoding="utf-8")
        self.assertIn("'source_capsule':'Phase_0_2/capsule_phase02.json'",source)
        ast.parse(source)

    def test_qualifier_aware_matcher_executes(self):
        import run_phase03 as matcher
        left = {"predicate": "P016", "arguments": {"project": "E001", "capacity": "E032"}, "qualifiers": {"target_year": 2027}}
        right = {"predicate": "P016", "arguments": {"project": "E001", "capacity": "E032"}, "qualifiers": {"target_year": 2028}}
        self.assertNotEqual(matcher.new_key(left), matcher.new_key(right))

if __name__=="__main__":
    unittest.main(verbosity=2)
