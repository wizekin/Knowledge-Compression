from __future__ import annotations
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from knowledge_capsule import ValidationError as CapsuleError, canonical_bytes, migrate_03s_capsule, parse_json, validate_capsule
from source_field_contract import validate_field_contract

FIX = HERE / "fixtures"


class PhaseOneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old0 = json.loads((ROOT / "Phase_0_3S/fixtures/phase0_migrated.json").read_text(encoding="utf-8"))
        cls.old2 = json.loads((ROOT / "Phase_0_3S/fixtures/phase02_migrated.json").read_text(encoding="utf-8"))
        cls.source = json.loads((FIX / "structured_source.json").read_text(encoding="utf-8"))
        cls.projection = json.loads((FIX / "canonical_projection.json").read_text(encoding="utf-8"))
        cls.contract = json.loads((FIX / "field_contract.json").read_text(encoding="utf-8"))

    def test_both_legacy_capsules_migrate_and_validate(self):
        for old in (self.old0, self.old2):
            new = migrate_03s_capsule(old)
            result = validate_capsule(new)
            self.assertTrue(result["valid"])
            self.assertEqual(result["schema_version"], "1.0.0")
            self.assertEqual(result["counts"]["patterns"], 0)
            self.assertEqual(result["counts"]["visual_bindings"], 0)

    def test_migration_preserves_all_existing_record_payloads(self):
        for old in (self.old0, self.old2):
            new = migrate_03s_capsule(old)
            for collection, rows in old["records"].items():
                if collection == "predicates":
                    for migrated, original in zip(new["records"][collection], rows):
                        self.assertEqual(
                            {k: v for k, v in migrated.items() if k != "role_types"},
                            original,
                        )
                        self.assertEqual(set(migrated["role_types"]), set(migrated["ordered_roles"]))
                else:
                    self.assertEqual(new["records"][collection], rows)
            self.assertEqual(new["metadata"], old["metadata"])

    def test_migration_is_deterministic(self):
        first, second = migrate_03s_capsule(self.old0), migrate_03s_capsule(self.old0)
        self.assertEqual(canonical_bytes(first), canonical_bytes(second))

    def test_source_field_contract_all_seven_fields_pass(self):
        result = validate_field_contract(self.source, self.projection, self.contract)
        self.assertEqual((result["total"], result["passed"]), (7, 7))
        self.assertTrue(result["all_passed"])

    def test_source_field_mutation_is_detected(self):
        altered = copy.deepcopy(self.projection)
        altered["project"]["capacity"]["value"] = 121
        result = validate_field_contract(self.source, altered, self.contract)
        self.assertFalse(result["all_passed"])
        self.assertFalse(next(x for x in result["results"] if x["source_field_id"] == "capacity_mw")["passed"])

    def test_missing_field_must_use_declared_explicit_state(self):
        altered = copy.deepcopy(self.projection)
        altered["project"]["missing_commissioning_date"] = {"state": "unresolved"}
        self.assertFalse(validate_field_contract(self.source, altered, self.contract)["all_passed"])

    def test_false_is_not_integer_zero(self):
        altered = copy.deepcopy(self.projection)
        altered["project"]["operational"]["value"] = {"type": "integer", "value": 0}
        result = validate_field_contract(self.source, altered, self.contract)
        self.assertFalse(next(x for x in result["results"] if x["source_field_id"] == "operational")["passed"])

    def test_explicit_null_is_preserved_as_null(self):
        altered = copy.deepcopy(self.projection)
        altered["project"]["target_year"] = {"state": "unknown"}
        result = validate_field_contract(self.source, altered, self.contract)
        self.assertFalse(next(x for x in result["results"] if x["source_field_id"] == "target_year")["passed"])

    def test_each_source_field_has_exactly_one_mapping(self):
        altered = copy.deepcopy(self.contract)
        altered["mappings"].append(copy.deepcopy(altered["mappings"][0]))
        with self.assertRaises(ValueError):
            validate_field_contract(self.source, self.projection, altered)

    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(CapsuleError) as caught:
            parse_json('{"a":1,"a":2}')
        self.assertEqual(caught.exception.code, "JSON_DUPLICATE_KEY")

    def test_unsupported_version_rejected(self):
        obj = migrate_03s_capsule(self.old0)
        obj["schema_version"] = "0.3S.1"
        with self.assertRaises(CapsuleError) as caught:
            validate_capsule(obj)
        self.assertEqual(caught.exception.code, "UNSUPPORTED_VERSION")

    def test_duplicate_record_id_rejected(self):
        obj = migrate_03s_capsule(self.old0)
        obj["records"]["entities"].append(copy.deepcopy(obj["records"]["entities"][0]))
        with self.assertRaises(CapsuleError) as caught:
            validate_capsule(obj)
        self.assertEqual(caught.exception.code, "DUPLICATE_ID")

    def test_migration_adds_explicit_role_types(self):
        obj = migrate_03s_capsule(self.old0)
        for predicate in obj["records"]["predicates"]:
            self.assertEqual(set(predicate["role_types"]), set(predicate["ordered_roles"]))
            self.assertTrue(all(isinstance(v, str) for v in predicate["role_types"].values()))

    def test_declared_role_type_mismatch_rejected(self):
        obj = migrate_03s_capsule(self.old0)
        predicate = obj["records"]["predicates"][0]
        role = predicate["ordered_roles"][0]
        predicate["role_types"][role] = "boolean"
        with self.assertRaises(CapsuleError) as caught:
            validate_capsule(obj)
        self.assertEqual(caught.exception.code, "ROLE_VALUE_TYPE_MISMATCH")

    def test_each_predicate_uses_its_own_role_type_map(self):
        obj = migrate_03s_capsule(self.old0)
        original = obj["records"]["predicates"][0]
        claim = copy.deepcopy(obj["records"]["claims"][0])
        predicate = copy.deepcopy(original)
        predicate["id"] = "PRED-STRING-TEST"
        predicate["ordered_roles"] = ["subject", "object"]
        predicate["role_types"] = {"subject": "string", "object": "string"}
        claim["id"] = "CLAIM-STRING-TEST"
        claim["predicate_ref"] = predicate["id"]
        claim["arguments"] = [
            {"role": "subject", "ordinal": 0, "value": {"type": "string", "value": "alpha"}},
            {"role": "object", "ordinal": 1, "value": {"type": "string", "value": "beta"}},
        ]
        obj["records"]["predicates"].append(predicate)
        obj["records"]["claims"].append(claim)
        context = next(item for item in obj["records"]["contexts"] if item["id"] == claim["context_ref"])
        context["claim_refs"].append(claim["id"])
        validate_capsule(obj)

    def test_role_reversal_rejected(self):
        obj = migrate_03s_capsule(self.old0)
        obj["records"]["claims"][0]["arguments"].reverse()
        with self.assertRaises(CapsuleError) as caught:
            validate_capsule(obj)
        self.assertEqual(caught.exception.code, "INVALID_ROLE_ORDER")

    def test_unresolved_reference_rejected(self):
        obj = migrate_03s_capsule(self.old0)
        obj["records"]["claims"][0]["arguments"][0]["value"]["target_id"] = "E_MISSING"
        with self.assertRaises(CapsuleError) as caught:
            validate_capsule(obj)
        self.assertEqual(caught.exception.code, "UNRESOLVED_REFERENCE")

    def test_contradictory_claims_remain_distinct(self):
        obj = migrate_03s_capsule(self.old0)
        original = copy.deepcopy(obj["records"]["claims"][0])
        contrary = copy.deepcopy(original)
        contrary["id"] = "CL_CONTRARY"
        contrary["polarity"] = {"state": "present", "value": {"type": "polarity", "value": "negative"}}
        obj["records"]["claims"].append(contrary)
        obj["records"]["contexts"][0]["claim_refs"].append("CL_CONTRARY")
        self.assertTrue(validate_capsule(obj)["valid"])
        self.assertEqual(len([x for x in obj["records"]["claims"] if x["predicate_ref"] == original["predicate_ref"]]), 2)

    def test_validated_pattern_requires_all_validation_evidence(self):
        obj = migrate_03s_capsule(self.old0)
        obj["records"]["patterns"].append({
            "id": "PAT001", "record_type": "PATTERN", "status": "validated",
            "member_claim_refs": ["CL001"],
            "validation": {"exact_reconstruction": True, "held_out_test": False, "full_cost_measured": True}
        })
        with self.assertRaises(CapsuleError) as caught:
            validate_capsule(obj)
        self.assertEqual(caught.exception.code, "PATTERN_VALIDATION_INCOMPLETE")

    def test_proposed_pattern_is_allowed_without_compression_claim(self):
        obj = migrate_03s_capsule(self.old0)
        obj["records"]["patterns"].append({
            "id": "PAT001", "record_type": "PATTERN", "status": "proposed",
            "member_claim_refs": ["CL001", "CL002"]
        })
        self.assertTrue(validate_capsule(obj)["valid"])

    def test_visual_binding_requires_target_and_decoder(self):
        obj = migrate_03s_capsule(self.old0)
        obj["records"]["visual_bindings"].append({
            "id": "VB001", "record_type": "VISUAL_BINDING",
            "target_namespace": "CLAIM", "target_id": "CL001",
            "symbol_id": "SYM001", "grammar_version": "0.1", "decoder_id": "decoder-0.1"
        })
        self.assertTrue(validate_capsule(obj)["valid"])
        obj["records"]["visual_bindings"][0]["decoder_id"] = ""
        with self.assertRaises(CapsuleError) as caught:
            validate_capsule(obj)
        self.assertEqual(caught.exception.code, "EXPECTED_NONEMPTY_STRING")

    def test_float_rejected_from_canonical_bytes(self):
        with self.assertRaises(CapsuleError) as caught:
            canonical_bytes({"value": 1.5})
        self.assertEqual(caught.exception.code, "FLOAT_NOT_CANONICAL")


if __name__ == "__main__":
    unittest.main()
