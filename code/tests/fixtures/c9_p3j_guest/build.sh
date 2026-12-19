#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · builds the tiny measuring guest of C9 P3j, POSITION INDEPENDENT (C9-MAINT-15).
# NON-GOAL: no offensive capability. usage: build.sh <outdir> [<link-base>]   (needs gcc with -m32, GNU ld and objcopy; writes <outdir>/idle.img and idle.elf)
# The program works from where it is loaded (-fPIC -fvisibility=hidden), so it runs wherever the box puts the guest's RAM; the optional second word links it at
# another base (the host test of position independence links it at two). The default 0x100000 is the box loader's nominal address. The old absolute build is
# build-absolute.sh. It is linked to an ELF first and flattened by objcopy: a raw-binary link gives the global offset table the value 0 and bakes absolute
# addresses into the data references; the ELF link gives the table its true address and every data reference is the distance from it.
set -euo pipefail
OUT="${1:?outdir}"; BASE="${2:-0x100000}"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; mkdir -p "$OUT"
CF="-m32 -ffreestanding -fPIC -fvisibility=hidden -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx -fno-asynchronous-unwind-tables -O1 -Wall -Wextra -nostdlib"
LD="$OUT/idle.ld"
sed "s/^  \. = 0x100000;/  . = $BASE;/; s/^  \. = 0xFFC00;/  . = ($BASE) - 0x400;/" "$HERE/idle.ld" > "$LD"
gcc $CF -c "$HERE/idle.c" -o "$OUT/idle.o"
gcc -m32 -ffreestanding -fno-pic -fno-pie -fcf-protection=none -c "$HERE/hdr.S" -o "$OUT/hdr.o"
ld -m elf_i386 -z noexecstack --build-id=none --no-warn-rwx-segments -T "$LD" -o "$OUT/idle.elf" "$OUT/hdr.o" "$OUT/idle.o" 2>/dev/null || \
ld -m elf_i386 -z noexecstack --build-id=none -T "$LD" -o "$OUT/idle.elf" "$OUT/hdr.o" "$OUT/idle.o"
objcopy -O binary "$OUT/idle.elf" "$OUT/idle.img"
