from __future__ import annotations

import hashlib
import io
import json
import sqlite3
import zipfile
from pathlib import Path
import re

SOURCE_SHA256 = "8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20"
SOURCE_URL = "https://github.com/globalwordnet/english-wordnet/releases/download/2026-edition/english-wordnet-2026.zip"
SOURCE_RELEASE = "Open English WordNet 2026 core (2026-edition)"
SOURCE_YAML_SHA256 = "3b235f5ab39737a4cd9d6decf70369744ebaea66a674db823cc904cdaacf469a"
SOURCE_YAML_URL = "https://github.com/globalwordnet/english-wordnet/releases/download/2026-edition/english-wordnet-2026-yaml.zip"
SOURCE_YAML_RELEASE = "Open English WordNet 2026 YAML (2026-edition)"
DATA_FILES = {"noun": "n", "verb": "v", "adj": "a", "adv": "r"}
TARGET_FILE = {"n": "noun", "v": "verb", "a": "adj", "s": "adj", "r": "adv"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _member_name(archive: zipfile.ZipFile, basename: str) -> str:
    matches = [name for name in archive.namelist() if name.rsplit("/", 1)[-1] == basename]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {basename} in OEWN archive; found {len(matches)}")
    return matches[0]


def _text_lines(archive: zipfile.ZipFile, member: str):
    with archive.open(member, "r") as raw:
        with io.TextIOWrapper(raw, encoding="utf-8", errors="strict", newline=None) as text:
            yield from text


def _lemma_from_word(word: str) -> str:
    # WordNet adjective syntactic markers (p)/(a) are metadata, not lemma text.
    if len(word) > 3 and word[-3:] in ("(p)", "(a)"):
        word = word[:-3]
    return word.casefold()


def _create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript("""
    PRAGMA journal_mode=OFF;
    PRAGMA synchronous=OFF;
    CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE synsets(
        synset_id TEXT PRIMARY KEY, pos TEXT NOT NULL, ss_type TEXT NOT NULL,
        lex_filenum INTEGER NOT NULL, gloss TEXT NOT NULL
    );
    CREATE TABLE members(
        synset_id TEXT NOT NULL, lemma TEXT NOT NULL,
        PRIMARY KEY(synset_id, lemma)
    );
    CREATE TABLE relations(
        source_synset_id TEXT NOT NULL, symbol TEXT NOT NULL,
        target_synset_id TEXT NOT NULL, target_pos TEXT NOT NULL,
        source_target TEXT NOT NULL
    );
    CREATE TABLE lexemes(
        lemma TEXT NOT NULL, pos TEXT NOT NULL, sense_order INTEGER NOT NULL,
        synset_id TEXT NOT NULL,
        PRIMARY KEY(lemma, pos, sense_order)
    );
    CREATE TABLE exceptions(
        pos TEXT NOT NULL, inflected TEXT NOT NULL, lemma TEXT NOT NULL,
        ordinal INTEGER NOT NULL,
        PRIMARY KEY(pos, inflected, lemma)
    );
    CREATE TABLE synset_aliases(
        alias_id TEXT PRIMARY KEY, synset_id TEXT NOT NULL,
        source_release TEXT NOT NULL
    );
    """)


def build_database(
    source_zip: str | Path,
    database_path: str | Path,
    expected_sha256: str = SOURCE_SHA256,
    synset_yaml_zip: str | Path | None = None,
    expected_yaml_sha256: str = SOURCE_YAML_SHA256,
) -> dict:
    source_zip = Path(source_zip)
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    archive_digest = sha256_file(source_zip)
    if archive_digest != expected_sha256:
        raise ValueError(f"OEWN archive SHA-256 mismatch: {archive_digest}")
    yaml_digest = None
    if synset_yaml_zip is not None:
        synset_yaml_zip = Path(synset_yaml_zip)
        yaml_digest = sha256_file(synset_yaml_zip)
        if yaml_digest != expected_yaml_sha256:
            raise ValueError(f"OEWN YAML archive SHA-256 mismatch: {yaml_digest}")

    if database_path.exists():
        database_path.unlink()
    conn = sqlite3.connect(database_path)
    try:
        _create_schema(conn)
        index_offsets = {}
        with zipfile.ZipFile(source_zip) as archive:
            # Import synsets, members, and the complete typed pointer stream.
            for filename, pos in DATA_FILES.items():
                member = _member_name(archive, f"data.{filename}")
                synset_rows, member_rows, relation_rows = [], [], []
                for raw_line in _text_lines(archive, member):
                    if not raw_line or raw_line.startswith("  ") or "|" not in raw_line:
                        continue
                    left, gloss = raw_line.rstrip("\n").split("|", 1)
                    fields = left.split()
                    if len(fields) < 5:
                        raise ValueError(f"Malformed {member} data row: {raw_line[:120]!r}")
                    offset, lex_filenum, ss_type = fields[0], int(fields[1]), fields[2]
                    word_count = int(fields[3], 16)
                    cursor = 4
                    words = []
                    for _ in range(word_count):
                        word, lex_id = fields[cursor], fields[cursor + 1]
                        cursor += 2
                        words.append(_lemma_from_word(word))
                    pointer_count = int(fields[cursor])
                    cursor += 1
                    synset_id = f"{filename}:{offset}"
                    synset_rows.append((synset_id, pos, ss_type, lex_filenum, gloss.strip()))
                    member_rows.extend((synset_id, word) for word in sorted(set(words)))
                    for _ in range(pointer_count):
                        symbol, target_offset, target_pos, source_target = fields[cursor:cursor + 4]
                        cursor += 4
                        target_file = TARGET_FILE.get(target_pos)
                        if target_file is None:
                            raise ValueError(f"Unknown pointer target POS {target_pos!r}")
                        relation_rows.append((
                            synset_id, symbol, f"{target_file}:{target_offset}",
                            target_pos, source_target
                        ))
                conn.executemany("INSERT INTO synsets VALUES(?,?,?,?,?)", synset_rows)
                conn.executemany("INSERT OR IGNORE INTO members VALUES(?,?)", member_rows)
                conn.executemany("INSERT INTO relations VALUES(?,?,?,?,?)", relation_rows)

            # The index files give the canonical lemma/POS/sense ordering.
            for filename, pos in DATA_FILES.items():
                member = _member_name(archive, f"index.{filename}")
                rows = []
                for raw_line in _text_lines(archive, member):
                    if not raw_line.strip() or raw_line.startswith("  "):
                        continue
                    fields = raw_line.split()
                    lemma = fields[0].casefold()
                    synset_count, pointer_count = int(fields[2]), int(fields[3])
                    offset_start = 6 + pointer_count
                    offsets = fields[offset_start:]
                    index_offsets[(lemma, pos)] = offsets
                    if len(offsets) != synset_count:
                        raise ValueError(
                            f"Index offset count mismatch for {lemma}/{pos}: "
                            f"expected {synset_count}, got {len(offsets)}"
                        )
                    rows.extend(
                        (lemma, pos, sense_order, f"{filename}:{offset}")
                        for sense_order, offset in enumerate(offsets, start=1)
                    )
                conn.executemany("INSERT INTO lexemes VALUES(?,?,?,?)", rows)

            # Irregular morphology is sourced from OEWN's WordNet exception files.
            for filename, pos in DATA_FILES.items():
                member = _member_name(archive, f"{filename}.exc")
                rows = []
                for raw_line in _text_lines(archive, member):
                    fields = raw_line.split()
                    if len(fields) >= 2:
                        inflected = fields[0].casefold()
                        rows.extend(
                            (pos, inflected, base.casefold(), ordinal)
                            for ordinal, base in enumerate(fields[1:])
                        )
                conn.executemany("INSERT OR IGNORE INTO exceptions VALUES(?,?,?,?)", rows)

            # WNDB's index.sense maps each official WordNet sense key to its
            # storage offset. This is the authoritative bridge used below.
            sense_key_offsets = {}
            sense_member = _member_name(archive, "index.sense")
            for raw_line in _text_lines(archive, sense_member):
                fields = raw_line.split()
                if not fields:
                    continue
                if len(fields) < 4:
                    raise ValueError(f"Malformed {sense_member} row: {raw_line[:120]!r}")
                sense_key, offset = fields[0], fields[1]
                previous = sense_key_offsets.get(sense_key)
                if previous is not None and previous != offset:
                    raise ValueError(f"Conflicting WNDB offsets for sense key {sense_key}")
                sense_key_offsets[sense_key] = offset

        # WNDB offsets are storage addresses, not stable OEWN synset identifiers.
        # Bridge stable IDs to the imported WNDB IDs through ordered lexical senses.
        alias_rows = []
        unmapped_lexical_senses = 0
        if synset_yaml_zip is not None:
            import yaml
            aliases = {}
            database_synset_ids = {r[0] for r in conn.execute("SELECT synset_id FROM synsets")}
            filename_by_pos = {"n": "noun", "v": "verb", "a": "adj", "r": "adv"}
            with zipfile.ZipFile(synset_yaml_zip) as yaml_archive:
                entry_members = sorted(
                    name for name in yaml_archive.namelist()
                    if Path(name).name.startswith("entries-") and Path(name).name.endswith(".yaml")
                )
                if not entry_members:
                    raise ValueError("OEWN YAML archive contains no entries-*.yaml files")
                for member in entry_members:
                    payload = yaml.safe_load(yaml_archive.read(member))
                    if not isinstance(payload, dict):
                        raise ValueError(f"Malformed OEWN lexical-entry YAML: {member}")
                    for lemma, pos_map in payload.items():
                        if not isinstance(pos_map, dict):
                            continue
                        lemma_key = str(lemma).casefold().replace(" ", "_")
                        for pos, props in pos_map.items():
                            if pos not in filename_by_pos or not isinstance(props, dict):
                                continue
                            senses = props.get("sense") or []
                            if not senses:
                                continue
                            for sense in senses:
                                stable_id = sense.get("synset") if isinstance(sense, dict) else None
                                sense_key = sense.get("id") if isinstance(sense, dict) else None
                                if not isinstance(stable_id, str) or not re.fullmatch(r"\d{8}-[navrs]", stable_id):
                                    raise ValueError(f"Malformed OEWN synset ID for {lemma_key}/{pos}: {stable_id!r}")
                                if not isinstance(sense_key, str) or "%" not in sense_key:
                                    raise ValueError(f"Malformed OEWN sense key for {lemma_key}/{pos}: {sense_key!r}")
                                sense_lemma = sense_key.split("%", 1)[0].casefold().replace(" ", "_")
                                if sense_lemma != lemma_key:
                                    raise ValueError(f"OEWN sense-key lemma mismatch for {lemma_key}/{pos}: {sense_key}")
                                offset = sense_key_offsets.get(sense_key)
                                if offset is None:
                                    unmapped_lexical_senses += 1
                                    continue
                                stable_pos = stable_id[-1]
                                if (stable_pos == "s" and pos != "a") or (stable_pos != "s" and stable_pos != pos):
                                    raise ValueError(f"OEWN synset POS mismatch for {lemma_key}/{pos}: {stable_id}")
                                alias_id = f"oewn-{stable_id}"
                                canonical_id = f"{filename_by_pos[pos]}:{offset}"
                                if canonical_id not in database_synset_ids:
                                    raise ValueError(f"OEWN alias points to missing WNDB synset: {alias_id} -> {canonical_id}")
                                previous = aliases.get(alias_id)
                                if previous is not None and previous != canonical_id:
                                    raise ValueError(f"Conflicting WNDB targets for OEWN synset {alias_id}: {previous} vs {canonical_id}")
                                aliases[alias_id] = canonical_id
            alias_rows = [(alias, target, SOURCE_YAML_RELEASE) for alias, target in sorted(aliases.items())]
            conn.executemany("INSERT INTO synset_aliases VALUES(?,?,?)", alias_rows)

        conn.executescript("""
        CREATE INDEX idx_lexemes_lookup ON lexemes(lemma, pos);
        CREATE INDEX idx_members_synset ON members(synset_id);
        CREATE INDEX idx_relations_source ON relations(source_synset_id);
        CREATE INDEX idx_exceptions_lookup ON exceptions(inflected, pos);
        CREATE INDEX idx_synset_aliases_target ON synset_aliases(synset_id);
        """)
        counts = {
            "lemma_sense_links": conn.execute("SELECT COUNT(*) FROM lexemes").fetchone()[0],
            "distinct_lemmas": conn.execute("SELECT COUNT(DISTINCT lemma) FROM lexemes").fetchone()[0],
            "distinct_lemma_pos_entries": conn.execute("SELECT COUNT(*) FROM (SELECT DISTINCT lemma,pos FROM lexemes)").fetchone()[0],
            "synsets": conn.execute("SELECT COUNT(*) FROM synsets").fetchone()[0],
            "synset_memberships": conn.execute("SELECT COUNT(*) FROM members").fetchone()[0],
            "relations": conn.execute("SELECT COUNT(*) FROM relations").fetchone()[0],
            "irregular_exception_mappings": conn.execute("SELECT COUNT(*) FROM exceptions").fetchone()[0],
        }
        dangling = conn.execute("""
            SELECT COUNT(*) FROM relations r
            LEFT JOIN synsets s ON s.synset_id=r.target_synset_id
            WHERE s.synset_id IS NULL
        """).fetchone()[0]
        counts["dangling_relation_targets"] = dangling
        counts["stable_oewn_synset_aliases"] = conn.execute("SELECT COUNT(*) FROM synset_aliases").fetchone()[0]
        counts["unmapped_yaml_lexical_senses"] = unmapped_lexical_senses
        official_source = archive_digest == SOURCE_SHA256
        metadata = {
            "resource": SOURCE_RELEASE if official_source else "synthetic test fixture",
            "source_url": SOURCE_URL if official_source else "synthetic://fixture",
            "source_sha256": archive_digest,
            "license": "CC BY 4.0; underlying Princeton WordNet license also applies" if official_source else "not applicable to synthetic fixture",
            "format": "WordNet WNDB-compatible",
            "normalization": "Unicode NFKC + casefold; spaces mapped to underscores in source keys",
            "synset_id_map_source": SOURCE_YAML_RELEASE if yaml_digest == SOURCE_YAML_SHA256 else ("synthetic or unpinned OEWN YAML" if yaml_digest else "not supplied"),
            "synset_id_map_source_url": SOURCE_YAML_URL if yaml_digest else "",
            "synset_id_map_sha256": yaml_digest or "",
        }
        metadata.update({f"count_{key}": str(value) for key, value in counts.items()})
        conn.executemany("INSERT INTO metadata(key,value) VALUES(?,?)", sorted(metadata.items()))
        conn.commit()
        conn.execute("PRAGMA optimize")
        return {"counts": counts, "source": metadata, "database_bytes": database_path.stat().st_size}
    finally:
        conn.close()
