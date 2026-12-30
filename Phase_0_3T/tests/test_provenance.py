from __future__ import annotations
import copy, json, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from provenance import ProvenanceError, build_provenance, canonical_json_bytes, sha256, verify_provenance


def load_capsule(name="phase0_migrated.json"):
    return json.loads((REPO / "Phase_0_3S" / "fixtures" / name).read_text(encoding="utf-8"))


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.capsule = load_capsule()
        self.manifest, self.snapshots = build_provenance(self.capsule)
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for rel, data in self.snapshots.items():
            target = self.root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)

    def tearDown(self):
        self.tmp.cleanup()

    def test_manifest_and_all_declared_hashes_verify(self):
        result = verify_provenance(self.capsule, self.manifest, self.root)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["snapshots_verified"], 3)
        self.assertGreater(result["locators_verified"], 0)
        self.assertGreater(result["evidence_spans_verified"], 0)
        self.assertGreater(result["canonical_records_verified"], 0)

    def test_snapshot_bytes_are_exact_utf8_segment_concatenation(self):
        source = self.capsule["records"]["sources"][0]
        entry = self.manifest["snapshots"][0]
        data = (self.root / entry["path"]).read_bytes()
        self.assertTrue(data.startswith(source["captured_excerpt"].encode("utf-8")))
        for locator in self.manifest["locators"]:
            if locator["snapshot_id"] == entry["snapshot_id"]:
                selected = data[locator["start_byte"]:locator["end_byte_exclusive"]]
                self.assertEqual(sha256(selected), locator["text_sha256"])

    def test_publisher_locator_is_not_misrepresented_as_local_resolution(self):
        external = [x for x in self.manifest["locators"] if x["publisher_locator"]]
        self.assertTrue(external)
        self.assertTrue(all(x["publisher_locator_status"] == "not_resolved_against_local_snapshot" for x in external))

    def test_full_document_hash_is_explicitly_uncomputed(self):
        self.assertEqual(self.manifest["uncomputed_hashes"][0]["scope"], "complete_publisher_document_bytes")
        self.assertFalse(self.manifest["snapshot_policy"]["publisher_document_bytes_included"])

    def test_capture_excerpt_and_capsule_paraphrase_are_distinct_segment_kinds(self):
        kinds = {x["kind"] for x in self.manifest["locators"]}
        self.assertIn("captured_source_excerpt", kinds)
        self.assertIn("capsule_excerpt_text", kinds)

    def test_publication_date_is_not_treated_as_version(self):
        identity = self.manifest["snapshots"][0]["identity"]
        self.assertEqual(identity["edition"]["state"], "declared")
        self.assertEqual(identity["version"]["state"], "unknown")

    def test_source_version_change_creates_new_snapshot_identity(self):
        changed = copy.deepcopy(self.capsule)
        changed["records"]["sources"][0]["version"] = "version-2"
        changed_manifest, _ = build_provenance(changed)
        old = self.manifest["snapshots"][0]["snapshot_id"]
        new = next(x["snapshot_id"] for x in changed_manifest["snapshots"] if x["source_id"] == "S001")
        self.assertNotEqual(old, new)

    def test_source_content_change_creates_new_snapshot_identity(self):
        changed = copy.deepcopy(self.capsule)
        changed["records"]["sources"][0]["captured_excerpt"] += " Updated."
        changed_manifest, _ = build_provenance(changed)
        old = self.manifest["snapshots"][0]["snapshot_id"]
        new = next(x["snapshot_id"] for x in changed_manifest["snapshots"] if x["source_id"] == "S001")
        self.assertNotEqual(old, new)

    def test_manifest_snapshot_path_traversal_is_rejected(self):
        bad = copy.deepcopy(self.manifest)
        bad["snapshots"][0]["path"] = "../../outside.txt"
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(self.capsule, bad, self.root)
        self.assertEqual(cm.exception.code, "UNSAFE_SNAPSHOT_PATH")
    def test_snapshot_tampering_is_rejected(self):
        entry = self.manifest["snapshots"][0]
        path = self.root / entry["path"]
        path.write_bytes(path.read_bytes() + b"x")
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(self.capsule, self.manifest, self.root)
        self.assertEqual(cm.exception.code, "SNAPSHOT_HASH_MISMATCH")

    def test_manifest_cannot_be_replayed_against_changed_capsule(self):
        changed = copy.deepcopy(self.capsule)
        changed["records"]["entities"][0]["label"] += " changed"
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(changed, self.manifest, self.root)
        self.assertEqual(cm.exception.code, "CAPSULE_HASH_MISMATCH")

    def test_invalid_locator_range_is_rejected(self):
        bad = copy.deepcopy(self.manifest)
        bad["locators"][0]["end_byte_exclusive"] = 10**9
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(self.capsule, bad, self.root)
        self.assertEqual(cm.exception.code, "INVALID_BYTE_RANGE")

    def test_locator_must_match_canonical_excerpt_text_even_if_hash_is_rewritten(self):
        bad = copy.deepcopy(self.manifest)
        locator = next(x for x in bad["locators"] if x["kind"] == "capsule_excerpt_text")
        locator["start_byte"] += 1
        locator["text_sha256"] = sha256((self.root / next(s["path"] for s in bad["snapshots"] if s["snapshot_id"] == locator["snapshot_id"])).read_bytes()[locator["start_byte"]:locator["end_byte_exclusive"]])
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(self.capsule, bad, self.root)
        self.assertEqual(cm.exception.code, "LOCATOR_CAPSULE_TEXT_MISMATCH")

    def test_evidence_span_must_match_canonical_evidence_link(self):
        bad = copy.deepcopy(self.manifest)
        bad["evidence_spans"][0]["excerpt_id"] = "S001_EX5"
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(self.capsule, bad, self.root)
        self.assertEqual(cm.exception.code, "EVIDENCE_RECORD_LINK_MISMATCH")

    def test_opaque_legacy_evidence_hash_change_changes_snapshot_identity(self):
        changed = copy.deepcopy(self.capsule)
        changed["records"]["sources"][0]["evidence_notes_sha256"] = "0" * 64
        changed_manifest, _ = build_provenance(changed)
        old = self.manifest["snapshots"][0]["snapshot_id"]
        new = next(x["snapshot_id"] for x in changed_manifest["snapshots"] if x["source_id"] == "S001")
        self.assertNotEqual(old, new)
    def test_evidence_span_cannot_be_repointed(self):
        bad = copy.deepcopy(self.manifest)
        bad["evidence_spans"][0]["start_byte"] += 1
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(self.capsule, bad, self.root)
        self.assertEqual(cm.exception.code, "EVIDENCE_SPAN_MISMATCH")

    def test_canonical_record_hash_detects_single_record_change(self):
        changed = copy.deepcopy(self.capsule)
        changed["records"]["claims"][0]["human_gloss"] += " altered"
        with self.assertRaises(ProvenanceError) as cm:
            verify_provenance(changed, self.manifest, self.root)
        self.assertEqual(cm.exception.code, "CAPSULE_HASH_MISMATCH")

    def test_canonical_json_is_stable_and_rejects_floats(self):
        self.assertEqual(canonical_json_bytes({"b": 2, "a": 1}), b'{"a":1,"b":2}')
        with self.assertRaises(ProvenanceError) as cm:
            canonical_json_bytes({"quantity": 1.5})
        self.assertEqual(cm.exception.code, "FLOAT_NOT_CANONICAL")

    def test_phase02_includes_distinct_source_snapshot(self):
        capsule = load_capsule("phase02_migrated.json")
        manifest, snapshots = build_provenance(capsule)
        self.assertEqual(len(manifest["snapshots"]), 4)
        self.assertEqual(len(snapshots), 4)


if __name__ == "__main__":
    unittest.main()
