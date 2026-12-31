"""Independent Phase 7 decoder. No imports from phase7_codec."""
import struct
MAGIC=b"KC7\x01"
ID_TO_CODEC={1:"fixed",2:"varint",3:"gamma",4:"delta"}
class Reader:
    def __init__(self,data,bits): self.data=data; self.bits=bits; self.pos=0
    def get(self,n):
        if n<0 or self.pos+n>self.bits: raise ValueError("TRUNCATED_BITSTREAM")
        v=0
        for _ in range(n):
            v=(v<<1)|((self.data[self.pos//8]>>(7-self.pos%8))&1); self.pos+=1
        return v
def gamma(r):
    z=0
    while r.get(1)==0:
        z+=1
        if z>r.bits: raise ValueError("INVALID_GAMMA_PREFIX")
    return (1<<z)|r.get(z)
def delta(r):
    b=gamma(r); return (1<<(b-1))|r.get(b-1)
def decode(blob):
    if len(blob)<16 or blob[:4]!=MAGIC: raise ValueError("BAD_PHASE7_HEADER")
    code,transform,arity,count,bits=struct.unpack(">BBHII",blob[4:16])
    if code not in ID_TO_CODEC: raise ValueError("UNKNOWN_CODEC_ID")
    payload=blob[16:]
    if bits>len(payload)*8 or len(payload)!=(bits+7)//8: raise ValueError("INVALID_PAYLOAD_LENGTH")
    if bits % 8 and payload and (payload[-1] & ((1 << (8 - bits % 8)) - 1)):
        raise ValueError("NONZERO_PADDING_BITS")
    name=ID_TO_CODEC[code]; out=[]
    if name=="varint":
        if bits != len(payload) * 8:
            raise ValueError("INVALID_VARINT_BIT_LENGTH")
        i=0
        while i<len(payload):
            n=0; shift=0
            while True:
                if i>=len(payload) or shift>100000: raise ValueError("TRUNCATED_OR_OVERSIZED_VARINT")
                b=payload[i]; i+=1; n|=(b&127)<<shift
                if b<128:
                    if shift and b == 0: raise ValueError("NONCANONICAL_VARINT")
                    break
                shift+=7
            out.append(n)
    else:
        r=Reader(payload,bits)
        if name=="fixed":
            width=(bits//count) if count else 1
            if width*count!=bits: raise ValueError("INVALID_FIXED_WIDTH")
            out=[r.get(width) for _ in range(count)]
        elif name=="gamma": out=[gamma(r)-1 for _ in range(count)]
        else: out=[delta(r)-1 for _ in range(count)]
        if r.pos!=bits: raise ValueError("TRAILING_CODE_BITS")
    if len(out)!=count: raise ValueError("COUNT_MISMATCH")
    if transform==0:
        if arity!=0: raise ValueError("INVALID_RAW_TRANSFORM_ARITY")
        return out
    if transform!=1 or arity<2 or count%arity: raise ValueError("INVALID_FIELD_DELTA_METADATA")
    cols=[]; offset=0
    for _ in range(arity):
        prev=0; col=[]
        for value in out[offset:offset+count//arity]:
            diff=value//2 if value%2==0 else -(value//2)-1
            prev+=diff; col.append(prev)
        cols.append(col); offset+=count//arity
    return [cols[col][row] for row in range(count//arity) for col in range(arity)]
