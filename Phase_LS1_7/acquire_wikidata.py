"""Acquire English Wikidata Lexeme Sense usage examples as a pinned SPARQL TSV snapshot."""
from __future__ import annotations
import argparse, hashlib, json, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

QUERY='''PREFIX dct: <http://purl.org/dc/terms/>
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wikibase: <http://wikiba.se/ontology#>
PREFIX ontolex: <http://www.w3.org/ns/lemon/ontolex#>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
SELECT ?lexeme ?lemma ?pos ?sense ?example WHERE {
  ?lexeme dct:language wd:Q1860;
          wikibase:lemma ?lemma;
          wikibase:lexicalCategory ?pos;
          ontolex:sense ?sense.
  {
    ?lexeme p:P5831 ?statement.
    ?statement ps:P5831 ?example; pq:P6072 ?sense.
  }
  UNION
  {
    ?sense p:P5831/ps:P5831 ?example.
  }
  FILTER(LANG(?lemma)="en" && LANG(?example)="en")
} ORDER BY ?lexeme ?sense ?example'''

def acquire(output, limit=15000, max_pages=5):
    """Fetch deterministic OFFSET pages; fail closed if the configured cap truncates data."""
    if limit < 1 or max_pages < 1:
        raise ValueError("limit and max_pages must both be positive")
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    endpoints=["https://query-next.wikidata.org/sparql","https://qlever.dev/api/wikidata","https://query.wikidata.org/sparql"]
    endpoint=None
    chunks=[]; total=0; pages=0
    for page in range(max_pages):
        query=QUERY+f" LIMIT {limit} OFFSET {page*limit}"
        last_error=None
        # Keep one endpoint for the whole snapshot: changing SPARQL backends between
        # OFFSET pages can make ordering and page boundaries inconsistent.
        candidates=[endpoint] if endpoint else endpoints
        for candidate_endpoint in candidates:
            url=candidate_endpoint+"?"+urllib.parse.urlencode({"query":query,"format":"text/tab-separated-values"})
            req=urllib.request.Request(url,headers={"User-Agent":"KnowledgeCompression-LS17/1.0 (research benchmark; https://github.com/wizekin/Knowledge-Compression)","Accept":"text/tab-separated-values"})
            try:
                with urllib.request.urlopen(req,timeout=120) as response: data=response.read()
                endpoint=candidate_endpoint
                break
            except (urllib.error.HTTPError,urllib.error.URLError) as exc:
                last_error=exc
                if endpoint:
                    raise RuntimeError(f"Selected Wikidata endpoint failed mid-snapshot ({endpoint}); refusing to mix endpoints: {exc}") from exc
        else:
            # Select the first available endpoint on page zero only.
            raise RuntimeError(f"All Wikidata SPARQL endpoints failed: {last_error}")
        lines=data.splitlines(keepends=True)
        if not lines:
            raise ValueError(f"Wikidata endpoint returned an empty response for page {page+1}")
        if page==0:
            chunks.append(data)
        else:
            chunks.extend(lines[1:])
        line_count=max(0,len(lines)-1); total+=line_count; pages=page+1
        if line_count < limit:
            break
        if page+1 == max_pages:
            raise ValueError(
                f"Wikidata query is still full after {max_pages} pages ({total} rows); "
                "increase --max-pages and rerun. No partial TSV was written."
            )
        # Public WDQS is rate-limited; QLever/query-next can be paged more frequently.
        time.sleep(65 if endpoint == "https://query.wikidata.org/sparql" else 1)
    payload=b"".join(chunks)
    output.write_bytes(payload)
    report={"source":"Wikidata-Lexemes","query":QUERY,"endpoint":endpoint,"fallback_order":endpoints,
      "pages":pages,"page_size":limit,"rows":total,"bytes":len(payload),
      "sha256":hashlib.sha256(payload).hexdigest(),"complete":True,
      "license":"CC0-1.0","acquired_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())}
    output.with_suffix(output.suffix+".provenance.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True)
    p.add_argument("--limit",type=int,default=15000)
    p.add_argument("--max-pages",type=int,default=5)
    a=p.parse_args(); print(json.dumps(acquire(a.output,a.limit,a.max_pages),indent=2))
if __name__=="__main__": main()
