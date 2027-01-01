"""Qualify LS-1.10 sources independently; freeze only a multi-source primary subset."""
from __future__ import annotations
import argparse
from contextlib import ExitStack
import hashlib
import json
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

MIN_TEST_PER_LABEL = 30
MIN_TEST_LEMMAS = 10
SPLITS = ("train", "validation", "test")
FAMILIES = {
    "DANTE": "dante-foras-na-gaeilge",
    "Simple-Wiktionary-Wiktextract": "simple-english-wiktionary",
    "Wikidata-Lexemes": "wikidata-lexicographical-data",
}

def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def rows_from(path):
    with Path(path).open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: row must be an object")
            yield row

def validate_and_spool(candidate, registry, manifest, spool_dir):
    required = ("id", "source", "source_family", "license", "split", "lemma",
                "sentence1", "sentence2", "label", "label_method", "sense_ids",
                "sense_evidence_ids", "source_record_ids")
    sources = set(manifest.get("source_report", {}))
    if not sources:
        raise ValueError("candidate manifest has no source_report")
    ids, lemma_splits = set(), {}
    counts = defaultdict(lambda: {s: Counter() for s in SPLITS})
    split_lemmas = defaultdict(lambda: {s: set() for s in SPLITS})
    all_lemmas = defaultdict(set)
    with ExitStack() as stack:
        streams = {}
        for n, row in enumerate(rows_from(candidate), 1):
            missing = [k for k in required if k not in row or row[k] in (None, "")]
            if missing:
                raise ValueError(f"candidate row {n} missing fields: {', '.join(missing)}")
            rid, source = str(row["id"]), row["source"]
            if rid in ids:
                raise ValueError(f"duplicate candidate id: {rid}")
            ids.add(rid)
            if source not in sources:
                raise ValueError(f"unregistered candidate source: {source}")
            meta = registry.get("sources", {}).get(source, {})
            if not meta.get("license") or row["license"] != meta["license"]:
                raise ValueError(f"row license disagrees with registry: {source}")
            if row["source_family"] != FAMILIES.get(source):
                raise ValueError(f"invalid source family: {source}")
            if row["split"] not in SPLITS:
                raise ValueError(f"invalid split for {rid}")
            if not isinstance(row["label"], bool):
                raise ValueError(f"non-boolean label for {rid}")
            senses = row["sense_ids"]
            if not isinstance(senses, list) or len(senses) != 2 or not all(senses):
                raise ValueError(f"two explicit sense IDs required for {rid}")
            if row["label"] != (senses[0] == senses[1]):
                raise ValueError(f"label disagrees with sense IDs for {rid}")
            expected = "same_sense_id" if row["label"] else "different_sense_ids"
            if row["label_method"] != expected:
                raise ValueError(f"label method disagrees with label for {rid}")
            if len(row["sense_evidence_ids"]) != 2 or len(row["source_record_ids"]) != 2:
                raise ValueError(f"two evidence and source record IDs required for {rid}")
            s1, s2 = str(row["sentence1"]).strip(), str(row["sentence2"]).strip()
            if not s1 or not s2 or s1.casefold() == s2.casefold():
                raise ValueError(f"empty or identical sentences for {rid}")
            lemma = str(row["lemma"])
            old = lemma_splits.setdefault(lemma, row["split"])
            if old != row["split"]:
                raise ValueError(f"lemma leakage across splits: {lemma}")
            counts[source][row["split"]][row["label"]] += 1
            split_lemmas[source][row["split"]].add(lemma)
            all_lemmas[source].add(lemma)
            if source not in streams:
                name = source.lower().replace(" ", "_").replace("/", "_")
                streams[source] = stack.enter_context((Path(spool_dir) / f"{name}.jsonl").open("wb"))
            encoded = (json.dumps(row, ensure_ascii=False, sort_keys=True,
                                  separators=(",", ":")) + "\n").encode()
            streams[source].write(encoded)

    report = {}
    for source in sorted(sources):
        splits, reasons = {}, []
        for split in SPLITS:
            c = counts[source][split]
            splits[split] = {"pairs": c[True] + c[False], "positive": c[True],
                             "negative": c[False], "lemmas": len(split_lemmas[source][split])}
            if not c[True] or not c[False]:
                reasons.append(f"{source}: {split} lacks positive or negative pairs")
        test = splits["test"]
        if test["positive"] < MIN_TEST_PER_LABEL:
            reasons.append(f"{source}: fewer than {MIN_TEST_PER_LABEL} positive test pairs")
        if test["negative"] < MIN_TEST_PER_LABEL:
            reasons.append(f"{source}: fewer than {MIN_TEST_PER_LABEL} negative test pairs")
        if test["lemmas"] < MIN_TEST_LEMMAS:
            reasons.append(f"{source}: fewer than {MIN_TEST_LEMMAS} test lemmas")
        report[source] = {
            "license": registry["sources"][source]["license"],
            "publisher": registry["sources"][source].get("publisher", "unspecified"),
            "pairs": sum(x["pairs"] for x in splits.values()),
            "lemmas": len(all_lemmas[source]),
            "splits": splits, "qualified": not reasons, "reasons": reasons,
        }
    return report

