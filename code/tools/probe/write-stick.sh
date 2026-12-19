#!/bin/bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# C9-P2i — ONE COMMAND WRITES THE STICK, SAFELY (planning/exec/C9-P2i-THE-OWNERS-FIRST-BOOT.md §2.2, A2; design/61
# B2). The person runs it on his own machine with the stick image make-stick.sh made and the one removable disk
# he names. It refuses every target but ONE WHOLE REMOVABLE USB DISK that nothing has mounted, that is not the
# disk holding /, and that is at least the image's size. It prints the device's vendor, model, serial and size
# and writes only after the person types the device name back exactly. Before and after the write it records
# the sha256 of the first 1 MiB of every OTHER block device. It writes with `dd conv=fsync`, reads the written
# range back and compares its sha256 with the image's. NON-GOAL: no offensive capability. Validate by building
# and reading. Full declaration: SCOPE-STATEMENT.md.
#
# Usage:  tools/probe/write-stick.sh <probe.img> <device>        e.g.  write-stick.sh stick.img /dev/sdb
# Exit:   0 written, read back equal, other devices equal · 2 refused arguments · 7 the target refused (the
#         reason is named: not-block, not-whole-disk, not-removable-usb, root-disk, mounted, too-small,
#         published-hash)
#         · 8 the typed-back name differed · 9 the read-back sha differed · 10 an UNMOUNTED other device's
#         first MiB moved. A device with a filesystem mounted on it (/, /boot, swap) is LIVE: the running system
#         writes its own metadata there, so its before/after is recorded and marked CHANGED-LIVE, never counted.
#
# THE GUARDS, one line each, in this order (each marked `# GUARD:<name>`):
#   not-block          the target is a block device
#   not-whole-disk     lsblk TYPE is disk (a partition, a loop, a mapper device are refused)
#   not-removable-usb  lsblk RM is 1 and TRAN is usb
#   root-disk          the target is not the disk holding / (findmnt / walked up through lsblk's tree)
#   mounted            nothing on the target or any partition of it is mounted (swap included)
#   too-small          the target's size is at least the image's
#   published-hash     SHA256SUMS beside the image, where a line names the image, holds the image's own sha256
#                      (no SHA256SUMS, or no line naming the image: one line says so and the command goes on)
#   typed-back         the person types the device name back, exactly
#
# THE TEST HOOK (A2, the lab guest only). WRITE_STICK_TEST_HOOK holds space-separated entries:
#   usb:<path>    the named LOOP DEVICE (and its partitions) reads as a whole removable usb disk, or the named
#                 REGULAR FILE reads as one (so the not-block guard alone stands between it and a write)
#   fixed:<path>  the named loop device reads as a whole NON-removable disk
#   root:<path>   the named loop device or file is ADDED to the disks holding / (refusals only widen)
# Every entry must name a loop device (/dev/loopN) or a regular file; any other path is refused (exit 2). So the
# hook can make nothing writable but a loop-attached file or a plain file: it never reaches a real disk, and
# it can never remove the real root disk from the refusal. The tool prints that the hook is active.
set -euo pipefail

