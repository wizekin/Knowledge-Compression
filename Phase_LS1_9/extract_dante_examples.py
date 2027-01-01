"""Extract DANTE examples linked by explicit XML containment, without guessing.

DANTE exposes no sense-ID attributes in the inspected snapshot. Project-local IDs
are generated from the source hash and structural ordinals; they are not upstream IDs.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SOURCE_NAME = "DANTE"
SOURCE_FAMILY = "DANTE / Foras na Gaeilge"
LICENSE = "CC-BY-4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
SOURCE_URL = "https://github.com/lexicalcomputing/dante"


def local_name(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def clean(value):
    return re.sub(r"\s+", " ", value or "").strip()


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def structural_id(prefix, source_hash, locator):
    return prefix + hashlib.sha256(f"{source_hash}\n{locator}".encode("utf-8")).hexdigest()


def direct_children(parent, name):
    return [child for child in list(parent) if local_name(child.tag) == name]


def element_text(element):
    return "".join(element.itertext()).strip()


def example_text_and_spans(element):
    """Return mixed-content text and offsets of explicit <b> spans."""
    parts, spans = [], []

    def length():
        return sum(map(len, parts))

    def visit(node):
        if node.text:
            parts.append(node.text)
        for child in list(node):
            start = length()
            visit(child)
            end = length()
            if local_name(child.tag) == "b" and end > start:
                spans.append((start, end))
            if child.tail:
                parts.append(child.tail)

    visit(element)
    raw = "".join(parts)
    left, right = len(raw) - len(raw.lstrip()), len(raw.rstrip())
    text = raw[left:right]
    marked = []
    for start, end in spans:
        start, end = start - left, end - left
        if 0 <= start < end <= len(text):
            marked.append({"start": start, "end": end, "text": text[start:end]})
    return text, marked


def iter_sense_examples(sense):
    """Yield EX nodes only below an ExCnt within this FwkSenCnt."""
    def walk(node, path, under_excnt):
        for child in list(node):
            name = local_name(child.tag)
            child_path = path + [name]
            nested = under_excnt or name == "ExCnt"
            if name == "EX" and nested:
                yield child, "/".join(child_path)
            else:
                yield from walk(child, child_path, nested)
    yield from walk(sense, [], False)


def extract_dante(input_path, output_path, provenance_path=None, source_commit="unknown"):
    source_path, output_path = Path(input_path), Path(output_path)
    provenance_path = Path(provenance_path) if provenance_path else Path(str(output_path) + ".provenance.json")
    source_hash = file_sha256(source_path)
    stats, rejected, path_counts = Counter(), Counter(), Counter()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    provenance_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="\n") as out:
        entry_ordinal, stack = 0, []
        try:
            for event, element in ET.iterparse(source_path, events=("start", "end")):
                name = local_name(element.tag)
                if event == "start":
                    stack.append(element)
                    continue
                if name == "Entry":
                    entry_ordinal += 1
                    stats["entries_seen"] += 1
                    dentry_nodes = direct_children(element, "DEnt")
                    stats["dictionary_entries_seen"] += len(dentry_nodes)
                    for dentry_ordinal, dentry in enumerate(dentry_nodes, 1):
                        headwords = [
                            clean(hwd.text)
                            for group in direct_children(dentry, "HwdGp")
                            for hwd in direct_children(group, "HWD")
                            if clean(hwd.text)
                        ]
                        senses = direct_children(dentry, "FwkSenCnt")
                        stats["senses_seen"] += len(senses)
                        for sense_ordinal, sense in enumerate(senses, 1):
                            examples = list(iter_sense_examples(sense))
                            stats["examples_seen"] += len(examples)
                            if not examples:
                                continue
                            pos_nodes = direct_children(sense, "POS")
                            meaning_nodes = direct_children(sense, "MEANING")
                            pos_values = [clean(n.attrib.get("code") or n.text) for n in pos_nodes]
                            meanings = [element_text(n) for n in meaning_nodes]
                            reasons = []
                            if len(headwords) != 1:
                                reasons.append("headword_count_not_one")
                            if len(pos_values) != 1 or not pos_values[0]:
                                reasons.append("pos_count_not_one_or_empty")
                            if len(meanings) != 1 or not meanings[0]:
                                reasons.append("meaning_count_not_one_or_empty")
                            if reasons:
                                stats["senses_rejected"] += 1
                                stats["examples_rejected"] += len(examples)
                                for reason in reasons:
                                    rejected[reason] += len(examples)
                                continue

                            lemma, pos, meaning = headwords[0], pos_values[0].casefold(), clean(meanings[0])
                            grammar_codes = sorted({
                                clean(n.attrib.get("code") or n.text).casefold()
                                for n in direct_children(sense, "GRAM")
                                if clean(n.attrib.get("code") or n.text)
                            })
                            sense_locator = (
                                f"Entry[{entry_ordinal}]/DEnt[{dentry_ordinal}]/"
                                f"FwkSenCnt[{sense_ordinal}]"
                            )
                            sense_id = structural_id("dante-struct-sense:", source_hash, sense_locator)
                            for example_ordinal, (example_node, example_path) in enumerate(examples, 1):
                                raw_example, marked_spans = example_text_and_spans(example_node)
                                normalized = clean(raw_example)
                                if not normalized:
                                    rejected["empty_example_text"] += 1
                                    stats["examples_rejected"] += 1
                                    continue
                                locator = f"{sense_locator}/example[{example_ordinal}]/{example_path}"
                                example_id = structural_id("dante-struct-example:", source_hash, locator)
                                row = {
                                    "format": "KC-LS19-DANTE-SENSE-EXAMPLE",
                                    "source": SOURCE_NAME,
                                    "source_family": SOURCE_FAMILY,
                                    "license": LICENSE,
                                    "source_url": SOURCE_URL,
                                    "source_commit": source_commit,
                                    "source_sha256": source_hash,
                                    "source_sense_id": None,
                                    "sense_id": sense_id,
                                    "sense_id_kind": "project-generated-structural-id-not-upstream-id",
                                    "source_record_id": example_id,
                                    "entry_ordinal": entry_ordinal,
                                    "dentry_ordinal": dentry_ordinal,
                                    "sense_ordinal": sense_ordinal,
                                    "example_ordinal": example_ordinal,
                                    "source_locator": locator,
                                    "mapping_basis": "EX is nested under ExCnt within this FwkSenCnt sense node",
                                    "lemma": lemma.casefold(),
                                    "lemma_source_form": lemma,
                                    "pos": pos,
                                    "meaning": meaning,
                                    "grammar_codes": grammar_codes,
                                    "example_path": example_path,
                                    "example": raw_example,
                                    "example_normalized": normalized,
                                    "marked_spans": marked_spans,
                                }
                                out.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
                                stats["examples_extracted"] += 1
                                path_counts[example_path] += 1
                    if len(stack) > 1:
                        stack[-2].remove(element)
                stack.pop()
        except ET.ParseError as exc:
            raise ValueError(f"Invalid or truncated DANTE XML: {exc}") from exc

    if stats["entries_seen"] == 0:
        raise ValueError("DANTE XML contains no Entry elements")
    output_hash = file_sha256(output_path)
    provenance = {
        "format": "KC-LS19-DANTE-EXTRACTION-PROVENANCE",
        "status": "extracted_with_structural_sense_links",
        "source": {
            "name": SOURCE_NAME, "source_family": SOURCE_FAMILY, "url": SOURCE_URL,
            "commit": source_commit, "filename": source_path.name,
            "bytes": source_path.stat().st_size, "sha256": source_hash,
            "license": LICENSE, "license_url": LICENSE_URL,
            "attribution": "DANTE, Foras na Gaeilge; preserve the source CITATION.cff.",
        },
        "schema_mapping": {
            "entry": "dps-data/Entry",
            "dictionary_entry": "Entry/DEnt",
            "headword": "DEnt/HwdGp/HWD",
            "sense_container": "DEnt/FwkSenCnt",
            "part_of_speech": "FwkSenCnt/POS @code",
            "meaning": "FwkSenCnt/MEANING",
            "examples": "EX descendants below ExCnt within the same FwkSenCnt",
            "identifier_limitation": "No explicit sense/example ID attributes were observed; IDs are generated from source SHA-256 and structural ordinals, not upstream DANTE IDs.",
            "example_policy": "Emit only senses with exactly one non-empty HWD, POS code, and MEANING. Reject ambiguous/incomplete senses. Retain all EX descendants under ExCnt with their XML path.",
            "marked_span_policy": "Retain explicit <b> spans as offsets without assuming their semantic meaning.",
        },
        "counts": dict(sorted(stats.items())),
        "rejected_examples_by_reason": dict(sorted(rejected.items())),
        "examples_by_xml_path": dict(sorted(path_counts.items())),
        "output": {
            "filename": output_path.name, "records": stats["examples_extracted"],
            "bytes": output_path.stat().st_size, "sha256": output_hash,
        },
    }
    provenance_path.write_text(json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return provenance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--provenance", default=None)
    parser.add_argument("--source-commit", default="unknown")
    args = parser.parse_args()
    result = extract_dante(args.input, args.output, args.provenance, args.source_commit)
    print(json.dumps({
        "status": result["status"], "source_sha256": result["source"]["sha256"],
        "output_sha256": result["output"]["sha256"], "counts": result["counts"],
        "output": args.output, "provenance": args.provenance or args.output + ".provenance.json",
    }, indent=2))


if __name__ == "__main__":
    main()
