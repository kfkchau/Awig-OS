# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a body that runs a boxed guest and one ordinary program on the one CPU in turns: a coroutine
# with its own stack, a switch of the body's context, the machine state the two sides do not share, a stop flag, a heartbeat). NON-GOAL: no offensive capability.
# Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the host half compiles the part's own pure function with the host's compiler and drives it, builds the body's objects, and reads
# the source. Validated by reading, by building, by the family's cut, and by the lab guest's boots. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-P5T-THE-BOX-AND-THE-ONE-PROGRAM-IN-TURNS-ON-THE-ONE-CPU-V5 (planning/exec/AWIG-SH1-P5T-THE-BOX-AND-THE-ONE-PROGRAM-IN-TURNS-ON-THE-ONE-CPU-V5.md; the keys' road, part A).

THE ONE CLAIM: THE BOX AND THE REAL PYTHON RUN IN TURNS ON THE ONE CPU. A guest declared standing (part B's flag) is brought up inside the interpreter floor after the program's environment stands; the program's read of
fd 0 with no key gives the box its turns until the box ends; the box's end gives the program the end of input; at the program's end a box that still stands is ended in order; every other guest runs as today.
No typed size and no typed hash of a made output stands in this file: the guest's digest is read from the build.

  HOST HALF   the mark and the family's cut over the part's lines; the form of the ceiling (a marked line directly above the base `if`, and one directly above the idle bound); the placements; the objects built with the
              body's own flags (vmx.o's statics, box_run's frame, the plant switches); the part's one pure function compiled and driven; the program's module; the verdict functions of the boots, each shown able to fail.
  GUEST HALF  (guest-gated; one boot at a time under the shared guard; AWIGOS_P5T_CLASSES names the windows to run: wait, bytes, idle, order, plants_a, plants_b) the LEDGER body with the probe tree that carries the program, by the
              P3e route with the test's own -m.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)

import pin_family  # noqa: E402  (the family's one cut)
import rebase_pin  # noqa: E402

BODY = os.path.join(ROOT, "src", "awigos", "body")
VMX_C = os.path.join(BODY, "vmx.c")
KMAIN_C = os.path.join(BODY, "kmain.c")
SERVE_C = os.path.join(BODY, "serve.c")
ENCL_C = os.path.join(BODY, "enclosure.c")
BODY_H = os.path.join(BODY, "body.h")
FIXT = os.path.join(HERE, "fixtures", "sh1_p5t_turns")
P3L_FIXT = os.path.join(HERE, "fixtures", "c9_p3l_linux")
MARK = "sh1_p5t"
RUNMOD_A = "tests.fixtures.sh1_p5t_turns.turns_program.ProgramA"
RUNMOD_B = "tests.fixtures.sh1_p5t_turns.turns_program.ProgramB"
MEM_MIB = 640            # the test's own -m: the guest's 128 MiB, the sealed image, the tree, the Python run's peak and the body's frames, with room (planning/evidence/AWIG-SH1-S0-THE-SHELLS-LOOP-RUN-BY-THE-BODYS-REAL-PYTHON-IN-THE-LAB-SPIKE-V2/FINDINGS.md section 2)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel):
    t = pin_family._git_show(ROOT, rebase_pin.REBASE_COMMIT, rel)
    if t is None:
        raise unittest.SkipTest("SKIP NO-GIT: the rebase commit is not in this checkout")
    return rebase_pin.with_post_rebase_delta(rel, t)


def _p3e():
    import test_c9_p3e_a_linux_kernel_runs_in_the_box as m
    return m


def _flags():
    """the body's own compile flags, read from build.sh (the one line `CFLAGS="..."`), with the include folder named."""
    line = [ln for ln in _read(os.path.join(BODY, "build.sh")).split("\n") if ln.startswith("CFLAGS=")][0]
    return line[len('CFLAGS="'):-1].replace("-I$SRCDIR", "-I" + BODY).split()


INTERP_DEFS = ["-DPROVER_PRESENT", "-DDYNAMIC_FLOOR", "-DINTERP_FLOOR", "-DGATE_ON_BODY", "-DLEDGER_ON_BODY", '-DSEALED_IMG_SHA256HEX="00"']
P5_EDIT = ("vmx.c", "        if (!g_guest_standing)   /* sh1_p5t */\n#ifndef PLANT_BOX_IDLE_UNBOUNDED", "#ifndef PLANT_BOX_IDLE_UNBOUNDED")      # plant 5: the window of 20 s counted for a standing guest
P6_EDIT = ("vmx.c", "        if ((ch0_next(L, now) == 0 || (L->pic[0].imr & 1u)) && !L->dv.wired) {", "        if (1) {")                      # plant 6: lnx_idle's first rule held at the first idle wait
P7_EDIT = ("vmx.c", "    vx_outb(0x21, pic_mask);\n    if (lnx) { p3m4d_close(LNX()); }", "    if (lnx) { p3m4d_close(LNX()); }")      # plant 7 with the switch: the box's end leaves the 8259's master masked (the program's tick line)
SINGLES = {"vmx.c": 7, "serve.c": 1, "enclosure.c": 2, "kmain.c": 2, "body.h": 0}
REGIONS = {"vmx.c": 1, "serve.c": 1, "enclosure.c": 0, "kmain.c": 1, "body.h": 1}


# ═══════════════════ VERDICT FUNCTIONS OF THE BOOTS (pure: each is shown able to fail below) ═══════════════════
def stop_of(serial):
    m = re.findall(r"^BOX: guest stopped \((.*)\)$", serial, re.M)
    return m[-1] if m else None


def program_lines(serial, cls):
    return re.findall(r"P5T-PROGRAM-%s .*$" % cls, serial, re.M)      # not anchored: unittest's verbose report puts its own `... ` before the program's line


def turns_of(serial):
    m = re.findall(r"^BOX-TURNS: turns=(\d+)$", serial, re.M)
    return int(m[0]) if len(m) == 1 else None


def sum_rule(serial):
    """full rows + counted repeats = BOX-END exits, over the whole run (the box's own rule, vmx.c)."""
    p3e = _p3e()
    e = p3e.END_RE.findall(serial)
    if len(e) != 1:
        return False, "BOX-END is printed %d times, not once" % len(e)
    rows = len(p3e.ROW_RE.findall(serial))
    cls = sum(int(m[2]) for m in p3e.CLASS_RE.findall(serial))
    return (rows + cls == int(e[0][0])), "rows %d + counted repeats %d against BOX-END exits %s" % (rows, cls, e[0][0])


def once_verdict(serial):
    """BOX-SET and BOX-END once each, BOX-POOL printed once, the sum rule over the whole run. A standing box's before and after are NOT equal: the program runs between them and takes frames (a lab boot: 2,713 frames of the Python run); pool_verdict is the check that the box returned its own."""
    p3e = _p3e()
    probs = []
    if serial.count("BOX-SET: begin") != 1:
        probs.append("BOX-SET begin is printed %d times" % serial.count("BOX-SET: begin"))
    if len(p3e.END_RE.findall(serial)) != 1:
        probs.append("BOX-END is printed %d times" % len(p3e.END_RE.findall(serial)))
    pools = p3e.POOL_RE.findall(serial)
    if len(pools) != 1:
        probs.append("BOX-POOL is printed %d times, not once" % len(pools))
    ok, why = sum_rule(serial)
    if not ok:
        probs.append("the sum rule: " + why)
    return probs


def exit_pool(serial):
    m = re.findall(r"^FRAME-POOL-FREE-AT-EXIT: 0x([0-9a-f]+)$", serial, re.M)
    return int(m[0], 16) if len(m) == 1 else None


def pool_verdict(standing, today):
    """the box returned every frame it took (and its stack): the same program over the same guest with and without the word leaves the same pool at the program's exit (the box has ended before it, in both)."""
    a, b = exit_pool(standing), exit_pool(today)
    if a is None or b is None:
        return ["a boot has no one FRAME-POOL-FREE-AT-EXIT line"]
    return [] if a == b else ["the pool at the program's exit is 0x%x with the standing guest and 0x%x as today's order" % (a, b)]


def wait_verdict(serial):
    """A2 (i), (ii): class A with the standing guest: the box's turns run, the guest ends by its own call, the program reads the end of input and prints its line."""
    probs = once_verdict(serial)
    t = turns_of(serial)
    if t is None or t <= 0:
        probs.append("BOX-TURNS is %r, not a count above 0" % (t,))
    if stop_of(serial) != "HLT":
        probs.append("the box's stop is %r, not HLT" % (stop_of(serial),))
    lines = program_lines(serial, "A")
    if len(lines) != 1:
        probs.append("the program printed %d class A lines" % len(lines))
    else:
        m = re.match(r"P5T-PROGRAM-A reads=(\d+) bytes=0 first=(\S+) second=(\S+) equal=True slept=True$", lines[0])
        if not m or m.group(2) != m.group(3):
            probs.append("the program's line is not the end-of-input line with two equal values: %r" % lines[0])
    if "LEDGER-RESULT OK" not in serial:
        probs.append("no LEDGER-RESULT OK")
    if "FLOOR3C-ACTS" not in serial:
        probs.append("no FLOOR3C-ACTS line")
    if serial.find("BOX-START:") < 0 or (lines and serial.find("BOX-START:") > serial.find(lines[0])):
        probs.append("the box did not start before the program's line")
    return probs


def program_bytes(serial):
    """the program's own lines on fd 1 and fd 2: from LEDGER-RUN-BEGIN to LEDGER-RESULT, time marks set aside."""
    i = serial.find("LEDGER-RUN-BEGIN")
    j = serial.find("LEDGER-RESULT", i)
    if i < 0 or j < 0:
        return None
    seg = serial[i:j]
    seg = re.sub(r"\bin \d+\.\d+s\b", "in <time>s", seg)
    return "\n".join(ln for ln in seg.split("\n") if not re.match(r"^(BOX|GUEST|H3|GCON|LNX|WALLCLOCK)", ln))


def bytes_verdict(with_guest, no_guest):
    probs = []
    a, b = program_bytes(with_guest), program_bytes(no_guest)
    if a is None or b is None:
        probs.append("a boot has no program run")
    elif a != b:
        probs.append("the program's own lines differ between the two boots")
    if len(program_lines(with_guest, "B")) != 1 or len(program_lines(no_guest, "B")) != 1:
        probs.append("class B did not print its one line in each boot")
    probs += once_verdict(with_guest)
    if "BOX-TURNS: turns=0" not in with_guest:
        probs.append("class B never reads: the box was given no turn, BOX-TURNS is not turns=0")
    return probs


def idle_verdict(serial):
    """A2 (iv): the program waits on fd 0 through the guest's 25,000 ms: its read returns only after the guest's line after its sleep; the stop is HLT."""
    probs = []
    g = serial.find("H3-SAY P5T idle stage: the sleep of 25000 ms ended")
    lines = program_lines(serial, "A")
    if g < 0:
        probs.append("the guest's line after its sleep is not shown")
    if len(lines) != 1:
        probs.append("the program printed %d class A lines" % len(lines))
    elif g >= 0 and serial.find(lines[0]) < g:
        probs.append("the program's read returned before the guest's line after its sleep")
    if stop_of(serial) != "HLT":
        probs.append("the stop is %r, not HLT" % (stop_of(serial),))
    if "no guest exit for window" in serial:
        probs.append("the window of 20 s ended the standing guest")
    return probs


def order_verdict(serial):
    """A2 (v): the same guest without the word: box_run to its end at today's place, then the floor; the program's read gives the end of input at once."""
    probs = []
    e = serial.find("BOX-END:")
    h = serial.find("FLOOR3C-HANDOVER")
    if e < 0 or h < 0 or e > h:
        probs.append("BOX-END does not come before the floor's handover")
    if "BOX-TURNS" in serial or "GUEST-DECLARED" in serial:
        probs.append("a line of a standing guest is printed")
    if len(program_lines(serial, "A")) != 1:
        probs.append("the program did not print its class A line")
    return probs


# ═══════════════════════════ HOST HALF ═══════════════════════════
class TestTheMarkAndTheCut(unittest.TestCase):
    """THE GUARDS in the family pin's own form: every line the part adds stands under its own mark, in pure additions, and the cut shows the base."""

    def test_the_mark_follows_the_first_part_and_each_body_file_equals_the_base_beside_it(self):
        self.assertEqual(pin_family.FAMILY.index(MARK), pin_family.FAMILY.index("sh1_p5i") + 1)
        for rel in ("kmain.c", "vmx.c", "serve.c", "enclosure.c", "body.h", "vmx.S", "enclosure.S"):
            r = "src/awigos/body/" + rel
            cur = _read(os.path.join(ROOT, r))
            self.assertEqual(pin_family.beside(cur, "sh1_p5i"), pin_family.beside(_git_show(r), "sh1_p5i"), r)

    def test_each_file_carries_its_marked_lines_and_regions_and_no_other_file_carries_the_mark(self):
        for rel, n in SINGLES.items():
            text = _read(os.path.join(BODY, rel))
            singles = [ln for ln in text.split("\n") if ln.rstrip().endswith("/* %s */" % MARK) and "/* %s BEGIN" % MARK not in ln]
            self.assertEqual(len(singles), n, rel)
            self.assertEqual(text.count("/* %s BEGIN" % MARK), REGIONS[rel], rel)
            self.assertEqual(text.count("/* %s END */\n\n" % MARK), REGIONS[rel], rel + ": a region ends with its mark and one blank line")
        for rel in sorted(os.listdir(BODY)):
            if rel not in SINGLES and rel.endswith((".c", ".h", ".S")):
                self.assertNotRegex(_read(os.path.join(BODY, rel)), r"sh1_p5t\b", rel)

    def test_no_base_line_of_vmx_c_is_removed(self):
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", rebase_pin.REBASE_COMMIT, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        if r.returncode != 0:
            self.skipTest("SKIP NO-GIT")
        removed = [ln for ln in r.stdout.decode().split("\n") if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "vmx.c: the part adds lines only")

    def test_plant_a_line_outside_the_mark_or_under_a_foreign_mark_reds_the_cut(self):
        text = _read(VMX_C)
        base_cut = pin_family.beside(_git_show("src/awigos/body/vmx.c"), "sh1_p5i")
        self.assertEqual(pin_family.beside(text, "sh1_p5i"), base_cut)
        self.assertNotEqual(pin_family.beside(text.replace("\n", "\n/* a line with no mark */\n", 1), "sh1_p5i"), base_cut)
        self.assertNotEqual(pin_family.beside(text.replace("\n", "\n/* a line under a foreign mark sh1_p5z */\n", 1), "sh1_p5i"), base_cut)
        stray = text.replace("   /* sh1_p5t */\n", "\n", 1)
        self.assertNotEqual(stray, text)
        self.assertNotEqual(pin_family.beside(stray, "sh1_p5i"), base_cut, "a line of the part without its mark is compared")
        self.assertNotEqual(pin_family.beside(text.replace("static inline uint64_t vx_cr0(void)", "static inline uint64_t vx_cr0x(void)", 1), "sh1_p5i"), base_cut, "an edit of a base line is compared")


class TestTheFormsAndPlaces(unittest.TestCase):
    """THE DESIGN (3), (4), (7), (8), (9), (10): where each line stands, read from the source; each check shown able to fail by the same text with the line moved."""

    CEIL = (r"\n[^\n]*if \(g_guest_standing && box_p5t_stop_asked\(\)\) \{ stopped = \"the program ended\"; break; \}   /\* sh1_p5t \*/\n"
            r"            if \(!g_guest_standing \|\| box\.nrows >= BOX_MAX_ROWS\)   /\* sh1_p5t \*/\n"
            r"            if \(box\.nrows >= BOX_MAX_ROWS \|\| \(lnx && LNX\(\)->nexit >= BOX_LNX_EXIT_CAP\)\) \{ stopped = \"exit cap\"; break; \}\n")
    IDLE = r"        p3m4b_may_wake: ;[^\n]*\n        if \(!g_guest_standing\)   /\* sh1_p5t \*/\n#ifndef PLANT_BOX_IDLE_UNBOUNDED"

    def setUp(self):
        self.vmx = _read(VMX_C)

    def test_the_ceiling_is_one_marked_line_directly_above_the_base_if_after_the_stop_flag_and_the_idle_guard_above_the_bound(self):
        self.assertRegex(self.vmx, self.CEIL)
        self.assertRegex(self.vmx, self.IDLE)
        moved = self.vmx.replace("            if (!g_guest_standing || box.nrows >= BOX_MAX_ROWS)   /* sh1_p5t */\n", "")
        self.assertNotRegex(moved, self.CEIL, "CONTROL: the guard line removed, the form is gone")
        self.assertNotRegex(self.vmx.replace("        if (!g_guest_standing)   /* sh1_p5t */\n#ifndef PLANT_BOX_IDLE_UNBOUNDED", "#ifndef PLANT_BOX_IDLE_UNBOUNDED", 1), self.IDLE, "CONTROL: the idle guard removed, the form is gone")

    def test_the_rate_the_host_trap_the_first_pause_and_the_yield_stand_where_the_design_puts_them(self):
        self.assertRegex(self.vmx, r"uint64_t hz = box_measure_tsc_hz\(BOX_REF_TICKS, &span_tsc\);\n        if \(g_guest_standing\) \{ hz = g_sh1_p5t_hz; span_tsc = g_sh1_p5t_span; \}   /\* sh1_p5t \*/\n")
        self.assertEqual(len(re.findall(r"tsc_hz\s*=\s*hz;", self.vmx)), 1, "the p3f source check counts one `tsc_hz = hz;`")
        self.assertRegex(self.vmx, r"e \|= vx_vmwrite\(F_HOST_TR_BASE, 0\);\n        if \(g_guest_standing\) \{ e \|= vx_vmwrite\(F_HOST_TR_SEL, 0x30\); e \|= vx_vmwrite\(F_HOST_TR_BASE, box_p5t_tss_base\(hgdt\.base, 0x30\)\); \}   /\* sh1_p5t \*/\n")
        self.assertRegex(self.vmx, r"const char \*stopped = 0;\n        if \(g_guest_standing\) \{ box_p5t_pause\(\); \}   /\* sh1_p5t \*/\n        for \(;;\) \{\n")
        self.assertRegex(self.vmx, r"if \(on_exit_lnx\(L, basic_reason\)\) \{[^\n]*break; \}\n                if \(g_guest_standing && box_p5t_turn_over\(basic_reason\)\) \{ box_p5t_pause\(\); \}   /\* sh1_p5t \*/\n                continue;\n")
        self.assertEqual(self.vmx.count("void box_run(void) {"), 1, "box_run stays one symbol with its own frame")

    def test_the_other_files_stand_where_the_design_puts_them(self):
        km, enc, srv = _read(KMAIN_C), _read(ENCL_C), _read(SERVE_C)
        self.assertRegex(km, r"    if \(g_guest_standing\) \{ g_sh1_p5t_hz = box_rate_p5t\(&g_sh1_p5t_span\); \}   /\* sh1_p5t \*/\n    if \(!g_guest_standing\)   /\* sh1_p5t \*/\n    box_run\(\);\n")
        self.assertRegex(enc, r"    pit_init\(SCHED_PIT_HZ\);\n    sched_init\(\);\n    if \(g_guest_standing\) \{ sh1_p5t_bringup\(\); \}   /\* sh1_p5t \*/\n\n    uint64_t target = g_dyn_entry;")
        self.assertRegex(enc, r"    g_serve_phase = 0;\n    g_sched_on = 0;\n(?:    sh1_s3b_hold_end\(\);   /\* sh1_s3b \*/\n)?    if \(g_guest_standing\) \{ sh1_p5t_leave\(\); \}   /\* sh1_p5t \*/\n\n    if \(jv == 2\) \{")
        self.assertRegex(srv, r"    case SYS_read:        cat = CAT_ACT;[^\n]*\n(?:        SH1_K12_DISPATCH\(a0, a1, a2, &ans\)   /\* sh1_k12 \*/\n)?(?:        if \(sh1_p5k_read0\(a0, a1, a2, &ans\)\) \{ break; \}   /\* sh1_p5k \*/\n)?        if \(sh1_p5t_read0\(a0\)\) \{ ans = 0; break; \}   /\* sh1_p5t \*/\n        ans = g_dyn_fs_on \? serve_read_fs\(a0, a1, a2\) : serve_file_act\(SYS_read, a0, a1, a2\); break;")
        # the bring-up is after the environment stands and before the program's first entry; the leave serves a fault and an exit alike
        fl = enc[enc.index("int floor3_interp_run(void) {"):]
        self.assertLess(fl.index("sh1_p5t_bringup(); }   /* sh1_p5t */"), fl.index("enter_ring3_main(target, g_floor_rsp);"))
        self.assertLess(fl.index("enter_ring3_main(target, g_floor_rsp);"), fl.index("sh1_p5t_leave(); }   /* sh1_p5t */"))
        self.assertLess(fl.index("sh1_p5t_leave(); }   /* sh1_p5t */"), fl.index("if (jv == 2) {"))

    def test_the_handle_is_serve_cs_one_static_and_the_part_adds_no_static_to_vmx_c_or_to_struct_lnx(self):
        srv = _read(SERVE_C)
        self.assertEqual(len(re.findall(r"^static struct sh1_p5t_handle g_sh1_p5t;$", srv, re.M)), 1)
        for rel in ("vmx.c", "kmain.c", "enclosure.c"):
            self.assertNotRegex(_read(os.path.join(BODY, rel)), r"static\s+(?:volatile\s+)?struct sh1_p5t_handle", rel)
        region = self.vmx[self.vmx.index("/* sh1_p5t BEGIN"):self.vmx.index("/* sh1_p5t END */")]
        self.assertEqual(re.findall(r"^static (?!inline|void|int|uint)[^\n(]*;", region, re.M), [], "no file-scope datum in the region")
        lnx = re.search(r"struct lnx \{.*?\n\};", self.vmx, re.S)
        self.assertIsNotNone(lnx)
        self.assertNotRegex(lnx.group(0), r"p5t", "struct lnx gains no member")

    def test_the_four_switches_of_the_scratch_bodies_are_in_the_region_and_nowhere_else(self):
        region = self.vmx[self.vmx.index("/* sh1_p5t BEGIN"):self.vmx.index("/* sh1_p5t END */")]
        for name in ("PLANT_P5T_RERUN", "PLANT_P5T_ZERO_FPU", "PLANT_P5T_SKIP_LSTAR", "PLANT_P5T_LEAVE_MASKED"):
            self.assertEqual(self.vmx.count(name), region.count(name), name)
            self.assertGreaterEqual(region.count(name), 1, name)
        for rel in ("kmain.c", "serve.c", "enclosure.c", "body.h"):
            self.assertNotIn("PLANT_P5T", _read(os.path.join(BODY, rel)), rel)


class TestTheScratchBodies(unittest.TestCase):
    """THE GUEST PLANTS' SOURCE EDITS: each old text stands exactly once in the real source, so the scratch edit made in the guest cannot be a silent no-op."""

    def test_each_edit_target_is_found_exactly_once_and_the_edit_changes_the_text(self):
        vmx = _read(VMX_C)
        for rel, old, new in (P5_EDIT, P6_EDIT, P7_EDIT):
            self.assertEqual(rel, "vmx.c")
            self.assertEqual(vmx.count(old), 1, old)
            self.assertNotEqual(vmx.replace(old, new), vmx)


class TestTheObjects(unittest.TestCase):
    """THE BODY's OBJECTS BUILT WITH ITS OWN FLAGS: vmx.o gains no static datum, box_run's frame stays small, every file of the part compiles clean, and each switch changes the object."""

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("objdump") and shutil.which("size")):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler and binutils are needed")
        cls.tmp = tempfile.mkdtemp(prefix="p5t-obj-")
        cls.cc = ["gcc"] + _flags()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def build(self, rel, name, defs=(), src=None):
        out = os.path.join(self.tmp, name + ".o")
        path = os.path.join(BODY, rel)
        if src is not None:
            path = os.path.join(self.tmp, name + ".c")
            with open(path, "w") as f:
                f.write(src)
        r = subprocess.run(self.cc + list(defs) + ["-c", path, "-o", out], capture_output=True, timeout=300)
        return r, out

    def frame(self, obj):
        dis = subprocess.run(["objdump", "-d", "--no-show-raw-insn", obj], capture_output=True, timeout=120).stdout.decode()
        m = re.search(r"<box_run>:\n(?:.*\n)*?\s+[0-9a-f]+:\s+sub\s+\$0x([0-9a-f]+),%rsp", dis)
        return int(m.group(1), 16) if m else None

    def test_vmx_o_adds_no_static_datum_and_box_run_s_frame_grows_by_less_than_256_bytes(self):
        r, obj = self.build("vmx.c", "vmx")
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        base = _git_show("src/awigos/body/vmx.c")
        r0, obj0 = self.build("vmx.c", "vmx0", src=base)
        self.assertEqual(r0.returncode, 0, r0.stderr.decode())

        def statics(o):
            nm = subprocess.run(["nm", "-S", o], capture_output=True).stdout.decode()
            return sorted((n, sz) for _a, sz, t, n in re.findall(r"^([0-9a-f]+) ([0-9a-f]+) ([A-Za-z]) (\S+)$", nm, re.M) if t in "bBdD")
        self.assertEqual(statics(obj), statics(obj0), "the same static data, the same sizes")
        size = subprocess.run(["size", obj], capture_output=True).stdout.decode()
        self.assertEqual(re.search(r"^\s*\d+\s+(\d+)\s+(\d+)", size, re.M).groups(), re.search(r"^\s*\d+\s+(\d+)\s+(\d+)", subprocess.run(["size", obj0], capture_output=True).stdout.decode(), re.M).groups())
        a, b = self.frame(obj), self.frame(obj0)
        self.assertIsNotNone(a)
        self.assertLess(a - b, 256, "box_run's frame grew by %d bytes" % (a - b))
        nm = subprocess.run(["nm", obj], capture_output=True).stdout.decode()
        for sym in ("box_p5t_start", "box_p5t_resume", "box_p5t_pause", "box_p5t_main", "box_p5t_tss_base", "box_p5t_turn_over", "box_p5t_stop_asked", "box_rate_p5t", "box_run"):
            self.assertRegex(nm, r"(?m) T %s$" % sym, sym)
        for sym in ("sh1_p5t_handle", "body_setjmp", "body_longjmp", "g_guest_standing", "g_sh1_p5t_hz", "g_sh1_p5t_span"):
            self.assertRegex(nm, r"(?m) U %s$" % sym, sym + ": the part reaches it by one extern and defines no second copy")

    def test_each_file_of_the_part_compiles_with_the_floors_defines_and_no_warning_names_the_part(self):
        for rel in ("vmx.c", "serve.c", "kmain.c", "enclosure.c"):
            r, _ = self.build(rel, "f-" + rel[:-2], INTERP_DEFS)
            self.assertEqual(r.returncode, 0, rel + ": " + r.stderr.decode()[-1500:])
            self.assertNotRegex(r.stderr.decode(), r"p5t", rel + ": a diagnostic names the part")

    def test_each_scratch_body_switch_compiles_and_changes_the_object(self):
        r, obj = self.build("vmx.c", "vmx-prod")
        self.assertEqual(r.returncode, 0)
        prod = open(obj, "rb").read()
        for name in ("PLANT_P5T_RERUN", "PLANT_P5T_ZERO_FPU", "PLANT_P5T_SKIP_LSTAR", "PLANT_P5T_LEAVE_MASKED"):
            r, o = self.build("vmx.c", "vmx-" + name, ["-D" + name])
            self.assertEqual(r.returncode, 0, name + ": " + r.stderr.decode()[-800:])
            self.assertNotEqual(open(o, "rb").read(), prod, name + ": the switch changes the object")


