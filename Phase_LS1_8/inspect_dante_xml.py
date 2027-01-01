"""Stream-inspect DANTE XML structure without assuming an undocumented schema."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ID_LIKE = re.compile(r"(?:^|_)(?:id|sense|entry|lemma|headword|word|pos|grammatical|example)(?:$|_)", re.I)

def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def inspect_xml(source, output, samples_per_path=3, max_text=240):
    source = Path(source)
    counts = Counter()
    samples = {}
    stack = []
    element_stack = []
    root_name = None
    elements = 0
    try:
        for event, element in ET.iterparse(source, events=("start", "end")):
            name = local_name(element.tag)
            if event == "start":
                stack.append(name)
                element_stack.append(element)
                if root_name is None:
                    root_name = name
                elements += 1
                continue
            path = "/" + "/".join(stack)
            counts[path] += 1
            if len(samples.get(path, [])) < samples_per_path:
                attrs = {local_name(key): str(value)[:max_text]
                         for key, value in sorted(element.attrib.items())}
                text = re.sub(r"\s+", " ", element.text or "").strip()
                candidate = {"attributes": attrs, "text": text[:max_text],
                             "text_truncated": len(text) > max_text}
                if attrs or text:
                    samples.setdefault(path, []).append(candidate)
            element.clear()
            if len(element_stack) > 1:
                element_stack[-2].remove(element)
            element_stack.pop()
            stack.pop()
    except ET.ParseError as exc:
        raise ValueError(f"Invalid or truncated DANTE XML: {exc}") from exc
    if root_name is None or elements == 0:
        raise ValueError("DANTE XML is empty")
    report = {
        "format": "KC-LS18-DANTE-XML-STRUCTURE",
        "status": "schema_inspection_only",
        "source": {"filename": source.name, "bytes": source.stat().st_size,
                   "sha256": sha256(source)},
        "xml_root": root_name, "element_count": elements,
        "distinct_paths": len(counts),
        "path_counts": dict(sorted(counts.items())),
        "samples": {key: samples[key] for key in sorted(samples)},
        "id_like_attribute_paths": sorted({
            path for path, records in samples.items()
            if any(ID_LIKE.search(key) for record in records for key in record["attributes"])
        }),
        "interpretation": ("Structural reconnaissance only. No sense/example mapping, "
                           "benchmark labels, or source independence claim is produced."),
    }
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                      encoding="utf-8")
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    report = inspect_xml(args.input, args.output)
    print(json.dumps({"status": report["status"], "xml_root": report["xml_root"],
                      "element_count": report["element_count"],
                      "distinct_paths": report["distinct_paths"],
                      "sha256": report["source"]["sha256"], "output": args.output}, indent=2))

if __name__ == "__main__":
    main()
