from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import struct
import time
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Any


def _canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load_claims(capsule_paths: list[Path]) -> tuple[list[dict], dict[str, str]]:
    """Load supported two-entity claims and their exact evidence/excerpt links."""
    claims: list[dict] = []
    entities: dict[str, str] = {}
    for path in capsule_paths:
        capsule = json.loads(path.read_text(encoding="utf-8"))
        records = capsule["records"]
        for entity in records["entities"]:
            eid, label = entity["id"], entity.get("label", entity["id"])
            if eid in entities and entities[eid] != label:
                raise ValueError(f"CONFLICTING_ENTITY_IDENTITY:{eid}")
            entities[eid] = label
        predicates = {x["id"]: x.get("label", x["id"]) for x in records["predicates"]}
        evidence = {x["id"]: x for x in records["evidence"]}
        excerpts = {x["id"]: x for x in records["excerpts"]}
        if len(evidence) != len(records["evidence"]) or len(excerpts) != len(records["excerpts"]):
            raise ValueError("DUPLICATE_EVIDENCE_OR_EXCERPT_ID")
        for claim in records["claims"]:
            args = sorted(claim["arguments"], key=lambda x: x["ordinal"])
            if len(args) != 2 or any(
                a["value"].get("type") != "reference"
                or a["value"].get("target_namespace") != "ENTITY" for a in args
            ):
                continue
            source_id, target_id = (a["value"]["target_id"] for a in args)
            linked = []
            evidence_refs = claim.get("evidence_refs", [])
            if (not isinstance(evidence_refs, list)
                    or any(not isinstance(ref, str) or not ref for ref in evidence_refs)
                    or len(evidence_refs) != len(set(evidence_refs))):
                raise ValueError(f"INVALID_EVIDENCE_REFERENCES:{claim.get('id')}")
            for evidence_id in evidence_refs:
                ev = evidence.get(evidence_id)
                if ev is None:
                    raise ValueError(f"MISSING_EVIDENCE_REFERENCE:{claim.get('id')}:{evidence_id}")
                ex = excerpts.get(ev.get("excerpt_ref"))
                if ex is None:
                    raise ValueError(f"MISSING_EXCERPT_REFERENCE:{evidence_id}")
                if ev.get("source_id") != ex.get("source_id"):
                    raise ValueError(f"EVIDENCE_SOURCE_MISMATCH:{evidence_id}")
                linked.append({
                    "evidence_id": evidence_id, "excerpt_id": ex["id"],
                    "text": ex.get("text", ""), "source_id": ex.get("source_id")
                })
            predicate_id = claim["predicate_ref"]
            if not isinstance(predicate_id, str) or predicate_id not in predicates:
                raise ValueError(f"MISSING_PREDICATE_REFERENCE:{claim.get('id')}:{predicate_id}")
            claims.append({
                "claim_id": claim["id"], "source_entity": source_id,
                "target_entity": target_id, "predicate_id": predicate_id,
                "source_label": entities.get(source_id, source_id),
                "target_label": entities.get(target_id, target_id),
                "predicate_label": predicates.get(predicate_id, predicate_id),
                "evidence": linked
            })
    claims.sort(key=lambda x: x["claim_id"])
    if len({x["claim_id"] for x in claims}) != len(claims):
        raise ValueError("DUPLICATE_CLAIM_ID_ACROSS_CAPSULES")
    return claims, entities


def make_queries(claims: list[dict], entities: dict[str, str]) -> list[dict]:
    """Create one positive and one deterministic hard-negative query per claim."""
    ids = sorted(entities)
    known = {(c["source_entity"], c["predicate_id"], c["target_entity"]) for c in claims}
    queries = []
    for claim in claims:
        key = (claim["source_entity"], claim["predicate_id"], claim["target_entity"])
        queries.append({
            "query_id": "Q+" + claim["claim_id"], "key": key,
            "expected_claim_id": claim["claim_id"],
            "expected_evidence_ids": [e["evidence_id"] for e in claim["evidence"]],
            "kind": "positive"
        })
        alternatives = [
            x for x in ids
            if x != claim["target_entity"]
            and (claim["source_entity"], claim["predicate_id"], x) not in known
        ]
        if alternatives:
            queries.append({
                "query_id": "Q-" + claim["claim_id"],
                "key": (claim["source_entity"], claim["predicate_id"], alternatives[0]),
                "expected_claim_id": None, "expected_evidence_ids": [], "kind": "negative"
            })
    return queries


