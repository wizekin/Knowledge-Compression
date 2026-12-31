import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_benchmark import build
from freeze_benchmark import freeze


def row(identifier, split):
    return {"id": identifier, "source": "WiC-v1.0", "domain": "general",
            "split": split, "lemma": "bank", "sentence1": f"bank usage {identifier} one two three",
            "sentence2": f"bank usage context {identifier} four five six", "label": True}


class FreezeBenchmarkTests(unittest.TestCase):
    def test_freeze_binds_hash_and_source_registry(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.jsonl"
            source.write_text("\n".join(json.dumps(r) for r in
                (row("dev", "development"), row("test", "test"))) + "\n", encoding="utf-8")
            registry = root / "registry.json"
            registry.write_text(json.dumps({"version": "1", "sources": {
                "WiC-v1.0": {"license": "CC BY-NC 4.0"}}}), encoding="utf-8")
            provenance = root / "wic.provenance.json"
            provenance.write_text(json.dumps({"source": "WiC-v1.0",
                "archive_sha256": "a" * 64}), encoding="utf-8")
            benchmark, manifest, frozen = root / "benchmark.jsonl", root / "manifest.json", root / "frozen.json"
            build([source], benchmark, manifest, registry, [provenance])
            result = freeze(benchmark, manifest, registry, frozen)
            self.assertEqual(result["status"], "frozen")
            self.assertEqual(result["instance_count"], 2)
            self.assertEqual(result["sources"]["WiC-v1.0"]["license"], "CC BY-NC 4.0")

    def test_freeze_rejects_unregistered_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.jsonl"
            source.write_text("\n".join(json.dumps(r) for r in
                (row("dev", "development"), row("test", "test"))) + "\n", encoding="utf-8")
            registry = root / "registry.json"
            registry.write_text(json.dumps({"version": "1", "sources": {}}), encoding="utf-8")
            provenance = root / "wic.provenance.json"
            provenance.write_text(json.dumps({"source": "WiC-v1.0",
                "archive_sha256": "a" * 64}), encoding="utf-8")
            benchmark, manifest = root / "benchmark.jsonl", root / "manifest.json"
            build([source], benchmark, manifest, registry, [provenance])
            with self.assertRaises(ValueError):
                freeze(benchmark, manifest, registry, root / "frozen.json")


if __name__ == "__main__":
    unittest.main()
