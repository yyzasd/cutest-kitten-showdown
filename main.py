#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown -- entry program.

Writes one AI-generated picture of a kitten to /output/entry.png.

The picture ships in this repository as kitten.png: an original,
AI-generated photograph-style image of a tiny ginger kitten peeking
over a cream knitted blanket, one small paw reaching toward the
viewer as if waving hello, huge amber eyes looking straight into
the camera, warm golden-hour window light, soft bokeh background.
It was made for this bounty and has never been published anywhere
else.

The program copies kitten.png to the required output path and
verifies the result against the bounty's gate before finishing:
a whole PNG, at most 1024 by 1024 pixels, at most 1 MiB
(1,048,576 bytes). Only the standard library is used, so the
program runs in the grading sandbox with no network and no
third-party packages.
"""

import os
import shutil
import struct
import sys

# Bounty gate limits (see RULES.txt / competition.yaml).
MAX_BYTES = 1_048_576
MAX_SIDE_PX = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

SOURCE_NAME = "kitten.png"
OUTPUT_PATH = "/output/entry.png"


def png_dimensions(path):
    """Read (width, height) from a PNG file's IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a whole PNG file: bad magic bytes")
    if header[12:16] != b"IHDR":
        raise ValueError("not a whole PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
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

    # Verify what actually landed at the output path.
    out_size = os.path.getsize(OUTPUT_PATH)
    out_width, out_height = png_dimensions(OUTPUT_PATH)
    assert out_size == size
    assert (out_width, out_height) == (width, height)

    print(f"wrote {OUTPUT_PATH}: PNG {out_width}x{out_height}, "
          f"{out_size} bytes (gate: <=1024x1024, <=1048576 bytes)")
    print("a tiny ginger kitten waves hello from under a blanket")
    return 0


if __name__ == "__main__":
    sys.exit(main())
