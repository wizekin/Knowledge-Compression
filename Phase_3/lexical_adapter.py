"""Lossless lexical diagnostics for Phase 3 text.

This layer annotates tokens with every lexicon-supported lemma/POS/sense.
It deliberately does not choose a sense, parse a sentence, expand entity
aliases, or emit knowledge claims.
"""
from __future__ import annotations

import hashlib
from typing import Any

from lexicon import tokenize


FORMAT = "KC-PHASE3-LEXICAL-ANNOTATIONS"
VERSION = "1.0.0"


def analyze_source(source_bytes: bytes, lexicon: Any) -> dict:
    if not isinstance(source_bytes, bytes):
        raise TypeError("source_bytes must be exact bytes")
    try:
        source_text = source_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("SOURCE_NOT_UTF8") from exc

    lines = []
    byte_offset = 0
    token_count = 0
    found_count = 0
    for line_number, raw_line in enumerate(source_text.splitlines(keepends=True), start=1):
        content = raw_line[:-2] if raw_line.endswith("\r\n") else raw_line[:-1] if raw_line.endswith(("\n", "\r")) else raw_line
        rows = []
        for token in tokenize(content):
            if token["kind"] != "word":
                continue
            surface = token["text"]
            lookup = lexicon.lookup(surface)
            lemmas = [
                {"lemma": item["lemma"], "pos": item["pos"], "method": item["method"]}
                for item in lookup["possible_lemmas"]
            ]
            senses = [
                {"sense_id": sense["sense_id"], "synset_id": sense["synset_id"],
                 "lemma": sense["lemma"], "pos": sense["pos"],
                 "definition_gloss": sense["definition_gloss"]}
                for sense in lookup["senses"]
            ]
            prefix_bytes = len(content[:token["start"]].encode("utf-8"))
            token_bytes = len(surface.encode("utf-8"))
            rows.append({
                "surface": surface,
                "char_start": token["start"], "char_end": token["end"],
                "byte_start": byte_offset + prefix_bytes,
                "byte_end": byte_offset + prefix_bytes + token_bytes,
                "lexical_status": lookup["ambiguity_status"],
                "lemmas": lemmas, "senses": senses,
            })
            token_count += 1
            found_count += bool(lemmas)
        lines.append({
            "line_number": line_number, "byte_start": byte_offset,
            "byte_end": byte_offset + len(raw_line.encode("utf-8")),
            "raw_text": raw_line, "tokens": rows,
        })
        byte_offset += len(raw_line.encode("utf-8"))

    return {
        "format": FORMAT, "version": VERSION,
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_bytes": len(source_bytes),
        "lexicon_metadata": lexicon.metadata(),
        "scope": "token-level lexical candidates and all available senses; no contextual interpretation",
        "counts": {"lines": len(lines), "word_tokens": token_count,
                   "tokens_with_lexical_candidates": found_count,
                   "tokens_without_lexical_candidates": token_count - found_count},
        "lines": lines,
        "limitations": [
            "No grammatical POS tagging or contextual word-sense disambiguation.",
            "No sentence parsing, compositional semantics, coreference or factual verification.",
            "Lexical matches do not establish entity identity, synonymy in context, or claim meaning.",
            "Annotations do not alter Phase 3 claims, residuals, source bytes or provenance.",
        ],
    }
