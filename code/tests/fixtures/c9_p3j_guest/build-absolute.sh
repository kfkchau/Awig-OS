#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · the OLD ABSOLUTE build of the tiny measuring guest (C9-MAINT-15).
# NON-GOAL: no offensive capability. usage: build-absolute.sh <outdir>      (writes <outdir>/idle.img from idle-absolute.c)
# This is build.sh as it stood before the position-independent rebuild: linked at 0x100000, a stack at 0x180000, tables at 0x240000 and 0x241000.
# It is kept as the PLANT of tests/test_c9_maint15_the_tiny_guests_find_their_base.py (the scan of absolute addresses must find this image); under the
# layout that tells a guest its RAM at the host-physical base it ends by EPT violation at its first access. Never booted in the lab.
set -euo pipefail
OUT="${1:?outdir}"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; mkdir -p "$OUT"
CF="-m32 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx -fno-asynchronous-unwind-tables -O1 -Wall -Wextra -nostdlib"
gcc $CF -c "$HERE/idle-absolute.c" -o "$OUT/idle.o"
gcc $CF -c "$HERE/hdr.S" -o "$OUT/hdr.o"
ld -m elf_i386 -z noexecstack --build-id=none -T "$HERE/idle.ld" --oformat binary -o "$OUT/idle.img" "$OUT/hdr.o" "$OUT/idle.o"
