# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (two tiny freestanding guests, linked to run at one fixed guest-physical address with a fixed stack and fixed tables, relinked so
# each finds its own base from where it was loaded, as the memory player of C9-IP6a already does; an objdump scan of their instructions for
# absolute addresses; the table arithmetic of the interrupt and descriptor tables run on the host). NON-GOAL: no offensive capability.
# The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-15 — THE TINY GUESTS RUN AT THE GUEST'S OWN BASE WHEREVER ITS RAM SITS
(planning/exec/C9-MAINT-15-THE-TINY-GUESTS-RUN-AT-THE-GUESTS-OWN-BASE-WHEREVER-ITS-RAM-SITS.md, plan sha256
eaba4b06fb2f83ac3fb13926ee40aa7d5dde2b75ee72ec8f324e1ce96d148f82 RE-MINT 1; archi :6935, mtr :6938).

The C9-IP6a layout tells a guest its RAM at the host-physical base the box prints (`gpa-base=`), so guest-physical 0x100000 and 0x180000 are
no longer RAM and a guest linked there with a fixed stack ends by EPT violation. Two fixtures were that shape: the P3j one-shot guest
(tests/fixtures/c9_p3j_guest: stack, an interrupt table at 0x240000, a descriptor table at 0x241000, the command line at 0x20000) and the IP5 port
player (tests/fixtures/c9_p5_player/player.c: the stack). Both now find their base: the idle guest is rebuilt in place (build.sh is the position
independent build; build-absolute.sh keeps the old build as the plant) and the port player is built BESIDE the old one (playerpi.c, buildpi.sh;
tools/contract/player.py build_module_pi), because the old player's module bytes are pinned by the filed IP5 boots' hashes.

Every expected value below is written BY HAND from the plan and the two builds (rule 16: a check that reads its own answer cannot fail); each plant
sits beside a green control and was run once on the real tool before it was written down.

