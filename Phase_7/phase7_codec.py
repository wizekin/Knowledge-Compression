from __future__ import annotations
import argparse, bz2, json, lzma, struct, zlib
from pathlib import Path

MAGIC=b"KC7\x01"
CODECS={"fixed":1,"varint":2,"gamma":3,"delta":4}

class BitWriter:
    def __init__(self): self.bits=[]
    def put(self, value, width):
        if width < 0 or value < 0 or value >= (1 << width) if width else value != 0:
            raise ValueError("BIT_VALUE_OUT_OF_RANGE")
        self.bits.extend((value >> i) & 1 for i in range(width-1,-1,-1))
    def finish(self):
        n=len(self.bits); out=bytearray((n+7)//8)
        for i,b in enumerate(self.bits):
            if b: out[i//8] |= 1 << (7-i%8)
        return bytes(out),n

def gamma_bits(w,n):
    if n < 1: raise ValueError("GAMMA_REQUIRES_POSITIVE")
    b=n.bit_length(); w.put(0,b-1); w.put(n,b)
def delta_bits(w,n):
    if n < 1: raise ValueError("DELTA_REQUIRES_POSITIVE")
    b=n.bit_length(); gamma_bits(w,b); w.put(n-(1<<(b-1)),b-1)

def encode_values(values, codec):
    if any(type(v) is not int or v < 0 for v in values): raise ValueError("UNSIGNED_INTEGER_SEQUENCE_REQUIRED")
    if codec=="varint":
        out=bytearray()
        for n in values:
            while n>=128: out.append((n&127)|128); n >>= 7
            out.append(n)
        return bytes(out),len(out)*8
    w=BitWriter()
    if codec=="fixed":
        width=max((v.bit_length() for v in values),default=1)
        for v in values: w.put(v,width)
        return w.finish()
    if codec=="gamma":
        for v in values: gamma_bits(w,v+1)
        return w.finish()
    if codec=="delta":
        for v in values: delta_bits(w,v+1)
        return w.finish()
    raise ValueError("UNKNOWN_CODEC")

def zigzag(n): return 2*n if n>=0 else -2*n-1
def field_delta(triples):
    fields=list(zip(*triples))
    out=[]
    for col in fields:
        prev=0
        for v in col:
            out.append(zigzag(v-prev)); prev=v
    return out

def artifact(values,codec,transform=0,arity=0):
    payload,bits=encode_values(values,codec)
    if transform not in (0,1) or (transform==0 and arity!=0) or (transform==1 and (arity<2 or len(values)%arity != 0)): raise ValueError("INVALID_TRANSFORM_METADATA")
    return MAGIC+struct.pack(">BBHII",CODECS[codec],transform,arity,len(values),bits)+payload

def run(corpus=None):
    # Deterministic fixture is deliberately labelled synthetic; external corpus can be supplied as a capsule JSON.
    if corpus:
        obj=json.loads(Path(corpus).read_text(encoding="utf-8"))
        claims=obj["records"]["claims"]
        entities={x["id"]:x for x in obj["records"]["entities"]}
        predicates={x["id"]:x for x in obj["records"]["predicates"]}
        def num(s):
            import re
            m=re.search(r"(\d+)$",s)
            if not m: raise ValueError("NON_NUMERIC_SUFFIX:"+s)
            return int(m.group(1))
        triples=[]
        for c in claims:
            args=sorted(c["arguments"],key=lambda x:x["ordinal"])
            if len(args)!=2: continue
            triples.append((num(args[0]["value"]["target_id"]),num(c["predicate_ref"]),num(args[1]["value"]["target_id"])))
        dataset="supplied_capsule"
    else:
        triples=[(1,36,2),(2,30,3),(3,37,1),(4,38,2),(5,36,4),(6,30,5),(7,37,6),(8,38,7),(9,36,8),(10,30,9),(11,37,10),(12,38,11)]
        dataset="deterministic_synthetic_fixture"
    flat=[v for row in triples for v in row]
    fieldwise=field_delta(triples)
    raw=json.dumps({"triples":triples},separators=(",",":"),sort_keys=True).encode()
    results=[]
    for label,seq in [("flat_unsigned",flat),("fieldwise_delta_zigzag",fieldwise)]:
        for codec in CODECS:
            blob=artifact(seq,codec,transform=1,arity=3) if label=="fieldwise_delta_zigzag" else artifact(seq,codec)
            # Complete envelope includes magic, codec, count and exact bit length.
            results.append({"representation":label,"codec":codec,"bytes":len(blob),"payload_bits":struct.unpack(">I",blob[12:16])[0]})
    baselines={"canonical_json":raw,"zlib_9":zlib.compress(raw,9),"bz2_9":bz2.compress(raw,compresslevel=9),"xz_9":lzma.compress(raw,preset=9)}
    baseline_rows=[{"representation":"baseline","codec":k,"bytes":len(v)} for k,v in baselines.items()]
    return {"phase":"Phase_7","dataset":dataset,"triple_count":len(triples),"integer_count":len(flat),"results":results,"baselines":baseline_rows,
      "limitations":["synthetic fixture unless --capsule is supplied","numeric suffix extraction is an adapter, not semantic parsing","no shared dictionary is trained in this bounded foundation experiment","decoder and encoder conformance does not establish source truth","PBM is not benchmarked in this phase"]}
def main():
    p=argparse.ArgumentParser(); p.add_argument("--capsule"); p.add_argument("--output",default="Phase_7/output/phase7_report.json"); a=p.parse_args()
    report=run(a.capsule); path=Path(a.output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()


def decode_artifact(blob: bytes) -> list[int]:
    """Decode and strictly validate a KC7 frame produced by artifact()."""
    if not isinstance(blob, (bytes, bytearray)) or len(blob) < 16:
        raise ValueError("TRUNCATED_FRAME_HEADER")
    blob = bytes(blob)
    if blob[:4] != MAGIC:
        raise ValueError("INVALID_FRAME_MAGIC")
    codec_id, transform, arity, count, bit_length = struct.unpack(">BBHII", blob[4:16])
    codec_by_id = {value: key for key, value in CODECS.items()}
    codec = codec_by_id.get(codec_id)
    if codec is None:
        raise ValueError("UNKNOWN_CODEC_ID")
    if transform not in (0, 1):
        raise ValueError("INVALID_TRANSFORM")
    if transform == 0 and arity != 0:
        raise ValueError("INVALID_TRANSFORM_METADATA")
    if transform == 1 and (arity < 2 or count % arity):
        raise ValueError("INVALID_TRANSFORM_METADATA")
    payload = blob[16:]
    if bit_length > len(payload) * 8 or (bit_length + 7) // 8 != len(payload):
        raise ValueError("BIT_LENGTH_PAYLOAD_SIZE_MISMATCH")
    if bit_length % 8 and payload and (payload[-1] & ((1 << (8 - bit_length % 8)) - 1)):
        raise ValueError("NONZERO_PADDING_BITS")
    values = []
    if codec == "varint":
        if bit_length % 8:
            raise ValueError("VARINT_BIT_LENGTH_NOT_BYTE_ALIGNED")
        pos = 0
        while pos < len(payload):
            value = shift = 0
            while True:
                if pos >= len(payload):
                    raise ValueError("TRUNCATED_VARINT")
                byte = payload[pos]; pos += 1
                value |= (byte & 0x7f) << shift
                if not byte & 0x80:
                    break
                shift += 7
                if shift > 4096:
                    raise ValueError("VARINT_TOO_LARGE")
            if values and value == 0:
                raise ValueError("NONCANONICAL_VARINT")
            values.append(value)
    else:
        bit_pos = 0
        def read_bit():
            nonlocal bit_pos
            if bit_pos >= bit_length:
                raise ValueError("TRUNCATED_BITSTREAM")
            bit = (payload[bit_pos // 8] >> (7 - bit_pos % 8)) & 1
            bit_pos += 1
            return bit
        def read_bits(width):
            value = 0
            for _ in range(width):
                value = (value << 1) | read_bit()
            return value
        def read_gamma():
            zeros = 0
            while read_bit() == 0:
                zeros += 1
                if zeros > 4096:
                    raise ValueError("GAMMA_PREFIX_TOO_LONG")
            return (1 << zeros) | read_bits(zeros)
        def read_delta():
            width = read_gamma()
            if width < 1 or width > 4097:
                raise ValueError("DELTA_WIDTH_OUT_OF_RANGE")
            return (1 << (width - 1)) | read_bits(width - 1)
        if codec == "fixed":
            width = (max(1, (max((0,), default=0)).bit_length())) if count == 0 else None
            # Fixed-width frames do not carry width explicitly; infer it from bit length/count.
            if count == 0:
                if bit_length != 0: raise ValueError("FIXED_EMPTY_FRAME_HAS_BITS")
                values = []
            else:
                if bit_length % count:
                    raise ValueError("FIXED_WIDTH_NOT_INFERABLE")
                width = bit_length // count
                if width < 1: raise ValueError("INVALID_FIXED_WIDTH")
                values = [read_bits(width) for _ in range(count)]
        elif codec == "gamma":
            values = [read_gamma() - 1 for _ in range(count)]
        elif codec == "delta":
            values = [read_delta() - 1 for _ in range(count)]
    if len(values) != count:
        raise ValueError("VALUE_COUNT_MISMATCH")
    if bit_pos if codec in ("fixed", "gamma", "delta") else bit_length != bit_length:
        raise ValueError("INTERNAL_BIT_POSITION_ERROR")
    if codec in ("fixed", "gamma", "delta") and bit_pos != bit_length:
        raise ValueError("TRAILING_BITSTREAM_DATA")
    if transform == 1:
        # Field-wise zigzag deltas are reversible in column-major order.
        cols = [[] for _ in range(arity)]
        for i, value in enumerate(values):
            delta = -(value // 2) - 1 if value % 2 else value // 2
            col = i % arity
            previous = cols[col][-1] if cols[col] else 0
            cols[col].append(previous + delta)
        rows = count // arity
        values = [cols[col][row] for row in range(rows) for col in range(arity)]
    return values