def _grid_shape(n: int) -> tuple[int, int]:
    width = max(1, math.ceil(math.sqrt(n)))
    return width, math.ceil(n / width)


def _manhattan_path(start: tuple[int, int], end: tuple[int, int]) -> list[tuple[int, int]]:
    x, y = start
    ex, ey = end
    path = [(x, y)]
    while x != ex:
        x += 1 if ex > x else -1
        path.append((x, y))
    while y != ey:
        y += 1 if ey > y else -1
        path.append((x, y))
    return path


def _png_chunks(data: bytes):
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("PNG_INVALID_SIGNATURE")
    pos = 8
    saw_iend = False
    while pos < len(data):
        if pos + 12 > len(data):
            raise ValueError("PNG_TRUNCATED_CHUNK")
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        end = pos + 8 + length
        if end + 4 > len(data):
            raise ValueError("PNG_TRUNCATED_CHUNK")
        payload = data[pos + 8:end]
        crc = struct.unpack(">I", data[end:end + 4])[0]
        if zlib.crc32(kind + payload) & 0xffffffff != crc:
            raise ValueError("PNG_CRC_MISMATCH")
        pos = end + 4
        if saw_iend:
            raise ValueError("PNG_TRAILING_DATA")
        if kind == b"IEND":
            if length != 0:
                raise ValueError("PNG_INVALID_IEND")
            saw_iend = True
            if pos != len(data):
                raise ValueError("PNG_TRAILING_DATA")
            yield kind, payload
            break
        yield kind, payload
    if not saw_iend:
        raise ValueError("PNG_MISSING_IEND")


def decode_png_rgb(data: bytes) -> tuple[int, int, list[tuple[int, int, int]]]:
    """Decode non-interlaced 8-bit RGB/RGBA/grayscale PNG using only stdlib."""
    width = height = color_type = bit_depth = interlace = None
    compressed = bytearray()
    for kind, payload in _png_chunks(data):
        if kind == b"IHDR":
            if len(payload) != 13:
                raise ValueError("PNG_INVALID_IHDR")
            width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(">IIBBBBB", payload)
            if compression != 0 or filtering != 0 or bit_depth != 8 or interlace != 0:
                raise ValueError("PNG_UNSUPPORTED_FORMAT")
            if color_type not in (0, 2, 4, 6):
                raise ValueError("PNG_UNSUPPORTED_COLOR_TYPE")
        elif kind == b"IDAT":
            compressed.extend(payload)
    if not width or not height:
        raise ValueError("PNG_MISSING_IHDR")
    channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
    stride = width * channels
    if not compressed:
        raise ValueError("PNG_MISSING_IDAT")
    try:
        raw = zlib.decompress(bytes(compressed))
    except zlib.error as exc:
        raise ValueError("PNG_DECOMPRESSION_FAILED") from exc
    if len(raw) != height * (stride + 1):
        raise ValueError("PNG_DECOMPRESSED_SIZE_MISMATCH")
    rows: list[bytearray] = []
    offset = 0
    for _ in range(height):
        filt = raw[offset]
        scan = bytearray(raw[offset + 1:offset + 1 + stride])
        offset += stride + 1
        prev = rows[-1] if rows else bytearray(stride)
        for i in range(stride):
            left = scan[i - channels] if i >= channels else 0
            up = prev[i]
            upper_left = prev[i - channels] if i >= channels else 0
            if filt == 1:
                scan[i] = (scan[i] + left) & 255
            elif filt == 2:
                scan[i] = (scan[i] + up) & 255
            elif filt == 3:
                scan[i] = (scan[i] + (left + up) // 2) & 255
            elif filt == 4:
                p = left + up - upper_left
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - upper_left)
                predictor = left if pa <= pb and pa <= pc else up if pb <= pc else upper_left
                scan[i] = (scan[i] + predictor) & 255
            elif filt != 0:
                raise ValueError("PNG_UNKNOWN_FILTER")
        rows.append(scan)
    pixels = []
    for row in rows:
        for x in range(width):
            p = x * channels
            if color_type in (0, 4):
                r = g = b = row[p]
            else:
                r, g, b = row[p:p + 3]
            pixels.append((r, g, b))
    return width, height, pixels


