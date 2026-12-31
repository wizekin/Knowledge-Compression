"""Normalize the official WiC v1.0 package without changing its official splits."""
from __future__ import annotations
import argparse
import json
import re
import zipfile
from pathlib import Path
from benchmark_core import canonicalize


def _target_span(sentence: str, token_index: int, target: str) -> tuple[int, int]:
    matches = list(re.finditer(r"\S+", sentence))
    if token_index < 0 or token_index >= len(matches):
        raise ValueError(f"WiC target token index {token_index} outside sentence")
    match = matches[token_index]
    token = match.group(0)
    # The WiC target field is a lemma; the indexed surface token may be inflected
    # (e.g. lemma "carry" at surface form "carries"). The official token index
    # is authoritative, so validate a lexical token rather than exact spelling.
    if not target.strip() or not any(char.isalpha() for char in token):
        raise ValueError(f"WiC target index {token_index} does not point to a lexical token")
    return match.start(), match.end()


def import_wic(archive_path: Path, output_path: Path) -> dict:
    rows = []
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        for split in ("train", "dev", "test"):
            data_matches = [n for n in names if n.endswith(f"{split}.data.txt")]
            gold_matches = [n for n in names if n.endswith(f"{split}.gold.txt")]
            if len(data_matches) != 1 or len(gold_matches) != 1:
                raise ValueError(f"Expected one {split} data and gold file in WiC archive")
            data_lines = archive.read(data_matches[0]).decode("utf-8").splitlines()
            gold_lines = archive.read(gold_matches[0]).decode("utf-8").splitlines()
            if len(data_lines) != len(gold_lines):
                raise ValueError(f"WiC {split}: data/gold line count mismatch")
            canonical_split = {"train": "train", "dev": "validation", "test": "test"}[split]
            for line_no, (data_line, gold) in enumerate(zip(data_lines, gold_lines)):
                fields = data_line.split("\t")
                if len(fields) != 5:
                    raise ValueError(f"WiC {split}:{line_no + 1}: expected 5 TSV fields")
                target, pos, indexes, sentence1, sentence2 = fields
                if pos not in ("N", "V"):
                    raise ValueError(f"WiC {split}:{line_no + 1}: unsupported POS {pos!r}")
                try:
                    i1, i2 = (int(value) for value in indexes.split("-"))
                except Exception as exc:
                    raise ValueError(f"WiC {split}:{line_no + 1}: invalid target indices") from exc
                s1, e1 = _target_span(sentence1, i1, target)
                s2, e2 = _target_span(sentence2, i2, target)
                if gold not in ("T", "F"):
                    raise ValueError(f"WiC {split}:{line_no + 1}: invalid gold label {gold!r}")
                rows.append({"id": f"WiC-{split}-{line_no:06d}",
                             "source": "WiC-v1.0", "domain": "general",
                             "split": canonical_split, "lemma": target,
                             "pos": {"N": "noun", "V": "verb"}[pos],
                             "sentence1": sentence1, "sentence2": sentence2,
                             "target1_start": s1, "target1_end": e1,
                             "target2_start": s2, "target2_end": e2,
                             "target1_surface": sentence1[s1:e1],
                             "target2_surface": sentence2[s2:e2],
                             "label": gold == "T"})
    rows = canonicalize(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return {"source": "WiC-v1.0", "archive_filename": archive_path.name,
            "archive_sha256": __import__("hashlib").sha256(
                archive_path.read_bytes()).hexdigest(),
            "normalized_instances": len(rows),
            "splits": {s: sum(r["split"] == s for r in rows)
                       for s in ("train", "validation", "test")}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = import_wic(args.archive, args.output)
    provenance_path = args.output.with_suffix(args.output.suffix + ".provenance.json")
    provenance_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n",
                               encoding="utf-8")
    report["provenance_file"] = provenance_path.name
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
