#!/usr/bin/env python3
"""Extract the exact byte stream from a KC data PBM P4 file.

This decoder intentionally accepts only byte-aligned rows (width divisible by 8)
and a raster whose length matches the dimensions exactly. Those constraints are
what make the PBM dimensions sufficient to determine the exact payload bit count.
"""
from __future__ import annotations
import argparse
from pathlib import Path


def parse_p4(data: bytes) -> tuple[int, int, bytes]:
    if not data.startswith(b"P4"):
        raise ValueError("Not a binary PBM P4 file")
    pos = 2

    def skip_ws_comments(i: int) -> int:
        while i < len(data):
            if data[i] in b" \t\r\n\v\f":
                i += 1
            elif data[i] == 35:  # '#': comment through end of line
                newline = data.find(b"\n", i)
                if newline < 0:
                    raise ValueError("Unterminated PBM comment")
                i = newline + 1
            else:
                break
        return i

    def token(i: int) -> tuple[bytes, int]:
        i = skip_ws_comments(i)
        start = i
        while i < len(data) and data[i] not in b" \t\r\n\v\f#":
            i += 1
        if start == i:
            raise ValueError("Incomplete PBM header")
        return data[start:i], i

    w_raw, pos = token(pos)
    h_raw, pos = token(pos)
    try:
        width, height = int(w_raw), int(h_raw)
    except ValueError as exc:
        raise ValueError("Invalid PBM dimensions") from exc
    if width <= 0 or height <= 0:
        raise ValueError("PBM dimensions must be positive")
    if width % 8 != 0:
        raise ValueError("KC data PBM requires width divisible by 8 (no row padding)")

    # Consume exactly the single header/raster separator. CRLF counts as one
    # newline separator; do not skip arbitrary bytes, because raster may begin
    # with a whitespace-valued byte.
    if pos >= len(data) or data[pos] not in b" \t\r\n\v\f":
        raise ValueError("Missing whitespace separator before PBM raster")
    if data[pos:pos+2] == b"\r\n":
        pos += 2
    else:
        pos += 1

    expected = (width // 8) * height
    raster = data[pos:]
    if len(raster) != expected:
        raise ValueError(f"Raster length mismatch: expected {expected}, found {len(raster)}")
    return width, height, raster


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path, help="KC data PBM P4")
    ap.add_argument("output", type=Path, help="reconstructed original byte stream")
    args = ap.parse_args()
    width, height, raster = parse_p4(args.input.read_bytes())
    args.output.write_bytes(raster)
    print(f"Decoded PBM P4 {width}x{height}: {len(raster)} exact bytes / {width*height} bits")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
