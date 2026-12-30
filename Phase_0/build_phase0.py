from __future__ import annotations
import json, hashlib, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent

sources = [
    {
        "id": "S001",
        "title": "GET H2 Nukleus gains momentum: First hydrogen from Lingen reaches Marl",
        "publisher": "RWE Generation SE (joint project-partner announcement)",
        "publisher_type": "project_operator_and_partner_announcement",
        "publication_date": "2026-08-04",
        "url": "https://www.rwe.com/en/press/rwe-generation/2026-08-04-get-h2-nukleus-gains-momentum/",
        "locator_scope": "web_page_line_ranges",
        "captured_excerpt": "The first hydrogen produced in the electrolysis in Lingen, Lower Saxony, has reached Marl in the northern Ruhr area.",
        "capture_note": "Only the short evidence excerpt and claim locators used in this prototype are captured; this is not a full-page archival snapshot. The matching OGE-hosted release is a mirror of the same joint announcement and is not counted as an independent source.",
        "source_role": "producer_and_project_status",
        "relationship_to_project": "RWE is the producer/project participant; release is a joint partner announcement"
    },
    {
        "id": "S002",
        "title": "Hydrogen from Renewable Sources Now Available to Companies at Marl Chemical Park",
        "publisher": "Evonik / C4-Verbund",
        "publisher_type": "industrial_customer_and_site_operator_announcement",
        "publication_date": "2026-12-09",
        "url": "https://c4-chemicals.evonik.com/en/hydrogen-from-renewable-sources-now-available-to-companies-at-marl-chemical-park-318385.html",
        "locator_scope": "web_page_line_ranges",
        "captured_excerpt": "Green hydrogen is now available to companies at Marl Chemical Park.",
        "capture_note": "Only the short evidence excerpt and claim locators used in this prototype are captured; this is not a full-page archival snapshot.",
        "source_role": "industrial_customer_and_downstream_use",
        "relationship_to_project": "Evonik group/SYNEQT/Oxeno are project or site participants; this is a distinct downstream-use perspective, not a fully independent audit"
    },
    {
        "id": "S003",
        "title": "European hydrogen markets — 2026 Monitoring Report",
        "publisher": "ACER — European Union Agency for the Cooperation of Energy Regulators",
        "publisher_type": "independent_eu_regulatory_monitoring_report",
        "publication_date": "2026-11-13",
        "url": "https://www.acer.europa.eu/sites/default/files/documents/Publications/ACER-2026-Monitoring-Report-European-hydrogen-markets.pdf",
        "locator_scope": "report_page_and_table_row",
        "captured_excerpt": "RWE Lingen 300 MW",
        "capture_note": "Only the short evidence excerpt and the relevant table-row facts are captured; this is not a full PDF snapshot. The report describes project conditions at FID and must not be read as a statement of the project's later operating status.",
        "source_role": "independent_market_and_fid_context",
        "relationship_to_project": "Independent EU regulatory monitoring publication"
    }
]

concepts = [
    ("E001", "project", "GET H2 Nukleus"),
    ("E002", "organisation", "RWE Generation SE"),
    ("E003", "location", "Lingen"),
    ("E004", "location", "Marl"),
    ("E005", "substance", "Hydrogen"),
    ("E006", "substance_type", "Renewable hydrogen"),
    ("E007", "facility_type", "Electrolysis plant"),
    ("E008", "infrastructure", "Hydrogen pipeline network"),
    ("E009", "organisation", "Nowega"),
    ("E010", "organisation", "OGE"),
    ("E011", "organisation", "SYNEQT"),
    ("E012", "organisation", "Evonik"),
    ("E013", "facility", "Marl Chemical Park"),
    ("E014", "process", "Industrial production processes"),
    ("E015", "government", "German federal government"),
    ("E016", "state", "Lower Saxony"),
    ("E017", "state", "North Rhine-Westphalia"),
    ("E018", "funding_programme", "IPCEI Hy2Infra"),
    ("E019", "standard", "EU RFNBO requirements"),
    ("E021", "organisation", "Oxeno"),
    ("E022", "infrastructure", "Marl site's existing hydrogen supply system"),
    ("E023", "use_case", "Energy carrier"),
    ("E024", "use_case", "Chemical feedstock for industrial processes"),
    ("E025", "organisation", "ACER"),
    ("E026", "event_type", "Final investment decision (FID)"),
    ("E027", "status", "Offtake not publicly secured at FID"),
    ("E028", "status", "Hydrogen network committed / future at FID"),
    ("E029", "status", "Anchor offtake secured after FID"),
    ("E030", "quantity", "100 MW"),
    ("E031", "quantity", "200 MW"),
    ("E032", "quantity", "300 MW"),
    ("E033", "quantity", "approximately 120 km"),
    ("E034", "date", "2024-09"),
    ("E035", "date", "2026-08-04"),
    ("E036", "date", "2026-12-09"),
    ("E037", "date", "2026-12-31"),
    ("E038", "date", "2027"),
]

