#!/usr/bin/env python3
"""Render a project-specific Phase-0 view from canonical capsule records.

The layout is currently a fixed display template, but its project names, actors,
values, source identities, dates and claim roles are read from capsule.json.
It is not a generic PBM decoder: the PBM is an output view of the data model.
"""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1400, 1040
BG, INK = 255, 0


def font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def center_text(draw, cx, cy, text, face, spacing=7):
    box = draw.multiline_textbbox((0, 0), text, font=face, align="center", spacing=spacing)
    width, height = box[2] - box[0], box[3] - box[1]
    draw.multiline_text((cx - width / 2, cy - height / 2), text, font=face,
                        fill=INK, align="center", spacing=spacing)


def card(draw, box, heading, body, f_heading, f_body, radius=18, width=3):
    draw.rounded_rectangle(box, radius=radius, outline=INK, width=width)
    x1, y1, x2, y2 = box
    center_text(draw, (x1 + x2) / 2, y1 + 32, heading, f_heading)
    center_text(draw, (x1 + x2) / 2, (y1 + 64 + y2) / 2, body, f_body, spacing=8)


def arrow(draw, p1, p2, width=4, head=18):
    draw.line([p1, p2], fill=INK, width=width)
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    angle = math.atan2(dy, dx)
    left = (p2[0] - head * math.cos(angle - 0.48), p2[1] - head * math.sin(angle - 0.48))
    right = (p2[0] - head * math.cos(angle + 0.48), p2[1] - head * math.sin(angle + 0.48))
    draw.polygon([p2, left, right], fill=INK)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("capsule", type=Path)
    parser.add_argument("--png", type=Path, default=Path("knowledge_capsule_visual.png"))
    parser.add_argument("--pbm", type=Path, default=Path("knowledge_capsule_visual.pbm"))
    args = parser.parse_args()
    obj = json.loads(args.capsule.read_text(encoding="utf-8"))

    concepts = {x["id"]: x for x in obj["concepts"]}
    predicates = {x["id"]: x for x in obj["predicates"]}
    claims = {x["id"]: x for x in obj["claims"]}
    sources = {x["id"]: x for x in obj["sources"]}
    evidence = {x["id"]: x for x in obj["evidence"]}

    def c(concept_id):
        return concepts[concept_id]["label"]

    def arg(claim_id, role):
        value = claims[claim_id]["arguments"][role]
        return c(value) if isinstance(value, str) else str(value)

    def pred(predicate_id):
        return predicates[predicate_id]["label"].replace("_", " ")

    def date_short(value):
        y, m, d = value.split("-")
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        return f"{int(d)} {months[int(m)-1]} {y}"

    def month_year(value):
        y, m = value.split("-")[:2]
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        return f"{months[int(m)-1]} {y}"

    project_id = claims["CL001"]["arguments"]["project"]
    project_name = c(project_id)
    project_date = date_short(sources["S001"]["publication_date"])
    evonik_date = date_short(sources["S002"]["publication_date"])
    acer_date = date_short(sources["S003"]["publication_date"])

    origin = arg("CL003", "origin")
    destination = arg("CL003", "destination")
    producer = arg("CL002", "producer")
    product = arg("CL002", "product")
    pipeline = arg("CL007", "network")
    route_length = c(claims["CL007"]["qualifiers"]["route_length"])
    operators = [arg("CL008", "operator"), arg("CL009", "operator"), arg("CL010", "operator")]
    site = arg("CL011", "site")
    industrial_customer = c("E012")
    first_arrival = claims["CL003"]["qualifiers"]["event_date"]
    first_arrival = date_short(first_arrival)

    unit_count = arg("CL004", "unit_count")
    unit_capacity = arg("CL004", "unit_capacity")
    initial_capacity = arg("CL005", "capacity")
    initial_date = c(claims["CL005"]["arguments"]["date"])
    full_capacity = arg("CL006", "capacity")
    full_capacity_date = c(claims["CL006"]["qualifiers"]["effective_by"])
    rfno = arg("CL022", "standard")

    energy_use = arg("CL012", "use")
    feedstock_use = arg("CL013", "use").replace(" for industrial processes", "")
    site_partners = [arg("CL014", "organisation_1"), arg("CL014", "organisation_2")]
    site_system = "existing site supply"

    fid_date = month_year(c(claims["CL024"]["arguments"]["date"]))
    fids = [arg("CL025", "status"), arg("CL026", "status"), arg("CL027", "status")]
    fid_offtake_short = fids[0].replace(" at FID", "").replace("Offtake", "offtake")
    fid_network_short = fids[1].replace("Hydrogen network ", "").replace(" at FID", "")
    fid_anchor_short = fids[2].replace("Anchor offtake secured after FID", "anchor offtake secured")
    funders = [arg("CL018", "funder"), arg("CL019", "funder"), arg("CL020", "funder")]
    funding_programme = arg("CL021", "programme")

    img = Image.new("L", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_heading, f_body, f_small = font(32), font(19), font(22), font(17), font(15)

    center_text(draw, W / 2, 38, f"KNOWLEDGE CAPSULE  |  {project_name.upper()}", f_title)
    draw.line((48, 78, W - 48, 78), fill=INK, width=2)
    center_text(draw, W / 2, 102, "SHARED CONCEPTS  •  TYPED RELATIONS  •  CONTEXT  •  SOURCE EVIDENCE", f_sub)

    draw.rounded_rectangle((460, 135, 940, 205), radius=18, outline=INK, width=4)
    center_text(draw, W / 2, 170, f"PROJECT {project_id}  |  {project_name}", f_heading)

    boxes = [(65, 270, 425, 440), (520, 270, 880, 440), (975, 270, 1335, 440)]
    card(draw, boxes[0], "PRODUCTION / ORIGIN",
         f"{origin}, {c('E016')}\n{producer}\n{product}", f_heading, f_body)
    route_short = route_length.replace("approximately", "approx.")
    card(draw, boxes[1], "TRANSPORT / NETWORK",
         f"{route_short} pipeline\n{operators[0]} + {operators[1]} + {operators[2]}\n{origin}  →  {destination}", f_heading, f_body)
    card(draw, boxes[2], "INDUSTRIAL DESTINATION",
         f"{site}\n{industrial_customer} / industrial users\nFirst delivery: {first_arrival}", f_heading, f_body)
    arrow(draw, (425, 355), (520, 355))
    arrow(draw, (880, 355), (975, 355))
    center_text(draw, 472, 313, pred("P002").split(" ")[0], f_small, spacing=4)
    center_text(draw, 928, 313, "VIA / TO", f_small, spacing=4)
    draw.line((700, 205, 700, 235), fill=INK, width=3)
    draw.line((245, 235, 1155, 235), fill=INK, width=3)
    for x in (245, 700, 1155):
        arrow(draw, (x, 235), (x, 264), width=3, head=13)

    info = [(65, 500, 425, 735), (520, 500, 880, 735), (975, 500, 1335, 735)]
    card(draw, info[0], "RWE  |  CAPACITY PLAN",
         f"{project_date}\n{unit_count} × {unit_capacity} commissioning\n{initial_capacity} planned by 31 Dec 2026\n{full_capacity} planned from {full_capacity_date}\nEU RFNBO requirements stated", f_heading, f_body)
    card(draw, info[1], "EVONIK  |  INDUSTRIAL USE",
         f"{evonik_date}\nAvailable as:\n{energy_use.lower()} + {feedstock_use.lower()}\n{site_partners[0]} + {site_partners[1]}\nconnect new infrastructure to\n{site_system}\nHydrogen is prepared for use", f_heading, f_body)
    card(draw, info[2], "ACER  |  FID CONTEXT",
         f"{acer_date} report\nFID: {fid_date}\nAt FID: {fid_offtake_short}\nNetwork: {fid_network_short}\nPost-FID: {fid_anchor_short}", f_heading, f_body)

    draw.rounded_rectangle((65, 770, 1335, 830), radius=13, outline=INK, width=3)
    center_text(draw, W / 2, 800,
                f"FUNDING  |  {' + '.join(funders)}  |  {funding_programme} (RWE specifies Hy2Infra)",
                f_small)

    draw.line((48, 855, W - 48, 855), fill=INK, width=2)
    center_text(draw, W / 2, 878, "SOURCE IDENTITIES  |  RELATED, BUT NOT COLLAPSED INTO ONE SOURCE", f_heading)
    source_cards = [
        (65, 910, 425, 1000, "S001  |  RWE", f"{sources['S001']['source_role']}\n{date_short(sources['S001']['publication_date'])}"),
        (520, 910, 880, 1000, "S002  |  EVONIK", f"{sources['S002']['source_role']}\n{date_short(sources['S002']['publication_date'])}"),
        (975, 910, 1335, 1000, "S003  |  ACER", f"{sources['S003']['source_role']}\n{date_short(sources['S003']['publication_date'])}"),
    ]
    for x1, y1, x2, y2, heading, body in source_cards:
        draw.rounded_rectangle((x1, y1, x2, y2), radius=12, outline=INK, width=3)
        center_text(draw, (x1 + x2) / 2, y1 + 23, heading, f_heading)
        center_text(draw, (x1 + x2) / 2, y1 + 61, body.replace("_", " "), f_small, spacing=4)

    img.save(args.png)
    mono = img.convert("1")
    pixels = mono.load()
    payload = bytearray(f"P4\n{W} {H}\n".encode("ascii"))
    row_bytes = (W + 7) // 8
    for y in range(H):
        row = bytearray(row_bytes)
        for x in range(W):
            if pixels[x, y] == 0:
                row[x // 8] |= 1 << (7 - (x % 8))
        payload.extend(row)
    args.pbm.write_bytes(payload)
    if not args.pbm.read_bytes().startswith(b"P4\n"):
        raise RuntimeError("PBM writer failed to create P4 data")
    print(f"Rendered PNG {args.png} and PBM P4 {args.pbm} ({len(payload)} bytes)")

if __name__ == "__main__":
    main()
