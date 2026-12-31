"""Rule-based grammatical-role hypotheses and role-aware lexical composition.

No trained parser is used. The analyzer proposes shallow roles from lexical POS
candidates and local surface patterns. Ambiguity is retained. Role-weighted
gloss/member overlap is a diagnostic baseline, not full semantic parsing.
"""
from __future__ import annotations
import re
from typing import Any
from lexicon import tokenize, normalize_lemma, strip_gloss_examples

FORMAT="KC-COMPOSITIONAL-CONTEXT"
VERSION="1.0.0"
PREPOSITIONS=frozenset("""about above across after against along among around at before behind below beneath beside between beyond by despite down during except for from in inside into like near of off on onto opposite out outside over past through throughout to toward under underneath until up upon via with within without""".split())
DETERMINERS=frozenset("""a an the this that these those each every some any no my your his her its our their""".split())
COPULAS=frozenset({"be","am","is","are","was","were","been","being","seem","seems","seemed","become","becomes","became"})
WEIGHTS={"predicate":3,"subject":2,"direct_object":2,"preposition_object":2,"complement":2,"noun_modifier":1,"other_context":1}
MIN_SCORE=1
MIN_MARGIN=1

def _sentence_ranges(text:str):
    ranges=[]; start=0
    for m in re.finditer(r"[.!?]+(?=\s|$)",text):
        if text[start:m.end()].strip(): ranges.append((start,m.end()))
        start=m.end()
    if text[start:].strip(): ranges.append((start,len(text)))
    return ranges

def _lemma_options(word:str, lexicon:Any)->set[str]:
    vals={normalize_lemma(word)}
    try:
        vals.update(normalize_lemma(x["lemma"]) for x in lexicon.lemmatize(word))
    except (AttributeError,KeyError,TypeError):
        pass
    return {x for x in vals if x}

def _info(word:str, lexicon:Any)->dict:
    try: item=lexicon.lookup(word)
    except (AttributeError,KeyError,TypeError): item={}
    return {"pos":set(x.get("pos") for x in item.get("possible_lemmas",[]) if x.get("pos")),
            "lemmas":_lemma_options(word,lexicon),"senses":item.get("senses",[])}

def _noun_head(indices:list[int], infos:list[dict])->int|None:
    nouns=[i for i in indices if "n" in infos[i]["pos"]]
    return nouns[-1] if nouns else None

def _add_role(roles:list[dict], index:int, role:str, predicate:int|None, evidence:str):
    roles[index].append({"role":role,"predicate_token_index":predicate,"rule":evidence})

def _frames(tokens:list[dict], infos:list[dict])->list[dict]:
    roles=[[] for _ in tokens]; frames=[]
    verbs=[i for i,x in enumerate(infos) if "v" in x["pos"]]
    for vi in verbs:
        prev=max([v for v in verbs if v<vi],default=-1)
        nxt=min([v for v in verbs if v>vi],default=len(tokens))
        # A nearby noun phrase before the verb is a subject candidate.
        left=[i for i in range(prev+1,vi) if "n" in infos[i]["pos"] and tokens[i]["text"].casefold() not in DETERMINERS]
        si=_noun_head(left,infos)
        if si is not None:
            _add_role(roles,si,"subject",vi,"nearest_preverbal_noun_phrase_head")
        _add_role(roles,vi,"predicate",vi,"lexicon_verb_candidate")
        # Direct object: noun phrase after verb and before the next verb/preposition.
        boundary=next((i for i in range(vi+1,nxt) if tokens[i]["text"].casefold() in PREPOSITIONS),nxt)
        right=[i for i in range(vi+1,boundary) if "n" in infos[i]["pos"] and tokens[i]["text"].casefold() not in DETERMINERS]
        oi=_noun_head(right,infos)
        if oi is not None:
            _add_role(roles,oi,"direct_object",vi,"nearest_postverbal_noun_phrase_head")
        frames.append({"predicate_token_index":vi,"predicate":tokens[vi]["text"],
                       "subject_token_index":si,"direct_object_token_index":oi})
    # Prepositional phrase: the rightmost noun candidate before the next
    # preposition or verb is treated as the phrase head; earlier nouns are modifiers.
    for pi,tok in enumerate(tokens):
        prep=tok["text"].casefold()
        if prep not in PREPOSITIONS: continue
        end=next((j for j in range(pi+1,len(tokens))
                  if tokens[j]["text"].casefold() in PREPOSITIONS or "v" in infos[j]["pos"]),len(tokens))
        noun_indices=[j for j in range(pi+1,end) if "n" in infos[j]["pos"] and tokens[j]["text"].casefold() not in DETERMINERS]
        head=_noun_head(noun_indices,infos)
        if head is not None:
            _add_role(roles,head,"preposition_object",None,"preposition_followed_by_noun_phrase")
            for j in noun_indices:
                if j!=head: _add_role(roles,j,"noun_modifier",None,"preceding_noun_in_prepositional_phrase")
    # Copular complement candidates (noun/adjective after a copula).
    for frame in frames:
        vi=frame["predicate_token_index"]
        if tokens[vi]["text"].casefold() not in COPULAS: continue
        end=next((j for j in range(vi+1,len(tokens)) if "v" in infos[j]["pos"]),len(tokens))
        comp=next((j for j in range(vi+1,end) if ("a" in infos[j]["pos"] or "n" in infos[j]["pos"])),None)
        if comp is not None: _add_role(roles,comp,"complement",vi,"copular_complement_candidate")
    return [{"token_index":i,"roles":sorted(r,key=lambda x:(x["role"],-1 if x["predicate_token_index"] is None else x["predicate_token_index"]))} for i,r in enumerate(roles)],frames

