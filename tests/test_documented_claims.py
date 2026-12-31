from __future__ import annotations

import copy
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in (
    "Phase_1",
    "Phase_2",
    "Phase_3",
    "Phase_4",
    "Phase_5",
    "Phase_6",
):
    sys.path.insert(0, str(ROOT / folder))

from acquisition import (  # noqa: E402
    acquire,
    verify_text_provenance,
    write_outputs,
)
from independent_decoder import decode_pbm  # noqa: E402
from knowledge_capsule import ValidationError, validate_capsule  # noqa: E402
from pattern_discovery import (  # noqa: E402
    PatternError,
    byte_pair_grammar,
    byte_pair_grammar_decode,
    canonical_bytes as pattern_canonical_bytes,
    decode_claims,
    discover_patterns,
    encode_claims,
)
from provenance import (  # noqa: E402
    ProvenanceError,
    build_provenance,
    verify_provenance,
)
from retrieval_benchmark import _evaluate_strategy  # noqa: E402
from structured_import import (  # noqa: E402
    StructuredImportError,
    acquire_structured,
    verify_structured_provenance,
    write_structured_outputs,
)
from visual_language import MAGIC, encode_capsule  # noqa: E402


STRUCTURED_SOURCE = ROOT / "Phase_3/fixtures/structured_source.json"
TEXT_SPEC = json.loads((ROOT / "Phase_3/fixtures/acquisition_spec.json").read_text())


def _put_png_chunk(kind: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    )


def _claim(claim_id: str, subject: str, target: str) -> dict:
    return {
        "id": claim_id,
        "record_type": "CLAIM",
        "predicate_ref": "PRED-REL",
        "arguments": [
            {
                "role": "subject",
                "ordinal": 0,
                "value": {
                    "type": "reference",
                    "target_namespace": "ENTITY",
                    "target_id": subject,
                },
            },
            {
                "role": "object",
                "ordinal": 1,
                "value": {
                    "type": "reference",
                    "target_namespace": "ENTITY",
                    "target_id": target,
                },
            },
        ],
        "context_ref": "CTX-1",
        "evidence_refs": ["EVD-" + claim_id],
        "qualifiers": [],
        "polarity": {
            "state": "present",
            "value": {"type": "polarity", "value": "positive"},
        },
        "modality": {"state": "unknown"},
    }


