# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the Qubes/Xen/seL4 literature (a stick that carries one boxed-Linux worker built from one declared list of driver
# files; a body that starts that worker only when its bytes hash to the digest the stick's loader line declares, else refuses its own start; a listed-driver load report in the kept form). NON-GOAL: no offensive capability.
# Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half compiles the part's own pure functions with the host's compiler and drives them over scratch memory.
# Validated by reading, by running the packer twice, by driving the body's check over scratch strings and by the lab guest's boots. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-P5I-ONE-PRODUCT-INIT-OF-THE-BOX-ON-THE-STICK-CHECKED-BY-ITS-DIGEST-V4 (planning/exec/AWIG-SH1-P5I-ONE-PRODUCT-INIT-OF-THE-BOX-ON-THE-STICK-CHECKED-BY-ITS-DIGEST-V4.md; the keys' road, part B).

THE ONE CLAIM: the body starts the stick's worker ONLY WHEN THE WORKER's BYTES ARE THE DECLARED ONES. A declared worker starts, loads the listed driver files in the list's order and stands; one changed byte and the body
refuses its own start. Every check below is shown able to fail (the plants), and no typed size or hash of a made output stands in this file: the worker's digest is read from the build.

  HOST HALF   the list against the kept serial's load order; the packer's determinism and its plant switches; the builder's and the stick builder's shape; the body's own functions compiled and driven (the word's rule, the
              bounds, the refusal, the equal line, the flag); the family pin's cut over the part's mark and its tooth.
  GUEST HALF  (guest-gated; one boot at a time under the shared guard) the build twice; the stick with and without the worker and its one boot under OVMF; the boot of the declared worker; the refusals.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

K27_WORDS = " · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md"      # AWIG-SH1-K27: the words at the end of a provenance line; a base compare takes them out of the NOW side, nothing else
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import pin_family  # noqa: E402  (the family's one cut)
import rebase_pin  # noqa: E402

BODY = os.path.join(ROOT, "src", "awigos", "body")
BOX = os.path.join(ROOT, "tools", "probe", "box")
KMAIN_C = os.path.join(BODY, "kmain.c")
BODY_H = os.path.join(BODY, "body.h")
MKPROBE = os.path.join(ROOT, "tools", "probe", "mkprobe.sh")
MAKE_STICK = os.path.join(ROOT, "tools", "probe", "make-stick.sh")
FIXTURE = os.path.join(HERE, "fixtures", "c9_p3l_linux")
SERIAL_KBD = os.path.join(ROOT, "planning", "evidence",
                          "C9-P3l-THE-STOCK-KERNEL-BINDS-THE-CONTROLLERS-DRIVER-ON-THE-FINISHED-BOX-AND-THE-INTERRUPT-CARRIES-A-KEY-AND-THE-STICKS-FIRST-SECTOR", "S-kbd.txt")
MARK = "sh1_p5i"
BASE_FOR_MKPROBE = "933e73e169071b4358e6a20b8a13c0cd44d002f8"   # the commit this part started from: its tools/probe/mkprobe.sh is "the old" of the old-and-new compare
R7_LINE = "usb 1-1: new high-speed USB device number 2 using xhci_hcd"      # planning/contracts/linux-6.8-driver-carriage.jsonl, the kept R7 line


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _rb(path):
    with open(path, "rb") as f:
        return f.read()


def list_names(text):
    """the file names of the declared list: the first word of each line that is not blank and does not begin with #."""
    return [ln.split()[0] for ln in text.split("\n") if ln.strip() and not ln.lstrip().startswith("#")]


def kept_load_order(serial_text):
    """the kept serial's load lines in order: the names of every `H3-LOAD /m/<name>.ko finit_module rc=0 OK` line."""
    return re.findall(r"H3-LOAD /m/(\S+?)\.ko finit_module rc=0 OK", serial_text)


def order_verdict(names, serial_text):
    return names == kept_load_order(serial_text)


def parse_blob(blob):
    """(command line, ram MiB, {member name: bytes}, [member names in archive order]) of one guest module made by mkblob.py."""
    magic, tag, koff, klen, ioff, ilen, ram, coff, clen = struct.unpack("<8sIIIIIIII", blob[:40])
    assert magic == b"GOVGUES1" and tag == 0x31584E4C
    cmd = blob[coff:coff + clen].decode()
    raw = zlib.decompress(blob[ioff:ioff + ilen], 16 + zlib.MAX_WBITS)
    off, members, order = 0, {}, []
    while True:
        assert raw[off:off + 6] == b"070701"
        f = [int(raw[off + 6 + 8 * i: off + 14 + 8 * i], 16) for i in range(13)]
        fsize, nsize = f[6], f[11]
        name = raw[off + 110: off + 110 + nsize - 1].decode()
        off += 110 + nsize
        off += (4 - off % 4) % 4
        if name == "TRAILER!!!":
            break
        members[name] = raw[off:off + fsize]
        order.append(name)
        off += fsize + (4 - fsize % 4) % 4
    return cmd, ram, members, order


def mtimes_of_blob(blob):
    """the gzip header's mtime and the cpio mtime field of every member: the two places a clock could enter."""
    ioff, ilen = struct.unpack("<8sIIIIIIII", blob[:40])[4:6]
    gz_mtime = struct.unpack("<I", blob[ioff + 4: ioff + 8])[0]
    raw = zlib.decompress(blob[ioff:ioff + ilen], 16 + zlib.MAX_WBITS)
    off, ms = 0, []
    while True:
        f = [int(raw[off + 6 + 8 * i: off + 14 + 8 * i], 16) for i in range(13)]
        fsize, nsize = f[6], f[11]
        name = raw[off + 110: off + 110 + nsize - 1]
        ms.append(f[5])
        off += 110 + nsize
        off += (4 - off % 4) % 4
        if name == b"TRAILER!!!":
            break
        off += fsize + (4 - fsize % 4) % 4
    return gz_mtime, ms


