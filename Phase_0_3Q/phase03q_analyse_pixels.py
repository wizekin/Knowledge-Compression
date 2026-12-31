#!/usr/bin/env python3
"""Phase 0.3Q: pixel-only structural analysis of a PBM P4 reference raster."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
from typing import Any

PHASE, SCHEMA = "0.3Q", "0.3Q-1"
SCALE_FACTORS = (1, 2, 4, 8)

def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def object_sha(value: Any) -> str:
    return sha256(canonical(value).encode("utf-8"))

def digest_valid(document: dict, field: str) -> bool:
    value = dict(document)
    supplied = value.pop(field, None)
    return isinstance(supplied, str) and object_sha(value) == supplied

def parse_p4(data: bytes) -> tuple[int, int, int, bytes]:
    if not data.startswith(b"P4\n"):
        raise ValueError("Input is not a binary PBM P4 image.")
    try:
        end = data.index(b"\n", 3)
        dimensions = data[3:end].split()
        if len(dimensions) != 2:
            raise ValueError
        width, height = map(int, dimensions)
    except (ValueError, IndexError) as exc:
        raise ValueError("Malformed P4 dimensions header.") from exc
    if width <= 0 or height <= 0:
        raise ValueError("PBM dimensions must be positive.")
    stride = (width + 7) // 8
    payload = data[end + 1:]
    if len(payload) != stride * height:
        raise ValueError("PBM payload length mismatch.")
    remainder = width % 8
    if remainder:
        mask = (1 << (8 - remainder)) - 1
        for y in range(height):
            if payload[y * stride + stride - 1] & mask:
                raise ValueError("Non-zero PBM row-padding bits.")
    return width, height, stride, payload

def validate_inputs(pbm: bytes, sidecar: dict) -> tuple[int, int, int, bytes]:
    if sidecar.get("phase") != "0.3P" or sidecar.get("schema_version") != "0.3P-1":
        raise ValueError("Expected a Phase 0.3P-1 sidecar.")
    if not digest_valid(sidecar, "sidecar_sha256"):
        raise ValueError("Phase 0.3P sidecar digest mismatch.")
    if sha256(pbm) != sidecar.get("pbm_sha256"):
        raise ValueError("PBM bytes do not match the sidecar raster digest.")
    width, height, stride, payload = parse_p4(pbm)
    dims = sidecar.get("pbm_dimensions", {})
    if (width, height) != (dims.get("width"), dims.get("height")):
        raise ValueError("PBM dimensions disagree with sidecar.")
    snapshot = sidecar.get("source_visual_spec_snapshot")
    if not isinstance(snapshot, dict) or snapshot.get("phase") != "0.3O":
        raise ValueError("Missing Phase 0.3O source snapshot.")
    if not digest_valid(snapshot, "specification_sha256"):
        raise ValueError("Embedded Phase 0.3O specification digest mismatch.")
    model = snapshot.get("source_model_snapshot")
    if not isinstance(model, dict) or not digest_valid(model, "model_sha256"):
        raise ValueError("Embedded Phase 0.3N model digest mismatch.")
    declared_stride = sidecar.get("pbm_row_stride_bytes", sidecar.get("row_stride_bytes"))
    if declared_stride != stride:
        raise ValueError("PBM row stride disagrees with sidecar.")
    return width, height, stride, payload

class DisjointSet:
    def __init__(self):
        self.parent=[]; self.rank=[]; self.area=[]
        self.xmin=[]; self.xmax=[]; self.ymin=[]; self.ymax=[]; self.runs=[]

    def add(self, x0, x1, y):
        i=len(self.parent); self.parent.append(i); self.rank.append(0)
        self.area.append(x1-x0); self.xmin.append(x0); self.xmax.append(x1-1)
        self.ymin.append(y); self.ymax.append(y); self.runs.append(1)
        return i

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x]=self.parent[self.parent[x]]
            x=self.parent[x]
        return x

    def union(self, a, b):
        a,b=self.find(a),self.find(b)
        if a==b: return
        if self.rank[a]<self.rank[b]: a,b=b,a
        self.parent[b]=a
        if self.rank[a]==self.rank[b]: self.rank[a]+=1
        self.area[a]+=self.area[b]
        self.xmin[a]=min(self.xmin[a],self.xmin[b])
        self.xmax[a]=max(self.xmax[a],self.xmax[b])
        self.ymin[a]=min(self.ymin[a],self.ymin[b])
        self.ymax[a]=max(self.ymax[a],self.ymax[b])
        self.runs[a]+=self.runs[b]

    def summaries(self):
        result=[]
        for i in range(len(self.parent)):
            if self.find(i)==i:
                result.append({
                    "area_pixels":self.area[i],
                    "bbox_xyxy":[self.xmin[i],self.ymin[i],self.xmax[i],self.ymax[i]],
                    "width":self.xmax[i]-self.xmin[i]+1,
                    "height":self.ymax[i]-self.ymin[i]+1,
                    "horizontal_runs":self.runs[i]})
        result.sort(key=lambda x:(-x["area_pixels"],x["bbox_xyxy"][1],x["bbox_xyxy"][0]))
        return result

def analyse_pixels(pbm: bytes) -> dict:
    """Analyse only the PBM raster; this function has no sidecar parameter."""
    width,height,stride,payload=parse_p4(pbm)
    row_projection=[0]*height; col_projection=[0]*width
    factors={f:bytearray(((width+f-1)//f)*((height+f-1)//f)) for f in SCALE_FACTORS}
    factor_width={f:(width+f-1)//f for f in SCALE_FACTORS}
    dsu=DisjointSet(); previous=[]
    run_count=0
    for y in range(height):
        base=y*stride; intervals=[]; x=0; previous_start=0
        while x<width:
            if not (payload[base+(x>>3)] & (1 << (7-(x&7)))):
                x+=1; continue
            x0=x
            while x<width and payload[base+(x>>3)] & (1 << (7-(x&7))):
                x+=1
            x1=x; run_count+=1; row_projection[y]+=x1-x0
            for cx in range(x0,x1): col_projection[cx]+=1
            rid=dsu.add(x0,x1,y)
            # 8-connectivity: intervals separated by at most one white pixel connect.
            while previous_start < len(previous) and previous[previous_start][1] < x0:
                previous_start += 1
            k=previous_start
            while k < len(previous) and previous[k][0] < x1:
                if previous[k][1] >= x0:
                    dsu.union(rid,previous[k][2])
                k += 1
            intervals.append((x0,x1,rid))
            for factor in SCALE_FACTORS:
                ow=factor_width[factor]; oy=y//factor; row=oy*ow
                for ox in range(x0//factor,(x1-1)//factor+1):
                    factors[factor][row+ox]=1
        previous=intervals
    components=dsu.summaries()
    foreground=sum(row_projection); total=width*height
    multiscale={}
    for factor in SCALE_FACTORS:
        cells=len(factors[factor]); occupied=sum(factors[factor])
        multiscale[str(factor)]={
            "cell_width":factor_width[factor],
            "cell_height":(height+factor-1)//factor,
            "occupied_cells":occupied,"total_cells":cells,
            "occupancy_fraction":occupied/cells if cells else 0.0}
    return {
        "dimensions":{"width":width,"height":height},
        "row_stride_bytes":stride,"pixel_count":total,
        "foreground_pixels":foreground,"background_pixels":total-foreground,
        "foreground_fraction":foreground/total,"horizontal_run_count":run_count,
        "row_projection":row_projection,"column_projection":col_projection,
        "connected_components_8":{
            "count":len(components),
            "largest_area_pixels":components[0]["area_pixels"] if components else 0,
            "components_top_200":components[:200]},
        "multiscale_occupancy":multiscale,
        "occupancy_factor_8":factors[8],
    }

def make_p4(width, height, pixels):
    stride=(width+7)//8; packed=bytearray(stride*height)
    for y in range(height):
        for x in range(width):
            if pixels[y*width+x]: packed[y*stride+x//8]|=1<<(7-x%8)
    return f"P4\n{width} {height}\n".encode("ascii")+bytes(packed)

def run(input_pbm, sidecar_path, output_dir):
    pbm=Path(input_pbm).read_bytes()
    sidecar=json.loads(Path(sidecar_path).read_text(encoding="utf-8"))
    if not isinstance(sidecar,dict): raise ValueError("Sidecar must be a JSON object.")
    width,height,stride,_=validate_inputs(pbm,sidecar)
    features=analyse_pixels(pbm)
    occupancy=features.pop("occupancy_factor_8")
    ow=(width+7)//8; oh=(height+7)//8
    occupancy_pbm=make_p4(ow,oh,occupancy)
    payload={
        "phase":PHASE,"schema_version":SCHEMA,
        "analysis_method":"PIXEL_ONLY_HORIZONTAL_RUNS_8_CONNECTED_COMPONENTS_AND_MULTISCALE_OCCUPANCY",
        "input_pbm_sha256":sha256(pbm),"input_sidecar_sha256":sidecar["sidecar_sha256"],
        "dimensions":features["dimensions"],
        "foreground_pixels":features["foreground_pixels"],
        "background_pixels":features["background_pixels"],
        "foreground_fraction":features["foreground_fraction"],
        "horizontal_run_count":features["horizontal_run_count"],
        "connected_components_8":features["connected_components_8"],
        "multiscale_occupancy":features["multiscale_occupancy"],
        "projection_summary":{
            "nonempty_rows":sum(bool(x) for x in features["row_projection"]),
            "nonempty_columns":sum(bool(x) for x in features["column_projection"]),
            "maximum_row_foreground_pixels":max(features["row_projection"],default=0),
            "maximum_column_foreground_pixels":max(features["column_projection"],default=0)},
        "pixel_projection_arrays":{
            "horizontal_foreground_pixels_by_row":features["row_projection"],
            "vertical_foreground_pixels_by_column":features["column_projection"]},
        "occupancy_map":{
            "downsample_factor":8,"width":ow,"height":oh,
            "foreground_rule":"CELL_BLACK_IF_ANY_SOURCE_PIXEL_IN_CELL_IS_BLACK",
            "pbm_sha256":sha256(occupancy_pbm)},
        "sidecar_usage":"PROVENANCE_AND_DIMENSION_VALIDATION_ONLY; NOT PASSED TO PIXEL_ANALYSER",
        "interpretation_limits":[
            "Connected components and projections are pixel-level measurements, not semantic object recognition.",
            "The source is a synthetic raster from an abstract specification, not a natural image.",
            "8-connectivity can merge touching text, lines, and symbols; components are not assumed to equal semantic primitives.",
            "Multi-scale occupancy is a spatial summary, not a learned representation.",
            "No OCR, graph reconstruction, natural-image generalization, decoding, lossless recovery, or compression is demonstrated."]}
    payload["feature_report_sha256"]=object_sha(payload)
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"phase03q_pixel_features.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"phase03q_occupancy_map.pbm").write_bytes(occupancy_pbm)
    report=[
        "# Phase 0.3Q — Pixel-only structural analysis","",
        f"- Input PBM SHA-256: {payload['input_pbm_sha256']}",
        f"- Input sidecar SHA-256: {payload['input_sidecar_sha256']}",
        f"- Dimensions: {width} × {height}",
        f"- Foreground pixels: {payload['foreground_pixels']:,} / {features['pixel_count']:,} ({payload['foreground_fraction']:.6%})",
        f"- Horizontal foreground runs: {payload['horizontal_run_count']:,}",
        f"- 8-connected components: {payload['connected_components_8']['count']:,}",
        f"- Largest component: {payload['connected_components_8']['largest_area_pixels']:,} pixels",
        f"- Occupancy map: {ow} × {oh} pixels (factor 8)",
        f"- Feature report SHA-256: {payload['feature_report_sha256']}","","## Multi-scale occupancy",""]
    for factor,item in payload["multiscale_occupancy"].items():
        report.append(f"- {factor}×{factor} cells: {item['occupied_cells']:,}/{item['total_cells']:,} occupied ({item['occupancy_fraction']:.6%})")
    report += ["","## Natural-image connection","",
        "This phase performs actual pixel-level analysis on the synthetic PBM and produces a multi-scale occupancy map. Foreground segmentation, connected-component analysis, projections, and scale-dependent occupancy can later be evaluated on natural-image inputs. No natural-image performance is claimed.","","## Limits",""]
    report += ["- "+x for x in payload["interpretation_limits"]]
    (out/"phase03q_report.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    print("PHASE 0.3Q COMPLETED")
    print("Foreground pixels:",payload["foreground_pixels"])
    print("Horizontal runs:",payload["horizontal_run_count"])
    print("8-connected components:",payload["connected_components_8"]["count"])
    print("Feature report SHA-256:",payload["feature_report_sha256"])
    return 0

def main():
    parser=argparse.ArgumentParser(description="Analyse PBM pixels without using source semantic data.")
    parser.add_argument("--input-pbm",default="Phase_0_3P/output/phase03p_reference.pbm")
    parser.add_argument("--sidecar",default="Phase_0_3P/output/phase03p_sidecar.json")
    parser.add_argument("--output-dir",default="Phase_0_3Q/output")
    args=parser.parse_args()
    try: return run(args.input_pbm,args.sidecar,args.output_dir)
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        print("PHASE 0.3Q ERROR:",exc,file=sys.stderr); return 1

if __name__=="__main__": raise SystemExit(main())
