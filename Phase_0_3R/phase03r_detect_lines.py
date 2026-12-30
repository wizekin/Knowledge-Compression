#!/usr/bin/env python3
"""Phase 0.3R: deterministic Hough line detection from PBM pixels only."""
from __future__ import annotations
import argparse, json, math, sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from Phase_0_3Q.phase03q_analyse_pixels import parse_p4, sha256, object_sha

PHASE, SCHEMA = "0.3R", "0.3R-1"

def foreground_points(pbm: bytes):
    width, height, stride, payload = parse_p4(pbm)
    points = []
    for y in range(height):
        base = y * stride
        for x in range(width):
            if payload[base + (x >> 3)] & (1 << (7 - (x & 7))):
                points.append((x, y))
    return width, height, points

def hough_accumulator(width, height, points):
    diagonal = math.ceil(math.hypot(width, height))
    rho_count = 2 * diagonal + 1
    cosines = [math.cos(math.radians(t)) for t in range(180)]
    sines = [math.sin(math.radians(t)) for t in range(180)]
    accumulator = [array("I", [0]) * rho_count for _ in range(180)]
    for x, y in points:
        for theta in range(180):
            rho = int(round(x*cosines[theta] + y*sines[theta]))
            accumulator[theta][rho + diagonal] += 1
    return accumulator, diagonal, cosines, sines

def find_peaks(accumulator, diagonal, min_votes, max_peaks):
    candidates = []
    for theta, row in enumerate(accumulator):
        for index, votes in enumerate(row):
            if votes >= min_votes:
                candidates.append((int(votes), theta, index-diagonal))
    candidates.sort(key=lambda item: (-item[0], item[1], item[2]))
    suppressed = set()
    peaks = []
    for votes, theta, rho in candidates:
        if (theta, rho) in suppressed:
            continue
        peaks.append({"votes":votes, "normal_angle_degrees":theta, "rho_pixels":rho})
        if len(peaks) >= max_peaks:
            break
        for dt in range(-2, 3):
            other_theta, other_rho = theta+dt, rho
            if other_theta < 0:
                other_theta += 180
                other_rho = -rho
            elif other_theta >= 180:
                other_theta -= 180
                other_rho = -rho
            for dr in range(-4, 5):
                suppressed.add((other_theta, other_rho+dr))
    return peaks

def segment_support(points, peak, cosine, sine, max_gap, min_length):
    rho = peak["rho_pixels"]
    supported = []
    for x, y in points:
        if abs(x*cosine + y*sine-rho) <= 1.25:
            supported.append((-x*sine+y*cosine, x, y))
    supported.sort()
    groups, current, previous_t = [], [], None
    for item in supported:
        if previous_t is not None and item[0]-previous_t > max_gap:
            if current:
                groups.append(current)
            current = []
        current.append(item)
        previous_t = item[0]
    if current:
        groups.append(current)
    theta = math.radians(peak["normal_angle_degrees"])
    c, s = math.cos(theta), math.sin(theta)
    segments = []
    for group in groups:
        first, last = group[0][0], group[-1][0]
        length = last-first+1.0
        if length < min_length:
            continue
        x1, y1 = rho*c-first*s, rho*s+first*c
        x2, y2 = rho*c-last*s, rho*s+last*c
        segments.append({
            "start_xy":[round(x1,2),round(y1,2)],
            "end_xy":[round(x2,2),round(y2,2)],
            "bbox_xyxy":[round(min(x1,x2),2),round(min(y1,y2),2),
                         round(max(x1,x2),2),round(max(y1,y2),2)],
            "length_pixels":round(length,2),
            "supporting_foreground_pixels":len(group)})
    segments.sort(key=lambda z:(-z["supporting_foreground_pixels"],-z["length_pixels"],z["bbox_xyxy"][1],z["bbox_xyxy"][0]))
    return segments

