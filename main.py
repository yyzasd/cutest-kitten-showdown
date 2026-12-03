#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown -- entry program (v2).

Writes one AI-generated picture of a kitten to /output/entry.png.

The picture ships in this repository as kitten.png: an original,
AI-generated photograph-style image of a tiny grey-and-white
kitten with enormous round blue eyes peeking over a soft
blush-pink knitted blanket, one small pink-padded paw stretched
up toward the camera as if reaching out to the viewer, whiskers
catching soft warm morning window light, gentle cream bokeh
behind. It was made fresh for this round of the bounty and has
never been published anywhere else. Title: "A Tiny Paw Reaches
Out".

The program copies kitten.png to the required output path and
verifies the result against the bounty's gate before finishing:
a whole PNG, at most 1024 by 1024 pixels, at most 1 MiB
(1,048,576 bytes). "Whole" is checked structurally, not just by
extension: the PNG magic and IHDR chunk must be present and
intact (CRC-32 verified), and the file must end with a valid IEND
chunk, so a truncated copy can never pass. Only the standard
library is used, so the program runs in the grading sandbox with
no network and no third-party packages.
"""

import os
import shutil
import struct
import sys
import zlib

# Bounty gate limits (see RULES.txt / competition.yaml).
MAX_BYTES = 1_048_576
MAX_SIDE_PX = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

SOURCE_NAME = "kitten.png"
OUTPUT_PATH = "/output/entry.png"


def png_dimensions(path):
    """Validate that ``path`` is a whole PNG and return (width, height).

    Checks, in order: the 8-byte PNG magic, a first chunk named
    IHDR whose CRC-32 matches its contents, and a final 12-byte
    IEND chunk (empty payload, CRC-32 verified), which proves the
    file was not truncated mid-stream. Dimensions come from the
    IHDR payload, never from a hard-coded value.
    """
    with open(path, "rb") as handle:
        header = handle.read(33)
        handle.seek(-12, os.SEEK_END)
        trailer = handle.read(12)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a whole PNG file: bad magic bytes")
    if header[12:16] != b"IHDR":
        raise ValueError("not a whole PNG file: first chunk is not IHDR")
    ihdr_length = struct.unpack(">I", header[8:12])[0]
    if ihdr_length != 13:
        raise ValueError(f"not a whole PNG file: IHDR length is {ihdr_length}, not 13")
    ihdr_crc_stored = struct.unpack(">I", header[29:33])[0]
    ihdr_crc_actual = zlib.crc32(header[12:29]) & 0xFFFFFFFF
    if ihdr_crc_stored != ihdr_crc_actual:
        raise ValueError(
            "not a whole PNG file: IHDR CRC mismatch "
            f"(stored {ihdr_crc_stored:#010x}, computed {ihdr_crc_actual:#010x})"
        )
    width, height = struct.unpack(">II", header[16:24])
    if len(trailer) < 12 or struct.unpack(">I", trailer[:4])[0] != 0:
        raise ValueError("not a whole PNG file: no empty IEND chunk at the end")
    if trailer[4:8] != b"IEND":
        raise ValueError("not a whole PNG file: last chunk is not IEND")
    iend_crc_stored = struct.unpack(">I", trailer[8:12])[0]
    iend_crc_actual = zlib.crc32(b"IEND") & 0xFFFFFFFF
    if iend_crc_stored != iend_crc_actual:
        raise ValueError("not a whole PNG file: IEND CRC mismatch")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        print(f"error: {SOURCE_NAME} is missing from the repository", file=sys.stderr)
        return 1

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        print(f"error: {SOURCE_NAME} is {size} bytes, over the 1 MiB gate",
              file=sys.stderr)
        return 1

    width, height = png_dimensions(source)
    if width > MAX_SIDE_PX or height > MAX_SIDE_PX:
        print(f"error: {SOURCE_NAME} is {width}x{height}, over the "
              f"{MAX_SIDE_PX}x{MAX_SIDE_PX} gate", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    shutil.copyfile(source, OUTPUT_PATH)

    # Verify what actually landed at the output path: same bytes,
    # same dimensions, and a structurally whole PNG (IHDR CRC and
    # IEND trailer re-checked, so a truncated copy fails here).
    out_size = os.path.getsize(OUTPUT_PATH)
    out_width, out_height = png_dimensions(OUTPUT_PATH)
    assert out_size == size
    assert (out_width, out_height) == (width, height)

    print(f"wrote {OUTPUT_PATH}: whole PNG {out_width}x{out_height}, "
          f"{out_size} bytes (gate: <=1024x1024, <=1048576 bytes)")
    print("a tiny grey-and-white kitten reaches a paw out to you")
    return 0


if __name__ == "__main__":
    sys.exit(main())
