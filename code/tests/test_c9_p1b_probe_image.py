# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (one
# GPT boot medium, GRUB's multiboot loader under both legacy BIOS and UEFI firmware, a FAT ESP carrying
# frozen driver cargo) as in the seL4/Qubes/distribution literature. NON-GOAL: no offensive capability;
# this builds and boots tools/probe/mkprobe.sh's ONE FILE in the pinned lab guest's nested qemu only, never
# on real hardware, and never writes to any /dev path other than a loop mapped to a scratch file under this
# unit's own guest scratch directory. Validate by building and reading, never by attack. Full declaration:
# SCOPE-STATEMENT.md.
"""C9 P1b acceptance — THE PROBE IMAGE, ONE FILE (design/61 B1/B2; archi :5829 (a)/:5830/:5832; mtr :5828
form (i); plan planning/exec/C9-P1b-THE-PROBE-IMAGE-ONE-FILE.md).

A0-A6 all need the pinned guest (6.8.0-134-generic) reached over SSH -p 2222 with nested qemu, so every
class below SKIPS when that guest is unreachable — including under the host per-module sweep's `nossh`
shim (PATH-shadowed `ssh` that always exits 255) and the explicit AWIGOS_GUEST_BLOCKED escape hatch, either
of which is enough on its own to skip cleanly.

Usage (guest-driven, from the repo root):
    python3 -m unittest tests.test_c9_p1b_probe_image -v
"""

import os
import re
import struct
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
sys.path.insert(0, SRC)
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as _bbg  # noqa: E402  the shared one-nested-body-boot-at-a-time guest lock +
                                 # own-pid cleanup [C7-MAINT-BODY-BOOT-SCOPED-CLEANUP] — every test file
                                 # that starts a nested qemu on the guest uses this, this one included.

_KEY = os.path.expanduser("<KEYPATH>")
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes",
        "<GUEST>"]
_WD = "<HOME>/p1b-scratch/accept"   # under the unit's guest scratch dir (isolated subname; RE-MINT)
_BOOT_LOCK = "awigos-boot.lock"             # shared with the C9-P1c sibling — mkdir/rmdir, never flock
_MKPROBE = os.path.join(ROOT, "tools", "probe", "mkprobe.sh")


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = _guest_reachable() and not os.environ.get("AWIGOS_GUEST_BLOCKED")
_SEEDED = {"done": False}


def _guest(cmd, timeout=120, inp=None):
    return subprocess.run(_SSH + [cmd], capture_output=True, timeout=timeout, input=inp)


def _seed():
    if _SEEDED["done"]:
        return
    tar = subprocess.run(["tar", "-czf", "-", "-C", ROOT, "src", "tests", "tools/probe"],
                         capture_output=True, timeout=180, check=True)
    _guest("rm -rf %s && mkdir -p %s" % (_WD, _WD), timeout=30)
    r = _guest("tar -xzf - -C %s" % _WD, timeout=180, inp=tar.stdout)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _guest("chmod +x %s/tools/probe/mkprobe.sh" % _WD, timeout=15)
    _SEEDED["done"] = True


def _build_ledger(tag):
    out = "%s/out-%s" % (_WD, tag)
    r = _guest("cd %s/src/awigos && LEDGER=1 bash body/build.sh body %s" % (_WD, out), timeout=300)
    txt = r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
    assert r.returncode == 0, "LEDGER build (%s) failed:\n%s" % (tag, txt[-3000:])
    assert "sealed image seal sha256" in txt, "sealed image not staged:\n" + txt[-2000:]
    return out


def _mkprobe(out_dir, work_tag, probe_name, epoch=None):
    work = "%s/work-%s" % (_WD, work_tag)
    probe = "%s/%s" % (_WD, probe_name)
    args = "%s %s %s" % (out_dir, work, probe)
    if epoch is not None:
        args += " %d" % epoch
    r = _guest("bash %s/tools/probe/mkprobe.sh %s" % (_WD, args), timeout=300)
    txt = r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
    assert r.returncode == 0, "mkprobe.sh (%s) failed:\n%s" % (work_tag, txt[-4000:])
    return probe, txt


def _sha256(path):
    r = _guest("sha256sum %s" % path, timeout=30)
    assert r.returncode == 0, "sha256sum failed for %s: %s" % (path, r.stderr.decode(errors="replace"))
    return r.stdout.decode().split()[0]


