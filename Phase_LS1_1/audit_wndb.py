"""Independent source-to-database count audit for the pinned OEWN WNDB archive."""
from __future__ import annotations
import argparse, json, sqlite3, zipfile
from collections import Counter
from pathlib import Path

DATA_FILES = {"noun": "n", "verb": "v", "adj": "a", "adv": "r"}
PUBLISHER = {"words": 136018, "synsets": 107535, "relations": 348517}
VALID_POS = {"n", "v", "a", "s", "r"}
HEX = set("0123456789abcdefABCDEF")


def member(archive, basename):
    found = [name for name in archive.namelist() if name.rsplit("/", 1)[-1] == basename]
    if len(found) != 1:
        raise ValueError(f"Expected one {basename}, found {len(found)}")
    return found[0]


def parse_data_record(fields: list[str], file_pos: str) -> dict:
    """Parse a WNDB data record, including verb frames and adjective satellite heads."""
    file_pos = {"noun": "n", "verb": "v", "adj": "a", "adv": "r"}.get(file_pos, file_pos)
    if len(fields) < 5:
        raise ValueError("Malformed data record: too few fields")
    offset, _, ss_type = fields[:3]
    if len(offset) != 8 or not offset.isdigit():
        raise ValueError("Invalid synset byte offset")
    if ss_type not in VALID_POS:
        raise ValueError(f"Invalid synset type: {ss_type}")
    if file_pos == "a" and ss_type not in {"a", "s"}:
        raise ValueError("Adjective data file contains a non-adjective synset")
    if file_pos != "a" and ss_type != file_pos:
        raise ValueError(f"Synset type {ss_type} does not match data.{file_pos}")
    try:
        word_count = int(fields[3], 16)
    except ValueError as exc:
        raise ValueError("Invalid hexadecimal word count") from exc
    if word_count < 1:
        raise ValueError("A synset must contain at least one word")
    member_lemmas = []
    word_cursor = 4
    for _ in range(word_count):
        member_lemmas.append(_lemma_from_word(fields[word_cursor]))
        word_cursor += 2
    cursor = 4 + word_count * 2
    if cursor >= len(fields):
        raise ValueError("Missing pointer count")
    try:
        pointer_count = int(fields[cursor], 10)
    except ValueError as exc:
        raise ValueError("Invalid pointer count") from exc
    if pointer_count < 0:
        raise ValueError("Negative pointer count")
    pointer_start, pointer_end = cursor + 1, cursor + 1 + pointer_count * 4
    if pointer_end > len(fields):
        raise ValueError("Truncated pointer records")

    symbols, lexical_count, synset_count = [], 0, 0
    for index in range(pointer_count):
        symbol, target_offset, target_pos, source_target = fields[
            pointer_start + index * 4:pointer_start + (index + 1) * 4
        ]
        if not symbol or len(target_offset) != 8 or not target_offset.isdigit():
            raise ValueError("Malformed WNDB pointer symbol or target offset")
        if target_pos not in VALID_POS:
            raise ValueError(f"Invalid pointer target POS: {target_pos}")
        if len(source_target) != 4 or any(char not in HEX for char in source_target):
            raise ValueError("Malformed pointer source/target word indices")
        symbols.append(symbol)
        if source_target == "0000":
            synset_count += 1
        else:
            lexical_count += 1

    trailing = fields[pointer_end:]
    if file_pos == "v":
        # WNDB omits the frame-count field entirely when a verb has no frames.
        frame_count = 0
        if trailing:
            try:
                frame_count = int(trailing[0], 10)
            except ValueError as exc:
                raise ValueError("Invalid verb frame count") from exc
            if len(trailing) != 1 + frame_count * 3:
                raise ValueError("Verb frame field count mismatch")
            for index in range(frame_count):
                marker, frame_number, word_number = trailing[1 + index * 3:4 + index * 3]
                if marker != "+" or not frame_number.isdigit() or len(word_number) != 2:
                    raise ValueError("Malformed verb frame record")
    elif trailing:
        raise ValueError("Unexpected trailing fields in WNDB data record")

    return {"word_count": word_count, "member_lemmas": member_lemmas,
            "pointer_count": pointer_count, "pointer_symbols": symbols,
            "lexical_pointer_records": lexical_count,
            "synset_pointer_records": synset_count}


def _lemma_from_word(word: str) -> str:
    if len(word) > 3 and word[-3:] in ("(p)", "(a)"):
        word = word[:-3]
    return word.casefold()