def detect_lines(pbm: bytes, min_votes=None, max_peaks=80, max_gap=5, min_length=16):
    """Return geometric line candidates using only the PBM byte stream."""
    width, height, points = foreground_points(pbm)
    if max_peaks < 1 or max_gap < 0 or min_length < 1:
        raise ValueError("max_peaks/min_length must be positive and max_gap non-negative.")
    threshold = min_votes if min_votes is not None else max(12, min(width,height)//100)
    if threshold < 1:
        raise ValueError("min_votes must be positive.")
    if not points:
        return {"dimensions":{"width":width,"height":height},"foreground_pixels":0,
                "minimum_votes":threshold,"hough_peak_count":0,"peak_limit_reached":False,"detected_line_count":0,
                "line_segments":[]}
    accumulator, diagonal, cosines, sines = hough_accumulator(width,height,points)
    peaks = find_peaks(accumulator,diagonal,threshold,max_peaks)
    results = []
    for peak in peaks:
        theta=peak["normal_angle_degrees"]
        segments=segment_support(points,peak,cosines[theta],sines[theta],max_gap,min_length)
        if segments:
            results.append({
                "normal_angle_degrees":theta,
                "line_orientation_degrees":(theta+90)%180,
                "rho_pixels":peak["rho_pixels"],"hough_votes":peak["votes"],
                "segments":segments})
    results.sort(key=lambda z:(-z["hough_votes"],z["normal_angle_degrees"],z["rho_pixels"]))
    return {
        "dimensions":{"width":width,"height":height},
        "foreground_pixels":len(points),"minimum_votes":threshold,
        "hough_angle_resolution_degrees":1,
        "hough_peak_count":len(peaks),"peak_limit_reached":len(peaks)>=max_peaks,"detected_line_count":len(results),
        "line_segments":results,
        "detector_parameters":{
            "point_to_line_tolerance_pixels":1.25,
            "peak_suppression_angle_radius_degrees":2,
            "peak_suppression_rho_radius_pixels":4,
            "segment_maximum_projection_gap_pixels":max_gap,
            "segment_minimum_length_pixels":min_length,
            "maximum_hough_peaks":max_peaks}}

def run(input_pbm, output_dir):
    pbm=Path(input_pbm).read_bytes()
    features=detect_lines(pbm)
    payload={
        "phase":PHASE,"schema_version":SCHEMA,
        "analysis_method":"STANDARD_HOUGH_TRANSFORM_WITH_PIXEL_SUPPORT_SEGMENTATION",
        "input_pbm_sha256":sha256(pbm),**features,
        "interpretation_limits":[
            "Detected lines are geometric candidates from pixel votes, not semantic objects.",
            "Text strokes and aligned edges can create line candidates.",
            "The input is the synthetic Phase 0.3P raster, not a natural photograph.",
            "The detector uses one-degree angle bins and a fixed pixel-distance tolerance.",
            "No natural-image generalization, semantic graph reconstruction, text decoding, or compression is demonstrated."]}
    payload["feature_report_sha256"]=object_sha(payload)
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"phase03r_line_features.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    lines=[
        "# Phase 0.3R — Pixel-only geometric line detection","",
        f"- Input PBM SHA-256: {payload['input_pbm_sha256']}",
        f"- Dimensions: {features['dimensions']['width']} × {features['dimensions']['height']}",
        f"- Foreground pixels: {features['foreground_pixels']:,}",
        f"- Minimum Hough votes: {features['minimum_votes']}",
        f"- Hough peaks: {features['hough_peak_count']}",
        f"- Peak limit reached: {features['peak_limit_reached']}",
        f"- Peaks with accepted line segments: {features.get('detected_line_count',0)}",
        f"- Feature report SHA-256: {payload['feature_report_sha256']}","","## Strongest line candidates",""]
    for item in features.get("line_segments",[])[:20]:
        lines.append(f"- Orientation {item['line_orientation_degrees']} degrees; rho {item['rho_pixels']} px; {item['hough_votes']} votes; {len(item['segments'])} segment(s).")
    lines += ["","## Natural-image connection","",
        "Straight edges and elongated structures are common low-level image patterns. Hough voting provides a deterministic geometric detector that can later be evaluated on natural-image edges. This run uses only a synthetic one-bit reference raster.","","## Limits",""]
    lines += ["- "+item for item in payload["interpretation_limits"]]
    (out/"phase03r_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("PHASE 0.3R COMPLETED")
    print("Foreground pixels:",features["foreground_pixels"])
    print("Hough peaks:",features["hough_peak_count"])
    print("Detected line candidates:",features.get("detected_line_count",0))
    print("Feature report SHA-256:",payload["feature_report_sha256"])
    return 0

def main():
    parser=argparse.ArgumentParser(description="Detect geometric lines directly from a PBM raster.")
    parser.add_argument("--input-pbm",default="Phase_0_3P/output/phase03p_reference.pbm")
    parser.add_argument("--output-dir",default="Phase_0_3R/output")
    args=parser.parse_args()
    try:
        return run(args.input_pbm,args.output_dir)
    except (OSError,ValueError) as exc:
        print("PHASE 0.3R ERROR:",exc,file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
