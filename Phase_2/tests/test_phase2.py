import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from provenance import ProvenanceError, build_provenance, verify_provenance, canonical_json_bytes, _manifest_digest

ROOT = Path(__file__).resolve().parents[1]
RAW = (ROOT / "fixtures/source_record.json").read_bytes()
SOURCE = json.loads((ROOT / "fixtures/source_identity.json").read_text())
PROJECTION = json.loads((ROOT / "fixtures/canonical_projection.json").read_text())
MAPPINGS = [
    {"mapping_id": "F-PUBLISHER", "source_id": SOURCE["id"], "source_pointer": "/publisher", "canonical_pointer": "/publisher"},
    {"mapping_id": "F-ACTIVE", "source_id": SOURCE["id"], "source_pointer": "/record/active", "canonical_pointer": "/active"},
    {"mapping_id": "F-COUNT", "source_id": SOURCE["id"], "source_pointer": "/record/count", "canonical_pointer": "/count"},
    {"mapping_id": "F-NAME", "source_id": SOURCE["id"], "source_pointer": "/record/name", "canonical_pointer": "/name"},
    {"mapping_id": "F-NOTE", "source_id": SOURCE["id"], "source_pointer": "/record/note", "canonical_pointer": "/note"},
    {"mapping_id": "F-ALT-NAME", "source_id": SOURCE["id"], "source_pointer": "/record/alternate_name", "canonical_pointer": "/alternate_name", "source_missing_state": "unknown", "target_state": "unknown"},
]


class Phase2Tests(unittest.TestCase):
    def reseal_manifest(self, manifest):
        manifest["manifest_sha256"] = _manifest_digest(manifest)

    def bundle(self, source=SOURCE, raw=RAW, mappings=MAPPINGS):
        return build_provenance([source], {source["id"]: raw}, mappings)

    def test_fixture_field_links_and_snapshot_verify(self):
        manifest, snapshots = self.bundle()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel, data in snapshots.items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
            result = verify_provenance(manifest, root, {SOURCE["id"]: RAW}, PROJECTION)
        self.assertEqual(result["snapshots_verified"], 1)
        self.assertEqual(result["field_links_verified"], 6)
        self.assertEqual(result["complete_document_snapshots"], 0)

    def test_snapshot_byte_mutation_rejected(self):
        manifest, snapshots = self.bundle()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rel, data = next(iter(snapshots.items()))
            p = root / rel
            p.parent.mkdir(parents=True)
            p.write_bytes(data + b" ")
            with self.assertRaisesRegex(ProvenanceError, "SNAPSHOT_CONTENT_MISMATCH"):
                verify_provenance(manifest, root)

    def test_identity_change_changes_snapshot_id(self):
        m1, _ = self.bundle()
        changed = dict(SOURCE, version={"state": "declared", "value": "fixture-v2"})
        mappings = [dict(x, source_id=changed["id"]) for x in MAPPINGS]
        m2, _ = self.bundle(source=changed, mappings=mappings)
        self.assertNotEqual(m1["snapshots"][0]["snapshot_id"], m2["snapshots"][0]["snapshot_id"])

    def test_partial_capture_never_claimed_complete(self):
        partial = dict(SOURCE, capture_completeness="partial_excerpt_bundle")
        mappings = [dict(x, source_id=partial["id"]) for x in MAPPINGS]
        manifest, _ = self.bundle(source=partial, mappings=mappings)
        row = manifest["snapshots"][0]
        self.assertFalse(row["publisher_document_bytes_included"])
        self.assertEqual(row["capture_completeness"], "partial_excerpt_bundle")

    def test_duplicate_mapping_id_rejected(self):
        mappings = MAPPINGS + [dict(MAPPINGS[0])]
        with self.assertRaisesRegex(ProvenanceError, "DUPLICATE_MAPPING_ID"):
            self.bundle(mappings=mappings)

    def test_duplicate_source_field_mapping_rejected(self):
        mappings = MAPPINGS + [dict(MAPPINGS[0], mapping_id="F-PUBLISHER-DUP")]
        with self.assertRaisesRegex(ProvenanceError, "DUPLICATE_SOURCE_FIELD_MAPPING"):
            self.bundle(mappings=mappings)

    def test_missing_source_field_requires_declared_state(self):
        bad = [dict(MAPPINGS[0], source_pointer="/does/not/exist", target_state="unknown")]
        with self.assertRaisesRegex(ProvenanceError, "MISSING_SOURCE_STATE_REQUIRED"):
            self.bundle(mappings=bad)

    def test_missing_field_requires_explicit_state(self):
        bad = [dict(MAPPINGS[-1], source_missing_state=None, target_state="unknown")]
        with self.assertRaisesRegex(ProvenanceError, "MISSING_SOURCE_STATE_REQUIRED"):
            self.bundle(mappings=bad)

    def test_wrong_canonical_projection_rejected(self):
        manifest, snapshots = self.bundle()
        changed = json.loads(json.dumps(PROJECTION))
        changed["active"]["value"]["value"] = True
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel, data in snapshots.items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
            with self.assertRaisesRegex(ProvenanceError, "CANONICAL_FIELD_MISMATCH"):
                verify_provenance(manifest, root, canonical_projection=changed)

    def test_unsafe_snapshot_path_rejected(self):
        manifest, _ = self.bundle()
        manifest["snapshots"][0]["path"] = "../outside.bin"
        self.reseal_manifest(manifest)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ProvenanceError, "UNSAFE_SNAPSHOT_PATH"):
                verify_provenance(manifest, Path(tmp))

    def test_manifest_mutation_without_resealing_is_rejected(self):
        manifest, _ = self.bundle()
        manifest["field_provenance"].pop()
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ProvenanceError, "MANIFEST_INTEGRITY_MISMATCH"):
                verify_provenance(manifest, Path(tmp))

    def test_float_rejected_in_canonical_hash_scope(self):
        with self.assertRaisesRegex(ProvenanceError, "FLOAT_NOT_CANONICAL"):
            canonical_json_bytes({"x": 1.5})

    def test_document_bytes_must_match_declared_sources(self):
        with self.assertRaisesRegex(ProvenanceError, "UNDECLARED_SOURCE_BYTES"):
            build_provenance([SOURCE], {SOURCE["id"]: RAW, "EXTRA": b"x"}, MAPPINGS)

    def test_field_source_must_match_snapshot_source(self):
        manifest, snapshots = self.bundle()
        manifest["field_provenance"][0]["source_id"] = "OTHER-SOURCE"
        self.reseal_manifest(manifest)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel, data in snapshots.items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
            with self.assertRaisesRegex(ProvenanceError, "FIELD_SOURCE_SNAPSHOT_MISMATCH"):
                verify_provenance(manifest, root)

    def test_digest_scope_and_field_hash_mutation(self):
        manifest, snapshots = self.bundle()
        manifest["field_provenance"][0]["source_locator"]["value_sha256"] = "0" * 64
        self.reseal_manifest(manifest)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel, data in snapshots.items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
            with self.assertRaisesRegex(ProvenanceError, "FIELD_VALUE_HASH_MISMATCH"):
                verify_provenance(manifest, root)


if __name__ == "__main__":
    unittest.main()