def source_counts(path: Path) -> dict:
    result = {"index_rows": 0, "distinct_lemma_pos": 0, "distinct_lemmas": 0,
              "lemma_sense_links": 0, "synsets": 0, "raw_member_slots": 0,
              "member_slots": 0, "duplicate_member_slots": 0,
              "pointer_records": 0, "lexical_pointer_records": 0,
              "synset_pointer_records": 0, "by_pos": {}, "pointer_symbols": {}}
    all_lemmas, all_lemma_pos, pointers = set(), set(), Counter()
    with zipfile.ZipFile(path) as archive:
        for filename, pos in DATA_FILES.items():
            idx = member(archive, f"index.{filename}")
            pos_rows = {"index_rows": 0, "lemma_sense_links": 0,
                        "synsets": 0, "raw_member_slots": 0, "member_slots": 0, "pointer_records": 0}
            for raw in archive.read(idx).decode("utf-8").splitlines():
                if not raw or raw.startswith("  "):
                    continue
                fields = raw.split()
                if len(fields) < 6:
                    raise ValueError(f"Malformed index row: {raw[:100]}")
                lemma, row_pos = fields[0], fields[1]
                synset_count, pointer_count = int(fields[2]), int(fields[3])
                if len(fields[6 + pointer_count:]) != synset_count:
                    raise ValueError(f"Index offset count mismatch: {lemma}/{row_pos}")
                result["index_rows"] += 1
                result["lemma_sense_links"] += synset_count
                all_lemmas.add(lemma); all_lemma_pos.add((lemma, row_pos))
                pos_rows["index_rows"] += 1
                pos_rows["lemma_sense_links"] += synset_count
            data = member(archive, f"data.{filename}")
            for raw in archive.read(data).decode("utf-8").splitlines():
                if not raw or raw.startswith("  ") or "|" not in raw:
                    continue
                parsed = parse_data_record(raw.split("|", 1)[0].split(), pos)
                unique_members = len(set(parsed["member_lemmas"]))
                result["synsets"] += 1
                result["raw_member_slots"] += parsed["word_count"]
                result["member_slots"] += unique_members
                result["duplicate_member_slots"] += parsed["word_count"] - unique_members
                result["pointer_records"] += parsed["pointer_count"]
                result["lexical_pointer_records"] += parsed["lexical_pointer_records"]
                result["synset_pointer_records"] += parsed["synset_pointer_records"]
                pos_rows["synsets"] += 1
                pos_rows["raw_member_slots"] += parsed["word_count"]
                pos_rows["member_slots"] += unique_members
                pos_rows["pointer_records"] += parsed["pointer_count"]
                pointers.update(parsed["pointer_symbols"])
            result["by_pos"][pos] = pos_rows
    result["distinct_lemmas"] = len(all_lemmas)
    result["distinct_lemma_pos"] = len(all_lemma_pos)
    result["pointer_symbols"] = dict(sorted(pointers.items()))
    return result


def database_counts(path: Path) -> dict:
    db = sqlite3.connect(path)
    try:
        return {
            "distinct_lemmas": db.execute("SELECT COUNT(DISTINCT lemma) FROM lexemes").fetchone()[0],
            "distinct_lemma_pos": db.execute(
                "SELECT COUNT(*) FROM (SELECT DISTINCT lemma,pos FROM lexemes)"
            ).fetchone()[0],
            "lemma_sense_links": db.execute("SELECT COUNT(*) FROM lexemes").fetchone()[0],
            "synsets": db.execute("SELECT COUNT(*) FROM synsets").fetchone()[0],
            "member_slots": db.execute("SELECT COUNT(*) FROM members").fetchone()[0],
            "pointer_records": db.execute("SELECT COUNT(*) FROM relations").fetchone()[0],
        }
    finally:
        db.close()


def audit(source_zip: Path, database: Path) -> dict:
    source, imported = source_counts(source_zip), database_counts(database)
    keys = ["distinct_lemmas", "distinct_lemma_pos", "lemma_sense_links",
            "synsets", "member_slots", "pointer_records"]
    checks = {key: {"source": source[key], "database": imported[key],
                    "match": source[key] == imported[key]} for key in keys}
    ok = all(row["match"] for row in checks.values())
    return {
        "phase": "LS-1.1", "audit": "WNDB source rows against imported SQLite",
        "source_counts": source, "database_counts": imported,
        "source_to_database_checks": checks, "wn_db_import_matches_source": ok,
        "publisher_reported_core_counts": PUBLISHER,
        "publisher_count_deltas": {
            "words_minus_distinct_lemma_pos": PUBLISHER["words"] - source["distinct_lemma_pos"],
            "relations_minus_wndb_pointer_records": PUBLISHER["relations"] - source["pointer_records"],
            "synsets_minus_wndb_synsets": PUBLISHER["synsets"] - source["synsets"]},
        "interpretation": (
            "The importer reproduces the WNDB source counts exactly for all audited measures. "
            "This verifies the WNDB-to-SQLite import, but does not explain why publisher repository-level "
            "word/relation totals differ from WNDB counts. Those cross-format/count-definition differences "
            "remain unresolved; no publisher-wide completeness claim is made."
            if ok else
            "One or more WNDB source counts differ from SQLite; importer coverage is not verified."),
        "status": "PASS_WNDB_IMPORT_INTEGRITY_ONLY" if ok else "FAIL_WNDB_IMPORT_MISMATCH"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-zip", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.source_zip, args.database)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"],
                      "checks": report["source_to_database_checks"],
                      "publisher_count_deltas": report["publisher_count_deltas"]}, indent=2))
    if not report["wn_db_import_matches_source"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
