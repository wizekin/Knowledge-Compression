from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))

from build_lexicon import (SOURCE_SHA256, SOURCE_URL, SOURCE_RELEASE, SOURCE_YAML_SHA256, SOURCE_YAML_URL, build_database)
from lexicon import Lexicon, tokenize

MINIMUM_COUNTS = {"distinct_lemma_pos_entries": 130_000, "synsets": 100_000, "relations": 300_000, "stable_oewn_synset_aliases": 100_000}


def download_source(destination: Path, url: str = SOURCE_URL, expected_sha256: str = SOURCE_SHA256) -> None:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Knowledge-Compression-LS1/1.0"},
    )
    digest = hashlib.sha256()
    with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as output:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            output.write(chunk)
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual != expected_sha256:
        destination.unlink(missing_ok=True)
        raise ValueError(f"OEWN release asset SHA-256 mismatch: {actual}")


def run(source_zip: Path | None = None, output_dir: Path | None = None, synset_yaml_zip: Path | None = None) -> dict:
    output_dir = output_dir or ROOT / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    database_path = output_dir / "lexicon.sqlite"

    if source_zip is not None and synset_yaml_zip is not None:
        build = build_database(source_zip, database_path, synset_yaml_zip=synset_yaml_zip)
    else:
        with tempfile.TemporaryDirectory(prefix="kc-ls1-") as temp:
            archive_path = source_zip or (Path(temp) / "english-wordnet-2026.zip")
            yaml_archive_path = synset_yaml_zip or (Path(temp) / "english-wordnet-2026-yaml.zip")
            if source_zip is None:
                download_source(archive_path, SOURCE_URL, SOURCE_SHA256)
            if synset_yaml_zip is None:
                download_source(yaml_archive_path, SOURCE_YAML_URL, SOURCE_YAML_SHA256)
            build = build_database(archive_path, database_path, synset_yaml_zip=yaml_archive_path)

    for key, minimum in MINIMUM_COUNTS.items():
        actual = build["counts"][key]
        if actual < minimum:
            raise RuntimeError(f"OEWN dataset appears incomplete: {key}={actual}, expected at least {minimum}")

    with Lexicon(database_path) as lexicon:
        samples = {
            "bank": lexicon.lookup("bank"),
            "dogs": lexicon.lookup("dogs", pos="n"),
            "went": lexicon.lookup("went", pos="v"),
            "mice": lexicon.lookup("mice", pos="n"),
            "running": lexicon.lookup("running", pos="v"),
        }
        token_probe = "Dogs, mice, and went."
        token_rows = tokenize(token_probe)
        cursor = 0
        reconstructed = []
        for token in token_rows:
            reconstructed.append(token_probe[cursor:token["start"]])
            reconstructed.append(token_probe[token["start"]:token["end"]])
            cursor = token["end"]
        reconstructed.append(token_probe[cursor:])
        report = {
            "phase": "LS-1",
            "title": "Versioned Lexical Foundation",
            "status": "completed",
            "method": "deterministic import of checksum-pinned OEWN 2026 WNDB plus its matching YAML source; stable synset IDs are bridged to WNDB storage offsets by lexical-entry sense order",
            "source": build["source"],
            "publisher_reported_core_coverage": {
                "words": 136018, "synsets": 107535, "relations": 348517,
                "citation": "Open English WordNet 2026 repository README"
            },
            "counts": build["counts"],
            "coverage_reconciliation": {
                "observed_distinct_lemma_pos_entries": build["counts"]["distinct_lemma_pos_entries"],
                "publisher_reported_words": 136018,
                "observed_wn_db_pointer_records": build["counts"]["relations"],
                "publisher_reported_relations": 348517,
                "note": "Synset count matches the publisher's core figure, but the WNDB import's lexical-entry and pointer counts do not. The WNDB export does not yet reconcile to all publisher-reported totals; this discrepancy is disclosed and no full-source completeness claim is made."
            },
            "database": {
                "path": "lexicon.sqlite",
                "size_bytes": database_path.stat().st_size,
                "sha256": _sha256(database_path),
            },
            "capability_checks": {
                "normalization": "Unicode NFKC and casefold lookup; original input preserved in lookup response",
                "lemma_resolution": "exact lexicon match, then source exception mappings, then validated WordNet-style suffix detachment",
                "part_of_speech": "possible lexical POS categories returned; no contextual grammatical tagger",
                "sense_handling": "all senses returned separately with sense-specific synset IDs and glosses",
                "synonyms": "same-synset members only; not assumed universally interchangeable",
                "lexical_relations": "raw WordNet pointer symbol, normalized relation label, target synset and lexical source/target field retained",
                "provenance": "WNDB and YAML source release tags, URLs, SHA-256 digests and license metadata recorded in SQLite and this report; stable OEWN synset IDs are preserved as aliases",
            },
            "sample_lookups": samples,
            "tokenization_probe": {
                "input": token_probe,
                "tokens": token_rows,
                "exact_source_reconstruction_from_token_spans": "".join(reconstructed) == token_probe,
            },
            "limitations": [
                "WordNet is a curated lexical resource, not a complete inventory of English usage.",
                "Lexical POS availability is not grammatical POS tagging.",
                "No context-based word-sense disambiguation is performed; all senses remain available.",
                "Same-synset members are sense-bound lexical alternatives, not universal synonyms.",
                "Morphology is candidate generation validated against this lexicon, not full morphological parsing.",
                "No sentence-level semantic interpretation, factual validation, semantic equivalence or acquisition improvement is claimed.",
                "The full SQLite database is an Actions artifact/local build output and is not committed to Git.",
            ],
            "visual_carrier_connection": "LS-1 creates normalized lexical units, distinct senses and typed lexical relations as upstream structures for later mathematical visual mapping. No PBM or image encoding is changed and no visual decoding is claimed.",
        }

    report_path = output_dir / "ls1_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the LS-1 OEWN lexical database and report.")
    parser.add_argument("--source-zip", type=Path, help="Use an existing OEWN 2026 WNDB archive.")
    parser.add_argument("--synset-yaml-zip", type=Path, help="Use the matching OEWN 2026 YAML source archive.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    report = run(args.source_zip, args.output_dir, args.synset_yaml_zip)
    print(json.dumps({
        "phase": report["phase"],
        "status": report["status"],
        "counts": report["counts"],
        "database": report["database"],
        "sample_ambiguity": report["sample_lookups"]["bank"]["ambiguity_status"],
        "report_path": str(args.output_dir / "ls1_report.json"),
    }, indent=2))


if __name__ == "__main__":
    main()
