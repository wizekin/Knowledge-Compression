"""Normalize LS-1.7 sources plus structurally linked DANTE examples."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
REGISTRY={"Wikidata-Lexemes":"wikidata-lexicographical-data","Simple-Wiktionary-Wiktextract":"simple-english-wiktionary","DANTE":"dante-foras-na-gaeilge"}
def sha256(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as stream:
  for block in iter(lambda:stream.read(1024*1024),b""): h.update(block)
 return h.hexdigest()
def clean(value): return re.sub(r"\s+"," ",str(value or "")).strip()
def normalize(base_examples,base_provenance,dante_examples,dante_provenance,output):
 base_path,dante_path,output=Path(base_examples),Path(dante_examples),Path(output)
 bp,dp=Path(base_provenance),Path(dante_provenance)
 base_prov=json.loads(bp.read_text(encoding="utf-8")); dante_prov=json.loads(dp.read_text(encoding="utf-8"))
 if set(base_prov.get("sources",{}))!={"Wikidata-Lexemes","Simple-Wiktionary-Wiktextract"}: raise ValueError("LS-1.7 provenance must identify both source snapshots")
 if dante_prov.get("status")!="extracted_with_structural_sense_links": raise ValueError("DANTE extraction is not marked structurally sense-linked")
 if dante_prov.get("source",{}).get("license")!="CC-BY-4.0": raise ValueError("DANTE license provenance missing or unexpected")
 rows=[]; seen=set()
 def add(row):
  required=("source","sense_id","lemma","pos","example","source_record_id","example_id")
  if any(not row.get(k) for k in required): raise ValueError("Normalized source record missing a required field")
  if row["source"] not in REGISTRY: raise ValueError("Unregistered source: "+str(row["source"]))
  if row["example_id"] in seen: raise ValueError("Duplicate example ID: "+row["example_id"])
  seen.add(row["example_id"]); row["source_family"]=REGISTRY[row["source"]]
  row["lemma"]=clean(row["lemma"]).casefold(); row["pos"]=clean(row["pos"]).casefold(); row["example"]=clean(row["example"])
  if not row["lemma"] or not row["pos"] or not row["example"]: raise ValueError("Empty lemma/POS/example after normalization")
  rows.append(row)
 with base_path.open(encoding="utf-8") as stream:
  for line_no,line in enumerate(stream,1):
   if line.strip():
    try: row=dict(json.loads(line))
    except json.JSONDecodeError as exc: raise ValueError(f"{base_path}:{line_no}: invalid JSON") from exc
    row["example_id"]=f"{row['source']}:{row['example_id']}"; row["source_record_id"]=str(row["source_record_id"])
    if row["source"]=="Wikidata-Lexemes":
     row["sense_id_kind"]="wikidata-sense-uri"
    elif row["source"]=="Simple-Wiktionary-Wiktextract":
     # LS-1.7 uses an upstream sense ID when present and a deterministic
     # word:POS:sense-array-ordinal fallback otherwise. Preserve that distinction.
     record_word,separator,ordinal=row["source_record_id"].rpartition("#")
     fallback=f"{record_word}:{clean(row['pos']).casefold()}:{ordinal}" if separator and ordinal.isdigit() else None
     row["sense_id_kind"]="project-generated-sense-array-ordinal" if row["sense_id"]==fallback else "wiktionary-source-sense-id"
    add(row)
 with dante_path.open(encoding="utf-8") as stream:
  for line_no,line in enumerate(stream,1):
   if not line.strip(): continue
   try: raw=json.loads(line)
   except json.JSONDecodeError as exc: raise ValueError(f"{dante_path}:{line_no}: invalid JSON") from exc
   if raw.get("source_sha256")!=dante_prov["source"]["sha256"]: raise ValueError(f"{dante_path}:{line_no}: source hash mismatch")
   if raw.get("sense_id_kind")!="project-generated-structural-id-not-upstream-id": raise ValueError(f"{dante_path}:{line_no}: unexpected sense ID type")
   add({"source":"DANTE","sense_id":raw["sense_id"],"lemma":raw["lemma"],"pos":raw["pos"],
    "example":raw["example_normalized"],"source_record_id":raw["source_record_id"],
    "example_id":"DANTE:"+raw["source_record_id"],"meaning":raw["meaning"],
    "grammar_codes":raw.get("grammar_codes",[]),"example_path":raw["example_path"],
    "marked_spans":raw.get("marked_spans",[]),"sense_id_kind":raw["sense_id_kind"],
    "source_sha256":raw["source_sha256"]})
 rows.sort(key=lambda r:(r["source"],r["lemma"],r["pos"],r["sense_id"],r["example_id"]))
 output.parent.mkdir(parents=True,exist_ok=True)
 with output.open("w",encoding="utf-8",newline="\n") as stream:
  for row in rows: stream.write(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n")
 provenance={"format":"KC-LS110-THREE-SOURCE-PROVENANCE",
  "sources":{"Wikidata-Lexemes":base_prov["sources"]["Wikidata-Lexemes"],
   "Simple-Wiktionary-Wiktextract":base_prov["sources"]["Simple-Wiktionary-Wiktextract"],
   "DANTE":{"path":dante_path.name,"sha256":dante_prov["output"]["sha256"],"bytes":dante_prov["output"]["bytes"],
    "records":dante_prov["output"]["records"],"source_sha256":dante_prov["source"]["sha256"],
    "source_commit":dante_prov["source"]["commit"],"license":dante_prov["source"]["license"],
    "license_url":dante_prov["source"]["license_url"],"source_url":dante_prov["source"]["url"]}},
  "input_provenance":{"ls17_provenance_file":bp.name,"ls17_provenance_sha256":sha256(bp),
   "dante_provenance_file":dp.name,"dante_provenance_sha256":sha256(dp)},
  "normalized_examples":len(rows),"source_record_counts":{name:sum(r["source"]==name for r in rows) for name in REGISTRY},
  "normalized_file":output.name,"normalized_sha256":sha256(output),"normalized_bytes":output.stat().st_size,
  "licensing_policy":"Keep source-specific license and attribution. This aggregate is not offered under one blanket license; downstream redistribution must respect each source's terms.",
  "label_policy":"No labels are generated in normalization. Sense identity remains explicit in each source record."}
 output.with_suffix(output.suffix+".provenance.json").write_text(json.dumps(provenance,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 return provenance
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("base-examples","base-provenance","dante-examples","dante-provenance","output"): p.add_argument("--"+name,required=True)
 a=p.parse_args(); print(json.dumps(normalize(a.base_examples,a.base_provenance,a.dante_examples,a.dante_provenance,a.output),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
