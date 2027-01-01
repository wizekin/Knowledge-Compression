import hashlib,json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from normalize_three_sources import normalize
from build_three_source_benchmark import build,report,SOURCES
from freeze_three_source_benchmark import freeze
from audit_dante_extraction import audit

REGISTRY=json.loads((ROOT/"source_registry.json").read_text(encoding="utf-8"))
def make_rows(lemmas=160):
 rows=[]
 for source,family in SOURCES.items():
  for i in range(lemmas):
   lemma=f"lemma{i:03d}"
   for sense in ("sense-a","sense-b"):
    for j in range(3):
     text=f"{source} {lemma} {sense} context sentence number {j}."
     eid=hashlib.sha256((source+lemma+sense+text).encode()).hexdigest()
     rows.append({"source":source,"source_family":family,"sense_id":source+":"+lemma+":"+sense,
      "lemma":lemma,"pos":"noun","example":text,"source_record_id":eid,"example_id":source+":"+eid})
 return rows

class NormalizationTests(unittest.TestCase):
 def test_combines_two_existing_sources_with_dante_and_preserves_provenance(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); base=root/"base.jsonl"; dante=root/"dante.jsonl"
   base_rows=[]
   for source in ("Wikidata-Lexemes","Simple-Wiktionary-Wiktextract"):
    sid="Bank:noun:0" if source=="Simple-Wiktionary-Wiktextract" else "s1"
    rid="Bank#0" if source=="Simple-Wiktionary-Wiktextract" else "r-"+source
    base_rows.append({"source":source,"sense_id":sid,"lemma":"Bank","pos":"Noun","example":"The bank closed today.",
     "source_record_id":rid,"example_id":"e-"+source})
   base.write_text("".join(json.dumps(x)+"\n" for x in base_rows),encoding="utf-8")
   dante_row={"source_sha256":"d"*64,"sense_id":"struct-sense","sense_id_kind":"project-generated-structural-id-not-upstream-id",
    "lemma":"Bank","pos":"noun","example_normalized":"A river bank is steep.","source_record_id":"dante-r1",
    "meaning":"side of river","grammar_codes":[],"example_path":"ExCnt/EX","marked_spans":[]}
   dante.write_text(json.dumps(dante_row)+"\n",encoding="utf-8")
   bp=root/"base.prov.json"; bp.write_text(json.dumps({"sources":{
    "Wikidata-Lexemes":{"sha256":"a"*64,"bytes":1},
    "Simple-Wiktionary-Wiktextract":{"sha256":"b"*64,"bytes":1}}}),encoding="utf-8")
   dp=root/"dante.prov.json"; dp.write_text(json.dumps({"status":"extracted_with_structural_sense_links",
    "source":{"sha256":"d"*64,"license":"CC-BY-4.0","commit":"commit","license_url":"url","url":"source"},
    "output":{"sha256":"c"*64,"bytes":10,"records":1}}),encoding="utf-8")
   out=root/"all.jsonl"; result=normalize(base,bp,dante,dp,out)
   rows=[json.loads(x) for x in out.read_text(encoding="utf-8").splitlines()]
   self.assertEqual({r["source"] for r in rows},set(SOURCES))
   self.assertEqual(next(r for r in rows if r["source"]=="DANTE")["source_family"],SOURCES["DANTE"])
   self.assertEqual(result["source_record_counts"]["DANTE"],1)
   self.assertEqual(next(r for r in rows if r["source"]=="DANTE")["sense_id_kind"],"project-generated-structural-id-not-upstream-id")
   self.assertEqual(next(r for r in rows if r["source"]=="Wikidata-Lexemes")["sense_id_kind"],"wikidata-sense-uri")
   self.assertEqual(next(r for r in rows if r["source"]=="Simple-Wiktionary-Wiktextract")["sense_id_kind"],"project-generated-sense-array-ordinal")
   self.assertEqual(result["sources"]["DANTE"]["source_commit"],"commit")

 def test_rejects_dante_hash_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); base=root/"base.jsonl"; base.write_text("",encoding="utf-8")
   dante=root/"dante.jsonl"; dante.write_text(json.dumps({"source_sha256":"b"*64,"sense_id":"s","sense_id_kind":"project-generated-structural-id-not-upstream-id","lemma":"bank","pos":"n","example_normalized":"The bank is closed.","source_record_id":"r","meaning":"m","example_path":"ExCnt/EX"})+"\n",encoding="utf-8")
   bp=root/"b.json";bp.write_text(json.dumps({"sources":{
    "Wikidata-Lexemes":{},"Simple-Wiktionary-Wiktextract":{}}}),encoding="utf-8")
   dp=root/"d.json";dp.write_text(json.dumps({"status":"extracted_with_structural_sense_links",
    "source":{"sha256":"a"*64,"license":"CC-BY-4.0"},"output":{}}),encoding="utf-8")
   with self.assertRaises(ValueError): normalize(base,bp,dante,dp,root/"out.jsonl")

