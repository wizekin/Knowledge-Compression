"""Batch-capture current Wikipedia revisions once; reuse saved snapshots for reproduction."""
import argparse, hashlib, json, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

API="https://en.wikipedia.org/w/api.php"
UA="Mozilla/5.0 (compatible; KnowledgeCompressionEvaluationFoundation/1.0; +https://github.com/wizekin/Knowledge-Compression)"
def parse_payload(payload, configured):
    domains={x["title"].casefold():x["domain"] for x in configured}
    aliases=dict(domains); query=payload.get("query",{})
    for mapping in query.get("normalized",[])+query.get("redirects",[]):
        source=mapping["from"].casefold(); target=mapping["to"].casefold()
        if source in aliases: aliases[target]=aliases[source]
    pages=[]; skipped=[]
    for page in query.get("pages",[]):
        if "missing" in page:
            skipped.append({"title":page.get("title","unknown"),"reason":"missing page"})
            continue
        revisions=page.get("revisions",[])
        if not revisions:
            skipped.append({"title":page["title"],"reason":"no revision returned"}); continue
        revision=revisions[0]; text=revision.get("slots",{}).get("main",{}).get("content")
        if not isinstance(text,str): raise ValueError("missing revision text: "+page["title"])
        domain=aliases.get(page["title"].casefold())
        if domain is None: raise ValueError("could not map domain for returned page: "+page["title"])
        title=page["title"]; rid=revision["revid"]
        pages.append({"page_id":page["pageid"],"title":title,"revision_id":rid,"timestamp":revision["timestamp"],
          "domain":domain,"wikitext":text,"source_uri":"https://en.wikipedia.org/wiki/"+urllib.parse.quote(title.replace(" ","_")),
          "revision_uri":f"https://en.wikipedia.org/w/index.php?oldid={rid}","license":"CC-BY-SA-4.0",
          "attribution":f"Wikipedia contributors, {title}; revision {rid}; CC BY-SA 4.0"})
    return pages,skipped

def fetch_batch(configured):
    titles="|".join(x["title"] for x in configured)
    q={"action":"query","prop":"revisions","titles":titles,"redirects":"1","rvprop":"ids|timestamp|content",
       "rvslots":"main","format":"json","formatversion":"2","maxlag":"5"}
    req=urllib.request.Request(API+"?"+urllib.parse.urlencode(q),headers={"User-Agent":UA,"Accept":"application/json"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req,timeout=90) as response: payload=json.loads(response.read().decode("utf-8"))
            return parse_payload(payload,configured)
        except urllib.error.HTTPError as exc:
            if exc.code not in (429,503) or attempt==5: raise
            retry=exc.headers.get("Retry-After")
            delay=float(retry) if retry and retry.isdigit() else min(120,10*(2**attempt))
            time.sleep(delay)
    raise RuntimeError("Wikipedia API retry limit exhausted")

def capture(config,output):
    cfg=json.loads(Path(config).read_text(encoding="utf-8")); configured=cfg["pages"]
    if not isinstance(configured,list) or not configured: raise ValueError("config pages must be a non-empty list")
    seen=set()
    for item in configured:
        if set(item)!={"title","domain"} or not item["title"].strip() or not item["domain"].strip(): raise ValueError("invalid page config")
        key=item["title"].casefold()
        if key in seen: raise ValueError("duplicate page title: "+item["title"])
        seen.add(key)
    pages,skipped=fetch_batch(configured)
    if len(pages)<8: raise RuntimeError(f"only {len(pages)} pages resolved; need at least 8")
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in pages),encoding="utf-8")
    manifest={"status":"captured_revision_snapshot","captured_at_utc":datetime.now(timezone.utc).isoformat(),
      "config_sha256":hashlib.sha256(Path(config).read_bytes()).hexdigest(),"snapshot_file":out.name,
      "snapshot_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"page_count":len(pages),"skipped_pages":skipped,
      "pages":[{k:x[k] for k in ("title","page_id","revision_id","timestamp","domain","source_uri","revision_uri","license","attribution")} for x in pages],
      "label_limit":"Wikipedia links are inherited editorial link choices converted by code into weak machine labels.",
      "capture_method":"single batched MediaWiki API query with revision IDs pinned"}
    (out.parent/"capture_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--config",required=True); p.add_argument("--output",required=True); a=p.parse_args()
    m=capture(a.config,a.output); print(json.dumps({"status":m["status"],"pages":m["page_count"],"sha256":m["snapshot_sha256"]},indent=2))
