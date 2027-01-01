from __future__ import annotations
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from Phase_LS1_11.qualify_sources import qualify

SOURCES = {
    "DANTE": {"license": "CC-BY-4.0", "publisher": "Foras na Gaeilge"},
    "Simple-Wiktionary-Wiktextract": {"license": "CC-BY-SA-4.0 AND GFDL", "publisher": "Wiktionary contributors"},
    "Wikidata-Lexemes": {"license": "CC0-1.0", "publisher": "Wikimedia Foundation"},
}
FAMILIES = {
    "DANTE": "dante-foras-na-gaeilge",
    "Simple-Wiktionary-Wiktextract": "simple-english-wiktionary",
    "Wikidata-Lexemes": "wikidata-lexicographical-data",
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fixture_rows(source, test_lemmas):
    rows = []
    split_lemmas = [(f"{source}-test-{i:02d}", "test") for i in range(test_lemmas)]
    split_lemmas += [(f"{source}-train", "train"), (f"{source}-validation", "validation")]
    for lemma, split in split_lemmas:
        n = 3 if split == "test" else 1
        for label in (True, False):
            for i in range(n):
                key = f"{lemma}-{label}-{i}"
                rows.append({
                    "id": f"id-{key}", "source": source, "source_family": FAMILIES[source],
                    "license": SOURCES[source]["license"], "split": split, "lemma": lemma,
                    "sentence1": f"First context {key}.", "sentence2": f"Second context {key}.",
                    "label": label, "label_method": "same_sense_id" if label else "different_sense_ids",
                    "sense_ids": ["sense-a", "sense-a" if label else "sense-b"],
                    "sense_evidence_ids": [f"e1-{key}", f"e2-{key}"],
                    "source_record_ids": [f"r1-{key}", f"r2-{key}"],
                })
    return rows

class QualifySourcesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.candidate = self.root / "candidate.jsonl"
        self.manifest = self.root / "candidate_manifest.json"
        self.registry = self.root / "registry.json"
        self.primary = self.root / "primary.jsonl"
        self.supplementary = self.root / "supplementary"
        self.report = self.root / "report.json"
        self.registry.write_text(json.dumps({"sources": SOURCES}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def write_inputs(self, rows):
        payload = "".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows).encode()
        self.candidate.write_bytes(payload)
        manifest = {
            "format": "KC-LS110-THREE-SOURCE-CANDIDATE", "status": "candidate_not_frozen",
            "benchmark_sha256": digest(payload), "source_report": {s: {} for s in SOURCES},
            "source_registry_sha256": digest(self.registry.read_bytes()),
            "source_provenance": {"normalized_sha256": "a" * 64},
            "normalized_input_sha256": "b" * 64, "duplicate_and_template_audit": {},
            "split_policy": "global lemma split", "label_policy": "sense ID equality",
        }
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")

    def run_qualify(self):
        return qualify(self.candidate, self.manifest, self.registry,
                       self.primary, self.supplementary, self.report)

    def test_freezes_two_qualified_sources_and_keeps_wikidata_separate(self):
        rows = (fixture_rows("DANTE", 10) +
                fixture_rows("Simple-Wiktionary-Wiktextract", 10) +
                fixture_rows("Wikidata-Lexemes", 1))
        self.write_inputs(rows)
        result = self.run_qualify()
        self.assertEqual(result["status"], "frozen")
        self.assertEqual(result["primary_benchmark"]["sources"],
                         ["DANTE", "Simple-Wiktionary-Wiktextract"])
        self.assertFalse(result["source_report"]["Wikidata-Lexemes"]["qualified"])
        primary = [json.loads(x) for x in self.primary.read_text().splitlines()]
        self.assertFalse(any(x["source"] == "Wikidata-Lexemes" for x in primary))
        self.assertTrue((self.supplementary / "wikidata-lexemes.jsonl").is_file())

    def test_fails_closed_when_fewer_than_two_sources_qualify(self):
        rows = (fixture_rows("DANTE", 10) +
                fixture_rows("Simple-Wiktionary-Wiktextract", 1) +
                fixture_rows("Wikidata-Lexemes", 1))
        self.write_inputs(rows)
        with self.assertRaisesRegex(ValueError, "fewer than two independent sources"):
            self.run_qualify()

    def test_rejects_lemma_split_leakage(self):
        rows = fixture_rows("DANTE", 10) + fixture_rows("Simple-Wiktionary-Wiktextract", 10)
        rows[0]["lemma"], rows[-1]["lemma"], rows[-1]["split"] = "leaked", "leaked", "train"
        self.write_inputs(rows)
        with self.assertRaisesRegex(ValueError, "lemma leakage"):
            self.run_qualify()

    def test_rejects_candidate_hash_mismatch(self):
        self.write_inputs(fixture_rows("DANTE", 10) + fixture_rows("Simple-Wiktionary-Wiktextract", 10))
        self.candidate.write_text(self.candidate.read_text() + " ", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "candidate benchmark hash mismatch"):
            self.run_qualify()

    def test_rejects_registry_hash_mismatch(self):
        self.write_inputs(fixture_rows("DANTE", 10) + fixture_rows("Simple-Wiktionary-Wiktextract", 10))
        self.registry.write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "source registry hash mismatch"):
            self.run_qualify()

    def test_rejects_row_license_mismatch(self):
        rows = fixture_rows("DANTE", 10) + fixture_rows("Simple-Wiktionary-Wiktextract", 10)
        rows[0]["license"] = "CC0-1.0"
        self.write_inputs(rows)
        with self.assertRaisesRegex(ValueError, "row license disagrees"):
            self.run_qualify()

    def test_rejects_label_not_supported_by_sense_ids(self):
        rows = fixture_rows("DANTE", 10) + fixture_rows("Simple-Wiktionary-Wiktextract", 10)
        rows[0]["sense_ids"] = ["sense-a", "sense-b"]
        self.write_inputs(rows)
        with self.assertRaisesRegex(ValueError, "label disagrees with sense IDs"):
            self.run_qualify()

    def test_requires_both_labels_in_every_split(self):
        rows = fixture_rows("DANTE", 10) + fixture_rows("Simple-Wiktionary-Wiktextract", 10)
        rows = [r for r in rows if not (
            r["source"] == "DANTE" and r["split"] == "validation" and r["label"] is False
        )]
        self.write_inputs(rows)
        with self.assertRaisesRegex(ValueError, "fewer than two independent sources"):
            self.run_qualify()

if __name__ == "__main__":
    unittest.main()
