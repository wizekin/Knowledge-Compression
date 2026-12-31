"""Lossless lexical, contextual and shallow compositional diagnostics.

All lexical candidates and senses are preserved. Contextual and role-aware
rankings are diagnostic heuristics; no sentence claims are generated.
"""
from __future__ import annotations

import hashlib
from typing import Any

from lexicon import tokenize
from contextual_wsd import analyze_contextual_senses
from compositional_context import analyze_compositional_context

FORMAT = "KC-PHASE3-LEXICAL-ANNOTATIONS"
VERSION = "1.0.0"


def _strip_line_ending(raw_line: str) -> str:
    """Remove exactly one CRLF, LF, or CR terminator; preserve all other bytes."""
    if raw_line.endswith("\r\n"):
        return raw_line[:-2]
    if raw_line.endswith("\n") or raw_line.endswith("\r"):
        return raw_line[:-1]
    return raw_line


def analyze_source(source_bytes: bytes, lexicon: Any) -> dict:
    if not isinstance(source_bytes, bytes):
        raise TypeError("source_bytes must be exact bytes")
    try:
        source_text = source_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("SOURCE_NOT_UTF8") from exc

    lines = []
    byte_offset = token_count = found_count = 0
    for line_number, raw_line in enumerate(source_text.splitlines(keepends=True), start=1):
        content = _strip_line_ending(raw_line)
        contextual = analyze_contextual_senses(content, lexicon)
        contextual_by_span = {
            (item["char_start"], item["char_end"]): item
            for item in contextual["results"]
        }
        compositional = analyze_compositional_context(content, lexicon)
        compositional_by_span = {
            (token["char_start"], token["char_end"]): token
            for sentence in compositional["sentences"]
            for token in sentence["tokens"]
        }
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
                "contextual_sense_analysis": contextual_by_span.get(
                    (token["start"], token["end"])
                ),
                "grammatical_context_analysis": compositional_by_span.get(
                    (token["start"], token["end"])
                ),
            })
            token_count += 1
            found_count += bool(lemmas)
        raw_line_bytes = len(raw_line.encode("utf-8"))
        lines.append({
            "line_number": line_number, "byte_start": byte_offset,
            "byte_end": byte_offset + raw_line_bytes,
            "raw_text": raw_line, "tokens": rows,
        })
        byte_offset += raw_line_bytes

    if byte_offset != len(source_bytes):
        raise AssertionError("Line accounting did not cover the exact source bytes")

    return {
        "format": FORMAT, "version": VERSION,
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_bytes": len(source_bytes),
        "lexicon_metadata": lexicon.metadata(),
        "scope": "token-level lexical candidates, all available senses, contextual overlap ranking and shallow role hypotheses",
        "counts": {"lines": len(lines), "word_tokens": token_count,
                   "tokens_with_lexical_candidates": found_count,
                   "tokens_without_lexical_candidates": token_count - found_count},
        "contextual_wsd_summary": _contextual_summary(lines),
        "compositional_context_summary": _compositional_summary(lines),
        "lines": lines,
        "contextual_wsd_method": "LS-1.2 Lesk-style gloss/member overlap; scores are not probabilities; ties/weak evidence abstain",
        "compositional_context_method": "LS-1.3 shallow POS-guided role hypotheses and role-weighted gloss/member overlap; heuristic only",
        "limitations": [
            "LS-1.2 contextual ranking is lexical-overlap only; LS-1.3 roles are shallow heuristics, not a dependency parse or compositional semantic model.",
            "No coreference, factual verification or verified semantic composition.",
            "Lexical matches and role hypotheses do not establish claim meaning.",
            "Annotations do not alter Phase 3 claims, residuals, source bytes or provenance.",
        ],
    }


def _contextual_summary(lines: list[dict]) -> dict:
    statuses = {}
    for line in lines:
        for token in line["tokens"]:
            analysis = token.get("contextual_sense_analysis") or {}
            status = analysis.get("status", "missing")
            statuses[status] = statuses.get(status, 0) + 1
    return {"token_decisions": sum(statuses.values()),
            "by_status": dict(sorted(statuses.items()))}


def _compositional_summary(lines: list[dict]) -> dict:
    statuses, role_counts = {}, {}
    for line in lines:
        for token in line["tokens"]:
            analysis = token.get("grammatical_context_analysis") or {}
            status = analysis.get("status", "missing")
            statuses[status] = statuses.get(status, 0) + 1
            for role in analysis.get("grammatical_roles", []):
                name = role["role"]
                role_counts[name] = role_counts.get(name, 0) + 1
    return {"token_decisions": sum(statuses.values()),
            "by_status": dict(sorted(statuses.items())),
            "role_hypotheses": dict(sorted(role_counts.items()))}