HOST ONLY (these run everywhere, including under the per-module sweep's `nossh` shim and AWIGOS_GUEST_BLOCKED=1):
  A1a each image linked at two bases is equal but for the entry stub's one link-address immediate (two bytes of it), for the idle guest and for the
      port player of both families; the OLD builds linked at two bases differ in many places (the check can fail).
  A1b an objdump scan: no instruction of a position-independent object names 0x180000, 0x240000 or 0x241000 except as an offset added to delta (a
      displacement from a base register, or an add); the same scan over the OLD absolute objects finds them (the plant, beside the green control).
  A1c the table arithmetic of the idle guest (idle-tables.h) run on the host at three deltas: the interrupt and descriptor table pointers and every
      gate's offset sit at delta + the table's offset; a header with the arithmetic broken red-lights it.
  F2  the old port player is untouched (its files' hashes), the lab-run path of player.py builds the position-independent player and the filed old
      build is still `build_module`, and both guests print the same lines as the old sources.
GUEST-GATED (skip when the pinned guest is not reachable, including under `nossh` and AWIGOS_GUEST_BLOCKED=1): the position-independent port player
(timer and pci), the idle guest (var=O) each run to their normal end under the product body that carries the layout, and the OLD player ends by EPT
violation there (the lab plant). This module starts no qemu itself: tools/contract/player.py's boot does.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)
from contract import player as P  # noqa: E402

STORE = os.path.join(REPO, "planning", "contracts")     # planning/contracts: the census literal (tests/suite_classes.py)
IDLE = os.path.join(HERE, "fixtures", "c9_p3j_guest")
FIX5 = os.path.join(HERE, "fixtures", "c9_p5_player")
BASES = ("0x100000", "0x1300000")
STUB_IMM = [0x400 + 12, 0x400 + 13]       # the entry stub: cli (1) cld (1) call (5) pop (1) sub $imm32,%ebx (6): the immediate's two moving bytes
ABS_CONSTS = ("0x180000", "0x240000", "0x241000")
# the old port player's fixture files (and the memory player's): their sha256 at the head the unit started from (0fda4e8f); the nine hash pins of IP5 A3 and
# IP6a stay true because these do not move. Written by hand from `git show 0fda4e8f:tests/fixtures/c9_p5_player/<name> | sha256sum`.
OLD_FIXTURE_SHA = {
    "player.c": "883571ab419af84dc94e762a96bdfb1a35d1d4f3e96d592134190e5ca09d73db",
    "player.ld": "b219ccdb63ddeea23dffba47f6f9ab57cd3a8bd664ecc021275bfde602647b4b",
    "build.sh": "aa3ffb05ee88a14b63971eecd6108576cf79ec8a47828f6836be55ca57995c49",
    "hdr.S": "4030bdd6916a8dda39ca960c68fe1e7895f0f1d28cef234692f3a2e9687a9297",
    "mkmod.py": "bf9510b49e98509fe421670fcee290097a9aecc9ae79c8245f1667fe5adfef0b",
    "memplayer.c": "6f6321d2640eeedf097476a1653a82e319befa6735b4d9ae30f9c270aecda530",
    "memplayer.ld": "a87194e4eceee67828a582b81a3ca02fb02640a7d3a8d375e725ebccd936b122",
    "buildmem.sh": "bb0a2382a3058dba726f4fc1b1c3b9c2022c07d5b62319b63b0cc1eadbf8a5e6",
}
GUEST_ROOT_ENV = "AWIGOS_GUEST_BLOCKED"


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _readb(path):
    with open(path, "rb") as fh:
        return fh.read()


def _sha(path):
    return hashlib.sha256(_readb(path)).hexdigest()


def _run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        raise AssertionError("%s failed: %s%s" % (cmd[:3], r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")))
    return r.stdout.decode(errors="replace")


def objdump_text(obj):
    return _run(["objdump", "-d", obj])


def absolute_hits(text):
    """The instructions of an objdump listing that name 0x180000, 0x240000 or 0x241000 as an ABSOLUTE address: an immediate (`mov $0x180000,%esp`),
    a bare displacement, or a displacement with no base register (`0x240000(,%eax,8)`). Allowed, as an offset added to delta: a displacement from a
    base register (`lea 0x180000(%ebx),%esp`, `movl $0x0,0x241000(%ebx)`) and an `add`/`sub` of it. Returns [(line, why)]."""
    hits = []
    for ln in text.split("\n"):
        parts = ln.split("\t")
        if len(parts) < 3:
            continue
        insn = parts[-1].strip()
        mn = insn.split()[0] if insn.split() else ""
        for c in ABS_CONSTS:
            for m in re.finditer(re.escape(c) + r"\b", insn):
                after = insn[m.end():m.end() + 3]
                before = insn[max(0, m.start() - 1):m.start()]
                if mn in ("add", "sub") and before == "$":
                    continue
                if after.startswith("(%"):
                    continue                                      # a displacement from a base register: an offset added to delta
                hits.append((ln.strip(), "immediate" if before == "$" else "absolute displacement"))
    return hits


def stub_free_diffs(a, b):
    return [i for i in range(min(len(a), len(b))) if a[i] != b[i]]


def _link_old_at(objs, ld_path, base, out):
    """Link already-compiled OLD (absolute) objects at `base` into a raw image: the old builds had no base word, so the plant links them here."""
    ld = _read(ld_path)
    assert ". = 0x100000;" in ld and ". = 0xFFC00;" in ld
    lds = out + ".ld"
    with open(lds, "w") as fh:
        fh.write(ld.replace(". = 0x100000;", ". = (%s);" % base).replace(". = 0xFFC00;", ". = (%s) - 0x400;" % base))
    _run(["ld", "-m", "elf_i386", "-z", "noexecstack", "--build-id=none", "-T", lds, "--oformat", "binary", "-o", out] + objs)
    return _readb(out)


def _build_idle(out, base=None):
    _run(["bash", os.path.join(IDLE, "build.sh"), out] + ([base] if base else []))
    return out


def _play(fam, shape="plain"):
    return P.play_for(STORE, fam, shape)


# ═══════════════════════════════════════════════════════ A1a: equal at two bases ═════════════════════════════════════════
class TestEachImageLinkedAtTwoBasesDiffersOnlyInTheStub(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m15-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _idle_pair(self):
        return [_readb(os.path.join(_build_idle(os.path.join(self.tmp, "i%d" % i), b), "idle.img")) for i, b in enumerate(BASES)]

    def test_the_idle_guest_at_two_bases_differs_only_in_the_stubs_immediate(self):
        a, b = self._idle_pair()
        self.assertEqual(len(a), len(b))
        self.assertEqual(stub_free_diffs(a, b), STUB_IMM)
        self.assertEqual(a[0x400:0x402], b"\xfa\xfc")                      # cli; cld: the stub is where the test says
        self.assertGreater(len(a), 0x400 + 0x300)                          # a real program, not an empty image

    def test_the_port_player_at_two_bases_differs_only_in_the_stubs_immediate_for_both_families(self):
        for fam in ("timer", "pci"):
            imgs = []
            for i, b in enumerate(BASES):
                out = os.path.join(self.tmp, "%s%d" % (fam, i))
                P.build_module_pi(_play(fam), out, b)
                imgs.append(_readb(os.path.join(out, "playerpi.img")))
            self.assertEqual(len(imgs[0]), len(imgs[1]), fam)
            self.assertEqual(stub_free_diffs(imgs[0], imgs[1]), STUB_IMM, fam)
            self.assertEqual(imgs[0][0x400:0x402], b"\xfa\xfc", fam)

    def test_the_module_is_built_the_same_twice_and_the_two_families_differ(self):
        a = P.sha256_file(P.build_module_pi(_play("timer"), os.path.join(self.tmp, "a")))
        b = P.sha256_file(P.build_module_pi(_play("timer"), os.path.join(self.tmp, "b")))
        c = P.sha256_file(P.build_module_pi(_play("pci"), os.path.join(self.tmp, "c")))
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_plant_the_old_absolute_idle_guest_at_two_bases_differs_in_many_places_beside_the_green_control(self):
        out = os.path.join(self.tmp, "abs")
        _run(["bash", os.path.join(IDLE, "build-absolute.sh"), out])
        objs = [os.path.join(out, "hdr.o"), os.path.join(out, "idle.o")]
        imgs = [_link_old_at(objs, os.path.join(IDLE, "idle.ld"), b, os.path.join(self.tmp, "abs-%d.img" % i)) for i, b in enumerate(BASES)]
        self.assertEqual(imgs[0][:len(_readb(os.path.join(out, "idle.img")))], _readb(os.path.join(out, "idle.img")))   # the plant is the old build
        self.assertGreater(len(stub_free_diffs(imgs[0], imgs[1])), 20, "the old absolute guest was expected to carry absolute addresses all through")
        a, b = self._idle_pair()
        self.assertEqual(len(stub_free_diffs(a, b)), 2)                    # the control, in the same test

    def test_plant_the_old_absolute_player_at_two_bases_differs_in_many_places_beside_the_green_control(self):
        out = os.path.join(self.tmp, "oldp")
        P.build_module(_play("timer"), out)                                # the OLD player, through the old build.sh (untouched)
        objs = [os.path.join(out, n) for n in ("hdr.o", "player.o", "acts.o")]
        imgs = [_link_old_at(objs, os.path.join(FIX5, "player.ld"), b, os.path.join(self.tmp, "oldp-%d.img" % i)) for i, b in enumerate(BASES)]
        self.assertEqual(imgs[0], _readb(os.path.join(out, "player.img")))
        self.assertGreater(len(stub_free_diffs(imgs[0], imgs[1])), 20)
        pi = []
        for i, b in enumerate(BASES):
            o = os.path.join(self.tmp, "pi%d" % i)
            P.build_module_pi(_play("timer"), o, b)
            pi.append(_readb(os.path.join(o, "playerpi.img")))
        self.assertEqual(len(stub_free_diffs(pi[0], pi[1])), 2)


# ═══════════════════════════════════════════════════════ A1b: the objdump scan ══════════════════════════════════════════
class TestNoInstructionNamesAnAbsoluteAddress(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m15-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_scan_reads_the_allowed_and_the_absolute_forms_correctly_on_written_lines(self):
        ok = ["  10000e:\t8d a3 00 00 18 00 \tlea    0x180000(%ebx),%esp",
              "  1001c8:\tc7 83 00 10 24 00 00 \tmovl   $0x0,0x241000(%ebx)",
              "  1001d0:\t81 c2 00 00 24 00 \tadd    $0x240000,%edx"]
        bad = ["  2:\tbc 00 00 18 00 \tmov    $0x180000,%esp",
               "  18e:\tb8 00 00 24 00 \tmov    $0x240000,%eax",
               "  152:\tc7 05 00 10 24 00 00 \tmovl   $0x0,0x241000",
               "  160:\t8d 14 c5 00 00 24 00 \tlea    0x240000(,%eax,8),%edx"]
        self.assertEqual(absolute_hits("\n".join(ok)), [])
        self.assertEqual(len(absolute_hits("\n".join(bad))), 4)

    def test_the_position_independent_idle_guest_names_no_absolute_address_and_the_scan_saw_its_offsets(self):
        out = _build_idle(os.path.join(self.tmp, "i"))
        text = objdump_text(os.path.join(out, "idle.o"))
        self.assertEqual(absolute_hits(text), [])
        # the control is not vacuous: the three offsets are in the code, each as a displacement from a base register
        for c in ABS_CONSTS:
            self.assertRegex(text, re.escape(c) + r"\(%e[a-d]x\)", c)

    def test_the_position_independent_port_player_names_no_absolute_address_and_the_scan_saw_its_stack_offset(self):
        for fam in ("timer", "pci"):
            out = os.path.join(self.tmp, fam)
            P.build_module_pi(_play(fam), out)
            text = objdump_text(os.path.join(out, "playerpi.o"))
            self.assertEqual(absolute_hits(text), [], fam)
            self.assertRegex(text, r"0x180000\(%ebx\)", fam)

    def test_plant_the_old_absolute_idle_guest_is_found_by_the_same_scan(self):
        out = os.path.join(self.tmp, "abs")
        _run(["bash", os.path.join(IDLE, "build-absolute.sh"), out])
        hits = absolute_hits(objdump_text(os.path.join(out, "idle.o")))
        found = {c for ln, _why in hits for c in ABS_CONSTS if c in ln}
        self.assertEqual(found, set(ABS_CONSTS), hits)                      # the stack, the interrupt table and the descriptor table, each found

    def test_plant_an_absolute_stack_alone_is_invisible_to_the_two_base_diff_and_found_by_the_scan(self):
        """The stack is an immediate: the same bytes at every link base. So the two-base equality cannot see a stack that was left absolute, and the scan is
        the check that can. One byte-for-byte copy of the fixture with only the stub's `leal 0x180000(%ebx)` turned back into `movl $0x180000`."""
        fx = os.path.join(self.tmp, "fx")
        shutil.copytree(IDLE, fx)
        src = _read(os.path.join(fx, "idle.c"))
        old = "leal 0x180000(%ebx), %esp"
        self.assertIn(old, src)
        with open(os.path.join(fx, "idle.c"), "w") as fh:
            fh.write(src.replace(old, "movl $0x180000, %esp"))
        imgs = []
        for i, b in enumerate(BASES):
            _run(["bash", os.path.join(fx, "build.sh"), os.path.join(self.tmp, "m%d" % i), b])
            imgs.append(_readb(os.path.join(self.tmp, "m%d" % i, "idle.img")))
        self.assertEqual(stub_free_diffs(imgs[0], imgs[1]), STUB_IMM)          # the two-base diff is green on the broken guest
        hits = absolute_hits(objdump_text(os.path.join(self.tmp, "m0", "idle.o")))
        self.assertEqual([why for _ln, why in hits], ["immediate"], hits)      # and the scan is red
        self.assertIn("0x180000", hits[0][0])

    def test_plant_the_old_absolute_player_is_found_by_the_same_scan(self):
        out = os.path.join(self.tmp, "oldp")
        P.build_module(_play("timer"), out)
        hits = absolute_hits(objdump_text(os.path.join(out, "player.o")))
        self.assertEqual([why for _ln, why in hits], ["immediate"], hits)
        self.assertIn("0x180000", hits[0][0])


# ═══════════════════════════════════════════════════════ A1c: the table arithmetic, run on the host ═════════════════════
HARNESS = r'''
#include <stdio.h>
#include <stdlib.h>
#include "idle-tables.h"
int main(int argc, char **argv) {
    (void)argc;
    u32 delta = (u32)strtoul(argv[1], 0, 0), fault = (u32)strtoul(argv[2], 0, 0), timer = (u32)strtoul(argv[3], 0, 0);
    static u32 idt[512], gdt[6];
    u8 gp[6], ip[6];
    fill_idt(idt, fault, timer); fill_gdt(gdt);
    descr_ptr(gp, 23, gdt_at(delta)); descr_ptr(ip, 256 * 8 - 1, idt_at(delta));
    printf("idt_at %u\ngdt_at %u\nstack %u\ncmdline %u\n", idt_at(delta), gdt_at(delta), delta + STACK_OFF, delta + CMDLINE_OFF);
    for (int v = 0; v < 256; v++) printf("gate %d %u %u\n", v, idt[v * 2], idt[v * 2 + 1]);
    for (int i = 0; i < 6; i++) printf("gdt %d %u\n", i, gdt[i]);
    printf("gp"); for (int i = 0; i < 6; i++) printf(" %u", gp[i]); printf("\n");
    printf("ip"); for (int i = 0; i < 6; i++) printf(" %u", ip[i]); printf("\n");
    return 0;
}
'''


def harness_report(header_dir, delta, fault, timer, tmp):
    c = os.path.join(tmp, "h.c")
    exe = os.path.join(tmp, "h-%d.out" % abs(hash(header_dir)))
    with open(c, "w") as fh:
        fh.write(HARNESS)
    _run(["gcc", "-Wall", "-I", header_dir, c, "-o", exe])
    out = _run([exe, str(delta), str(fault), str(timer)])
    rep = {"gates": {}, "gdt": {}}
    for ln in out.split("\n"):
        w = ln.split()
        if not w:
            continue
        if w[0] == "gate":
            rep["gates"][int(w[1])] = (int(w[2]), int(w[3]))
        elif w[0] == "gdt":
            rep["gdt"][int(w[1])] = int(w[2])
        elif w[0] in ("gp", "ip"):
            rep[w[0]] = [int(x) for x in w[1:]]
        else:
            rep[w[0]] = int(w[1])
    return rep


def table_failures(rep, delta, fault, timer):
    """Everything the idle guest's table arithmetic must make true at `delta`; [] when it all holds."""
    bad = []
    if rep["idt_at"] != delta + 0x240000:
        bad.append("the interrupt table is at %#x, not delta + 0x240000" % rep["idt_at"])
    if rep["gdt_at"] != delta + 0x241000:
        bad.append("the descriptor table is at %#x, not delta + 0x241000" % rep["gdt_at"])
    if rep["stack"] != delta + 0x180000 or rep["cmdline"] != delta + 0x20000:
        bad.append("the stack or the command line is not at delta + its offset")
    base = lambda p: p[2] | p[3] << 8 | p[4] << 16 | p[5] << 24   # noqa: E731
    if base(rep["gp"]) != delta + 0x241000 or rep["gp"][0] | rep["gp"][1] << 8 != 23:
        bad.append("the descriptor table's pointer is not (limit 23, base delta + 0x241000)")
    if base(rep["ip"]) != delta + 0x240000 or rep["ip"][0] | rep["ip"][1] << 8 != 0x7FF:
        bad.append("the interrupt table's pointer is not (limit 0x7ff, base delta + 0x240000)")
    for v, (lo, hi) in rep["gates"].items():
        off = (hi & 0xFFFF0000) | (lo & 0xFFFF)
        want = timer if v == 0x20 else fault
        if off != want or (lo >> 16) != 0x08 or (hi & 0xFFFF) != 0x8E00:
            bad.append("gate %#x names %#x (selector %#x flags %#x), want handler %#x via selector 0x8 flags 0x8e00" % (v, off, lo >> 16, hi & 0xFFFF, want))
            break
    if rep["gdt"] != {0: 0, 1: 0, 2: 0x0000FFFF, 3: 0x00CF9A00, 4: 0x0000FFFF, 5: 0x00CF9200}:
        bad.append("the descriptor table's entries are not the flat code and data segments")
    return bad


class TestTheTableArithmeticFollowsDelta(unittest.TestCase):
    DELTAS = (0, 0x1200000, 0x3F00000)

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m15-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_pointers_and_every_gates_offset_sit_at_delta_plus_the_tables_offset(self):
        for d in self.DELTAS:
            fault, timer = d + 0x10006c, d + 0x100038          # run-time handler addresses: the link-time ones plus delta
            rep = harness_report(IDLE, d, fault, timer, self.tmp)
            self.assertEqual(table_failures(rep, d, fault, timer), [], "delta %#x" % d)
            self.assertEqual(len(rep["gates"]), 256)

    def test_plant_a_table_pointer_that_ignores_delta_is_red_beside_the_green_control(self):
        d = 0x1200000
        fault, timer = d + 0x10006c, d + 0x100038
        self.assertEqual(table_failures(harness_report(IDLE, d, fault, timer, self.tmp), d, fault, timer), [])      # the control
        src = _read(os.path.join(IDLE, "idle-tables.h"))
        for name, old, new in (("idt", "return delta + IDT_OFF;", "return IDT_OFF;"), ("gdt", "return delta + GDT_OFF;", "return GDT_OFF;")):
            self.assertIn(old, src)
            h = os.path.join(self.tmp, "plant-" + name)
            os.makedirs(h)
            with open(os.path.join(h, "idle-tables.h"), "w") as fh:
                fh.write(src.replace(old, new))
            bad = table_failures(harness_report(h, d, fault, timer, self.tmp), d, fault, timer)
            self.assertTrue(bad, name)
            self.assertIn("delta +", bad[0])

    def test_plant_the_timer_gate_pointing_at_the_stray_handler_is_red(self):
        d = 0x1200000
        fault, timer = d + 0x10006c, d + 0x100038
        src = _read(os.path.join(IDLE, "idle-tables.h"))
        old = "fill_gate(idt + 0x20u * 2u, timer_off);"
        self.assertIn(old, src)
        h = os.path.join(self.tmp, "plant-gate")
        os.makedirs(h)
        with open(os.path.join(h, "idle-tables.h"), "w") as fh:
            fh.write(src.replace(old, "fill_gate(idt + 0x20u * 2u, fault_off);"))
        bad = table_failures(harness_report(h, d, fault, timer, self.tmp), d, fault, timer)
        self.assertTrue(bad and bad[0].startswith("gate 0x20"), bad)


# ═══════════════════════════════════════════════════════ F2 / F3: what did not move, what is printed ═══════════════════
def _strings_of(src, fn):
    """The string literals passed to uputs() in `src`, in order (the lines a guest prints)."""
    return re.findall(r'%s\("((?:[^"\\]|\\.)*)"\)' % fn, src)


class TestTheOldPlayerIsUntouchedAndBothGuestsPrintTheSameLines(unittest.TestCase):
    def test_the_old_port_players_files_and_the_memory_players_are_exactly_the_files_the_filed_hashes_were_built_from(self):
        # the nine hash pins (IP5 A3, IP6a) prove build.sh, player.c and player.ld still build the filed bytes; this names the files themselves, so a later edit
        # to one of them shows here by name and not only as a changed module hash
        for name, want in OLD_FIXTURE_SHA.items():
            self.assertEqual(_sha(os.path.join(FIX5, name)), want, name)

    def test_the_hash_names_the_file_it_changed_in(self):
        self.assertEqual(len(OLD_FIXTURE_SHA), 8)
        self.assertNotEqual(_sha(os.path.join(FIX5, "playerpi.c")), OLD_FIXTURE_SHA["player.c"])      # the new player is a different file, beside the old

    def test_the_position_independent_player_prints_the_old_players_lines_and_differs_in_two_places_only(self):
        old, new = _read(os.path.join(FIX5, "player.c")), _read(os.path.join(FIX5, "playerpi.c"))
        self.assertEqual(_strings_of(old, "uputs"), _strings_of(new, "uputs"))
        self.assertIn("PLAYER-END", new)
        strip = lambda s: re.sub(r"/\*.*?\*/", "", s, flags=re.S)       # noqa: E731
        ol, nl = [x for x in strip(old).split("\n") if x.strip()], [x for x in strip(new).split("\n") if x.strip()]
        import difflib
        changed = [d for d in difflib.unified_diff(ol, nl, lineterm="", n=0) if d[:1] in "+-" and d[:3] not in ("+++", "---")]
        self.assertEqual(len(changed), 6, changed)                       # extern ACTS, extern NACTS, the entry stub: three lines out, three in

    def test_the_idle_guest_prints_the_old_guests_lines(self):
        old, new = _read(os.path.join(IDLE, "idle-absolute.c")), _read(os.path.join(IDLE, "idle.c"))
        self.assertEqual(_strings_of(old, "uputs"), _strings_of(new, "uputs"))
        self.assertEqual(re.findall(r"\boutb\(0x3F8, \(u8\)var\)", old), re.findall(r"\boutb\(0x3F8, \(u8\)var\)", new))
        for tag in ("IDLE-GUEST: var=", "IDLE-N: ", "IDLE-T1: ", "IDLE-T2: ", "IDLE-FIRED: ", "IDLE-END", "IDLE-S: the first edge was delivered"):
            self.assertIn(tag, new)

    def test_the_lab_run_path_of_player_py_builds_the_position_independent_player_and_build_stays_the_old_one(self):
        src = _read(os.path.join(REPO, "tools", "contract", "player.py"))
        run = src[src.index("        elif a.family:\n            play = play_for"):src.index("        else:\n            mod, extra, what = kernel_module()")]
        self.assertIn("build_module_pi(play, bdir)", run)
        self.assertNotIn("build_module(play, bdir)", run)
        build = src[src.index("    if a.family and a.build:"):src.index("    if a.run and (a.family or a.kernel):")]
        self.assertIn("build_module(play, a.build)", build)              # --build still builds the filed old module
        self.assertNotIn("build_module_pi", build)

    def test_the_idle_fixtures_old_build_is_kept_as_the_plant_and_the_new_one_is_the_default(self):
        self.assertTrue(os.path.exists(os.path.join(IDLE, "build-absolute.sh")))
        self.assertIn("idle-absolute.c", _read(os.path.join(IDLE, "build-absolute.sh")))
        self.assertIn("-fPIC -fvisibility=hidden", _read(os.path.join(IDLE, "build.sh")))
        self.assertNotIn("-fno-pic", _read(os.path.join(IDLE, "build.sh")).split("gcc -m32")[0])
        old = _read(os.path.join(IDLE, "idle-absolute.c"))
        self.assertIn("#define IDT 0x240000u", old)                      # the plant really is the old absolute source


# ═══════════════════════════════════════════════════════ GUEST-GATED: the lab runs ═══════════════════════════════════════
_LIVE = {}
# the boot ceilings, DERIVED (2 x the first watched run of each kind, next 10 s; the watched runs were taken under a labelled PROVISIONAL 60 s and 40 s,
# planning/evidence/C9-MAINT-15-.../A2-lab-runs.txt): the timer player 7.91 s, 8.12 s -> 20 s; the pci player 15.27 s, 15.33 s -> 40 s; the one-shot idle guest
# 5.59 s -> 20 s (the same numbers the IP5 and P3j modules derived); the old player's end by EPT violation 5.5 s -> 20 s
TIMER_CEILING_S, PCI_CEILING_S, IDLE_CEILING_S, PLANT_CEILING_S = 20, 40, 20, 20


def _guest_ok():
    if os.environ.get(GUEST_ROOT_ENV) == "1":
        return False
    try:
        P.require_guest()
        return True
    except (SystemExit, OSError, subprocess.TimeoutExpired):
        return False


class TestTheTinyGuestsRunToTheirEndInTheLab(unittest.TestCase):
    """Needs the pinned guest (6.8.0-134), nested qemu, gcc and sudo over <SSH-INVOCATION>; the caller holds the host's two locks."""

    @classmethod
    def setUpClass(cls):
        if not _guest_ok():
            raise unittest.SkipTest("needs the pinned guest over SSH -p 2222")
        cls.tmp = tempfile.mkdtemp(prefix="m15-live-")
        P.WD = "<HOME>/m15-t"                                   # this module's own guest folder, removed at the end
        clone = os.path.join(cls.tmp, "clone")                         # the product body of the committed head: no recorder (nothing here reads its prints)
        for cmd in (["git", "clone", "-q", "--shared", "--no-checkout", REPO, clone], ["git", "-C", clone, "checkout", "-q", "HEAD"]):
            _run(cmd)
        cls.body = P.build_body(clone)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "tmp", None):
            P.ssh("for _pf in $(find <HOME>/m15-t -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
                  "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; rm -rf <HOME>/m15-t; true", timeout=60)
            shutil.rmtree(cls.tmp, ignore_errors=True)

    def _boot(self, local_module, tag, ceiling):
        remote = "%s/mod-%s.img" % (P.WD, tag)
        P.ssh("mkdir -p %s" % P.WD, timeout=40)
        P.push(local_module, remote)
        return P.boot(self.body, remote, tag, ceiling, P.SHAPES["plain"])

    def _player(self, fam, builder, tag, ceiling):
        play = _play(fam)
        mod = builder(play, os.path.join(self.tmp, tag))
        return play, self._boot(mod, tag, ceiling)

    def test_the_position_independent_timer_player_ends_in_its_normal_end_line(self):
        play, b = self._player("timer", P.build_module_pi, "pi-timer", TIMER_CEILING_S)
        s = b["serial"]
        self.assertEqual(b["ended"], "marker", s[-400:])
        self.assertIn("GCON: PLAYER: start acts=%d" % len(play["acts"]), s)
        self.assertIn("GCON: PLAYER-END", s)
        self.assertEqual(len(re.findall(r"^GCON: PLAYER-ACT: i=", s, re.M)), len(play["acts"]))
        self.assertNotIn("EPT violation", s)

    def test_the_position_independent_pci_player_ends_in_its_normal_end_line(self):
        play, b = self._player("pci", P.build_module_pi, "pi-pci", PCI_CEILING_S)
        s = b["serial"]
        self.assertEqual(b["ended"], "marker", s[-400:])
        self.assertIn("GCON: PLAYER-END", s)
        self.assertEqual(len(re.findall(r"^GCON: PLAYER-ACT: i=", s, re.M)), len(play["acts"]))
        self.assertNotIn("EPT violation", s)

    def test_the_idle_guest_one_shot_runs_to_its_end_and_reports_one_firing(self):
        out = _build_idle(os.path.join(self.tmp, "idle"))
        mod = os.path.join(self.tmp, "idle.mod")
        _run([sys.executable, os.path.join(IDLE, "mkmod.py"), os.path.join(out, "idle.img"), "var=O n=60000", "16", mod])
        b = self._boot(mod, "idle-o", IDLE_CEILING_S)
        s = b["serial"]
        self.assertEqual(b["ended"], "marker", s[-400:])
        for tag in ("IDLE-GUEST: var=O n=0000ea60", "IDLE-N: 0000ea60", "IDLE-FIRED: 00000001", "IDLE-END"):
            self.assertIn("GCON: " + tag, s)
        t1 = int(re.search(r"GCON: IDLE-T1: ([0-9a-f]{16})", s).group(1), 16)
        t2 = int(re.search(r"GCON: IDLE-T2: ([0-9a-f]{16})", s).group(1), 16)
        self.assertGreater(t2, t1)
        self.assertNotIn("EPT violation", s)

    def test_plant_the_old_absolute_player_ends_by_ept_violation_in_the_same_lab(self):
        play, b = self._player("timer", P.build_module, "old-timer", PLANT_CEILING_S)
        s = b["serial"]
        self.assertIn("EPT violation", s)
        self.assertNotIn("GCON: PLAYER-END", s)


if __name__ == "__main__":
    unittest.main()
