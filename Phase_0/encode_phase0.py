#!/usr/bin/env python3
"""KC-P0-NUMERIC-1 encoder: string-table + tagged values + unsigned varints.

This is a deliberately small, inspectable baseline serializer, not the final
Unique Number Formula codec and not a claim of superior compression.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

MAGIC = b"KCAP0N\x01"


def uvarint(n: int) -> bytes:
    if n < 0:
        raise ValueError("uvarint only accepts non-negative integers")
    out = bytearray()
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def zigzag(n: int) -> int:
    return (n << 1) ^ (n >> (n.bit_length() or 1))


def collect_strings(value, out: set[str]) -> None:
    if isinstance(value, str):
        out.add(value)
    elif isinstance(value, list):
        for item in value:
            collect_strings(item, out)
    elif isinstance(value, dict):
        for key, item in value.items():
            out.add(str(key))
            collect_strings(item, out)


def encode_value(value, string_ids: dict[str, int], out: bytearray) -> None:
    if value is None:
        out.append(0)
    elif value is False:
        out.append(1)
    elif value is True:
        out.append(2)
    elif isinstance(value, int):
        out.append(3)
        # Phase-0 dataset uses non-negative integers; retain signed support.
        zz = value * 2 if value >= 0 else (-value * 2 - 1)
        out.extend(uvarint(zz))
    elif isinstance(value, str):
        out.append(4)
        out.extend(uvarint(string_ids[value]))
    elif isinstance(value, list):
        out.append(5)
        out.extend(uvarint(len(value)))
        for item in value:
            encode_value(item, string_ids, out)
    elif isinstance(value, dict):
        out.append(6)
        keys = sorted(value)
        out.extend(uvarint(len(keys)))
        for key in keys:
            out.extend(uvarint(string_ids[str(key)]))
            encode_value(value[key], string_ids, out)
    else:
        raise TypeError(f"Unsupported value type: {type(value).__name__}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    obj = json.loads(args.input.read_text(encoding="utf-8"))
    strings: set[str] = set()
    collect_strings(obj, strings)
    table = sorted(strings)
    ids = {s: i for i, s in enumerate(table)}

    out = bytearray(MAGIC)
    out.extend(uvarint(len(table)))
    for s in table:
        b = s.encode("utf-8")
        out.extend(uvarint(len(b)))
        out.extend(b)
    encode_value(obj, ids, out)
    args.output.write_bytes(out)
    print(f"Encoded {args.input} -> {args.output} ({len(out)} bytes; {len(table)} string-table entries)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
