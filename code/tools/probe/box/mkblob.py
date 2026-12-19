#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. The packer of the stick's worker: ONE guest module (GOVGUES1 | 'LNX1' koff klen ioff ilen ram_mib coff clen | cmdline | kernel | initramfs) with an initramfs of several files. A PRODUCT COPY of the C9-P3l fixture's packer (tests/fixtures/c9_p3l_linux/mkblob.py, read only): the header, the offsets and the cpio form are the fixture's; the members are SORTED BY NAME and every mtime is one value (0 by default), so two builds give the same bytes. NON-GOAL: no offensive capability. Validate by running it twice. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# usage: mkblob.py [--mtime N] <bzImage> <cmdline> <ram_mib> <out> <host-path>=<name-in-archive>[:octal-mode] ...   (the member named "init" is /init)
import gzip, io, struct, sys


def cpio_newc(files, mtime):
    out = bytearray(); ino = 1
    for name, mode, data in files + [("TRAILER!!!", 0, b"")]:
        nm = name.encode() + b"\0"
        out += b"070701" + b"".join(b"%08x" % v for v in (ino, mode, 0, 0, 1, mtime, len(data), 0, 0, 0, 0, len(nm), 0))
        out += nm + b"\0" * ((4 - (110 + len(nm)) % 4) % 4)
        out += data + b"\0" * ((4 - len(data) % 4) % 4)
        ino += 1
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=mtime) as g:
        g.write(bytes(out))
    return buf.getvalue()


def main(argv):
    mtime = 0
    if len(argv) >= 2 and argv[0] == "--mtime":
        mtime = int(argv[1]); argv = argv[2:]
    kernel, cmdline, ram_mib, outp = argv[0], argv[1], int(argv[2]), argv[3]
    files = [("m", 0o040755, b"")]
    for spec in argv[4:]:
        hp, _, rest = spec.partition("="); nm, _, md = rest.partition(":")
        files.append((nm, int(md, 8) if md else 0o100644, open(hp, "rb").read()))
    files.sort(key=lambda f: f[0])          # the members in NAME order: the same set of files gives the same archive, whatever order they were handed
    k = open(kernel, "rb").read(); i = cpio_newc(files, mtime); c = cmdline.encode()
    koff = 4096; ioff = (koff + len(k) + 4095) & ~4095
    hdr = struct.pack("<8sIIIIIIII", b"GOVGUES1", 0x31584E4C, koff, len(k), ioff, len(i), ram_mib, 64, len(c))
    blob = bytearray(ioff + len(i)); blob[0:len(hdr)] = hdr; blob[64:64 + len(c) + 1] = c + b"\0"; blob[koff:koff + len(k)] = k; blob[ioff:ioff + len(i)] = i
    open(outp, "wb").write(bytes(blob)); print("blob", outp, len(blob), "initramfs", len(i), "ram_mib", ram_mib, "cmdline", cmdline)


if __name__ == "__main__":
    main(sys.argv[1:])
