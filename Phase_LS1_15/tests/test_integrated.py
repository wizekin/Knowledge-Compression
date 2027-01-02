import json
import subprocess
import sys
import sqlite3
import tempfile
import unittest
from pathlib import Path

from Phase_LS1_15.evaluate_integrated import graph_features, summarize, validate_inputs

class IntegratedTests(unittest.TestCase):
    def test_graph_features_same_and_direct_and_path(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "graph.sqlite"
            con = sqlite3.connect(db)
            con.row_factory = sqlite3.Row
            con.executescript("""
                CREATE TABLE synsets(synset_id TEXT PRIMARY KEY, pos TEXT, ss_type TEXT, gloss TEXT);
                CREATE TABLE members(synset_id TEXT, lemma TEXT);
                CREATE TABLE relations(source_synset_id TEXT, symbol TEXT, target_synset_id TEXT,
                                       target_pos TEXT, source_target TEXT);
                INSERT INTO synsets VALUES ('a','n','n','A'), ('b','n','n','B'), ('c','n','n','C');
                INSERT INTO relations VALUES ('a','@','b','n',''), ('b','@','c','n','');
            """)
            same = graph_features(con, "a", "a")
            direct = graph_features(con, "a", "b")
            path = graph_features(con, "a", "c")
            self.assertTrue(same["same_synset"])
            self.assertTrue(direct["direct_relation"])
            self.assertEqual(path["minimum_path_depth"], 2)
            self.assertTrue(path["reachable_within_three_hops"])
            con.close()

    def test_missing_prediction_ids_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            bench = root / "benchmark.jsonl"
            qual = root / "qualification.json"
            pred = root / "pred"
            pred.mkdir()
            row = {"id":"x","split":"test","label":True,"source":"s","lemma":"a","pos":"n"}
            bench.write_text(json.dumps(row)+"\n", encoding="utf-8")
            import hashlib
            digest = hashlib.sha256(bench.read_bytes()).hexdigest()
            qual.write_text(json.dumps({"format":"KC-LS111-SOURCE-QUALIFIED-BENCHMARK",
                "status":"frozen","primary_benchmark":{"sha256":digest}}),encoding="utf-8")
            for name in ("ls12","ls13","ls15"):
                (pred/f"{name}.jsonl").write_text(json.dumps({"id":"wrong"})+"\n",encoding="utf-8")
            with self.assertRaises(ValueError):
                validate_inputs(bench, qual, pred)

    def test_summary_empty_and_unavailable(self):
        result = summarize([{"gold":True,"graph":{"available":False}}])
        self.assertEqual(result["graph_available"], 0)
        self.assertEqual(result["graph_availability"], 0.0)


    def test_direct_script_execution_resolves_repository_imports(self):
        script = Path(__file__).resolve().parents[1] / "evaluate_integrated.py"
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [sys.executable, str(script), "--help"],
                cwd=folder, capture_output=True, text=True, timeout=30,
            )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("--database", result.stdout)

if __name__ == "__main__":
    unittest.main()
