#!/usr/bin/env python3
"""Validate a COTE screenshot without third-party packages."""
import argparse
import struct
import sys
import zlib
from pathlib import Path

def validate(path: Path) -> None:
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("invalid PNG signature")
    offset = 8
    width = height = None
    saw_iend = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("truncated PNG chunk")
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        kind = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise ValueError(f"truncated {kind!r} chunk")
        payload = data[offset + 8:offset + 8 + length]
        expected = struct.unpack(">I", data[offset + 8 + length:end])[0]
        actual = zlib.crc32(kind + payload) & 0xffffffff
        if actual != expected:
            raise ValueError(f"CRC mismatch in {kind.decode('ascii', 'replace')}")
        if kind == b"IHDR":
            if length != 13:
                raise ValueError("invalid IHDR length")
            width, height = struct.unpack(">II", payload[:8])
        if kind == b"IEND":
            if length != 0:
                raise ValueError("invalid IEND")
            saw_iend = True
            offset = end
            break
        offset = end
    if not saw_iend or offset != len(data):
        raise ValueError("missing IEND or trailing data")
    if (width, height) != (960, 540):
        raise ValueError(f"expected 960x540 image, got {width}x{height}")
    print(f"PASS PNG integrity: {path} ({width}x{height}, {len(data)} bytes)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    args = parser.parse_args()
    try:
        validate(args.image)
    except (OSError, ValueError) as exc:
        print(f"FAIL PNG integrity: {exc}", file=sys.stderr)
        sys.exit(1)
