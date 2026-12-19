#!/bin/bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · builds the guest module of C9 P3e-A
# on the lab guest (the kernel lives in the guest's /boot and is only READ). NON-GOAL: no offensive capability.
# usage: build.sh <kernel-copy> <cmdline> <ram_mib> <out-module>      (run in this folder; needs gcc and python3)
set -euo pipefail
KERNEL="${1:?kernel copy}"; CMDLINE="${2:?cmdline}"; RAM="${3:?ram mib}"; OUT="${4:?out}"
HERE="$(cd "$(dirname "$0")" && pwd)"
gcc -static -nostdlib -O2 -fno-pie -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables -s -o "$HERE/init.elf" "$HERE/init.c"
python3 "$HERE/mkblob.py" "$KERNEL" "$HERE/init.elf" "$CMDLINE" "$RAM" "$OUT"
