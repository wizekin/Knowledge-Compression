"""Independent PBM P4 decoder; does not import encoder implementation."""
from __future__ import annotations
import hashlib, json, re
from knowledge_capsule import validate_capsule
MAGIC=b"KCVL5\x00\x00\x02"\nLEGACY_MAGIC=b"KCVL5\x00\x00\x01"
COLLECTIONS=(("sources","SOURCE"),("entities","ENTITY"),("predicates","PREDICATE"),("claims","CLAIM"),("evidence","EVIDENCE"),("excerpts","EXCERPT"),("contexts","CONTEXT"),("patterns","PATTERN"),("visual_bindings","VISUAL_BINDING"))
class VisualDecodeError(ValueError): pass

def _glyph(code):
    if type(code) is not int or not 1 <= code <= 9:
        raise VisualDecodeError("UNKNOWN_SYMBOL_CODE")
    cells = format(code, "09b")
    raster = bytearray([0x7E, 0x42, 0x42, 0x42, 0x42, 0x42, 0x42, 0x7E])
    for cell, bit in enumerate(cells):
        if bit == "1":
            row, col = divmod(cell, 3)
            raster[row + 2] |= 1 << (7 - (col + 2))
    return bytes(raster)


def _u32(data,pos):
    if pos+4>len(data): raise VisualDecodeError("TRUNCATED_LENGTH")
    return int.from_bytes(data[pos:pos+4],"big"),pos+4


def _json_no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise VisualDecodeError("DUPLICATE_JSON_KEY")
        result[key] = value
    return result

