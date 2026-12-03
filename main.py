#!/usr/bin/env python3
"""news-image-20261203 entry: write the 3 December 2026 world-news image.

The finished 1024x1024 PNG is stored in this repository as base64 chunks
(entry.png.b64.part0..5 — split only so no single file is oversized).
This program joins the chunks, decodes them, checks the result really is
the 1024x1024 PNG it should be, and writes it to /output/entry.png.
Standard library only, no network, no randomness, no timestamps: the same
bytes on every run.

The image itself is drawn by build_image.py (Pillow, run at build time);
this entrypoint only reproduces the exact bytes it produced.
"""
import base64
import glob
import os
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)


def read_parts(directory):
    """Join the base64 chunk files in order and decode them to bytes."""
    paths = sorted(glob.glob(os.path.join(directory, "entry.png.b64.part*")))
    if not paths:
        raise SystemExit("no entry.png.b64.part* files found")
    text = []
    for path in paths:
        with open(path, "r", encoding="ascii") as handle:
            text.append(handle.read())
    return base64.b64decode("".join(text))


def check_png(data):
    """Confirm the bytes are a PNG of the expected size (magic + IHDR)."""
    if data[:8] != PNG_MAGIC:
        raise SystemExit("decoded bytes are not a PNG")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise SystemExit("decoded PNG has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit("decoded PNG is %dx%d, expected 1024x1024"
                         % (width, height))
    return width, height


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    image_bytes = read_parts(here)
    if len(image_bytes) == 0:
        print("decoded image is empty", file=sys.stderr)
        return 1
    width, height = check_png(image_bytes)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as out:
        out.write(image_bytes)
    print("wrote /output/entry.png", len(image_bytes), "bytes,",
          "%dx%d" % (width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
