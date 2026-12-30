#!/usr/bin/env python3
"""Phase 0.3P: render the Phase 0.3O abstract scene as a deterministic PBM P4 image."""
import argparse, hashlib, json, math, sys
from pathlib import Path

PHASE, SCHEMA, SCALE, MARGIN = "0.3P", "0.3P-1", 2, 32
# Fixed 5x7 glyphs, encoded as seven five-bit rows.
FONT = {
"A":"0E11111F111111","B":"1E11111E11111E","C":"0E11101010110E","D":"1E11111111111E",
"E":"1F10101E10101F","F":"1F10101E101010","G":"0E11101711110F","H":"1111111F111111",
"I":"1F04040404041F","J":"0702020212120C","K":"11121418141211","L":"1010101010101F",
"M":"111B1515111111","N":"11191513111111","O":"0E11111111110E","P":"1E11111E101010",
"Q":"0E11111115120D","R":"1E11111E141211","S":"0F10100E01011E","T":"1F040404040404",
"U":"1111111111110E","V":"111111110A0404","W":"1111111515150A","X":"11110A040A1111",
"Y":"11110A04040404","Z":"1F01020408101F","0":"0E11131519110E","1":"040C040404040E",
"2":"0E11010204081F","3":"1E01010E01011E","4":"02060A121F0202","5":"1F10101E01011E",
"6":"0E10101E11110E","7":"1F010204080808","8":"0E11110E11110E","9":"0E11110F01010E",
" ":"00000000000000","-":"00001F00000000","_":"0000000000001F",".":"0000000000000C",
",":"00000000000408",":":"000C0C000C0C00",";":"000C0C00040408",
"'":"04040800000000",'"':"0A0A0000000000","/":"01020204080810",
"(":"02040808080402",")":"08040202020408","[":"0E08080808080E",
"]":"0E02020202020E","+":"0004041F040400","=":"001F001F000000",
">":"10080402040810","<":"01020408040201","~":"00000916000000",
"?":"0E110102040004","*":"00150E1F0E1500","#":"0A1F0A0A1F0A00",
"|":"04040404040404","!":"04040404000004","@":"0E11171517100E",
}
def canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def sha(b): return hashlib.sha256(b).hexdigest()
def objhash(v): return sha(canon(v).encode("utf-8"))
def checkhash(d,k):
    x=dict(d); saved=x.pop(k,None)
    return isinstance(saved,str) and objhash(x)==saved

