"""Deterministic claim-pattern induction, exact decoding and full-cost accounting."""
from __future__ import annotations
import copy, hashlib, json, lzma
from collections import Counter, defaultdict
from typing import Any

FORMAT="KC-PATTERN-CODEC"
VERSION="1.0.0"
DYNAMIC_ROOT={"id","context_ref","evidence_refs","source_relation_id"}

class PatternError(ValueError): pass

def canonical_bytes(value: Any) -> bytes:
    def check(x, path="$"):
        if isinstance(x,float): raise PatternError(f"FLOAT_NOT_CANONICAL:{path}")
        if isinstance(x,dict):
            if not all(isinstance(k,str) for k in x): raise PatternError(f"NONSTRING_KEY:{path}")
            for k,v in x.items(): check(v,path+"."+k)
        elif isinstance(x,list):
            for i,v in enumerate(x): check(v,f"{path}[{i}]")
    check(value)
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def _dynamic(path):
    if path in {(k,) for k in DYNAMIC_ROOT}: return True
    return len(path)==4 and path[0]=="arguments" and path[1].isdigit() and path[2:]==("value","target_id")

def _template_slots(claim):
    slots={}
    def walk(x,path=()):
        if isinstance(x,dict):
            out={}
            for k,v in x.items():
                p=path+(k,)
                if _dynamic(p):
                    ptr="/"+"/".join(z.replace("~","~0").replace("/","~1") for z in p)
                    slots[ptr]=copy.deepcopy(v); out[k]={"$slot":f"S{len(slots)-1:04d}"}
                else: out[k]=walk(v,p)
            if "$slot" in x or "$kc_literal_object" in x:
                return {"$kc_literal_object": out}
            return out
        if isinstance(x,list):
            out=[]
            for i,v in enumerate(x):
                p=path+(str(i),)
                if _dynamic(p):
                    ptr="/"+"/".join(z.replace("~","~0").replace("/","~1") for z in p)
                    slots[ptr]=copy.deepcopy(v); out.append({"$slot":f"S{len(slots)-1:04d}"})
                else: out.append(walk(v,p))
            return out
        return x
    return walk(copy.deepcopy(claim)),slots

def _signature(claim):
    return hashlib.sha256(canonical_bytes(_template_slots(claim)[0])).hexdigest()

def discover_patterns(training,minimum_frequency=2):
    if minimum_frequency<2: raise PatternError("MINIMUM_FREQUENCY_MUST_BE_AT_LEAST_TWO")
    groups=defaultdict(list); templates={}
    for c in training:
        if not isinstance(c,dict) or c.get("record_type")!="CLAIM": raise PatternError("INVALID_CLAIM_RECORD")
        template,_=_template_slots(c); sig=hashlib.sha256(canonical_bytes(template)).hexdigest()
        groups[sig].append(c); templates[sig]=template
    patterns=[]
    for sig in sorted(groups):
        if len(groups[sig])>=minimum_frequency:
            patterns.append({"pattern_id":"PAT-"+sig[:16],"signature":sig,"training_frequency":len(groups[sig]),"template":templates[sig]})
    return {"format":"KC-STRUCTURAL-PATTERN-MODEL","version":VERSION,"algorithm":"canonical-claim-skeleton-v1","minimum_training_frequency":minimum_frequency,"patterns":patterns}

def encode_claims(claims,model):
    by_sig={p["signature"]:p for p in model["patterns"]}; rows=[]
    for c in claims:
        p=by_sig.get(_signature(c))
        if p is None: rows.append({"kind":"residual","claim":copy.deepcopy(c),"claim_sha256":hashlib.sha256(canonical_bytes(c)).hexdigest()})
        else:
            slots=_template_slots(c)[1]
            rows.append({"kind":"pattern","pattern_id":p["pattern_id"],"slots":slots,"slots_sha256":hashlib.sha256(canonical_bytes(slots)).hexdigest()})
    return {"format":FORMAT,"version":VERSION,"model":model,"model_sha256":hashlib.sha256(canonical_bytes(model)).hexdigest(),"records":rows}