predicates = [
    ("P001", "PROJECT_LOCATED_AT", ["project", "location"]),
    ("P002", "PRODUCES", ["producer", "product", "location"]),
    ("P003", "FIRST_DELIVERY_REACHED", ["product", "origin", "destination"]),
    ("P004", "HAS_ELECTROLYSER_CONFIGURATION", ["project", "plant_type", "unit_capacity", "unit_count"]),
    ("P005", "TRANSPORTED_VIA", ["product", "network", "origin", "destination"]),
    ("P006", "NETWORK_OPERATED_BY", ["network", "operator"]),
    ("P007", "AVAILABLE_FOR_USE_AT", ["product", "site", "use"]),
    ("P008", "RECEIVES_FUNDING_FROM", ["project", "funder"]),
    ("P009", "FUNDED_UNDER_PROGRAMME", ["project", "programme"]),
    ("P010", "PLANNED_CAPACITY_BY", ["project", "capacity", "date"]),
    ("P011", "COMPLIES_WITH", ["product", "standard"]),
    ("P012", "CONNECTED_TO_SYSTEM", ["organisation_1", "organisation_2", "system"]),
    ("P013", "SYSTEM_DISTRIBUTES", ["system", "product"]),
    ("P014", "SYSTEM_COMPRESSES", ["system", "product"]),
    ("P015", "PREPARES_PRODUCT_FOR_USE", ["organisation", "product", "use"]),
    ("P016", "HAS_TOTAL_PROJECT_CAPACITY", ["project", "capacity"]),
    ("P017", "FID_OCCURRED", ["project", "date"]),
    ("P018", "OFFTAKE_STATUS_AT_FID", ["project", "status"]),
    ("P019", "NETWORK_STATUS_AT_FID", ["project", "status"]),
    ("P020", "ANCHOR_OFFTAKE_STATUS_AFTER_FID", ["project", "status"]),
    ("P021", "INTEGRATED_VALUE_CHAIN_INCLUDES", ["project", "stage", "location"]),
]

# Evidence IDs are separate from claims so one proposition can be supported by several sources.
evidence = [
    {"id":"EV001","source_id":"S001","locator":"lines 18-20","stance":"supports","excerpt_id":"S001_EX1"},
    {"id":"EV002","source_id":"S001","locator":"line 21","stance":"supports","excerpt_id":"S001_EX2"},
    {"id":"EV003","source_id":"S001","locator":"line 22","stance":"supports","excerpt_id":"S001_EX3"},
    {"id":"EV004","source_id":"S001","locator":"line 26","stance":"supports","excerpt_id":"S001_EX4"},
    {"id":"EV005","source_id":"S001","locator":"line 29","stance":"supports","excerpt_id":"S001_EX5"},
    {"id":"EV006","source_id":"S002","locator":"lines 57-60 and 67-68","stance":"supports","excerpt_id":"S002_EX1"},
    {"id":"EV007","source_id":"S002","locator":"lines 60-68","stance":"supports","excerpt_id":"S002_EX2"},
    {"id":"EV008","source_id":"S002","locator":"lines 69-72","stance":"supports","excerpt_id":"S002_EX3"},
    {"id":"EV009","source_id":"S002","locator":"lines 73-75","stance":"supports","excerpt_id":"S002_EX4"},
    {"id":"EV010","source_id":"S002","locator":"line 74","stance":"supports","excerpt_id":"S002_EX4"},
    {"id":"EV011","source_id":"S003","locator":"report page 12, Figure 7 table, RWE Lingen row; lines 400-409","stance":"supports","excerpt_id":"S003_EX1"},
]

