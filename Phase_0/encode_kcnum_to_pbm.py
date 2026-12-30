#!/usr/bin/env python3
"""Pack an existing KC Phase-0 byte stream into a PBM P4 pixel bitstream.

Each PBM pixel represents exactly one source bit (MSB first): 1=black, 0=white.
The image width is chosen as a divisor of the total bit count and is always a
multiple of eight, so there is no per-row padding and no payload-length comment.
The P4 raster bytes are therefore byte-for-byte identical to the input stream.
"""
from __future__ import annotations
import argparse
import math
from pathlib import Path


def choose_dimensions(bit_count: int) -> tuple[int, int]:
    if bit_count <= 0 or bit_count % 8:
        raise ValueError("Input must contain a positive whole number of bytes")
    # PBM P4 rows are byte-packed. Choose width=8*k where k divides the number
    # of bytes; pick the factor closest to a square image.
    byte_count = bit_count // 8
    root = math.isqrt(byte_count)
    best_k = 1
    for k in range(1, root + 1):
        if byte_count % k == 0:
            best_k = k
    width = 8 * best_k
    height = byte_count // best_k
    assert width % 8 == 0 and width * height == bit_count
    return width, height


def encode(source: bytes) -> bytes:
    width, height = choose_dimensions(len(source) * 8)
    header = f"P4\n{width} {height}\n".encode("ascii")
    return header + source


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path, help="KC numeric byte stream, e.g. capsule.kcnum")
    ap.add_argument("output", type=Path, help="PBM P4 bitstream output")
    args = ap.parse_args()
    payload = args.input.read_bytes()
    pbm = encode(payload)
    args.output.write_bytes(pbm)
    parts = pbm.split(b"\n", 2)
    dims = parts[1].decode("ascii")
    print(f"Encoded {len(payload)} bytes as PBM P4: {dims} pixels; {len(payload)*8} data bits; {len(pbm)} total bytes")
    print("Raster is the original byte stream verbatim; each pixel is one bit (1=black, 0=white).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