def _parts(pointer):
    if not pointer.startswith("/"): raise PatternError("INVALID_SLOT_POINTER")
    return [x.replace("~1","/").replace("~0","~") for x in pointer[1:].split("/")]

def _set(root,pointer,value):
    parts=_parts(pointer); node=root
    for p in parts[:-1]: node=node[int(p)] if isinstance(node,list) else node[p]
    if isinstance(node,list): node[int(parts[-1])]=copy.deepcopy(value)
    else: node[parts[-1]]=copy.deepcopy(value)

def decode_claims(bundle):
    if not isinstance(bundle, dict):
        raise PatternError("INVALID_CODEC_BUNDLE")
    if bundle.get("format")!=FORMAT or bundle.get("version")!=VERSION: raise PatternError("UNSUPPORTED_CODEC_VERSION")
    model=bundle.get("model")
    if not isinstance(model,dict): raise PatternError("MISSING_MODEL")
    if hashlib.sha256(canonical_bytes(model)).hexdigest()!=bundle.get("model_sha256"): raise PatternError("MODEL_HASH_MISMATCH")
    model_patterns = model.get("patterns")
    if not isinstance(model_patterns, list) or any(not isinstance(item, dict) for item in model_patterns):
        raise PatternError("INVALID_PATTERN_TABLE")
    if any(not isinstance(item.get("pattern_id"), str) or not item.get("pattern_id") for item in model_patterns):
        raise PatternError("INVALID_PATTERN_ID")
    patterns={p["pattern_id"]:p for p in model_patterns}
    if len(patterns)!=len(model_patterns): raise PatternError("DUPLICATE_PATTERN_ID")
    output=[]
    rows = bundle.get("records")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise PatternError("INVALID_RECORD_ROWS")
    for row in rows:
        if row.get("kind")=="residual":
            claim = row.get("claim")
            if not isinstance(claim, dict) or hashlib.sha256(canonical_bytes(claim)).hexdigest() != row.get("claim_sha256"):
                raise PatternError("RESIDUAL_HASH_MISMATCH")
            output.append(copy.deepcopy(claim)); continue
        if row.get("kind")!="pattern": raise PatternError("UNKNOWN_RECORD_KIND")
        p=patterns.get(row.get("pattern_id"))
        if p is None: raise PatternError("UNKNOWN_PATTERN_ID")
        claim=copy.deepcopy(p["template"]); slots=row.get("slots")
        if not isinstance(slots,dict): raise PatternError("INVALID_SLOT_MAP")
        if hashlib.sha256(canonical_bytes(slots)).hexdigest()!=row.get("slots_sha256"): raise PatternError("SLOT_HASH_MISMATCH")
        locations={}
        def walk(x,path=()):
            if isinstance(x,dict):
                if set(x)=={"$kc_literal_object"}:
                    return
                for k,v in x.items():
                    child=path+(k,)
                    if isinstance(v,dict) and set(v)=={"$slot"}:
                        locations[v["$slot"]]="/"+"/".join(z.replace("~","~0").replace("/","~1") for z in child)
                    else: walk(v,child)
            elif isinstance(x,list):
                for i,v in enumerate(x):
                    child=path+(str(i),)
                    if isinstance(v,dict) and set(v)=={"$slot"}:
                        locations[v["$slot"]]="/"+"/".join(z.replace("~","~0").replace("/","~1") for z in child)
                    else: walk(v,child)
        walk(claim)
        if len(slots)!=len(locations): raise PatternError("SLOT_COUNT_MISMATCH")
        for slot,pointer in locations.items():
            if pointer not in slots: raise PatternError("MISSING_SLOT_VALUE")
            _set(claim,pointer,slots[pointer])
        def restore_literals(x):
            if isinstance(x, dict):
                if set(x) == {"$kc_literal_object"} and isinstance(x["$kc_literal_object"], dict):
                    return {k: restore_literals(v) for k, v in x["$kc_literal_object"].items()}
                return {k: restore_literals(v) for k, v in x.items()}
            if isinstance(x, list):
                return [restore_literals(v) for v in x]
            return x
        output.append(restore_literals(claim))
    return output