# ═══════════════════════════ HOST HALF ═══════════════════════════
class TestTheList(unittest.TestCase):
    """A2 (i): the declared list's lines, each with a duty, in the order of the kept serial's load lines; the order check can fail."""

    def test_the_list_is_the_kept_serials_load_order_and_each_line_has_a_duty(self):
        text = _read(os.path.join(BOX, "DRIVER-FILES.list"))
        names = list_names(text)
        serial = _read(SERIAL_KBD)
        self.assertEqual(len(kept_load_order(serial)), len(names))
        self.assertTrue(order_verdict(names, serial), (names, kept_load_order(serial)))
        for ln in text.split("\n"):
            if ln.strip() and not ln.lstrip().startswith("#"):
                self.assertGreaterEqual(len(ln.split()), 2, "a line is a name and then its duty: " + ln)
        self.assertEqual(len(set(names)), len(names), "a file is listed once")

    def test_plant_the_list_order_changed_reds_against_the_kept_serial(self):
        names = list_names(_read(os.path.join(BOX, "DRIVER-FILES.list")))
        a, b = names.index("xhci-pci"), names.index("xhci-pci-renesas")
        swapped = list(names)
        swapped[a], swapped[b] = swapped[b], swapped[a]
        self.assertFalse(order_verdict(swapped, _read(SERIAL_KBD)))
        self.assertFalse(order_verdict(names + ["usb-storage"], _read(SERIAL_KBD)), "a sixth file the serial did not load")
        self.assertFalse(order_verdict(names[:-1], _read(SERIAL_KBD)))

    def test_the_init_reads_only_the_list_it_is_given_and_stands(self):
        init = re.sub(r"/\*.*?\*/", "", _read(os.path.join(BOX, "init.c")), flags=re.S)      # the code, not its comments
        self.assertIn('"/drivers.list"', init)
        self.assertIn("sc(313, fd", init)                               # the loader is the seed's own (syscall 313, finit_module)
        self.assertIn("H3-LOAD ", init)
        self.assertIn(" FAILED (negative errno)", init)                 # the seed's failure text
        self.assertIn("sc(34, 0, 0, 0, 0, 0)", init, "the init stands on pause")
        for word in ("sc(169", "reboot", "outl(", "sha256", "evwait", "poll"):     # no reboot, no mark, no sha code, no event reader
            self.assertNotIn(word, init, word)


