import unittest
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Phase_LS1_1"))
from audit_wndb import parse_data_record

class WNDBRecordParserTests(unittest.TestCase):
    def test_phase_manifest_supplies_all_required_audit_arguments(self):
        manifest = json.loads((ROOT / "Phase_LS1_1" / "phase.json").read_text(encoding="utf-8"))
        command = manifest["run_command"]
        for argument in ("--source-zip", "--database", "--output"):
            self.assertIn(argument, command)
        self.assertEqual(command[command.index("--source-zip") + 1],
                         "Phase_LS1_1/output/english-wordnet-2026.zip")
        self.assertEqual(command[command.index("--database") + 1],
                         "Phase_LS1_1/output/lexicon.sqlite")
        self.assertEqual(command[command.index("--output") + 1],
                         "Phase_LS1_1/output/wndb_coverage_audit.json")

    def test_verb_pointer_records_and_frame_records_are_both_counted(self):
        fields = "00001740 00 v 01 breathe 00 1 @ 00004245 v 0000 2 + 01 00 + 02 00".split()
        parsed = parse_data_record(fields, "verb")
        self.assertEqual(parsed["word_count"], 1)
        self.assertEqual(parsed["pointer_count"], 1)
        self.assertEqual(parsed["synset_pointer_records"], 1)
        self.assertEqual(parsed["lexical_pointer_records"], 0)
    def test_verb_without_pointers_can_have_frames(self):
        fields = "00001740 00 v 01 breathe 00 0 1 + 01 00".split()
        self.assertEqual(parse_data_record(fields, "verb")["pointer_count"], 0)
    def test_verb_without_pointer_or_frame_section_is_valid(self):
        fields = "00001740 00 v 01 breathe 00 0".split()
        self.assertEqual(parse_data_record(fields, "verb")["pointer_count"], 0)

    def test_adjective_satellite_records_have_no_extra_head_fields(self):
        fields = "00000001 00 s 01 able 0 0".split()
        self.assertEqual(parse_data_record(fields, "adj")["word_count"], 1)
    def test_adjective_satellite_extra_fields_are_rejected(self):
        fields = "00000001 00 s 01 able 0 0 able 00".split()
        with self.assertRaisesRegex(ValueError, "Unexpected trailing"):
            parse_data_record(fields, "adj")

    def test_duplicate_normalized_members_are_counted_as_one_membership(self):
        fields = "00000001 00 n 02 entity 0 Entity 0 0".split()
        parsed = parse_data_record(fields, "noun")
        self.assertEqual(parsed["word_count"], 2)
        self.assertEqual(len(set(parsed["member_lemmas"])), 1)

    def test_noun_record_with_no_trailing_fields(self):
        fields = "00000001 00 n 01 entity 00 0".split()
        self.assertEqual(parse_data_record(fields, "noun")["pointer_count"], 0)
    def test_truncated_pointer_record_is_rejected(self):
        fields = "00000001 00 n 01 entity 00 1 @ 00000002 n".split()
        with self.assertRaisesRegex(ValueError, "Truncated pointer"):
            parse_data_record(fields, "noun")
    def test_unexpected_noun_trailing_fields_are_rejected(self):
        fields = "00000001 00 n 01 entity 00 0 extra".split()
        with self.assertRaisesRegex(ValueError, "Unexpected trailing"):
            parse_data_record(fields, "noun")

if __name__ == "__main__":
    unittest.main()