def make_pattern_records(model,training_claims,heldout_reuse_count,full_cost_measured):
    records=[]
    for p in model.get("patterns",[]):
        members=sorted(c["id"] for c in training_claims if _signature(c)==p["signature"])
        if len(members)!=p["training_frequency"]: raise PatternError("PATTERN_MEMBER_COUNT_MISMATCH")
        records.append({"id":p["pattern_id"],"record_type":"PATTERN","status":"proposed",
            "member_claim_refs":members,"signature":p["signature"],"training_frequency":p["training_frequency"],
            "template":copy.deepcopy(p["template"]),"heldout_reuse_count":heldout_reuse_count,
            "full_cost_measured":bool(full_cost_measured),
            "promotion_decision":"NOT_PROMOTED_STORAGE_ADVANTAGE_NOT_ESTABLISHED"})
    return records

def _varint(n):
    out=bytearray()
    while n>=128: out.append((n&127)|128); n>>=7
    out.append(n); return bytes(out)

def _read_varints(data):
    if not isinstance(data, (bytes, bytearray)):
        raise PatternError("INVALID_VARINT_PAYLOAD")
    out=[]; n=shift=0
    for byte in data:
        n |= (byte & 127) << shift
        if byte & 128:
            shift += 7
            if shift > 21:
                raise PatternError("VARINT_TOO_LARGE")
        else:
            if shift and byte == 0:
                raise PatternError("NONCANONICAL_VARINT")
            out.append(n); n=shift=0
    if shift: raise PatternError("TRUNCATED_VARINT")
    return out

def byte_pair_grammar(data,max_rules=255):
    """Deterministic Re-Pair-style byte-pair baseline; not reference Re-Pair."""
    tokens=list(data); rules=[]; symbol=256
    while len(rules)<max_rules:
        counts=Counter(zip(tokens,tokens[1:])); repeated=[(n,p) for p,n in counts.items() if n>=2]
        if not repeated: break
        high=max(n for n,_ in repeated); pair=min(p for n,p in repeated if n==high)
        out=[]; i=0
        while i<len(tokens):
            if i+1<len(tokens) and tuple(tokens[i:i+2])==pair: out.append(symbol); i+=2
            else: out.append(tokens[i]); i+=1
        rules.append(list(pair)); tokens=out; symbol+=1
    if not rules:
        model=canonical_bytes({"format":"KC-BYTE-PAIR-GRAMMAR","version":"1","rules":[],"encoding":"raw"})
        return model, bytes(data)
    model=canonical_bytes({"format":"KC-BYTE-PAIR-GRAMMAR","version":"1","rules":rules,"encoding":"varint"})
    return model,b"".join(_varint(x) for x in tokens)

