from __future__ import annotations
import argparse, hashlib, json, sys, time, zlib, bz2, lzma
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from Phase_7.phase7_codec import CODECS, artifact, field_delta
from Phase_7.independent_decoder import decode

ENDPOINT="https://query-next.wikidata.org/sparql"
SPARQL="""
SELECT ?subject ?property ?object WHERE {
  VALUES ?p { wdt:P36 wdt:P30 wdt:P37 wdt:P38 }
  ?subject wdt:P31 wd:Q6256; ?p ?object.
  ?property wikibase:directClaim ?p.
  FILTER(isIRI(?object))
}
ORDER BY ?subject ?p ?object
LIMIT 1200
"""
WRAPPER=b"KC7W\x01"
PREFIXES=["Q","P","Q"]
CODEC_NAMES=("fixed","varint","gamma","delta")

def fetch_snapshot(retries=3):
    from urllib.parse import urlencode
    url=ENDPOINT+"?"+urlencode({"query":SPARQL,"format":"json"})
    last=None
    for attempt in range(retries):
        try:
            req=Request(url,headers={"User-Agent":"KnowledgeCompressionResearch/1.0 (reproducible research; contact via GitHub repository)","Accept":"application/sparql-results+json"})
            with urlopen(req,timeout=90) as response: return response.read()
        except (URLError,HTTPError,TimeoutError) as exc:
            last=exc
            if attempt+1<retries: time.sleep(2**attempt)
    raise RuntimeError("WIKIDATA_FETCH_FAILED:"+str(last))

def qid(uri,prefix):
    value=uri.rsplit("/",1)[-1]
    if not value.startswith(prefix) or not value[len(prefix):].isdigit():
        raise ValueError("UNEXPECTED_WIKIDATA_IDENTIFIER:"+uri)
    return value

def parse_triples(snapshot):
    obj=json.loads(snapshot)
    rows=obj.get("results",{}).get("bindings",[])
    triples=set()
    for row in rows:
        s=qid(row["subject"]["value"],"Q")
        p=qid(row["property"]["value"],"P")
        o=qid(row["object"]["value"],"Q")
        triples.add((s,p,o))
    if not triples: raise ValueError("EMPTY_WIKIDATA_TRIPLE_SET")
    return sorted(triples),len(rows)

def split_triples(triples):
    train=[]; heldout=[]
    for triple in triples:
        key="\0".join(triple).encode("ascii")
        bucket=int.from_bytes(hashlib.sha256(key).digest()[:4],"big")%5
        (heldout if bucket==0 else train).append(triple)
    if not train or not heldout: raise ValueError("EMPTY_TRAIN_OR_HELDOUT_SPLIT")
    return train,heldout

def numeric_rows(triples):
    return [tuple(int(v[1:]) for v in row) for row in triples]

def encode_external(triples,codec):
    nums=numeric_rows(triples)
    transformed=field_delta(nums)
    inner=artifact(transformed,codec,transform=1,arity=3)
    metadata={"schema":1,"field_prefixes":PREFIXES,"field_order":["source_entity","predicate","target_entity"],"id_encoding":"decimal_suffix","row_order":"lexicographic_QID_PID_QID"}
    meta=json.dumps(metadata,sort_keys=True,separators=(",",":")).encode("utf-8")
    if len(meta)>65535: raise ValueError("METADATA_TOO_LARGE")
    return WRAPPER+len(meta).to_bytes(2,"big")+meta+inner

def decode_external(blob):
    if len(blob)<7 or blob[:5]!=WRAPPER: raise ValueError("BAD_KC7W_HEADER")
    n=int.from_bytes(blob[5:7],"big")
    if len(blob)<7+n+16: raise ValueError("TRUNCATED_KC7W_METADATA")
    meta=json.loads(blob[7:7+n])
    if meta.get("schema")!=1 or meta.get("field_prefixes")!=PREFIXES or meta.get("field_order")!=["source_entity","predicate","target_entity"]:
        raise ValueError("UNSUPPORTED_KC7W_SCHEMA")
    values=decode(blob[7+n:])
    if len(values)%3: raise ValueError("TRIPLE_ARITY_MISMATCH")
    return [tuple(prefix+str(value) for prefix,value in zip(PREFIXES,values[i:i+3])) for i in range(0,len(values),3)]

def canonical_bytes(triples):
    return json.dumps(triples,ensure_ascii=False,separators=(",",":")).encode("utf-8")

def measure(triples):
    raw=canonical_bytes(triples)
    rows=[]
    for codec in CODEC_NAMES:
        blob=encode_external(triples,codec)
        restored=decode_external(blob)
        if restored!=triples: raise AssertionError("INDEPENDENT_DECODE_MISMATCH:"+codec)
        rows.append({"codec":codec,"complete_bytes":len(blob),"exact_round_trip":True})
    baselines={"canonical_json":raw,"zlib_9":zlib.compress(raw,9),"bzip2_9":bz2.compress(raw,compresslevel=9),"xz_9":lzma.compress(raw,preset=9)}
    baseline_rows=[{"codec":name,"complete_bytes":len(data)} for name,data in baselines.items()]
    return {"triple_count":len(triples),"canonical_json_bytes":len(raw),"codecs":rows,"baselines":baseline_rows}

def run(snapshot,output_dir):
    triples,source_rows=parse_triples(snapshot)
    train,heldout=split_triples(triples)
    report={
      "phase":"Phase_7.1","experiment":"WIKIDATA_FIELD_AWARE_INTEGER_CODEC_HELDOUT",
      "source":{"endpoint":ENDPOINT,"query_sha256":hashlib.sha256(SPARQL.encode()).hexdigest(),"snapshot_sha256":hashlib.sha256(snapshot).hexdigest(),"snapshot_bytes":len(snapshot),"result_rows":source_rows,"unique_triples":len(triples)},
      "split":{"method":"SHA-256(first 32 bits of QID\\0PID\\0QID) modulo 5; bucket 0 held out","train_triples":len(train),"heldout_triples":len(heldout),"train_fraction":len(train)/len(triples),"heldout_fraction":len(heldout)/len(triples)},
      "training_diagnostic":measure(train),
      "heldout":measure(heldout),
      "accounting":{"codec_total_includes":["KC7W magic/version","metadata length","field prefix/schema metadata","KC7 v1 codec/transform/arity/count/bit-length header","payload and final byte padding"],"baseline_total_includes":["complete canonical JSON triple array","compressor framing"],"common_source_snapshot_excluded":True},
      "scope_limits":["This experiment encodes only source-entity, predicate and target-entity identifiers; evidence, excerpts, labels, qualifiers and provenance are not encoded.","The split is deterministic but not a temporal or cross-domain split.","No learned dictionary or residual model is trained in this step.","A fresh Wikidata snapshot is fetched; it is not asserted to be byte-identical to the earlier Phase 6 response.","Exact decoder recovery is structural fidelity for these three fields, not factual truth or semantic understanding."]
    }
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/"wikidata_snapshot.json").write_bytes(snapshot)
    (output_dir/"phase7_1_report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    # Save independently decodable held-out candidates for audit/replay.
    for codec in CODEC_NAMES:
        (output_dir/f"heldout_{codec}.kc7w").write_bytes(encode_external(heldout,codec))
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--snapshot",help="Use an already captured SPARQL JSON response instead of fetching a fresh snapshot")
    p.add_argument("--output-dir",default="Phase_7/output/phase7_1")
    a=p.parse_args()
    snapshot=Path(a.snapshot).read_bytes() if a.snapshot else fetch_snapshot()
    report=run(snapshot,Path(a.output_dir))
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
