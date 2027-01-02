import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from Phase_LS1_14.build_semantic_network import (
    build_report, resolve_seed_synsets, retrieve, retrieve_from_synset,
)


def make_database(path: Path) -> None:
    connection = sqlite3.connect(path)
    connection.executescript("""
    CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE synsets(
        synset_id TEXT PRIMARY KEY, pos TEXT NOT NULL, ss_type TEXT NOT NULL,
        lex_filenum INTEGER NOT NULL, gloss TEXT NOT NULL
    );
    CREATE TABLE members(synset_id TEXT NOT NULL, lemma TEXT NOT NULL,
        PRIMARY KEY(synset_id, lemma));
    CREATE TABLE relations(
        source_synset_id TEXT NOT NULL, symbol TEXT NOT NULL,
        target_synset_id TEXT NOT NULL, target_pos TEXT NOT NULL,
        source_target TEXT NOT NULL
    );
    CREATE TABLE lexemes(
        lemma TEXT NOT NULL, pos TEXT NOT NULL, sense_order INTEGER NOT NULL,
        synset_id TEXT NOT NULL, PRIMARY KEY(lemma, pos, sense_order)
    );
    """)
    connection.executemany(
        "INSERT INTO metadata VALUES(?,?)",
        [("resource", "synthetic test fixture"), ("source_sha256", "fixture-hash")],
    )
    connection.executemany(
        "INSERT INTO synsets VALUES(?,?,?,?,?)",
        [
            ("n:0001", "n", "n", 0, "a financial institution"),
            ("n:0002", "n", "n", 0, "sloping land beside a river"),
            ("n:0003", "n", "n", 0, "a financial organization"),
            ("n:0004", "n", "n", 0, "an organization"),
        ],
    )
    connection.executemany(
        "INSERT INTO members VALUES(?,?)",
        [
            ("n:0001", "bank"), ("n:0001", "depository_financial_institution"),
            ("n:0002", "bank"), ("n:0002", "riverbank"),
            ("n:0003", "financial_institution"), ("n:0004", "organization"),
        ],
    )
    connection.executemany(
        "INSERT INTO lexemes VALUES(?,?,?,?)",
        [("bank", "n", 1, "n:0001"), ("bank", "n", 2, "n:0002")],
    )
    connection.executemany(
        "INSERT INTO relations VALUES(?,?,?,?,?)",
        [
            ("n:0001", "@", "n:0003", "n", "0000"),
            ("n:0003", "@", "n:0004", "n", "0000"),
            ("n:0002", "@", "n:0004", "n", "0000"),
            ("n:0001", "!", "n:0002", "n", "0000"),
        ],
    )
    connection.commit()
    connection.close()


class SemanticNetworkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.database = self.root / "lexicon.sqlite"
        make_database(self.database)

    def tearDown(self):
        self.temp.cleanup()

    def test_ambiguous_lemma_preserves_all_senses(self):
        with sqlite3.connect(self.database) as connection:
            connection.row_factory = sqlite3.Row
            seeds = resolve_seed_synsets(connection, "BANK", "noun")
        self.assertEqual([item["synset_id"] for item in seeds], ["n:0001", "n:0002"])

    def test_typed_direct_retrieval_filters_relation(self):
        with sqlite3.connect(self.database) as connection:
            connection.row_factory = sqlite3.Row
            results = retrieve(
                connection, "bank", "n", {"hypernym"}, max_depth=1, limit=20
            )
        self.assertEqual(results["seed_sense_count"], 2)
        targets = {item["target"]["synset_id"] for item in results["results"]}
        self.assertEqual(targets, {"n:0003", "n:0004"})
        self.assertTrue(all(item["depth"] == 1 for item in results["results"]))

    def test_two_hop_retrieval_preserves_typed_path(self):
        with sqlite3.connect(self.database) as connection:
            connection.row_factory = sqlite3.Row
            results = retrieve_from_synset(
                connection, "n:0001", {"hypernym"}, max_depth=2, limit=20
            )
        target = next(item for item in results if item["target"]["synset_id"] == "n:0004")
        self.assertEqual([step["relation"] for step in target["path"]],
                         ["hypernym", "hypernym"])

    def test_unknown_lemma_returns_no_seed_or_results(self):
        with sqlite3.connect(self.database) as connection:
            connection.row_factory = sqlite3.Row
            results = retrieve(connection, "unlisted-term")
        self.assertEqual(results["seed_sense_count"], 0)
        self.assertEqual(results["results"], [])

    def test_depth_and_limit_are_bounded(self):
        with sqlite3.connect(self.database) as connection:
            connection.row_factory = sqlite3.Row
            with self.assertRaises(ValueError):
                retrieve_from_synset(connection, "n:0001", max_depth=4)
            with self.assertRaises(ValueError):
                retrieve_from_synset(connection, "n:0001", limit=0)

    def test_production_report_rejects_unpinned_fixture_resource(self):
        with self.assertRaises(ValueError):
            build_report(self.database, self.root / "strict", require_official_source=True)

    def test_report_records_source_and_pointer_conformance(self):
        output = self.root / "out"
        report = build_report(
            self.database, output, require_official_source=False,
            conformance_sample=4,
        )
        self.assertEqual(report["counts"]["typed_relation_edges"], 4)
        self.assertEqual(report["counts"]["dangling_relation_targets"], 0)
        self.assertEqual(report["retrieval_conformance"]["sampled_edges"], 4)
        self.assertEqual(report["retrieval_conformance"]["matched_edges"], 4)
        saved = json.loads((output / "semantic_network_report.json").read_text())
        self.assertEqual(saved["format"], "KC-LS114-SEMANTIC-NETWORK")
        self.assertTrue((output / "sample_query_bank.json").is_file())


if __name__ == "__main__":
    unittest.main()
