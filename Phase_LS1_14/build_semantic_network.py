""""Typed lexical-semantic network construction and deterministic retrieval.

The network is the relation layer already present in the pinned OEWN WNDB
resource. This phase exposes typed, sense-specific paths; it does not infer
new relations or claim that WordNet edges prove contextual meaning.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Phase_LS1.lexicon import POS_NAMES, RELATION_NAMES, normalize_lemma

FORMAT = "KC-LS114-SEMANTIC-NETWORK"
VERSION = "1.0.0"
MAX_DEPTH = 3
DEFAULT_CONFORMANCE_SAMPLE = 1500


def connect_database(path: Path) -> sqlite3.Connection:
    if not path.is_file():
        raise FileNotFoundError(f"Lexical database does not exist: {path}")
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    return connection


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalize_pos(value: str | None) -> str | None:
    if value is None:
        return None
    aliases = {
        "noun": "n", "verb": "v", "adjective": "a", "adj": "a",
        "adverb": "r", "adv": "r",
    }
    key = value.casefold().strip()
    result = aliases.get(key, key)
    if result not in POS_NAMES:
        raise ValueError("POS must be n, v, a, r, noun, verb, adjective, or adverb")
    return result


def resolve_seed_synsets(
    connection: sqlite3.Connection, lemma: str, pos: str | None = None
) -> list[dict]:
    key = normalize_lemma(lemma)
    category = normalize_pos(pos)
    sql = """
        SELECT l.lemma, l.pos, l.sense_order, l.synset_id,
               s.gloss, s.ss_type
        FROM lexemes l JOIN synsets s ON s.synset_id = l.synset_id
        WHERE l.lemma = ?
    """
    args: list[object] = [key]
    if category:
        sql += " AND l.pos = ?"
        args.append(category)
    sql += " ORDER BY l.pos, l.sense_order, l.synset_id"
    rows = connection.execute(sql, args).fetchall()
    return [
        {
            "lemma": row["lemma"],
            "pos": row["pos"],
            "sense_order": row["sense_order"],
            "synset_id": row["synset_id"],
            "gloss": row["gloss"],
            "ss_type": row["ss_type"],
        }
        for row in rows
    ]


def synset_details(connection: sqlite3.Connection, synset_id: str) -> dict | None:
    row = connection.execute(
        "SELECT synset_id, pos, ss_type, gloss FROM synsets WHERE synset_id = ?",
        (synset_id,),
    ).fetchone()
    if row is None:
        return None
    members = [
        item["lemma"].replace("_", " ")
        for item in connection.execute(
            "SELECT lemma FROM members WHERE synset_id = ? ORDER BY lemma",
            (synset_id,),
        )
    ]
    return {
        "synset_id": row["synset_id"],
        "pos": row["pos"],
        "ss_type": row["ss_type"],
        "members": members,
        "gloss": row["gloss"],
    }


def retrieve_from_synset(
    connection: sqlite3.Connection,
    seed_synset_id: str,
    relation_types: set[str] | None = None,
    max_depth: int = 1,
    limit: int = 50,
) -> list[dict]:
    if not 1 <= max_depth <= MAX_DEPTH:
        raise ValueError(f"max_depth must be between 1 and {MAX_DEPTH}")
    if limit < 1:
        raise ValueError("limit must be positive")
    if synset_details(connection, seed_synset_id) is None:
        return []

    queue = deque([(seed_synset_id, [], frozenset({seed_synset_id}))])
    results: dict[tuple[str, str, tuple[str, ...]], dict] = {}
    while queue:
        current, path, visited = queue.popleft()
        if len(path) >= max_depth:
            continue
        edges = connection.execute(
            """
            SELECT symbol, target_synset_id, target_pos, source_target
            FROM relations
            WHERE source_synset_id = ?
            ORDER BY symbol, target_synset_id, source_target
            """,
            (current,),
        ).fetchall()
        for edge in edges:
            relation = RELATION_NAMES.get(edge["symbol"], "unknown")
            if relation_types is not None and relation not in relation_types:
                continue
            target_id = edge["target_synset_id"]
            if target_id in visited:
                continue
            target = synset_details(connection, target_id)
            if target is None:
                continue
            step = {
                "relation": relation,
                "symbol": edge["symbol"],
                "source_synset_id": current,
                "target_synset_id": target_id,
                "target_pos": edge["target_pos"],
                "source_target": edge["source_target"],
            }
            next_path = path + [step]
            key = (seed_synset_id, target_id, tuple(item["symbol"] for item in next_path))
            results[key] = {
                "seed_synset_id": seed_synset_id,
                "target": target,
                "depth": len(next_path),
                "path": next_path,
            }
            queue.append((target_id, next_path, visited | {target_id}))
    ordered = sorted(
        results.values(),
        key=lambda item: (
            item["depth"],
            item["target"]["synset_id"],
            tuple(step["symbol"] for step in item["path"]),
        ),
    )
    return ordered[:limit]


def retrieve(
    connection: sqlite3.Connection,
    lemma: str,
    pos: str | None = None,
    relation_types: set[str] | None = None,
    max_depth: int = 1,
    limit: int = 50,
) -> dict:
    seeds = resolve_seed_synsets(connection, lemma, pos)
    results = []
    for seed in seeds:
        for item in retrieve_from_synset(
            connection, seed["synset_id"], relation_types, max_depth, limit
        ):
            results.append({**item, "seed": seed})
    results.sort(
        key=lambda item: (
            item["depth"], item["seed"]["pos"], item["seed"]["sense_order"],
            item["target"]["synset_id"],
            tuple(step["symbol"] for step in item["path"]),
        )
    )
    return {
        "query": {
            "lemma": normalize_lemma(lemma),
            "pos": normalize_pos(pos),
            "relation_types": sorted(relation_types) if relation_types else None,
            "max_depth": max_depth,
            "limit": limit,
        },
        "seed_senses": seeds,
        "seed_sense_count": len(seeds),
        "results": results[:limit],
        "result_count": min(len(results), limit),
        "truncated": len(results) > limit,
        "interpretation": (
            "Sense-specific OEWN pointer paths. Multiple seed senses remain separate; "
            "these are lexical-resource connections, not a contextual meaning decision."
        ),
    }


def deterministic_edge_sample(
    connection: sqlite3.Connection, maximum: int
) -> list[sqlite3.Row]:
    rows = connection.execute(
        """
        SELECT source_synset_id, symbol, target_synset_id
        FROM relations
        ORDER BY source_synset_id, symbol, target_synset_id
        """
    ).fetchall()
    ranked = sorted(
        rows,
        key=lambda row: hashlib.sha256(
            f"{row['source_synset_id']}|{row['symbol']}|{row['target_synset_id']}".encode()
        ).hexdigest(),
    )
    return ranked[:maximum]


def build_report(
    database: Path,
    output_dir: Path,
    require_official_source: bool = True,
    conformance_sample: int = DEFAULT_CONFORMANCE_SAMPLE,
) -> dict:
    if conformance_sample < 1:
        raise ValueError("conformance_sample must be positive")
    output_dir.mkdir(parents=True, exist_ok=True)
    with connect_database(database) as connection:
        metadata = {
            row["key"]: row["value"]
            for row in connection.execute("SELECT key, value FROM metadata ORDER BY key")
        }
        if require_official_source and metadata.get("resource") != "Open English WordNet 2026":
            raise ValueError("Production requires the pinned Open English WordNet 2026 database")
        required_tables = {"synsets", "members", "relations", "lexemes", "metadata"}
        present_tables = {
            row["name"] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        if not required_tables.issubset(present_tables):
            raise ValueError(f"Lexical database missing tables: {sorted(required_tables - present_tables)}")

        counts = {
            "synsets": connection.execute("SELECT COUNT(*) FROM synsets").fetchone()[0],
            "memberships": connection.execute("SELECT COUNT(*) FROM members").fetchone()[0],
            "lexeme_sense_links": connection.execute("SELECT COUNT(*) FROM lexemes").fetchone()[0],
            "typed_relation_edges": connection.execute("SELECT COUNT(*) FROM relations").fetchone()[0],
            "dangling_relation_targets": connection.execute(
                """
                SELECT COUNT(*) FROM relations r
                LEFT JOIN synsets s ON s.synset_id = r.target_synset_id
                WHERE s.synset_id IS NULL
                """
            ).fetchone()[0],
        }
        relation_counts = {
            RELATION_NAMES.get(row["symbol"], "unknown"): row["count"]
            for row in connection.execute(
                "SELECT symbol, COUNT(*) AS count FROM relations GROUP BY symbol ORDER BY symbol"
            )
        }
        relation_symbol_counts = {
            row["symbol"]: row["count"]
            for row in connection.execute(
                "SELECT symbol, COUNT(*) AS count FROM relations GROUP BY symbol ORDER BY symbol"
            )
        }

        sample = deterministic_edge_sample(connection, conformance_sample)
        matched = 0
        missing_types = Counter()
        for edge in sample:
            relation = RELATION_NAMES.get(edge["symbol"], "unknown")
            if relation == "unknown":
                missing_types[edge["symbol"]] += 1
                continue
            hits = retrieve_from_synset(
                connection, edge["source_synset_id"], {relation}, max_depth=1,
                limit=100000,
            )
            if any(
                item["target"]["synset_id"] == edge["target_synset_id"]
                and item["path"][0]["symbol"] == edge["symbol"]
                for item in hits
            ):
                matched += 1

        conformance = {
            "method": "deterministic sampled exact pointer lookup in the same pinned OEWN graph",
            "sampled_edges": len(sample),
            "matched_edges": matched,
            "unrecognized_sampled_symbols": dict(sorted(missing_types.items())),
            "exact_pointer_retrieval_rate": matched / len(sample) if sample else None,
            "interpretation_limit": (
                "Structural retrieval conformance only; this is not an independent semantic "
                "accuracy benchmark because queries and reference edges come from the same resource."
            ),
        }
        report = {
            "format": FORMAT,
            "version": VERSION,
            "status": "completed",
            "source": {
                "resource": metadata.get("resource"),
                "source_url": metadata.get("source_url"),
                "source_sha256": metadata.get("source_sha256"),
                "license": metadata.get("license"),
                "database_sha256": sha256_file(database),
            },
            "counts": counts,
            "relation_type_counts": relation_counts,
            "relation_symbol_counts": relation_symbol_counts,
            "retrieval_conformance": conformance,
            "capabilities": [
                "exact lemma and optional POS seed resolution",
                "preserves each lexical sense as a separate seed node",
                "typed one-to-three-hop pointer traversal",
                "returns target synset members, POS, gloss and complete typed path",
                "deterministic ordering, cycle prevention and explicit result limits",
            ],
            "limitations": [
                "OEWN pointer relations are the only semantic connections used; no new relation is inferred.",
                "Resource-level relation edges do not prove that a relation holds in every context.",
                "Multiple seed senses remain separate; this phase does not disambiguate the query context.",
                "Multi-hop paths are navigational evidence, not proof of transitive semantic entailment.",
                "Retrieval conformance uses the same resource for graph and reference edges; it is not independent semantic accuracy.",
                "No natural-image encoding, compression advantage, factual verification or general language understanding is claimed.",
            ],
        }
    report_path = output_dir / "semantic_network_report.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sample_query = retrieve(
        connection_for_query(database), "bank", relation_types={"hypernym", "hyponym"},
        max_depth=1, limit=20,
    )
    (output_dir / "sample_query_bank.json").write_text(
        json.dumps(sample_query, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return report


def connection_for_query(database: Path) -> sqlite3.Connection:
    return connect_database(database)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("Phase_LS1_14/output"))
    parser.add_argument("--lemma")
    parser.add_argument("--pos")
    parser.add_argument("--relation", action="append", dest="relations")
    parser.add_argument("--depth", type=int, default=1)
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--conformance-sample", type=int, default=DEFAULT_CONFORMANCE_SAMPLE)
    args = parser.parse_args()

    if args.lemma:
        relations = set(args.relations) if args.relations else None
        if relations and not relations.issubset(set(RELATION_NAMES.values())):
            unknown = sorted(relations - set(RELATION_NAMES.values()))
            parser.error(f"unknown relation type(s): {unknown}")
        with connect_database(args.database) as connection:
            result = retrieve(connection, args.lemma, args.pos, relations, args.depth, args.limit)
        print(json.dumps(result, indent=2, sort_keys=True))
        return

    report = build_report(
        args.database, args.output_dir, require_official_source=True,
        conformance_sample=args.conformance_sample,
    )
    print(json.dumps({
        "status": report["status"],
        "counts": report["counts"],
        "retrieval_conformance": report["retrieval_conformance"],
        "report": str(args.output_dir / "semantic_network_report.json"),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
