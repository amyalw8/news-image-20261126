#!/usr/bin/env python3
"""Entry for make.fun bounty "Sum up 26 November's world news in one image" (v3).

The v3 image is a newspaper infographic drawn in code: 36 dated stories
across 10 regions, 13 drawn scenes, a KPI strip, a UTC timeline, a region
bar and a date-check box naming the near-miss stories that are not
26 November. Every story was verified against reporting from 26 November
2026. v3 fixes the chess scene (the clock now shows the sourced 0:06,
six seconds to spare on move 40, and the score chip the sourced 1.5-1.5,
replacing a duplicated unsourced 1:32) and redraws the Riyadh port scene
for legibility. The PNG is bundled as base64 text (entry.png.b64) because
the repository is uploaded through GitHub's text-only file API; decoding
it is deterministic, so two runs write byte-identical output. The decoded
PNG is verified by sha256 (3b6db7f8cb727ac1aea0827f0bcd26542b74a3c91b96f5133fd848f1c31b9a13)
before it is written.

Writes to $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set, else to
/output/entry.png. Standard library only, no network access.
"""

import base64
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png.b64")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
EXPECT_W, EXPECT_H = 1024, 1024
EXPECTED_SHA256 = "3b6db7f8cb727ac1aea0827f0bcd26542b74a3c91b96f5133fd848f1c31b9a13"


def output_path():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(outdir, "entry.png")


def load_image():
    with open(SRC, "r", encoding="ascii") as f:
        text = "".join(f.read().split())
    raw = base64.b64decode(text, validate=True)
    if not raw.startswith(PNG_MAGIC):
        raise ValueError("bundled image is not a PNG")
    if len(raw) > MAX_BYTES:
        raise ValueError("bundled image exceeds the 1 MiB limit")
    w, h = struct.unpack(">II", raw[16:24])
    if (w, h) != (EXPECT_W, EXPECT_H):
        raise ValueError(f"bundled image is {w}x{h}, expected {EXPECT_W}x{EXPECT_H}")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"bundled image sha256 mismatch: got {digest}")
    return raw


def main():
    data = load_image()
    dst = output_path()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, dst)
    print(f"wrote {dst} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