def decode_image_rgb(data: bytes) -> tuple[int, int, list[tuple[int, int, int]]]:
    """Decode supported PNG with stdlib or JPEG with the pinned Pillow dependency."""
    if data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
        return decode_png_rgb(data)
    if data.startswith(b"\\xff\\xd8"):
        try:
            from io import BytesIO
            from PIL import Image
        except ImportError as exc:
            raise ValueError("JPEG_SUPPORT_REQUIRES_PINNED_PILLOW_DEPENDENCY") from exc
        try:
            with Image.open(BytesIO(data)) as image:
                image = image.convert("RGB")
                width, height = image.size
                return width, height, list(image.getdata())
        except Exception as exc:
            raise ValueError("JPEG_DECODE_FAILED") from exc
    raise ValueError("UNSUPPORTED_IMAGE_SIGNATURE")


def image_patch_features(data: bytes, tile_size: int = 16):
    width, height, pixels = decode_image_rgb(data)
    features = []
    for y0 in range(0, height, tile_size):
        for x0 in range(0, width, tile_size):
            values = []
            edge = 0
            for y in range(y0, min(height, y0 + tile_size)):
                for x in range(x0, min(width, x0 + tile_size)):
                    r, g, b = pixels[y * width + x]
                    values.append((r, g, b))
                    if x > x0:
                        pr, pg, pb = pixels[y * width + x - 1]
                        edge += abs(r - pr) + abs(g - pg) + abs(b - pb)
                    if y > y0:
                        pr, pg, pb = pixels[(y - 1) * width + x]
                        edge += abs(r - pr) + abs(g - pg) + abs(b - pb)
            count = max(1, len(values))
            means = [sum(p[i] for p in values) // count for i in range(3)]
            luminance = (299 * means[0] + 587 * means[1] + 114 * means[2]) // 1000
            features.append((luminance, means[0], means[1], means[2], edge // count))
    return width, height, features


def _layout_maps(entity_ids: list[str], natural_image: bytes | None, seed: int = 6042026):
    n = len(entity_ids)
    width, height = _grid_shape(n)
    cells = [(x, y) for y in range(height) for x in range(width)]
    started = time.perf_counter_ns()
    synthetic = {eid: cells[i] for i, eid in enumerate(entity_ids)}
    synthetic_ns = time.perf_counter_ns() - started
    started = time.perf_counter_ns()
    shuffled = list(cells)
    random.Random(seed).shuffle(shuffled)
    random_map = {eid: shuffled[i] for i, eid in enumerate(entity_ids)}
    random_ns = time.perf_counter_ns() - started
    natural_map = natural_meta = None
    natural_ns = 0
    if natural_image is not None:
        started = time.perf_counter_ns()
        iw, ih, features = image_patch_features(natural_image)
        if len(features) < n:
            raise ValueError(f"NATURAL_IMAGE_TOO_FEW_PATCHES:{len(features)}<{n}")
        tile_width = math.ceil(iw / 16)
        ranked = sorted(range(len(features)), key=lambda i: (features[i], i))[:n]
        natural_map = {eid: (ranked[i] % tile_width, ranked[i] // tile_width) for i, eid in enumerate(entity_ids)}
        natural_meta = {
            "image_width": iw, "image_height": ih, "tile_size": 16,
            "patch_count": len(features), "selected_patch_count": n,
            "feature_definition": "integer mean RGB, derived luminance, and mean within-tile RGB edge difference; lexicographic rank",
            "mapping_policy": "entity IDs sorted lexically; assigned to the n lexicographically lowest patch-feature tuples; no semantic image recognition"
        }
        natural_ns = time.perf_counter_ns() - started
    return synthetic, random_map, natural_map, natural_meta, {
        "synthetic_canvas": synthetic_ns, "random_address": random_ns, "natural_image": natural_ns
    }


def _build_knowledge_forest(positions: dict[str, tuple[int, int]]):
    """Build a deterministic quadtree over occupied spatial cells."""
    if not positions:
        return {"children": {}, "entities": []}, {}, 0, 0, 0
    max_x = max(x for x, _ in positions.values())
    max_y = max(y for _, y in positions.values())
    side = 1
    while side <= max(max_x, max_y):
        side *= 2
    depth = int(math.log2(side))
    root = {"children": {}, "entities": []}
    paths = {}
    for entity_id, (x, y) in sorted(positions.items()):
        path = tuple((((y >> bit) & 1) << 1) | ((x >> bit) & 1) for bit in range(depth - 1, -1, -1))
        paths[entity_id] = path
        node = root
        for quadrant in path:
            node = node["children"].setdefault(str(quadrant), {"children": {}, "entities": []})
        node["entities"].append(entity_id)
    node_count = 0
    stack = [root]
    while stack:
        node = stack.pop()
        node_count += 1
        stack.extend(node["children"].values())
    return root, paths, depth, node_count, side


def _forest_lookup(forest: dict, path: tuple[int, ...], entity_id: str) -> int:
    node = forest
    visited = 1
    for quadrant in path:
        node = node["children"].get(str(quadrant))
        visited += 1
        if node is None:
            return visited
    return visited


def _evaluate_strategy(strategy: str, queries: list[dict], claims: list[dict], maps: dict,
                       natural_image: bytes | None, repeats: int, layout_times: dict):
    build_started = time.perf_counter_ns()
    claims_by_id = {c["claim_id"]: c for c in claims}
    index = None
    adjacency = None
    if strategy in ("numeric_id", "synthetic_canvas", "random_address", "natural_image",
                    "synthetic_forest", "random_forest", "natural_forest"):
        index = defaultdict(list)
        for claim in claims:
            key = (claim["source_entity"], claim["predicate_id"], claim["target_entity"])
            index[key].append(claim["claim_id"])
    if strategy == "knowledge_graph":
        adjacency = defaultdict(list)
        for claim in claims:
            adjacency[claim["source_entity"]].append(claim)
    spatial_index = None
    positions = {
        "synthetic_canvas": maps["synthetic"], "random_address": maps["random"],
        "natural_image": maps["natural"], "synthetic_forest": maps["synthetic"],
        "random_forest": maps["random"], "natural_forest": maps["natural"]
    }.get(strategy)
    forest = paths = forest_meta = None
    if strategy.endswith("_forest"):
        forest, paths, depth, node_count, side = _build_knowledge_forest(positions)
        forest_meta = {"depth": depth, "node_count": node_count, "side_length": side}
    if positions is not None and strategy not in ("numeric_id",):
        spatial_index = defaultdict(list)
        for claim in claims:
            source_pos = positions.get(claim["source_entity"])
            target_pos = positions.get(claim["target_entity"])
            if source_pos is not None and target_pos is not None:
                spatial_index[(source_pos, claim["predicate_id"], target_pos)].append(claim)
    index_build_ns = time.perf_counter_ns() - build_started
    width, height = _grid_shape(len(maps["synthetic"]))
    storage_obj = {
        "numeric_id_order": {c["claim_id"]: i for i, c in enumerate(claims)} if strategy == "numeric_id" else None,
        "graph_adjacency": {
            k: [{"predicate": x["predicate_id"], "target": x["target_entity"], "claim_id": x["claim_id"]} for x in v]
            for k, v in adjacency.items()
        } if adjacency is not None else None,
        "entity_positions": positions,
        "knowledge_forest": forest,
        "query_index": [
            {"source": k[0], "predicate": k[1], "target": k[2], "claim_id": v}
            for k, v in sorted(index.items())
        ] if index is not None else None
    }
    storage_bytes = len(_canonical_json_bytes(storage_obj))
    if strategy in ("synthetic_canvas", "random_address"):
        storage_bytes += width * height
    if strategy in ("natural_image", "natural_forest") and natural_image is not None:
        storage_bytes += len(natural_image)
    elapsed_samples, results = [], []
    for _ in range(repeats):
        started = time.perf_counter_ns()
        run_results = []
        for query in queries:
            source, predicate, target = query["key"]
            if strategy == "numeric_id":
                candidates = index.get((source, predicate, target), [])
                found, operations = (candidates[0] if len(candidates) == 1 else candidates or None), 1
            elif strategy == "knowledge_graph":
                found, operations = None, 0
                for edge in adjacency.get(source, []):
                    operations += 1
                    if edge["predicate_id"] == predicate and edge["target_entity"] == target:
                        if found is None:
                            found = []
                        found.append(edge["claim_id"])
                if isinstance(found, list) and len(found) == 1:
                    found = found[0]
            elif strategy.endswith("_forest"):
                found, operations = None, 0
                if source in paths and target in paths:
                    operations = _forest_lookup(forest, paths[source], source)
                    operations += _forest_lookup(forest, paths[target], target)
                    candidates = spatial_index.get((positions[source], predicate, positions[target]), [])
                    pairs = {(c["source_entity"], c["target_entity"]) for c in candidates}
                    if len(pairs) == 1 and pairs == {(source, target)}:
                        found = [c["claim_id"] for c in candidates]
                        if len(found) == 1: found = found[0]
            else:
                found, operations = None, 0
                if source in positions and target in positions:
                    operations = len(_manhattan_path(positions[source], positions[target]))
                    candidates = spatial_index.get((positions[source], predicate, positions[target]), [])
                    pairs = {(c["source_entity"], c["target_entity"]) for c in candidates}
                    if len(pairs) == 1 and pairs == {(source, target)}:
                        found = [c["claim_id"] for c in candidates]
                        if len(found) == 1: found = found[0]
            if isinstance(found, list):
                evidence_ids = {claim_id: [e["evidence_id"] for e in claims_by_id[claim_id]["evidence"]]
                                for claim_id in found if claim_id in claims_by_id}
            else:
                evidence_ids = [e["evidence_id"] for e in claims_by_id[found]["evidence"]] if found in claims_by_id else []
            run_results.append((query, found, evidence_ids, operations))
        elapsed_samples.append(time.perf_counter_ns() - started)
        results = run_results
    def matches_expected(query, found, evidence):
        # Ambiguous multi-claim results are not exact retrieval successes.
        # The benchmark requires one exact claim and precisely its evidence IDs.
        if isinstance(found, list):
            return False
        return found == query["expected_claim_id"] and evidence == query["expected_evidence_ids"]
    correct = sum(matches_expected(q, found, evidence) for q, found, evidence, _ in results)
    positives = [x for x in results if x[0]["kind"] == "positive"]
    negatives = [x for x in results if x[0]["kind"] == "negative"]
    return {
        "strategy": strategy, "query_count": len(queries), "correct": correct,
        "ambiguous_query_count": sum(isinstance(found, list) and len(found) > 1 for _, found, _, _ in results),
        "accuracy": correct / len(queries) if queries else None,
        "positive_recall": sum(matches_expected(q, f, e) for q, f, e, _ in positives) / len(positives) if positives else None,
        "negative_specificity": sum(f is None or f == [] for _, f, _, _ in negatives) / len(negatives) if negatives else None,
        "mean_navigation_operations": statistics.mean(x[3] for x in results) if results else 0,
        "median_navigation_operations": statistics.median(x[3] for x in results) if results else 0,
        "mean_query_time_ns": statistics.mean(elapsed_samples) / max(1, len(queries)) if elapsed_samples else None,
        "timing_repeats": repeats, "serialized_index_bytes": storage_bytes,
        "index_construction_time_ns": index_build_ns,
        "layout_construction_time_ns": layout_times.get(strategy, 0),
        "hierarchy": forest_meta,
        "returned_claim_ids": [claim_id for _, found, _, _ in results
                               for claim_id in (found if isinstance(found, list) else [found])],
        "returned_evidence_ids": [sum(evidence.values(), []) if isinstance(evidence, dict) else evidence
                                  for _, _, evidence, _ in results]
    }

def run_benchmark(capsule_paths: list[Path], natural_image_path: Path | None = None, repeats: int = 25) -> dict:
    if repeats < 1:
        raise ValueError("REPEATS_MUST_BE_POSITIVE")
    claims, entities = load_claims(capsule_paths)
    if not claims:
        raise ValueError("NO_SUPPORTED_TWO_ENTITY_CLAIMS")
    queries = make_queries(claims, entities)
    image_bytes = natural_image_path.read_bytes() if natural_image_path else None
    synthetic_map, random_map, natural_map, natural_meta, layout_times = _layout_maps(sorted(entities), image_bytes)
    strategies = ["numeric_id", "knowledge_graph", "synthetic_canvas", "random_address",
                  "synthetic_forest", "random_forest"]
    if natural_map is not None:
        strategies.extend(["natural_image", "natural_forest"])
    maps = {"synthetic": synthetic_map, "random": random_map, "natural": natural_map}
    results = [_evaluate_strategy(s, queries, claims, maps, image_bytes, repeats, layout_times) for s in strategies]
    return {
        "phase": "Phase_6",
        "experiment": "AUTOMATED_KNOWLEDGE_RETRIEVAL_ADDRESS_SPACE_COMPARISON",
        "status": "NATURAL_IMAGE_MEASURED" if natural_map is not None else "PARTIAL_NATURAL_IMAGE_INPUT_REQUIRED",
        "evaluation_mode": "MACHINE_ONLY_DETERMINISTIC_RETRIEVAL_AGENT",
        "source_capsules": [{"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in capsule_paths],
        "corpus": {
            "claim_count": len(claims), "entity_count": len(entities), "query_count": len(queries),
            "positive_queries": sum(q["kind"] == "positive" for q in queries),
            "negative_queries": sum(q["kind"] == "negative" for q in queries)
        },
        "query_contract": "Exact structured (source_entity_id, predicate_id, target_entity_id) queries; success requires the exact claim and linked evidence IDs; no natural-language parsing or semantic inference.",
        "cost_accounting": "Per-strategy serialized index/address-map size is reported; the common source capsules are excluded from each strategy. Natural-image cost additionally includes the complete supplied PNG file. Index and layout construction times are separately reported.",
        "strategies": results,
        "natural_image": {
            "status": "MEASURED" if natural_meta else "NOT_RUN_NO_NATURAL_IMAGE_INPUT",
            "metadata": natural_meta,
            "image_sha256": hashlib.sha256(image_bytes).hexdigest() if image_bytes else None,
            "limitations": [
                "image pixels supply address-space features only; they are not semantically decoded",
                "entity-to-patch assignment is deterministic but non-semantic",
                "PNG input must be non-interlaced 8-bit RGB/RGBA/grayscale; JPEG input is decoded as RGB with pinned Pillow"
            ]
        },
        "interpretation": "This measures deterministic machine retrieval over exact structured queries. It does not measure human usability, natural-language understanding, factual truth, semantic image recognition, lossless text compression, or generalization beyond the supplied capsules.",
        "visual_carrier_connection": "Natural-image patch statistics are used as an address layout for linked knowledge records. The experiment tests whether this image-derived spatial address space improves machine retrieval over a synthetic grid, graph traversal, numeric lookup, and seeded random layout; it does not claim that image pixels encode claim meaning."
    }
