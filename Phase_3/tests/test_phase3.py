import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "Phase_1"))
from acquisition import AcquisitionError, acquire, verify_text_provenance, write_outputs
from knowledge_capsule import validate_capsule

SOURCE_BYTES = (ROOT / "fixtures/source.txt").read_bytes()
SPEC = json.loads((ROOT / "fixtures/acquisition_spec.json").read_text(encoding="utf-8"))


class Phase3Tests(unittest.TestCase):
    def build(self, raw=SOURCE_BYTES, spec=SPEC):
        return acquire(raw, copy.deepcopy(spec))

    def test_fixture_extracts_only_explicit_rule_matches(self):
        capsule, manifest, residuals, report = self.build()
        result = validate_capsule(capsule)
        self.assertTrue(result["valid"])
        self.assertEqual(report["source_lines"], 5)
        self.assertEqual(report["matched_statements"], 4)
        self.assertEqual(report["unmatched_lines"], 1)
        self.assertEqual(report["ambiguous_lines"], 0)
        self.assertEqual(len(capsule["records"]["claims"]), 4)
        self.assertEqual(len(capsule["records"]["entities"]), 6)
        self.assertEqual(len(residuals), 1)

    def test_unmatched_line_is_preserved_exactly(self):
        _, _, residuals, _ = self.build()
        self.assertEqual(residuals[0]["classification"], "unmatched")
        self.assertEqual(residuals[0]["raw_text"], "Unmapped sentence remains untouched.\n")
        self.assertEqual(residuals[0]["candidate_rule_ids"], [])

    def test_source_spans_and_claim_evidence_links_verify(self):
        capsule, manifest, residuals, _ = self.build()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, SOURCE_BYTES, out)
            result = verify_text_provenance(manifest, out, capsule)
        self.assertTrue(result["valid"])
        self.assertEqual(result["snapshot_bytes_verified"], len(SOURCE_BYTES))
        self.assertEqual(result["excerpt_spans_verified"], 4)

    def test_utf8_byte_offsets_not_character_offsets(self):
        capsule, manifest, _, _ = self.build()
        row = next(x for x in manifest["excerpt_locators"] if x["line_number"] == 4)
        excerpt = next(x for x in capsule["records"]["excerpts"] if x["id"] == row["excerpt_id"])
        raw_slice = SOURCE_BYTES[row["byte_start"]:row["byte_end"]]
        self.assertEqual(raw_slice.decode("utf-8"), excerpt["text"])
        self.assertGreater(row["byte_end"] - row["byte_start"], len(excerpt["text"]))

    def test_ambiguous_surface_rule_is_residual_not_a_claim(self):
        spec = copy.deepcopy(SPEC)
        duplicate = copy.deepcopy(spec["rules"][0])
        duplicate["rule_id"] = "RULE-LOCATED-IN-ALTERNATE"
        duplicate["predicate_id"] = "PRED-LOCATED-IN-ALT"
        duplicate["predicate_label"] = "alternate located in"
        spec["rules"].append(duplicate)
        capsule, _, residuals, report = self.build(spec=spec)
        self.assertEqual(report["ambiguous_lines"], 3)
        self.assertEqual(report["matched_statements"], 1)
        self.assertTrue(all(x["classification"] == "ambiguous" for x in residuals if x["line_number"] in (1, 2, 4)))
        self.assertEqual(len(capsule["records"]["claims"]), 1)

    def test_alias_collision_fails_closed(self):
        spec = copy.deepcopy(SPEC)
        spec["entities"][1]["aliases"].append("Lingen")
        with self.assertRaisesRegex(AcquisitionError, "ALIAS_COLLISION"):
            self.build(spec=spec)

    def test_unknown_entity_reference_in_rule_rejected(self):
        spec = copy.deepcopy(SPEC)
        spec["rules"][0]["subject_entity_ids"].append("ENT-NOT-DECLARED")
        with self.assertRaisesRegex(AcquisitionError, "UNKNOWN_SUBJECT_ENTITY"):
            self.build(spec=spec)

    def test_role_order_must_match_declared_predicate_order(self):
        spec = copy.deepcopy(SPEC)
        spec["rules"][0]["ordered_roles"] = ["location", "subject"]
        with self.assertRaisesRegex(AcquisitionError, "INVALID_RULE_ROLE_ORDER"):
            self.build(spec=spec)

    def test_multiple_rule_matches_do_not_emit_claim(self):
        spec = copy.deepcopy(SPEC)
        spec["rules"][1]["infix"] = " is located in "
        spec["rules"][1]["subject_entity_ids"] = ["ENT-LINGEN"]
        spec["rules"][1]["object_entity_ids"] = ["ENT-GERMANY"]
        raw = b"Lingen is located in Germany.\n"
        capsule, _, residuals, report = self.build(raw=raw, spec=spec)
        self.assertEqual(report["ambiguous_lines"], 1)
        self.assertEqual(capsule["records"]["claims"], [])
        self.assertEqual(residuals[0]["candidate_rule_ids"], ["RULE-LOCATED-IN", "RULE-OPERATES"])

    def test_snapshot_mutation_rejected(self):
        capsule, manifest, residuals, _ = self.build()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, SOURCE_BYTES, out)
            path = out / manifest["snapshot"]["path"]
            path.write_bytes(path.read_bytes() + b"tamper")
            with self.assertRaisesRegex(AcquisitionError, "SNAPSHOT_CONTENT_MISMATCH"):
                verify_text_provenance(manifest, out, capsule)

    def test_excerpt_mutation_rejected(self):
        capsule, manifest, residuals, _ = self.build()
        capsule["records"]["excerpts"][0]["text"] += " altered"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, SOURCE_BYTES, out)
            with self.assertRaisesRegex(AcquisitionError, "EXCERPT_BYTES_MISMATCH"):
                verify_text_provenance(manifest, out, capsule)

    def test_out_of_range_locator_rejected(self):
        capsule, manifest, residuals, _ = self.build()
        manifest["excerpt_locators"][0]["byte_end"] = len(SOURCE_BYTES) + 1
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, SOURCE_BYTES, out)
            with self.assertRaisesRegex(AcquisitionError, "INVALID_BYTE_RANGE"):
                verify_text_provenance(manifest, out, capsule)

    def test_multi_line_excerpt_locator_rejected(self):
        capsule, manifest, residuals, _ = self.build()
        manifest["excerpt_locators"][0]["byte_end"] = manifest["excerpt_locators"][1]["byte_end"]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, SOURCE_BYTES, out)
            with self.assertRaisesRegex(AcquisitionError, "LOCATOR_CROSSES_LINE"):
                verify_text_provenance(manifest, out, capsule)

    def test_tampered_line_number_rejected(self):
        capsule, manifest, residuals, _ = self.build()
        manifest["excerpt_locators"][0]["line_number"] = 99
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, SOURCE_BYTES, out)
            with self.assertRaisesRegex(AcquisitionError, "LOCATOR_LINE_NUMBER_MISMATCH"):
                verify_text_provenance(manifest, out, capsule)

    def test_duplicate_excerpt_locator_rejected(self):
        capsule, manifest, residuals, _ = self.build()
        manifest["excerpt_locators"].append(copy.deepcopy(manifest["excerpt_locators"][0]))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, SOURCE_BYTES, out)
            with self.assertRaisesRegex(AcquisitionError, "DUPLICATE_OR_MISSING_EXCERPT_LOCATOR"):
                verify_text_provenance(manifest, out, capsule)

    def test_crlf_line_endings_are_preserved_and_offsets_verified(self):
        raw = b"Lingen is located in Germany.\r\nNot mapped.\r\n"
        capsule, manifest, residuals, _ = self.build(raw=raw)
        self.assertEqual(residuals[0]["raw_text"], "Not mapped.\r\n")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, raw, out)
            result = verify_text_provenance(manifest, out, capsule)
        self.assertEqual(result["excerpt_spans_verified"], 1)

    def test_cr_only_line_endings_are_supported(self):
        raw = b"Lingen is located in Germany.\\rNot mapped.\\r"
        capsule, manifest, residuals, _ = self.build(raw=raw)
        self.assertEqual(residuals[0]["raw_text"], "Not mapped.\\r")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_outputs(capsule, manifest, residuals, {}, raw, out)
            result = verify_text_provenance(manifest, out, capsule)
        self.assertEqual(result["excerpt_spans_verified"], 1)

    def test_invalid_utf8_rejected(self):
        with self.assertRaisesRegex(AcquisitionError, "SOURCE_NOT_UTF8"):
            self.build(raw=b"bad\xfftext")

    def test_output_is_deterministic(self):
        a = self.build()
        b = self.build()
        self.assertEqual(a[0], b[0])
        self.assertEqual(a[1], b[1])
        self.assertEqual(a[2], b[2])
        self.assertEqual(a[3], b[3])


if __name__ == "__main__":
    unittest.main()
