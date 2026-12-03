#!/usr/bin/env python3
"""news-image-20261203 entry: copy the pre-rendered front page to /output/entry.png.

The image (1024x1024 PNG, "THE WORLD IN ONE DAY - Thursday, 3 December 2026",
40 stories, 3 heroes + 4 vignettes, timeline UTC, map + footer) is rendered
offline by render.py in the work folder and shipped as entry.png beside this
file. This program only copies it, with validation, so the graded run needs
no network, no clock, no randomness and no third-party library: Python 3.13
standard library only.

Usage (outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output):
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576          # gate: at most 1 MiB
MAX_WIDTH = 1024               # gate: at most 1024 px wide
MAX_HEIGHT = 1024              # gate: at most 1024 px tall
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"main.py: {message}", file=sys.stderr)
    raise SystemExit(1)


def picture_size(data):
    """(width, height) from the PNG IHDR, or None when the bytes are not a PNG."""
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        return None
    if data[12:16] != b"IHDR":
        return None
    # Guard: the IHDR chunk's CRC must match, else the file is corrupt.
    import zlib
    stored_crc = struct.unpack(">I", data[29:33])[0]
    if zlib.crc32(data[12:29]) & 0xFFFFFFFF != stored_crc:
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    # Guard 1: the source image must exist and be a regular file.
    if not os.path.isfile(source):
        fail(f"entry.png is missing beside main.py ({source})")

    # Guard 2: the source must be non-empty.
    size = os.path.getsize(source)
    if size == 0:
        fail("entry.png is empty")

    # Guard 3: the source must fit the gate's byte cap.
    if size > MAX_BYTES:
        fail(f"entry.png is {size} bytes (max {MAX_BYTES})")

    with open(source, "rb") as fh:
        data = fh.read()

    # Guard 4: the bytes must be a PNG whose IHDR we can read.
    dims = picture_size(data)
    if dims is None:
        fail("entry.png is not a PNG (bad signature or IHDR)")
    width, height = dims

    # Guard 5: the picture must fit the gate's pixel caps.
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        fail(f"entry.png is {width}x{height} (max {MAX_WIDTH}x{MAX_HEIGHT})")
    if width < 1 or height < 1:
        fail(f"entry.png is {width}x{height} (min 1x1)")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)

    # Guard: the output directory must exist and be writable before we write.
    if not os.path.isdir(out_dir):
        fail(f"output directory is not a directory: {out_dir}")
    if not os.access(out_dir, os.W_OK):
        fail(f"output directory is not writable: {out_dir}")
    target = os.path.join(out_dir, "entry.png")

    # Write the output file directly (never via a temp file) and make it
    # world-readable: the grader runs as another user (uid 65534).
    with open(target, "wb") as fh:
        fh.write(data)
    os.chmod(target, 0o644)

    # Guard 7: the written file must have the source's exact size on disk.
    if os.path.getsize(target) != size:
        fail(f"output size {os.path.getsize(target)} != source size {size}")
    with open(target, "rb") as fh:
        written = fh.read()
    if written != data:
        fail("output differs from entry.png after writing")
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        fail("output sha256 differs from entry.png after writing")

    print(f"main.py: wrote {target} "
          f"({len(written)} bytes, {width}x{height}, "
          f"sha256 {hashlib.sha256(written).hexdigest()[:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
