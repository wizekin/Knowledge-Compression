"""Independent source-to-database count audit for the pinned OEWN WNDB archive."""
from __future__ import annotations
import argparse, json, sqlite3, zipfile
from collections import Counter
from pathlib import Path

DATA_FILES = {"noun": "n", "verb": "v", "adj": "a", "adv": "r"}
PUBLISHER = {"words": 136018, "synsets": 107535, "relations": 348517}

def member(archive, basename):
    found = [name for name in archive.namelist() if name.rsplit("/", 1)[-1] == basename]
    if len(found) != 1:
        raise ValueError(f"Expected one {basename}, found {len(found)}")
    return found[0]

def source_counts(path: Path) -> dict:
    result = {"index_rows": 0, "distinct_lemma_pos": 0, "distinct_lemmas": 0,
              "lemma_sense_links": 0, "synsets": 0, "member_slots": 0,
              "pointer_records": 0, "lexical_pointer_records": 0,
              "synset_pointer_records": 0, "by_pos": {}, "pointer_symbols": {}}
    all_lemmas, all_lemma_pos, pointers = set(), set(), Counter()
    with zipfile.ZipFile(path) as archive:
        for filename, pos in DATA_FILES.items():
            idx = member(archive, f"index.{filename}")
            pos_rows = {"index_rows": 0, "lemma_sense_links": 0,
                        "synsets": 0, "member_slots": 0, "pointer_records": 0}
            for raw in archive.read(idx).decode("utf-8").splitlines():
                if not raw or raw.startswith("  "): continue
                f = raw.split()
                if len(f) < 6: raise ValueError(f"Malformed index row: {raw[:100]}")
                lemma, row_pos = f[0], f[1]
                synset_count, pointer_count = int(f[2]), int(f[3])
                offsets = f[6 + pointer_count:]
                if len(offsets) != synset_count:
                    raise ValueError(f"Index offset count mismatch: {lemma}/{row_pos}")
                result["index_rows"] += 1
                result["lemma_sense_links"] += synset_count
                all_lemmas.add(lemma); all_lemma_pos.add((lemma, row_pos))
                pos_rows["index_rows"] += 1
                pos_rows["lemma_sense_links"] += synset_count
            data = member(archive, f"data.{filename}")
            for raw in archive.read(data).decode("utf-8").splitlines():
                if not raw or raw.startswith("  ") or "|" not in raw: continue
                f = raw.split("|", 1)[0].split()
                if len(f) < 5: raise ValueError(f"Malformed data row: {raw[:100]}")
                word_count = int(f[3], 16)
                cursor = 4 + word_count * 2
                if cursor >= len(f): raise ValueError("Missing pointer count")
                pointer_count = int(f[cursor]); cursor += 1
                if len(f) != cursor + pointer_count * 4:
                    raise ValueError(f"Pointer field count mismatch: {raw[:100]}")
                result["synsets"] += 1
                result["member_slots"] += word_count
                result["pointer_records"] += pointer_count
                pos_rows["synsets"] += 1
                pos_rows["member_slots"] += word_count
                pos_rows["pointer_records"] += pointer_count
                for i in range(pointer_count):
                    symbol, _, _, source_target = f[cursor + i*4:cursor + (i+1)*4]
                    pointers[symbol] += 1
                    if source_target == "0000": result["synset_pointer_records"] += 1
                    else: result["lexical_pointer_records"] += 1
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
            "distinct_lemma_pos": db.execute("SELECT COUNT(*) FROM (SELECT DISTINCT lemma,pos FROM lexemes)").fetchone()[0],
            "lemma_sense_links": db.execute("SELECT COUNT(*) FROM lexemes").fetchone()[0],
            "synsets": db.execute("SELECT COUNT(*) FROM synsets").fetchone()[0],
            "member_slots": db.execute("SELECT COUNT(*) FROM members").fetchone()[0],
            "pointer_records": db.execute("SELECT COUNT(*) FROM relations").fetchone()[0],
        }
    finally: db.close()

def audit(source_zip: Path, database: Path) -> dict:
    source, imported = source_counts(source_zip), database_counts(database)
    keys = ["distinct_lemmas", "distinct_lemma_pos", "lemma_sense_links",
            "synsets", "member_slots", "pointer_records"]
    checks = {k: {"source": source[k], "database": imported[k], "match": source[k] == imported[k]} for k in keys}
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
            "This verifies the WNDB-to-SQLite import, but does not explain why publisher repository-level word/relation totals differ from WNDB counts. "
            "Those cross-format/count-definition differences remain unresolved; no publisher-wide completeness claim is made."
            if ok else "One or more WNDB source counts differ from SQLite; importer coverage is not verified."),
        "status": "PASS_WNDB_IMPORT_INTEGRITY_ONLY" if ok else "FAIL_WNDB_IMPORT_MISMATCH"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source-zip", type=Path, required=True)
    p.add_argument("--database", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a=p.parse_args(); report=audit(a.source_zip,a.database)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"checks":report["source_to_database_checks"],
                      "publisher_count_deltas":report["publisher_count_deltas"]},indent=2))
    if not report["wn_db_import_matches_source"]: raise SystemExit(1)
if __name__=="__main__": main()