class Bitmap:
    def __init__(self,w,h):
        if w<1 or h<1: raise ValueError("invalid bitmap dimensions")
        self.w,self.h=w,h
        self.p=bytearray(w*h)
        self.unsupported={}
    def dot(self,x,y):
        if 0<=x<self.w and 0<=y<self.h: self.p[y*self.w+x]=1
    def line(self,x0,y0,x1,y1):
        dx,dy=abs(x1-x0),abs(y1-y0); sx=1 if x0<x1 else -1; sy=1 if y0<y1 else -1
        err=dx-dy
        while True:
            self.dot(x0,y0)
            if x0==x1 and y0==y1: break
            e=2*err
            if e>-dy: err-=dy; x0+=sx
            if e<dx: err+=dx; y0+=sy
    def rect(self,x,y,w,h,fill=False):
        if fill:
            for yy in range(y,y+h):
                for xx in range(x,x+w): self.dot(xx,yy)
        else:
            self.line(x,y,x+w-1,y); self.line(x,y+h-1,x+w-1,y+h-1)
            self.line(x,y,x,y+h-1); self.line(x+w-1,y,x+w-1,y+h-1)
    def circle(self,cx,cy,r,fill=False):
        x,y,e=r,0,1-r
        while x>=y:
            if fill:
                self.line(cx-x,cy+y,cx+x,cy+y); self.line(cx-x,cy-y,cx+x,cy-y)
                self.line(cx-y,cy+x,cx+y,cy+x); self.line(cx-y,cy-x,cx+y,cy-x)
            else:
                for a,b in ((cx+x,cy+y),(cx+y,cy+x),(cx-y,cy+x),(cx-x,cy+y),
                            (cx-x,cy-y),(cx-y,cy-x),(cx+y,cy-x),(cx+x,cy-y)): self.dot(a,b)
            y+=1
            if e<0: e+=2*y+1
            else: x-=1; e+=2*(y-x)+1
    def text(self,x,y,s,scale=1):
        start=x
        for ch in s.upper():
            bits=FONT.get(ch)
            if bits is None:
                bits=FONT["?"]; self.unsupported[ch]=self.unsupported.get(ch,0)+1
            for glyph_row,offset in enumerate(range(0,len(bits),2)):
                n=int(bits[offset:offset+2],16)
                for col in range(5):
                    if n & (1 << (4-col)):
                        for yy in range(scale):
                            for xx in range(scale): self.dot(x+col*scale+xx,y+glyph_row*scale+yy)
            x+=6*scale
        return x-start
    def wrap(self,x,y,s,max_chars=40):
        words=str(s).upper().split(); lines=[]; cur=""
        for word in words:
            candidate=word if not cur else cur+" "+word
            if len(candidate)<=max_chars: cur=candidate
            else:
                if cur: lines.append(cur)
                while len(word)>max_chars: lines.append(word[:max_chars]); word=word[max_chars:]
                cur=word
        if cur: lines.append(cur)
        for i,line in enumerate(lines): self.text(x,y+i*10,line)
        return max(1,len(lines))*10
    def p4(self):
        stride=(self.w+7)//8; data=bytearray(stride*self.h)
        for y in range(self.h):
            for x in range(self.w):
                if self.p[y*self.w+x]: data[y*stride+x//8]|=1<<(7-x%8)
        return f"P4\n{self.w} {self.h}\n".encode("ascii")+bytes(data)

def validate(spec):
    errors=[]
    if spec.get("phase")!="0.3O" or spec.get("schema_version")!="0.3O-1": errors.append("wrong Phase 0.3O schema")
    if not checkhash(spec,"specification_sha256"): errors.append("visual specification digest mismatch")
    if spec.get("coordinate_space")!="ABSTRACT_CANVAS_PIXELS_NOT_GEOGRAPHIC_COORDINATES": errors.append("unexpected coordinate space")
    required=("layout","location_primitives","edge_primitives","measurement_primitives","qualifier_primitives",
              "incomplete_relationship_primitives","context_reference_primitives","source_model_snapshot")
    for k in required:
        if k not in spec: errors.append("missing "+k)
    snap=spec.get("source_model_snapshot",{})
    if isinstance(snap,dict):
        if snap.get("phase")!="0.3N" or snap.get("model_sha256")!=spec.get("input_spatial_model_sha256"): errors.append("source snapshot reference mismatch")
        if not checkhash(snap,"model_sha256"): errors.append("source snapshot digest mismatch")
    return errors

def render(spec):
    errors=validate(spec)
    if errors: raise ValueError("; ".join(errors))
    graph=spec["layout"]["graph_panel"]; gx=int(graph["width"]); gh=int(graph["height"])
    mx=gx+100; measurements=spec["measurement_primitives"]; qualifiers=spec["qualifier_primitives"]
    incomplete=spec["incomplete_relationship_primitives"]; contexts=spec["context_reference_primitives"]
    y1=110+len(measurements)*66; y2=y1+45+len(qualifiers)*58
    y3=y2+30+len(incomplete)*82; y4=y3+30+len(contexts)*82
    right_chars=82; right_width=right_chars*6+60
    w=MARGIN*2+SCALE*(gx+100+right_width)
    h=MARGIN*2+SCALE*(max(gh,y4+40)+50)
    b=Bitmap(w,h)
    def pt(x,y): return MARGIN+int(x)*SCALE,MARGIN+int(y)*SCALE
    b.text(MARGIN,MARGIN,"PHASE 0.3P - SYNTHETIC VISUAL REFERENCE",2)
    b.text(MARGIN,MARGIN+20,"ABSTRACT LAYOUT - NOT GEOGRAPHIC - NOT NATURAL IMAGE")
    split=MARGIN+SCALE*(gx+30); b.line(split,MARGIN+SCALE*70,split,h-MARGIN)
    # Edges, arrowheads and relation labels.
    for e in spec["edge_primitives"]:
        ax,ay=pt(e["from_xy"]["x"],e["from_xy"]["y"]); bx,by=pt(e["to_xy"]["x"],e["to_xy"]["y"])
        b.line(ax,ay,bx,by); angle=math.atan2(by-ay,bx-ax)
        for off in (-0.55,0.55):
            b.line(bx,by,int(bx-10*math.cos(angle+off)),int(by-10*math.sin(angle+off)))
        b.text((ax+bx)//2+8,(ay+by)//2-5,e.get("relation_label_verbatim") or "RELATION")
    # Location markers and labels.
    for n in spec["location_primitives"]:
        x,y=pt(n["x"],n["y"]); b.circle(x,y,10); b.circle(x,y,3,True)
        b.wrap(x+16,y-7,n.get("display_label") or n.get("source_label_verbatim") or n["source_location_id"],38)
        b.text(x-10,y+14,n["source_location_id"])
    # Measurements.
    for m in measurements:
        x,y=pt(m["x"],m["y"]); b.rect(x,y-4,12,12,m["glyph"]=="APPROXIMATE_VALUE")
        b.text(x+20,y-8,m["display_value"]); b.text(x+20,y+3,m["measurement_id"])
    # Qualifier marks, phrase and resolution.
    for q in qualifiers:
        x,y=pt(q["x"],q["y"]); b.rect(x,y-7,14,14,q["shape"]=="SOLID_MARK")
        b.text(x+22,y-8,q["glyph"]+" "+str(q.get("source_phrase_verbatim") or ""))
        b.text(x+22,y+3,q["qualifier_id"]+" "+str(q.get("binding_status")))
    # Incomplete relationships and unresolved context are explicit callouts.
    for i,item in enumerate(incomplete):
        x,y=pt(mx,y2+30+i*82); b.rect(x,y,18,18)
        b.text(x+28,y,"INCOMPLETE "+str(item.get("sentence_id"))+" MISSING "+str(item.get("missing_endpoint")))
        b.text(x+28,y+12,"NO EDGE CREATED")
    for i,item in enumerate(contexts):
        x,y=pt(mx,y3+30+i*82); b.rect(x,y,18,18); b.line(x,y+18,x+18,y)
        b.text(x+28,y,"CONTEXT "+str(item.get("context_reference_id"))+" "+str(item.get("reference_text_verbatim") or ""))
        b.text(x+28,y+12,str(item.get("status") or ""))
    pbm=b.p4()
    ids=[]
    for key in ("location_primitives","edge_primitives","measurement_primitives","qualifier_primitives",
                "incomplete_relationship_primitives","context_reference_primitives"):
        ids.extend(x["primitive_id"] for x in spec[key])
    side={
      "phase":PHASE,"schema_version":SCHEMA,"rendering":"DETERMINISTIC_1BIT_PBM_P4",
      "input_visual_specification_sha256":spec["specification_sha256"],
      "source_model_sha256":spec["input_spatial_model_sha256"],"pbm_sha256":sha(pbm),
      "pbm_dimensions":{"width":b.w,"height":b.h},"pbm_row_stride_bytes":(b.w+7)//8,
      "pixel_polarity":{"0":"white","1":"black"},"primitive_ids_rendered":ids,
      "primitive_count":len(ids),"unsupported_font_characters_replaced_with_question_mark":b.unsupported,
      "text_policy":"UPPERCASE_FIXED_5X7_BITMAP_FONT; UNSUPPORTED GLYPHS BECOME QUESTION MARKS; ORIGINAL TEXT IS IN THE SIDECAR",
      "source_visual_spec_snapshot":spec,
      "limits":[
        "This is a synthetic raster of an abstract graph and callouts, not a natural photograph.",
        "The PBM is not a lossless encoding of source text or the knowledge graph.",
        "The PBM bytes alone do not contain the JSON sidecar or provenance snapshot.",
        "The sidecar retains the complete Phase 0.3O specification and is hash-bound to the PBM.",
        "Unsupported Unicode glyphs are replaced in the raster; exact strings remain in the source snapshot.",
        "No natural-image feature detection, matching, decoding, compression ratio, or semantic accuracy is demonstrated."
      ],
      "natural_image_connection":"A controlled one-bit synthetic visual reference is now available for testing later image-pattern detection methods before attempting natural images. This phase does not encode information into a natural image."
    }
    side["sidecar_sha256"]=objhash(side)
    return pbm,side

def report(side):
    d=side["pbm_dimensions"]
    lines=["# Phase 0.3P — Synthetic PBM Reference Rendering","",
      "- Format: PBM P4 (one-bit binary portable bitmap)",
      f"- Dimensions: {d['width']} × {d['height']} pixels",
      f"- Row stride: {side['pbm_row_stride_bytes']} bytes",
      f"- PBM SHA-256: {side['pbm_sha256']}",
      f"- Input Phase 0.3O SHA-256: {side['input_visual_specification_sha256']}",
      f"- Sidecar SHA-256: {side['sidecar_sha256']}",
      f"- Rendered primitives: {side['primitive_count']}","","## Provenance",
      "- The complete Phase 0.3O specification is retained unchanged in the JSON sidecar.",
      "- Original Unicode text is retained in the sidecar; unsupported glyphs are displayed as question marks.",
      "- The raster is a visual reference, not a lossless encoding of the original text or graph.","",
      "## Natural-image connection","",side["natural_image_connection"],"","## Limits",""]
    lines += ["- "+x for x in side["limits"]]
    return "\n".join(lines)+"\n"

def main():
    p=argparse.ArgumentParser(description="Render Phase 0.3O visual specification to PBM P4.")
    p.add_argument("--input",default="Phase_0_3O/output/phase03o_visual_spec.json")
    p.add_argument("--output-dir",default="Phase_0_3P/output")
    a=p.parse_args()
    try:
        spec=json.loads(Path(a.input).read_text(encoding="utf-8"))
        if not isinstance(spec,dict): raise ValueError("input must be a JSON object")
        pbm,side=render(spec); out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
        (out/"phase03p_reference.pbm").write_bytes(pbm)
        (out/"phase03p_sidecar.json").write_text(json.dumps(side,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        (out/"phase03p_report.md").write_text(report(side),encoding="utf-8")
        print("PHASE 0.3P COMPLETED")
        print(json.dumps(side["pbm_dimensions"]))
        print("Rendered primitives:",side["primitive_count"])
        print("PBM SHA-256:",side["pbm_sha256"])
        print("Sidecar SHA-256:",side["sidecar_sha256"])
        return 0
    except (OSError,ValueError,json.JSONDecodeError) as e:
        print("PHASE 0.3P ERROR:",e,file=sys.stderr); return 1

if __name__=="__main__": raise SystemExit(main())