class TestThePacker(unittest.TestCase):
    """A2 (ii) host half: the packer's bytes depend on the members and the mtime only; its plant switches change the bytes."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p5i-pack-")
        k = os.path.join(cls.tmp, "kernel"); i = os.path.join(cls.tmp, "init"); a = os.path.join(cls.tmp, "a.ko"); b = os.path.join(cls.tmp, "b.ko"); lst = os.path.join(cls.tmp, "drivers.list")
        for p, d in ((k, b"K" * 5000), (i, b"I" * 300), (a, b"A" * 700), (b, b"B" * 900), (lst, b"a x\nb y\n")):
            with open(p, "wb") as f:
                f.write(d)
        cls.k, cls.i, cls.a, cls.b, cls.lst = k, i, a, b, lst
        cls.cmd = "console=ttyS0 rdinit=/init awigos_msi=on"
        cls.args = [k, cls.cmd, "128"]
        cls.members = ["%s=init:100755" % i, "%s=drivers.list" % lst, "%s=m/a.ko" % a, "%s=m/b.ko" % b]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def out(self, name):
        return os.path.join(self.tmp, name)

    def pack(self, name, members=None, pre=()):
        r = subprocess.run([sys.executable, os.path.join(BOX, "mkblob.py")] + list(pre) + self.args + [self.out(name)] + (members or self.members), capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        return _rb(self.out(name))

    def test_two_builds_give_the_same_bytes_whatever_order_the_members_are_handed_in(self):
        one, two = self.pack("one.img"), self.pack("two.img")
        self.assertEqual(hashlib.sha256(one).digest(), hashlib.sha256(two).digest())
        shuffled = self.pack("three.img", list(reversed(self.members)))
        self.assertEqual(one, shuffled, "the members are sorted by name")
        _, _, members, order = parse_blob(one)
        self.assertEqual(order, sorted(order))
        self.assertEqual(sorted(members), ["drivers.list", "init", "m", "m/a.ko", "m/b.ko"])

    def test_the_module_carries_the_command_line_and_the_ram_and_every_mtime_is_zero(self):
        one = self.pack("one.img")
        cmd, ram, _, _ = parse_blob(one)
        self.assertEqual((cmd, ram), (self.cmd, 128))
        gz, ms = mtimes_of_blob(one)
        self.assertEqual(gz, 0)
        self.assertEqual(set(ms), {0})

    def test_plant_a_fixed_mtime_an_extra_member_or_a_changed_member_gives_other_bytes(self):
        one = self.pack("one.img")
        self.assertNotEqual(self.pack("mt.img", pre=("--mtime", "1")), one, "the mtime switch")
        gz, ms = mtimes_of_blob(self.pack("mt2.img", pre=("--mtime", "7")))
        self.assertEqual((gz, set(ms)), (7, {7}))
        extra = os.path.join(self.tmp, "x.ko")
        with open(extra, "wb") as f:
            f.write(b"X" * 100)
        plus = self.pack("plus.img", self.members + ["%s=m/x.ko" % extra])
        self.assertNotEqual(plus, one)
        self.assertIn("m/x.ko", parse_blob(plus)[2])
        with open(self.a, "wb") as f:
            f.write(b"A" * 699 + b"Z")
        try:
            self.assertNotEqual(self.pack("chg.img"), one, "one changed byte of a member")
        finally:
            with open(self.a, "wb") as f:
                f.write(b"A" * 700)

    def test_the_builder_passes_each_plant_switch_to_the_packer_and_names_its_own_output(self):
        sh = _read(os.path.join(BOX, "build-worker.sh"))
        self.assertIn('mkblob.py" --mtime "$MTIME"', sh)
        self.assertIn("--extra-ko", sh)
        self.assertIn("--list", sh)
        self.assertIn("box-worker.img", sh)
        self.assertIn("box-worker.members", sh)
        code = "\n".join(ln for ln in sh.split("\n") if not ln.lstrip().startswith("#"))
        self.assertNotRegex(code, r"(?<![\w-])worker\.img", "worker.img is the GRANT build's name")
        fixture_default = re.search(r'CMDLINE="\$\{4:-([^}]*)\}"', _read(os.path.join(FIXTURE, "build.sh"))).group(1)
        self.assertIn('CMDLINE="%s awigos_msi=on"' % fixture_default, sh, "the fixture's default and the box's own word for the message road")
        self.assertIn("RAM=128", sh)
        self.assertIn("sudo -n cat", sh, "the kernel is read with sudo, as mkprobe.sh reads it")


class TestTheStickBuilder(unittest.TestCase):
    """A1 (d): the presence switch's shape in mkprobe.sh and the one option of make-stick.sh; the stick without the worker is today's (the guest half compares the bytes)."""

    def setUp(self):
        self.mk = _read(MKPROBE)
        self.ms = _read(MAKE_STICK)

    def test_the_worker_stick_skips_the_linux_cut_and_loads_the_worker_with_its_digest_and_the_word(self):
        self.assertIn('[ -f "$OUT/box-worker.img" ]', self.mk)
        self.assertIn('module (\\$root)/box/box-worker.img box/box-worker.img standing sha256=$BOXW_SHA', self.mk, "a name first: GRUB hands the arguments only (measured), the body skips the first word")
        self.assertIn('sudo mkdir -p "$WORK/mnt/box"', self.mk)
        self.assertIn('"$WORK/mnt/box/MEMBERS"', self.mk)
        self.assertEqual(self.mk.count("[ -z \"$HAVE_BOX_WORKER\" ]"), 3, "the module cut, the sizes and the copies each give way")
        self.assertIn("VMLINUZ_SZ + MODS_SZ + BOXW_SZ", self.mk)
        self.assertLess(self.mk.index("box-worker.img box/box-worker.img standing"), self.mk.index('GRUBCFG="$GRUBCFG\nboot"'), "the module line comes before `boot`")

    def test_the_old_mkprobe_lines_all_stand_except_the_few_the_switch_wraps(self):
        base = subprocess.run(["git", "-C", ROOT, "show", "%s:tools/probe/mkprobe.sh" % BASE_FOR_MKPROBE], capture_output=True)
        if base.returncode != 0:
            self.skipTest("SKIP NO-GIT: the start commit is not in this checkout")
        old = [ln for ln in base.stdout.decode().split("\n") if ln.strip()]
        new = self.mk.replace(K27_WORDS, "").split("\n")
        changed = [ln for ln in old if ln not in new]
        self.assertEqual(changed, ['PAYLOAD=$((SEALED_SZ + BODY_SZ + CORE_SZ + VMLINUZ_SZ + MODS_SZ + EXTRA_SZ))'], "only the one line that gains the worker's term; the rest are wrapped, not changed")

    def test_make_stick_takes_one_more_option_and_keeps_its_guards_and_pinned_lines(self):
        self.assertIn("--box) BOX=1; shift ;;", self.ms)
        self.assertIn("build-worker.sh", self.ms)
        self.assertEqual(self.ms.count("# GUARD:segment-sha"), 1)
        self.assertEqual(self.ms.count("# GUARD:provenance"), 1)
        self.assertIn('HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"', self.ms)
        self.assertIn('ROOT="$(cd "$HERE/../.." && pwd)"', self.ms)
        self.assertLess(self.ms.index("build-worker.sh"), self.ms.index("mkprobe.sh' '$GD/out'"), "the worker is built before the stick")
        self.assertIn('[ -n "$BOX" ]', self.ms, "only on the one named option")


HARNESS = r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include "body.h"
void serial_puts(const char *s) { fputs(s, stdout); }
static void boot_refuse_start(const char *why) __attribute__((noreturn));
static void boot_refuse_start(const char *why) { printf("BOOT-REFUSED: %s\nBODY-REFUSED-HALT\n", why); exit(3); }
#include "region.inc"
#define BASE 0x20000000u
int main(int argc, char **argv) {
    /* argv[1] = guest index, argv[2] = mods_count, argv[3] = the sha256 the body "computes" (64 hex), argv[4..] = the module strings ("-" is a zero pointer) */
    uint8_t *m = mmap((void *)BASE, 1 << 20, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0);
    if (m != (uint8_t *)BASE) { puts("MMAP-FAILED"); return 9; }
    int gi = atoi(argv[1]); uint32_t count = (uint32_t)atoi(argv[2]);
    struct mb_info *mbi = (struct mb_info *)(BASE + 0x100); memset(mbi, 0, sizeof *mbi);
    struct mb_mod *mods = (struct mb_mod *)(BASE + 0x400);
    mbi->flags = MB_FLAG_MODS; mbi->mods_count = count; mbi->mods_addr = BASE + 0x400;
    uint32_t at = 0x2000;
    for (uint32_t i = 0; i < count; i++) {
        const char *s = argv[4 + i];
        mods[i].mod_start = 0x100000; mods[i].mod_end = 0x100100;
        if (strcmp(s, "-") == 0) { mods[i].cmdline = 0; continue; }
        memcpy(m + at, s, strlen(s) + 1); mods[i].cmdline = BASE + at; at += (uint32_t)strlen(s) + 1;
    }
    if (strcmp(argv[2], "0") == 0) { mbi->flags = 0; }
    sh1_p5i_copy_words(mbi);
    uint8_t dig[32];
    for (int k = 0; k < 32; k++) { unsigned v; sscanf(argv[3] + 2 * k, "%2x", &v); dig[k] = (uint8_t)v; }
    sh1_p5i_check_guest(gi, dig);
    printf("STANDING=%d\n", g_guest_standing);
    return 0;
}
'''


def _region_text():
    """the part's own file-scope region of kmain.c: from its BEGIN line to its END line."""
    src = _read(KMAIN_C)
    i = src.index("/* %s BEGIN" % MARK)
    j = src.index("/* %s END */" % MARK) + len("/* %s END */" % MARK)
    return src[i:j]


