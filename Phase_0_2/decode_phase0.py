#!/usr/bin/env python3
"""Independent KC-P0-NUMERIC-1 decoder.

Intentionally separate from the encoder: it reads only the wire-format file
and reconstructs the object without importing encoder code.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

MAGIC = b"KCAP0N\x01"


def read_uvarint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    shift = 0
    while True:
        if pos >= len(data):
            raise ValueError("Unexpected end of file while reading varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if (byte & 0x80) == 0:
            return value, pos
        shift += 7
        if shift > 70:
            raise ValueError("Varint exceeds supported size")


def decode_node(data: bytes, pos: int, strings: list[str]):
    if pos >= len(data):
        raise ValueError("Unexpected end of file while reading value tag")
    tag = data[pos]
    pos += 1
    if tag == 0:
        return None, pos
    if tag == 1:
        return False, pos
    if tag == 2:
        return True, pos
    if tag == 3:
        raw, pos = read_uvarint(data, pos)
        value = raw // 2 if raw % 2 == 0 else -(raw // 2) - 1
        return value, pos
    if tag == 4:
        idx, pos = read_uvarint(data, pos)
        if idx >= len(strings):
            raise ValueError("String-table index out of range")
        return strings[idx], pos
    if tag == 5:
        count, pos = read_uvarint(data, pos)
        items = []
        for _ in range(count):
            item, pos = decode_node(data, pos, strings)
            items.append(item)
        return items, pos
    if tag == 6:
        count, pos = read_uvarint(data, pos)
        result = {}
        for _ in range(count):
            key_idx, pos = read_uvarint(data, pos)
            if key_idx >= len(strings):
                raise ValueError("Dictionary key index out of range")
            key = strings[key_idx]
            value, pos = decode_node(data, pos, strings)
            result[key] = value
        return result, pos
    raise ValueError(f"Unknown type tag: {tag}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    raw = args.input.read_bytes()
    if not raw.startswith(MAGIC):
        raise ValueError("Not a KC-P0-NUMERIC-1 file or unsupported version")
    pos = len(MAGIC)
    count, pos = read_uvarint(raw, pos)
    strings = []
    for _ in range(count):
        size, pos = read_uvarint(raw, pos)
        end = pos + size
        if end > len(raw):
            raise ValueError("Truncated string table")
        strings.append(raw[pos:end].decode("utf-8"))
        pos = end
    obj, pos = decode_node(raw, pos, strings)
    if pos != len(raw):
        raise ValueError(f"Trailing bytes after decoded object: {len(raw) - pos}")
    args.output.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2), encoding="utf-8")
    print(f"Decoded {args.input} -> {args.output} ({len(raw)} bytes; {count} string-table entries)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
