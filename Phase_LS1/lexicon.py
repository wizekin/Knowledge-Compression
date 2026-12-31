from __future__ import annotations

import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any, Iterable

POS_NAMES = {"n": "noun", "v": "verb", "a": "adjective", "r": "adverb"}
POS_FILES = {"noun": "n", "verb": "v", "adj": "a", "adv": "r"}
RELATION_NAMES = {
    "!": "antonym",
    "@": "hypernym",
    "@i": "instance_hypernym",
    "~": "hyponym",
    "~i": "instance_hyponym",
    "#m": "member_holonym",
    "#s": "substance_holonym",
    "#p": "part_holonym",
    "%m": "member_meronym",
    "%s": "substance_meronym",
    "%p": "part_meronym",
    "=": "attribute",
    "+": "derivationally_related_form",
    ";c": "domain_of_synset_topic",
    "-c": "member_of_domain_topic",
    ";r": "domain_of_synset_region",
    "-r": "member_of_domain_region",
    ";u": "domain_of_synset_usage",
    "-u": "member_of_domain_usage",
    "*": "entailment",
    ">": "cause",
    "^": "also_see",
    "$": "verb_group",
    "&": "similar_to",
    "<": "participle_of_verb",
    "\\": "pertainym_or_derived_from_adjective",
}


def normalize_lemma(value: str) -> str:
    """Normalize a lexical lookup key without changing the stored/source form."""
    if not isinstance(value, str):
        raise TypeError("lexical input must be str")
    normalized = unicodedata.normalize("NFKC", value).casefold().strip()
    normalized = re.sub(r"\s+", "_", normalized)
    return normalized


def _is_word_base(char: str) -> bool:
    return unicodedata.category(char)[:1] in {"L", "N"}


def tokenize(text: str) -> list[dict[str, Any]]:
    """Lossless Unicode-aware tokenization, retaining original code-point spans.

    Combining marks stay attached to their preceding lexical base, so canonically
    equivalent NFC/NFD spellings remain one word token without rewriting surface text.
    """
    if not isinstance(text, str):
        raise TypeError("text must be str")
    tokens: list[dict[str, Any]] = []
    i = 0
    while i < len(text):
        char = text[i]
        if char.isspace():
            i += 1
            continue
        start = i
        if char == "_":
            while i < len(text) and text[i] == "_":
                i += 1
            kind = "punctuation"
        elif _is_word_base(char):
            i += 1
            while i < len(text):
                current = text[i]
                category = unicodedata.category(current)
                if _is_word_base(current) or category.startswith("M"):
                    i += 1
                    continue
                if current in {"'", "’", "-"} and i + 1 < len(text) and _is_word_base(text[i + 1]):
                    i += 2
                    while i < len(text) and unicodedata.category(text[i]).startswith("M"):
                        i += 1
                    continue
                break
            kind = "word"
        else:
            i += 1
            kind = "punctuation"
        tokens.append({"text": text[start:i], "start": start, "end": i, "kind": kind})
    return tokens


_QUOTED_EXAMPLE_RE = re.compile(r'"[^"]*"')


def strip_gloss_examples(gloss: str) -> str:
    """Remove quoted WordNet usage examples before lexical-overlap scoring."""
    return _QUOTED_EXAMPLE_RE.sub(" ", gloss or "")


