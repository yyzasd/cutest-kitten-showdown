#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — v3 entry.

Writes the entry image to /output/entry.png.

The picture is an original AI-generated image made for this entry: a tiny
cream-and-ginger kitten wrapped snugly in a soft mustard-yellow knitted
blanket, only its round face and one little paw peeking out, huge amber eyes
looking straight at the viewer in warm golden light. It ships in this
repository as kitten.png (1024x1024, under the 1 MiB gate); this program
copies it to /output/entry.png and validates the PNG structure, so the run
is fully deterministic: two runs produce byte-identical output.

Standard library only. No network, no secrets, no reading outside this
repository.
"""

import hashlib
import os
import struct
import sys
import zlib

MAX_BYTES = 1_048_576
MAX_DIM = 1024
SOURCE_NAME = "kitten.png"
OUTPUT_PATH = "/output/entry.png"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_png(data: bytes) -> tuple[int, int]:
    """Validate PNG structure; return (width, height). Raises on any defect."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"file is {len(data)} bytes, over the {MAX_BYTES} limit")
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    pos = 8
    width = height = None
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated PNG chunk header")
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        if pos + 12 + length > len(data):
            raise ValueError(f"truncated PNG chunk {ctype!r}")
        chunk_data = data[pos + 8:pos + 8 + length]
        crc_stored, = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        crc_actual = zlib.crc32(ctype + chunk_data) & 0xFFFFFFFF
        if crc_stored != crc_actual:
            raise ValueError(f"bad CRC in PNG chunk {ctype!r}")
        if ctype == b"IHDR":
            if length != 13:
                raise ValueError("bad IHDR length")
            width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk_data[:10])
            if width > MAX_DIM or height > MAX_DIM:
                raise ValueError(f"image is {width}x{height}, over the {MAX_DIM}x{MAX_DIM} limit")
            if width == 0 or height == 0:
                raise ValueError("image has a zero dimension")
        elif ctype == b"IEND":
            seen_iend = True
            break
        pos += 12 + length
    if width is None:
        raise ValueError("PNG has no IHDR chunk")
    if not seen_iend:
        raise ValueError("PNG has no IEND chunk")
    return width, height


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE_NAME)
    with open(source_path, "rb") as f:
        data = f.read()

    width, height = validate_png(data)

    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as f:
        f.write(data)

    # Re-read what was written and confirm it is exactly the validated bytes.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        raise ValueError("written output does not match the validated image")

    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {OUTPUT_PATH}: {width}x{height} PNG, "
          f"{len(data)} bytes, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
