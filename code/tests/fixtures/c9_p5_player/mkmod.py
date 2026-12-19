#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
# C9-IP5: assembles the box's guest module around the player (no initramfs), the layout of tests/fixtures/c9_p3j_guest/mkmod.py:
#   GOVGUES1 | 'LNX1' koff klen ioff ilen ram_mib coff clen (u32 each, little-endian) | cmdline | kernel (the player image)
# usage: mkmod.py <image> <cmdline> <ram_mib> <out>
import struct
import sys

img, cmd, ram, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
k = open(img, "rb").read()
c = cmd.encode()
koff = 4096
ioff = (koff + len(k) + 4095) & ~4095
hdr = struct.pack("<8sIIIIIIII", b"GOVGUES1", 0x31584E4C, koff, len(k), ioff, 0, ram, 64, len(c))
blob = bytearray(ioff)
blob[0:len(hdr)] = hdr
blob[64:64 + len(c) + 1] = c + b"\0"
blob[koff:koff + len(k)] = k
open(out, "wb").write(bytes(blob))
print("module", out, len(blob), "ram_mib", ram, "cmdline", repr(cmd))