class TestTheBodysCheck(unittest.TestCase):
    """THE BODY's CHECK, driven: the part's own functions compiled by the host's compiler over scratch strings at fixed low addresses (the identity form the body reads them by)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p5i-body-")
        with open(os.path.join(cls.tmp, "region.inc"), "w") as f:
            f.write(_region_text())
        with open(os.path.join(cls.tmp, "h.c"), "w") as f:
            f.write(HARNESS)
        cls.exe = os.path.join(cls.tmp, "h")
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Werror", "-Wno-unused-function", "-I" + BODY, "-I" + cls.tmp, "-o", cls.exe, os.path.join(cls.tmp, "h.c")], capture_output=True)
        if r.returncode != 0:
            shutil.rmtree(cls.tmp, ignore_errors=True)      # a failed set-up leaves no scratch folder behind
            raise AssertionError("the part's region does not compile on the host: " + r.stderr.decode())
        cls.good = "ab" * 32                                  # a digest this check is told the body computed; the declared words below carry it or another

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_h(self, gi, strings, dig=None):
        r = subprocess.run([self.exe, str(gi), str(len(strings)), dig or self.good] + strings, capture_output=True, timeout=30)
        return r.returncode, r.stdout.decode()

    def test_a_declared_worker_with_an_equal_digest_prints_the_one_line_and_sets_the_flag(self):
        rc, out = self.run_h(1, ["(hd0,gpt2)/body.img", "(hd0,gpt2)/box/box-worker.img standing sha256=" + self.good])
        self.assertEqual(rc, 0, out)
        self.assertIn("GUEST-DECLARED: standing sha256=%s equal\n" % self.good, out)
        self.assertIn("STANDING=1", out)
        self.assertNotIn("BOOT-REFUSED", out)

    def test_one_changed_digit_or_a_missing_or_malformed_sha256_refuses_the_start_in_the_one_form(self):
        words = "/box/w.img standing sha256="
        for name, line in (("one digit changed", words + "ab" * 31 + "ac"), ("no sha256 word", "/box/w.img standing"),
                           ("63 hex", words + "a" * 63), ("65 hex", words + "a" * 65), ("capital hex", words + "AB" * 32),
                           ("not hex", words + "g" * 64), ("empty value", words)):
            rc, out = self.run_h(0, [line])
            self.assertEqual(rc, 3, name + ": " + out)
            self.assertIn("BOOT-REFUSED: GUEST-DIGEST (", out, name)
            self.assertIn("BODY-REFUSED-HALT", out, name)
            self.assertNotIn("GUEST-DECLARED", out, name)
            self.assertNotIn("STANDING=1", out, name)

    def test_the_word_standing_counts_only_as_a_whole_word_after_the_path(self):
        for name, line in (("in the path", "/box/standing.img"), ("in the path and no word after", "/standing/standing.img"),
                           ("a longer word", "/box/w.img notstanding sha256=" + self.good), ("a longer word 2", "/box/w.img standingby"),
                           ("no words", "/box/w.img"), ("only the digest", "/box/w.img sha256=" + self.good)):
            rc, out = self.run_h(0, [line])
            self.assertEqual(rc, 0, name + ": " + out)
            self.assertEqual(out, "STANDING=0\n", name + ": the start goes on as today and prints nothing new")

    def test_the_bounds_keep_no_words_so_such_a_module_is_never_standing(self):
        declared = "/w.img standing sha256=" + self.good
        long_path = "/" + "d" * 330 + " standing sha256=" + self.good
        rc, out = self.run_h(0, [long_path]); self.assertEqual((rc, out), (0, "STANDING=0\n"), "a string past its bytes")
        rc, out = self.run_h(0, ["-"]); self.assertEqual((rc, out), (0, "STANDING=0\n"), "a pointer of zero")
        mods = ["/m%d.img" % i for i in range(8)] + [declared]
        rc, out = self.run_h(8, mods); self.assertEqual((rc, out), (0, "STANDING=0\n"), "a module past the count")
        rc, out = self.run_h(7, ["/m%d.img" % i for i in range(7)] + [declared]); self.assertEqual(rc, 0, out)
        self.assertIn("STANDING=1", self.run_h(0, [declared])[1])
        rc, out = self.run_h(6, ["/m%d.img" % i for i in range(5)] + [declared, "/z.img"])
        self.assertEqual((rc, out), (0, "STANDING=0\n"), "the guest at an index whose string is not the declared one")

    def test_a_guest_not_declared_standing_starts_as_today_whatever_the_digest(self):
        rc, out = self.run_h(0, ["(hd0,gpt2)/body.img"], dig="00" * 32)
        self.assertEqual((rc, out), (0, "STANDING=0\n"))

    def test_the_part_compiles_into_the_body_and_adds_no_digest_literal(self):
        region = _region_text()
        self.assertEqual(re.findall(r"\b[0-9a-fA-F]{64}\b", region), [], "the declared digest is the stick's: none is compiled into the body")
        self.assertNotIn("SHA256HEX", region)
        self.assertEqual(re.findall(r"\bBOOT_REFUSE_GUEST_DIGEST\b", _read(KMAIN_C)).__len__(), 3, "one macro: defined once, used twice")


class TestTheMarkAndThePins(unittest.TestCase):
    """THE GUARDS in the family pin's own form: every line the part adds stands under its own mark and the tooth stays."""

    def setUp(self):
        self.km = _read(KMAIN_C)
        self.bh = _read(BODY_H)
        self.base_km = rebase_pin.with_post_rebase_delta("src/awigos/body/kmain.c", self._base("src/awigos/body/kmain.c"))
        self.base_bh = rebase_pin.with_post_rebase_delta("src/awigos/body/body.h", self._base("src/awigos/body/body.h"))

    @staticmethod
    def _base(rel):
        t = pin_family._git_show(ROOT, rebase_pin.REBASE_COMMIT, rel)
        if t is None:
            raise unittest.SkipTest("SKIP NO-GIT: the rebase commit is not in this checkout")
        return t

    def test_the_mark_is_the_registry_s_last_and_kmain_and_body_h_equal_the_base_beside_it(self):
        self.assertEqual(pin_family.FAMILY.index(MARK), 5)      # AWIG-SH1 P5T: the mark stays the registry's sixth, in landing order; the later part's mark (sh1_p5t) stands after it, so it is no longer the last (named in P5T's close)
        self.assertEqual(pin_family.beside(self.km, MARK), pin_family.beside(self.base_km, MARK))
        self.assertEqual(pin_family.beside(self.bh, MARK), pin_family.beside(self.base_bh, MARK))
        self.assertNotEqual(self.km, self.base_km)
        self.assertNotEqual(self.bh, self.base_bh)

    def test_the_part_adds_lines_only_and_each_single_line_ends_with_the_whole_mark(self):
        for cur, base in ((self.km, self.base_km), (self.bh, self.base_bh)):
            self.assertEqual(pin_family.beside(cur, MARK), pin_family.beside(base, MARK))
        marked = [ln for ln in self.km.split("\n") if MARK in ln and "/* %s BEGIN" not in ln]
        singles = [ln for ln in marked if ln.rstrip().endswith("/* %s */" % MARK)]
        self.assertEqual(len(singles), 2, "the copy's call and the check's call")
        self.assertEqual(len([ln for ln in self.bh.split("\n") if ln.rstrip().endswith("*/") and "/* %s:" % MARK in ln]), 1, "the flag's extern")
        self.assertEqual(self.km.count("/* %s BEGIN" % MARK), 1)
        self.assertEqual(self.km.count("/* %s END */\n\n" % MARK), 1, "the region ends with its mark and one blank line")

    def test_plant_a_body_edit_outside_the_mark_reds_the_cut_comparison(self):
        base_cut = pin_family.beside(self.base_km, MARK)
        self.assertNotEqual(pin_family.beside(self.km.replace("\n", "\n/* a line with no mark */\n", 1), MARK), base_cut, "a line with no mark")
        self.assertNotEqual(pin_family.beside(self.km.replace("\n", "\n/* a line under a foreign mark C9-P3m4z */\n", 1), MARK), base_cut, "a foreign mark is compared")
        edited = self.km.replace("serial_puts(\"PMM: init, free frames=0x\");", "serial_puts(\"PMM: init, free frames=0X\");", 1)
        self.assertNotEqual(edited, self.km)
        self.assertNotEqual(pin_family.beside(edited, MARK), base_cut, "an edit of a base line")
        stray = self.km.replace("    sh1_p5i_copy_words(mbi);   /* %s */\n" % MARK, "    sh1_p5i_copy_words(mbi);\n", 1)      # a line of the part without its mark is compared
        self.assertNotEqual(pin_family.beside(stray, MARK), base_cut)

    def test_the_copy_stands_after_the_map_note_and_before_the_first_frame_and_the_check_after_the_guest_line(self):
        self.assertRegex(self.km, r"    pmm_init\(mbi\);\n    p3g0c_note_map\(mbi\);[^\n]*\n    sh1_p5i_copy_words\(mbi\);   /\* sh1_p5i \*/\n    serial_puts\(\"PMM: init")
        self.assertLess(self.km.index("sh1_p5i_copy_words(mbi);   /*"), self.km.index("    vmm_init();"))
        self.assertRegex(self.km, r'serial_puts\("GUEST-MODULE: len=0x"\);[^\n]*\n[^\n]*kmain_put_hex_digest\(guest_dig, 32\);[^\n]*\n            sh1_p5i_check_guest\(guest_idx, guest_dig\);   /\* sh1_p5i \*/')
        self.assertEqual(self.km.count("sh1_p5i_copy_words("), 2, "defined once, called once")
        self.assertEqual(self.km.count("sh1_p5i_check_guest("), 2)

    def test_the_part_edits_no_other_body_file_and_vmx_c_carries_no_mark_of_it(self):
        self.assertEqual(_read(os.path.join(BODY, "vmx.c")).count(MARK), 0, "vmx.c is not edited by this part")
        for n in ("serve.c", "enclosure.c", "pmm.c", "vmm.c", "idt.c", "build.sh"):
            self.assertEqual(_read(os.path.join(BODY, n)).count(MARK), 0, n)

    def test_the_family_s_cut_for_the_part_is_in_the_whole_file_pins_of_the_four_units(self):
        for name in ("test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line", "test_c9_p3m4c_the_guest_is_served_its_apic_base_view",
                     "test_c9_p3m4d_a_device_is_switched_over_and_put_back", "test_c9_p3m4e_the_guest_is_shown_a_line_for_every_message"):
            self.assertIn('pin_family.beside(_read(os.path.join(ROOT, rel)), "sh1_p5i")', _read(os.path.join(HERE, name + ".py")), name)


