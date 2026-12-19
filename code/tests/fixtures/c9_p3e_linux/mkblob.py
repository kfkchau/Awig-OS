# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · assembles the guest module of C9 P3e-A.
# NON-GOAL: no offensive capability. Reads a kernel image (never modified) and a static /init, writes one module:
#   GOVGUES1 | 'LNX1' koff klen ioff ilen ram_mib coff clen (u32 each, little-endian) | cmdline | kernel | initramfs
# usage: mkblob.py <bzImage> <init-elf> <cmdline> <ram_mib> <out>
import gzip, io, struct, sys


def cpio_newc(files):
    """A gzip'd newc cpio of [(name, mode, bytes)]: deterministic (mtime 0, inode by order, gzip mtime 0)."""
    out = bytearray()
    ino = 1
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


def build(kernel, init, cmdline, ram_mib):
    k = open(kernel, "rb").read()
    i = cpio_newc([("init", 0o100755, open(init, "rb").read())])
    c = cmdline.encode()
    koff = 4096
    ioff = (koff + len(k) + 4095) & ~4095
    hdr = struct.pack("<8sIIIIIIII", b"GOVGUES1", 0x31584E4C, koff, len(k), ioff, len(i), ram_mib, 64, len(c))
    blob = bytearray(ioff + len(i))
    blob[0:len(hdr)] = hdr
    blob[64:64 + len(c) + 1] = c + b"\0"
    blob[koff:koff + len(k)] = k
    blob[ioff:ioff + len(i)] = i
    return bytes(blob)


if __name__ == "__main__":
    kernel, init, cmdline, ram_mib, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    data = build(kernel, init, cmdline, ram_mib)
    open(out, "wb").write(data)
    print("blob", out, len(data), "ram_mib", ram_mib, "cmdline", cmdline)