class Lexicon:
    def __init__(self, database: str | Path):
        self.path = str(database)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "Lexicon":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def metadata(self) -> dict[str, str]:
        return {row["key"]: row["value"] for row in self.connection.execute(
            "SELECT key, value FROM metadata ORDER BY key"
        )}

    def _has_lemma(self, lemma: str, pos: str) -> bool:
        return self.connection.execute(
            "SELECT 1 FROM lexemes WHERE lemma=? AND pos=? LIMIT 1", (lemma, pos)
        ).fetchone() is not None

    def lemmatize(self, surface: str, pos: str | None = None) -> list[dict[str, str]]:
        key = normalize_lemma(surface)
        allowed = [pos] if pos else ["n", "v", "a", "r"]
        if any(p not in POS_NAMES for p in allowed):
            raise ValueError("pos must be one of n, v, a, r or None")
        found: list[dict[str, str]] = []
        for category in allowed:
            if self._has_lemma(key, category):
                found.append({"surface": surface, "lemma": key, "pos": category, "method": "exact"})
                continue
            exception_rows = self.connection.execute(
                "SELECT lemma FROM exceptions WHERE pos=? AND inflected=? ORDER BY ordinal",
                (category, key),
            ).fetchall()
            seen: set[str] = set()
            for row in exception_rows:
                lemma = row["lemma"]
                if lemma not in seen and self._has_lemma(lemma, category):
                    found.append({"surface": surface, "lemma": lemma, "pos": category, "method": "exception"})
                    seen.add(lemma)
            if found and any(row["pos"] == category for row in found):
                continue
            for candidate in _detach_candidates(key, category):
                if candidate not in seen and self._has_lemma(candidate, category):
                    found.append({"surface": surface, "lemma": candidate, "pos": category, "method": "rule"})
                    seen.add(candidate)
        return found

    def lookup(self, surface: str, pos: str | None = None) -> dict[str, Any]:
        normalized = normalize_lemma(surface)
        lemmas = self.lemmatize(surface, pos=pos)
        senses: list[dict[str, Any]] = []
        for item in lemmas:
            rows = self.connection.execute(
                """SELECT l.lemma, l.pos, l.sense_order, l.synset_id,
                          s.ss_type, s.gloss, s.lex_filenum
                   FROM lexemes l JOIN synsets s ON s.synset_id=l.synset_id
                   WHERE l.lemma=? AND l.pos=? ORDER BY l.sense_order, l.synset_id""",
                (item["lemma"], item["pos"]),
            ).fetchall()
            for row in rows:
                sid = row["synset_id"]
                members = [r["lemma"].replace("_", " ") for r in self.connection.execute(
                    "SELECT lemma FROM members WHERE synset_id=? ORDER BY lemma", (sid,)
                )]
                relations = []
                for rel in self.connection.execute(
                    """SELECT symbol, target_synset_id, target_pos, source_target
                       FROM relations WHERE source_synset_id=?
                       ORDER BY symbol, target_synset_id, source_target""", (sid,)
                ):
                    relations.append({
                        "type": RELATION_NAMES.get(rel["symbol"], "unknown"),
                        "symbol": rel["symbol"],
                        "target_synset_id": rel["target_synset_id"],
                        "target_pos": rel["target_pos"],
                        "source_target": rel["source_target"],
                    })
                senses.append({
                    "lemma": item["lemma"], "pos": row["pos"], "pos_name": POS_NAMES[row["pos"]],
                    "sense_order": row["sense_order"],
                    "sense_id": item["pos"] + ":" + item["lemma"] + ":" + str(row["sense_order"]) + ":" + sid,
                    "synset_id": sid,
                    "definition_gloss": row["gloss"], "members_same_sense": members,
                    "relations": relations, "morphology_method": item["method"],
                })
        return {
            "input": surface, "normalized_lookup_key": normalized,
            "possible_lemmas": lemmas,
            "possible_parts_of_speech": sorted({x["pos"] for x in lemmas}),
            "senses": senses,
            "ambiguity_status": "multiple_senses_returned" if len(senses) > 1 else
                                "single_sense_returned" if senses else "not_in_lexicon",
            "interpretation_limit": "All lexical senses are returned; no context-based sense selection or grammatical POS tagging is performed.",
        }


def _detach_candidates(form: str, pos: str) -> Iterable[str]:
    rules = {
        "n": (("s", ""), ("ses", "s"), ("xes", "x"), ("zes", "z"),
              ("ches", "ch"), ("shes", "sh"), ("men", "man"), ("ies", "y")),
        "v": (("s", ""), ("ies", "y"), ("es", "e"), ("es", ""),
              ("ed", "e"), ("ed", ""), ("ing", "e"), ("ing", "")),
        "a": (("er", ""), ("est", ""), ("er", "e"), ("est", "e")),
        "r": (),
    }
    for suffix, replacement in rules[pos]:
        if form.endswith(suffix) and len(form) > len(suffix):
            yield form[:-len(suffix)] + replacement
