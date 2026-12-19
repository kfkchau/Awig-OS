# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# AWIG-SW6-T2 — THE RECORD DISK IN MEMORY ON THE STICK (planning/exec/AWIG-SW6-T2-THE-BODYS-RECORD-DISK-IN-MEMORY-ON-THE-STICK-V2.md;
# archi :11061, :11073, :11075; mtr :11082). Makes ONE file, recdisk.img: the body's own disk form (BODYFS02) with an EMPTY record
# file and the founding pack as entry 1, made by the lab's own maker src/awigos/body/mkdisk.py (build_image, imported, never edited),
# with NO tree files, so the image holds no 'govtree' entry and the shell's files stay read from the tree module. The body, built with
# SHELL_ON_STICK, finds the image as a module by its leading magic BODYFS02 and answers its two sector functions from it.
# The carriage of the image on the stick is another part's (tools/probe/make-stick.sh, mkprobe.sh): this tool writes the file only.
# The image's size is the maker's own (build_image takes none): its header's total_sectors, checked here to equal the file's size.
# NOT an attested member. NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
#
# Usage (from the repo root):
#   python3 tools/probe/mkrecdisk.py <out_recdisk.img>
"""tools/probe/mkrecdisk.py — build recdisk.img, the body's record disk for the stick's memory (AWIG-SW6-T2)."""

import hashlib
import os
import struct
import sys

sys.dont_write_bytecode = True

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, os.pardir, os.pardir))
_SRC = os.path.join(_ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from awigos.body import mkdisk  # noqa: E402

SUPERBLOCK_TOTAL_SECTORS_OFFSET = 32      # struct bfs_super: magic[8] + six u32 (src/awigos/body/disk.h)


def header_total_sectors(img):
    """The size in sectors the image's own header names (superblock offset 32)."""
    return struct.unpack_from("<I", img, SUPERBLOCK_TOTAL_SECTORS_OFFSET)[0]


def build(pack_path=None):
    """-> (image bytes, info) from the lab's own maker: the record file empty, the founding pack as entry 1, no tree files."""
    with open(pack_path or mkdisk.PACK_PATH, "rb") as f:
        pack_bytes = f.read()
    return mkdisk.build_image(pack_bytes, None, None, runmod=None)


def make(out_path, pack_path=None):
    """Write the image to out_path; -> {name, size, sha256, total_sectors}. Raises when the header's size is not the file's."""
    img, info = build(pack_path)
    if header_total_sectors(img) * mkdisk.SECTOR != len(img):
        raise ValueError("the image's header size (%d sectors) is not its length (%d bytes)" % (header_total_sectors(img), len(img)))
    with open(out_path, "wb") as f:
        f.write(img)
    return {"name": os.path.basename(out_path), "size": len(img), "sha256": hashlib.sha256(img).hexdigest(),
            "total_sectors": header_total_sectors(img), "pack_len": info["pack_len"]}


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: mkrecdisk.py <out_recdisk.img>\n")
        return 2
    meta = make(argv[1])
    print("wrote %s: %d sectors, %d bytes, sha256 %s (the record file empty; founding pack %d bytes as entry 1; no tree entry)"
          % (meta["name"], meta["total_sectors"], meta["size"], meta["sha256"], meta["pack_len"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
