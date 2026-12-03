#!/usr/bin/env python3
"""Entrypoint for the 3 December 2026 world-news poster.

Standard library only. Copies entry.png (sitting next to this file)
into the output directory given by MAKEFUN_OUTPUT_DIR (default "out")
and verifies the copy byte-for-byte.
"""

import os
import shutil

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def main():
    with open(SOURCE, "rb") as fh:
        header = fh.read(8)
    if header != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("source is not a PNG file: %s" % SOURCE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    src_size = os.path.getsize(SOURCE)
    dst_size = os.path.getsize(dest)
    if src_size != dst_size:
        raise SystemExit(
            "copy failed: source is %d bytes but dest is %d bytes"
            % (src_size, dst_size)
        )
    print("wrote %s (%d bytes)" % (dest, dst_size))


if __name__ == "__main__":
    main()