def _pairs_no_duplicates(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise PatternError("DUPLICATE_GRAMMAR_KEY")
        result[key]=value
    return result

def byte_pair_grammar_decode(model_bytes,payload):
    try:
        model=json.loads(model_bytes, object_pairs_hook=_pairs_no_duplicates,
                         parse_constant=lambda value: (_ for _ in ()).throw(PatternError("INVALID_GRAMMAR_NUMBER")))
    except PatternError:
        raise
    except (TypeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PatternError("INVALID_GRAMMAR_MODEL_JSON") from exc
    if not isinstance(model, dict) or model.get("format")!="KC-BYTE-PAIR-GRAMMAR":
        raise PatternError("INVALID_GRAMMAR_MODEL")
    rules=model.get("rules")
    if not isinstance(rules, list) or len(rules)>255:
        raise PatternError("INVALID_GRAMMAR_RULES")
    if model.get("encoding") == "raw":
        if rules != [] or not isinstance(payload, (bytes, bytearray)):
            raise PatternError("INVALID_RAW_GRAMMAR_MODEL")
        return bytes(payload)
    if model.get("encoding") != "varint":
        raise PatternError("INVALID_GRAMMAR_ENCODING")
    for index, pair in enumerate(rules):
        if not isinstance(pair, list) or len(pair)!=2:
            raise PatternError("INVALID_GRAMMAR_RULE")
        if any(type(value) is not int or value < 0 or value >= 256 + index for value in pair):
            raise PatternError("INVALID_GRAMMAR_RULE_SYMBOL")
    tokens=_read_varints(payload)
    maximum_symbol=255+len(rules)
    if any(type(value) is not int or value < 0 or value > maximum_symbol for value in tokens):
        raise PatternError("INVALID_GRAMMAR_SYMBOL")
    for i in range(len(rules)-1,-1,-1):
        a,b=rules[i]; sym=256+i; out=[]
        for value in tokens:
            if value==sym: out.extend((a,b))
            else: out.append(value)
        tokens=out
    if any(type(value) is not int or value<0 or value>255 for value in tokens):
        raise PatternError("INVALID_GRAMMAR_SYMBOL")
    return bytes(tokens)

def benchmark(claims,train_ids):
    training=[c for c in claims if c["id"] in train_ids]; held=[c for c in claims if c["id"] not in train_ids]
    if len(training)!=len(train_ids): raise PatternError("TRAINING_ID_NOT_FOUND")
    model=discover_patterns(training); bundle=encode_claims(claims,model)
    decoded=decode_claims(bundle)
    if [canonical_bytes(x) for x in decoded]!=[canonical_bytes(x) for x in claims]: raise PatternError("EXACT_RECONSTRUCTION_FAILED")
    held_bundle=encode_claims(held,model); held_decoded=decode_claims(held_bundle)
    if [canonical_bytes(x) for x in held_decoded]!=[canonical_bytes(x) for x in held]: raise PatternError("HELDOUT_RECONSTRUCTION_FAILED")
    raw=canonical_bytes(claims); hraw=canonical_bytes(held); xz=len(lzma.compress(hraw,format=lzma.FORMAT_XZ,preset=9))
    gm,gp=byte_pair_grammar(hraw); grammar=len(gm)+len(gp)
    hcodec=len(canonical_bytes(held_bundle)); allcodec=len(canonical_bytes(bundle))
    try:
        import zstandard
        zstd=len(zstandard.ZstdCompressor(level=19).compress(hraw)); zstd_status="measured_zstandard_level_19"
    except ImportError: zstd=None; zstd_status="NOT_AVAILABLE_IN_STANDARD_LIBRARY_RUNNER"
    baselines=[len(hraw),xz,grammar]+([zstd] if zstd is not None else [])
    reuse=sum(r["kind"]=="pattern" for r in held_bundle["records"])
    train_reuse=sum(r["kind"]=="pattern" for r in encode_claims(training,model)["records"])
    return {"claim_count":len(claims),"training_count":len(training),"heldout_count":len(held),
      "learned_pattern_count":len(model["patterns"]),"training_pattern_instances":train_reuse,
      "heldout_pattern_reuse_count":reuse,"heldout_coverage":reuse/len(held) if held else None,
      "heldout_residual_count":len(held)-reuse,"exact_reconstruction_all":True,"exact_reconstruction_heldout":True,
      "sha256":{"all_claims":hashlib.sha256(raw).hexdigest(),"heldout_claims":hashlib.sha256(hraw).hexdigest(),
        "decoded_all":hashlib.sha256(canonical_bytes(decoded)).hexdigest(),"decoded_heldout":hashlib.sha256(canonical_bytes(held_decoded)).hexdigest()},
      "bytes":{"heldout_raw":len(hraw),"heldout_xz_preset_9":xz,"heldout_zstandard_level_19":zstd,
        "zstandard_status":zstd_status,"heldout_byte_pair_grammar_model_plus_payload":grammar,
        "complete_pattern_codec_heldout_including_shared_model":hcodec,"complete_pattern_codec_all_records":allcodec},
      "byte_pair_grammar_decode_verified":byte_pair_grammar_decode(gm,gp)==hraw,
      "storage_comparison":{"strongest_measured_baseline_bytes":min(baselines),
        "pattern_codec_beats_strongest_baseline":hcodec<min(baselines),"pattern_codec_beats_raw":hcodec<len(hraw),"pattern_codec_beats_xz":hcodec<xz},
      "classification":"SYNTHETIC_FIXTURE_STRUCTURAL_REUSE_EXPERIMENT_NOT_SEMANTIC_GENERALIZATION"}
