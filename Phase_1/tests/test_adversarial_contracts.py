from __future__ import annotations
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from knowledge_capsule import ValidationError, migrate_03s_capsule, validate_capsule

FIXTURE = ROOT / "Phase_0_3S" / "fixtures" / "phase0_migrated.json"


class AdversarialCanonicalContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = migrate_03s_capsule(json.loads(FIXTURE.read_text(encoding="utf-8")))

    def mutate(self, fn):
        obj = copy.deepcopy(self.base)
        fn(obj)
        return obj

    def test_unhashable_predicate_reference_is_coded_error(self):
        obj = self.mutate(lambda x: x["records"]["claims"][0].__setitem__("predicate_ref", []))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)

    def test_unhashable_excerpt_reference_is_coded_error(self):
        obj = self.mutate(lambda x: x["records"]["evidence"][0].__setitem__("excerpt_ref", []))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)

    def test_unhashable_context_reference_is_coded_error(self):
        obj = self.mutate(lambda x: x["records"]["contexts"][0].__setitem__("source_refs", [[]]))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)

    def test_unhashable_pattern_member_is_coded_error(self):
        obj = self.mutate(lambda x: x["records"]["patterns"].append({
            "id": "PAT_BAD", "record_type": "PATTERN", "status": "proposed",
            "member_claim_refs": [[]]
        }))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)

    def test_boolean_is_not_a_valid_argument_ordinal(self):
        obj = self.mutate(lambda x: x["records"]["claims"][0]["arguments"][1].__setitem__("ordinal", True))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)

    def test_state_type_errors_are_coded(self):
        obj = self.mutate(lambda x: x["records"]["claims"][0].__setitem__("polarity", {"state": []}))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)

    def test_role_list_with_unhashable_item_is_coded(self):
        obj = self.mutate(lambda x: x["records"]["predicates"][0].__setitem__("ordered_roles", [[]]))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)

    def test_non_ascii_date_digits_are_rejected(self):
        obj = self.mutate(lambda x: x["records"]["claims"][0].__setitem__(
            "qualifiers", [{"key": "date", "state": "present",
                            "value": {"type": "date", "value": "٢٠٢٦"}}]))
        with self.assertRaises(ValidationError):
            validate_capsule(obj)


if __name__ == "__main__":
    unittest.main()