# ═══════════════════════════ GUEST HALF ═══════════════════════════
WD = "/tmp/p5i-box"                      # the guest's scratch folder of this module (removed at tearDownModule)
_DRV = {}
_FACT = {}


def _keep():
    """AWIGOS_P5I_KEEP=1: the guest scratch folder is kept between runs (a seat running the classes one at a time, each under its own hold of the lab guest); the last run leaves it unset and the folder is removed."""
    return os.environ.get("AWIGOS_P5I_KEEP") == "1"


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p5i", os.path.join(HERE, "test_c9_p3e_a_linux_kernel_runs_in_the_box.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = WD
        _DRV["m"] = m
    return _DRV["m"]


def _p1k():
    if "p1k" not in _DRV:
        import test_c9_p1k_probe_on_the_stick as p1k
        p1k._WD = WD
        _DRV["p1k"] = p1k
    return _DRV["p1k"]


def _mem_wait():
    """the boot clause: host MemAvailable at or above 1.5 GiB at the moment of each boot (waits, never stacks)."""
    import time
    if os.environ.get("AWIGOS_P5I_HELD") == "1":      # a seat's hold of the lab guest read the floor BEFORE it started the guest, which itself takes the host down; the guest's own nested-boot check still runs
        return 0
    t0 = time.time()
    while True:
        with open("/proc/meminfo") as f:
            for ln in f:
                if ln.startswith("MemAvailable"):
                    kb = int(ln.split()[1])
        if kb >= 1572864:
            return kb
        if time.time() - t0 > 3600:
            raise AssertionError("host MemAvailable %d kB stayed under the floor for an hour" % kb)
        time.sleep(20)


