"""Deterministic structural knowledge-pattern codec and baselines."""
from __future__ import annotations
import collections, json, re, lzma
from typing import Any
FORMAT="KC-KNOWLEDGE-PATTERN-CODEC"; VERSION="0.3V-K.1"; SLOT="$slot"

def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def _typed_shape(v):
    if not isinstance(v,dict): return type(v).__name__
    k=v.get("type")
    if k=="reference": return {"type":k,"target_namespace":v.get("target_namespace")}
    if k in ("string","integer","decimal","date","boolean","polarity","modality","null"): return {"type":k}
    if k=="quantity": return {"type":k,"amount":_typed_shape(v.get("amount")),"unit":v.get("unit"),"operator":v.get("operator"),"approximate":v.get("approximate",False)}
    if k=="array": return {"type":k,"items":[_typed_shape(x) for x in v.get("items",[])]}
    if k=="object": return {"type":k,"entries":[{"key":x.get("key"),"value":_typed_shape(x.get("value"))} for x in v.get("entries",[])]}
    if k in ("uncertainty","scope"): return {"type":k,"kind":v.get("kind"),"value":_typed_shape(v.get("value")) if isinstance(v.get("value"),dict) else type(v.get("value")).__name__}
    return {a:_typed_shape(b) for a,b in sorted(v.items())}

def claim_signature(c,label,roles):
    shape={"predicate_label":label,"ordered_roles":roles,
      "argument_shapes":[{"role":a.get("role"),"ordinal":a.get("ordinal"),"value_shape":_typed_shape(a.get("value"))} for a in c.get("arguments",[])],
      "qualifiers":[{"key":q.get("key"),"state":q.get("state"),"origin":q.get("origin"),"value_shape":_typed_shape(q.get("value")) if "value" in q else None} for q in c.get("qualifiers",[])],
      "polarity":c.get("polarity"),"modality":c.get("modality"),"uncertainty":c.get("uncertainty")}
    return canonical_bytes(shape).decode()

def _slotify(v,slots,field=None):
    if field in {"id","predicate_ref","context_ref","evidence_refs","human_gloss","rank"}:
        i=len(slots);slots.append(v);return {SLOT:i}
    if isinstance(v,dict):
        if field=="value":
            i=len(slots);slots.append(v);return {SLOT:i}
        return {k:_slotify(x,slots,k) for k,x in v.items()}
    if isinstance(v,list): return [_slotify(x,slots,None) for x in v]
    return v

def _fill(t,slots):
    if isinstance(t,dict):
        if set(t)=={SLOT}:
            i=t[SLOT]
            if type(i) is not int or i<0 or i>=len(slots): raise ValueError("invalid slot reference")
            return slots[i]
        return {k:_fill(v,slots) for k,v in t.items()}
    if isinstance(t,list): return [_fill(v,slots) for v in t]
    return t

def build_model(capsule):
    preds={p["id"]:p for p in capsule["records"]["predicates"]}
    groups=collections.defaultdict(list)
    for c in capsule["records"]["claims"]:
        p=preds.get(c.get("predicate_ref"))
        if p: groups[claim_signature(c,p.get("label",""),p.get("ordered_roles",[]))].append(c)
    out=[]
    for sig,cs in sorted(groups.items()):
        if len(cs)<2: continue
        slots=[];template=_slotify(cs[0],slots)
        out.append({"pattern_id":len(out),"signature":sig,"training_frequency":len(cs),"template":template,"slot_count":len(slots)})
    return out

def encode_claims(claims,predicates,patterns):
    bysig={p["signature"]:p for p in patterns};rows=[]
    for c in claims:
        p=predicates.get(c.get("predicate_ref"),{})
        sig=claim_signature(c,p.get("label",""),p.get("ordered_roles",[]))
        pat=bysig.get(sig)
        if pat is None: rows.append({"mode":"raw","record":c})
        else:
            slots=[];_slotify(c,slots)
            if len(slots)!=pat["slot_count"]: raise ValueError("slot count differs")
            rows.append({"mode":"pattern","pattern_id":pat["pattern_id"],"slots":slots})
    return {"format":FORMAT,"version":VERSION,"patterns":patterns,"records":rows}

