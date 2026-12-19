#!/bin/bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# C9 P1b — THE PROBE IMAGE, ONE FILE (design/61 B1/B2; archi :5829 (a) adopted, :5830, :5832; mtr :5828
# form (i)). Run IN THE GUEST (the GRUB i386-pc platform directory exists only there — P1a A1). Writes ONE
# file, probe.img: a GPT disk with a BIOS boot partition (GRUB's i386-pc core embedded there by
# grub-bios-setup) and one FAT32 ESP holding EFI/BOOT/BOOTX64.EFI, boot/grub/grub.cfg, body.img,
# sealed.img, core.img, the sealed Linux cut under cargo/linux/, and cargo/MANIFEST (sha256 of every
# cargo and boot file). GRUB finds its root by the ESP's FIXED FAT volume UUID (`search --fs-uuid`),
# never a disk name (P1a's finding: a hardcoded (hd0,gpt1) breaks once a second disk is attached). The
# inputs (body.img/sealed.img/core.img) are the body build's own LEDGER outputs, taken as they are, no
# flag moved. Measurement/build only: no src/ edit, no package install, no real device. NON-GOAL: no
# offensive capability. Validate by building and reading, never by attack. Full declaration:
# SCOPE-STATEMENT.md.
#
# THE LOOP CONDITIONS (:5828 form (i), restated verbatim as this plan's A0/A5 require): loop-mapped
# scratch files are lawful IN THE GUEST ONLY, under three conditions — (1) each attach uses
# `losetup --find --show <file>` on a file under the unit's guest scratch directory; (2) `losetup -l` is
# recorded before the first write, showing every attached loop's backing file under that directory;
# (3) each loop is detached after use, with an empty listing recorded at close. A write to any /dev path
# that is not such a loop is a STOP.
#
# Usage:  mkprobe.sh <ledger_out_dir> <workdir> <probe_img_path> [epoch_seconds]
#   ledger_out_dir  — dir holding body.img, sealed.img, core.img (LEDGER=1 build.sh output), unedited.
#   workdir         — this build's own scratch dir (loop file lives at $PROBE; mount point under here).
#   probe_img_path  — where probe.img (the ONE FILE) is written.
#   epoch_seconds   — OPTIONAL override of the stated epoch (A2's plant moves this by one second).
#
# Every identity a tool would otherwise randomise is PINNED from one stated epoch and one stated seed
# (B1's "byte-identical rebuild" check):
#   - EPOCH (below): every FAT file/dir timestamp, via `touch` for Write-Time/Write-Date and a
#     post-unmount pass (fatfix, embedded below) for the two fields a plain touch cannot reach — a FAT32
#     entry's Creation-Time/Tenth (set once at file-create time; POSIX utime() cannot revise it) and a
#     new directory's own "." / ".." mini-entries' Write-Time (stamped at mkdir() time inside the
#     directory's own data, never revisited by a later touch of the directory, which only updates the
#     PARENT's reference entry).
#   - SEED (below): every GPT disk/partition GUID and the FAT volume ID, each derived via uuid5(seed
#     namespace, a fixed label) or a sha256 of a fixed string — reproducible, never randomly generated.
set -euo pipefail

OUT="$1"
WORK="$2"
PROBE="$3"
EPOCH="${4:-1735689600}"   # stated epoch: 2025-01-01T00:00:00Z (after the FAT 1980 floor)
SEED_NS="6ba7b810-9dad-11d1-80b4-00c04fd430c8"   # stated seed namespace (RFC 4122 example DNS namespace)

for t in sgdisk losetup mkfs.vfat grub-mkimage grub-bios-setup blkid partprobe sha256sum python3; do
    command -v "$t" >/dev/null 2>&1 || { echo "MISSING TOOL: $t (never installed by this script)" >&2; exit 1; }
done
for f in "$OUT/body.img" "$OUT/sealed.img" "$OUT/core.img"; do
    [ -f "$f" ] || { echo "MISSING INPUT: $f" >&2; exit 1; }
done

