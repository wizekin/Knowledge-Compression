"""Evaluate LS-1.6 on the exact frozen LS-1.4 benchmark."""
from __future__ import annotations
import argparse, hashlib, json, sqlite3, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for folder in ("Phase_LS1","Phase_LS1_2","Phase_LS1_3","Phase_LS1_4","Phase_LS1_5","Phase_LS1_6"):
    sys.path.insert(0,str(ROOT/folder))
from lexicon import Lexicon, tokenize, normalize_lemma
from contextual_wsd import STOPWORDS
from evaluate_benchmark import CachedLexicon, _load_jsonl, _metrics, _group_metrics
from relation_aware_wsd import analyze_relation_aware
EXPECTED_BENCHMARK_SHA256="4fdfa28e1ef83a9ef26c08ae47c5165d26dbd73d2a2eced9c9e4cc6a2c0a1f24"

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def relation_neighbourhoods(database, lexicon):
    conn=sqlite3.connect(str(database)); conn.row_factory=sqlite3.Row
    result={}
    try:
        rows=conn.execute("SELECT source_synset_id,target_synset_id,symbol FROM relations ORDER BY source_synset_id,symbol,target_synset_id").fetchall()
        cache={}
        for row in rows:
            # Keep semantic/taxonomic relation families; exclude lexical-only
            # derivation and instance-specific pointer noise.
            if row["symbol"] not in {"@","@i","~","~i","#m","#s","#p","%m","%s","%p","=","*",">","^","!","&"}:
                continue
            target=row["target_synset_id"]
            if target not in cache:
                syn=conn.execute("SELECT gloss FROM synsets WHERE synset_id=?",(target,)).fetchone()
                members=conn.execute("SELECT lemma FROM members WHERE synset_id=? ORDER BY lemma",(target,)).fetchall()
                pieces=[syn["gloss"] if syn else ""]+[m["lemma"].replace("_"," ") for m in members]
                terms=set()
                for piece in pieces:
                    # Quoted examples are removed just as in LS-1.4.
                    import re
                    piece=re.sub(r'"[^"]*"'," ",piece or "")
                    for token in tokenize(piece):
                        if token["kind"]=="word":
                            norm=normalize_lemma(token["text"])
                            if norm and norm not in STOPWORDS: terms.add(norm)
                cache[target]=terms
            result.setdefault(row["source_synset_id"],[]).append({"relation":row["symbol"],"terms":sorted(cache[target])})
    finally: conn.close()
    return result

def evaluate(database, benchmark, output):
    if sha(benchmark)!=EXPECTED_BENCHMARK_SHA256:
        raise ValueError("Frozen LS-1.4 benchmark digest mismatch")
    items=_load_jsonl(benchmark); predictions=[]; errors=[]; cache={}; pos_hints={}
    for item in items:
        pos_hints.setdefault(item["text"],{})[(item["target_char_start"],item["target_char_end"])]=item["pos"]
    with Lexicon(database) as base:
        lex=CachedLexicon(base)
        neighbours=relation_neighbourhoods(database,lex)
        for item in items:
            text=item["text"]; start=item["target_char_start"]; end=item["target_char_end"]
            if text[start:end]!=item["target_surface"]: raise ValueError("Target span mismatch: "+item["id"])
            if text not in cache:
                result=analyze_relation_aware(text,lex,neighbours,pos_hints[text])
                cache[text]={(r["char_start"],r["char_end"]):r for r in result["results"]}
            row=cache[text].get((start,end))
            if row is None: raise ValueError("Target omitted: "+item["id"])
            if len(row["ranked_senses"])!=item["candidate_sense_count"]:
                raise ValueError("Candidate count mismatch: "+item["id"])
            predicted=row["ranked_senses"][0]["synset_id"] if row["status"]=="selected_by_relation_aware_evidence" else None
            out={"id":item["id"],"gold_synset_id":item["gold_synset_id"],"predicted_synset_id":predicted,
                 "pos":item["pos"],"ambiguity":"polysemous" if item["candidate_sense_count"]>1 else "single_sense",
                 "candidate_sense_count":item["candidate_sense_count"],"status":row["status"],
                 "top_score":row["top_score"],"score_margin":row["score_margin"]}
            predictions.append(out)
            if predicted!=item["gold_synset_id"] and len(errors)<200:
                errors.append({**out,"text":text,"target_surface":item["target_surface"],
                               "target_char_start":start,"ranked_senses":row["ranked_senses"][:10]})
    report={"format":"KC-LS16-FROZEN-BENCHMARK-RESULT","version":"1.0.0","status":"completed",
            "benchmark":{"sha256":sha(benchmark),"instances":len(items)},
            "lexicon_database_sha256":sha(database),
            "method":"LS-1.5 candidate-contrastive evidence plus 0.5-weight relation-neighbour contrastive evidence",
            "metrics":_metrics(predictions),"by_pos":_group_metrics(predictions,"pos"),
            "by_ambiguity":_group_metrics(predictions,"ambiguity"),
            "errors_or_abstentions_sample_max_200":errors,
            "limitations":["OEWN-derived source benchmark, not independent natural-language evaluation.",
                           "Relation pointers encode lexical-network associations, not contextual truth.",
                           "No human labels, LLM labels, embeddings or benchmark tuning."]}
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    Path(output).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--database",required=True,type=Path); p.add_argument("--benchmark",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path); a=p.parse_args()
    r=evaluate(a.database,a.benchmark,a.output)
    print(json.dumps({"instances":r["metrics"]["instances"],"metrics":r["metrics"],"by_ambiguity":r["by_ambiguity"]},indent=2))
if __name__=="__main__": main()
