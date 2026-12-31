"""Weakly labelled entity-disambiguation adapter for pinned Wikipedia revisions.
Not a WordNet word-sense disambiguation dataset.
"""
import argparse, hashlib, json, re
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

LINK=re.compile(r"\\[\\[([^\\]|#]+)(?:#[^\\]|]*)?(?:\\|([^\\]]+))?\\]\\]")
def clean(s):
    s=re.sub(r"<!--.*?-->"," ",s,flags=re.S); s=re.sub(r"\\{\\{[^{}]*\\}\\}"," ",s)
    s=re.sub(r"<[^>]+>"," ",s); s=re.sub(r"'{2,5}","",s); return " ".join(s.split())

def render(wikitext):
    parts=[]; marks=[]; pos=0
    for i,m in enumerate(LINK.finditer(wikitext)):
        before=clean(wikitext[pos:m.start()])
        if before: parts.append(before)
        target=m.group(1).strip().replace("_"," "); anchor=clean(m.group(2) if m.group(2) is not None else target)
        marker=f"ZXQMARKER{i}QXZ"
        if anchor: parts.append(marker); marks.append((marker,target,anchor))
        pos=m.end()
    tail=clean(wikitext[pos:])
    if tail: parts.append(tail)
    text=" ".join(" ".join(parts).split()); links=[]
    for marker,target,anchor in marks:
        start=text.find(marker)
        if start>=0:
            text=text.replace(marker,anchor,1); links.append({"target":target,"anchor":anchor,"start":start,"end":start+len(anchor)})
    return text,links

def sentence(text,start,end):
    left=max([text.rfind(x,0,start) for x in ".!?\\n"])+1
    stops=[p for x in ".!?\\n" if (p:=text.find(x,end))>=0]; right=min(stops)+1 if stops else len(text)
    while left<right and text[left].isspace(): left+=1
    while right>left and text[right-1].isspace(): right-=1
    return text[left:right],start-left,end-left

def build(snapshot_path,output_path):
    pages=[json.loads(x) for x in Path(snapshot_path).read_text(encoding="utf-8").splitlines() if x.strip()]
    prepared=[]; candidates=defaultdict(set)
    for page in pages:
        for link in []: pass
        text,links=render(page["wikitext"])
        for link in links:
            key=" ".join(link["anchor"].casefold().split()); target=link["target"].replace("_"," ")
            candidates[key].add(target); context,a,b=sentence(text,link["start"],link["end"])
            if context and context[a:b]==link["anchor"]:
                prepared.append((page,context,a,b,link["anchor"],target,key))
    rows=[]
    for page,context,a,b,anchor,target,key in prepared:
        choices=sorted(candidates[key]); raw="\\0".join(map(str,(page["page_id"],page["revision_id"],a,target,context)))
        rows.append({"id":hashlib.sha256(raw.encode()).hexdigest(),"source_id":"wikipedia-en-revision-links",
          "source_doc_id":str(page["page_id"]),"domain":page["domain"],"text":context,"target_surface":anchor,
          "target_start":a,"target_end":b,"candidate_labels":choices,"gold_label":target,
          "label_origin":"Wikipedia internal-link destination in pinned article revision",
          "label_method":"Machine extraction of anchor span and target; candidates are targets observed for the same normalized anchor in this capture",
          "label_status":"machine_weak","license":"CC-BY-SA-4.0",
          "source_uri":f"https://en.wikipedia.org/wiki/{quote(page['title'].replace(' ','_'))}",
          "source_revision":str(page["revision_id"]),
          "attribution":f"Wikipedia contributors, {page['title']}; revision {page['revision_id']}; https://en.wikipedia.org/w/index.php?oldid={page['revision_id']}; CC BY-SA 4.0",
          "candidate_task":"entity_disambiguation","candidate_generation":"same_anchor_targets_in_frozen_capture"})
    rows.sort(key=lambda x:x["id"]); out=Path(output_path); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\\n" for x in rows),encoding="utf-8")
    return {"records":len(rows),"sha256":hashlib.sha256(out.read_bytes()).hexdigest(),
            "documents":len({x["source_doc_id"] for x in rows}),"ambiguous":sum(len(x["candidate_labels"])>1 for x in rows),
            "task":"entity_disambiguation_not_word_sense_disambiguation"}

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--snapshots",required=True); p.add_argument("--output",required=True); a=p.parse_args()
    print(json.dumps(build(a.snapshots,a.output),indent=2))
