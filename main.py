#!/usr/bin/env python3
"""Regenerate the news-image entry PNG.

Reads the committed entry.png sitting next to this script and writes a
byte-identical copy to the requested output path. The image itself lives
as a file in this repository; nothing about it is embedded in this
script. Standard library only: no network access, no image libraries.
"""

import hashlib
import os
import struct
import sys
import zlib

SOURCE_NAME = "entry.png"
MAX_BYTES = 990 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def read_source():
    path = source_path()
    if not os.path.isfile(path):
        return None, "source image is missing: " + path
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return None, "cannot read source image: %s" % exc
    if not data:
        return None, "source image is empty"
    if len(data) > MAX_BYTES:
        return None, "source image is %d bytes, over the 990 KiB limit" % len(data)
    if data[:8] != PNG_SIGNATURE:
        return None, "source image lacks the PNG signature"
    return data, None


def check_chunk(data, offset):
    """Check one PNG chunk header at offset; return (type, end, error)."""
    if offset + 8 > len(data):
        return None, None, "truncated PNG chunk header"
    length = struct.unpack(">I", data[offset:offset + 4])[0]
    ctype = data[offset + 4:offset + 8]
    end = offset + 12 + length
    if end > len(data):
        return None, None, "truncated PNG chunk %r" % ctype
    stored = struct.unpack(">I", data[end - 4:end])[0]
    actual = zlib.crc32(data[offset + 4:end - 4]) & 0xFFFFFFFF
    if stored != actual:
        return None, None, "bad CRC in PNG chunk %r" % ctype
    return ctype, end, None


def validate_png(data):
    """Guard: the bytes must be a 1024x1024 8-bit RGB/RGBA PNG with IEND."""
    if len(data) < 33:
        return "PNG data too short for an IHDR chunk"
    ctype, end, err = check_chunk(data, 8)
    if err is not None:
        return err
    if ctype != b"IHDR":
        return "first PNG chunk is not IHDR"
    ihdr = data[16:26]
    width, height, depth, colour = struct.unpack(">IIBB", ihdr)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        return "PNG is %dx%d, expected %dx%d" % (
            width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
    if depth != 8:
        return "PNG bit depth is %d, expected 8" % depth
    if colour not in (2, 6):
        return "PNG colour type is %d, expected RGB (2) or RGBA (6)" % colour
    offset = end
    saw_iend = False
    while offset < len(data):
        ctype, end, err = check_chunk(data, offset)
        if err is not None:
            return err
        if ctype == b"IEND":
            saw_iend = True
            if end != len(data):
                return "trailing bytes after IEND"
            break
        offset = end
    if not saw_iend:
        return "PNG has no IEND chunk"
    return None


def output_path():
    """Output file: argv[1], else $MAKEFUN_OUTPUT_DIR/entry.png, else ./entry.png."""
    if len(sys.argv) > 1:
        return sys.argv[1]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, SOURCE_NAME)
    return os.path.join(os.getcwd(), SOURCE_NAME)


def main():
    data, err = read_source()
    if err is not None:
        return fail(err)
    err = validate_png(data)
    if err is not None:
        return fail(err)

    out_path = output_path()
    if os.path.isdir(out_path):
        return fail("output path is a directory: " + out_path)
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if not os.path.isdir(out_dir):
        return fail("output directory does not exist: " + out_dir)
    if not os.access(out_dir, os.W_OK):
        return fail("output directory is not writable: " + out_dir)
    if os.path.exists(out_path):
        try:
            if os.path.samefile(source_path(), out_path):
                return fail("output path is the source image itself")
        except OSError:
            pass

    try:
        with open(out_path, "wb") as handle:
            handle.write(data)
        os.chmod(out_path, 0o644)
    except OSError as exc:
        return fail("cannot write output: %s" % exc)

    try:
        with open(out_path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        return fail("cannot re-read output for verification: %s" % exc)
    if written != data:
        return fail("verification failed: output differs from source")
    digest = hashlib.sha256(written).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (out_path, len(written), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