claims = [
    {"id":"CL001","predicate":"P001","arguments":{"project":"E001","location":"E003"},"qualifiers":{"status":"project_site"},"evidence_ids":["EV001","EV009"],"human_gloss":"GET H2 Nukleus is located at Lingen."},
    {"id":"CL002","predicate":"P002","arguments":{"producer":"E002","product":"E006","location":"E003"},"qualifiers":{"time_scope":"reported by 2026-08-04"},"evidence_ids":["EV002","EV009"],"human_gloss":"RWE produces renewable hydrogen at Lingen."},
    {"id":"CL003","predicate":"P003","arguments":{"product":"E006","origin":"E003","destination":"E004"},"qualifiers":{"event_date":"2026-08-04","event_status":"first reported arrival"},"evidence_ids":["EV001"],"human_gloss":"The first hydrogen from electrolysis in Lingen had reached Marl by 4 August 2026."},
    {"id":"CL004","predicate":"P004","arguments":{"project":"E001","plant_type":"E007","unit_capacity":"E030","unit_count":2},"qualifiers":{"status":"under_commissioning","as_of":"2026-08-04"},"evidence_ids":["EV002"],"human_gloss":"Two 100 MW electrolysis plants were being commissioned in Lingen."},
    {"id":"CL005","predicate":"P010","arguments":{"project":"E001","capacity":"E031","date":"E037"},"qualifiers":{"modality":"planned","as_of":"2026-08-04"},"evidence_ids":["EV004"],"human_gloss":"RWE planned to commission 200 MW of electrolysis capacity in Lingen by the end of 2026."},
    {"id":"CL006","predicate":"P016","arguments":{"project":"E001","capacity":"E032"},"qualifiers":{"modality":"planned","effective_by":"E038"},"evidence_ids":["EV004"],"human_gloss":"The GET H2 / RWE Lingen project is described as a 300 MW project, with full capacity scheduled for 2027."},
    {"id":"CL007","predicate":"P005","arguments":{"product":"E006","network":"E008","origin":"E003","destination":"E004"},"qualifiers":{"route_length":"E033","as_of":"2026-08-04"},"evidence_ids":["EV002"],"human_gloss":"Renewable hydrogen is transported from Lingen to Marl through a pipeline network of about 120 kilometres."},
    {"id":"CL008","predicate":"P006","arguments":{"network":"E008","operator":"E009"},"qualifiers":{},"evidence_ids":["EV002","EV009"],"human_gloss":"Nowega operates part of the pipeline network."},
    {"id":"CL009","predicate":"P006","arguments":{"network":"E008","operator":"E010"},"qualifiers":{},"evidence_ids":["EV002","EV009"],"human_gloss":"OGE operates part of the pipeline network."},
    {"id":"CL010","predicate":"P006","arguments":{"network":"E008","operator":"E011"},"qualifiers":{"role_note":"SYNEQT is named alongside the transmission system operators"},"evidence_ids":["EV002"],"human_gloss":"SYNEQT is also named as an operator in the transport chain."},
    {"id":"CL011","predicate":"P007","arguments":{"product":"E006","site":"E013","use":"E014"},"qualifiers":{"as_of":"2026-08-04","availability_wording":"available for industrial production processes"},"evidence_ids":["EV002"],"human_gloss":"The hydrogen had reached Marl Chemical Park and was available for industrial production processes."},
    {"id":"CL012","predicate":"P007","arguments":{"product":"E006","site":"E013","use":"E023"},"qualifiers":{"as_of":"2026-12-09"},"evidence_ids":["EV006"],"human_gloss":"By 9 December 2026, renewable hydrogen was available to companies at Marl as an energy carrier."},
    {"id":"CL013","predicate":"P007","arguments":{"product":"E006","site":"E013","use":"E024"},"qualifiers":{"as_of":"2026-12-09"},"evidence_ids":["EV006"],"human_gloss":"By 9 December 2026, renewable hydrogen was available at Marl as a chemical feedstock for industrial processes."},
    {"id":"CL014","predicate":"P012","arguments":{"organisation_1":"E011","organisation_2":"E021","system":"E022"},"qualifiers":{"as_of":"2026-12-09"},"evidence_ids":["EV007"],"human_gloss":"SYNEQT and Oxeno connected the new hydrogen infrastructure to Marl's existing supply system."},
    {"id":"CL015","predicate":"P013","arguments":{"system":"E022","product":"E006"},"qualifiers":{"as_of":"2026-12-09"},"evidence_ids":["EV008"],"human_gloss":"The existing site infrastructure distributes delivered renewable hydrogen."},
    {"id":"CL016","predicate":"P014","arguments":{"system":"E022","product":"E006"},"qualifiers":{"as_of":"2026-12-09"},"evidence_ids":["EV008"],"human_gloss":"The existing site infrastructure compresses delivered hydrogen."},
    {"id":"CL017","predicate":"P015","arguments":{"organisation":"E021","product":"E006","use":"E024"},"qualifiers":{"as_of":"2026-12-09"},"evidence_ids":["EV008"],"human_gloss":"Oxeno prepares the supplied hydrogen for connected operations and customer applications."},
    {"id":"CL018","predicate":"P008","arguments":{"project":"E001","funder":"E015"},"qualifiers":{"funding_scope":"parts of the project","programme":"E018"},"evidence_ids":["EV003","EV010"],"human_gloss":"Parts of GET H2 Nukleus receive funding from the German federal government."},
    {"id":"CL019","predicate":"P008","arguments":{"project":"E001","funder":"E016"},"qualifiers":{"funding_scope":"parts of the project","programme":"E018"},"evidence_ids":["EV003","EV010"],"human_gloss":"Parts of GET H2 Nukleus receive funding from the state of Lower Saxony."},
    {"id":"CL020","predicate":"P008","arguments":{"project":"E001","funder":"E017"},"qualifiers":{"funding_scope":"parts of the project","programme":"E018"},"evidence_ids":["EV003","EV010"],"human_gloss":"Parts of GET H2 Nukleus receive funding from North Rhine-Westphalia."},
    {"id":"CL021","predicate":"P009","arguments":{"project":"E001","programme":"E018"},"qualifiers":{"funding_scope":"parts of the project"},"evidence_ids":["EV003"],"human_gloss":"The project is supported under the IPCEI Hy2Infra programme."},
    {"id":"CL022","predicate":"P011","arguments":{"product":"E006","standard":"E019"},"qualifiers":{"as_of":"2026-08-04","source_wording":"complies with EU requirements for RFNBO"},"evidence_ids":["EV004"],"human_gloss":"RWE stated that the produced hydrogen complies with EU RFNBO requirements."},
    {"id":"CL023","predicate":"P016","arguments":{"project":"E001","capacity":"E032"},"qualifiers":{"source_contexts":["ACER FID comparison","RWE project update"],"project_label":"RWE Lingen","capacity_scope":"total planned plant capacity"},"evidence_ids":["EV004","EV011"],"human_gloss":"Both RWE and ACER identify the Lingen project at 300 MW; RWE gives 2027 as the planned date for full capacity."},
    {"id":"CL024","predicate":"P017","arguments":{"project":"E001","date":"E034"},"qualifiers":{"date_precision":"month","source_context":"FID table"},"evidence_ids":["EV011"],"human_gloss":"ACER records the RWE Lingen project's FID as September 2024."},
    {"id":"CL025","predicate":"P018","arguments":{"project":"E001","status":"E027"},"qualifiers":{"temporal_scope":"at FID in 2024","epistemic_scope":"not publicly secured at FID"},"evidence_ids":["EV011"],"human_gloss":"ACER reports that public evidence did not show secured demand/offtake at the project's FID."},
    {"id":"CL026","predicate":"P019","arguments":{"project":"E001","status":"E028"},"qualifiers":{"temporal_scope":"at FID in 2024"},"evidence_ids":["EV011"],"human_gloss":"ACER describes the hydrogen network as committed/future at the project's FID."},
    {"id":"CL027","predicate":"P020","arguments":{"project":"E001","status":"E029"},"qualifiers":{"temporal_scope":"after FID","source_context":"ACER FID interpretation"},"evidence_ids":["EV011"],"human_gloss":"ACER's interpretation states that anchor offtake was secured after FID."},
]

