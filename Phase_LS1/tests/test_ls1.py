import hashlib
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_lexicon import build_database
from lexicon import Lexicon, RELATION_NAMES, normalize_lemma, tokenize


def _index_line(lemma, pos, offsets):
    return f"{lemma} {pos} {len(offsets)} 0 {len(offsets)} {len(offsets)} " + " ".join(offsets) + "\n"


def _data_line(offset, pos, words, gloss, pointers=()):
    ss_type = pos
    fields = [offset, "00", ss_type, f"{len(words):02x}"]
    for word in words:
        fields.extend([word, "00"])
    fields.append(f"{len(pointers):02d}")
    for symbol, target, target_pos, source_target in pointers:
        fields.extend([symbol, target, target_pos, source_target])
    if pos == "v":
        fields.append("00")  # zero verb-frame count
    return " ".join(fields) + " | " + gloss + "\n"


def make_fixture_archive(path: Path) -> str:
    files = {
        "dict/index.noun": (
            "  WordNet test fixture\n"
            + _index_line("bank", "n", ["00000001", "00000002"])
            + _index_line("dog", "n", ["00000004"])
            + _index_line("hound", "n", ["00000004"])
            + _index_line("car", "n", ["00000005"])
            + _index_line("mouse", "n", ["00000006"])
            + _index_line("child", "n", ["00000007"])
            + _index_line("entity", "n", ["00000013"])
            + _index_line("café", "n", ["00000014"])
        ),
        "dict/index.verb": (
            "  WordNet test fixture\n"
            + _index_line("bank", "v", ["00000003"])
            + _index_line("go", "v", ["00000010"])
            + _index_line("run", "v", ["00000011"])
            + _index_line("walk", "v", ["00000009"])
        ),
        "dict/index.adj": (
            "  WordNet test fixture\n"
            + _index_line("good", "a", ["00000008"])
            + _index_line("happy", "a", ["00000012"])
        ),
        "dict/index.adv": "  WordNet test fixture\n",
        "dict/index.sense": (
            "bank%1:03:00:: 00000001 1 0\n"
            "bank%1:17:00:: 00000002 2 0\n"
        ),
        "dict/data.noun": (
            "  WordNet test fixture\n"
            + _data_line("00000001", "n", ["bank"], "a financial institution", [("@", "00000013", "n", "0000")])
            + _data_line("00000002", "n", ["bank"], "sloping land beside a river")
            + _data_line("00000004", "n", ["dog", "hound"], "a domesticated canine", [("@", "00000013", "n", "0000")])
            + _data_line("00000005", "n", ["car"], "a road vehicle")
            + _data_line("00000006", "n", ["mouse"], "a small rodent")
            + _data_line("00000007", "n", ["child"], "a young person")
            + _data_line("00000013", "n", ["entity"], "something that exists")
            + _data_line("00000014", "n", ["café"], "a coffeehouse")
        ),
        "dict/data.verb": (
            "  WordNet test fixture\n"
            + _data_line("00000003", "v", ["bank"], "to deposit money")
            + _data_line("00000009", "v", ["walk"], "use one's feet to move")
            + _data_line("00000010", "v", ["go"], "move from one place to another")
            + _data_line("00000011", "v", ["run"], "move rapidly")
        ),
        "dict/data.adj": (
            "  WordNet test fixture\n"
            + _data_line("00000008", "a", ["good"], "having desirable qualities")
            + _data_line("00000012", "a", ["happy"], "feeling pleasure")
        ),
        "dict/data.adv": "  WordNet test fixture\n",
        "dict/noun.exc": "mice mouse\nchildren child\n",
        "dict/verb.exc": "went go\n",
        "dict/adj.exc": "better good\n",
        "dict/adv.exc": "",
    }
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_fixture_yaml_archive(path: Path) -> str:
    payload = """bank:
  n:
    sense:
    - id: 'bank%1:03:00::'
      synset: 00000001-n
    - id: 'bank%1:17:00::'
      synset: 00000002-n
"""
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("src/yaml/entries-b.yaml", payload)
    return hashlib.sha256(path.read_bytes()).hexdigest()


