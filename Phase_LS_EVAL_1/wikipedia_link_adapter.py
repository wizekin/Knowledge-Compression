"""Extract prose-context weak entity-disambiguation examples from pinned Wikipedia revisions."""
import argparse, hashlib, json, re
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote

LINK=re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")

def remove_templates(text):
    out=[]; depth=0; i=0
    while i<len(text):
        if text.startswith("{{",i): depth+=1; i+=2; continue
        if depth and text.startswith("}}",i): depth-=1; i+=2; continue
        if depth==0: out.append(text[i])
        i+=1
    return "".join(out)

def preprocess(text):
    text=re.sub(r"<!--.*?-->"," ",text,flags=re.S)
    text=remove_templates(text)
    text=re.sub(r"\{\|.*?\|\}"," ",text,flags=re.S)
    text=re.sub(r"<ref\b[^>]*>.*?</ref>"," ",text,flags=re.S|re.I)
    text=re.sub(r"<(gallery|math|nowiki)\b[^>]*>.*?</\1>"," ",text,flags=re.S|re.I)
    text=re.sub(r"\[\[(?:File|Image|Category):.*?\]\]"," ",text,flags=re.S|re.I)
    text=re.sub(r"(?m)^\s*={2,}.*?={2,}\s*$"," ",text)
    text=re.sub(r"\[(?:https?:)?//[^\s\]]+\s*([^\]]*)\]",r"\1",text)
    return text

def clean(text):
    text=re.sub(r"<[^>]+>"," ",text); text=re.sub(r"'{2,5}","",text)
    text=text.replace("&nbsp;"," ").replace("&amp;","&")
    text=re.sub(r"(?m)^\s*[*#;:]+\s*","",text)
    return re.sub(r"\s+"," ",text)

def render(wikitext):
    wikitext=preprocess(wikitext)
    parts=[]; marks=[]; pos=0
    for i,m in enumerate(LINK.finditer(wikitext)):
        before=clean(wikitext[pos:m.start()])
        if before: parts.append(before)
        target=m.group(1).strip().replace("_"," ")
        anchor=clean(m.group(2) if m.group(2) is not None else target).strip()
        marker=f"ZXQMARKER{i}QXZ"
        if anchor and not target.casefold().startswith(("file:","image:","category:","template:","special:","help:")):
            parts.append(marker); marks.append((marker,target,anchor))
        pos=m.end()
    tail=clean(wikitext[pos:])
    if tail: parts.append(tail)
    text=re.sub(r"\s+"," ","".join(parts)).strip()
    text=re.sub(r"\s+([,.;:!?])",r"\1",text)
    text=re.sub(r"([(])\s+",r"\1",text); text=re.sub(r"\s+([)])",r"\1",text)
    links=[]
    for marker,target,anchor in marks:
        start=text.find(marker)
        if start>=0:
            text=text.replace(marker,anchor,1)
            links.append({"target":target,"anchor":anchor,"start":start,"end":start+len(anchor)})
    return text,links

def is_prose_context(text):
    if not text or len(text)>600: return False
    if any(x in text for x in "|={}<>[]"): return False
    if re.search(r"\b(?:wp|wikipedia):",text,re.I): return False
    if text.lstrip().startswith(("*","#",";","|","!")): return False
    words=re.findall(r"[\w]+(?:['’][\w]+)?",text,re.UNICODE)
    if not 4<=len(words)<=80: return False
    alpha=sum(c.isalpha() for c in text)
    return alpha/max(1,len(text))>=.45

def sentence(text,start,end):
    left=max([text.rfind(x,0,start) for x in ".!?\n"])+1
    stops=[p for x in ".!?\n" if (p:=text.find(x,end))>=0]; right=min(stops)+1 if stops else len(text)
    while left<right and text[left].isspace(): left+=1
    while right>left and text[right-1].isspace(): right-=1
    return text[left:right],start-left,end-left

def build(snapshot_path,output_path):
    pages=[json.loads(x) for x in Path(snapshot_path).read_text(encoding="utf-8").splitlines() if x.strip()]
    prepared=[]; candidates=defaultdict(set); extracted=0; filtered=0
    for page in pages:
        text,links=render(page["wikitext"])
        for link in links:
            extracted+=1
            key=" ".join(link["anchor"].casefold().split()); target=link["target"].replace("_"," ")
            candidates[key].add(target)
            context,a,b=sentence(text,link["start"],link["end"])
            if not context or context[a:b]!=link["anchor"] or not is_prose_context(context):
                filtered+=1; continue
            prepared.append((page,context,a,b,link["anchor"],target,key,link["start"]))
    rows=[]
    for page,context,a,b,anchor,target,key,global_start in prepared:
        choices=sorted(candidates[key]); raw="\0".join(map(str,(page["page_id"],page["revision_id"],global_start,a,target,context)))
        rows.append({"id":hashlib.sha256(raw.encode()).hexdigest(),"source_id":"wikipedia-en-revision-links",
          "source_doc_id":str(page["page_id"]),"domain":page["domain"],"text":context,"target_surface":anchor,
          "target_start":a,"target_end":b,"candidate_labels":choices,"gold_label":target,
          "label_origin":"Wikipedia internal-link destination in pinned article revision",
          "label_method":"Machine extraction of anchor span and target; candidates are targets observed for the same normalized anchor in the captured revisions",
          "label_status":"machine_weak","license":"CC-BY-SA-4.0",
          "source_uri":f"https://en.wikipedia.org/wiki/{quote(page['title'].replace(' ','_'))}",
          "source_revision":str(page["revision_id"]),
          "attribution":f"Wikipedia contributors, {page['title']}; revision {page['revision_id']}; https://en.wikipedia.org/w/index.php?oldid={page['revision_id']}; CC BY-SA 4.0",
          "candidate_task":"entity_disambiguation","candidate_generation":"same_anchor_targets_in_frozen_capture"})
    rows.sort(key=lambda x:x["id"]); out=Path(output_path); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in rows),encoding="utf-8")
    return {"records":len(rows),"extracted_links":extracted,"filtered_nonprose":filtered,
            "sha256":hashlib.sha256(out.read_bytes()).hexdigest(),"documents":len({x["source_doc_id"] for x in rows}),
            "ambiguous":sum(len(x["candidate_labels"])>1 for x in rows),
            "task":"entity_disambiguation_not_word_sense_disambiguation"}

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--snapshots",required=True); p.add_argument("--output",required=True); a=p.parse_args()
    print(json.dumps(build(a.snapshots,a.output),indent=2))