class BenchmarkTests(unittest.TestCase):
 def test_build_balances_each_source_lemma_and_keeps_lemma_in_one_split(self):
  rows=make_rows()
  pairs,audit=build(rows,REGISTRY)
  self.assertEqual({r["source"] for r in pairs},set(SOURCES))
  self.assertTrue(pairs)
  by_lemma={}
  from collections import Counter
  balance=Counter()
  for row in pairs:
   by_lemma.setdefault(row["lemma"],set()).add(row["split"])
   balance[(row["source"],row["lemma"],row["label"])]+=1
   self.assertEqual(row["label"],row["sense_ids"][0]==row["sense_ids"][1])
  self.assertTrue(all(len(v)==1 for v in by_lemma.values()))
  keys={(s,l) for s,l,_ in balance}
  for key in keys: self.assertEqual(balance[(*key,True)],balance[(*key,False)])
  sr,reasons=report(pairs,audit)
  self.assertEqual(reasons,[])
  self.assertGreaterEqual(sr["DANTE"]["splits"]["test"]["lemmas"],10)

 def test_removes_cross_context_exact_duplicates_and_placeholder_templates(self):
  rows=make_rows(10)
  rows.append(dict(rows[0],example="A shared sentence across multiple source contexts.",example_id="duplicate-a"))
  rows.append(dict(rows[3],example="A shared sentence across multiple source contexts.",example_id="duplicate-b"))
  rows.append(dict(rows[2],example="Where is x?",example_id="placeholder-a"))
  kept,audit=__import__("build_three_source_benchmark").audit_filter(rows)
  ids={r["example_id"] for r in kept}
  self.assertNotIn("duplicate-a",ids);self.assertNotIn("duplicate-b",ids)
  self.assertNotIn("placeholder-a",ids)
  self.assertGreaterEqual(audit["exact_duplicate_groups_removed"],1)
  self.assertGreaterEqual(audit["template_records_removed"],1)

 def test_cross_source_near_duplicates_are_removed(self):
  rows=make_rows(10)
  tokens=[f"token{i}" for i in range(30)]
  a=" ".join(tokens)
  b=" ".join(tokens[:-1]+["different"])
  left=next(r for r in rows if r["source"]=="DANTE")
  right=next(r for r in rows if r["source"]=="Wikidata-Lexemes")
  left["example"]=a;right["example"]=b
  kept,audit=__import__("build_three_source_benchmark").audit_filter(rows)
  ids={r["example_id"] for r in kept}
  self.assertNotIn(left["example_id"],ids);self.assertNotIn(right["example_id"],ids)
  self.assertGreaterEqual(audit["near_duplicate_pairs_removed"],1)

 def test_freeze_gate_reports_insufficient_source_yield_instead_of_freezing(self):
  rows=make_rows(10);pairs,audit=build(rows,REGISTRY);sr,reasons=report(pairs,audit)
  manifest={"status":"candidate_not_frozen","benchmark_sha256":"a"*64,"source_registry_sha256":"b"*64,
   "source_provenance":{"normalized_sha256":"c"*64},"qualification":{"reasons":["Wikidata test yield too low"]},
   "source_report":sr,"duplicate_and_template_audit":audit}
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/"manifest.json";p.write_text(json.dumps(manifest),encoding="utf-8")
   bench=root/"candidate.jsonl";bench.write_text("candidate",encoding="utf-8")
   registry=root/"registry.json";registry.write_text("{}",encoding="utf-8")
   manifest["benchmark_sha256"]=hashlib.sha256(bench.read_bytes()).hexdigest()
   manifest["source_registry_sha256"]=hashlib.sha256(registry.read_bytes()).hexdigest()
   p.write_text(json.dumps(manifest),encoding="utf-8")
   out=root/"freeze.json";result=freeze(p,bench,registry,out)
   self.assertEqual(result["status"],"not_frozen")
   self.assertIn("Wikidata test yield too low",result["reasons"])


 def test_dante_audit_checks_ids_and_exact_cross_context_duplicates(self):
  import zipfile
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);archive=root/"fixture.zip"
   common={"source_sha256":"a"*64,"source":"DANTE","example_path":"ExCnt/EX","marked_spans":[]}
   rows=[
    dict(common,sense_id="s1",source_record_id="r1",lemma="bank",pos="n",example="The bank closed.",example_normalized="The bank closed."),
    dict(common,sense_id="s2",source_record_id="r2",lemma="riverbank",pos="n",example="The bank closed.",example_normalized="The bank closed."),
   ]
   with zipfile.ZipFile(archive,"w") as z:
    z.writestr("ls19/dante_examples.jsonl","".join(json.dumps(x)+"\n" for x in rows))
   result=audit(archive)
   self.assertEqual(result["records"],2)
   self.assertEqual(result["unique_sense_ids"],2)
   self.assertEqual(result["exact_duplicate_strings_across_distinct_sense_contexts"],1)
   self.assertEqual(result["status"],"pass")


 def test_freeze_gate_accepts_only_hash_matched_qualified_candidate(self):
  rows=make_rows();pairs,audit=build(rows,REGISTRY);sr,reasons=report(pairs,audit)
  self.assertEqual(reasons,[])
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);bench=root/"candidate.jsonl"
   bench.write_text("".join(json.dumps(x,sort_keys=True,separators=(",",":"))+"\n" for x in pairs),encoding="utf-8")
   registry=root/"registry.json";registry.write_text(json.dumps(REGISTRY,sort_keys=True),encoding="utf-8")
   manifest={"status":"candidate_not_frozen","benchmark_sha256":hashlib.sha256(bench.read_bytes()).hexdigest(),
    "source_registry_sha256":hashlib.sha256(registry.read_bytes()).hexdigest(),
    "source_provenance":{"normalized_sha256":"c"*64},"qualification":{"reasons":reasons},
    "source_report":sr,"duplicate_and_template_audit":audit}
   mp=root/"manifest.json";mp.write_text(json.dumps(manifest),encoding="utf-8")
   result=freeze(mp,bench,registry,root/"frozen.json")
   self.assertEqual(result["status"],"frozen")
   bench.write_text("tampered",encoding="utf-8")
   rejected=freeze(mp,bench,registry,root/"rejected.json")
   self.assertEqual(rejected["status"],"not_frozen")
   self.assertIn("candidate benchmark file hash mismatch",rejected["reasons"])


 def test_missing_source_stratum_is_reported_not_silently_pooled(self):
  rows=[r for r in make_rows(12) if r["source"]!="Wikidata-Lexemes"]
  pairs,audit=build(rows,REGISTRY)
  sr,reasons=report(pairs,audit)
  self.assertEqual(sr["Wikidata-Lexemes"]["pairs"],0)
  self.assertTrue(any("Wikidata-Lexemes" in reason for reason in reasons))

if __name__=="__main__": unittest.main()
