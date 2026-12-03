#!/usr/bin/env python3
"""Reassemble entry.png from its base64 shards and write /output/entry.png.

The poster is stored in this repository as entry.png.b64.part0, .part1, ...
because a single file would be unwieldy to review; each shard is one slice
of the base64 text of the PNG. This program joins the shards in order,
decodes them, checks the result is a whole 1024x1024 PNG, and writes it
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png when set).

Standard library only. No network, no randomness: two runs write the
same bytes.
"""

import base64
import binascii
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHARD_PREFIX = "entry.png.b64.part"
EXPECT_W, EXPECT_H = 1024, 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def shard_paths():
    """Shard files in numeric order: part0, part1, ... until one is missing."""
    found = []
    n = 0
    while True:
        cand = os.path.join(HERE, SHARD_PREFIX + str(n))
        if not os.path.isfile(cand):
            break
        found.append(cand)
        n += 1
    if not found:
        raise SystemExit("no shards found beside main.py "
                         "(looked for %s0)" % SHARD_PREFIX)
    return found


def join_shards(paths):
    chunks = []
    for path in paths:
        with open(path, "rb") as fh:
            chunks.append(fh.read())
    return b"".join(chunks)


def check_png(blob):
    """Verify magic, IHDR size 1024x1024, and the trailing IEND chunk."""
    if blob[:8] != PNG_MAGIC:
        raise SystemExit("decoded bytes are not a PNG (bad magic)")
    if len(blob) < 33 or blob[12:16] != b"IHDR":
        raise SystemExit("PNG has no IHDR chunk where expected")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != (EXPECT_W, EXPECT_H):
        raise SystemExit("PNG is %dx%d, expected %dx%d"
                         % (width, height, EXPECT_W, EXPECT_H))
    if blob[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        raise SystemExit("PNG is truncated: no IEND trailer")


def main():
    text = join_shards(shard_paths())
    try:
        blob = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise SystemExit("shards are not valid base64: %s" % exc)
    check_png(blob)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, "entry.png")
    with open(target, "wb") as fh:
        fh.write(blob)
    print("wrote %s (%d bytes, %dx%d PNG)"
          % (target, len(blob), EXPECT_W, EXPECT_H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
