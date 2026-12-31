"""Capture current page revisions once; reuse the saved snapshot for reproducibility."""
import argparse, hashlib, json, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

API="https://en.wikipedia.org/w/api.php"
UA="KnowledgeCompressionEvaluationFoundation/1.0 (research; repository wizekin/Knowledge-Compression)"
def fetch(title,domain):
    q={"action":"query","prop":"revisions","titles":title,"rvprop":"ids|timestamp|content","rvslots":"main","format":"json","formatversion":"2"}
    req=urllib.request.Request(API+"?"+urllib.parse.urlencode(q),headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=45) as response: data=json.loads(response.read().decode())
    pages=data.get("query",{}).get("pages",[])
    if not pages or "missing" in pages[0]: raise ValueError("missing:"+title)
    page=pages[0]; rev=page["revisions"][0]; text=rev.get("slots",{}).get("main",{}).get("content")
    if not isinstance(text,str): raise ValueError("missing revision text:"+title)
    return {"page_id":page["pageid"],"title":page["title"],"revision_id":rev["revid"],"timestamp":rev["timestamp"],
      "domain":domain,"wikitext":text,"source_uri":"https://en.wikipedia.org/wiki/"+urllib.parse.quote(page["title"].replace(" ","_")),
      "revision_uri":f"https://en.wikipedia.org/w/index.php?oldid={rev['revid']}","license":"CC-BY-SA-4.0",
      "attribution":f"Wikipedia contributors, {page['title']}; revision {rev['revid']}; CC BY-SA 4.0"}

def capture(config,output):
    cfg=json.loads(Path(config).read_text()); pages=[]; skipped=[]; seen=set()
    for item in cfg["pages"]:
        if set(item)!={"title","domain"} or not item["title"].strip() or not item["domain"].strip(): raise ValueError("invalid page config")
        key=item["title"].casefold()
        if key in seen: raise ValueError("duplicate page title: "+item["title"])
        seen.add(key)
        try: pages.append(fetch(item["title"],item["domain"]))
        except ValueError as e:
            if str(e).startswith("missing:"): skipped.append({"title":item["title"],"reason":str(e)})
            else: raise
        time.sleep(.2)
    if len(pages)<8: raise RuntimeError(f"only {len(pages)} pages resolved; need at least 8")
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\\n" for x in pages),encoding="utf-8")
    manifest={"status":"captured_revision_snapshot","captured_at_utc":datetime.now(timezone.utc).isoformat(),
      "config_sha256":hashlib.sha256(Path(config).read_bytes()).hexdigest(),"snapshot_file":out.name,
      "snapshot_sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"page_count":len(pages),"skipped_pages":skipped,
      "pages":[{k:x[k] for k in ("title","page_id","revision_id","timestamp","domain","source_uri","revision_uri","license","attribution")} for x in pages],
      "label_limit":"Wikipedia links are inherited editorial link choices converted by code into weak machine labels."}
    (out.parent/"capture_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--config",required=True); p.add_argument("--output",required=True); a=p.parse_args()
    m=capture(a.config,a.output); print(json.dumps({"status":m["status"],"pages":m["page_count"],"sha256":m["snapshot_sha256"]},indent=2))