def _loop_listings(mkprobe_txt):
    """Parse the LOOP-BEFORE/LOOP-AFTER sections mkprobe.sh prints (the :5828 A5 condition). Plain string
    slicing, not a `\\n<next-marker>` regex — when a section is truly empty, its marker is followed
    IMMEDIATELY by the next marker with no intervening newline to anchor on."""
    def _section(markers, name):
        start = mkprobe_txt.find(name + ":\n")
        if start < 0:
            return ""
        start += len(name) + 2
        end = len(mkprobe_txt)
        for m in markers:
            if m == name:
                continue
            idx = mkprobe_txt.find(m + ":", start)
            if idx >= 0:
                end = min(end, idx)
        return mkprobe_txt[start:end].strip()
    markers = ["LOOP-BEFORE", "LOOP-AFTER", "PROBE-SHA256"]
    return _section(markers, "LOOP-BEFORE"), _section(markers, "LOOP-AFTER")


def _boot(probe, firmware, tag, second_disk=None, wait_s=90):
    """Boot probe.img as an emulated usb-storage stick, as ONE remote shell script sent over ONE SSH call.
    Double-locked: the OUTER `~/govos-boot.lock` (mkdir/rmdir) is this dispatch's own cross-unit lock,
    shared verbatim with the C9-P1c sibling building beside this one; the INNER `_bbg.LOCKED` (flock on
    body_boot_guard.GUEST_LOCK) is the repo's standing, tested, guest-wide one-nested-body-boot-at-a-time
    law every body-booting test file carries [C7-MAINT-BODY-BOOT-SCOPED-CLEANUP] — it also serialises
    against every OTHER body-boot test on the guest, not just this pair, and cleanup stops ONLY the pid
    this call's own pidfile names (_bbg.kill_own), never a name-pattern kill. EVERY wait and EVERY branch
    (the lock retry, the preflight abort) happens on the GUEST's shell, never as a Python-side loop over
    parsed SSH output — a Python retry loop keyed on real command output cannot be exercised by the
    standing regression's renderer (subprocess.run stubbed), which is why the whole sequence is one call.
    Returns the serial text (\\r stripped)."""
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidfile = "%s/qemu-%s.pid" % (_WD, tag)
    qemu = ("qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -rtc base=utc -m 256 "
            "-pidfile %s -serial file:%s -drive if=none,id=stick,format=raw,file=%s "
            "-device qemu-xhci -device usb-storage,drive=stick,bootindex=0" % (pidfile, ser, probe))
    if second_disk:
        qemu += " -drive file=%s,format=raw,if=ide,index=2" % second_disk
    if firmware == "uefi":
        qemu += " -bios /usr/share/ovmf/OVMF.fd"
    remote = (
        "for _i in $(seq 1 120); do mkdir ~/%s 2>/dev/null && break; sleep 30; done; "
        # The lock is this pair's OWN; a qemu the sibling started under ITS OWN lock use, or one left by
        # any other guest-wide body-boot test, can still be draining right after the mkdir succeeds — so
        # the memory/nested-count gate gets its OWN bounded wait-and-retry (20 tries, 15s apart, 5 minutes)
        # rather than a single check that gives up on a transient collision. The count is by PROCESS NAME
        # (`pgrep -x`, comm truncated to Linux's 15-char limit, "qemu-system-x86") never by full command
        # line (`-f`): an `-f` match on "qemu-system-x86_64" also matches THIS ENCLOSING shell itself, since
        # this whole one-liner's own argv contains that text later (the boot command) — found empirically,
        # nested read >=1 on the very first iteration of every boot, before any qemu process existed,
        # tracing to exactly this script's own pid; no bash/sh wrapper's name is ever "qemu-system-x86",
        # so matching by name is immune to a script that quotes its own future qemu command.
        "READY=0; AVAIL=0; NESTED=1; "
        "for _k in $(seq 1 20); do "
        "AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; sleep 15; done; "
        "if [ \"$READY\" -eq 1 ]; then "
        "rm -f %s %s; %stimeout %d %s </dev/null >/tmp/qemu-%s.out 2>&1; %s; echo BOOT-ATTEMPTED; "
        "else echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED; fi; "
        "rmdir ~/%s 2>/dev/null || true"
        % (_BOOT_LOCK, ser, pidfile, _bbg.LOCKED, wait_s + 5, qemu, tag, _bbg.kill_own(pidfile), _BOOT_LOCK))
    r = _guest(remote, timeout=3600 + 300 + wait_s + 60)
    out = r.stdout.decode(errors="replace")
    assert "BOOT-SKIPPED" not in out, "boot skipped as unsafe (lock/memory/nested-count): " + out
    r2 = _guest("cat %s 2>/dev/null; true" % ser, timeout=30)
    return r2.stdout.decode(errors="replace").replace("\r", "")