DISK_GUID=$(python3 -c "import uuid;print(uuid.uuid5(uuid.UUID('$SEED_NS'),'gov-os-probe:disk-guid'))")
BIOSBOOT_GUID=$(python3 -c "import uuid;print(uuid.uuid5(uuid.UUID('$SEED_NS'),'gov-os-probe:biosboot-partition-guid'))")
ESP_GUID=$(python3 -c "import uuid;print(uuid.uuid5(uuid.UUID('$SEED_NS'),'gov-os-probe:esp-partition-guid'))")
VOLID=$(python3 -c "import hashlib;print(hashlib.sha256(b'gov-os-probe:esp-volid').hexdigest()[:8].upper())")
echo "PINNED: disk-guid=$DISK_GUID biosboot-guid=$BIOSBOOT_GUID esp-guid=$ESP_GUID volid=$VOLID epoch=$EPOCH"

rm -rf "$WORK"
mkdir -p "$WORK/mnt" "$WORK/grubtmp"

# AWIG-SH1 P5I — THE STICK'S ONE WORKER, OPTIONAL BY PRESENCE (the same presence-switch form): when the caller's $OUT carries
# box-worker.img (built by tools/probe/box/build-worker.sh, with its box-worker.members), the stick carries the worker ONCE
# (box/box-worker.img and box/MEMBERS) and NO file under cargo/linux, and GRUB loads the worker as one more module with the words
# `standing sha256=<its digest>`; absent (every existing caller), probe.img is byte-for-byte today's.
HAVE_BOX_WORKER=""
if [ -f "$OUT/box-worker.img" ]; then
    [ -f "$OUT/box-worker.members" ] || { echo "MISSING INPUT: $OUT/box-worker.members" >&2; exit 1; }
    HAVE_BOX_WORKER=1
fi

# ── the sealed Linux cut (P1a A6's measured module set, from the GUEST'S OWN kernel tree) ──
KREL="$(uname -r)"
LINUX_MODS="ahci libahci nvme nvme-core xhci-pci usb-storage uas e1000 hid usbhid hid-generic vga16fb"
MOD_PATHS=""
VMLINUZ="/boot/vmlinuz-$KREL"
if [ -z "$HAVE_BOX_WORKER" ]; then
for m in $LINUX_MODS; do
    p=$(sudo find "/lib/modules/$KREL" -name "$m.ko.zst" | head -1)
    [ -n "$p" ] || { echo "MISSING MODULE: $m.ko.zst under /lib/modules/$KREL" >&2; exit 1; }
    MOD_PATHS="$MOD_PATHS $p"
done
[ -e "$VMLINUZ" ] || { echo "MISSING: $VMLINUZ" >&2; exit 1; }
fi

# ── size the disk: payload + slack for FAT overhead / GRUB / the EFI binary ──
SEALED_SZ=$(stat -c%s "$OUT/sealed.img"); BODY_SZ=$(stat -c%s "$OUT/body.img"); CORE_SZ=$(stat -c%s "$OUT/core.img")
VMLINUZ_SZ=0
MODS_SZ=0
BOXW_SZ=0
if [ -z "$HAVE_BOX_WORKER" ]; then
VMLINUZ_SZ=$(sudo stat -c%s "$VMLINUZ")
for p in $MOD_PATHS; do MODS_SZ=$((MODS_SZ + $(sudo stat -c%s "$p"))); done
else
BOXW_SZ=$(( $(stat -c%s "$OUT/box-worker.img") + $(stat -c%s "$OUT/box-worker.members") ))
fi

# C9-P1k (:5946/:5953) — THE STICK'S TWO MORE MODULES, OPTIONAL BY PRESENCE (the :5894 presence-switch
# pattern): when the caller's $OUT ALSO carries probetree.img and probeseg.img (this unit's own callers;
# P1b's own callers never produce them), both are staged as two more GRUB modules and probe.img's bytes
# move; absent (every existing caller, P1b's A1/A2 included), probe.img is byte-for-byte today's.
HAVE_PROBE_EXTRA=""
EXTRA_SZ=0
if [ -f "$OUT/probetree.img" ] && [ -f "$OUT/probeseg.img" ]; then
    HAVE_PROBE_EXTRA=1
    EXTRA_SZ=$(( $(stat -c%s "$OUT/probetree.img") + $(stat -c%s "$OUT/probeseg.img") ))
