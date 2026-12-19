#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · builds the MEMORY PLAYER of C9-IP6a from an act table.
# NON-GOAL: no offensive capability. usage: buildmem.sh <outdir> <macts.c> [<link-base>]   (needs gcc with -m32 and GNU ld; writes <outdir>/memplayer.img)
# The program is position independent (-fPIC -fvisibility=hidden); the optional third word links it at another base (the host test of position
# independence links it at two). The default 0x100000 is the box loader's nominal address. The old port player's build.sh is untouched.
set -euo pipefail
OUT="${1:?outdir}"; ACTS="${2:?macts.c}"; BASE="${3:-0x100000}"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; mkdir -p "$OUT"
CF="-m32 -ffreestanding -fPIC -fvisibility=hidden -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx -fno-asynchronous-unwind-tables -O1 -Wall -Wextra -nostdlib"
LD="$OUT/memplayer.ld"
sed "s/^  \. = 0x100000;/  . = $BASE;/; s/^  \. = 0xFFC00;/  . = ($BASE) - 0x400;/" "$HERE/memplayer.ld" > "$LD"
gcc $CF -c "$HERE/memplayer.c" -o "$OUT/memplayer.o"
gcc $CF -c "$ACTS" -o "$OUT/macts.o"
gcc -m32 -ffreestanding -fno-pic -fno-pie -fcf-protection=none -c "$HERE/hdr.S" -o "$OUT/memhdr.o"
# linked to an ELF first and flattened by objcopy: a raw-binary link gives the global offset table the value 0 and bakes absolute addresses
# into the data references, which is correct at any base only by accident of the stub; the ELF link gives the table its true address and
# every data reference is the distance from it
ld -m elf_i386 -z noexecstack --build-id=none --no-warn-rwx-segments -T "$LD" -o "$OUT/memplayer.elf" "$OUT/memhdr.o" "$OUT/memplayer.o" "$OUT/macts.o" 2>/dev/null || \
ld -m elf_i386 -z noexecstack --build-id=none -T "$LD" -o "$OUT/memplayer.elf" "$OUT/memhdr.o" "$OUT/memplayer.o" "$OUT/macts.o"
objcopy -O binary "$OUT/memplayer.elf" "$OUT/memplayer.img"