class DocumentedClaimsStressTests(unittest.TestCase):
    def test_schema_rejects_duplicate_record_identity(self):
        capsule, _, _ = acquire_structured(STRUCTURED_SOURCE.read_bytes())
        capsule["records"]["entities"].append(
            copy.deepcopy(capsule["records"]["entities"][0])
        )
        with self.assertRaisesRegex(ValidationError, "DUPLICATE_ID"):
            validate_capsule(capsule)

    def test_structured_import_preserves_false_zero_null_and_unknown(self):
        capsule, _, _ = acquire_structured(STRUCTURED_SOURCE.read_bytes())
        self.assertTrue(validate_capsule(capsule)["valid"])
        claim = capsule["records"]["claims"][0]
        qualifiers = {row["key"]: row["value"] for row in claim["qualifiers"]}
        self.assertEqual(qualifiers["active"], {"type": "boolean", "value": False})
        self.assertEqual(qualifiers["count"], {"type": "integer", "value": 0})
        self.assertEqual(qualifiers["note"], {"type": "null"})
        self.assertEqual(capsule["records"]["claims"][1]["modality"], {"state": "unknown"})

    def test_structured_provenance_rejects_relation_tampering(self):
        raw = STRUCTURED_SOURCE.read_bytes()
        capsule, manifest, _ = acquire_structured(raw)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_structured_outputs(capsule, manifest, {}, raw, root)
            changed = copy.deepcopy(capsule)
            changed["records"]["claims"][0]["qualifiers"][0]["value"] = {
                "type": "integer",
                "value": 999,
            }
            with self.assertRaisesRegex(
                StructuredImportError, "STRUCTURED_QUALIFIER_MISMATCH"
            ):
                verify_structured_provenance(manifest, root, changed)

    def test_structured_provenance_rejects_entity_and_predicate_tampering(self):
        raw = STRUCTURED_SOURCE.read_bytes()
        capsule, manifest, _ = acquire_structured(raw)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_structured_outputs(capsule, manifest, {}, raw, root)
            changed = copy.deepcopy(capsule)
            changed["records"]["entities"][0]["label"] = "altered source label"
            changed["records"]["predicates"][0]["label"] = "altered relation label"
            with self.assertRaises(StructuredImportError):
                verify_structured_provenance(manifest, root, changed)

    def test_text_provenance_uses_utf8_offsets_and_accepts_crlf(self):
        raw = "München is located in Germany.\r\n".encode("utf-8")
        capsule, manifest, residuals, report = acquire(raw, copy.deepcopy(TEXT_SPEC))
        self.assertEqual(report["matched_statements"], 1)
        self.assertEqual(residuals, [])
        locator = manifest["excerpt_locators"][0]
        self.assertEqual(locator["byte_start"], 0)
        self.assertEqual(locator["byte_end"], len(raw) - 2)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_outputs(capsule, manifest, residuals, report, raw, root)
            result = verify_text_provenance(manifest, root, capsule)
        self.assertEqual(result["excerpt_spans_verified"], 1)

    def test_text_extractor_abstains_on_case_or_punctuation_variants(self):
        raw = (
            b"lingen is located in Germany.\n"
            b"Lingen is located in Germany!\n"
        )
        capsule, _, residuals, report = acquire(raw, copy.deepcopy(TEXT_SPEC))
        self.assertEqual(report["matched_statements"], 0)
        self.assertEqual([row["classification"] for row in residuals], ["unmatched", "unmatched"])
        self.assertEqual(capsule["records"]["claims"], [])

    def test_text_extractor_keeps_overlapping_rules_ambiguous(self):
        spec = copy.deepcopy(TEXT_SPEC)
        extra = copy.deepcopy(spec["rules"][0])
        extra["rule_id"] = "RULE-ALSO-LOCATED"
        extra["predicate_id"] = "PRED-ALSO-LOCATED"
        spec["rules"].append(extra)
        capsule, _, residuals, report = acquire(
            b"Lingen is located in Germany.\n", spec
        )
        self.assertEqual(report["matched_statements"], 0)
        self.assertEqual(residuals[0]["classification"], "ambiguous")
        self.assertEqual(capsule["records"]["claims"], [])

    def test_phase2_rejects_canonical_projection_tampering(self):
        source = json.loads((ROOT / "Phase_2/fixtures/source_identity.json").read_text())
        raw = (ROOT / "Phase_2/fixtures/source_record.json").read_bytes()
        mappings = [
            {
                "mapping_id": "FIELD-NAME",
                "source_id": source["id"],
                "source_pointer": "/record/name",
                "canonical_pointer": "/name",
            }
        ]
        manifest, snapshots = build_provenance([source], {source["id"]: raw}, mappings)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative, data in snapshots.items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            with self.assertRaisesRegex(ProvenanceError, "CANONICAL_FIELD_MISMATCH"):
                verify_provenance(
                    manifest, root, canonical_projection={"name": "tampered"}
                )

    def test_phase2_rejects_invalid_json_pointer_array_index(self):
        with self.assertRaises(ProvenanceError):
            from provenance import pointer_get

            pointer_get({"rows": ["first"]}, "/rows/01")

    def test_pattern_codec_reconstructs_unseen_slots_exactly(self):
        training = [
            _claim("CLM-1", "ENT-A", "ENT-B"),
            _claim("CLM-2", "ENT-C", "ENT-D"),
        ]
        held_out = _claim("CLM-3", "ENT-E", "ENT-F")
        model = discover_patterns(training)
        bundle = encode_claims([held_out], model)
        self.assertEqual(
            [pattern_canonical_bytes(row) for row in decode_claims(bundle)],
            [pattern_canonical_bytes(held_out)],
        )

    def test_pattern_codec_rejects_unreconciled_model_mutation(self):
        claims = [
            _claim("CLM-1", "ENT-A", "ENT-B"),
            _claim("CLM-2", "ENT-C", "ENT-D"),
        ]
        bundle = encode_claims(claims, discover_patterns(claims))
        bundle["model"]["patterns"][0]["training_frequency"] += 1
        with self.assertRaisesRegex(PatternError, "MODEL_HASH_MISMATCH"):
            decode_claims(bundle)

    def test_byte_pair_grammar_round_trips_full_byte_alphabet(self):
        source = bytes(range(256)) * 2 + b"\x00\xff" * 50
        model, payload = byte_pair_grammar(source)
        self.assertEqual(byte_pair_grammar_decode(model, payload), source)

    def test_byte_pair_grammar_rejects_truncated_varint(self):
        with self.assertRaisesRegex(PatternError, "TRUNCATED_VARINT"):
            byte_pair_grammar_decode(
                b'{"encoding":"varint","format":"KC-BYTE-PAIR-GRAMMAR","rules":[]}', b"\x80"
            )

    def test_pbm_carrier_round_trips_structured_capsule_independently(self):
        capsule, _, _ = acquire_structured(STRUCTURED_SOURCE.read_bytes())
        encoded = encode_capsule(capsule)
        decoded = decode_pbm(encoded)
        self.assertEqual(decoded, capsule)

    def test_pbm_decoder_rejects_truncation_and_trailing_raster(self):
        capsule, _, _ = acquire_structured(STRUCTURED_SOURCE.read_bytes())
        encoded = encode_capsule(capsule)
        with self.assertRaises(ValueError):
            decode_pbm(encoded[:-1])
        with self.assertRaises(ValueError):
            decode_pbm(encoded + b"\x00")

    def test_pbm_decoder_rejects_duplicate_json_record_keys(self):
        capsule, _, _ = acquire_structured(STRUCTURED_SOURCE.read_bytes())
        encoded = encode_capsule(capsule)
        stream = encoded.split(b"\n", 2)[2]
        position = len(MAGIC)
        grammar_length = int.from_bytes(stream[position : position + 4], "big")
        position += 4 + grammar_length
        envelope_length = int.from_bytes(stream[position : position + 4], "big")
        position += 4 + envelope_length + 4 + 8
        record_length = int.from_bytes(stream[position : position + 4], "big")
        record_start = position + 4
        record_end = record_start + record_length
        original = stream[record_start:record_end]
        malformed = original.replace(
            b'"record_type":"SOURCE"',
            b'"record_type":"BOGUS","record_type":"SOURCE"',
            1,
        )
        self.assertNotEqual(original, malformed)
        stream = (
            stream[:position]
            + len(malformed).to_bytes(4, "big")
            + malformed
            + stream[record_end:]
        )
        corrupted = b"P4\n8 " + str(len(stream)).encode("ascii") + b"\n" + stream
        with self.assertRaises(ValueError):
            decode_pbm(corrupted)

    def test_png_decoder_rejects_corrupted_chunk_crc(self):
        signature = b"\x89PNG\r\n\x1a\n"
        ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
        idat = zlib.compress(b"\x00\x10\x20\x30")
        png = (
            signature
            + _put_png_chunk(b"IHDR", ihdr)
            + _put_png_chunk(b"IDAT", idat)
            + _put_png_chunk(b"IEND", b"")
        )
        broken = png[:-1] + bytes([png[-1] ^ 1])
        from retrieval_benchmark import decode_png_rgb

        with self.assertRaisesRegex(ValueError, "PNG_CRC_MISMATCH"):
            decode_png_rgb(broken)

    def test_png_decoder_rejects_missing_end_chunk(self):
        signature = b"\x89PNG\r\n\x1a\n"
        ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
        idat = zlib.compress(b"\x00\x10\x20\x30")
        truncated = signature + _put_png_chunk(b"IHDR", ihdr) + _put_png_chunk(b"IDAT", idat)
        from retrieval_benchmark import decode_png_rgb

        with self.assertRaises(ValueError):
            decode_png_rgb(truncated)

    def test_retrieval_keeps_distinct_claims_with_identical_query_keys(self):
        first = {
            "claim_id": "CLM-1",
            "source_entity": "ENT-A",
            "target_entity": "ENT-B",
            "predicate_id": "PRED-REL",
            "evidence": [{"evidence_id": "EVD-1"}],
        }
        second = {
            "claim_id": "CLM-2",
            "source_entity": "ENT-A",
            "target_entity": "ENT-B",
            "predicate_id": "PRED-REL",
            "evidence": [{"evidence_id": "EVD-2"}],
        }
        queries = [
            {
                "key": ("ENT-A", "PRED-REL", "ENT-B"),
                "expected_claim_id": "CLM-1",
                "expected_evidence_ids": ["EVD-1"],
                "kind": "positive",
            },
            {
                "key": ("ENT-A", "PRED-REL", "ENT-B"),
                "expected_claim_id": "CLM-2",
                "expected_evidence_ids": ["EVD-2"],
                "kind": "positive",
            },
        ]
        result = _evaluate_strategy(
            "numeric_id",
            queries,
            [first, second],
            {
                "synthetic": {"ENT-A": (0, 0), "ENT-B": (1, 0)},
                "random": {"ENT-A": (0, 0), "ENT-B": (1, 0)},
                "natural": None,
            },
            None,
            1,
            {},
        )
        self.assertEqual(result["correct"], 0)
        self.assertEqual(result["ambiguous_query_count"], 2)
        self.assertEqual(result["returned_claim_ids"], ["CLM-1", "CLM-2", "CLM-1", "CLM-2"])


if __name__ == "__main__":
    unittest.main()
