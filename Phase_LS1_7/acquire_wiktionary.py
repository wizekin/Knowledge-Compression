"""Download the small Simple English Wiktionary/Wiktextract snapshot."""
import argparse,gzip,hashlib,json,shutil,urllib.request
from pathlib import Path
URL="https://kaikki.org/simplewiktionary/raw-wiktextract-data.jsonl.gz"
SOURCE_PAGE="https://kaikki.org/simplewiktionary/rawdata.html"
def download(output):
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    request=urllib.request.Request(URL,headers={"User-Agent":"KnowledgeCompression-LS17/1.0"})
    with urllib.request.urlopen(request,timeout=120) as response, output.open("wb") as target:
        shutil.copyfileobj(response,target)
    count=0
    with gzip.open(output,"rt",encoding="utf-8") as stream:
        for line in stream:
            if line.strip(): count+=1
    report={"source":"Simple-Wiktionary-Wiktextract","url":URL,"source_page":SOURCE_PAGE,
      "bytes":output.stat().st_size,"sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
      "jsonl_records":count,"license":"CC-BY-SA-4.0 and GFDL (upstream Wiktionary content)"}
    output.with_suffix(output.suffix+".provenance.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True)
    a=p.parse_args();print(json.dumps(download(a.output),indent=2))
if __name__=="__main__":main()