def _signature(sense:dict,lexicon:Any)->set[str]:
    text=" ".join([strip_gloss_examples(sense.get("definition_gloss",""))]+sense.get("members_same_sense",[]))
    return {lemma for tok in tokenize(text) if tok["kind"]=="word" for lemma in _lemma_options(tok["text"],lexicon)}

def analyze_compositional_context(text:str,lexicon:Any)->dict:
    if not isinstance(text,str): raise TypeError("text must be str")
    output=[]
    for sentence_no,(start,end) in enumerate(_sentence_ranges(text),1):
        sentence=text[start:end]; tokens=[x for x in tokenize(sentence) if x["kind"]=="word"]
        infos=[_info(t["text"],lexicon) for t in tokens]
        role_rows,frames=_frames(tokens,infos)
        token_results=[]
        for ti,target in enumerate(tokens):
            senses=infos[ti]["senses"]
            ranked=[]
            for sense in senses:
                sig=_signature(sense,lexicon); evidence=[]; score=0
                for ci,context in enumerate(tokens):
                    if ci==ti: continue
                    matches=sorted(infos[ci]["lemmas"] & sig)
                    if not matches: continue
                    roles=role_rows[ci]["roles"]
                    role_names=sorted({r["role"] for r in roles}) or ["other_context"]
                    weight=max(WEIGHTS.get(r,1) for r in role_names)
                    score+=weight
                    evidence.append({"context_token":context["text"],"token_index":ci,
                                     "roles":role_names,"matched_terms":matches,"weight":weight})
                ranked.append({"sense_id":sense["sense_id"],"synset_id":sense["synset_id"],
                               "pos":sense["pos"],"gloss":sense.get("definition_gloss",""),
                               "score":score,"evidence":evidence})
            ranked.sort(key=lambda x:(-x["score"],x["sense_id"]))
            top=ranked[0]["score"] if ranked else 0; second=ranked[1]["score"] if len(ranked)>1 else 0
            margin=top-second
            if not ranked: status,selected="no_lexical_sense",None
            elif top<MIN_SCORE: status,selected="abstained_no_role_evidence",None
            elif margin<MIN_MARGIN: status,selected="abstained_ambiguous_tie",None
            else: status,selected="selected_by_role_weighted_overlap",ranked[0]["sense_id"]
            token_results.append({"surface":target["text"],"char_start":start+target["start"],
                "char_end":start+target["end"],"pos_candidates":sorted(infos[ti]["pos"]),
                "grammatical_roles":role_rows[ti]["roles"],"ranked_senses":ranked,
                "top_score":top,"score_margin":margin,"status":status,"selected_sense_id":selected})
        output.append({"sentence_index":sentence_no,"char_start":start,"char_end":end,
                       "tokens":token_results,"predicate_frames":frames})
    return {"format":FORMAT,"version":VERSION,
            "method":"Shallow POS-guided role hypotheses plus role-weighted lexical overlap",
            "role_weights":WEIGHTS,"thresholds":{"minimum_score":MIN_SCORE,"minimum_margin":MIN_MARGIN},
            "sentences":output,
            "limitations":["Roles are heuristic hypotheses from local surface order and lexicon POS candidates, not dependency-parser output.",
             "The method handles only simple local subject/predicate/object, prepositional-object and copular-complement patterns.",
             "Coordination, passive voice, relative clauses, long-distance dependencies, ellipsis, control and complex noun phrases are not robustly parsed.",
             "Role-weighted gloss/member overlap is not a compositional semantic model and scores are not probabilities.",
             "No factual verification or knowledge-claim generation occurs."]}
