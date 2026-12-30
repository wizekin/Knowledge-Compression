import copy, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parent
sys.path.insert(0,str(ROOT))
from canonical_capsule import ValidationError, canonical_bytes, parse_json, validate_capsule
from migrate_legacy import migrate
FIX=ROOT/"fixtures"

class CanonicalCapsuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.valid0=json.loads((FIX/"phase0_migrated.json").read_text(encoding="utf-8"))
        cls.valid2=json.loads((FIX/"phase02_migrated.json").read_text(encoding="utf-8"))
        cls.legacy0=json.loads((REPO/"Phase_0_2"/"capsule.json").read_text(encoding="utf-8"))
        cls.legacy2=json.loads((REPO/"Phase_0_2"/"capsule_phase02.json").read_text(encoding="utf-8"))

    def assertCode(self, code, obj):
        with self.assertRaises(ValidationError) as cm: validate_capsule(obj)
        self.assertEqual(cm.exception.code,code)

    def test_phase0_migration_validates(self):
        result=validate_capsule(self.valid0)
        self.assertTrue(result["valid"])
        self.assertEqual(result["counts"]["claims"],27)

    def test_phase02_migration_validates(self):
        result=validate_capsule(self.valid2)
        self.assertEqual(result["counts"]["claims"],40)
        self.assertEqual(result["counts"]["sources"],4)

    def test_live_legacy_inputs_migrate_to_committed_vectors(self):
        self.assertEqual(canonical_bytes(migrate(self.legacy0)),canonical_bytes(self.valid0))
        self.assertEqual(canonical_bytes(migrate(self.legacy2)),canonical_bytes(self.valid2))

    def test_migration_preserves_all_legacy_metadata_including_lists(self):
        self.assertEqual(self.valid0["metadata"]["design_notes"],self.legacy0["design_notes"])
        self.assertEqual(self.valid0["metadata"]["not_a_goal"],self.legacy0["not_a_goal"])
        self.assertEqual(self.valid2["metadata"]["design_notes"],self.legacy2["design_notes"])
    def test_migration_preserves_claim_count_and_identity(self):
        self.assertEqual([x["id"] for x in self.valid0["records"]["claims"]],
                         [f"CL{i:03d}" for i in range(1,28)])
        self.assertEqual([x["id"] for x in self.valid2["records"]["claims"]],
                         [f"CL{i:03d}" for i in range(1,41)])

    def test_legacy_qualifiers_are_not_reinterpreted(self):
        claim=next(c for c in self.valid2["records"]["claims"] if c["id"]=="CL034")
        q={x["key"]:x for x in claim["qualifiers"]}
        self.assertEqual(q["distance_is_approximate"]["value"],{"type":"boolean","value":True})
        self.assertEqual(q["distance_is_approximate"]["origin"],"legacy_untyped")
        self.assertEqual(claim["polarity"],{"state":"unknown"})

    def test_canonical_serialization_is_repeatable(self):
        self.assertEqual(canonical_bytes(self.valid2),canonical_bytes(self.valid2))
        self.assertEqual(canonical_bytes(parse_json(canonical_bytes(self.valid2))),canonical_bytes(self.valid2))

    def test_duplicate_id_rejected(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["entities"].append(copy.deepcopy(obj["records"]["entities"][0]))
        self.assertCode("DUPLICATE_ID",obj)

    def test_missing_predicate_reference_rejected(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["claims"][0]["predicate_ref"]="P999"
        self.assertCode("UNRESOLVED_REFERENCE",obj)

    def test_wrong_argument_namespace_reference_rejected(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["claims"][0]["arguments"][0]["value"]["target_namespace"]="SOURCE"
        self.assertCode("UNRESOLVED_REFERENCE",obj)

    def test_role_order_reversal_rejected(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["claims"][0]["arguments"].reverse()
        self.assertCode("INVALID_ROLE_ORDER",obj)

    def test_role_count_rejected(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["claims"][0]["arguments"].pop()
        self.assertCode("INVALID_ROLE_ORDER",obj)

    def test_bad_qualifier_shape_rejected(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["claims"][0]["qualifiers"].append({"key":"bad","state":"present"})
        self.assertCode("MISSING_STATE_VALUE",obj)

    def test_unknown_version_rejected(self):
        obj=copy.deepcopy(self.valid0);obj["schema_version"]="9.9"
        self.assertCode("UNSUPPORTED_VERSION",obj)

    def test_claims_are_not_deduplicated(self):
        ids=[c["id"] for c in self.valid2["records"]["claims"]]
        self.assertIn("CL006",ids);self.assertIn("CL023",ids)

    def test_typed_quantity_and_approximation(self):
        obj=copy.deepcopy(self.valid0)
        c=obj["records"]["claims"][0]
        c["qualifiers"].append({"key":"capacity","state":"present","value":{
            "type":"quantity","amount":{"type":"decimal","value":"100.0"},"unit":"MW",
            "approximate":True,"operator":"approximately"}})
        self.assertTrue(validate_capsule(obj)["valid"])

    def test_typed_date_range(self):
        obj=copy.deepcopy(self.valid0)
        obj["records"]["claims"][0]["qualifiers"].append({"key":"window","state":"present","value":{
            "type":"date_range","start":"2026-01","end":"2026-12"}})
        self.assertTrue(validate_capsule(obj)["valid"])
        obj["records"]["claims"][0]["qualifiers"][-1]["value"]={"type":"date_range","start":"2027","end":"2026"}
        self.assertCode("INVALID_DATE_RANGE",obj)

    def test_typed_polarity_modality_uncertainty_and_scope(self):
        obj=copy.deepcopy(self.valid0); c=obj["records"]["claims"][0]
        c["polarity"]={"state":"present","value":{"type":"polarity","value":"negative"}}
        c["modality"]={"state":"present","value":{"type":"modality","value":"planned"}}
        c["uncertainty"]={"state":"present","value":{"type":"uncertainty","kind":"qualitative","value":{"type":"string","value":"low"}}}
        c["qualifiers"].append({"key":"scope","state":"present","value":{"type":"scope","kind":"temporal","value":"at FID"}})
        self.assertTrue(validate_capsule(obj)["valid"])

    def test_explicit_empty_unknown_and_unresolved_states(self):
        obj=copy.deepcopy(self.valid0)
        obj["records"]["claims"][0]["qualifiers"] += [
            {"key":"empty","state":"explicit_empty"},
            {"key":"unknown","state":"unknown"},
            {"key":"unresolved","state":"unresolved"},
            {"key":"unsupported","state":"unsupported"}]
        self.assertTrue(validate_capsule(obj)["valid"])

    def test_contradictory_claims_remain_distinct(self):
        obj=copy.deepcopy(self.valid0)
        a=copy.deepcopy(obj["records"]["claims"][0]);b=copy.deepcopy(a)
        b["id"]="CL_CONTRADICTORY";b["polarity"]={"state":"present","value":{"type":"string","value":"negative"}}
        obj["records"]["claims"].append(b)
        obj["records"]["contexts"][0]["claim_refs"].append(b["id"])
        self.assertTrue(validate_capsule(obj)["valid"])
        self.assertEqual(len([c for c in obj["records"]["claims"] if c["predicate_ref"]==a["predicate_ref"]]),2)

    def test_unknown_state_cannot_carry_value(self):
        obj=copy.deepcopy(self.valid0)
        obj["records"]["claims"][0]["qualifiers"].append({"key":"unknown_with_value","state":"unknown","value":{"type":"string","value":"x"}})
        self.assertCode("UNEXPECTED_STATE_VALUE",obj)

    def test_uncertainty_value_is_typed(self):
        obj=copy.deepcopy(self.valid0)
        obj["records"]["claims"][0]["uncertainty"]={"state":"present","value":{"type":"uncertainty","kind":"qualitative","value":"low"}}
        self.assertCode("EXPECTED_OBJECT",obj)
    def test_noncanonical_float_rejected(self):
        with self.assertRaises(ValidationError) as cm: canonical_bytes({"value":1.25})
        self.assertEqual(cm.exception.code,"FLOAT_NOT_CANONICAL")

    def test_invalid_calendar_date_rejected(self):
        obj=copy.deepcopy(self.valid0)
        obj["records"]["claims"][0]["qualifiers"].append({"key":"bad_date","state":"present","value":{"type":"date","value":"2026-13"}})
        self.assertCode("INVALID_DATE",obj)

    def test_context_membership_must_be_bidirectional(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["contexts"][0]["claim_refs"].remove("CL001")
        self.assertCode("CONTEXT_MEMBERSHIP_MISMATCH",obj)

    def test_evidence_and_excerpt_source_must_match(self):
        obj=copy.deepcopy(self.valid0);obj["records"]["evidence"][0]["source_id"]="S002"
        self.assertCode("EVIDENCE_SOURCE_MISMATCH",obj)

    def test_json_schema_declares_all_canonical_collections_and_typed_values(self):
        schema=json.loads((ROOT/"schema"/"canonical_capsule.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["schema_version"]["const"],"0.3S.1")
        self.assertIn("quantity",str(schema["$defs"]["typedValue"]))
        self.assertIn("date_range",str(schema["$defs"]["typedValue"]))
        self.assertIn("polarity",str(schema["$defs"]["typedValue"]))
    def test_duplicate_json_key_rejected(self):
        with self.assertRaises(ValidationError) as cm: parse_json('{"x":1,"x":2}')
        self.assertEqual(cm.exception.code,"JSON_DUPLICATE_KEY")

    def test_trailing_garbage_rejected(self):
        with self.assertRaises(ValidationError) as cm: parse_json('{"x":1} trailing')
        self.assertEqual(cm.exception.code,"JSON_INVALID")

if __name__=="__main__": unittest.main()