fi
# AWIG-SW6-T3 — THE RECORD DISK'S IMAGE, ONE MORE MODULE, OPTIONAL BY PRESENCE (the same presence-switch form): when the caller's $OUT carries recdisk.img
# AWIG-SW6-T3 — (made by tools/probe/mkrecdisk.py; tools/probe/make-stick.sh --shell makes it and no other caller does), the stick carries it as one more GRUB module
# AWIG-SW6-T3 — named recdisk, and its size joins the payload through EXTRA_SZ; absent (every existing caller), probe.img is byte-for-byte today's.
HAVE_RECDISK=""
if [ -f "$OUT/recdisk.img" ]; then
    HAVE_RECDISK=1
    EXTRA_SZ=$(( EXTRA_SZ + $(stat -c%s "$OUT/recdisk.img") ))
fi
PAYLOAD=$((SEALED_SZ + BODY_SZ + CORE_SZ + VMLINUZ_SZ + MODS_SZ + BOXW_SZ + EXTRA_SZ))
ESP_MIB=$(( (PAYLOAD / 1048576) + 16 ))
DISK_MIB=$(( ESP_MIB + 2 ))
echo "SIZE: payload=$PAYLOAD ESP_MiB=$ESP_MIB disk_MiB=$DISK_MIB"

truncate -s "${DISK_MIB}M" "$PROBE"

# ── GPT: part1 = BIOS boot (ef02, 1MiB, no filesystem — GRUB's core embeds here); part2 = ESP (ef00) ──
sudo sgdisk --zap-all "$PROBE" >/dev/null
sudo sgdisk --disk-guid="$DISK_GUID" \
    --new=1:2048:+1M  --typecode=1:ef02 --partition-guid=1:"$BIOSBOOT_GUID" --change-name=1:BIOSBOOT \
    --new=2:0:0        --typecode=2:ef00 --partition-guid=2:"$ESP_GUID"     --change-name=2:ESP \
    "$PROBE" >/dev/null
PART2_START=$(sudo sgdisk -i 2 "$PROBE" | awk '/First sector/{print $3}')
PART2_OFF=$((PART2_START * 512))

# ── loop-map: a scratch FILE only, under this unit's own workdir (:5828) ──
echo "LOOP-BEFORE:"
losetup -l
LOOP=$(sudo losetup --find --show -P "$PROBE")
echo "mapped $LOOP for $PROBE"
sleep 0.3
sudo partprobe "$LOOP" >/dev/null 2>&1 || true
sleep 0.3
ESP_PART="${LOOP}p2"

sudo mkfs.vfat -F32 --invariant -i "$VOLID" -n GOVOSPROBE "$ESP_PART" >/dev/null
FATUUID=$(sudo blkid -s UUID -o value "$ESP_PART")
echo "FATUUID=$FATUUID"

sudo mount "$ESP_PART" "$WORK/mnt"
sudo mkdir -p "$WORK/mnt/EFI/BOOT" "$WORK/mnt/boot/grub" "$WORK/mnt/cargo/linux"
sudo cp "$OUT/body.img" "$WORK/mnt/body.img"
sudo cp "$OUT/sealed.img" "$WORK/mnt/sealed.img"
sudo cp "$OUT/core.img" "$WORK/mnt/core.img"
if [ -z "$HAVE_BOX_WORKER" ]; then
sudo cp "$VMLINUZ" "$WORK/mnt/cargo/linux/vmlinuz-$KREL"
for p in $MOD_PATHS; do sudo cp "$p" "$WORK/mnt/cargo/linux/$(basename "$p")"; done
else
sudo mkdir -p "$WORK/mnt/box"
sudo cp "$OUT/box-worker.img" "$WORK/mnt/box/box-worker.img"
sudo cp "$OUT/box-worker.members" "$WORK/mnt/box/MEMBERS"
BOXW_SHA="$(sha256sum < "$OUT/box-worker.img" | cut -d' ' -f1)"
fi
if [ -n "$HAVE_PROBE_EXTRA" ]; then
    sudo cp "$OUT/probetree.img" "$WORK/mnt/probetree.img"
    sudo cp "$OUT/probeseg.img" "$WORK/mnt/probeseg.img"
fi
if [ -n "$HAVE_RECDISK" ]; then
    sudo cp "$OUT/recdisk.img" "$WORK/mnt/recdisk.img"
fi

