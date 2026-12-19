#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · the packer of C9-P3l (RECOVERED, code byte for byte, from the C9-P3h2 spike diff; only comment lines differ). NON-GOAL: no offensive capability.
# Assembles the box's guest module with an initramfs of SEVERAL files: GOVGUES1 | 'LNX1' koff klen ioff ilen ram_mib coff clen | cmdline | kernel | initramfs
# usage: mkblob.py <bzImage> <cmdline> <ram_mib> <out> <host-path>=<name-in-archive>[:octal-mode] ...   (the first file named "init" is /init)
import gzip, io, struct, sys, os

def cpio_newc(files):
    out = bytearray(); ino = 1
    for name, mode, data in files + [("TRAILER!!!", 0, b"")]:
        nm = name.encode() + b"\0"
        out += b"070701" + b"".join(b"%08x" % v for v in (ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(nm), 0))
        out += nm + b"\0" * ((4 - (110 + len(nm)) % 4) % 4)
        out += data + b"\0" * ((4 - len(data) % 4) % 4)
        ino += 1
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as g:
        g.write(bytes(out))
    return buf.getvalue()

kernel, cmdline, ram_mib, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
files = [("m", 0o040755, b"")]
for spec in sys.argv[5:]:
    hp, _, rest = spec.partition("="); nm, _, md = rest.partition(":")
    files.append((nm, int(md, 8) if md else 0o100644, open(hp, "rb").read()))
k = open(kernel, "rb").read(); i = cpio_newc(files); c = cmdline.encode()
koff = 4096; ioff = (koff + len(k) + 4095) & ~4095
hdr = struct.pack("<8sIIIIIIII", b"GOVGUES1", 0x31584E4C, koff, len(k), ioff, len(i), ram_mib, 64, len(c))
blob = bytearray(ioff + len(i)); blob[0:len(hdr)] = hdr; blob[64:64 + len(c) + 1] = c + b"\0"; blob[koff:koff + len(k)] = k; blob[ioff:ioff + len(i)] = i
open(outp, "wb").write(bytes(blob)); print("blob", outp, len(blob), "initramfs", len(i), "ram_mib", ram_mib, "cmdline", cmdline)
