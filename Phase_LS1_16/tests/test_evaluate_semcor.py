import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from Phase_LS1_16.evaluate_semcor import (
    evaluate, load_semcor, split_document, validate_sentence, mcnemar, inventory_synset_id, inventory_synset_ids, score, audit_gold_alignment
)

def doc_for(split):
    for i in range(10000):
        name=f"doc{i:05d}.yaml"
        if split_document("fiction_general/"+name)==split:
            return name
    raise AssertionError("could not construct split fixture")

def sentence(text, lemmas, poses, target_index, synset):
    tokens=[]; cursor=0
    for token in text.split():
        start=text.index(token,cursor); end=start+len(token); tokens.append([start,end]); cursor=end
    return {"text":text,"tokens":tokens,"lemmas":lemmas,"pos":poses,"oewn_key":[[target_index,synset]]}

class ContextualWSDTests(unittest.TestCase):
    def test_global_wordnet_keys_remain_stable_ids_until_alias_resolution(self):
        self.assertEqual(inventory_synset_id("oewn-01610335-a"), "oewn-01610335-a")
        self.assertEqual(inventory_synset_id("oewn-01280536-s"), "oewn-01280536-s")
        self.assertEqual(inventory_synset_id("oewn-02626667-v"), "oewn-02626667-v")
        self.assertEqual(inventory_synset_id("oewn-00048072-r"), "oewn-00048072-r")
        with self.assertRaises(ValueError):
            inventory_synset_id("not-an-oewn-key")

    def test_multi_synset_annotation_is_preserved_as_a_gold_set(self):
        keys = "oewn-00029976-n;oewn-01025762-n"
        self.assertEqual(
            inventory_synset_ids(keys),
            ("oewn-00029976-n", "oewn-01025762-n"),
        )
        item = sentence("process continues", ["process", "continue"], ["NN", "VBZ"], 0, keys)
        rows = validate_sentence("fiction_general/doc.yaml", "s1", item)
        self.assertEqual(rows[0]["gold_inventory_synset_ids"], ["oewn-00029976-n", "oewn-01025762-n"])

    def test_multi_gold_accuracy_accepts_either_aligned_sense(self):
        row = {
            "lemma": "process",
            "pos": "n",
            "gold_synset_id": "oewn-00029976-n;oewn-01025762-n",
            "gold_inventory_synset_ids": ["noun:00029976", "noun:01025762"],
            "context_tokens": [],
        }
        inventory = {
            ("process", "n"): {
                "noun:00029976": {"sense_order": 1, "gloss_tokens": []},
                "noun:01025762": {"sense_order": 2, "gloss_tokens": []},
            }
        }
        report, _ = score([row], inventory, {})
        self.assertEqual(report["evaluated_ambiguous_instances"], 1)
        self.assertEqual(report["multi_gold_instances"], 1)
        self.assertEqual(report["mfs"]["accuracy"], 1.0)
        self.assertEqual(report["gloss_lesk"]["accuracy"], 1.0)

    def test_gold_alignment_audit_separates_missing_ids_from_lemma_mismatch(self):
        rows = [
            {"lemma":"bank","pos":"n","gold_synset_id":"oewn-00000001-n",
             "gold_inventory_synset_ids":["noun:00000001"]},
            {"lemma":"shore","pos":"n","gold_synset_id":"oewn-00000002-n",
             "gold_inventory_synset_ids":["noun:00000002"]},
            {"lemma":"river","pos":"v","gold_synset_id":"oewn-00000003-v",
             "gold_inventory_synset_ids":["verb:00000003"]},
        ]
        inv = {
            ("bank","n"):{"noun:00000001":{}},
            ("shore","n"):{"noun:00000099":{}},
            ("river","v"):{"verb:00000003":{}},
        }
        for row in rows:
            row["gold_synset_aliases"] = [row["gold_synset_id"].replace("oewn-", "oewn-")]
        alias_map = {
            "oewn-00000001-n": "noun:00000001",
            "oewn-00000002-n": "noun:00000002",
            "oewn-00000003-v": "verb:00000003",
        }
        audit = audit_gold_alignment(rows, inv, {"noun:00000001","noun:00000002"}, alias_map)
        self.assertEqual(audit["gold_id_found_anywhere_in_database"], 2)
        self.assertEqual(audit["gold_id_absent_from_database"], 1)
        self.assertEqual(audit["gold_id_found_but_not_associated_with_lemma_pos"], 1)
        self.assertEqual(audit["gold_aliases_mapped"], 3)
        self.assertEqual(audit["gold_aliases_unmapped"], 0)
        self.assertEqual(audit["by_pos"]["v"]["global_id_absent"], 1)

    def test_document_split_is_deterministic_and_complete(self):
        values={split_document("fiction_general/doc.yaml") for _ in range(5)}
        self.assertEqual(len(values),1)
        self.assertIn(values.pop(),{"train","validation","test"})

    def test_penn_pos_and_context_exclusion(self):
        item=sentence("river bank erodes","river bank erode".split(),["NN","NN","VBZ"],1,"oewn-00000002-n")
        rows=validate_sentence("fiction_general/doc.yaml","s1",item)
        self.assertEqual(rows[0]["pos"],"n")
        self.assertNotIn("bank",rows[0]["context_tokens"])
        self.assertEqual(rows[0]["target_surface"],"bank")

    def test_invalid_annotation_offset_fails_closed(self):
        item={"text":"bank","tokens":[[0,99]],"lemmas":["bank"],"pos":["NN"],"oewn_key":[[0,"oewn-00000001-n"]]}
        with self.assertRaises(ValueError):
            validate_sentence("fiction_general/doc.yaml","s1",item)

    def test_end_to_end_mfs_and_gloss_lesk(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); data=root/"semcor"; genre=data/"fiction_general"; genre.mkdir(parents=True)
            train_name=doc_for("train"); test_name=doc_for("test")
            train_sentences={}
            for i in range(3):
                train_sentences[f"tr{i}"]=sentence("bank money deposit","bank money deposit".split(),["NN","NN","NN"],0,"oewn-00000001-n")
            train_sentences["tr3"]=sentence("river bank shore","river bank shore".split(),["NN","NN","NN"],1,"oewn-00000002-n")
            test_sentences={"te0":sentence("river bank shore","river bank shore".split(),["NN","NN","NN"],1,"oewn-00000002-n")}
            for name,docs in ((train_name,train_sentences),(test_name,test_sentences)):
                payload={"_meta":{"text":{"type":"characters"},"tokens":{"type":"span","base":"text"},"lemmas":{"type":"seq","base":"tokens","data":"string"},"pos":{"type":"seq","base":"tokens","data":"string"},"oewn_key":{"type":"element","base":"tokens","data":"string"}},**docs}
                (genre/name).write_text(yaml.safe_dump(payload,sort_keys=False),encoding="utf-8")
            dbpath=root/"lexicon.sqlite"
            with sqlite3.connect(dbpath) as db:
                db.executescript("""
                CREATE TABLE metadata(key TEXT,value TEXT);
                CREATE TABLE synsets(synset_id TEXT PRIMARY KEY,pos TEXT,gloss TEXT);
                CREATE TABLE lexemes(lemma TEXT,pos TEXT,sense_order INTEGER,synset_id TEXT);
                CREATE TABLE synset_aliases(alias_id TEXT PRIMARY KEY,synset_id TEXT,source_release TEXT);
                INSERT INTO metadata VALUES('resource','Open English WordNet 2026 core test fixture');
                INSERT INTO synsets VALUES('noun:00000001','n','financial institution deposit money');
                INSERT INTO synsets VALUES('noun:00000002','n','river edge shore land');
                INSERT INTO lexemes VALUES('bank','n',1,'noun:00000001');
                INSERT INTO lexemes VALUES('bank','n',2,'noun:00000002');
                INSERT INTO synset_aliases VALUES('oewn-00000001-n','noun:00000001','fixture');
                INSERT INTO synset_aliases VALUES('oewn-00000002-n','noun:00000002','fixture');
                """)
            report=evaluate(dbpath,data,root/"out")
            self.assertEqual(report["status"],"completed")
            self.assertEqual(report["test"]["mfs"]["instances"],1)
            self.assertEqual(report["test"]["mfs"]["correct"],0)
            self.assertEqual(report["test"]["gloss_lesk"]["correct"],1)
            self.assertTrue((root/"out"/"ls116_report.json").is_file())

    def test_unmapped_gold_aliases_are_not_misreported_as_absent_database_ids(self):
        rows=[{
            "lemma":"bank","pos":"n","gold_synset_id":"oewn-00000001-n;oewn-99999999-n",
            "gold_synset_aliases":["oewn-00000001-n","oewn-99999999-n"],
        }]
        audit=audit_gold_alignment(
            rows,
            {("bank","n"):{"noun:00000001":{}}},
            {"noun:00000001"},
            {"oewn-00000001-n":"noun:00000001"},
        )
        self.assertEqual(audit["annotations_with_unmapped_gold_aliases"],1)
        self.assertEqual(audit["gold_id_not_resolved_due_to_unmapped_alias"],1)
        self.assertEqual(audit["gold_id_absent_from_database"],0)
        self.assertEqual(audit["gold_id_found_anywhere_in_database"],0)
        self.assertEqual(audit["unmapped_alias_frequency"],{"oewn-99999999-n":1})
        self.assertEqual(audit["by_pos"]["n"]["global_id_unresolved_due_to_unmapped_alias"],1)

    def test_mcnemar_preserves_exact_probability_when_float_underflows(self):
        rows=[]
        rows.extend({"mfs_prediction":"gold","lesk_prediction":"wrong","gold_synset_id":"gold"} for _ in range(3698))
        rows.extend({"mfs_prediction":"wrong","lesk_prediction":"gold","gold_synset_id":"gold"} for _ in range(1025))
        result=mcnemar(rows)
        self.assertIsNone(result["exact_two_sided_p"])
        self.assertTrue(result["float_p_value_underflow"])
        self.assertLess(result["log10_exact_two_sided_p"],-300)
        numerator,denominator=result["exact_two_sided_p_fraction"].split("/")
        self.assertGreater(int(numerator),0)
        self.assertGreater(int(denominator),int(numerator))

    def test_mcnemar_balanced_discordance_caps_two_sided_probability_at_one(self):
        rows=[
            {"mfs_prediction":"gold","lesk_prediction":"wrong","gold_synset_id":"gold"},
            {"mfs_prediction":"gold","lesk_prediction":"wrong","gold_synset_id":"gold"},
            {"mfs_prediction":"wrong","lesk_prediction":"gold","gold_synset_id":"gold"},
            {"mfs_prediction":"wrong","lesk_prediction":"gold","gold_synset_id":"gold"},
        ]
        result=mcnemar(rows)
        self.assertEqual(result["exact_two_sided_p"],1.0)
        self.assertEqual(result["exact_two_sided_p_fraction"],"1/1")
    def test_mcnemar_identical_predictions(self):
        rows=[{"mfs_prediction":"s1","lesk_prediction":"s1","gold_synset_id":"s1","gold_inventory_synset_ids":["s1"]}]
        self.assertEqual(mcnemar(rows)["exact_two_sided_p"],1.0)

    def test_direct_script_help_from_unrelated_directory(self):
        script=ROOT/"Phase_LS1_16"/"evaluate_semcor.py"
        with tempfile.TemporaryDirectory() as tmp:
            result=subprocess.run([sys.executable,str(script),"--help"],cwd=tmp,capture_output=True,text=True,timeout=30)
        self.assertEqual(result.returncode,0,msg=result.stderr)
        self.assertIn("--semcor-root",result.stdout)

if __name__=="__main__":
    unittest.main()
