"""Reproducible integrity and duplicate audit for LS-1.9 DANTE JSONL."""
from __future__ import annotations
import argparse,collections,hashlib,json,re,zipfile
from pathlib import Path
TEMPLATE=re.compile(r"(?i)(?<!\w)(?:x|y|z|sth|sb|someone|something)(?!\w)|\.{3,}|…|\[\s*(?:name|place|person|something)\s*\]")
def open_rows(path,member=None):
 path=Path(path)
 if path.suffix==".zip":
  archive=zipfile.ZipFile(path)
  selected=member or "ls19/dante_examples.jsonl"
  return archive,archive.open(selected,"r")
 return None,path.open("rb")
def audit(path,member=None):
 archive,stream=open_rows(path,member)
 records=0;senses=set();record_ids=set();duplicate_ids=0;source_hashes=set()
 by_text=collections.defaultdict(lambda:{"records":0,"contexts":set(),"sources":set()})
 paths=collections.Counter();templates=0;empty=0;bad_spans=0;lengths=[]
 try:
  for line_no,raw in enumerate(stream,1):
   if not raw.strip():continue
   row=json.loads(raw);records+=1
   senses.add(row["sense_id"])
   rid=row["source_record_id"]
   if rid in record_ids:duplicate_ids+=1
   record_ids.add(rid)
   source_hashes.add(row["source_sha256"])
   text=row["example_normalized"]; key=re.sub(r"\s+"," ",text.casefold()).strip()
   if not key:empty+=1
   lengths.append(len(key))
   paths[row["example_path"]]+=1
   if TEMPLATE.search(text):templates+=1
   context=(row["lemma"],row["pos"],row["sense_id"])
   item=by_text[key];item["records"]+=1;item["contexts"].add(context);item["sources"].add(row["source"])
   for span in row.get("marked_spans",[]):
    if not (0<=span["start"]<span["end"]<=len(row["example"])):bad_spans+=1
 finally:
  stream.close()
  if archive:archive.close()
 exact={k:v for k,v in by_text.items() if len(v["contexts"])>1}
 return {
  "format":"KC-LS110-DANTE-PRODUCTION-AUDIT","records":records,"unique_sense_ids":len(senses),
  "unique_source_record_ids":len(record_ids),"duplicate_source_record_ids":duplicate_ids,
  "source_sha256_values":sorted(source_hashes),"empty_normalized_examples":empty,
  "invalid_marked_span_offsets":bad_spans,"template_records":templates,
  "distinct_normalized_example_strings":len(by_text),
  "exact_duplicate_strings_across_distinct_sense_contexts":len(exact),
  "records_in_cross_context_exact_duplicate_groups":sum(v["records"] for v in exact.values()),
  "duplicate_context_count_excess":sum(len(v["contexts"])-1 for v in exact.values()),
  "examples_by_xml_path":dict(sorted(paths.items())),
  "top_exact_duplicate_strings":[{"text_sha256":hashlib.sha256(k.encode()).hexdigest(),
   "records":v["records"],"contexts":len(v["contexts"]),"sources":sorted(v["sources"])}
   for k,v in sorted(exact.items(),key=lambda kv:kv[1]["records"],reverse=True)[:25]],
  "status":"pass" if records and not duplicate_ids and not empty and not bad_spans and len(source_hashes)==1 else "review_required"
 }
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",required=True);p.add_argument("--member")
 p.add_argument("--output",required=True);a=p.parse_args()
 result=audit(a.input,a.member);Path(a.output).parent.mkdir(parents=True,exist_ok=True)
 Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