contexts = [
    {
        "id": "CTX001",
        "kind": "project_value_chain_context",
        "label": "GET H2 Nukleus: renewable hydrogen from Lingen production to industrial use at Marl",
        "temporal_scope": "FID in September 2024 through source updates published August-December 2026",
        "source_ids": ["S001", "S002", "S003"],
        "claim_ids": [c["id"] for c in claims],
        "purpose": "Keep production, transport, industrial application and historical FID conditions within one navigable context without treating every statement as timeless.",
    }
]
for claim in claims:
    claim["context_id"] = "CTX001"

excerpt_records = [
    {"id":"S001_EX1","source_id":"S001","text":"RWE reports that the first hydrogen made by electrolysis in Lingen had reached Marl.","kind":"paraphrase","locator":"lines 18-20"},
    {"id":"S001_EX2","source_id":"S001","text":"Two 100 MW electrolysis plants were under commissioning; Nowega, OGE and SYNEQT are named in the transport chain.","kind":"paraphrase","locator":"line 21"},
    {"id":"S001_EX3","source_id":"S001","text":"Parts of the project receive federal and state funding under IPCEI Hy2Infra.","kind":"paraphrase","locator":"line 22"},
    {"id":"S001_EX4","source_id":"S001","text":"RWE planned 200 MW by the end of 2026 and 300 MW from 2027; it states RFNBO compliance.","kind":"paraphrase","locator":"line 26"},
    {"id":"S001_EX5","source_id":"S001","text":"The announcement says hydrogen reaching Marl is available for direct industrial use.","kind":"paraphrase","locator":"line 29"},
    {"id":"S002_EX1","source_id":"S002","text":"Evonik reports renewable hydrogen availability at Marl as both an energy carrier and a chemical feedstock.","kind":"paraphrase","locator":"lines 57-60 and 67-68"},
    {"id":"S002_EX2","source_id":"S002","text":"The new hydrogen infrastructure is connected to the site's existing supply system.","kind":"paraphrase","locator":"lines 60-68"},
    {"id":"S002_EX3","source_id":"S002","text":"The existing site system distributes and compresses delivered hydrogen, which Oxeno prepares for connected operations.","kind":"paraphrase","locator":"lines 69-72"},
    {"id":"S002_EX4","source_id":"S002","text":"Evonik describes RWE production at Lingen, transport through the Nowega/OGE pipeline to Marl, and federal/state IPCEI funding.","kind":"paraphrase","locator":"lines 73-75"},
    {"id":"S003_EX1","source_id":"S003","text":"ACER's FID table lists RWE Lingen at 300 MW, FID in September 2024, no publicly secured offtake at FID, a committed/future network, and anchor offtake secured post-FID.","kind":"paraphrase","locator":"report page 12, Figure 7, RWE Lingen column, lines 400-409"},
]