HARNESS = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static uint64_t g_encl_gdt[8];
%(enc)s
%(fn)s
int main(int argc, char **argv) {
    uint64_t base = strtoull(argv[1], 0, 16);
    memset(g_encl_gdt, 0, sizeof(g_encl_gdt));
    set_tss_desc(6, base, 103);
    printf("%%llx\n", (unsigned long long)box_p5t_tss_base((uint64_t)(uintptr_t)g_encl_gdt, 0x30));
    return 0;
}
"""


class TestTheTssBase(unittest.TestCase):
    """THE ONE PURE FUNCTION: the host TR of a standing guest takes the TSS base from the enclosure's GDT. The body's own encoder (set_tss_desc, enclosure.c) writes the descriptor and the part's decoder reads it back."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler is needed")
        cls.tmp = tempfile.mkdtemp(prefix="p5t-tss-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def exe(self, name, fn):
        enc = re.search(r"static void set_tss_desc\(.*?\n}\n", _read(ENCL_C), re.S).group(0)
        src = os.path.join(self.tmp, name + ".c")
        with open(src, "w") as f:
            f.write(HARNESS % {"enc": enc, "fn": fn})
        out = os.path.join(self.tmp, name)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wno-unused-variable", "-Werror", "-o", out, src], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode())
        return out

    def fn(self):
        return re.search(r"uint64_t box_p5t_tss_base\(.*?\n}\n", _read(VMX_C), re.S).group(0)

    def run_base(self, exe, base):
        return int(subprocess.run([exe, "%x" % base], capture_output=True, timeout=30).stdout.decode().strip(), 16)

    def test_the_base_the_encoder_wrote_is_the_base_the_part_reads_back(self):
        exe = self.exe("good", self.fn())
        for base in (0x2d3324, 0x400000, 0xffffffff, 0x123456789abcdef0 & 0xffffffffffffffff, 0x7f00_0000_1234, 0):
            self.assertEqual(self.run_base(exe, base), base, hex(base))

    def test_plant_a_decoder_that_drops_the_high_half_or_the_top_byte_reads_another_base(self):
        good = self.fn()
        for old, new in ((" | ((hi & 0xFFFFFFFFull) << 32)", ""), ("(((lo >> 56) & 0xFFull) << 24)", "0ull"), ("(lo >> 16) & 0xFFFFFFull", "(lo >> 16) & 0xFFFFull")):
            self.assertIn(old, good)
            exe = self.exe("plant%d" % abs(hash(old)), good.replace(old, new))
            self.assertNotEqual(self.run_base(exe, 0x123456789abcdef0), 0x123456789abcdef0, old)


class TestTheProgram(unittest.TestCase):
    """THE ONE PROGRAM's module: named by the form the ledger script imports, class A reads to the end of input, class B never reads."""

    def setUp(self):
        if ROOT not in sys.path:
            sys.path.insert(0, ROOT)

    def test_the_names_the_run_mode_would_read_load_and_class_b_prints_its_one_fixed_line(self):
        import io
        import unittest as u
        for name in (RUNMOD_A, RUNMOD_B):
            self.assertTrue(re.match(r"^tests\.fixtures\.sh1_p5t_turns\.turns_program\.Program[AB]$", name))
            suite = u.TestLoader().loadTestsFromName(name)
            self.assertEqual(suite.countTestCases(), 1, name)
        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        try:
            res = u.TextTestRunner(stream=io.StringIO()).run(u.TestLoader().loadTestsFromName(RUNMOD_B))
        finally:
            sys.stdout = old
        self.assertTrue(res.wasSuccessful())
        self.assertEqual(buf.getvalue().strip(), "P5T-PROGRAM-B fixed line, no read of fd 0")

    def test_class_a_reads_a_closed_input_once_and_counts_the_bytes_of_an_open_one(self):
        sys.path.insert(0, ROOT)
        from tests.fixtures.sh1_p5t_turns import turns_program as tp
        r, w = os.pipe()
        os.close(w)
        reads, total, first, second, slept = tp.run_a(r)
        os.close(r)
        self.assertEqual((reads, total, first == second, slept), (1, 0, True, True))
        r, w = os.pipe()
        os.write(w, b"abc")
        os.close(w)
        reads, total, _f, _s, _sl = tp.run_a(r)
        os.close(r)
        self.assertEqual((reads, total), (2, 3), "the program reads to the end of input, whatever the input holds")

    def test_the_idle_stage_script_is_one_sleep_of_25000_ms_and_no_driver_load(self):
        lines = [ln for ln in _read(os.path.join(FIXT, "conf-idle.txt")).split("\n") if ln and not ln.startswith("#")]
        self.assertEqual(lines, ["say P5T idle stage: start", "sleep_ms 25000", "say P5T idle stage: the sleep of 25000 ms ended", "done"])
        self.assertIn("sleep_ms", _read(os.path.join(P3L_FIXT, "init.c")), "the kept init's own step reads it; the fixture is read only here")


class TestTheVerdicts(unittest.TestCase):
    """THE BOOTS' VERDICTS, over a good serial and over the serial with one thing moved: each verdict can fail."""

    BEGIN = "BOX-SET: begin x\nBOX-SET: end\nBOX-START: linux guest entry, stop window 20 s\n"
    ROWS = "".join("BOX-ROW: seq=0x%08x reason=0x00000001 addr=0x0000000000000000 dir=NONE size=0 value=0x0000000000000000 verdict=SERVED sig=0 chain=0\n" % i for i in range(3))
    GOOD_A = (BEGIN + "LEDGER-RUN-BEGIN x\nP5T-PROGRAM-A reads=1 bytes=0 first=0.6666666666666666 second=0.6666666666666666 equal=True slept=True\nLEDGER-RESULT OK ran=1 failures=0 errors=0 skipped=0\n"
              + ROWS + "BOX-CLASS: CPUID kind=cpu exits=7 first=1\nBOX-END: exits=10 served=3 refused=0\nBOX-POOL: free frames before=0x00001000 after=0x00000f00\n"
              "BOX: guest stopped (HLT)\nBOX-TURNS: turns=4\nFLOOR3C-ACTS: FAIL\n")

    def test_the_wait_verdict_passes_the_good_serial_and_each_missing_thing_reds_it(self):
        self.assertEqual(wait_verdict(self.GOOD_A), [])
        for old, new in (("BOX-TURNS: turns=4", "BOX-TURNS: turns=0"), ("(HLT)", "(exit cap)"), ("equal=True", "equal=False"), ("BOX-END: exits=10", "BOX-END: exits=11"),
                         ("BOX-SET: begin x\n", "BOX-SET: begin x\nBOX-SET: begin x\n"), ("FLOOR3C-ACTS: FAIL\n", ""), ("LEDGER-RESULT OK", "LEDGER-RESULT FAILED")):
            self.assertNotEqual(wait_verdict(self.GOOD_A.replace(old, new)), [], old)

    def test_a_standing_boxs_pool_lines_differ_by_the_programs_frames_and_the_exit_pool_check_can_fail(self):
        self.assertEqual(once_verdict(self.GOOD_A), [], "before and after differ: the program took frames between them")
        self.assertNotEqual(once_verdict(self.GOOD_A + "BOX-POOL: free frames before=0x00000001 after=0x00000001\n"), [], "two BOX-POOL lines")
        a = "FRAME-POOL-FREE-AT-EXIT: 0x00009999\n"
        self.assertEqual(pool_verdict(a, a), [])
        self.assertNotEqual(pool_verdict(a, a.replace("9999", "9991")), [], "a leaked frame of the box")
        self.assertNotEqual(pool_verdict(a, ""), [])

    def test_the_program_line_is_found_behind_unittests_own_prefix(self):
        s = "test_x (m.ProgramB.test_x) ... P5T-PROGRAM-B fixed line, no read of fd 0\nok\n"
        self.assertEqual(program_lines(s, "B"), ["P5T-PROGRAM-B fixed line, no read of fd 0"])
        self.assertEqual(program_lines(s, "A"), [])

    def test_the_byte_equal_verdict_reds_a_changed_program_line_and_a_box_given_a_turn(self):
        b = self.GOOD_A.replace(self.GOOD_A[self.GOOD_A.index("P5T-PROGRAM-A"):self.GOOD_A.index("LEDGER-RESULT")], "P5T-PROGRAM-B fixed line, no read of fd 0\n").replace("turns=4", "turns=0")
        nog = "LEDGER-RUN-BEGIN x\nP5T-PROGRAM-B fixed line, no read of fd 0\nLEDGER-RESULT OK ran=1\n"
        self.assertEqual(bytes_verdict(b, nog), [])
        self.assertNotEqual(bytes_verdict(b, nog.replace("fixed line", "fixed lines")), [])
        self.assertNotEqual(bytes_verdict(b.replace("turns=0", "turns=2"), nog), [])

    def test_the_idle_verdict_reds_a_read_that_returned_early_and_a_stop_by_the_window(self):
        good = ("H3-SAY P5T idle stage: the sleep of 25000 ms ended\nP5T-PROGRAM-A reads=1 bytes=0 first=0.5 second=0.5 equal=True slept=True\nBOX: guest stopped (HLT)\n")
        self.assertEqual(idle_verdict(good), [])
        early = "P5T-PROGRAM-A reads=1 bytes=0 first=0.5 second=0.5 equal=True slept=True\nH3-SAY P5T idle stage: the sleep of 25000 ms ended\nBOX: guest stopped (HLT)\n"
        self.assertNotEqual(idle_verdict(early), [])
        self.assertNotEqual(idle_verdict(good.replace("(HLT)", "(no guest exit for 20 s)")), [])

    def test_the_order_verdict_reds_a_box_that_ends_after_the_floor_starts_and_a_line_of_a_standing_guest(self):
        good = "BOX-END: exits=1 served=1 refused=0\nFLOOR3C-HANDOVER: entry=0x1\nP5T-PROGRAM-A reads=1 bytes=0 first=1 second=1 equal=True slept=True\n"
        self.assertEqual(order_verdict(good), [])
        self.assertNotEqual(order_verdict("FLOOR3C-HANDOVER: entry=0x1\nBOX-END: exits=1 served=1 refused=0\nP5T-PROGRAM-A reads=1 bytes=0\n"), [])
        self.assertNotEqual(order_verdict(good + "BOX-TURNS: turns=1\n"), [])


# ═══════════════════════════ GUEST HALF ═══════════════════════════
WD = "/tmp/p5t-box"                      # the guest's scratch folder of this module (removed at tearDownModule unless AWIGOS_P5T_KEEP=1)
_DRV = {}
_FACT = {}
_BOOTS = {}


def _keep():
    return os.environ.get("AWIGOS_P5T_KEEP") == "1"


def _selected(name):
    sel = os.environ.get("AWIGOS_P5T_CLASSES")
    return sel is None or name in [s.strip() for s in sel.split(",")]


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p5t", os.path.join(HERE, "test_c9_p3e_a_linux_kernel_runs_in_the_box.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = WD
        m._QEMU = m._QEMU.replace("-m 256", "-m %d" % MEM_MIB)
        assert "-m %d" % MEM_MIB in m._QEMU, "the P3e line's own -m was not found to set"
        _DRV["m"] = m
    return _DRV["m"]


def g(cmd, timeout=300, data=None):
    r = _driver()._ssh(cmd, timeout=timeout, data=data)
    return r.returncode, r.stdout.decode(errors="replace"), r.stderr.decode(errors="replace")


def _mem_wait():
    """the boot clause: host MemAvailable at or above 1.5 GiB at the moment of each boot (waits, never stacks); a seat's hold of the lab guest read the floor before it started the guest (AWIGOS_P5T_HELD=1)."""
    import time
    if os.environ.get("AWIGOS_P5T_HELD") == "1":
        return 0
    t0 = time.time()
    while True:
        with open("/proc/meminfo") as f:
            kb = [int(ln.split()[1]) for ln in f if ln.startswith("MemAvailable")][0]
        if kb >= 1572864:
            return kb
        if time.time() - t0 > 3600:
            raise AssertionError("host MemAvailable %d kB stayed under the floor for an hour" % kb)
        time.sleep(20)


def _seed():
    """the guest's clean tree: p3e's seed (src and two fixtures), then tools/probe, this part's fixture folder and a read-only copy of the p3l fixture."""
    if "seeded" in _FACT:
        return
    d = _driver()
    if _keep() and "HAVE" in g("test -f %s/clean/tools/probe/mkseg.py && test -d %s/clean/tests/fixtures/sh1_p5t_turns && echo HAVE" % (WD, WD))[1]:
        d._SEEDED["done"] = True
        _FACT["seeded"] = True
        return
    d._seed()
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tools/probe", "tests/fixtures/sh1_p5t_turns", "tests/fixtures/c9_p3l_linux"], capture_output=True, timeout=60, check=True).stdout
    rc, out, err = g("mkdir -p %s/clean %s/tmp && tar -xzf - -C %s/clean" % (WD, WD, WD), data=data)
    assert rc == 0, err
    _FACT["seeded"] = True


def _scratch_tree(tag, edits):
    """a copy of the clean tree with source edits applied in the guest (the scratch bodies: source-text edits of the copy only, never the repo). edits: [(file under src/awigos/body, old, new)], each old found exactly once."""
    _seed()
    dst = "%s/clean-%s" % (WD, tag)
    if "HAVE" in g("test -d %s && echo HAVE" % dst)[1]:
        return dst
    rc, out, err = g("rm -rf %s && cp -a %s/clean %s" % (dst, WD, dst))
    assert rc == 0, err
    for rel, old, new in edits:
        script = ("import sys\np = %r\ns = open(p).read()\nold, new = %r, %r\nassert s.count(old) == 1, 'edit target found %%d times' %% s.count(old)\nopen(p, 'w').write(s.replace(old, new))\n"
                  % ("%s/src/awigos/body/%s" % (dst, rel), old, new))
        rc, out, err = g("python3 -", data=script.encode())
        assert rc == 0, out + err
    return dst


def ledger_out(tag, fault="", tree=None):
    """the LEDGER body build (the stick's own: sealed image, core, the program's run mode) into WD/out-<tag>; cached."""
    key = "out-" + tag
    if key in _FACT:
        return _FACT[key]
    _seed()
    src = tree or "%s/clean" % WD
    out = "%s/%s" % (WD, key)
    if not (_keep() and "HAVE" in g("test -f %s/body.img && test -f %s/sealed.img && echo HAVE" % (out, out))[1]):
        rc, o, e = g("cd %s/src/awigos && LEDGER=1 bash body/build.sh body %s '%s' > %s.log 2>&1" % (src, out, fault, out), timeout=3000)
        if rc != 0:
            tail = g("tail -60 %s.log" % out)[1]
            raise AssertionError("guest LEDGER build (%s) failed:\n%s" % (tag, tail))
    _FACT[key] = (out, src)
    return _FACT[key]


def stick_parts(out_src, runmod, tag):
    """the probe tree that carries the program, with /rec/runmod naming the class, and its segment (the stick's own two commands, tools/probe/make-stick.sh steps 3 and 4)."""
    out, src_root = out_src
    pt, seg = "%s/pt-%s.img" % (WD, tag), "%s/seg-%s.img" % (WD, tag)
    if not (_keep() and "HAVE" in g("test -f %s && test -f %s && echo HAVE" % (pt, seg))[1]):
        rc, o, e = g("cd %s && TMPDIR=%s/tmp AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s" % (src_root, WD, runmod, pt), timeout=900)
        assert rc == 0, o + e
        rc, o, e = g("cd %s && TMPDIR=%s/tmp PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s" % (src_root, WD, seg, out, out, pt), timeout=900)
        assert rc == 0, o + e
    return pt, seg


def guest_blob(stage):
    """the c9_p3l guest module of a stage (kbd) built by the kept fixture's own build.sh; the idle stage's script is put beside a COPY of the fixture (the fixture is read only). Returns (guest path, its sha256 read in the guest)."""
    key = "blob-" + stage
    if key in _FACT:
        return _FACT[key]
    d = _driver()
    _seed()
    kernel = d._kernel()
    fx = "%s/clean/tests/fixtures/c9_p3l_linux" % WD
    if stage == "idle":
        fx = "%s/clean/tests/fixtures/c9_p3l_linux_idle" % WD
        rc, o, e = g("rm -rf %s && cp -a %s/clean/tests/fixtures/c9_p3l_linux %s && cp %s/clean/tests/fixtures/sh1_p5t_turns/conf-idle.txt %s/conf-idle.txt" % (fx, WD, fx, WD, fx))
        assert rc == 0, e
    out = "%s/guest-%s.img" % (WD, stage)
    rc, o, e = g("cd %s && bash build.sh %s %s %s" % (fx, kernel, stage, out), timeout=600)
    assert rc == 0, "guest module build failed: " + o + e
    sha = g("sha256sum %s | cut -d' ' -f1" % out)[1].strip()
    assert re.match(r"^[0-9a-f]{64}$", sha), sha
    _FACT[key] = (out, sha)
    return _FACT[key]


KBD_EXTRA = "-device qemu-xhci -device usb-kbd"
END_RE = "BODY-HALT|BOX: FAIL"


def boot(tag, runmod, stage=None, standing=True, fault="", edits=None, wait_s=1200, extra=KBD_EXTRA):
    """ONE nested KVM boot of the LEDGER body with the program's tree, its segment and (stage) the guest module, standing by its digest or not. Returns the boot dict."""
    d = _driver()
    _mem_wait()
    _seed()
    tree = _scratch_tree(tag, edits) if edits else None
    out_src = ledger_out(tag if (fault or edits) else "plain", fault, tree)
    pt, seg = stick_parts(out_src, runmod, tag)
    out = out_src[0]
    mods = ["%s/sealed.img" % out, "%s/core.img" % out, pt, seg]
    if stage:
        blob, sha = guest_blob(stage)
        mods.append("%s standing sha256=%s" % (blob, sha) if standing else blob)
    b = d._boot(out, mods, tag, wait_s=wait_s, end_re=END_RE, extra=extra if stage else "")
    _BOOTS[tag] = b
    if _keep():
        evid = os.environ.get("AWIGOS_P5T_EVID")
        if evid:
            os.makedirs(evid, exist_ok=True)
            with open(os.path.join(evid, "serial-%s.txt" % tag), "w") as f:
                f.write("# boot %s: ended=%s elapsed=%.1f s -m %d runmod %s stage %s standing %s fault %s\n" % (tag, b["ended"], b["elapsed"], MEM_MIB, runmod, stage, standing, fault))
                f.write(b["serial"])
    sys.stderr.write("P5T-BOOT %s: stop=%r turns=%r elapsed=%.1f s\n" % (tag, stop_of(b["serial"]), turns_of(b["serial"]), b["elapsed"]))
    return b


def guest_window(name):
    """the class runs only in its window (AWIGOS_P5T_CLASSES), only when the pinned guest answers, and after the memory floor."""
    def deco(cls):
        inner = cls.__dict__.get("setUpClass")

        @classmethod
        def setUpClass(c):
            if not _selected(name):
                raise unittest.SkipTest("not in this window (AWIGOS_P5T_CLASSES)")
            _driver()._require_guest()
            _mem_wait()
            if inner is not None:
                inner.__func__(c)
        cls.setUpClass = setUpClass
        return cls
    return deco


@guest_window("wait")
class TestTheWaitInTheGuest(unittest.TestCase):
    """A2 (i), (ii): THE ONE ACCEPTANCE: the c9_p3l keyboard guest standing by its digest, class A: the program's read waits, the box's turns run, the guest ends by its own call, the read gives the end of input."""

    def test_i_the_program_waits_the_boxs_turns_run_to_the_guests_end_and_the_read_gives_the_end_of_input(self):
        b = boot("wait", RUNMOD_A, "kbd")
        s = b["serial"]
        blob, sha = guest_blob("kbd")
        self.assertIn("GUEST-DECLARED: standing sha256=%s equal" % sha, s)
        self.assertEqual(wait_verdict(s), [], "the boot's own serial (read by eye: BOX-SET and BOX-END once, BOX-TURNS, the stop, the program's line)")
        today = boot("order", RUNMOD_A, "kbd", standing=False)["serial"]          # the same guest and program without the word: the reference of the pool check (the order window's own boot, shared by its tag)
        self.assertEqual(pool_verdict(s, today), [])


@guest_window("bytes")
class TestTheByteEqualRunInTheGuest(unittest.TestCase):
    """A2 (iii) (B26): class B with the standing guest and with no guest: the program's own lines byte-equal, the box ended in order, the sum rule over the whole run."""

    def test_iii_class_b_prints_the_same_lines_with_the_standing_guest_and_with_none(self):
        with_g = boot("bytes-guest", RUNMOD_B, "kbd")["serial"]
        no_g = boot("bytes-none", RUNMOD_B, None)["serial"]
        self.assertEqual(bytes_verdict(with_g, no_g), [])
        self.assertIn("FLOOR3C-ACTS", no_g)
        self.assertEqual(re.findall(r"^FLOOR3C-ACTS.*$", with_g, re.M), re.findall(r"^FLOOR3C-ACTS.*$", no_g, re.M), "the same boot with no guest prints the same acts line")


@guest_window("idle")
class TestTheIdleInTheGuest(unittest.TestCase):
    """A2 (iv): a guest stage that sleeps 25,000 ms of its own clock: the program is shown waiting on fd 0 through it; the stop is HLT, never the window of 20 s."""

    def test_iv_the_program_waits_through_the_guests_25000_ms(self):
        s = boot("idle", RUNMOD_A, "idle", extra="")["serial"]
        self.assertEqual(idle_verdict(s), [])
        self.assertEqual(once_verdict(s), [])


@guest_window("order")
class TestTodaysOrderInTheGuest(unittest.TestCase):
    """A2 (v): the same guest without the word: box_run to its end at today's place, then the floor; the program's read gives the end of input at once."""

    def test_v_without_the_word_the_box_runs_to_its_end_and_then_the_floor_starts(self):
        s = boot("order", RUNMOD_A, "kbd", standing=False)["serial"]
        self.assertEqual(order_verdict(s), [])
        self.assertEqual(once_verdict(s), [])


@guest_window("plants_a")
class TestThePlantsAInTheGuest(unittest.TestCase):
    """THE PLANTS (1), (2), (3), each with the real Python: a scratch body that enters box_run twice, one that does not put back LSTAR, one that puts back a zeroed FPU and SSE state. Each boot is red by its own check."""

    def test_plant_1_a_second_run_of_the_box_prints_BOX_SET_and_BOX_END_twice(self):
        s = boot("p1-rerun", RUNMOD_B, "kbd", fault="PLANT_P5T_RERUN")["serial"]
        self.assertNotEqual(once_verdict(s), [])

    def test_plant_2_the_guests_lstar_not_put_back_at_a_resume_the_guest_ends_before_its_own_end_or_the_boot_reaches_its_ceiling(self):
        b = boot("p2-lstar", RUNMOD_A, "kbd", fault="PLANT_P5T_SKIP_LSTAR", wait_s=900)
        self.assertNotEqual(wait_verdict(b["serial"]), [])

    def test_plant_3_a_zeroed_fpu_state_the_program_faults_or_its_second_value_differs(self):
        b = boot("p3-fpu", RUNMOD_A, "kbd", fault="PLANT_P5T_ZERO_FPU", wait_s=900)
        self.assertNotEqual(wait_verdict(b["serial"]), [])


@guest_window("plants_b")
class TestThePlantsBInTheGuest(unittest.TestCase):
    """THE PLANTS (5), (6), (7): the window of 20 s counted for a standing guest, lnx_idle's first rule held at the first idle wait, the 8259 left masked."""

    def test_plant_5_the_idle_bound_counted_for_a_standing_guest_stops_the_box_early(self):
        s = boot("p5-window", RUNMOD_A, "idle", edits=[P5_EDIT], extra="")["serial"]
        self.assertNotEqual(idle_verdict(s), [])

    def test_plant_6_the_first_rule_of_lnx_idle_held_at_the_first_idle_wait_stops_the_box_and_the_program_reads_the_end_of_input(self):
        s = boot("p6-first-rule", RUNMOD_A, "idle", edits=[P6_EDIT], extra="")["serial"]
        self.assertNotEqual(idle_verdict(s), [])
        self.assertIn("HLT with interrupts on and nothing that can wake the guest", s)

    def test_plant_7_the_8259_left_masked_the_programs_timed_sleep_never_ends(self):
        b = boot("p7-masked", RUNMOD_A, "kbd", fault="PLANT_P5T_LEAVE_MASKED", edits=[P7_EDIT], wait_s=900)
        self.assertNotEqual(wait_verdict(b["serial"]), [])


def tearDownModule():
    d = _DRV.get("m")
    if d is not None and d._SEEDED["done"]:
        import body_boot_guard as _bbg
        d._ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
               "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % WD, timeout=60)
        d._ssh("for _m in $(grep -F %s /proc/mounts | cut -d' ' -f2); do sudo umount $_m; done; true" % WD, timeout=60)
        if not _keep():
            d._ssh(_bbg.remove_own(WD, privileged=True), timeout=120)


if __name__ == "__main__":
    unittest.main()
