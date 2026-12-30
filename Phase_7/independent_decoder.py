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
    if len(blob)<13 or blob[:4]!=MAGIC: raise ValueError("BAD_PHASE7_HEADER")
    code,count,bits=struct.unpack(">BII",blob[4:13])
    if code not in ID_TO_CODEC: raise ValueError("UNKNOWN_CODEC_ID")
    payload=blob[13:]
    if bits>len(payload)*8 or len(payload)!=(bits+7)//8: raise ValueError("INVALID_PAYLOAD_LENGTH")
    name=ID_TO_CODEC[code]; out=[]
    if name=="varint":
        i=0
        while i<len(payload):
            n=0; shift=0
            while True:
                if i>=len(payload) or shift>100000: raise ValueError("TRUNCATED_OR_OVERSIZED_VARINT")
                b=payload[i]; i+=1; n|=(b&127)<<shift
                if b<128: break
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
    return out
