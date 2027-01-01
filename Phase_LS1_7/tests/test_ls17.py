import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_machine_benchmark import build, audit_and_filter_cross_source
from freeze_machine_benchmark import freeze
from normalize_sources import read_wikidata_tsv, read_wiktionary

REGISTRY=json.loads((ROOT/"source_registry.json").read_text(encoding="utf-8"))

def examples():
    rows=[]
    for source in ("Wikidata-Lexemes","Simple-Wiktionary-Wiktextract"):
        for i in range(40):
            lemma=f"lemma{i:02d}"
            for sense in ("sense-a","sense-b"):
                for j in range(2):
                    text=f"The {source} {lemma} example sentence number {j} for {sense}."
                    import hashlib
                    eid=hashlib.sha256((source+sense+text).encode()).hexdigest()
                    rows.append({"source":source,"sense_id":sense,"lemma":lemma,"pos":"noun",
                                 "example":text,"example_id":eid,"source_record_id":lemma})
    return rows

class NormalizationTests(unittest.TestCase):
    def test_wikidata_tsv_accepts_sparql_variable_headers(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.tsv"
            p.write_text("?lexeme\t?lemma\t?pos\t?sense\t?example\nL1\tbank\tnoun\tL1-S1\tThe bank closed yesterday.\n",encoding="utf-8")
            rows=read_wikidata_tsv(p)
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]["source"],"Wikidata-Lexemes")

    def test_wikidata_sparql_xml_response_is_normalized(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.tsv"
            p.write_text("""<?xml version='1.0' encoding='UTF-8'?>
<sparql xmlns='http://www.w3.org/2005/sparql-results#'>
  <head>
    <variable name='lexeme'/><variable name='lemma'/><variable name='pos'/>
    <variable name='sense'/><variable name='example'/>
  </head>
  <results><result>
    <binding name='sense'><uri>http://www.wikidata.org/entity/L1-S1</uri></binding>
    <binding name='lexeme'><uri>http://www.wikidata.org/entity/L1</uri></binding>
    <binding name='example'><literal xml:lang='en'>The bank closed yesterday.</literal></binding>
    <binding name='pos'><uri>http://www.wikidata.org/entity/Q1084</uri></binding>
    <binding name='lemma'><literal xml:lang='en'>bank</literal></binding>
  </result></results>
</sparql>""",encoding="utf-8")
            rows=read_wikidata_tsv(p)
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]["lemma"],"bank")
            self.assertEqual(rows[0]["sense_id"],"http://www.wikidata.org/entity/L1-S1")
            self.assertEqual(rows[0]["example"],"The bank closed yesterday.")

    def test_wikidata_concatenated_xml_pages_are_all_normalized(self):
        page = lambda lemma, lexeme, sense, example: f"""<sparql xmlns='http://www.w3.org/2005/sparql-results#'>
  <head><variable name='lexeme'/><variable name='lemma'/><variable name='pos'/>
    <variable name='sense'/><variable name='example'/></head>
  <results><result>
    <binding name='lexeme'><uri>http://www.wikidata.org/entity/{lexeme}</uri></binding>
    <binding name='lemma'><literal xml:lang='en'>{lemma}</literal></binding>
    <binding name='pos'><uri>http://www.wikidata.org/entity/Q1084</uri></binding>
    <binding name='sense'><uri>http://www.wikidata.org/entity/{sense}</uri></binding>
    <binding name='example'><literal xml:lang='en'>{example}</literal></binding>
  </result></results>
</sparql>"""
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"pages.xml"
            p.write_text(
                "<?xml version='1.0' encoding='UTF-8'?>\\n"
                + page("bank","L1","L1-S1","The bank closed yesterday.") + "\\n"
                + "<?xml version='1.0' encoding='UTF-8'?>\\n"
                + page("river","L2","L2-S1","The river flooded yesterday.") + "\\n"
                + "<sparql xmlns='http://www.w3.org/2005/sparql-results#'>"
                  "<head><variable name='lexeme'/><variable name='lemma'/>"
                  "<variable name='pos'/><variable name='sense'/>"
                  "<variable name='example'/></head><results/></sparql>",
                encoding="utf-8"
            )
            rows=read_wikidata_tsv(p)
            self.assertEqual(len(rows),2)
            self.assertEqual({row["lemma"] for row in rows},{"bank","river"})

    def test_wiktionary_sense_examples_are_extracted(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.jsonl"
            p.write_text(json.dumps({"word":"bank","pos":"noun","senses":[
                {"id":"bank-n-1","examples":[{"text":"The bank closed yesterday."}]}]})+"\n",encoding="utf-8")
            rows=read_wiktionary(p)
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]["sense_id"],"bank-n-1")