def g(cmd, timeout=300, data=None):
    r = _driver()._ssh(cmd, timeout=timeout, data=data)
    return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")


def _seed_box():
    """the guest's clean tree of this module: p3e's seed (src and two fixtures), then tools/probe, then the old mkprobe.sh from the start commit."""
    if "seeded" in _FACT:
        return
    d = _driver()
    if _keep() and "HAVE" in g("test -f %s/clean/tools/probe/box/build-worker.sh && test -f %s/mkprobe.old.sh && echo HAVE" % (WD, WD))[1]:
        d._SEEDED["done"] = True
        _FACT["seeded"] = True
        return
    d._seed()
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tools/probe/box", "tools/probe/mkprobe.sh"], capture_output=True, timeout=60, check=True).stdout
    rc, out, err = g("mkdir -p %s/clean && tar -xzf - -C %s/clean" % (WD, WD), data=data)
    assert rc == 0, err
    old = subprocess.run(["git", "-C", ROOT, "show", "%s:tools/probe/mkprobe.sh" % BASE_FOR_MKPROBE], capture_output=True, check=True).stdout
    rc, out, err = g("cat > %s/mkprobe.old.sh" % WD, data=old)
    assert rc == 0, err
    _FACT["seeded"] = True


def _fetch(path):
    r = _driver()._ssh("cat %s" % path, timeout=120)
    assert r.returncode == 0, r.stderr.decode(errors="replace")
    return r.stdout


def worker_build(tag, flags=""):
    """build-worker.sh in the guest into WD/<tag>; returns (image bytes, members text)."""
    _seed_box()
    rc, out, err = g("cd %s/clean && bash tools/probe/box/build-worker.sh %s/%s %s" % (WD, WD, tag, flags), timeout=600)
    assert rc == 0, out + err
    return _fetch("%s/%s/box-worker.img" % (WD, tag)), _fetch("%s/%s/box-worker.members" % (WD, tag)).decode()


def guest_gated(cls):
    """the class skips unless the pinned guest answers, and waits for the memory floor; the class's own setUpClass (if any) then runs."""
    inner = cls.__dict__.get("setUpClass")

    @classmethod
    def setUpClass(c):
        _driver()._require_guest()
        _mem_wait()
        if inner is not None:
            inner.__func__(c)
    cls.setUpClass = setUpClass
    return cls


@guest_gated
class TestTheBuildInTheGuest(unittest.TestCase):
    """A2 (ii): two builds in the lab guest give the same bytes; the initramfs holds the init, the list and exactly the listed files, each equal to the guest's own decompressed file; the command line; the members file."""

    def test_two_builds_the_same_bytes_and_the_members_are_the_listed_files(self):
        one, mem1 = worker_build("w1")
        two, mem2 = worker_build("w2")
        self.assertEqual(hashlib.sha256(one).digest(), hashlib.sha256(two).digest())
        self.assertEqual(mem1, mem2)
        cmd, ram, members, order = parse_blob(one)
        names = list_names(_read(os.path.join(BOX, "DRIVER-FILES.list")))
        self.assertEqual(sorted(members), sorted(["drivers.list", "init", "m"] + ["m/%s.ko" % n for n in names]), "the init, the list and exactly the listed files")
        self.assertEqual(members["drivers.list"], _rb(os.path.join(BOX, "DRIVER-FILES.list")))
        fixture_default = re.search(r'CMDLINE="\$\{4:-([^}]*)\}"', _read(os.path.join(FIXTURE, "build.sh"))).group(1)
        self.assertEqual(cmd, fixture_default + " awigos_msi=on")
        self.assertIn("awigos_msi=on", cmd.split(" "), "the word is a whole token of the command line")
        for n in names:        # each member equal to the guest's own decompressed file
            rc, out, err = g("zstd -dc -q $(find /lib/modules/$(uname -r)/kernel -name %s.ko.zst) | sha256sum | cut -d' ' -f1" % n)
            self.assertEqual(rc, 0, err)
            self.assertEqual(hashlib.sha256(members["m/%s.ko" % n]).hexdigest(), out.strip(), n)
        want = {ln.split("  ")[1]: ln.split("  ")[0] for ln in mem1.strip().split("\n")}
        for nm, data in members.items():
            if nm != "m":
                self.assertEqual(hashlib.sha256(data).hexdigest(), want[nm], nm)
        self.assertEqual(sorted(want), sorted(k for k in members if k != "m"), "box-worker.members names each member")
        _FACT["worker1"] = one

    def test_the_dependencies_the_guests_modinfo_names_are_in_the_list_or_built_in(self):
        names = list_names(_read(os.path.join(BOX, "DRIVER-FILES.list")))
        seen = set()
        for n in names:
            rc, out, err = g("modinfo -F depends %s 2>/dev/null || modinfo -F depends -b /lib/modules/$(uname -r) %s" % (n.replace("-", "_"), n))
            deps = [d for d in out.strip().replace("\n", ",").split(",") if d]
            for d in deps:
                self.assertIn(d.replace("_", "-"), [x.replace("_", "-") for x in names], "%s depends on %s which the list does not name" % (n, d))
            seen.add(n)
        self.assertEqual(sorted(seen), sorted(names))

    def test_plant_the_switches_change_the_bytes_and_a_sixth_file_is_a_member_the_list_does_not_name(self):
        base = worker_build("w1")[0]
        mt = worker_build("wm", "--mtime 1")[0]
        self.assertNotEqual(mt, base, "a fixed mtime other than 0")
        ex, mem = worker_build("wx", "--extra-ko usb-storage")
        self.assertNotEqual(ex, base, "an extra member")
        _, _, members, _ = parse_blob(ex)
        self.assertIn("m/usb-storage.ko", members)
        self.assertNotIn("usb-storage", list_names(members["drivers.list"].decode()), "the list the init reads does not name it")
        self.assertIn("m/usb-storage.ko", mem)


