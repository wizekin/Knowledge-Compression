"""Candidate-contrastive lexical evidence scorer for LS-1.5."""
from __future__ import annotations
from typing import Any
from fractions import Fraction
from lexicon import tokenize, normalize_lemma, strip_gloss_examples
from contextual_wsd import STOPWORDS
from compositional_context import analyze_compositional_context, _sentence_ranges

FORMAT = "KC-CONTRASTIVE-WSD"
VERSION = "1.1.0"
MIN_SCORE = 1.0
MIN_MARGIN = 1.0

def _lemma_options(word: str, lexicon: Any) -> set[str]:
    values = {normalize_lemma(word)}
    try:
        values.update(normalize_lemma(row["lemma"]) for row in lexicon.lemmatize(word))
    except (AttributeError, KeyError, TypeError):
        pass
    return {value for value in values if value and value not in STOPWORDS}

def _signature(sense: dict, lexicon: Any) -> set[str]:
    terms = set()
    for piece in [strip_gloss_examples(sense.get("definition_gloss", ""))] + sense.get("members_same_sense", []):
        for token in tokenize(piece):
            if token["kind"] == "word":
                terms.update(_lemma_options(token["text"], lexicon))
    return terms

def analyze_contrastive_senses(text: str, lexicon: Any, target_pos_by_span: dict | None = None) -> dict:
    if not isinstance(text, str):
        raise TypeError("text must be str")
    role_analysis = analyze_compositional_context(text, lexicon)
    role_by_span = {(t["char_start"], t["char_end"]): t for s in role_analysis["sentences"] for t in s["tokens"]}
    output = []
    for sentence_no, (start, end) in enumerate(_sentence_ranges(text), 1):
        tokens = [t for t in tokenize(text[start:end]) if t["kind"] == "word"]
        token_terms = [_lemma_options(t["text"], lexicon) for t in tokens]
        for target_index, target in enumerate(tokens):
            absolute_start, absolute_end = start + target["start"], start + target["end"]
            pos_hint = (target_pos_by_span or {}).get((absolute_start, absolute_end))
            senses = lexicon.lookup(target["text"], pos=pos_hint).get("senses", [])
            signatures = [_signature(s, lexicon) for s in senses]
            count = len(signatures)
            context_terms = set().union(*(v for i, v in enumerate(token_terms) if i != target_index)) if len(tokens) > 1 else set()
            ranked = []
            for sense, signature in zip(senses, signatures):
                matched = sorted(context_terms & signature)
                score_exact, evidence = Fraction(0, 1), []
                for term in matched:
                    frequency = sum(term in other for other in signatures)
                    weight_exact = Fraction(1, 1) if count == 1 else Fraction(count - frequency, count - 1)
                    score_exact += weight_exact
                    evidence.append({"term": term, "candidate_frequency": frequency,
                                     "candidate_count": count,
                                     "discriminative_weight": float(weight_exact),
                                     "discriminative_weight_fraction": f"{weight_exact.numerator}/{weight_exact.denominator}"})
                ranked.append({"sense_id": sense["sense_id"], "synset_id": sense["synset_id"],
                               "pos": sense["pos"], "score": float(score_exact),
                               "score_fraction": [score_exact.numerator, score_exact.denominator],
                               "matched_terms": matched, "evidence_contributions": evidence})
            ranked.sort(key=lambda r: (-r["score"], r["sense_id"]))
            top_exact = Fraction(*ranked[0]["score_fraction"]) if ranked else Fraction(0, 1)
            second_exact = Fraction(*ranked[1]["score_fraction"]) if len(ranked) > 1 else Fraction(0, 1)
            margin_exact = top_exact - second_exact
            top, margin = float(top_exact), float(margin_exact)
            if not ranked:
                status, selected = "no_lexical_sense", None
            elif top_exact < Fraction(str(MIN_SCORE)):
                status, selected = "abstained_no_discriminative_evidence", None
            elif margin_exact < Fraction(str(MIN_MARGIN)):
                status, selected = "abstained_ambiguous_tie", None
            else:
                status, selected = "selected_by_contrastive_evidence", ranked[0]["sense_id"]
            role = role_by_span.get((absolute_start, absolute_end), {})
            output.append({"surface": target["text"], "char_start": absolute_start,
                           "char_end": absolute_end, "sentence_index": sentence_no,
                           "grammatical_roles": role.get("grammatical_roles", []),
                           "ranked_senses": ranked, "top_score": top, "score_margin": margin,
                           "status": status, "selected_sense_id": selected})
    return {"format": FORMAT, "version": VERSION,
            "method": "Candidate-contrastive unique-term overlap; role hypotheses diagnostic only",
            "thresholds": {"minimum_score": MIN_SCORE, "minimum_margin": MIN_MARGIN},
            "results": output,
            "limitations": ["Candidate frequency is computed only across available lexical senses.",
                            "Scores are deterministic evidence weights, not probabilities.",
                            "Role hypotheses are reported but do not affect scores."]}
