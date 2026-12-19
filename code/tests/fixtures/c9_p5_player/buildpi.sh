#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · builds the POSITION-INDEPENDENT PLAYER of C9-MAINT-15 from an act table.
# NON-GOAL: no offensive capability. usage: buildpi.sh <outdir> <acts.c> [<link-base>]   (needs gcc with -m32, GNU ld and objcopy; writes <outdir>/playerpi.img)
# The program works from where it is loaded (-fPIC -fvisibility=hidden), so it runs wherever the box puts the guest's RAM; the optional third word links it at
# another base (the host test of position independence links it at two). The default 0x100000 is the box loader's nominal address. build.sh (the old
# absolute player, whose module bytes the filed IP5 boots pin) is untouched. Linked to an ELF first and flattened by objcopy, as buildmem.sh does, because a
# raw-binary link gives the global offset table the value 0 and bakes absolute addresses into the data references.
set -euo pipefail
OUT="${1:?outdir}"; ACTS="${2:?acts.c}"; BASE="${3:-0x100000}"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; mkdir -p "$OUT"
CF="-m32 -ffreestanding -fPIC -fvisibility=hidden -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx -fno-asynchronous-unwind-tables -O1 -Wall -Wextra -nostdlib"
LD="$OUT/playerpi.ld"
sed "s/^  \. = 0x100000;/  . = $BASE;/; s/^  \. = 0xFFC00;/  . = ($BASE) - 0x400;/" "$HERE/playerpi.ld" > "$LD"
gcc $CF -c "$HERE/playerpi.c" -o "$OUT/playerpi.o"
gcc $CF -c "$ACTS" -o "$OUT/actspi.o"
gcc -m32 -ffreestanding -fno-pic -fno-pie -fcf-protection=none -c "$HERE/hdr.S" -o "$OUT/hdrpi.o"
ld -m elf_i386 -z noexecstack --build-id=none --no-warn-rwx-segments -T "$LD" -o "$OUT/playerpi.elf" "$OUT/hdrpi.o" "$OUT/playerpi.o" "$OUT/actspi.o" 2>/dev/null || \
ld -m elf_i386 -z noexecstack --build-id=none -T "$LD" -o "$OUT/playerpi.elf" "$OUT/hdrpi.o" "$OUT/playerpi.o" "$OUT/actspi.o"
objcopy -O binary "$OUT/playerpi.elf" "$OUT/playerpi.img"