class BenchmarkTests(unittest.TestCase):
    def test_machine_labels_follow_sense_identity_and_both_sources_contribute(self):
        rows,overlap=build(examples(),REGISTRY)
        self.assertEqual({r["source"] for r in rows},{"Wikidata-Lexemes","Simple-Wiktionary-Wiktextract"})
        self.assertEqual({r["label_method"] for r in rows},{"same_sense_id","different_sense_ids"})
        for row in rows:
            self.assertEqual(row["label"],row["sense_ids"][0]==row["sense_ids"][1])
        self.assertFalse(overlap["cross_source_overlap_examples_removed"])
        from collections import Counter
        per_lemma=Counter()
        for row in rows: per_lemma[(row["source"],row["lemma"],row["pos"],row["label"])]+=1
        groups={(s,l,p) for s,l,p,_ in per_lemma}
        for key in groups:
            self.assertEqual(per_lemma[(*key,True)],per_lemma[(*key,False)])

    def test_lemma_is_never_split_across_partitions(self):
        rows,_=build(examples(),REGISTRY)
        by_lemma={}
        for row in rows: by_lemma.setdefault(row["lemma"],set()).add(row["split"])
        self.assertTrue(all(len(splits)==1 for splits in by_lemma.values()))
        self.assertEqual({r["split"] for r in rows},{"train","validation","test"})

    def test_exact_cross_source_example_overlap_is_removed(self):
        rows=examples()
        shared="A shared example sentence across the two sources."
        first=next(row for row in rows if row["source"]=="Wikidata-Lexemes")
        second=next(row for row in rows if row["source"]=="Simple-Wiktionary-Wiktextract")
        for row in (first,second):
            row["example"]=shared
            row["example_id"]="shared-"+row["source"]
        kept,report=audit_and_filter_cross_source(rows)
        self.assertEqual(report["exact_cross_source_groups"][0]["sources"],
                         ["Simple-Wiktionary-Wiktextract","Wikidata-Lexemes"])
        self.assertNotIn("shared-Wikidata-Lexemes",{r["example_id"] for r in kept})
        self.assertNotIn("shared-Simple-Wiktionary-Wiktextract",{r["example_id"] for r in kept})

    def test_near_duplicate_cross_source_examples_are_removed(self):
        rows=examples()
        first=next(row for row in rows if row["source"]=="Wikidata-Lexemes")
        second=next(row for row in rows if row["source"]=="Simple-Wiktionary-Wiktextract")
        first["example"]="alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon"
        second["example"]="alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau omega"
        first["example_id"]="near-wikidata"; second["example_id"]="near-wiktionary"
        kept,report=audit_and_filter_cross_source(rows)
        self.assertGreaterEqual(len(report["near_cross_source_pairs"]),1)
        self.assertNotIn("near-wikidata",{r["example_id"] for r in kept})
        self.assertNotIn("near-wiktionary",{r["example_id"] for r in kept})

    def test_freeze_rejects_label_that_disagrees_with_sense_ids(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); rows,_=build(examples(),REGISTRY)
            benchmark=root/"benchmark.jsonl"
            benchmark.write_text("".join(json.dumps(r)+"\n" for r in rows),encoding="utf-8")
            import hashlib,collections
            provenance={"sources":{
              "Wikidata-Lexemes":{"sha256":"a"*64,"bytes":1},
              "Simple-Wiktionary-Wiktextract":{"sha256":"b"*64,"bytes":1}},
              "normalized_sha256":"c"*64}
            provenance_hash=hashlib.sha256((json.dumps(provenance,indent=2,sort_keys=True)+"\n").encode("utf-8")).hexdigest()
            manifest={"status":"candidate_not_frozen","benchmark_sha256":hashlib.sha256(benchmark.read_bytes()).hexdigest(),
                      "split_policy":"fixed","duplicate_audit":{},"source_provenance":provenance,
                      "source_provenance_sha256":provenance_hash}
            mp=root/"manifest.json"; mp.write_text(json.dumps(manifest),encoding="utf-8")
            rp=root/"registry.json"; rp.write_text(json.dumps(REGISTRY),encoding="utf-8")
            rows[0]["label"]=not rows[0]["label"]
            benchmark.write_text("".join(json.dumps(r)+"\n" for r in rows),encoding="utf-8")
            manifest["benchmark_sha256"]=hashlib.sha256(benchmark.read_bytes()).hexdigest()
            mp.write_text(json.dumps(manifest),encoding="utf-8")
            with self.assertRaises(ValueError):
                freeze(benchmark,mp,rp,root/"frozen.json")

    def test_valid_benchmark_freezes_with_full_source_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); rows,overlap=build(examples(),REGISTRY)
            benchmark=root/"benchmark.jsonl"
            benchmark.write_text("".join(json.dumps(r,sort_keys=True,separators=(",",":"))+"\n" for r in rows),encoding="utf-8")
            import hashlib
            provenance={"sources":{
              "Wikidata-Lexemes":{"sha256":"a"*64,"bytes":10},
              "Simple-Wiktionary-Wiktextract":{"sha256":"b"*64,"bytes":20}},
              "normalized_sha256":"c"*64}
            provenance_hash=hashlib.sha256((json.dumps(provenance,indent=2,sort_keys=True)+"\n").encode("utf-8")).hexdigest()
            manifest={"status":"candidate_not_frozen","benchmark_sha256":hashlib.sha256(benchmark.read_bytes()).hexdigest(),
                      "split_policy":"fixed","duplicate_audit":overlap,"source_provenance":provenance,
                      "source_provenance_sha256":provenance_hash}
            mp=root/"manifest.json"; mp.write_text(json.dumps(manifest),encoding="utf-8")
            rp=root/"registry.json"; rp.write_text(json.dumps(REGISTRY),encoding="utf-8")
            frozen=freeze(benchmark,mp,rp,root/"frozen.json")
            self.assertEqual(frozen["status"],"frozen")
            self.assertEqual(set(frozen["source_counts"]),{"Wikidata-Lexemes","Simple-Wiktionary-Wiktextract"})

if __name__=="__main__": unittest.main()
