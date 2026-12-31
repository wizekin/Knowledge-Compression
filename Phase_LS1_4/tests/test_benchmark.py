import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT / "Phase_LS1"))
sys.path.insert(0, str(ROOT / "Phase_LS1_2"))
sys.path.insert(0, str(ROOT / "Phase_LS1_3"))
sys.path.insert(0, str(ROOT / "Phase_LS1_4"))

from build_benchmark import build_dataset
from evaluate_benchmark import _metrics, _decision, _wilson_interval, _paired_comparison, CachedLexicon


def make_database(path: Path) -> None:
    conn = sqlite3.connect(path)
    conn.executescript("""
    CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE synsets(synset_id TEXT PRIMARY KEY, pos TEXT, ss_type TEXT,
                         lex_filenum INTEGER, gloss TEXT);
    CREATE TABLE members(synset_id TEXT, lemma TEXT, PRIMARY KEY(synset_id,lemma));
    CREATE TABLE relations(source_synset_id TEXT, symbol TEXT, target_synset_id TEXT,
                           target_pos TEXT, source_target TEXT);
    CREATE TABLE lexemes(lemma TEXT, pos TEXT, sense_order INTEGER, synset_id TEXT,
                         PRIMARY KEY(lemma,pos,sense_order));
    CREATE TABLE exceptions(pos TEXT, inflected TEXT, lemma TEXT, ordinal INTEGER,
                            PRIMARY KEY(pos,inflected,lemma));
    INSERT INTO metadata VALUES('source_sha256','fixture-sha');
    INSERT INTO metadata VALUES('resource','synthetic test fixture');
    INSERT INTO synsets VALUES('noun:00000001','n','n',0,
      'a financial institution "She deposited money at the bank."');
    INSERT INTO synsets VALUES('noun:00000002','n','n',0,
      'sloping land beside water "They sat beside the river bank."');
    INSERT INTO synsets VALUES('noun:00000003','n','n',0,
      'a quantity of currency "She deposited money at the bank."');
    INSERT INTO members VALUES('noun:00000001','bank');
    INSERT INTO members VALUES('noun:00000002','bank');
    INSERT INTO members VALUES('noun:00000003','money');
    INSERT INTO lexemes VALUES('bank','n',1,'noun:00000001');
    INSERT INTO lexemes VALUES('bank','n',2,'noun:00000002');
    INSERT INTO lexemes VALUES('bank','n',3,'noun:00000003');
    INSERT INTO lexemes VALUES('money','n',1,'noun:00000003');
    """)
    conn.commit()
    conn.close()


class BenchmarkBuilderTests(unittest.TestCase):
    def test_machine_labels_are_parent_synset_and_reproducible(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db = root / "lexicon.sqlite"
            make_database(db)
            first = build_dataset(db, root / "one.jsonl", require_official_source=False)
            second = build_dataset(db, root / "two.jsonl", require_official_source=False)
            self.assertGreater(first["instance_count"], 0)
            self.assertEqual(first["dataset_sha256"], second["dataset_sha256"])
            rows = [json.loads(x) for x in (root / "one.jsonl").read_text().splitlines()]
            self.assertTrue(all(x["gold_synset_id"].startswith("noun:") for x in rows))
            self.assertTrue(all(x["label_origin"] == "OEWN synset-attached gloss example" for x in rows))

    def test_rejects_wrong_official_source_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db = root / "lexicon.sqlite"
            make_database(db)
            with self.assertRaises(ValueError):
                build_dataset(db, root / "out.jsonl", require_official_source=True)

    def test_empty_example_corpus_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db = root / "lexicon.sqlite"
            make_database(db)
            conn = sqlite3.connect(db)
            conn.execute("UPDATE synsets SET gloss='no quoted example'")
            conn.commit()
            conn.close()
            with self.assertRaises(RuntimeError):
                build_dataset(db, root / "out.jsonl", require_official_source=False)


class EvaluationMetricTests(unittest.TestCase):
    def test_cached_lexicon_reuses_lookup_and_lemmatization_results(self):
        class CountingLexicon:
            def __init__(self):
                self.lookup_calls = 0
                self.lemma_calls = 0
            def lookup(self, surface, pos=None):
                self.lookup_calls += 1
                return {"surface": surface, "pos": pos, "senses": [
                    {"sense_id": "s1", "definition_gloss": 'a definition "an example sentence"'}
                ]}
            def lemmatize(self, surface, pos=None):
                self.lemma_calls += 1
                return [{"lemma": surface.casefold()}]
            def metadata(self):
                return {"resource": "fixture"}

        raw = CountingLexicon()
        cached = CachedLexicon(raw)
        first = cached.lookup("Banks", "n")
        self.assertEqual(first, cached.lookup("Banks", "n"))
        self.assertEqual(first["senses"][0]["definition_gloss"], "a definition")
        self.assertEqual(cached.lemmatize("Banks", "n"), cached.lemmatize("Banks", "n"))
        self.assertEqual(raw.lookup_calls, 1)
        self.assertEqual(raw.lemma_calls, 1)

    def test_abstentions_reduce_coverage_and_all_instance_accuracy(self):
        rows = [
            {"gold_synset_id":"s1","predicted_synset_id":"s1"},
            {"gold_synset_id":"s2","predicted_synset_id":None},
            {"gold_synset_id":"s3","predicted_synset_id":"wrong"},
        ]
        result = _metrics(rows)
        self.assertEqual(result["instances"], 3)
        self.assertEqual(result["selected"], 2)
        self.assertAlmostEqual(result["coverage"], 2/3)
        self.assertEqual(result["selective_accuracy"], 0.5)
        self.assertAlmostEqual(result["accuracy_all_instances_abstentions_count_wrong"], 1/3)

    def test_wilson_interval_and_paired_comparison(self):
        interval = _wilson_interval(10, 10)
        self.assertLess(interval[0], 1.0)
        self.assertEqual(interval[1], 1.0)
        left = [
            {"id":"a","gold_synset_id":"s1","predicted_synset_id":"s1"},
            {"id":"b","gold_synset_id":"s2","predicted_synset_id":None},
            {"id":"c","gold_synset_id":"s3","predicted_synset_id":"wrong"},
        ]
        right = [
            {"id":"a","gold_synset_id":"s1","predicted_synset_id":"s1"},
            {"id":"b","gold_synset_id":"s2","predicted_synset_id":"s2"},
            {"id":"c","gold_synset_id":"s3","predicted_synset_id":None},
        ]
        paired = _paired_comparison(left, right)
        self.assertEqual(paired["selection_table"], {
            "both_selected": 1, "ls_1_2_only_selected": 1,
            "ls_1_3_only_selected": 1, "neither_selected": 0
        })
        self.assertEqual(paired["correctness_comparison"]["ls_1_3_only_correct"], 1)

    def test_only_selected_status_yields_prediction(self):
        result = {"status":"abstained_ambiguous_tie","ranked_senses":[{"synset_id":"s1"}]}
        self.assertEqual(_decision(result, "selected_by_lexical_overlap"), (None, "abstained_ambiguous_tie"))


if __name__ == "__main__":
    unittest.main()
