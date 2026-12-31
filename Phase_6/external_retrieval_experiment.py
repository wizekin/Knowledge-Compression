from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from retrieval_benchmark import run_benchmark, decode_image_rgb

WIKIDATA_ENDPOINT = "https://query-next.wikidata.org/sparql"
SPARQL = """
SELECT ?subject ?subjectLabel ?property ?propertyLabel ?object ?objectLabel WHERE {
  VALUES ?p { wdt:P36 wdt:P30 wdt:P37 wdt:P38 }
  ?subject wdt:P31 wd:Q6256; ?p ?object.
  ?property wikibase:directClaim ?p.
  FILTER(isIRI(?object))
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
ORDER BY ?subject ?p ?object
LIMIT 1200
"""
IMAGE_URL = "https://assets.science.nasa.gov/dynamicimage/assets/science/psd/solar/2023/09/a/as08-14-2383-1.jpg"
IMAGE_PAGE = "https://science.nasa.gov/resource/apollo-8s-iconic-earthrise/"
IMAGE_LICENSE = "NASA media usage policy; NASA content generally not copyrighted (verify page-specific third-party notices)"
IMAGE_ATTRIBUTION = "NASA/Bill Anders, Apollo 8 Earthrise (AS08-14-2383), December 24, 1968."
IMAGE_LICENSE_URL = "https://www.nasa.gov/nasa-brand-center/images-and-media/"


EXTERNAL_CACHE = Path(__file__).resolve().parent / ".external_cache"


def _retry_delay(error: HTTPError, attempt: int) -> float:
    """Return a bounded delay, preferring the server's Retry-After instruction."""
    value = error.headers.get("Retry-After") if error.headers else None
    if value:
        try:
            return min(120.0, max(0.0, float(value)))
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(value)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=timezone.utc)
                return min(120.0, max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds()))
            except (TypeError, ValueError, OverflowError):
                pass
    return min(60.0, 2.0 ** attempt)


def fetch_bytes(url: str, accept: str = "*/*", cache_dir: Path | None = None,
                retries: int = 5) -> bytes:
    """Fetch and cache external bytes, retrying rate limits and transient server errors."""
    if retries < 0:
        raise ValueError("RETRIES_MUST_NOT_BE_NEGATIVE")
    cache = Path(cache_dir) if cache_dir is not None else EXTERNAL_CACHE
    cache.mkdir(parents=True, exist_ok=True)
    cache_file = cache / (hashlib.sha256(url.encode("utf-8")).hexdigest() + ".bin")
    if cache_file.is_file():
        return cache_file.read_bytes()

    request = Request(url, headers={
        "User-Agent": "KnowledgeCompressionResearch/1.0 (reproducible research; contact via GitHub repository)",
        "Accept": accept,
    })
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=90) as response:
                data = response.read()
            if not data:
                raise ValueError("EMPTY_EXTERNAL_RESPONSE:" + url)
            temporary = cache_file.with_suffix(".tmp")
            temporary.write_bytes(data)
            temporary.replace(cache_file)
            return data
        except HTTPError as error:
            transient = error.code == 429 or 500 <= error.code <= 599
            if not transient or attempt >= retries:
                raise
            delay = _retry_delay(error, attempt)
            print(f"External source returned HTTP {error.code}; retry {attempt + 1}/{retries} in {delay:g}s.")
            time.sleep(delay)
    raise RuntimeError("EXTERNAL_FETCH_RETRIES_EXHAUSTED")


def qid(uri: str) -> str:
    value = uri.rsplit("/", 1)[-1]
    if not value.startswith("Q") or not value[1:].isdigit():
        raise ValueError("NON_WIKIDATA_ENTITY_URI:" + uri)
    return value


