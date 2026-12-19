#!/bin/bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · builds the guest module of C9-P3m1 (the stage that loads the kernel's USB and
# NVM Express drivers and reads the stick's and the disk's first sectors) on the lab guest: the C9-P3l static /init UNCHANGED, the stage's script as /h2.conf, and the
# kernel's own driver modules the script loads (read from the lab guest's /lib/modules, decompressed here, each sha256 printed), packed by mkblob.py (the C9-P3l
# packer, unchanged) into one deterministic blob. The kernel image and /lib/modules are only READ. NON-GOAL: no offensive capability.
# usage: build.sh <kernel-copy> <both> <out-blob> [<cmdline> [<ram_mib> [<modroot>]]]   (run in this folder; needs gcc, zstd and python3)
# prints: one `KO <name> sha256 <hex> from <path>` line per module, `INIT-ELF sha256 <hex>`, the packer's `blob ...` line, `INITRAMFS sha256 <hex> len <n>`, `BLOB sha256 <hex>`.
set -euo pipefail
KERNEL="${1:?kernel copy}"; STAGE="${2:?both}"; OUT="${3:?out blob}"
CMDLINE="${4:-console=ttyS0,115200 earlyprintk=serial,ttyS0,115200 rdinit=/init panic=-1}"; RAM="${5:-128}"
MODROOT="${6:-/lib/modules/6.8.0-134-generic}"
HERE="$(cd "$(dirname "$0")" && pwd)"
CONF="$HERE/conf-$STAGE.txt"
[ -f "$CONF" ] || { echo "build.sh: no stage script $CONF" >&2; exit 2; }
W="$(mktemp -d "$(dirname "$OUT")/p3m1-build.XXXXXX")"
trap 'rm -rf -- "$W"' EXIT
# the compile line of the recovered C9-P3h3 build.sh, unchanged
gcc -static -nostdlib -O2 -fno-pie -no-pie -fno-stack-protector -fno-asynchronous-unwind-tables -fno-tree-loop-distribute-patterns -fno-builtin -s -o "$W/init.elf" "$HERE/init.c"
echo "INIT-ELF sha256 $(sha256sum < "$W/init.elf" | cut -d' ' -f1)"
ARGS=("$W/init.elf=init:100755" "$CONF=h2.conf")
for m in $(awk '$1=="load"{print $2}' "$CONF"); do
    n="$(basename "$m" .ko)"
    found="$(find "$MODROOT/kernel" -name "$n.ko.zst")"
    [ "$(printf '%s\n' "$found" | grep -c .)" = 1 ] || { echo "build.sh: $n.ko.zst found $(printf '%s\n' "$found" | grep -c .) times under $MODROOT/kernel" >&2; exit 3; }
    zstd -dc -q "$found" > "$W/$n.ko"
    echo "KO $n sha256 $(sha256sum < "$W/$n.ko" | cut -d' ' -f1) from $found"
    ARGS+=("$W/$n.ko=m/$n.ko")
done
python3 "$HERE/mkblob.py" "$KERNEL" "$CMDLINE" "$RAM" "$OUT" "${ARGS[@]}"
python3 - "$OUT" <<'PY'
import hashlib, struct, sys
b = open(sys.argv[1], "rb").read()
_, _, koff, klen, ioff, ilen = struct.unpack("<8sIIIII", b[:28])[:6]
i = b[ioff:ioff + ilen]
print("INITRAMFS sha256 %s len %d (0x%x)" % (hashlib.sha256(i).hexdigest(), ilen, ilen))
print("BLOB sha256 %s len %d" % (hashlib.sha256(b).hexdigest(), len(b)))
PY
