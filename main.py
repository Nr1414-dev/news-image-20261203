#!/usr/bin/env python3
"""news-image-20261203 — entry point (FINAL data, locked 4 Dec 2026 08:00 WIB).

Copies the pre-rendered front page ``entry.png`` (1024x1024, 40 stories
from Thursday, 3 December 2026, all times UTC) to the grader output
directory. Python 3.13 standard library only: no network, no clock,
no randomness, no third-party library. Two runs produce byte-identical
output.

Layout of the image (see README.md): blue masthead with the date,
3 hero scenes (Tesla AGM, Huang testimony, GTC close), a UTC timeline,
33 text briefs with region tags and UTC times, 4 picture vignettes,
and a footer naming the date again.
"""

import hashlib
import os
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 990 * 1024  # bounty cap: entry image under 990 KiB


def fail(message):
    print("main.py: error: " + message, file=sys.stderr)
    return 1


def read_entry_png(path):
    """Read and validate the pre-rendered entry image. Returns bytes."""
    if not os.path.isfile(path):
        raise FileNotFoundError("entry image not found: " + path)
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) == 0:
        raise ValueError("entry image is empty: " + path)
    if len(data) > MAX_BYTES:
        raise ValueError(
            "entry image %d bytes exceeds the 990 KiB cap" % len(data)
        )
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("entry image is not a PNG file: " + path)
    return data


def check_png_dimensions(data):
    """Validate the IHDR chunk: 13-byte payload, 1024x1024, CRC correct."""
    if len(data) < 33:
        raise ValueError("entry image too short for a PNG IHDR chunk")
    length = struct.unpack(">I", data[8:12])[0]
    chunk_type = data[12:16]
    if chunk_type != b"IHDR" or length != 13:
        raise ValueError("entry image has no valid IHDR chunk first")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "entry image is %dx%d, expected 1024x1024" % (width, height)
        )
    stored_crc = struct.unpack(">I", data[29:33])[0]
    actual_crc = zlib.crc32(data[12:29]) & 0xFFFFFFFF
    if stored_crc != actual_crc:
        raise ValueError("entry image IHDR CRC mismatch")


def check_png_complete(data):
    """Guard: file must end with a valid IEND chunk, and IHDR must
    describe a normal 8-bit RGB/RGBA image (no interlacing surprises)."""
    if len(data) < 12 or data[-12:-8] != b"\x00\x00\x00\x00":
        raise ValueError("entry image is truncated: no IEND chunk at end")
    if data[-8:-4] != b"IEND":
        raise ValueError("entry image does not end with an IEND chunk")
    stored_crc = struct.unpack(">I", data[-4:])[0]
    if stored_crc != (zlib.crc32(b"IEND") & 0xFFFFFFFF):
        raise ValueError("entry image IEND CRC mismatch")
    bit_depth = data[24]
    color_type = data[25]
    if bit_depth != 8 or color_type not in (2, 6):
        raise ValueError(
            "entry image must be 8-bit RGB/RGBA, got depth %d type %d"
            % (bit_depth, color_type)
        )


def resolve_output_dir():
    """Output directory from MAKEFUN_OUTPUT_DIR, default /output."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not out_dir:
        raise ValueError("MAKEFUN_OUTPUT_DIR is set but empty")
    return out_dir


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, "entry.png")
    try:
        data = read_entry_png(source_path)
        check_png_dimensions(data)
        check_png_complete(data)
        out_dir = resolve_output_dir()
    except (OSError, ValueError) as exc:
        return fail(str(exc))

    if not os.path.isdir(out_dir):
        try:
            os.makedirs(out_dir)
        except OSError as exc:
            return fail("cannot create output dir %s: %s" % (out_dir, exc))
    out_path = os.path.join(out_dir, "entry.png")
    if os.path.isdir(out_path):
        return fail("output path is a directory: " + out_path)
    if os.path.exists(out_path) and os.path.samefile(out_path, source_path):
        return fail("output path is the entry image itself: " + out_path)
    if not os.access(out_dir, os.W_OK):
        return fail("output directory is not writable: " + out_dir)

    with open(out_path, "wb") as handle:
        handle.write(data)
    os.chmod(out_path, 0o644)

    with open(out_path, "rb") as handle:
        written = handle.read()
    if len(written) == 0:
        return fail("written output is empty: " + out_path)
    if written != data:
        return fail("written output differs from entry image")
    digest = hashlib.sha256(written).hexdigest()
    print("entry.png: %d bytes, sha256 %s" % (len(written), digest))
    print("wrote %s (1024x1024, 40 stories, 3 December 2026)" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