def _boot_initrd(tag, modules, end_re, wait_s, extra=""):
    d = _driver()
    _mem_wait()
    _seed_box()
    if _keep() and "plain" not in d._BUILT and "HAVE" in g("test -f %s/out-plain/body.img && echo HAVE" % WD)[1]:
        d._BUILT["plain"] = "%s/out-plain" % WD
    out = d._build("plain")
    return d._boot(out, modules, tag, wait_s=wait_s, end_re=end_re, extra=extra)


KBD_EXTRA = "-device qemu-xhci -device usb-kbd"


@guest_gated
class TestTheBootsInTheGuest(unittest.TestCase):
    """A2 (v), (vi): the declared worker starts and stands; the changed byte, the missing digest and the word in the path."""

    @classmethod
    def setUpClass(cls):
        _driver()._require_guest()
        _mem_wait()
        cls.img, cls.members = worker_build("w1")
        cls.sha = hashlib.sha256(cls.img).hexdigest()
        _FACT["w1sha"] = cls.sha
        g("cat > %s/box-worker.img" % WD, data=cls.img)
        flipped = bytearray(cls.img)
        _, _, members, _ = parse_blob(cls.img)
        # one byte of a member inside the worker: the initramfs is gzip, so the byte is changed in the kernel part (the module's own bytes), the declared line unchanged
        koff = struct.unpack("<8sIIIIIIII", cls.img[:40])[2]
        flipped[koff + 1000] ^= 1
        g("cat > %s/flipped.img" % WD, data=bytes(flipped))
        g("cp %s/box-worker.img %s/standing-in-path.img" % (WD, WD))

    def test_v_the_declared_worker_starts_loads_the_list_in_its_order_and_stands(self):
        b = _boot_initrd("v-declared", ["%s/box-worker.img standing sha256=%s" % (WD, self.sha)], "BOX: guest stopped|BODY-HALT|BOX: FAIL", 600, KBD_EXTRA)
        s = b["serial"]
        self.assertIn("GUEST-DECLARED: standing sha256=%s equal" % self.sha, s)
        self.assertLess(s.index("GUEST-DECLARED"), s.index("BOX-SET"), "the box starts after the equal line")
        loads = re.findall(r"H3-LOAD /m/(\S+?)\.ko finit_module rc=(-?\d+) (OK|FAILED)", s)
        names = list_names(_read(os.path.join(BOX, "DRIVER-FILES.list")))
        self.assertEqual([n for n, rc, ok in loads], names, "the listed load lines in the list's order, nothing else")
        self.assertTrue(all(rc == "0" and ok == "OK" for n, rc, ok in loads))
        self.assertIn(R7_LINE, s)
        self.assertNotIn("reboot", s.lower().replace("no-reboot", ""))
        self.assertIn("H3-STAND: loads=%d" % len(names), s)
        self.assertNotIn("usb-storage.ko", s)
        stop = re.search(r"^BOX: guest stopped \((.*)\)", s, re.M)
        self.assertIsNotNone(stop, "the box's stop is read from its own line and named")
        sys.stderr.write("P5I the box's stop: %s ; elapsed %.1f s\n" % (stop.group(1), b["elapsed"]))

    def test_vi_plant_a_sixth_file_in_the_archive_that_the_list_does_not_name_is_not_loaded(self):
        img, _ = worker_build("wx", "--extra-ko usb-storage")
        sha = hashlib.sha256(img).hexdigest()
        g("cat > %s/box-worker-extra.img" % WD, data=img)
        b = _boot_initrd("vi-extra", ["%s/box-worker-extra.img standing sha256=%s" % (WD, sha)], "H3-STAND|BODY-REFUSED-HALT", 600, KBD_EXTRA)
        s = b["serial"]
        names = list_names(_read(os.path.join(BOX, "DRIVER-FILES.list")))
        self.assertIn("GUEST-DECLARED: standing sha256=%s equal" % sha, s)
        self.assertIn("H3-STAND: loads=%d" % len(names), s)
        self.assertEqual([n for n, rc in re.findall(r"H3-LOAD /m/(\S+?)\.ko finit_module rc=(-?\d+)", s)], names, "the listed loads only")
        self.assertNotIn("H3-LOAD /m/usb-storage.ko", s, "a file in the archive that the list does not name is not loaded")

    def test_vi_one_changed_byte_the_declared_line_unchanged_refuses_the_start(self):
        b = _boot_initrd("vi-flipped", ["%s/flipped.img standing sha256=%s" % (WD, self.sha)], "BODY-REFUSED-HALT|BOX-SET", 240)
        s = b["serial"]
        self.assertIn("BOOT-REFUSED: GUEST-DIGEST (", s)
        self.assertIn("BODY-REFUSED-HALT", s)
        self.assertNotIn("BOX-SET", s)
        self.assertNotIn("GUEST-DECLARED", s)

    def test_vi_a_standing_line_with_no_sha256_is_refused_the_same(self):
        b = _boot_initrd("vi-nosha", ["%s/box-worker.img standing" % WD], "BODY-REFUSED-HALT|BOX-SET", 240)
        s = b["serial"]
        self.assertIn("BOOT-REFUSED: GUEST-DIGEST (", s)
        self.assertNotIn("BOX-SET", s)

    def test_vi_a_path_that_holds_the_word_and_no_word_after_it_starts_as_today(self):
        b = _boot_initrd("vi-pathword", ["%s/standing-in-path.img" % WD], "BODY-REFUSED-HALT|BOX-SET", 240)
        s = b["serial"]
        self.assertIn("BOX-SET", s, "the box starts as today")
        self.assertNotIn("BOOT-REFUSED", s)
        self.assertNotIn("GUEST-DECLARED", s)