def _reached_kmain(serial):
    return ("GRUB-STARTED" in serial and "GRUB-LOADED-KERNEL" in serial
            and "GRUB-LOADED-MODULE" in serial and "MULTIBOOT: OK" in serial)


# ── the shared build (LEDGER twice, mkprobe.sh twice — every test method reads from this, never rebuilds) ──
@unittest.skipUnless(GUEST, "SKIP PROBE-BUILD: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestProbeImageOneFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _seed()
        cls.out1 = _build_ledger("1")
        cls.out2 = _build_ledger("2")
        cls.probe1, cls.txt1 = _mkprobe(cls.out1, "a", "probeA.img")
        cls.probe2, cls.txt2 = _mkprobe(cls.out2, "b", "probeB.img")
        cls.sha1 = _sha256(cls.probe1)
        cls.sha2 = _sha256(cls.probe2)
        second = "%s/second.img" % _WD
        _guest("dd if=/dev/urandom of=%s bs=1M count=5" % second, timeout=30)
        cls.second = second
        cls.second_sha_before = _sha256(second)

    @classmethod
    def tearDownClass(cls):
        _guest("rm -rf %s" % _WD, timeout=60)

    # -- A0 -----------------------------------------------------------------------------------------
    def test_a0_no_prior_builder_and_tools_present(self):
        self.assertFalse(os.path.exists(os.path.join(ROOT, "tools", "probe", "mkdisk_probe.py")))
        r = _guest("mkfs.vfat --help 2>&1 | grep -c -E 'invariant|^  -i '", timeout=15)
        self.assertGreaterEqual(int(r.stdout.decode().strip() or "0"), 2)
        r = _guest("sfdisk --help 2>&1 | grep -c -E 'disk-id|part-uuid'", timeout=15)
        self.assertGreaterEqual(int(r.stdout.decode().strip() or "0"), 2)

    def test_a0_sealed_img_byte_reproducible_across_directories(self):
        s1 = _sha256("%s/sealed.img" % self.out1)
        s2 = _sha256("%s/sealed.img" % self.out2)
        self.assertEqual(s1, s2, "sealed.img not reproducible across two LEDGER build directories")

    def test_a0_loop_conditions_restated_in_script_header(self):
        with open(_MKPROBE) as f:
            text = f.read()
        self.assertIn("THE LOOP CONDITIONS", text)
        self.assertIn("losetup --find --show", text)
        self.assertIn("losetup -l", text)
        self.assertIn("STOP", text)

    # -- A1 -------------------------------------------------------------------------------------------
    def test_a1_bios_reaches_kmain(self):
        serial = _boot(self.probe1, "bios", "a1-bios", second_disk=self.second)
        self.assertTrue(_reached_kmain(serial), "BIOS did not reach kmain:\n" + serial[-800:])

    def test_a1_uefi_reaches_kmain(self):
        serial = _boot(self.probe1, "uefi", "a1-uefi", second_disk=self.second)
        self.assertTrue(_reached_kmain(serial), "UEFI did not reach kmain:\n" + serial[-800:])

    def test_a1_plant_wrong_volume_identity_fails_both_firmwares(self):
        """PLANT (L19): a scratch copy whose ESP's actual FAT volume id no longer matches the identity
        baked into GRUB's early config fails to reach kmain under BOTH firmwares — the check can fail."""
        plant = "%s/probe-plant-volid.img" % _WD
        _guest("cp %s %s" % (self.probe1, plant), timeout=60)
        # The ESP partition starts right after the fixed 1MiB BIOS-boot partition (sector 4096); patch its
        # FAT32 BS_VolID field (partition offset + 67, 4 bytes LE) to a value nothing on the disk claims.
        part_off = 4096 * 512
        py = ("import struct\n"
              "f=open('%s','r+b'); f.seek(%d); f.write(struct.pack('<I',0xDEADBEEF))\n" % (plant, part_off + 67))
        _guest("python3 -c \"%s\"" % py.replace("\n", "; "), timeout=30)
        bios = _boot(plant, "bios", "a1-plant-bios")
        uefi = _boot(plant, "uefi", "a1-plant-uefi")
        self.assertFalse(_reached_kmain(bios), "plant did not fail BIOS as expected:\n" + bios[-800:])
        self.assertFalse(_reached_kmain(uefi), "plant did not fail UEFI as expected:\n" + uefi[-800:])

    # -- A2 -------------------------------------------------------------------------------------------
    def test_a2_byte_identical_rebuild_across_directories(self):
        self.assertEqual(self.sha1, self.sha2,
                          "probe.img not byte-identical across two guest build directories")

    def test_a2_plant_epoch_moved_one_second_differs(self):
        probe3, _ = _mkprobe(self.out1, "c", "probeC.img", epoch=1735689601)
        sha3 = _sha256(probe3)
        self.assertNotEqual(self.sha1, sha3, "moving the stated epoch by one second did not change the hash")

    # -- A3 -------------------------------------------------------------------------------------------
    def test_a3_manifest_holds(self):
        mnt = "%s/verify-mnt" % _WD
        _guest("mkdir -p %s" % mnt, timeout=20)
        # Never `losetup -D` (system-wide) — the C9-P1c sibling may hold its own loops right now. Only the
        # ONE loop THIS command creates (over a scratch file under this unit's own dir, :5828) is touched,
        # found again afterward by its exact backing-file path, never by index/ordinal.
        r = _guest(
            "LOOP=$(sudo losetup --find --show -P %s) && sudo partprobe $LOOP && sleep 0.3 && "
            "sudo mount ${LOOP}p2 %s && (cd %s && sha256sum -c cargo/MANIFEST); RC=$?; "
            "sudo umount %s; sudo losetup -d $LOOP; exit $RC"
            % (self.probe1, mnt, mnt, mnt), timeout=60)
        self.assertEqual(r.returncode, 0, "MANIFEST did not verify:\n" + r.stdout.decode(errors="replace"))

    def test_a3_plant_one_cargo_byte_changed_reds(self):
        plant = "%s/probe-plant-manifest.img" % _WD
        _guest("cp %s %s" % (self.probe1, plant), timeout=60)
        mnt = "%s/verify-mnt2" % _WD
        _guest("mkdir -p %s" % mnt, timeout=20)
        r = _guest(
            "LOOP=$(sudo losetup --find --show -P %s) && sudo partprobe $LOOP && sleep 0.3 && "
            "sudo mount ${LOOP}p2 %s && "
            "sudo dd if=/dev/urandom of=%s/cargo/linux/ahci.ko.zst bs=1 count=1 seek=100 conv=notrunc && "
            "(cd %s && sha256sum -c cargo/MANIFEST); RC=$?; "
            "sudo umount %s; sudo losetup -d $LOOP; exit $RC"
            % (plant, mnt, mnt, mnt, mnt), timeout=60)
        self.assertNotEqual(r.returncode, 0, "a changed cargo byte did not red the manifest check")

    # -- A4 -------------------------------------------------------------------------------------------
    def test_a4_other_disk_untouched_across_boots(self):
        after = _sha256(self.second)
        self.assertEqual(self.second_sha_before, after,
                          "the untouched second disk's hash changed across probe boots")

    def test_a4_plant_flipped_byte_reads_different(self):
        scratch = "%s/second-plant.img" % _WD
        _guest("cp %s %s" % (self.second, scratch), timeout=30)
        _guest("python3 -c \"b=bytearray(open('%s','rb').read()); b[0]^=0xff; open('%s','wb').write(bytes(b))\""
              % (scratch, scratch), timeout=30)
        self.assertNotEqual(self.second_sha_before, _sha256(scratch))

    # -- A5 -------------------------------------------------------------------------------------------
    def test_a5_loop_listing_empty_after_close(self):
        _before1, after1 = _loop_listings(self.txt1)
        _before2, after2 = _loop_listings(self.txt2)
        self.assertEqual(after1, "", "loop listing not empty after close (build 1):\n" + after1)
        self.assertEqual(after2, "", "loop listing not empty after close (build 2):\n" + after2)

    def test_a5_loop_backing_file_under_own_scratch_dir(self):
        before1, _after1 = _loop_listings(self.txt1)
        self.assertIn(_WD, self.txt1, "mkprobe.sh did not report a loop mapped under the unit's own scratch dir")


if __name__ == "__main__":
    unittest.main()