for source in sources:
    related = [e for e in excerpt_records if e["source_id"] == source["id"]]
    blob = json.dumps(related, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    source["evidence_notes_sha256"] = hashlib.sha256(blob).hexdigest()
    source["capture_scope"] = "selected_evidence_excerpts_only"

capsule = {
    "capsule_id": "KC-PHASE0-GETH2-001",
    "format": "Knowledge-Capsule/0.1-demo",
    "created_date": "2026-12-28",
    "subject": "GET H2 Nukleus: renewable hydrogen from Lingen to industrial use in Marl",
    "representation_goal": "semantic_claims_with_provenance",
    "not_a_goal": ["reconstructing source wording", "automatic open-domain text understanding", "proving natural-image path compression"],
    "source_capture_policy": "selected excerpts and cited locators only; not full source snapshots",
    "sources": sources,
    "concepts": [{"id":i,"kind":k,"label":l} for i,k,l in concepts],
    "predicates": [{"id":i,"label":l,"ordered_roles":r} for i,l,r in predicates],
    "evidence_excerpts": excerpt_records,
    "contexts": contexts,
    "evidence": evidence,
    "claims": claims,
    "design_notes": [
        "Concept/entity IDs are independent of labels.",
        "Predicate roles are ordered and typed; reversing roles changes the proposition.",
        "Claims are separate from predicate definitions and evidence records.",
        "A claim may reference multiple evidence records; sources are not collapsed.",
        "Claims can be grouped by a context record without changing their source evidence or temporal qualifiers.",
        "Two publishers do not automatically mean statistically independent evidence; source relationships must be evaluated.",
        "Evidence-note SHA-256 hashes the curated paraphrase/locator bundle, not a full source snapshot.",
        "Temporal qualifiers preserve project state at FID separately from later 2026 events.",
        "Human glosses are review aids; the canonical claim structure is the ID/predicate/argument/qualifier/evidence graph."
    ]
}

# Minimal structural validation: unique identities, resolvable references and role-complete claims.
source_ids = {x["id"] for x in sources}
concept_ids = {x["id"] for x in capsule["concepts"]}
predicate_by_id = {x["id"]: x for x in capsule["predicates"]}
evidence_by_id = {x["id"]: x for x in evidence}
context_ids = {x["id"] for x in contexts}
claim_ids = [x["id"] for x in claims]
assert len(claim_ids) == len(set(claim_ids)), "Duplicate claim ID"
assert len(concept_ids) == len(capsule["concepts"]), "Duplicate concept ID"
assert len(predicate_by_id) == len(capsule["predicates"]), "Duplicate predicate ID"
assert len(evidence_by_id) == len(evidence), "Duplicate evidence ID"
for ev in evidence:
    assert ev["source_id"] in source_ids, f"Unknown source in {ev['id']}"
for cl in claims:
    assert cl["predicate"] in predicate_by_id, f"Unknown predicate in {cl['id']}"
    assert set(cl["arguments"]) == set(predicate_by_id[cl["predicate"]]["ordered_roles"]), f"Role mismatch in {cl['id']}"
    for value in cl["arguments"].values():
        if isinstance(value, str):
            assert value in concept_ids, f"Unknown concept {value} in {cl['id']}"
    for ev_id in cl["evidence_ids"]:
        assert ev_id in evidence_by_id, f"Unknown evidence {ev_id} in {cl['id']}"
    assert cl["context_id"] in context_ids, f"Unknown context in {cl['id']}"
for ctx in contexts:
    assert all(sid in source_ids for sid in ctx["source_ids"]), f"Unknown source in {ctx['id']}"
    assert all(cid in set(claim_ids) for cid in ctx["claim_ids"]), f"Unknown claim in {ctx['id']}"

# Canonical, deterministic JSON bytes for exact comparison.
canonical = json.dumps(capsule, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
(ROOT / "capsule.json").write_bytes(json.dumps(capsule, ensure_ascii=False, sort_keys=True, indent=2).encode("utf-8"))
(ROOT / "capsule.canonical.json").write_bytes(canonical)
(ROOT / "source_excerpts.json").write_text(json.dumps(excerpt_records, ensure_ascii=False, indent=2), encoding="utf-8")

# A readable natural-language baseline carrying the same source metadata and propositions.
lines = [
    "KNOWLEDGE COMPRESSION PHASE 0 — PLAIN-LANGUAGE BASELINE",
    "Subject: GET H2 Nukleus, Lingen to Marl",
    "Scope: same reviewed propositions, source identities, publication dates, URLs, evidence locators and temporal qualifiers as the Knowledge Capsule.",
    "",
]
for s in sources:
    lines += [f"SOURCE {s['id']}: {s['title']}", f"Publisher: {s['publisher']}", f"Publication date: {s['publication_date']}", f"URL: {s['url']}", f"Role: {s['source_role']}", f"Project relationship: {s['relationship_to_project']}", f"Capture scope: {s['capture_scope']}", f"Evidence-note SHA-256 (not source snapshot hash): {s['evidence_notes_sha256']}", ""]
lines += ["CONCEPT REGISTRY"]
for cid, kind, label in concepts:
    lines.append(f"{cid} [{kind}]: {label}")
lines += ["", "PREDICATE DEFINITIONS (role order is significant)"]
for pid, label, roles in predicates:
    lines.append(f"{pid} {label} ({', '.join(roles)})")
lines += ["", "EVIDENCE EXCERPTS (paraphrases with exact source locators)"]
for ex in excerpt_records:
    lines.append(f"{ex['id']} {ex['source_id']} {ex['locator']}: {ex['text']}")
lines += ["", "CONTEXTS"]
for ctx in contexts:
    lines.append(f"{ctx['id']} [{ctx['kind']}]: {ctx['label']}; time={ctx['temporal_scope']}; sources={', '.join(ctx['source_ids'])}; claims={', '.join(ctx['claim_ids'])}; purpose={ctx['purpose']}")
lines += ["", "CLAIMS"]
concept_labels = {cid: f"{label} [{cid}]" for cid, kind, label in concepts}
predicate_labels = {pid: label for pid, label, roles in predicates}
for c in claims:
    evs = [e for e in evidence if e["id"] in c["evidence_ids"]]
    evdesc = "; ".join(f"{next(s['id'] for s in sources if s['id']==e['source_id'])} {e['locator']}" for e in evs)
    argdesc = "; ".join(f"{role}={concept_labels.get(value, str(value))}" for role, value in c["arguments"].items())
    q = "; ".join(f"{k}={v}" for k,v in sorted(c["qualifiers"].items())) or "none"
    lines.append(f"{c['id']} (context {c['context_id']}): {c['human_gloss']} [predicate {predicate_labels[c['predicate']]} {c['predicate']}; arguments {argdesc}; qualifiers {q}; evidence {evdesc}].")
plain = "\n".join(lines) + "\n"
(ROOT / "plain_language_baseline.txt").write_text(plain, encoding="utf-8")

print(f"Wrote capsule with {len(sources)} sources, {len(concepts)} concepts, {len(predicates)} predicates, {len(evidence)} evidence records and {len(claims)} claims.")