class LS1LexicalFoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.archive = self.root / "fixture.zip"
        self.database = self.root / "lexicon.sqlite"
        self.digest = make_fixture_archive(self.archive)
        self.result = build_database(self.archive, self.database, expected_sha256=self.digest)
        self.lexicon = Lexicon(self.database)

    def tearDown(self):
        self.lexicon.close()
        self.temp.cleanup()


    def test_stable_oewn_ids_are_mapped_to_wndb_storage_offsets(self):
        yaml_archive = self.root / "fixture-yaml.zip"
        yaml_digest = make_fixture_yaml_archive(yaml_archive)
        build_database(
            self.archive,
            self.root / "alias-lexicon.sqlite",
            expected_sha256=self.digest,
            synset_yaml_zip=yaml_archive,
            expected_yaml_sha256=yaml_digest,
        )
        with sqlite3.connect(self.root / "alias-lexicon.sqlite") as db:
            aliases = dict(db.execute("SELECT alias_id, synset_id FROM synset_aliases"))
        self.assertEqual(aliases["oewn-00000001-n"], "noun:00000001")
        self.assertEqual(aliases["oewn-00000002-n"], "noun:00000002")

    def test_normalization_is_unicode_aware_and_non_destructive(self):
        self.assertEqual(normalize_lemma("  ＤＯＧ  "), "dog")
        self.assertEqual(self.lexicon.lookup("CAFÉ", pos="n")["senses"][0]["definition_gloss"], "a coffeehouse")
        self.assertEqual(normalize_lemma("bank account"), "bank_account")
        self.assertEqual(normalize_lemma("Straße"), "strasse")

    def test_tokenizer_preserves_original_spans_and_text(self):
        source = "Dogs, mice and went."
        tokens = tokenize(source)
        reconstructed = []
        cursor = 0
        for token in tokens:
            reconstructed.append(source[cursor:token["start"]])
            reconstructed.append(source[token["start"]:token["end"]])
            cursor = token["end"]
        reconstructed.append(source[cursor:])
        self.assertEqual("".join(reconstructed), source)
        self.assertEqual(tokens[0]["text"], "Dogs")
        self.assertEqual(tokens[0]["start"], 0)
        self.assertEqual(tokens[-1]["text"], ".")

    def test_ambiguous_lemma_returns_all_senses_and_pos(self):
        result = self.lexicon.lookup("bank")
        self.assertEqual(set(result["possible_parts_of_speech"]), {"n", "v"})
        self.assertEqual(len(result["senses"]), 3)
        self.assertEqual(result["ambiguity_status"], "multiple_senses_returned")
        self.assertEqual({s["definition_gloss"] for s in result["senses"]}, {
            "a financial institution", "sloping land beside a river", "to deposit money"
        })

    def test_synonyms_are_limited_to_the_same_synset(self):
        result = self.lexicon.lookup("dog", pos="n")
        self.assertEqual(result["senses"][0]["members_same_sense"], ["dog", "hound"])

    def test_relation_type_and_target_are_preserved(self):
        result = self.lexicon.lookup("dog", pos="n")
        relation = result["senses"][0]["relations"][0]
        self.assertEqual(relation["type"], "hypernym")
        self.assertEqual(relation["target_synset_id"], "noun:00000013")
        self.assertEqual(relation["source_target"], "0000")

    def test_regular_plural_morphology_is_validated_against_lexicon(self):
        result = self.lexicon.lemmatize("cars", pos="n")
        self.assertEqual([(r["lemma"], r["method"]) for r in result], [("car", "rule")])

    def test_regular_verb_morphology_is_validated_against_lexicon(self):
        self.assertEqual(self.lexicon.lemmatize("walked", pos="v")[0]["lemma"], "walk")
        self.assertEqual(self.lexicon.lemmatize("walking", pos="v")[0]["lemma"], "walk")

    def test_irregular_exceptions_are_used_before_suffix_rules(self):
        self.assertEqual(self.lexicon.lemmatize("went", pos="v")[0]["lemma"], "go")
        self.assertEqual(self.lexicon.lemmatize("mice", pos="n")[0]["lemma"], "mouse")
        self.assertEqual(self.lexicon.lemmatize("children", pos="n")[0]["lemma"], "child")
        self.assertEqual(self.lexicon.lemmatize("better", pos="a")[0]["lemma"], "good")

    def test_exact_lexical_form_is_not_overridden_by_morphology(self):
        self.assertEqual(self.lexicon.lemmatize("bank", pos="n")[0]["method"], "exact")

    def test_unknown_inflection_does_not_create_a_lemma(self):
        self.assertEqual(self.lexicon.lemmatize("florped", pos="v"), [])
        self.assertEqual(self.lexicon.lookup("florped")["ambiguity_status"], "not_in_lexicon")

    def test_all_preserved_common_pointer_symbols_have_names(self):
        self.assertEqual(RELATION_NAMES["\\"], "pertainym_or_derived_from_adjective")
        self.assertEqual(RELATION_NAMES["!"], "antonym")
        self.assertEqual(RELATION_NAMES["@i"], "instance_hypernym")

    def test_invalid_pos_is_rejected(self):
        with self.assertRaises(ValueError):
            self.lexicon.lemmatize("bank", pos="x")

    def test_archive_digest_is_enforced(self):
        with self.assertRaises(ValueError):
            build_database(self.archive, self.root / "bad.sqlite", expected_sha256="0" * 64)

    def test_source_provenance_is_recorded(self):
        metadata = self.lexicon.metadata()
        self.assertEqual(metadata["source_sha256"], self.digest)
        self.assertEqual(metadata["resource"], "synthetic test fixture")
        self.assertEqual(self.result["counts"]["synsets"], 14)
        self.assertEqual(self.result["counts"]["dangling_relation_targets"], 0)


if __name__ == "__main__":
    unittest.main()
