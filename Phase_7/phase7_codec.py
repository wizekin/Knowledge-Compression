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
