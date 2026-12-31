"""LS-1.6: conservative candidate-contrastive scoring with typed WordNet relations."""
from __future__ import annotations
from typing import Any
from lexicon import tokenize, normalize_lemma
from contextual_wsd import STOPWORDS
from compositional_context import analyze_compositional_context, _sentence_ranges

FORMAT, VERSION = "KC-RELATION-AWARE-WSD", "1.0.0"
MIN_SCORE, MIN_MARGIN = 1.0, 1.0
RELATION_WEIGHT = 0.5

def _lemmas(text: str, lexicon: Any) -> set[str]:
    vals = {normalize_lemma(text)}
    try:
        vals.update(normalize_lemma(x["lemma"]) for x in lexicon.lemmatize(text))
    except (AttributeError, KeyError, TypeError):
        pass
    return {x for x in vals if x and x not in STOPWORDS}

def _signature(sense: dict, lexicon: Any) -> set[str]:
    out=set()
    for part in [sense.get("definition_gloss","")] + sense.get("members_same_sense",[]):
        for token in tokenize(part):
            if token["kind"]=="word": out.update(_lemmas(token["text"],lexicon))
    return out

def analyze_relation_aware(text: str, lexicon: Any, relation_signatures: dict[str, list[dict]] | None = None,
                           target_pos_by_span: dict | None = None) -> dict:
    if not isinstance(text,str): raise TypeError("text must be str")
    relation_signatures = relation_signatures or {}
    role_data=analyze_compositional_context(text,lexicon)
    roles={(t["char_start"],t["char_end"]):t for s in role_data["sentences"] for t in s["tokens"]}
    output=[]
    for sent_no,(start,end) in enumerate(_sentence_ranges(text),1):
        tokens=[t for t in tokenize(text[start:end]) if t["kind"]=="word"]
        termsets=[_lemmas(t["text"],lexicon) for t in tokens]
        for ti,target in enumerate(tokens):
            span=(start+target["start"],start+target["end"])
            pos=(target_pos_by_span or {}).get(span)
            senses=lexicon.lookup(target["text"],pos=pos).get("senses",[])
            base=[_signature(s,lexicon) for s in senses]
            related=[]
            for sense in senses:
                records=relation_signatures.get(sense["synset_id"],[])
                terms=set()
                for record in records:
                    terms.update(record.get("terms",[]))
                related.append(terms)
            context=set().union(*(x for j,x in enumerate(termsets) if j!=ti)) if len(tokens)>1 else set()
            n=len(senses); ranked=[]
            for i,sense in enumerate(senses):
                evidence=[]; score=0.0
                for term in sorted(context & base[i]):
                    freq=sum(term in sig for sig in base)
                    weight=(1.0 if n==1 else (n-freq)/(n-1))
                    score+=weight
                    evidence.append({"term":term,"source":"definition_or_synset_member","weight":weight})
                for term in sorted(context & related[i]):
                    # A relation-derived term is deliberately discounted and
                    # cannot earn credit when it occurs in every candidate's
                    # relation neighbourhood.
                    freq=sum(term in sig for sig in related)
                    contrast=(1.0 if n==1 else (n-freq)/(n-1))
                    weight=RELATION_WEIGHT*contrast
                    if weight:
                        score+=weight
                        evidence.append({"term":term,"source":"typed_relation_neighbourhood","weight":weight})
                ranked.append({"sense_id":sense["sense_id"],"synset_id":sense["synset_id"],
                               "pos":sense["pos"],"score":score,"evidence":evidence})
            ranked.sort(key=lambda x:(-x["score"],x["sense_id"]))
            top=ranked[0]["score"] if ranked else 0.0
            second=ranked[1]["score"] if len(ranked)>1 else 0.0
            margin=top-second
            if not ranked: status,selected="no_lexical_sense",None
            elif top<MIN_SCORE: status,selected="abstained_no_discriminative_evidence",None
            elif margin<MIN_MARGIN: status,selected="abstained_ambiguous_tie",None
            else: status,selected="selected_by_relation_aware_evidence",ranked[0]["sense_id"]
            role=roles.get(span,{})
            output.append({"surface":target["text"],"char_start":span[0],"char_end":span[1],
                           "sentence_index":sent_no,"grammatical_roles":role.get("grammatical_roles",[]),
                           "ranked_senses":ranked,"top_score":top,"score_margin":margin,
                           "status":status,"selected_sense_id":selected})
    return {"format":FORMAT,"version":VERSION,
            "method":"LS-1.5 contrastive lexical evidence plus discounted typed relation-neighbour evidence",
            "thresholds":{"minimum_score":MIN_SCORE,"minimum_margin":MIN_MARGIN,
                          "relation_weight":RELATION_WEIGHT},
            "results":output,
            "limitations":["Relation neighbourhoods are lexical-resource associations, not contextual entailments.",
                           "Relation-derived evidence is discounted and candidate-contrastive.",
                           "Scores are deterministic weights, not probabilities."]}