def build_capsule(sparql_document: bytes) -> tuple[dict, dict]:
    payload = json.loads(sparql_document)
    bindings = payload.get("results", {}).get("bindings", [])
    if not bindings:
        raise ValueError("WIKIDATA_QUERY_RETURNED_NO_ROWS")
    entities: dict[str, str] = {}
    predicates: dict[str, str] = {}
    triples = set()
    evidence_rows = []
    for row in bindings:
        source = qid(row["subject"]["value"])
        target = qid(row["object"]["value"])
        prop_uri = row["property"]["value"]
        predicate = prop_uri.rsplit("/", 1)[-1]
        if not predicate.startswith("P") or not predicate[1:].isdigit():
            raise ValueError("NON_WIKIDATA_PROPERTY_URI:" + prop_uri)
        entities[source] = row["subjectLabel"]["value"]
        entities[target] = row["objectLabel"]["value"]
        predicates[predicate] = row["propertyLabel"]["value"]
        triples.add((source, predicate, target))
        evidence_rows.append(row)
    triples = sorted(triples)
    source_id = "SRC-WIKIDATA-COUNTRIES"
    context_id = "CTX-WIKIDATA-COUNTRIES"
    snapshot_hash = hashlib.sha256(sparql_document).hexdigest()
    claims, evidence, excerpts = [], [], []
    for i, (source, predicate, target) in enumerate(triples, 1):
        claim_id, evidence_id, excerpt_id = f"CLM-WD-{i:05d}", f"EVD-WD-{i:05d}", f"EXC-WD-{i:05d}"
        row_text = json.dumps({
            "subject": source, "subject_label": entities[source],
            "property": predicate, "property_label": predicates[predicate],
            "object": target, "object_label": entities[target],
            "source": "Wikidata Query Service result row"
        }, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        claims.append({
            "id": claim_id, "record_type": "CLAIM", "predicate_ref": predicate,
            "context_ref": context_id, "evidence_refs": [evidence_id],
            "arguments": [
                {"ordinal": 0, "role": "subject", "value": {"type": "reference", "target_namespace": "ENTITY", "target_id": source}},
                {"ordinal": 1, "role": "object", "value": {"type": "reference", "target_namespace": "ENTITY", "target_id": target}}
            ]
        })
        evidence.append({"id": evidence_id, "record_type": "EVIDENCE", "excerpt_ref": excerpt_id, "source_id": source_id, "stance": "reports"})
        excerpts.append({
            "id": excerpt_id, "record_type": "EXCERPT", "source_id": source_id,
            "text": row_text, "sha256": hashlib.sha256(row_text.encode("utf-8")).hexdigest(),
            "source_pointer": f"/results/bindings/triple/{i - 1}"
        })
    capsule = {
        "format": "KC-KNOWLEDGE-CAPSULE", "schema_version": "1.0.0",
        "metadata": {
            "acquisition_method": "direct_wikidata_sparql_result_import",
            "acquisition_version": "1.0.0",
            "semantic_interpretation": "Wikidata direct-property statements imported without independent factual adjudication",
            "source_encoding": "UTF-8"
        },
        "records": {
            "sources": [{
                "id": source_id, "record_type": "SOURCE", "capture_kind": "complete_sparql_response",
                "capture_scope": "Exact Wikidata Query Service JSON response bytes",
                "identity": {"state": "declared", "value": WIKIDATA_ENDPOINT},
                "snapshot_sha256": snapshot_hash, "snapshot_size_bytes": len(sparql_document)
            }],
            "contexts": [{"id": context_id, "record_type": "CONTEXT", "source_refs": [source_id], "claim_refs": [c["id"] for c in claims]}],
            "entities": [{"id": eid, "label": label, "record_type": "ENTITY", "entity_type": "wikidata_item"} for eid, label in sorted(entities.items())],
            "predicates": [{"id": pid, "label": label, "record_type": "PREDICATE", "ordered_roles": ["subject", "object"]} for pid, label in sorted(predicates.items())],
            "claims": claims, "evidence": evidence, "excerpts": excerpts,
            "patterns": [], "visual_bindings": []
        }
    }
    stats = {
        "wikidata_result_rows": len(bindings), "unique_claims": len(claims),
        "unique_entities": len(entities), "unique_predicates": len(predicates),
        "raw_response_bytes": len(sparql_document), "raw_response_sha256": snapshot_hash,
        "query_endpoint": WIKIDATA_ENDPOINT, "query": "SELECT country direct statements for P36/P30/P37/P38; LIMIT 1200",
        "deduplication": "Exact (subject QID, property PID, object QID) triples deduplicated before claim construction."
    }
    return capsule, stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Phase 6 with a sourced Wikidata corpus and NASA-credited natural photograph.")
    parser.add_argument("--repeats", type=int, default=25)
    args = parser.parse_args()
    if args.repeats < 1:
        raise SystemExit("REPEATS_MUST_BE_POSITIVE")
    query_url = WIKIDATA_ENDPOINT + "?" + urlencode({"query": SPARQL, "format": "json"})
    print("Fetching independent source corpus from Wikidata Query Service...")
    try:
        source_bytes = fetch_bytes(query_url, "application/sparql-results+json")
        capsule, corpus_meta = build_capsule(source_bytes)
        if corpus_meta["unique_claims"] < 100:
            raise SystemExit(f"CORPUS_TOO_SMALL_FOR_FOLLOWUP:{corpus_meta['unique_claims']}<100")
        print("Fetching NASA Apollo 8 Earthrise JPEG from the official NASA Science asset host...")
        image_bytes = fetch_bytes(IMAGE_URL, "image/jpeg")
    except HTTPError as error:
        # A public source outage/rate limit is an incomplete external experiment,
        # not a defect in the local retrieval implementation. Report it explicitly.
        out = Path("Phase_6/output/phase6_external_report.json")
        out.parent.mkdir(parents=True, exist_ok=True)
        unavailable = {
            "phase": "Phase_6",
            "experiment": "PHASE6_EXTERNAL_WIKIDATA_AND_LICENSED_NATURAL_IMAGE",
            "status": "EXTERNAL_SOURCE_UNAVAILABLE",
            "complete": False,
            "external_fetch": {
                "status": "FAILED_AFTER_RETRIES",
                "http_status": error.code,
                "reason": str(error.reason),
                "url": error.url,
                "retry_after": error.headers.get("Retry-After") if error.headers else None
            },
            "strategies": [],
            "interpretation": (
                "The external-source experiment did not run because a public source "
                "temporarily refused the request. No retrieval result is claimed. "
                "Local Phase 6 tests and the synthetic-fixture benchmark remain separate."
            )
        }
        out.write_text(json.dumps(unavailable, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(unavailable, indent=2, ensure_ascii=False))
        return
    decode_image_rgb(image_bytes)
    image_hash = hashlib.sha256(image_bytes).hexdigest()
    with tempfile.TemporaryDirectory(prefix="kc-phase6-external-") as tmp:
        root = Path(tmp)
        capsule_path = root / "wikidata_capsule.json"
        image_path = root / "earthrise.jpg"
        capsule_path.write_text(json.dumps(capsule, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        image_path.write_bytes(image_bytes)
        report = run_benchmark([capsule_path], image_path, args.repeats)
    report["experiment"] = "PHASE6_EXTERNAL_WIKIDATA_AND_LICENSED_NATURAL_IMAGE"
    report["external_corpus"] = corpus_meta
    report["natural_image"].update({
        "source_page": IMAGE_PAGE, "download_url": IMAGE_URL, "media_format": "JPEG",
        "license": IMAGE_LICENSE, "license_url": IMAGE_LICENSE_URL,
        "attribution": IMAGE_ATTRIBUTION, "image_bytes": len(image_bytes),
        "image_sha256": image_hash, "image_dimensions": list(decode_image_rgb(image_bytes)[:2])
    })
    report["interpretation"] = (
        "Machine-only exact structured-ID retrieval over a larger externally sourced Wikidata snapshot. "
        "The snapshot and Commons image are independently sourced from the earlier synthetic Phase 3 fixtures. "
        "Wikidata statements are not independently fact-checked; query correctness is not factual truth. "
        "Image pixels supply non-semantic patch addresses only. This is not semantic image recognition, "
        "natural-language retrieval, lossless text compression, or proof that visual structure carries meaning."
    )
    report["provenance_warning"] = (
        "Wikidata is one structured knowledge source, not independent multi-source corroboration. "
        "The NASA photograph is credited to NASA/Bill Anders. NASA media usage guidance applies; any page-specific third-party notices take precedence."
    )
    out = Path("Phase_6/output/phase6_external_report.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "report": str(out), "corpus": corpus_meta,
        "image": {"bytes": len(image_bytes), "sha256": image_hash, "license": IMAGE_LICENSE},
        "strategies": [
            {"strategy": x["strategy"], "accuracy": x["accuracy"],
             "mean_navigation_operations": x["mean_navigation_operations"],
             "serialized_index_bytes": x["serialized_index_bytes"]}
            for x in report["strategies"]
        ]
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
