"""Deterministic, evidence-traceable lexical-overlap WSD baseline.

This is an interpretable baseline, not a trained or calibrated semantic model.
It ranks senses by overlap between sentence-context lemmas and each WordNet
sense's definition/member signature. Ties and weak evidence cause abstention.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

from lexicon import tokenize, normalize_lemma, strip_gloss_examples

FORMAT = "KC-CONTEXTUAL-WSD"
VERSION = "1.0.0"
MIN_SCORE = 1
MIN_MARGIN = 1

# Fixed, versioned function-word list; not a learned corpus statistic.
STOPWORDS = frozenset("""
a an the and or but if then else when while where who whom whose which what
this that these those i me my we us our you your he him his she her it its
they them their is am are was were be been being do does did have has had
can could will would shall should may might must to of in on at by for from
with about into over under after before as than so not no too very
""".split())


def _words(text: str) -> list[str]:
    return [x["text"] for x in tokenize(text) if x["kind"] == "word"]


def _lemma_options(word: str, lexicon: Any) -> set[str]:
    options = {normalize_lemma(word)}
    try:
        for item in lexicon.lemmatize(word):
            options.add(normalize_lemma(item["lemma"]))
    except (AttributeError, KeyError, TypeError):
        pass
    return {x for x in options if x and x not in STOPWORDS}


def _sentence_ranges(text: str) -> list[tuple[int, int]]:
    # Punctuation is a boundary only when it is followed by whitespace/end.
    ranges, start = [], 0
    for match in re.finditer(r"[.!?]+(?=\s|$)", text):
        end = match.end()
        if text[start:end].strip():
            ranges.append((start, end))
        start = end
    if text[start:].strip():
        ranges.append((start, len(text)))
    return ranges


def _sense_signature(sense: dict, lexicon: Any) -> set[str]:
    pieces = [strip_gloss_examples(sense.get("definition_gloss", ""))]
    pieces.extend(sense.get("members_same_sense", []))
    signature: set[str] = set()
    for piece in pieces:
        for word in _words(piece):
            signature.update(_lemma_options(word, lexicon))
    return signature


def analyze_contextual_senses(text: str, lexicon: Any, target_pos_by_span: dict | None = None) -> dict:
    if not isinstance(text, str):
        raise TypeError("text must be str")
    results = []
    for sentence_index, (start, end) in enumerate(_sentence_ranges(text), 1):
        sentence = text[start:end]
        tokens = tokenize(sentence)
        word_tokens = [t for t in tokens if t["kind"] == "word"]
        for target in word_tokens:
            surface = target["text"]
            pos_hint = (target_pos_by_span or {}).get((start + target["start"], start + target["end"]))
            lookup = lexicon.lookup(surface, pos=pos_hint)
            senses = lookup.get("senses", [])
            context_counter: Counter[str] = Counter()
            context_surface = []
            for other in word_tokens:
                if other["start"] == target["start"]:
                    continue
                context_surface.append(other["text"])
                context_counter.update(_lemma_options(other["text"], lexicon))
            context_terms = set(context_counter)
            ranked = []
            for sense in senses:
                signature = _sense_signature(sense, lexicon)
                overlap = sorted(context_terms & signature)
                ranked.append({
                    "sense_id": sense["sense_id"],
                    "synset_id": sense["synset_id"],
                    "lemma": sense["lemma"],
                    "pos": sense["pos"],
                    "gloss": sense.get("definition_gloss", ""),
                    "score": len(overlap),
                    "overlap_evidence": overlap,
                    "signature_size": len(signature),
                })
            ranked.sort(key=lambda x: (-x["score"], x["sense_id"]))
            top = ranked[0]["score"] if ranked else 0
            second = ranked[1]["score"] if len(ranked) > 1 else 0
            margin = top - second
            if not ranked:
                status, selected = "no_lexical_sense", None
            elif top < MIN_SCORE:
                status, selected = "abstained_no_contextual_evidence", None
            elif margin < MIN_MARGIN:
                status, selected = "abstained_ambiguous_tie", None
            else:
                status, selected = "selected_by_lexical_overlap", ranked[0]["sense_id"]
            results.append({
                "surface": surface,
                "char_start": start + target["start"],
                "char_end": start + target["end"],
                "sentence_index": sentence_index,
                "context_tokens": context_surface,
                "context_terms": sorted(context_terms),
                "ranked_senses": ranked,
                "top_score": top,
                "score_margin": margin,
                "status": status,
                "selected_sense_id": selected,
                "method": "unweighted_lesk_style_gloss_and_synset_member_overlap",
                "thresholds": {"minimum_score": MIN_SCORE, "minimum_margin": MIN_MARGIN},
            })
    return {
        "format": FORMAT, "version": VERSION,
        "method": "Deterministic Lesk-style overlap between sentence context and sense gloss/member terms.",
        "selection_is_probability": False,
        "results": results,
        "limitations": [
            "A lexical-overlap baseline only; no syntactic parsing, learned representations or contextual embeddings.",
            "Sense glosses and synset members are incomplete descriptions; absence of overlap is not evidence that a sense is wrong.",
            "Scores are counts, not probabilities or calibrated confidence.",
            "Sentence segmentation is punctuation-based and may split or combine sentences imperfectly.",
            "A selected sense is a lexical ranking result, not a verified fact or a knowledge claim.",
        ],
    }