def decode_claims(encoded):
    if encoded.get("format")!=FORMAT or encoded.get("version")!=VERSION: raise ValueError("unsupported format")
    patterns={p["pattern_id"]:p for p in encoded.get("patterns",[])};out=[]
    for row in encoded.get("records",[]):
        if row.get("mode")=="raw": rec=row.get("record")
        elif row.get("mode")=="pattern":
            p=patterns.get(row.get("pattern_id"))
            if p is None: raise ValueError("unknown pattern ID")
            slots=row.get("slots")
            if not isinstance(slots,list) or len(slots)!=p["slot_count"]: raise ValueError("invalid slot count")
            rec=_fill(p["template"],slots)
        else: raise ValueError("unknown record mode")
        if not isinstance(rec,dict): raise ValueError("record is not object")
        out.append(rec)
    return out

def repair_encode(data:bytes,max_rules=256):
    text=data.decode("utf-8")
    tokens=re.findall(r'"(?:\\.|[^"\\])*"|[{}\[\]:,]|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?|true|false|null',text)
    vocab=[];ids={}
    stream=[]
    for tok in tokens:
        if tok not in ids: ids[tok]=len(vocab);vocab.append(tok)
        stream.append(ids[tok])
    base=len(vocab);rules=[]
    for _ in range(max_rules):
        counts=collections.Counter(zip(stream,stream[1:]))
        candidates=[(n,pair) for pair,n in counts.items() if n>=2]
        if not candidates: break
        best=max(n for n,_ in candidates);pair=min(pair for n,pair in candidates if n==best)
        new_id=base+len(rules);replaced=[];i=0
        while i<len(stream):
            if i+1<len(stream) and (stream[i],stream[i+1])==pair: replaced.append(new_id);i+=2
            else: replaced.append(stream[i]);i+=1
        if len(replaced)==len(stream): break
        rules.append([pair[0],pair[1]]);stream=replaced
    return {"vocabulary":vocab,"rules":rules,"stream":stream}

def repair_decode(g):
    vocab=g["vocabulary"];rules=g["rules"];stream=list(g["stream"])
    for i in range(len(rules)-1,-1,-1):
        target=len(vocab)+i;out=[]
        for s in stream: out.extend(rules[i]) if s==target else out.append(s)
        stream=out
    try: return "".join(vocab[i] for i in stream).encode()
    except (IndexError,TypeError) as e: raise ValueError("invalid Re-Pair stream") from e

def compression_baselines(raw):
    out={"raw_bytes":len(raw),"xz_bytes":len(lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6))}
    try:
        import zstandard
        out["zstandard_bytes"]=len(zstandard.ZstdCompressor(level=9).compress(raw));out["zstandard_status"]="MEASURED"
    except ImportError: out["zstandard_bytes"]=None;out["zstandard_status"]="UNAVAILABLE"
    g=repair_encode(raw)
    if repair_decode(g)!=raw: raise AssertionError("Re-Pair exact reconstruction failed")
    out["repair_bytes"]=len(canonical_bytes(g));out["repair_rules"]=len(g["rules"])
    out["repair_model_bytes"]=len(canonical_bytes({"vocabulary":g["vocabulary"],"rules":g["rules"]}))
    return out

def encode_cost(e):
    model=len(canonical_bytes(e["patterns"]))
    payload=len(canonical_bytes(e["records"]))
    framing=len(canonical_bytes({"format":FORMAT,"version":VERSION}))
    total=len(canonical_bytes(e))
    return {"model_bytes":model,"payload_bytes":payload,"framing_bytes":framing,
            "container_overhead_bytes":total-model-payload-framing,"total_bytes":total}
