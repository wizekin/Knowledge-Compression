"""Resilient, validated acquisition of upstream license texts.

Downloads are retried per mirror, validated before publication, and recorded with
SHA-256 so the exact bytes used by a workflow run remain auditable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path


USER_AGENT = "KnowledgeCompression-LS110/1.1 (+https://github.com/wizekin/Knowledge-Compression)"


def download(urls, output, required_text, attempts=4, timeout=30, sleep=time.sleep):
    if not urls:
        raise ValueError("at least one URL is required")
    if attempts < 1 or timeout < 1:
        raise ValueError("attempts and timeout must be positive")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    errors = []
    for url in urls:
        for attempt in range(attempts):
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    payload = response.read()
                decoded = payload.decode("utf-8-sig")
                missing = [token for token in required_text if token.casefold() not in decoded.casefold()]
                if not payload or missing:
                    raise ValueError(f"response failed content validation; missing markers: {missing}")
                digest = hashlib.sha256(payload).hexdigest()
                temporary = output.with_name(output.name + ".part")
                temporary.write_bytes(payload)
                temporary.replace(output)
                report = {
                    "requested_urls": list(urls),
                    "selected_url": url,
                    "sha256": digest,
                    "bytes": len(payload),
                    "attempts_for_selected_url": attempt + 1,
                    "validation_markers": list(required_text),
                }
                output.with_suffix(output.suffix + ".provenance.json").write_text(
                    json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
                )
                return report
            except (OSError, urllib.error.URLError, urllib.error.HTTPError, UnicodeDecodeError, ValueError) as exc:
                errors.append(f"{url} (attempt {attempt + 1}/{attempts}): {type(exc).__name__}: {exc}")
                if attempt + 1 < attempts:
                    sleep(min(2 ** attempt, 8))
    raise RuntimeError("all license download attempts failed:\n" + "\n".join(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", action="append", required=True, help="Primary URL followed by ordered fallbacks")
    parser.add_argument("--output", required=True)
    parser.add_argument("--require", action="append", default=[], help="Required text marker; may be repeated")
    parser.add_argument("--attempts", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args()
    print(json.dumps(download(args.url, args.output, args.require, args.attempts, args.timeout), indent=2))


if __name__ == "__main__":
    main()
