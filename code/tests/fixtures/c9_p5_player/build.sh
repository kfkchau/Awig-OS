#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · builds the PLAYER of C9-IP5 from an act table.
# NON-GOAL: no offensive capability. usage: build.sh <outdir> <acts.c>    (needs gcc with -m32 and GNU ld; writes <outdir>/player.img)
set -euo pipefail
OUT="${1:?outdir}"; ACTS="${2:?acts.c}"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; mkdir -p "$OUT"
CF="-m32 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fcf-protection=none -mno-sse -mno-mmx -fno-asynchronous-unwind-tables -O1 -Wall -Wextra -nostdlib"
gcc $CF -c "$HERE/player.c" -o "$OUT/player.o"
gcc $CF -c "$ACTS" -o "$OUT/acts.o"
gcc $CF -c "$HERE/hdr.S" -o "$OUT/hdr.o"
ld -m elf_i386 -z noexecstack --build-id=none -T "$HERE/player.ld" --oformat binary -o "$OUT/player.img" "$OUT/hdr.o" "$OUT/player.o" "$OUT/acts.o"
