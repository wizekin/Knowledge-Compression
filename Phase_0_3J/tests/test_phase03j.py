from __future__ import annotations
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import phase03j_graph as graph


class Phase03JGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = json.loads((ROOT / "Phase_0_3H/output/phase03h_refinements.json").read_text(encoding="utf-8"))
        cls.audit = json.loads((ROOT / "Phase_0_3I/output/phase03i_audit.json").read_text(encoding="utf-8"))

    def reseal(self, audit):
        body = dict(audit)
        body.pop("audit_content_sha256", None)
        audit["audit_content_sha256"] = graph.canonical_hash(body)

    def test_current_audit_and_refinements_pass_gate(self):
        graph.validate_inputs(copy.deepcopy(self.h), copy.deepcopy(self.audit))

    def test_audit_status_cannot_override_failed_check_rows(self):
        audit = copy.deepcopy(self.audit)
        audit["checks"][0]["severity"] = "ERROR"
        audit["checks"][0]["status"] = "FAIL"
        self.reseal(audit)
        with self.assertRaises(graph.InputError):
            graph.validate_inputs(copy.deepcopy(self.h), audit)

    def test_audit_summary_counts_are_recomputed(self):
        audit = copy.deepcopy(self.audit)
        audit["error_count"] = 0
        audit["severity_counts"]["ERROR"] = 1
        self.reseal(audit)
        with self.assertRaises(graph.InputError):
            graph.validate_inputs(copy.deepcopy(self.h), audit)

    def test_missing_check_array_fails_closed(self):
        audit = copy.deepcopy(self.audit)
        audit.pop("checks")
        self.reseal(audit)
        with self.assertRaises(graph.InputError):
            graph.validate_inputs(copy.deepcopy(self.h), audit)


if __name__ == "__main__":
    unittest.main()