# ── grub.cfg: root found by the ESP's OWN FAT UUID, never a disk name (P1a's UUID-search finding) ──
# C9-P2b (RE-MINT 1, fork 2A, archi :6060): GRUB's output branches on the firmware. `pc` (BIOS) writes to
# the screen AND COM1 (console serial), so a person sees GRUB's lines; `efi` keeps serial only, because
# OVMF already mirrors its console to COM1 and `console serial` would put every GRUB line on COM1 twice
# (measured, mgr :6056, spike V3). The `test` module (both images) carries the `[` branch.
GRUBCFG="search --no-floppy --fs-uuid --set=root $FATUUID
serial --unit=0 --speed=115200
if [ \"\$grub_platform\" = pc ]; then terminal_output console serial; else terminal_output serial; fi
echo GRUB-STARTED
multiboot (\$root)/body.img
echo GRUB-LOADED-KERNEL
module (\$root)/sealed.img
echo GRUB-LOADED-MODULE
module (\$root)/core.img
echo GRUB-LOADED-MODULE"
if [ -n "$HAVE_PROBE_EXTRA" ]; then
    # C9-P1k — the stick's two more modules (the tree + the carried bundle segment), staged ONLY when
    # the caller handed both files above; every other caller's grub.cfg is byte-for-byte today's.
    GRUBCFG="$GRUBCFG
module (\$root)/probetree.img
echo GRUB-LOADED-MODULE
module (\$root)/probeseg.img
echo GRUB-LOADED-MODULE"
fi
if [ -n "$HAVE_BOX_WORKER" ]; then
    # AWIG-SH1 P5I — the stick's one worker, as one more module: a name first, then the two words the body reads (the word
    # `standing` and the digest of the worker's own bytes); the body starts the worker only when its bytes are the declared ones.
    # MEASURED (the stick boot under the firmware): GRUB hands a module's ARGUMENTS ONLY, not its path, while QEMU's -initrd hands
    # `path words`; the body skips the string's first word on both roads, so the stick names the file itself as that first word.
    GRUBCFG="$GRUBCFG
module (\$root)/box/box-worker.img box/box-worker.img standing sha256=$BOXW_SHA
echo GRUB-LOADED-MODULE"
fi
if [ -n "$HAVE_RECDISK" ]; then
    # AWIG-SW6-T3 — the record disk's image, as one more module: a name first (the body skips a module string's first word and finds the image by its own leading magic).
    GRUBCFG="$GRUBCFG
module (\$root)/recdisk.img recdisk
echo GRUB-LOADED-MODULE"
fi
GRUBCFG="$GRUBCFG
boot"
echo "$GRUBCFG" | sudo tee "$WORK/mnt/boot/grub/grub.cfg" >/dev/null

# ── the EFI binary and the i386-pc core: both built by grub-mkimage with the SAME early config baked
# in (UUID search, never a fixed prefix), so both firmwares resolve root the same way. ──
cat > "$WORK/grubtmp/early.cfg" <<EOF
unset root
search --no-floppy --fs-uuid --set=root $FATUUID
set prefix=(\$root)/boot/grub
EOF
grub-mkimage -O x86_64-efi -o "$WORK/grubtmp/BOOTX64.EFI" -c "$WORK/grubtmp/early.cfg" -p /boot/grub \
    -d /usr/lib/grub/x86_64-efi \
    fat part_gpt part_msdos multiboot normal boot echo halt reboot configfile ls cat serial terminal \
    search search_fs_uuid efi_gop efi_uga test
sudo cp "$WORK/grubtmp/BOOTX64.EFI" "$WORK/mnt/EFI/BOOT/BOOTX64.EFI"

grub-mkimage -O i386-pc -o "$WORK/grubtmp/core.img" -c "$WORK/grubtmp/early.cfg" -p /boot/grub \
    -d /usr/lib/grub/i386-pc \
    biosdisk part_gpt part_msdos fat multiboot normal boot echo halt reboot configfile ls cat serial terminal \
    search search_fs_uuid test
cp /usr/lib/grub/i386-pc/boot.img "$WORK/grubtmp/boot.img"

# ── cargo/MANIFEST: sha256 of every cargo and boot file, read back from the mounted image. Computed
# into a file OUTSIDE the tree being scanned first, then copied in — writing straight through a pipe
# into cargo/MANIFEST while `find` is still walking the SAME tree is a real race (tee creates/truncates
# its target the moment it starts, so a concurrent `find` can catch the not-yet-written MANIFEST itself
# and fold a self-referential, run-to-run-varying hash into its own listing). ──
( cd "$WORK/mnt" && sudo find . -type f -not -path './EFI/*' | LC_ALL=C sort | sudo xargs sha256sum ) \
    > "$WORK/MANIFEST.txt"
sudo cp "$WORK/MANIFEST.txt" "$WORK/mnt/cargo/MANIFEST"

# ── pin every FAT Write-Time/Write-Date to the stated epoch, then unmount ──
sudo find "$WORK/mnt" -exec touch -h -d "@$EPOCH" {} +
sync
sudo umount "$WORK/mnt"

# ── fatfix: neutralize the two per-entry time fields a mounted-fs touch cannot reach (Creation-Time/
# Tenth, and a new directory's own "."/".." Write-Time) — see the header comment on EPOCH/SEED above. ──
python3 - "$PROBE" "$PART2_OFF" "$EPOCH" <<'PYFATFIX'
import struct, sys, time
PROBE, PART_OFF, EPOCH = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
t = time.gmtime(EPOCH)
FAT_DATE = ((t.tm_year - 1980) << 9) | (t.tm_mon << 5) | t.tm_mday
FAT_TIME = (t.tm_hour << 11) | (t.tm_min << 5) | (t.tm_sec // 2)
# FAT's Creation-Time field only has 2-second resolution; the spec's CrtTimeTenth (0-199, tenths of a
# second) carries the dropped odd second as +100 when EPOCH's own seconds are odd — so a plant that moves
# EPOCH by exactly one second is visible here even though FAT_TIME above rounds it away (A2's plant).
CRT_TENTH = 100 if (EPOCH % 2) else 0
f = open(PROBE, "r+b")
f.seek(PART_OFF); bpb = f.read(512)
bps = struct.unpack_from("<H", bpb, 11)[0]; spc = bpb[13]
rsvd = struct.unpack_from("<H", bpb, 14)[0]; nfats = bpb[16]
spf32 = struct.unpack_from("<I", bpb, 36)[0]; root_clus = struct.unpack_from("<I", bpb, 44)[0]
fat_off = PART_OFF + rsvd * bps
data_off = PART_OFF + (rsvd + nfats * spf32) * bps
def clus_offset(c): return data_off + (c - 2) * spc * bps
def fat_entry(c):
    f.seek(fat_off + c * 4); return struct.unpack("<I", f.read(4))[0] & 0x0FFFFFFF
def chain(start):
    out = [start]; cur = start
    while True:
        nxt = fat_entry(cur)
        if nxt >= 0x0FFFFFF8 or nxt == 0: break
        out.append(nxt); cur = nxt
    return out
seen = set(); queue = [root_clus]; n = 0
while queue:
    clus = queue.pop(0)
    if clus in seen: continue
    seen.add(clus)
    for c in chain(clus):
        base = clus_offset(c)
        for i in range(0, spc * bps, 32):
            f.seek(base + i); entry = f.read(32)
            if len(entry) < 32 or entry[0] == 0x00: break
            if entry[0] == 0xE5: continue
            attr = entry[11]
            if attr == 0x0F: continue
            name = entry[0:11]
            is_dot = name in (b".          ", b"..         ")
            f.seek(base + i + 13)
            f.write(bytes([CRT_TENTH]) + struct.pack("<H", FAT_TIME) + struct.pack("<H", FAT_DATE)
                    + struct.pack("<H", FAT_DATE))
            if is_dot:
                f.seek(base + i + 22)
                f.write(struct.pack("<H", FAT_TIME) + struct.pack("<H", FAT_DATE))
            n += 1
            if attr & 0x10 and not is_dot:
                clus_hi = struct.unpack_from("<H", entry, 20)[0]
                clus_lo = struct.unpack_from("<H", entry, 26)[0]
                child = (clus_hi << 16) | clus_lo
                if child >= 2: queue.append(child)
f.close()
print("fatfix: neutralized %d directory entries" % n)
PYFATFIX

# ── embed GRUB's BIOS core into the BIOS-boot partition; boot.img into the protective-MBR gap ──
DEVMAP="$WORK/grubtmp/device.map"
echo "(hd0) $LOOP" > "$DEVMAP"
sudo grub-bios-setup --directory="$WORK/grubtmp" --device-map="$DEVMAP" --skip-fs-probe --force "$LOOP" >/dev/null

sudo losetup -d "$LOOP"
for _try in 1 2 3 4 5 6 7 8 9 10; do
    losetup -l | grep -q "$PROBE" || break
    sleep 0.3
done
echo "LOOP-AFTER:"
losetup -l

echo "PROBE-SHA256:"
sha256sum "$PROBE"
