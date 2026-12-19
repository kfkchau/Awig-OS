#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · builds the INTERRUPT PLAYER of C9-IP6b from an act table.
# NON-GOAL: no offensive capability. usage: buildirq.sh <outdir> <iacts.c> [<link-base>]   (needs gcc with -m32, GNU ld and objcopy; writes <outdir>/irqplayer.img)
# The program is position independent (-fPIC -fvisibility=hidden), as buildmem.sh's and buildpi.sh's are; the optional third word links it at another base
# (the host test of position independence links it at two). Linked to an ELF first and flattened by objcopy: a raw-binary link gives the global offset
# table the value 0 and bakes absolute addresses into the data references. The old and the other players' build scripts are untouched.
set -euo pipefail
OUT="${1:?outdir}"; ACTS="${2:?iacts.c}"; BASE="${3:-0x100000}"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; mkdir -p "$OUT"
CF="-m32 -ffreestanding -fPIC -fvisibility=hidden -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx -fno-asynchronous-unwind-tables -O1 -Wall -Wextra -nostdlib"
LD="$OUT/irqplayer.ld"
sed "s/^  \. = 0x100000;/  . = $BASE;/; s/^  \. = 0xFFC00;/  . = ($BASE) - 0x400;/" "$HERE/irqplayer.ld" > "$LD"
gcc $CF -c "$HERE/irqplayer.c" -o "$OUT/irqplayer.o"
gcc $CF -c "$ACTS" -o "$OUT/iacts.o"
gcc -m32 -ffreestanding -fno-pic -fno-pie -fcf-protection=none -c "$HERE/hdr.S" -o "$OUT/irqhdr.o"
ld -m elf_i386 -z noexecstack --build-id=none --no-warn-rwx-segments -T "$LD" -o "$OUT/irqplayer.elf" "$OUT/irqhdr.o" "$OUT/irqplayer.o" "$OUT/iacts.o" 2>/dev/null || \
ld -m elf_i386 -z noexecstack --build-id=none -T "$LD" -o "$OUT/irqplayer.elf" "$OUT/irqhdr.o" "$OUT/irqplayer.o" "$OUT/iacts.o"
objcopy -O binary "$OUT/irqplayer.elf" "$OUT/irqplayer.img"
