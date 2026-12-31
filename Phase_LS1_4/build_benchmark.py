"""Build a deterministic, source-traceable OEWN example WSD benchmark.

Labels are assigned mechanically: an example quoted in a synset gloss is
associated with that synset; a single-token member lemma occurring in that
example is the target. This is weak/source-derived supervision, not human
annotation or independent semantic adjudication.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Phase_LS1"))

from lexicon import Lexicon, normalize_lemma, tokenize
from build_lexicon import SOURCE_SHA256, SOURCE_RELEASE

FORMAT = "KC-OEWN-MACHINE-WSD-BENCHMARK"
VERSION = "1.1.0"
EXAMPLE_RE = re.compile(r'"([^"]{8,})"')
MIN_EXAMPLE_CHARS = 8
MAX_EXAMPLE_CHARS = 1000
MAX_PER_POS_AMBIGUITY = 100


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _example_id(synset_id: str, example: str, lemma: str, start: int) -> str:
    payload = json.dumps(
        [synset_id, example, lemma, start], ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _target_matches(surface: str, lemma: str, pos: str, lexicon: Any) -> bool:
    try:
        candidates = lexicon.lemmatize(surface, pos=pos)
    except (AttributeError, KeyError, TypeError, ValueError):
        return normalize_lemma(surface) == normalize_lemma(lemma)
    return any(normalize_lemma(item["lemma"]) == normalize_lemma(lemma)
               for item in candidates)


def build_dataset(database_path: str | Path, output_path: str | Path,
                  expected_source_sha256: str = SOURCE_SHA256,
                  require_official_source: bool = True) -> dict:
    database_path, output_path = Path(database_path), Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with Lexicon(database_path) as lexicon:
        metadata = lexicon.metadata()
        source_sha = metadata.get("source_sha256", "")
        if require_official_source and source_sha != expected_source_sha256:
            raise ValueError(
                "Benchmark source is not the pinned OEWN archive: "
                f"expected {expected_source_sha256}, got {source_sha!r}"
            )
        if require_official_source and metadata.get("resource") != SOURCE_RELEASE:
            raise ValueError("Lexicon metadata does not identify the pinned OEWN release")

        conn = sqlite3.connect(str(database_path))
        conn.row_factory = sqlite3.Row
        try:
            synsets = conn.execute(
                "SELECT synset_id, pos, gloss FROM synsets ORDER BY synset_id"
            ).fetchall()
            rows: dict[str, dict] = {}
            lemma_sense_cache: dict[tuple[str, str], list] = {}
            for synset in synsets:
                gloss = synset["gloss"] or ""
                examples = []
                for match in EXAMPLE_RE.finditer(gloss):
                    example = re.sub(r"\s+", " ", match.group(1)).strip()
                    if not (MIN_EXAMPLE_CHARS <= len(example) <= MAX_EXAMPLE_CHARS):
                        continue
                    if not any(t["kind"] == "word" for t in tokenize(example)):
                        continue
                    examples.append(example)
                if not examples:
                    continue

                members = conn.execute(
                    "SELECT lemma FROM members WHERE synset_id=? ORDER BY lemma",
                    (synset["synset_id"],)
                ).fetchall()
                single_word_members = {
                    normalize_lemma(row["lemma"]) for row in members
                    if row["lemma"] and "_" not in row["lemma"]
                    and " " not in row["lemma"]
                }
                for example_index, example in enumerate(examples):
                    tokens = [t for t in tokenize(example) if t["kind"] == "word"]
                    for token in tokens:
                        surface = token["text"]
                        # Lemmatize once per token, then intersect with this synset's
                        # members; avoid repeating the same lookup for every member.
                        token_lemmas = {
                            normalize_lemma(item["lemma"])
                            for item in lexicon.lemmatize(surface, pos=synset["pos"])
                        }
                        matched_members = sorted(token_lemmas & single_word_members)
                        if not matched_members:
                            continue
                        candidate_senses = []
                        for candidate_lemma in sorted(token_lemmas):
                            cache_key = (candidate_lemma, synset["pos"])
                            if cache_key not in lemma_sense_cache:
                                lemma_sense_cache[cache_key] = conn.execute(
                                    "SELECT lemma, sense_order, synset_id FROM lexemes "
                                    "WHERE lemma=? AND pos=? ORDER BY sense_order, synset_id",
                                    cache_key
                                ).fetchall()
                            candidate_senses.extend(lemma_sense_cache[cache_key])
                        if not candidate_senses:
                            continue
                        for lemma in matched_members:
                            gold_rows = [
                                sense_row for sense_row in candidate_senses
                                if sense_row["lemma"] == lemma
                                and sense_row["synset_id"] == synset["synset_id"]
                            ]
                            if not gold_rows:
                                continue
                            gold_sense_id = (
                                str(synset["pos"]) + ":" + lemma + ":"
                                + str(gold_rows[0]["sense_order"]) + ":" + str(synset["synset_id"])
                            )
                            identifier = _example_id(
                                synset["synset_id"], example, lemma, token["start"]
                            )
                            rows[identifier] = {
                                "id": identifier,
                                "text": example,
                                "target_surface": surface,
                                "target_lemma": lemma,
                                "target_char_start": token["start"],
                                "target_char_end": token["end"],
                                "pos": synset["pos"],
                                "gold_synset_id": synset["synset_id"],
                                "gold_sense_id": gold_sense_id,
                                "candidate_sense_count": len(candidate_senses),
                                "source_example_index": example_index,
                                "label_origin": "OEWN synset-attached gloss example",
                                "label_assignment": (
                                    "The example is quoted in the source synset gloss; "
                                    "the target is a member lemma occurring at this span; "
                                    "the gold label is the parent synset ID."
                                ),
                            }

        finally:
            conn.close()

    eligible_instances = [rows[key] for key in sorted(rows)]
    if not eligible_instances:
        raise RuntimeError(
            "No eligible machine-labelled examples were extracted. "
            "Check the pinned resource's gloss-example encoding and lexicon import."
        )

    # Bound runtime while preserving a deterministic, balanced sample across
    # lexical POS and target ambiguity. SHA-derived IDs provide stable ordering.
    strata: dict[tuple[str, str], list[dict]] = {}
    for item in eligible_instances:
        ambiguity = "polysemous" if item["candidate_sense_count"] > 1 else "single_sense"
        strata.setdefault((item["pos"], ambiguity), []).append(item)
    instances = []
    for stratum in sorted(strata):
        instances.extend(sorted(strata[stratum], key=lambda x: x["id"])[:MAX_PER_POS_AMBIGUITY])
    instances.sort(key=lambda x: x["id"])

    with output_path.open("w", encoding="utf-8", newline="\n") as stream:
        for item in instances:
            stream.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")

    digest = _sha256(output_path)
    pos_counts = Counter(item["pos"] for item in instances)
    manifest = {
        "format": FORMAT,
        "version": VERSION,
        "status": "frozen_deterministic_build",
        "dataset_file": output_path.name,
        "dataset_sha256": digest,
        "instance_count": len(instances),
        "eligible_instance_count_before_sampling": len(eligible_instances),
        "unique_synsets": len({x["gold_synset_id"] for x in instances}),
        "unique_target_lemmas": len({x["target_lemma"] for x in instances}),
        "pos_counts": dict(sorted(pos_counts.items())),
        "ambiguity_counts": dict(sorted(Counter(
            "polysemous" if x["candidate_sense_count"] > 1 else "single_sense"
            for x in instances
        ).items())),
        "source": {
            "name": SOURCE_RELEASE,
            "archive_sha256": source_sha,
            "license": "CC BY 4.0; underlying Princeton WordNet license also applies",
            "attribution": "Princeton WordNet; Open English WordNet Team",
        },
        "labeling": {
            "type": "machine-assigned, source-derived weak labels",
            "method": "synset-attached example + occurring single-word synset member + parent synset ID",
            "human_annotation_by_this_project": False,
            "human_adjudication_by_this_project": False,
            "upstream_resource_is_editorially_curated": True,
            "upstream_example_to_synset_links": "inherited from OEWN; not generated or independently checked by this project",
            "independent_semantic_validation": False,
        },
        "selection": {
            "example_extraction": "double-quoted spans in the WNDB synset gloss",
            "target_filter": "single-token synset member lemma whose surface/morphology resolves to the parent synset",
            "deduplication": "SHA-256 of synset ID, example, lemma and target character start",
            "ordering": "ascending instance SHA-256",
            "sampling": "up to 100 instances per POS x ambiguity stratum, selected by ascending instance SHA-256",
            "maximum_per_pos_ambiguity_stratum": MAX_PER_POS_AMBIGUITY,
            "evaluation_sense_signature_policy": "remove all double-quoted example spans from candidate glosses; retain definition text and same-synset members to prevent direct target-example leakage",
            "split": "single frozen evaluation set; no tuning split and no training",
        },
        "limitations": [
            "Examples and labels originate from the same lexical resource; this is not an independent corpus.",
            "The example-to-synset link is inherited from the resource and is not independently checked.",
            "Some examples may be artificial, short, dated, or unrepresentative of natural usage.",
            "The target lemma is selected from the parent synset; the method may underrepresent inflected or multiword expressions.",
            "The benchmark is suitable for a controlled intrinsic comparison, not a claim of broad real-world WSD accuracy.",
        ],
    }
    manifest_path = output_path.with_name("manifest.json")
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the frozen OEWN machine-labelled WSD benchmark.")
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    manifest = build_dataset(args.database, args.output_dir / "benchmark.jsonl")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