@guest_gated
class TestTheStickInTheGuest(unittest.TestCase):
    """A2 (iii), (iv): the stick with the worker, and the stick without it (the old and the new mkprobe.sh over the same input give the same image); one boot of the worker stick under OVMF."""

    @classmethod
    def setUpClass(cls):
        _driver()._require_guest()
        _mem_wait()
        _seed_box()
        out = "%s/out-ledger" % WD
        o = ""
        if not (_keep() and "HAVE" in g("test -f %s/core.img && echo HAVE" % out)[1]):
            rc, o, e = g("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s > %s.log 2>&1; tail -3 %s.log" % (WD, out, out, out), timeout=900)
        rc2, o2, e2 = g("ls %s" % out)
        assert all(x in o2 for x in ("body.img", "sealed.img", "core.img")), o + o2
        cls.out = out
        cls.img, _ = worker_build("w1")
        cls.sha = hashlib.sha256(cls.img).hexdigest()

    def mkprobe(self, script, out, name):
        rc, o, e = g("bash %s %s %s/work-%s %s/%s.img > %s/%s.log 2>&1; echo rc=$?" % (script, out, WD, name, WD, name, WD, name), timeout=900)
        self.assertIn("rc=0", o, o + e)
        return "%s/%s.img" % (WD, name)

    def test_iv_without_the_worker_the_old_and_the_new_mkprobe_give_the_same_image(self):
        a = self.mkprobe("%s/mkprobe.old.sh" % WD, self.out, "old")
        b = self.mkprobe("%s/clean/tools/probe/mkprobe.sh" % WD, self.out, "new")
        rc, o, e = g("sha256sum %s %s | cut -d' ' -f1" % (a, b))
        h = o.split()
        self.assertEqual(len(h), 2)
        self.assertEqual(h[0], h[1])

    def test_iii_with_the_worker_the_stick_carries_it_once_with_its_digest_and_no_file_under_cargo_linux(self):
        out2 = "%s/out-box" % WD
        g("rm -rf %s && cp -r %s %s && cp %s/w1/box-worker.img %s/w1/box-worker.members %s/" % (out2, self.out, out2, WD, WD, out2))
        img = self.mkprobe("%s/clean/tools/probe/mkprobe.sh" % WD, out2, "box")
        _FACT["boximg"] = img
        mnt = "%s/mnt-box" % WD
        g("mkdir -p %s" % mnt)
        rc, o, e = g("L=$(sudo losetup --find --show -P %s) && sudo mount -o ro ${L}p2 %s && echo LOOP=$L" % (img, mnt))
        self.assertEqual(rc, 0, o + e)
        loop = re.search(r"LOOP=(\S+)", o).group(1)
        try:
            rc, files, e = g("cd %s && sudo find . -type f | sort" % mnt)
            self.assertIn("./box/box-worker.img", files)
            self.assertIn("./box/MEMBERS", files)
            self.assertEqual([ln for ln in files.split("\n") if ln.startswith("./cargo/linux/")], [], "no file under cargo/linux")
            self.assertEqual(files.count("box-worker.img"), 1, "the worker once")
            rc, cfg, e = g("sudo cat %s/boot/grub/grub.cfg" % mnt)
            line = [ln for ln in cfg.split("\n") if "box-worker.img" in ln]
            self.assertEqual(len(line), 1, cfg)
            self.assertRegex(line[0], r"^module .*/box/box-worker\.img box/box-worker\.img standing sha256=[0-9a-f]{64}$")
            self.assertTrue(line[0].endswith("sha256=" + self.sha), "the module's own digest")
            self.assertLess(cfg.index("box-worker.img"), cfg.rindex("boot"), "before boot")
            rc, o2, e2 = g("cd %s && sudo sha256sum -c cargo/MANIFEST" % mnt)
            self.assertEqual(rc, 0, o2 + e2)
            self.assertIn("box/box-worker.img: OK", o2)
            self.assertIn("box/MEMBERS: OK", o2)
        finally:
            g("sudo umount %s; sudo losetup -d %s; true" % (mnt, loop))
            g("losetup -l | grep -c %s; true" % WD)

    def test_iii_one_boot_of_that_stick_under_the_firmware_prints_the_equal_line(self):
        img = _FACT.get("boximg")
        if img is None:
            self.test_iii_with_the_worker_the_stick_carries_it_once_with_its_digest_and_no_file_under_cargo_linux()
            img = _FACT["boximg"]
        p1k = _p1k()
        g("mkdir -p %s" % WD)
        _mem_wait()
        serial = p1k._boot_stick(img, "uefi", "stick-box", wait_s=150)
        self.assertIn("GUEST-DECLARED: standing sha256=%s equal" % self.sha, serial, "the loader line's words reach the body")
        self.assertNotIn("BOOT-REFUSED: GUEST-DIGEST", serial)      # (the stick under this route has no record mounted, so today's NO-RECORD refusal follows, unchanged)


def tearDownModule():
    d = _DRV.get("m")
    if d is not None and d._SEEDED["done"]:
        import body_boot_guard as _bbg
        d._ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
               "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % WD, timeout=60)
        d._ssh("for _m in $(grep -F %s /proc/mounts | cut -d' ' -f2); do sudo umount $_m; done; true" % WD, timeout=60)
        d._ssh("for _l in $(losetup -l -n -O NAME,BACK-FILE | grep -F %s | cut -d' ' -f1); do sudo losetup -d $_l; done; true" % WD, timeout=60)
        if not _keep():
            d._ssh(_bbg.remove_own(WD, privileged=True), timeout=120)


if __name__ == "__main__":
    unittest.main()
