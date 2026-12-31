"""Normalize the English-English slice of the official MCL-WiC release."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from benchmark_core import canonicalize


def _json_payload(raw: bytes, label: str):
    text = raw.decode("utf-8-sig")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Some mirrors distribute one JSON object per line despite the .data suffix.
        rows = []
        for number, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{label}:{number}: invalid JSON") from exc
        return rows


def _records(payload, label: str) -> list[dict]:
    if isinstance(payload, list):
        rows = payload
    elif isinstance(payload, dict):
        rows = payload.get("data", payload.get("instances"))
        if rows is None:
            rows = [payload]
    else:
        raise ValueError(f"{label}: expected a JSON object or array")
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError(f"{label}: each record must be a JSON object")
    return rows


def _pick(row: dict, *names):
    for name in names:
        if name in row:
            return row[name]
    raise ValueError(f"MCL-WiC record missing all of fields {names}")


def _span(sentence: str, start, end, identifier: str, side: str):
    if isinstance(start, str) and start.isdecimal():
        start = int(start)
    if isinstance(end, str) and end.isdecimal():
        end = int(end)
    if not isinstance(start, int) or not isinstance(end, int):
        raise ValueError(f"{identifier}: {side} offsets must be integer character offsets; got {start!r}, {end!r}")
    if start < 0 or end <= start or end > len(sentence):
        raise ValueError(f"{identifier}: {side} offsets outside sentence")
    surface = sentence[start:end]
    if not surface.strip() or not any(char.isalpha() for char in surface):
        raise ValueError(f"{identifier}: {side} target span is not a lexical token")
    return start, end


def import_mcl_wic(data_archive: Path, gold_archive: Path, output_path: Path) -> dict:
    data_zip = zipfile.ZipFile(data_archive)
    gold_zip = zipfile.ZipFile(gold_archive)
    try:
        data_names = data_zip.namelist()
        gold_names = gold_zip.namelist()
        rows = []
        for split, source_prefix, canonical_split in (
            ("training", "training", "train"),
            ("dev", "dev", "validation"),
            ("test", "test", "test"),
        ):
            suffix = f"{source_prefix}.en-en.data"
            candidates = [n for n in data_names if n.endswith(suffix)]
            if len(candidates) != 1:
                raise ValueError(f"Expected one MCL-WiC {suffix} file")
            data_name = candidates[0]
            payload = _json_payload(data_zip.read(data_name), data_name)
            records = _records(payload, data_name)

            gold_suffix = f"{source_prefix}.en-en.gold"
            gold_candidates = [n for n in gold_names if n.endswith(gold_suffix)]
            if not gold_candidates:
                gold_candidates = [n for n in data_names if n.endswith(gold_suffix)]
                gold_payload = _json_payload(data_zip.read(gold_candidates[0]), gold_candidates[0]) if len(gold_candidates) == 1 else None
            else:
                gold_payload = _json_payload(gold_zip.read(gold_candidates[0]), gold_candidates[0]) if len(gold_candidates) == 1 else None
            if gold_payload is None:
                raise ValueError(f"Expected one MCL-WiC {gold_suffix} file")
            gold_records = _records(gold_payload, gold_suffix)
            gold = {}
            for item in gold_records:
                identifier = str(_pick(item, "id"))
                tag = _pick(item, "tag", "label")
                if identifier in gold:
                    raise ValueError(f"Duplicate MCL-WiC gold ID {identifier}")
                if tag not in ("T", "F", True, False):
                    raise ValueError(f"Invalid MCL-WiC tag for {identifier}: {tag!r}")
                gold[identifier] = tag in ("T", True)
            if len(gold) != len(records):
                raise ValueError(f"MCL-WiC {split}: data/gold count mismatch")
            seen = set()
            for item in records:
                identifier = str(_pick(item, "id"))
                if identifier in seen or identifier not in gold:
                    raise ValueError(f"MCL-WiC {split}: duplicate or unmatched data ID {identifier}")
                seen.add(identifier)
                lemma = str(_pick(item, "lemma", "target"))
                pos = str(_pick(item, "pos", "POS")).lower()
                sentence1 = str(_pick(item, "sentence1", "sentence_1", "context1"))
                sentence2 = str(_pick(item, "sentence2", "sentence_2", "context2"))
                start1, end1 = _span(sentence1,
                    _pick(item, "start1", "start_1", "start"),
                    _pick(item, "end1", "end_1", "end"), identifier, "sentence1")
                start2, end2 = _span(sentence2,
                    _pick(item, "start2", "start_2", "start2"),
                    _pick(item, "end2", "end_2", "end2"), identifier, "sentence2")
                rows.append({"id": f"MCL-WiC-{identifier}", "source": "MCL-WiC-2021",
                             "domain": "mixed-unpc-wikipedia", "split": canonical_split,
                             "lemma": lemma, "pos": pos, "sentence1": sentence1,
                             "sentence2": sentence2, "target1_start": start1,
                             "target1_end": end1, "target2_start": start2,
                             "target2_end": end2, "target1_surface": sentence1[start1:end1],
                             "target2_surface": sentence2[start2:end2],
                             "label": gold[identifier]})
    finally:
        data_zip.close()
        gold_zip.close()
    rows = canonicalize(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return {"source": "MCL-WiC-2021", "data_archive_filename": data_archive.name,
            "data_archive_sha256": hashlib.sha256(data_archive.read_bytes()).hexdigest(),
            "gold_archive_filename": gold_archive.name,
            "gold_archive_sha256": hashlib.sha256(gold_archive.read_bytes()).hexdigest(),
            "normalized_instances": len(rows),
            "splits": {s: sum(r["split"] == s for r in rows)
                       for s in ("train", "validation", "test")}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-archive", type=Path, required=True)
    parser.add_argument("--gold-archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = import_mcl_wic(args.data_archive, args.gold_archive, args.output)
    provenance_path = args.output.with_suffix(args.output.suffix + ".provenance.json")
    provenance_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n",
                               encoding="utf-8")
    report["provenance_file"] = provenance_path.name
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