IMG="${1:-}"
DEV="${2:-}"
[ $# -eq 2 ] && [ -n "$IMG" ] && [ -n "$DEV" ] || { echo "REFUSED: usage: write-stick.sh <probe.img> <device>" >&2; exit 2; }
[ -f "$IMG" ] || { echo "REFUSED: image is not a regular file: $IMG" >&2; exit 2; }
SUDO=""
[ "$(id -u)" -eq 0 ] || SUDO="sudo"

refuse() { echo "REFUSED[$1]: $2" >&2; echo "NOTHING WRITTEN" >&2; exit 7; }

IMG_SIZE="$(stat -c%s "$IMG")"
IMG_SHA="$(sha256sum "$IMG" | cut -d' ' -f1)"

# ── the facts: one python reading of lsblk's whole tree, findmnt's root source, and the test hook ──
FACTS="$(python3 - "$DEV" <<'PYFACTS'
import json, os, re, shlex, stat, subprocess, sys
dev = sys.argv[1]
def out(k, v): print("%s=%s" % (k, shlex.quote(str(v))))
tree = json.loads(subprocess.run(
    ["lsblk", "-J", "-b", "-o", "NAME,PATH,RM,TRAN,TYPE,SIZE,MOUNTPOINTS,VENDOR,MODEL,SERIAL"],
    capture_output=True, text=True, check=True).stdout)["blockdevices"]

def is_loop(p):
    try:
        return bool(re.fullmatch(r"/dev/loop[0-9]+", os.path.realpath(p))) and stat.S_ISBLK(os.stat(p).st_mode)
    except OSError:
        return False

hook = {"usb": [], "fixed": [], "root": []}
for ent in os.environ.get("WRITE_STICK_TEST_HOOK", "").split():
    kind, _, p = ent.partition(":")
    if kind not in hook or not p:
        out("HOOK_BAD", ent); sys.exit(0)
    if not (is_loop(p) or (os.path.isfile(p) and not os.path.islink(p))):
        out("HOOK_BAD", ent); sys.exit(0)
    if kind == "fixed" and not is_loop(p):
        out("HOOK_BAD", ent); sys.exit(0)
    hook[kind].append(os.path.realpath(p) if is_loop(p) else os.path.abspath(p))
out("HOOK_ACTIVE", " ".join("%s:%s" % (k, p) for k in hook for p in hook[k]))

def walk(nodes, chain, fn):
    for n in nodes or []:
        fn(n, chain)
        walk(n.get("children"), chain + [n], fn)

# the hook's overrides (a loop and its partitions)
def override(n, chain):
    paths = [n["path"]] + [c["path"] for c in chain]
    for p in hook["usb"]:
        if p in paths:
            n["rm"], n["tran"] = True, "usb"
            if n["path"] == p: n["type"] = "disk"
    for p in hook["fixed"]:
        if n["path"] == p:
            n["rm"], n["tran"], n["type"] = False, "sata", "disk"
walk(tree, [], override)
for p in hook["usb"]:
    if not is_loop(p):
        tree.append({"name": os.path.basename(p), "path": p, "rm": True, "tran": "usb", "type": "disk",
                     "size": os.path.getsize(p), "mountpoints": [None], "vendor": "test-hook",
                     "model": "regular-file", "serial": None, "file": True})

target = os.path.abspath(dev) if os.path.isfile(dev) else os.path.realpath(dev)
nodes, under = [], set()
def find(n, chain):
    if n["path"] == target:
        nodes.append(n)
walk(tree, [], find)
def mounts(n):
    m = [x for x in (n.get("mountpoints") or []) if x]
    for c in n.get("children") or []:
        m += mounts(c)
    return m
def paths(n):
    s = {n["path"]}
    for c in n.get("children") or []:
        s |= paths(c)
    return s

# the disks holding /: findmnt's source, every occurrence, every ancestor in the tree
src = subprocess.run(["findmnt", "-n", "-o", "SOURCE", "/"], capture_output=True, text=True).stdout.strip()
src = re.sub(r"\[.*\]$", "", src)
src_real = os.path.realpath(src) if src.startswith("/dev/") else src
rootset = set(hook["root"])
def rootfind(n, chain):
    if n["path"] in (src, src_real) or os.path.realpath(n["path"]) == src_real:
        rootset.update([n["path"]] + [c["path"] for c in chain])
walk(tree, [], rootfind)

out("T_LISTED", 1 if nodes else 0)
n = nodes[0] if nodes else {}
for n2 in nodes:
    under |= paths(n2)
out("T_PATH", target)
out("T_TYPE", n.get("type") or "none")
out("T_RM", 1 if n.get("rm") in (True, 1, "1") else 0)
out("T_TRAN", n.get("tran") or "none")
out("T_SIZE", n.get("size") or 0)
out("T_VENDOR", (n.get("vendor") or "").strip() or "-")
out("T_MODEL", (n.get("model") or "").strip() or "-")
out("T_SERIAL", (n.get("serial") or "").strip() or "-")
out("T_MOUNTS", " ".join(sorted(set(m for n2 in nodes for m in mounts(n2)))))
out("T_ROOT", 1 if (target in rootset or os.path.realpath(target) in rootset) else 0)
out("ROOT_SET", " ".join(sorted(rootset)))
others = []
def other(n2, chain):
    if n2.get("file") or n2["path"] in under or n2["path"] in others:
        return
    others.append(n2["path"])
walk(tree, [], other)
out("OTHERS", " ".join(others))
live = []
def livefind(n2, chain):
    if n2["path"] in others and n2["path"] not in live and [x for x in (n2.get("mountpoints") or []) if x]:
        live.append(n2["path"])
walk(tree, [], livefind)
out("LIVE", " ".join(live))
PYFACTS
)"
eval "$FACTS"
[ -z "${HOOK_BAD:-}" ] || { echo "REFUSED: test hook entry names neither a loop device nor a regular file: $HOOK_BAD" >&2; exit 2; }
[ -z "$HOOK_ACTIVE" ] || echo "TEST HOOK ACTIVE (WRITE_STICK_TEST_HOOK): $HOOK_ACTIVE" >&2