def _parse_canonical_json(data, code):
    try:
        value = json.loads(
            data,
            object_pairs_hook=_json_no_duplicate_keys,
            parse_constant=lambda token: (_ for _ in ()).throw(VisualDecodeError("INVALID_JSON_NUMBER")),
        )
        canonical = json.dumps(
            value, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
    except VisualDecodeError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        raise VisualDecodeError(code) from exc
    if canonical != data:
        raise VisualDecodeError("NONCANONICAL_JSON")
    return value

def decode_pbm(data:bytes)->dict:
    m=re.match(rb"P4\n8 ([1-9][0-9]*)\n",data)
    if not m: raise VisualDecodeError("INVALID_PBM_HEADER")
    height=int(m.group(1)); raster=data[m.end():]
    if len(raster)!=height: raise VisualDecodeError("PBM_RASTER_LENGTH_MISMATCH")
    if raster.startswith(MAGIC):
        if len(raster) < 32: raise VisualDecodeError("MISSING_STREAM_INTEGRITY_DIGEST")
        body, digest = raster[:-32], raster[-32:]
        if hashlib.sha256(body).digest() != digest:
            raise VisualDecodeError("STREAM_INTEGRITY_MISMATCH")
        raster = body
        expected_version = "1.1.0"
        expected_envelope_layout = "magic; grammar length+JSON; envelope length+JSON; record count; records; trailing SHA-256 of all preceding stream bytes"
        pos = len(MAGIC)
    elif raster.startswith(LEGACY_MAGIC):
        expected_version = "1.0.0"
        expected_envelope_layout = "magic; grammar length+JSON; envelope length+JSON; record count; records"
        pos = len(LEGACY_MAGIC)
    else:
        raise VisualDecodeError("INVALID_VISUAL_MAGIC")
    glen,pos=_u32(raster,pos)
    if pos+glen>len(raster): raise VisualDecodeError("TRUNCATED_GRAMMAR")
    grammar=_parse_canonical_json(raster[pos:pos+glen], "INVALID_GRAMMAR_JSON"); pos+=glen
    if not isinstance(grammar, dict) or set(grammar) != {"format", "version", "glyph_size", "carrier", "carrier_layout", "record_layout", "envelope_layout", "collection_order", "symbols"}:
        raise VisualDecodeError("INVALID_GRAMMAR_FIELDS")
    if grammar.get("format")!="KC-VISUAL-LANGUAGE" or grammar.get("version")!=expected_version or grammar.get("glyph_size")!=[8,8]: raise VisualDecodeError("UNSUPPORTED_VISUAL_GRAMMAR")
    symbols=grammar.get("symbols")
    if not isinstance(symbols, list) or any(not isinstance(item, dict) for item in symbols):
        raise VisualDecodeError("INVALID_SYMBOL_TABLE")
    expected=[{"code":i+1,"collection":name,"record_type":kind} for i,(name,kind) in enumerate(COLLECTIONS)]
    if symbols!=expected or grammar.get("collection_order")!=[name for name,_ in COLLECTIONS]:
        raise VisualDecodeError("NONCANONICAL_SYMBOL_TABLE")
    if grammar.get("carrier")!="PBM-P4" or grammar.get("carrier_layout")!="width=8; each raster row is one stream byte":
        raise VisualDecodeError("INVALID_CARRIER_LAYOUT")
    if grammar.get("record_layout")!="8 glyph rows; 4-byte big-endian JSON length; canonical UTF-8 JSON record":
        raise VisualDecodeError("INVALID_RECORD_LAYOUT")
    if grammar.get("envelope_layout")!=expected_envelope_layout:
        raise VisualDecodeError("INVALID_ENVELOPE_LAYOUT")
    sm={}
    for item in symbols:
        code=item.get("code"); pair=(item.get("collection"),item.get("record_type"))
        if not isinstance(code,int) or not 1<=code<=9 or code in sm: raise VisualDecodeError("DUPLICATE_OR_INVALID_SYMBOL")
        if pair not in COLLECTIONS: raise VisualDecodeError("INVALID_SYMBOL_TARGET")
        sm[code]=pair
    if len(set(sm.values()))!=9: raise VisualDecodeError("DUPLICATE_SYMBOL_TARGET")
    elen,pos=_u32(raster,pos)
    if pos+elen>len(raster): raise VisualDecodeError("TRUNCATED_ENVELOPE")
    envelope=_parse_canonical_json(raster[pos:pos+elen], "INVALID_ENVELOPE_JSON"); pos+=elen
    if (not isinstance(envelope, dict)
            or not {"format", "schema_version", "metadata"}.issubset(envelope)
            or set(envelope) - {"format", "schema_version", "metadata", "migration"}):
        raise VisualDecodeError("INVALID_ENVELOPE_FIELDS")
    count,pos=_u32(raster,pos)
    if count>1000000: raise VisualDecodeError("RECORD_COUNT_LIMIT")
    records={name:[] for name,_ in COLLECTIONS}
    glyph_lookup={_glyph(code):(collection,kind) for code,(collection,kind) in sm.items()}
    for _ in range(count):
        if pos+8>len(raster): raise VisualDecodeError("TRUNCATED_GLYPH")
        target=glyph_lookup.get(raster[pos:pos+8]); pos+=8
        if target is None: raise VisualDecodeError("UNKNOWN_OR_CORRUPT_GLYPH")
        length,pos=_u32(raster,pos)
        if pos+length>len(raster): raise VisualDecodeError("TRUNCATED_RECORD")
        record_bytes = raster[pos:pos+length]
        record=_parse_canonical_json(record_bytes, "INVALID_RECORD_JSON"); pos+=length
        collection,kind=target
        if not isinstance(record,dict) or record.get("record_type")!=kind: raise VisualDecodeError("GLYPH_RECORD_TYPE_MISMATCH")
        records[collection].append(record)
    if pos!=len(raster): raise VisualDecodeError("TRAILING_RASTER_DATA")
    if not isinstance(envelope.get("metadata"), dict):
        raise VisualDecodeError("INVALID_ENVELOPE_METADATA")
    capsule={**envelope,"records":records}
    try:
        validate_capsule(capsule)
    except Exception as exc:
        raise VisualDecodeError("CAPSULE_SCHEMA_INVALID") from exc
    return capsule

def decode_file(path):
    from pathlib import Path
    return decode_pbm(Path(path).read_bytes())