def copy_source_spools(spool_dir, sources, target):
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    digest, count = hashlib.sha256(), 0
    with target.open("wb") as out:
        for source in sorted(sources):
            name = source.lower().replace(" ", "_").replace("/", "_")
            path = Path(spool_dir) / f"{name}.jsonl"
            if not path.exists():
                continue
            with path.open("rb") as src:
                for block in iter(lambda: src.read(1024 * 1024), b""):
                    out.write(block)
                    digest.update(block)
                    count += block.count(b"\n")
    return {"path": str(target), "rows": count, "sha256": digest.hexdigest()}

def qualify(candidate, manifest_path, registry_path, primary, supplementary_dir, report_path):
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    registry = json.loads(Path(registry_path).read_text(encoding="utf-8"))
    if manifest.get("format") != "KC-LS110-THREE-SOURCE-CANDIDATE":
        raise ValueError("unexpected LS-1.10 manifest format")
    if manifest.get("status") != "candidate_not_frozen":
        raise ValueError("LS-1.10 candidate must remain candidate_not_frozen")
    candidate_sha = file_hash(candidate)
    if candidate_sha != manifest.get("benchmark_sha256"):
        raise ValueError("candidate benchmark hash mismatch")
    if set(manifest.get("source_report", {})) != set(registry.get("sources", {})):
        raise ValueError("candidate source report and registry differ")
    if file_hash(registry_path) != manifest.get("source_registry_sha256"):
        raise ValueError("source registry hash mismatch")
    if not manifest.get("source_provenance", {}).get("normalized_sha256"):
        raise ValueError("normalized source provenance hash missing")

    with tempfile.TemporaryDirectory(prefix="kc_ls111_") as spool:
        report = validate_and_spool(candidate, registry, manifest, spool)
        qualified = sorted(s for s, v in report.items() if v["qualified"])
        excluded = sorted(s for s, v in report.items() if not v["qualified"])
        if len(qualified) < 2:
            raise ValueError("fewer than two independent sources qualify; refusing to freeze")
        primary_info = copy_source_spools(spool, qualified, primary)
        supplementary = {}
        for source in excluded:
            name = source.lower().replace(" ", "_").replace("/", "_")
            supplementary[source] = copy_source_spools(
                spool, [source], Path(supplementary_dir) / f"{name}.jsonl")

    result = {
        "format": "KC-LS111-SOURCE-QUALIFIED-BENCHMARK",
        "status": "frozen",
        "qualified": True,
        "primary_benchmark": {
            **primary_info,
            "sources": qualified,
            "source_specific_licenses": {s: registry["sources"][s]["license"] for s in qualified},
        },
        "supplementary_candidates": {
            "policy": "Underqualified sources remain separate and are excluded from primary evaluation.",
            "sources": supplementary,
        },
        "qualification_policy": {
            "minimum_test_pairs_per_label_per_source": MIN_TEST_PER_LABEL,
            "minimum_test_lemmas_per_source": MIN_TEST_LEMMAS,
            "required_splits": list(SPLITS),
            "each_split_requires_both_labels": True,
            "minimum_qualified_sources": 2,
            "selection": "Include every source independently meeting all gates; do not pool underqualified sources.",
        },
        "source_report": report,
        "input_provenance": {
            "candidate_sha256": candidate_sha,
            "candidate_manifest_sha256": file_hash(manifest_path),
            "source_registry_sha256": file_hash(registry_path),
            "normalized_input_sha256": manifest["normalized_input_sha256"],
            "source_provenance": manifest["source_provenance"],
            "duplicate_and_template_audit": manifest["duplicate_and_template_audit"],
            "split_policy": manifest["split_policy"],
            "label_policy": manifest["label_policy"],
        },
        "limitations": [
            "Only sources independently meeting the predeclared yield gates enter the primary benchmark.",
            "Underqualified sources are supplementary and must not be pooled into primary scores.",
            "Distinct source publishers do not prove independent underlying evidence.",
            "This measures source-inventory same/different-sense discrimination, not broad semantic understanding.",
            "The bounded LS-1.10 near-duplicate audit is not proof of zero paraphrase or leakage.",
            "Preserve source-specific licenses and attribution; no blanket aggregate license is asserted.",
        ],
    }
    result["freeze_digest"] = hashlib.sha256(
        json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    out = Path(report_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "manifest", "registry", "primary", "supplementary-dir", "report"):
        p.add_argument("--" + name, required=True)
    a = p.parse_args()
    r = qualify(a.candidate, a.manifest, a.registry, a.primary, a.supplementary_dir, a.report)
    print(json.dumps({
        "status": r["status"], "primary_rows": r["primary_benchmark"]["rows"],
        "qualified_sources": r["primary_benchmark"]["sources"],
        "supplementary_sources": sorted(r["supplementary_candidates"]["sources"]),
        "source_report": r["source_report"],
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
