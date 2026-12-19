#!/bin/bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. Builds the stick's ONE WORKER: the boxed Linux guest module, in the lab guest. The static init (tools/probe/box/init.c), the one
# declared list of driver files (tools/probe/box/DRIVER-FILES.list), and exactly the listed files, each decompressed from the guest's own module tree, are packed by tools/probe/box/mkblob.py with the stock kernel, the guest's command
# line and its RAM into ONE guest module. The module's command line is the C9-P3l fixture's default AND the box's own word for the message road (awigos_msi=on). Two builds give the same bytes. The kernel image is only READ
# (with sudo, as tools/probe/mkprobe.sh reads it), the module tree is only read. NON-GOAL: no offensive capability. Validate by building twice and reading. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# usage: build-worker.sh <out-dir> [--kernel FILE] [--modroot DIR] [--list FILE] [--mtime N] [--extra-ko NAME]...
#   writes <out-dir>/box-worker.img (NOT worker.img: the GRANT build owns that name) and <out-dir>/box-worker.members (one `<sha256>  <member name>` line for each member of the initramfs, sorted by name).
#   the plant switches, each passed through to the build and each changing the bytes or the members: --mtime N (a fixed mtime other than 0), --extra-ko NAME (one more module in the initramfs that the list does not name),
#   --list FILE (a list other than the declared one).
set -euo pipefail
OUT="${1:?out dir}"; shift
HERE="$(cd "$(dirname "$0")" && pwd)"
LIST="$HERE/DRIVER-FILES.list"; MODROOT="/lib/modules/$(uname -r)"; KERNEL_SRC="/boot/vmlinuz-$(uname -r)"; MTIME=0; EXTRA=()
while [ $# -gt 0 ]; do
    case "$1" in
        --kernel) KERNEL_SRC="${2:?}"; shift 2 ;;
        --modroot) MODROOT="${2:?}"; shift 2 ;;
        --list) LIST="${2:?}"; shift 2 ;;
        --mtime) MTIME="${2:?}"; shift 2 ;;
        --extra-ko) EXTRA+=("${2:?}"); shift 2 ;;
        *) echo "build-worker.sh: unknown option $1" >&2; exit 2 ;;
    esac
done
CMDLINE="console=ttyS0,115200 earlyprintk=serial,ttyS0,115200 rdinit=/init panic=-1 awigos_msi=on"; RAM=128
[ -f "$LIST" ] || { echo "build-worker.sh: no list $LIST" >&2; exit 2; }
mkdir -p "$OUT"
W="$(mktemp -d "$OUT/box-worker-build.XXXXXX")"
trap 'rm -rf -- "$W"' EXIT
sudo -n cat "$KERNEL_SRC" > "$W/vmlinuz"
gcc -static -nostdlib -O2 -fno-pie -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables -fno-tree-loop-distribute-patterns -fno-builtin -s -o "$W/init.elf" "$HERE/init.c"
ARGS=("$W/init.elf=init:100755" "$LIST=drivers.list")
for n in $(awk '!/^#/ && NF {print $1}' "$LIST") "${EXTRA[@]+"${EXTRA[@]}"}"; do
    found="$(find "$MODROOT/kernel" -name "$n.ko.zst")"
    [ "$(printf '%s\n' "$found" | grep -c .)" = 1 ] || { echo "build-worker.sh: $n.ko.zst found $(printf '%s\n' "$found" | grep -c .) times under $MODROOT/kernel" >&2; exit 3; }
    zstd -dc -q "$found" > "$W/$n.ko"
    ARGS+=("$W/$n.ko=m/$n.ko")
done
python3 "$HERE/mkblob.py" --mtime "$MTIME" "$W/vmlinuz" "$CMDLINE" "$RAM" "$W/box-worker.img" "${ARGS[@]}"
# the members' digests: the sha256 of each file as the init reads it, in the archive's name order (the "m" folder carries no bytes)
( for a in "${ARGS[@]}"; do hp="${a%%=*}"; nm="${a#*=}"; nm="${nm%%:*}"; printf '%s  %s\n' "$(sha256sum < "$hp" | cut -d' ' -f1)" "$nm"; done ) | LC_ALL=C sort -k2 > "$W/box-worker.members"
cp "$W/box-worker.img" "$OUT/box-worker.img"
cp "$W/box-worker.members" "$OUT/box-worker.members"
echo "BOX-WORKER sha256 $(sha256sum < "$OUT/box-worker.img" | cut -d' ' -f1) len $(stat -c%s "$OUT/box-worker.img")"