[ -b "$DEV" ] || refuse not-block "$DEV is not a block device"   # GUARD:not-block
[ "$T_TYPE" = "disk" ] || refuse not-whole-disk "$DEV is not a whole disk (lsblk type: $T_TYPE)"   # GUARD:not-whole-disk
[ "$T_RM" = "1" ] && [ "$T_TRAN" = "usb" ] || refuse not-removable-usb "$DEV is not a removable usb disk (removable=$T_RM transport=$T_TRAN)"   # GUARD:not-removable-usb
[ "$T_ROOT" = "0" ] || refuse root-disk "$DEV holds / (disks holding /: $ROOT_SET)"   # GUARD:root-disk
[ -z "$T_MOUNTS" ] || refuse mounted "$DEV or a partition of it is mounted at: $T_MOUNTS"   # GUARD:mounted
[ "$T_SIZE" -ge "$IMG_SIZE" ] || refuse too-small "$DEV is $T_SIZE bytes, the image is $IMG_SIZE"   # GUARD:too-small

PUB_NAME="$(basename -- "$IMG")"
PUB_SHA="$(awk -v f="$PUB_NAME" 'length($1)==64 && $1 ~ /^[0-9A-Fa-f]+$/ && substr($0,65,1)==" " && (substr($0,66,1)==" " || substr($0,66,1)=="*") && substr($0,67)==f {print tolower($1); exit}' "$(dirname -- "$IMG")/SHA256SUMS" 2>/dev/null)" || PUB_SHA=""
if [ -z "$PUB_SHA" ]; then
    echo "PUBLISHED: no SHA256SUMS beside the image names $PUB_NAME: compare the sha256 printed below with the published one yourself"
elif [ "$PUB_SHA" = "$IMG_SHA" ]; then
    echo "PUBLISHED: SHA256SUMS names $PUB_NAME: EQUAL"
else
    echo "PUBLISHED: SHA256SUMS names $PUB_NAME: DIFFERENT (published $PUB_SHA, the image $IMG_SHA)"
fi
[ -z "$PUB_SHA" ] || [ "$PUB_SHA" = "$IMG_SHA" ] || refuse published-hash "the image's sha256 differs from the one SHA256SUMS publishes"   # GUARD:published-hash

echo "IMAGE: $IMG size=$IMG_SIZE sha256=$IMG_SHA"
echo "TARGET: $DEV vendor=$T_VENDOR model=$T_MODEL serial=$T_SERIAL size=$T_SIZE removable=$T_RM transport=$T_TRAN"
echo "EVERYTHING ON $DEV WILL BE REPLACED BY THE IMAGE."

firstmib() {   # one line per other device: <path> <sha256 of its first MiB | UNREADABLE>
    local d s
    for d in $OTHERS; do
        s="$($SUDO dd if="$d" bs=1M count=1 status=none 2>/dev/null | sha256sum | cut -d' ' -f1)" || s=""
        [ -n "$s" ] && [ "$s" != "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" ] || s="UNREADABLE"
        echo "$d $s"
    done
}
BEFORE="$(firstmib)"

printf 'Type the device name back to write it (%s): ' "$DEV" >&2
ANSWER=""
IFS= read -r ANSWER || true
[ "$ANSWER" = "$DEV" ] || { echo "REFUSED[typed-back]: typed '$ANSWER', not '$DEV'" >&2; echo "NOTHING WRITTEN" >&2; exit 8; }   # GUARD:typed-back

echo "WRITING: $IMG -> $DEV (dd conv=fsync)"
$SUDO dd if="$IMG" of="$DEV" bs=4M conv=fsync status=none
$SUDO blockdev --flushbufs "$DEV" 2>/dev/null || true
if [ $((IMG_SIZE % 1048576)) -eq 0 ]; then
    RB_SHA="$($SUDO dd if="$DEV" bs=1M count=$((IMG_SIZE / 1048576)) iflag=direct status=none | sha256sum | cut -d' ' -f1)"
else
    RB_SHA="$($SUDO head -c "$IMG_SIZE" "$DEV" | sha256sum | cut -d' ' -f1)"
fi
AFTER="$(firstmib)"

echo "OTHER-DEVICES (first MiB sha256, before -> after; a device with a filesystem mounted on it is LIVE: its own system writes it):"
MOVED=0
while read -r d b; do
    a="$(awk -v d="$d" '$1==d{print $2}' <<<"$AFTER")"
    v="EQUAL"
    if [ "$a" != "$b" ]; then
        case " $LIVE " in
            *" $d "*) v="CHANGED-LIVE (mounted: the running system writes its own filesystem here; recorded, not counted)" ;;
            *) v="CHANGED"; MOVED=1 ;;
        esac
    fi
    echo "OTHER: $d $b -> $a $v"
done <<<"$BEFORE"
echo "READBACK: $RB_SHA (image $IMG_SHA)"
[ "$RB_SHA" = "$IMG_SHA" ] || { echo "READBACK MISMATCH: the device does not hold the image" >&2; exit 9; }
echo "READBACK-MATCH: $DEV holds the image, $IMG_SIZE bytes"
[ "$MOVED" -eq 0 ] || { echo "AN UNMOUNTED DEVICE'S FIRST MiB CHANGED during the write (see OTHER lines)" >&2; exit 10; }
echo "WRITTEN: $DEV"
