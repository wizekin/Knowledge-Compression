"""Experimental fixed glyph grammar over a self-contained PBM P4 byte-row carrier."""
from __future__ import annotations
import re
import hashlib, json
from pathlib import Path
from knowledge_capsule import canonical_bytes, validate_capsule

FORMAT="KC-VISUAL-LANGUAGE"
VERSION="1.1.0"
MAGIC=b"KCVL5\x00\x00\x02"
COLLECTIONS=(("sources","SOURCE"),("entities","ENTITY"),("predicates","PREDICATE"),("claims","CLAIM"),("evidence","EVIDENCE"),("excerpts","EXCERPT"),("contexts","CONTEXT"),("patterns","PATTERN"),("visual_bindings","VISUAL_BINDING"))
CODES={name:i+1 for i,(name,_) in enumerate(COLLECTIONS)}
class VisualLanguageError(ValueError): pass

def glyph(code:int)->bytes:
    if code not in range(1,10): raise VisualLanguageError("UNKNOWN_SYMBOL_CODE")
    rows=[0x7E]+[0x42]*6+[0x7E]
    for i in range(9):
        if code & (1 << (8-i)): rows[2+i//3] |= 1 << (7-(2+i%3))
    return bytes(rows)

def grammar_descriptor():
    return {"format":FORMAT,"version":VERSION,"glyph_size":[8,8],"carrier":"PBM-P4",
      "carrier_layout":"width=8; each raster row is one stream byte",
      "record_layout":"8 glyph rows; 4-byte big-endian JSON length; canonical UTF-8 JSON record",
      "envelope_layout":"magic; grammar length+JSON; envelope length+JSON; record count; records; trailing SHA-256 of all preceding stream bytes",
      "collection_order":[x[0] for x in COLLECTIONS],
      "symbols":[{"code":CODES[n],"collection":n,"record_type":k} for n,k in COLLECTIONS]}

def _u32(n):
    if not 0<=n<=0xffffffff: raise VisualLanguageError("LENGTH_OUT_OF_RANGE")
    return n.to_bytes(4,"big")

def encode_capsule(capsule:dict)->bytes:
    validate_capsule(capsule)
    grammar=canonical_bytes(grammar_descriptor())
    envelope={k:capsule[k] for k in ("format","schema_version","metadata")}
    if "migration" in capsule: envelope["migration"]=capsule["migration"]
    env=canonical_bytes(envelope)
    chunks=[]; count=0
    for collection,kind in COLLECTIONS:
        for record in capsule["records"][collection]:
            if record.get("record_type")!=kind: raise VisualLanguageError("COLLECTION_TYPE_MISMATCH")
            payload=canonical_bytes(record)
            chunks.append(glyph(CODES[collection])+_u32(len(payload))+payload); count+=1
    stream=MAGIC+_u32(len(grammar))+grammar+_u32(len(env))+env+_u32(count)+b"".join(chunks)
    raster=stream+hashlib.sha256(stream).digest()
    return b"P4\n8 "+str(len(raster)).encode("ascii")+b"\n"+raster
