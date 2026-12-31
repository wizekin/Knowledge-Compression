import json, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from benchmark_foundation import build, audit, split_for, validate
from evaluate_predictions import evaluate, wilson, mcnemar
from wikipedia_link_adapter import render, build as build_wiki, is_prose_context
from capture_wikipedia import parse_payload

def row(i,doc,text,target,start,labels,gold,source="fixture",domain="science"):
    return {"id":i,"source_id":source,"source_doc_id":doc,"domain":domain,"text":text,
      "target_surface":target,"target_start":start,"target_end":start+len(target),
      "candidate_labels":labels,"gold_label":gold,"label_origin":"fixture link",
      "label_method":"deterministic fixture mapping","label_status":"synthetic_fixture",
      "license":"CC0-1.0","source_uri":"https://example.org/source",
      "source_revision":"fixture-v1","attribution":"Synthetic fixture only"}

class FoundationTests(unittest.TestCase):
    def test_document_split_is_deterministic(self):
        self.assertEqual(split_for(9,"src","doc"),split_for(9,"src","doc"))
    def test_invalid_target_span_rejected(self):
        x=row("a","d","The bank is wet.","bank",4,["x"],"x"); x["target_start"]=3
        with self.assertRaises(ValueError): validate(x)
    def test_unsupported_license_rejected(self):
        x=row("a","d","The bank is wet.","bank",4,["x"],"x"); x["license"]="unknown"
        with self.assertRaises(ValueError): validate(x)
    def test_reproducible_seeded_build(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); rows=[]
            for i in range(100):
                text=f"Document {i} discusses bank systems in context {i}."
                rows.append(row(f"id-{i}",f"doc-{i}",text,"bank",text.index("bank"),["finance","river"],"finance",domain="science" if i%2 else "geography"))
            src=root/"in.jsonl"; src.write_text("".join(json.dumps(x)+"\n" for x in rows))
            a=build([src],root/"a",seed=2026); b=build([src],root/"b",seed=2026)
            self.assertEqual(a["dataset_sha256"],b["dataset_sha256"])
            self.assertEqual(set(a["counts"]["by_split"]),{"development","validation","held_out_test"})

    def test_duplicate_target_instances_are_deduplicated(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); x=row("x","same","A bank stores money.","bank",2,["finance","river"],"finance")
            y=dict(x,id="y")
            src=root/"in.jsonl"; src.write_text(json.dumps(x)+"\n"+json.dumps(y)+"\n")
            manifest=build([src],root/"out")
            self.assertEqual(manifest["instance_count"],1)
            self.assertEqual(manifest["deduplication"]["removed_exact_target_instance_duplicates"],1)

    def test_exact_duplicate_across_splits_is_detected(self):
        a=row("a","d1","A bank stores money.","bank",2,["x","y"],"x")
        b=row("b","d2","A bank stores money.","bank",2,["x","y"],"y")
        a["split"]="development"; b["split"]="held_out_test"
        self.assertEqual(audit([a,b])["exact_texts_shared_across_splits"],1)
    def test_same_document_cannot_leak_between_splits(self):
        a=row("a","same","A bank stores money.","bank",2,["x","y"],"x")
        b=row("b","same","A river bank is muddy.","bank",8,["x","y"],"y")
        a["split"]="development"; b["split"]="held_out_test"
        self.assertEqual(len(audit([a,b])["document_split_leaks"]),1)
    def test_cross_phase_exact_overlap_fails(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); x=row("x","new","A bank stores money safely.","bank",2,["x","y"],"x")
            y=dict(x,id="old",source_doc_id="old")
            current=root/"c.jsonl"; prior=root/"p.jsonl"
            current.write_text(json.dumps(x)+"\n"); prior.write_text(json.dumps(y)+"\n")
            with self.assertRaisesRegex(ValueError,"cross-phase overlap"): build([current],root/"out",prior=[prior])
    def test_wilson_interval(self):
        lo,hi=wilson(8,10); self.assertLess(lo,.8); self.assertGreater(hi,.8)
    def test_paired_exact_test(self):
        a=[{"id":"1","gold_label":"x","prediction":"x"},{"id":"2","gold_label":"y","prediction":None}]
        b=[{"id":"1","gold_label":"x","prediction":None},{"id":"2","gold_label":"y","prediction":"y"}]
        self.assertEqual(mcnemar(a,b)["exact_two_sided_p"],1.0)
    def test_prediction_evaluator_and_random_baseline(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); x=row("x","doc","A bank stores money.","bank",2,["x","y"],"x")
            x.update(split="held_out_test",ambiguity="polysemous",length_bucket="short_1_8")
            bench=root/"b.jsonl"; pred=root/"p.jsonl"
            bench.write_text(json.dumps(x)+"\n"); pred.write_text(json.dumps({"id":"x","prediction":"x"})+"\n")
            report=evaluate(bench,pred,root/"r.json",42)
            self.assertEqual(report["system"]["overall"]["correct"],1)
            self.assertIn("science",report["system"]["by_domain"])
    def test_prediction_outside_candidate_set_fails(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); x=row("x","doc","A bank stores money.","bank",2,["x","y"],"x")
            b=root/"b"; p=root/"p"; b.write_text(json.dumps(x)+"\n"); p.write_text(json.dumps({"id":"x","prediction":"z"})+"\n")
            with self.assertRaises(ValueError): evaluate(b,p,root/"r",1)

    def test_batched_wikipedia_payload_pins_revisions_and_domains(self):
        configured=[{"title":"Bank","domain":"economics"},{"title":"Java","domain":"geography"}]
        payload={"query":{"pages":[
          {"pageid":1,"title":"Bank","revisions":[{"revid":101,"timestamp":"2026-12-30T00:00:00Z","slots":{"main":{"content":"A [[bank]]"}}}]},
          {"pageid":2,"title":"Java (island)","revisions":[{"revid":202,"timestamp":"2026-12-30T00:00:00Z","slots":{"main":{"content":"An island"}}}]}
        ],"redirects":[{"from":"Java","to":"Java (island)"}]}}
        pages,skipped=parse_payload(payload,configured)
        self.assertEqual(len(pages),2)
        self.assertEqual(pages[0]["revision_id"],101)
        self.assertEqual(pages[1]["domain"],"geography")
        self.assertEqual(skipped,[])



    def test_wikipedia_renderer_preserves_link_suffixes_and_punctuation(self):
        text,links=render("A [[microcontroller]]s, and [[Apollo]]'s device.")
        self.assertEqual(text,"A microcontrollers, and Apollo's device.")
        self.assertEqual(text[links[0]["start"]:links[0]["end"]],"microcontroller")

    def test_wikipedia_renderer_removes_tables_and_templates(self):
        text,links=render("The [[Bank|bank]] stores money. {{Infobox|name=x}} {| class='wikitable' | [[Noise|noise]] |} The [[River bank|bank]] floods.")
        self.assertEqual(text,"The bank stores money. The bank floods.")
        self.assertEqual(len(links),2)
    def test_nonprose_wikipedia_markup_is_rejected(self):
        self.assertFalse(is_prose_context("jpg | caption = planet image"))
        self.assertFalse(is_prose_context("WP:LONGDAB comment"))
        self.assertTrue(is_prose_context("The river bank is muddy today."))

    def test_wikipedia_anchor_offsets(self):
        text,links=render("The [[Bank (finance)|bank]] lends money. A [[River bank|bank]] floods.")
        self.assertEqual(text,"The bank lends money. A bank floods.")
        self.assertEqual(text[links[0]["start"]:links[0]["end"]],"bank")
        self.assertEqual(text[links[1]["start"]:links[1]["end"]],"bank")

    def test_repeated_mentions_in_one_document_get_distinct_ids(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); page={"page_id":1,"title":"Finance","revision_id":11,"domain":"economics",
              "wikitext":"The [[Bank|bank]] stores money. The [[Bank|bank]] stores money."}
            snap=root/"s.jsonl"; snap.write_text(json.dumps(page)+"\n")
            build_wiki(snap,root/"records.jsonl")
            records=[json.loads(x) for x in (root/"records.jsonl").read_text().splitlines()]
            self.assertEqual(len(records),2)
            self.assertEqual(len({x["id"] for x in records}),2)

    def test_wikipedia_adapter_creates_machine_weak_entity_labels(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t); pages=[
              {"page_id":1,"title":"Finance","revision_id":11,"domain":"economics","wikitext":"The [[Bank (finance)|bank]] lends money."},
              {"page_id":2,"title":"River","revision_id":22,"domain":"geography","wikitext":"The [[River bank|bank]] is muddy."}]
            snap=root/"s.jsonl"; snap.write_text("".join(json.dumps(x)+"\n" for x in pages))
            result=build_wiki(snap,root/"records.jsonl")
            records=[json.loads(x) for x in (root/"records.jsonl").read_text().splitlines()]
            self.assertEqual(result["records"],2)
            self.assertTrue(all(len(x["candidate_labels"])==2 for x in records))
            self.assertTrue(all(x["label_status"]=="machine_weak" and x["license"]=="CC-BY-SA-4.0" for x in records))

if __name__=="__main__": unittest.main()
