#!/usr/bin/env bash
# Build one guest module for C9 P3c: build.sh <out.img> [probe]
# `probe` adds the undeclared-port read and the outside-address read. Needs gcc/as/ld/objcopy (host or guest).
set -euo pipefail
OUT="${1:?usage: build.sh <out.img> [probe]}"
MODE="${2:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
DEF=""
if [ "$MODE" = "probe" ]; then DEF="-DPROBE"; fi
gcc -m32 -c $DEF -x assembler-with-cpp "$HERE/guest.S" -o "$TMP/guest.o"
ld -m elf_i386 -Ttext 0x1000 --oformat binary -o "$OUT" "$TMP/guest.o"
