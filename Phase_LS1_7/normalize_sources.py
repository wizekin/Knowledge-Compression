"""Normalize machine-readable sense-linked examples from Wiktionary and Wikidata."""
from __future__ import annotations
import argparse, gzip, hashlib, json, re
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def clean(value):
    return re.sub(r"\s+"," ",str(value or "")).strip()

def emit(source, sense_id, lemma, pos, example, record_id, out, seen):
    lemma, example = clean(lemma).casefold(), clean(example)
    if not lemma or not pos or not example or not sense_id: return False
    if len(example.split()) < 3 or len(example) > 1000: return False
    key=(source,str(sense_id),example.casefold())
    if key in seen: return False
    seen.add(key)
    out.append({"source":source,"sense_id":str(sense_id),"lemma":lemma,
                "pos":clean(pos).casefold(),"example":example,
                "source_record_id":str(record_id),"example_id":hashlib.sha256(
                    (source+"\n"+str(sense_id)+"\n"+example).encode()).hexdigest()})
    return True

def read_wiktionary(path):
    opener=gzip.open if str(path).endswith(".gz") else open
    out=[]; seen=set()
    with opener(path,"rt",encoding="utf-8") as stream:
        for line_no,line in enumerate(stream,1):
            if not line.strip(): continue
            try: item=json.loads(line)
            except json.JSONDecodeError as exc: raise ValueError(f"{path}:{line_no}: invalid JSON") from exc
            lemma=item.get("word") or item.get("title")
            pos=item.get("pos","")
            for si,sense in enumerate(item.get("senses") or []):
                sid=sense.get("id") or sense.get("senseid") or f"{item.get('word')}:{pos}:{si}"
                for ei,example in enumerate(sense.get("examples") or []):
                    text=example if isinstance(example,str) else example.get("text") or example.get("example")
                    emit("Simple-Wiktionary-Wiktextract",sid,lemma,pos,text,
                         item.get("word")+"#"+str(si),out,seen)
    return out

def _read_wikidata_sparql_xml(path):
    """Read one or more concatenated SPARQL Results XML page documents."""
    import xml.etree.ElementTree as ET
    namespace={"s":"http://www.w3.org/2005/sparql-results#"}
    required={"lexeme","lemma","pos","sense","example"}
    out=[]; seen=set()
    raw=Path(path).read_text(encoding="utf-8-sig")
    # The acquisition endpoint returns one complete XML document per page,
    # concatenated directly when pagination is used. Wrap those documents in
    # a synthetic root after removing each optional XML declaration.
    documents=re.sub(r"<\\?xml[^?]*\\?>", "", raw, flags=re.IGNORECASE).strip()
    try:
        root=ET.fromstring("<kc_sparql_pages>"+documents+"</kc_sparql_pages>")
    except ET.ParseError as exc:
        raise ValueError(f"Wikidata response is not valid concatenated SPARQL Results XML: {exc}") from exc
    pages=root.findall("s:sparql",namespace)
    if not pages:
        raise ValueError("Wikidata SPARQL XML contains no SPARQL result documents")
    for page_no,page in enumerate(pages,1):
        variables={node.attrib.get("name") for node in page.findall("./s:head/s:variable",namespace)}
        if not required.issubset(variables):
            raise ValueError(
                f"Wikidata SPARQL XML page {page_no} must declare "
                "lexeme, lemma, pos, sense, example variables"
            )
        for result in page.findall("./s:results/s:result",namespace):
            row={}
            for binding in result.findall("s:binding",namespace):
                name=binding.attrib.get("name")
                value=next(iter(binding),None)
                if name and value is not None:
                    row[name]=value.text or ""
            if required.issubset(row):
                emit("Wikidata-Lexemes",row["sense"],row["lemma"],row["pos"],row["example"],
                     row["lexeme"],out,seen)
    return out

def read_wikidata_tsv(path):
    import csv
    path=Path(path)
    with path.open("r",encoding="utf-8-sig",newline="") as stream:
        prefix=stream.read(512).lstrip()
    if prefix.startswith("<?xml") or prefix.startswith("<sparql"):
        return _read_wikidata_sparql_xml(path)
    out=[]; seen=set()
    with path.open("r",encoding="utf-8-sig",newline="") as stream:
        reader=csv.DictReader(stream,delimiter="\t")
        required={"lexeme","lemma","pos","sense","example"}
        headers={str(name).lstrip("?").strip() for name in (reader.fieldnames or [])}
        if not required.issubset(headers):
            raise ValueError(
                "Wikidata response must be TSV with lexeme, lemma, pos, sense, example "
                "columns or SPARQL Results XML; received headers: "
                + repr(reader.fieldnames)
            )
        for raw in reader:
            row={str(key).lstrip("?").strip():value for key,value in raw.items() if key is not None}
            emit("Wikidata-Lexemes",row.get("sense"),row.get("lemma"),row.get("pos"),row.get("example"),
                 row.get("lexeme"),out,seen)
    return out

def normalize(wiktionary, wikidata_tsv, output):
    rows=read_wiktionary(wiktionary)+read_wikidata_tsv(wikidata_tsv)
    rows.sort(key=lambda r:(r["source"],r["lemma"],r["pos"],r["sense_id"],r["example_id"]))
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("w",encoding="utf-8",newline="\n") as f:
        for row in rows: f.write(json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n")
    provenance={"format":"KC-LS17-RAW-PROVENANCE","sources":{
      "Simple-Wiktionary-Wiktextract":{"path":Path(wiktionary).name,"sha256":digest(wiktionary),"bytes":Path(wiktionary).stat().st_size},
      "Wikidata-Lexemes":{"path":Path(wikidata_tsv).name,"sha256":digest(wikidata_tsv),"bytes":Path(wikidata_tsv).stat().st_size}},
      "normalized_examples":len(rows),"normalized_sha256":digest(output)}
    output.with_suffix(output.suffix+".provenance.json").write_text(json.dumps(provenance,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return provenance

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wiktionary",required=True); p.add_argument("--wikidata-tsv",required=True); p.add_argument("--output",required=True)
    a=p.parse_args(); print(json.dumps(normalize(a.wiktionary,a.wikidata_tsv,a.output),indent=2))
if __name__=="__main__": main()
