# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body hosting a stock guest, reading the entered state of the processor's local interrupt controller with loads and one
# model-specific-register read, taking one message-signalled interrupt vector with its end-of-interrupt, and serving the
# external-interrupt exit and the idle wake when no legacy interrupt line is wired for the guest's device). NON-GOAL: no
# offensive capability. The body is built and booted in the pinned lab guest's nested emulator only, never on real
# hardware; the self-interrupt that stands in for a device's message is raised by the body itself, in a lab build only.
# Validated by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3m4b acceptance — THE BOX TAKES A MESSAGE ON A MACHINE WITH NO WIRED LINE AND DOES NOT END THE GUEST
(planning/exec/C9-P3m4b-THE-BOX-TAKES-A-MESSAGE-ON-A-MACHINE-WITH-NO-WIRED-LINE-AND-DOES-NOT-END-THE-GUEST.md,
sha256 082dc7df6ebf7f0176fef54f29bdba2cb756fb1e7da0edd8384f80ddf25e1000; archi's countersign :7491, mtr's clear :7492).

  F1  the entered local-APIC state is READ (IA32_APIC_BASE, the spurious-vector register, LINT0) and DERIVED by a pure function (ok-xapic, ok-x2apic, or a refusal with its reason); nothing is written to make it usable.
  F2  one message vector (0x60) and the spurious vector (0xFF), with the local APIC's end-of-interrupt as the unit's one product write, on a vector that arrived.
  F3  when message service is ARMED the external-interrupt exit and the idle are served with no wired line; ARMED is one word of state, 0 in every product boot.

CLASSES
  TestSourceShape      host: the edit is in the three files; every other body file is the base; neither lab flag is in the product build; ARMED is 0 in it; the only local-APIC stores are the
                       end-of-interrupt (and, in the lab build only, the interrupt command); the vectors are in the free range (isr.S and idt.c enumerated); the dispatch branches; the call sites.
  TestPureDerivation   host: the PG-PURE-style span compiled with the host's compiler and driven over crafted values (the lab's 0xfee00900 / 0x1ff / 0x8700 gives ok-xapic; EXTD gives ok-x2apic; each
                       refusal its own), every one of the 128 input bits flipped in turn against an expected table written here, and two plants each making a case read differently.
  TestFiledCells       host: the checkers on the cell serials FILED in the evidence folder (cells/), each shown to red on a mutated copy: the unarmed cell against the pre-edit boot, the self-interrupt
                       cell (line wired), the no-line cell, the plant that restores the old exit rule, the idle cell and its plant, the refusal cell.
  TestThePremiseOfTheNoLineScenario  host: no xHCI or NVM Express function in any filed lab cell has a line byte outside 8 to 15 (the scenario's premise, stop (e)), with the control that the reader sees an 0xff.
  TestGuestCells       guest: the same checkers on fresh boots (the P3m1 and P3j drivers; both locks are the caller's).
  RAISED, NOT SATISFIED: plan A2 (iii) says the no-line cell's guest reaches its marker with both sectors equal. With no wired line the stock guest's USB controller gets no interrupt, so no sector is read and the
  guest stalls in its shutdown until the driver's ceiling (the spike's fact 5). noline_cell_problems pins what IS true (every exit served, the box never ends the guest at one, the guest runs on to its init's last
  line) and noline_sectors_clause_problems pins the measured shape of the clause that is not met; the close raises it.
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line -v
"""
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)
import pin_family  # noqa: E402  (C9-MAINT-44: the family pin's one cut)
import body_boot_guard as bbg  # noqa: E402,F401  (the boots below go through the P3m1 and P3j drivers, which use the shared guard)
import test_c9_p3i_the_body_maps_a_device_window as p3i  # noqa: E402
import test_c9_p3j_the_box_serves_an_idle_wait as p3j  # noqa: E402
import test_c9_p3m1_the_box_presents_the_controller_and_the_disk as p3m1  # noqa: E402

BODY = os.path.join(ROOT, "src", "awigos", "body")
IDT_C, ISR_S, VMX_C, BUILD_SH = (os.path.join(BODY, n) for n in ("idt.c", "isr.S", "vmx.c", "build.sh"))
EVID = os.path.join(ROOT, "planning", "evidence",
                    "C9-P3m4b-THE-BOX-TAKES-A-MESSAGE-ON-A-MACHINE-WITH-NO-WIRED-LINE-AND-DOES-NOT-END-THE-GUEST")
CELLS = os.path.join(EVID, "cells")
BASE_CELLS = os.path.join(EVID, "cells-base")      # the tree before this unit's first edit, booted (the unarmed cell's before side)
# AWIG-RENAME-BULK (SCREEN class, ruled): the guest test that compares a FRESH boot with the pre-edit cell reads the cell re-taken on the renamed tree (scripts/retake_cells.sh writes it); the host tests that compare two FILED cells keep the old pair
BASE_CELLS_RENAMED = os.path.join(EVID + "-renamed", "cells-base")
# the tree the renamed source began from (AWIG-RENAME-BULK re-point); the nothing-else-moves comparison is against it. It was the tree before this
# unit's first edit (HEAD printed before the first edit): "a68e35129a80459d8cb450ca58c84807f80aa48a"
BASE_COMMIT = rebase_pin.REBASE_COMMIT
# AWIG-RENAME-BULK: the pre-unit commit, read as a HISTORICAL sample (through the era reader) by the checks of what the unit added to a struct
HIST_COMMIT = "a68e35129a80459d8cb450ca58c84807f80aa48a"
THREE_FILES = ("src/awigos/body/idt.c", "src/awigos/body/isr.S", "src/awigos/body/vmx.c")
N_SELF = 8                       # the lab build's N: message vectors the body sends itself (P3M4B_SELF_N in vmx.c)
LAB_BASE, LAB_SVR, LAB_LINT0 = 0xfee00900, 0x1ff, 0x8700      # the lab's entered state (Q1 of the C9-P3m4a spike), read again on this tree by the scenario build


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)


def _no_comments(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def preprocess(rel, defs=()):
    """the body source after the preprocessor with the body's own include path (comments gone, the flags applied): what the compiler sees."""
    r = subprocess.run(["gcc", "-E", "-P", "-m64", "-ffreestanding", "-std=gnu11", "-I", BODY] + ["-D" + d for d in defs] + [os.path.join(ROOT, rel)],
                       capture_output=True, timeout=120)
    if r.returncode != 0:
        raise AssertionError("gcc -E %s %s failed: %s" % (rel, defs, r.stderr.decode(errors="replace")[-400:]))
    return r.stdout.decode()


def pp_text(rel, defs=()):
    return preprocess(rel, tuple(defs))


# ============================================================================================
# THE LOCAL APIC STORES (the unit's write set, read off the preprocessed idt.c)
# ============================================================================================
_STORE_RE = re.compile(r"\*\s*\(\s*volatile\s+uint32_t\s*\*\s*\)\s*\(\s*g_p3m4b_va\s*\+\s*(0x[0-9a-fA-F]+)u\s*\)\s*=(?!=)")
_LOAD_RE = re.compile(r"\*\s*\(\s*volatile\s+uint32_t\s*\*\s*\)\s*\(\s*g_p3m4b_va\s*\+\s*(0x[0-9a-fA-F]+)u\s*\)(?!\s*=(?!=))")
_WRMSR_RE = re.compile(r"\bp3m4b_wrmsr\s*\(\s*(0x[0-9a-fA-F]+)u")


def lapic_access(pp):
    """(store offsets, loads offsets, wrmsr registers) in the preprocessed idt.c: the whole write set of the unit."""
    stores = sorted(int(x, 16) for x in _STORE_RE.findall(pp))
    loads = sorted(set(int(x, 16) for x in _LOAD_RE.findall(pp)))          # a load is a dereference that does not stand on the left of an assignment
    msrs = sorted(int(x, 16) for x in _WRMSR_RE.findall(pp))
    return stores, loads, msrs


def lapic_problems(stores, loads, msrs, scenario):
    """what is wrong with an access set (a list of problems; empty when it is exactly the unit's): the stores are the end-of-interrupt (0xB0) and, in the lab build only, the
    interrupt command (0x300); the loads are the spurious-vector register (0xF0) and LINT0 (0x350); the model-specific writes are the x2APIC end-of-interrupt (0x80B) and, in the lab
    build only, the x2APIC interrupt command (0x830). A store to the spurious vector, the task priority, LINT0 or any other register is a STOP."""
    bad = []
    want_stores = [0xB0, 0x300] if scenario else [0xB0]
    want_msrs = [0x80B, 0x830] if scenario else [0x80B]
    if stores != want_stores:
        bad.append("stores %s != %s" % ([hex(x) for x in stores], [hex(x) for x in want_stores]))
    if loads != [0xF0, 0x350]:
        bad.append("loads %s != ['0xf0', '0x350']" % [hex(x) for x in loads])
    if msrs != want_msrs:
        bad.append("model-specific writes %s != %s" % ([hex(x) for x in msrs], [hex(x) for x in want_msrs]))
    return bad


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idt, cls.isr, cls.vmx = _read(IDT_C), _read(ISR_S), _read(VMX_C)
        cls.pp_idt = pp_text("src/awigos/body/idt.c")
        cls.pp_idt_lab = pp_text("src/awigos/body/idt.c", ("SCENARIO_P3M4B_SELF_IRQ",))
        cls.pp_vmx = pp_text("src/awigos/body/vmx.c")
        cls.pp_vmx_lab = pp_text("src/awigos/body/vmx.c", ("SCENARIO_P3M4B_SELF_IRQ", "SCENARIO_P3M4B_NO_LINE"))


    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_the_three_files_are_pure_additions_on_marked_lines_or_in_marked_regions(self):
        """beside the C9-P3m4b regions and the lines that carry the mark, each of the three files is the base byte for byte (isr.S included): the unit removes no line and moves no line."""
        for rel, text in (("src/awigos/body/idt.c", self.idt), ("src/awigos/body/vmx.c", self.vmx), ("src/awigos/body/isr.S", self.isr)):
            def beside(t):      # AWIG-RENAME-BULK RE-POINT (born clean): the family's regions and marked lines are cut on both sides, the same marks; since the rebase commit nothing else moved
                # (the two lines C9-P3m4c replaced were once dropped here by `replaced=gone`; neither side carries them at the rebase commit, so nothing is dropped)
                return pin_family.beside(t, "C9-P3m4b")      # C9-MAINT-44: the cut lives once, in tests/pin_family.py (this unit and every later unit of the family)
            self.assertEqual(beside(text), beside(_git_show(rel)), rel)
            planted = text.replace("\n", "\n/* a line with no mark */\n", 1)
            self.assertNotEqual(beside(planted), beside(_git_show(rel)), rel + ": the cut can fail")

    def test_neither_lab_flag_nor_plant_is_in_the_product_build(self):
        build = _read(BUILD_SH)
        for name in ("SCENARIO_P3M4B", "PLANT_P3M4B", "P3M4B"):
            self.assertNotIn(name, build, name)
        # the unflagged compile carries none of the lab build's text; the flagged compile does (the grep can fail)
        lab_only = ("P3M4B-LAPICW", "p3m4b_self_ipi", "P3M4B-FINAL", "P3M4B-SERVED", 'serial_puts("P3M4B-LAPIC: ");')   # the success line is lab-only; the one refusal line is the product's
        for word in lab_only:
            self.assertNotIn(word, self.pp_idt + self.pp_vmx, "the product build carries %r" % word)
            self.assertIn(word, self.pp_idt_lab + self.pp_vmx_lab, "the lab build does not carry %r: the grep cannot fail" % word)
        self.assertNotIn("line = 0xFFu;", self.pp_vmx)
        self.assertIn("line = 0xFFu;", self.pp_vmx_lab)

    def test_armed_is_one_word_and_zero_in_every_product_boot(self):
        self.assertEqual(len(re.findall(r"^static uint32_t g_p3m4b_armed;", self.vmx, flags=re.M)), 1, "ARMED is one word of state, defined once, without an initialiser")
        assign = lambda pp: re.findall(r"\bg_p3m4b_armed\s*=(?!=)", pp)
        # C9-P3m4d RE-POINT (the plan's header and this unit's own comment: ARMED is "set by a device switch-over (C9-P3m4d)"): the product build sets ARMED in exactly ONE place, the switch-over's own line in p3m4d_open,
        # reached only after that function's first line has returned when the service is not armed (the word, or the lab flag on the lab's chipset); the lab build of THIS unit adds its one scenario assignment. The property
        # `zero in every product boot that is not switched over` is kept: no other assignment exists and the one is behind `if (!g_p3m4d_on) { return; }` and `if (g_p3m4d_nsw)`.
        self.assertEqual(len(assign(self.pp_vmx)), 1, "the product build sets ARMED in one place only: the switch-over")
        self.assertEqual(len(assign(self.pp_vmx_lab)), 2, "the lab build adds this unit's one scenario assignment")
        self.assertIn("if (v) { g_p3m4b_armed = 1; }", self.vmx)
        self.assertEqual(len(re.findall(r"if \(g_p3m4d_nsw\) \{ g_p3m4b_armed = 1; \}", self.vmx)), 1)
        fn = self.vmx[self.vmx.index("static void p3m4d_open(struct lnx *L) {"):]
        fn = fn[:fn.index("\n}\n")]
        self.assertTrue(fn.startswith("static void p3m4d_open(struct lnx *L) {\n    if (!g_p3m4d_on) { return; }"))
        self.assertIn("if (g_p3m4d_nsw) { g_p3m4b_armed = 1; }", fn)

    def test_the_product_build_has_no_interrupt_command_write_and_only_the_end_of_interrupt(self):
        stores, loads, msrs = lapic_access(self.pp_idt)
        self.assertEqual(lapic_problems(stores, loads, msrs, scenario=False), [])
        self.assertNotIn(0x300, stores)
        self.assertNotIn(0x830, msrs)
        stores, loads, msrs = lapic_access(self.pp_idt_lab)
        self.assertEqual(lapic_problems(stores, loads, msrs, scenario=True), [])

    def test_a_write_to_the_spurious_vector_task_priority_or_lint0_reds_the_write_check(self):
        for off in (0xF0, 0x80, 0x350, 0x320, 0x0D0):
            planted = self.pp_idt.replace("*(volatile uint32_t *)(g_p3m4b_va + 0xB0u) = 0u;",
                                          "*(volatile uint32_t *)(g_p3m4b_va + 0xB0u) = 0u; *(volatile uint32_t *)(g_p3m4b_va + 0x%Xu) = 1u;" % off, 1)
            self.assertNotEqual(planted, self.pp_idt)
            self.assertNotEqual(lapic_problems(*lapic_access(planted), scenario=False), [], hex(off))
        for msr in (0x1B, 0x80F, 0x835):
            planted = self.pp_idt.replace("p3m4b_wrmsr(0x80Bu, 0ull);", "p3m4b_wrmsr(0x80Bu, 0ull); p3m4b_wrmsr(0x%Xu, 1ull);" % msr, 1)
            self.assertNotEqual(planted, self.pp_idt)
            self.assertNotEqual(lapic_problems(*lapic_access(planted), scenario=False), [], hex(msr))
        # a load that is not on the list (a read of a register the plan does not name) reds it too
        planted = self.pp_idt.replace("lint0 = *(volatile uint32_t *)(g_p3m4b_va + 0x350u);", "lint0 = *(volatile uint32_t *)(g_p3m4b_va + 0x350u); svr += *(volatile uint32_t *)(g_p3m4b_va + 0x30u);", 1)
        self.assertNotEqual(planted, self.pp_idt)
        self.assertNotEqual(lapic_problems(*lapic_access(planted), scenario=False), [])

    def test_the_two_vectors_are_in_the_free_range_by_the_census_of_isr_s_and_idt_c(self):
        """THE FREE-RANGE PROOF: every vector a stub or a gate names, enumerated; 0x60 and 0xFF are named by exactly their own stub and gate and by nothing else."""
        stubs = {}
        for m in re.finditer(r"^\s*ISR_(?:NOERR|ERR)\s+(\d+)\s*$", self.isr, flags=re.M):
            stubs.setdefault(int(m.group(1)), []).append("isr%s" % m.group(1))
        for m in re.finditer(r"^\s*IRQ\s+(\d+),\s*(0x[0-9a-fA-F]+|\d+)", self.isr, flags=re.M):
            stubs.setdefault(int(m.group(2), 0), []).append("irq%s" % m.group(1))
        self.assertEqual(sorted(stubs), list(range(48)) + [0x60, 0xFF], "the stubs name vectors 0..47, 0x60 and 0xFF and nothing else")
        self.assertTrue(all(len(v) == 1 for v in stubs.values()), "a vector is named by one stub")
        self.assertEqual(stubs[0x60], ["irq16"])
        self.assertEqual(stubs[0xFF], ["irq17"])
        table = re.search(r"isr_stub_table:\n(.*?)\n\n", self.isr, flags=re.S).group(1)
        names = re.findall(r"\b(?:isr|irq)\d+\b", table)
        self.assertEqual(len(names), 48, "the stub table stays 48 entries")
        self.assertNotIn("irq16", names)
        self.assertNotIn("irq17", names)
        gates = re.findall(r"idt_set\(\(int\)(P3M4B_VEC_\w+),", self.idt)
        self.assertEqual(gates, ["P3M4B_VEC_MSG", "P3M4B_VEC_SPUR"])
        self.assertEqual(len(re.findall(r"^\s*idt_set\(i, ", self.idt, flags=re.M)), 2, "the loops that absent-fill 256 gates and install the 48 stubs")
        consts = dict(re.findall(r"#define (P3M4B_VEC_\w+)\s+(0x[0-9A-Fa-f]+)u", self.idt))
        self.assertEqual({k: int(v, 16) for k, v in consts.items()}, {"P3M4B_VEC_MSG": 0x60, "P3M4B_VEC_SPUR": 0xFF})
        direct = [int(x) for x in re.findall(r"idt_set\((\d+),", _no_comments(self.idt))]
        self.assertEqual(direct, [32], "the one other constant gate in the file is the timer plant's (PLANT_BAD_GATE), vector 32")
        self.assertNotIn(0x60, direct + list(range(48)))
        self.assertNotIn(0xFF, direct + list(range(48)))

    def test_the_dispatch_counts_the_message_and_writes_the_end_of_interrupt_the_spurious_one_gets_none(self):
        i = self.idt.index("} else if (f->int_no == P3M4B_VEC_MSG) {")
        j = self.idt.index("} else if (f->int_no >= 32 && f->int_no < 48) {")
        branch = self.idt[i:j]
        self.assertLess(self.idt.index("g_hostirq_line != 0 && f->int_no == 32u + g_hostirq_line"), i, "the unit's branches stand after the controller's line and before the generic IRQ branch")
        msg, spur = branch.split("} else if (f->int_no == P3M4B_VEC_SPUR) {")
        self.assertEqual(len(re.findall(r"g_p3m4b_count\+\+;", msg)), 1)
        self.assertEqual(len(re.findall(r"p3m4b_eoi\(\);", msg)), 1)
        self.assertEqual(len(re.findall(r"g_p3m4b_spur\+\+;", spur)), 1)
        self.assertNotIn("p3m4b_eoi", spur)
        planted = self.idt.replace("        g_p3m4b_spur++;                           /* C9-P3m4b */\n", "        g_p3m4b_spur++;\n        p3m4b_eoi();\n", 1)
        self.assertNotEqual(planted, self.idt)
        self.assertIn("p3m4b_eoi", planted.split("} else if (f->int_no == P3M4B_VEC_SPUR) {")[1].split("} else if (f->int_no >= 32")[0], "the plant gives the spurious vector an end-of-interrupt: the check above reds it")

    def test_the_call_sites_in_vmx_c(self):
        v = re.sub(r"/\* sh1_p5k BEGIN P5K_MEASURE.*?/\* sh1_p5k END \*/\n\n", "", self.vmx, flags=re.S)      # AWIG-SH1 P5KM: the lab-only measure's marked regions (inside the define P5K_MEASURE, a wrapper behind a macro of each call's name) are cut; the REST is compared, every call site stays pinned
        self.assertEqual(v.count("p3m4b_bringup();"), 1, "one call, in box_run")
        self.assertIn("if (lnx && (pre.seen || pre2.seen)) { p3m4b_bringup(); }", v)
        self.assertLess(v.index("p3m4b_bringup(); }"), v.index("uint32_t pool0 = pmm_free_count();"), "the entered state is read before the pool is counted")
        self.assertGreater(v.index("p3m4b_bringup(); }"), v.index("pcx_reach(&pre, PCX_CLS_XHCI)"), "and after the controller's own reach (the window's table frames are taken first)")
        self.assertEqual(len(re.findall(r"case R_EXT_INTR:.*?if \(L->dv\.wired\) \{ return dvx_extint\(L\); \}\n#ifndef PLANT_P3M4B_NO_LINE_REFUSES[^\n]*\n\s+if \(g_p3m4b_armed\) \{ return p3m4b_extint\(L\); \}[^\n]*\n#endif[^\n]*\n\s+row_add\(reason, vx_vmread\(F_EXIT_QUAL\), 2u, 0, 0, V_REFUSED\);", v, flags=re.S)), 1)
        self.assertEqual(len(re.findall(r"if \(P3M4B_IDLE_MAY_WAKE\) \{ goto p3m4b_may_wake; \}", v)), 1)
        self.assertEqual(len(re.findall(r"^\s+p3m4b_may_wake: ;", v, flags=re.M)), 1)
        self.assertIn("if ((ch0_next(L, now) == 0 || (L->pic[0].imr & 1u)) && !L->dv.wired) {", v, "the idle rule itself is byte the old one")
        self.assertIn("P3M4B_TICK_SENDS();", v)
        self.assertEqual(len(re.findall(r"p3m4b_poll\(L\);", v)), 1)
        self.assertEqual(len(re.findall(r"p3m4b_final\(L\);", v)), 1)
        # the served exit refuses one it did not arm for: the refusal is the old row and the old text
        fn = v[v.index("static int p3m4b_extint(struct lnx *L) {"):]
        fn = fn[:fn.index("\n}\n")]
        self.assertIn('row_add(R_EXT_INTR, vx_vmread(F_EXIT_QUAL), 2u, 0, 0, V_REFUSED);', fn)
        self.assertIn('L->stopmsg = "an exit the box does not serve";', fn)
        self.assertLess(fn.index("hostirq_poll();"), fn.index("g_p3m4b_served++;"))

    def test_the_plants_and_the_scenarios_exist_beside_their_controls(self):
        for flag in ("SCENARIO_P3M4B_NO_LINE", "SCENARIO_P3M4B_SELF_IRQ", "SCENARIO_P3M4B_SELF_IRQ_IDLE", "PLANT_P3M4B_NO_LINE_REFUSES", "PLANT_P3M4B_IDLE_NOT_WIDENED"):
            self.assertIn(flag, self.vmx, flag)
        self.assertIn("PLANT_P3M4B_LINT0_NOT_CHECKED", self.idt)

    def test_the_vmx_and_idt_device_map_verdicts_hold(self):
        self.assertEqual(p3i.vmx_device_map_verdict(self.vmx), (True, "ok"))
        self.assertEqual(p3i.idt_device_map_verdict(self.idt), (True, "ok"))
        self.assertEqual(len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(self.idt))), 1)

    def test_the_state_stays_one_frame_with_a_margin(self):
        """this unit adds no member to struct lnx: its state is file-scope words (ARMED and the served count)."""
        base = era_base.base_text(HIST_COMMIT, "src/awigos/body/vmx.c")      # AWIG-RENAME-R1: SkipTest NO-GIT only when the base commit is absent; a path absent at a present commit fails
        body = lambda t: t[t.index("struct lnx {"):t.index("\n};\n", t.index("struct lnx {"))]
        self.assertEqual(body(self.vmx), body(base))


# ============================================================================================
# HOST: THE PURE DERIVATION, COMPILED WITH THE HOST'S COMPILER AND DRIVEN OVER CRAFTED VALUES
# ============================================================================================
def pure_span(text=None):
    src = text if text is not None else _read(IDT_C)
    i = src.index("/* P3M4B-PURE:BEGIN")
    j = src.index("/* P3M4B-PURE:END */") + len("/* P3M4B-PURE:END */")
    return src[i:j]


_DRIVER = r'''
#include <stdint.h>
#include <stdio.h>
%(SPAN)s
int main(void) {
    /* the cases: base, svr, lint0 */
    static const struct { uint64_t b; uint32_t s, l; } c[] = {
        {0xfee00900ull, 0x1ff, 0x8700},                /* 0  the lab's entered state */
        {0xfee00d00ull, 0x1ff, 0x8700},                /* 1  x2APIC mode (bit 10) */
        {0xfee00100ull, 0x1ff, 0x8700},                /* 2  globally disabled (bit 11 clear) */
        {0xfee00100ull, 0x000, 0x10000},               /* 3  globally disabled and nothing else right: still the first refusal */
        {0xfee00900ull, 0x0ff, 0x8700},                /* 4  software-disabled (SVR bit 8 clear) */
        {0xfee00900ull, 0x0ff, 0x10000},               /* 5  software-disabled and LINT0 masked: software-disabled first */
        {0xfee00900ull, 0x1ff, 0x18700},               /* 6  LINT0 masked */
        {0xfee00900ull, 0x1ff, 0x8400},                /* 7  LINT0 carries NMI, not ExtINT */
        {0xfee00900ull, 0x1ff, 0x8000},                /* 8  LINT0 fixed delivery */
        {0xfee00900ull, 0x1ff, 0x0000},                /* 9  LINT0 all zero */
        {0xfee00900ull, 0x1ff, 0x0700},                /* 10 LINT0 ExtINT, level bit and remote-IRR clear: still ExtINT */
        {0xfee00d00ull, 0x1ff, 0x18700},               /* 11 x2APIC with LINT0 masked */
        {0xfee00900ull, 0x100, 0x8700},                /* 12 SVR bit 8 set with a zero spurious vector */
    };
    for (unsigned k = 0; k < sizeof c / sizeof c[0]; k++) printf("CASE %%u %%u\n", k, p3m4b_derive(c[k].b, c[k].s, c[k].l));
    /* every bit of every input flipped in turn from the lab state */
    for (int bit = 0; bit < 64; bit++) printf("FLIPB %%d %%u\n", bit, p3m4b_derive(0xfee00900ull ^ (1ull << bit), 0x1ff, 0x8700));
    for (int bit = 0; bit < 32; bit++) printf("FLIPS %%d %%u\n", bit, p3m4b_derive(0xfee00900ull, 0x1ff ^ (1u << bit), 0x8700));
    for (int bit = 0; bit < 32; bit++) printf("FLIPL %%d %%u\n", bit, p3m4b_derive(0xfee00900ull, 0x1ff, 0x8700 ^ (1u << bit)));
    for (unsigned v = 0; v <= 6; v++) printf("WORD %%u %%s\n", v, p3m4b_word(v));
    return 0;
}
'''


def run_pure(span=None, flags=()):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    d = tempfile.mkdtemp(prefix="p3m4b-pure-")
    try:
        src = os.path.join(d, "t.c")
        with open(src, "w") as f:
            f.write(_DRIVER % {"SPAN": span if span is not None else pure_span()})
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-Wextra", "-Werror", "-std=gnu11"] + list(flags) + [src, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            return "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        return subprocess.run([exe], capture_output=True, timeout=60).stdout.decode()
    finally:
        shutil.rmtree(d, ignore_errors=True)


OK_XAPIC, OK_X2APIC, GLOBAL_OFF, SOFT_OFF, LINT0 = 1, 2, 3, 4, 5


def expected_flip_table():
    """written here, from the rule in the plan and not from the code: the verdict after each single bit of the lab state is flipped."""
    exp = {}
    for b in range(64):
        exp[("B", b)] = OK_XAPIC
    exp[("B", 10)] = OK_X2APIC          # EXTD set
    exp[("B", 11)] = GLOBAL_OFF         # APIC globally disabled
    for b in range(32):
        exp[("S", b)] = OK_XAPIC
        exp[("L", b)] = OK_XAPIC
    exp[("S", 8)] = SOFT_OFF            # software enable cleared
    exp[("L", 16)] = LINT0              # LINT0 masked
    for b in (8, 9, 10):
        exp[("L", b)] = LINT0           # delivery mode no longer 7 (ExtINT)
    return exp


def parse_pure(out):
    cases, flips, words = {}, {}, {}
    for ln in out.splitlines():
        f = ln.split(None, 2)
        if f[0] == "CASE":
            cases[int(f[1])] = int(f[2])
        elif f[0].startswith("FLIP"):
            flips[(f[0][4], int(f[1]))] = int(f[2])
        elif f[0] == "WORD":
            words[int(f[1])] = f[2]
    return cases, flips, words


EXPECT_CASES = {0: OK_XAPIC, 1: OK_X2APIC, 2: GLOBAL_OFF, 3: GLOBAL_OFF, 4: SOFT_OFF, 5: SOFT_OFF, 6: LINT0, 7: LINT0, 8: LINT0, 9: LINT0, 10: OK_XAPIC, 11: LINT0, 12: OK_XAPIC}


class TestPureDerivation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = run_pure()
        if out is None:
            raise unittest.SkipTest("SKIP NO-COMPILER: no gcc or cc on this host")
        if out.startswith("COMPILE-FAIL"):
            raise AssertionError(out)
        cls.cases, cls.flips, cls.words = parse_pure(out)

    def test_the_crafted_cases_read_as_the_rule_says(self):
        self.assertEqual(self.cases, EXPECT_CASES)

    def test_the_labs_state_gives_ok_xapic_and_extd_gives_ok_x2apic(self):
        self.assertEqual(self.cases[0], OK_XAPIC)
        self.assertEqual(self.cases[1], OK_X2APIC)

    def test_each_refusal_has_its_own_verdict_and_its_own_words(self):
        refusals = {GLOBAL_OFF, SOFT_OFF, LINT0}
        self.assertEqual({self.cases[k] for k in (2, 4, 6)}, refusals)
        self.assertEqual(len({self.words[v] for v in range(1, 6)}), 5, "five verdicts, five distinct words")
        self.assertEqual(self.words[OK_XAPIC], "ok-xapic")
        self.assertEqual(self.words[OK_X2APIC], "ok-x2apic")
        for v in refusals:
            self.assertRegex(self.words[v], r"disabled|LINT0")

    def test_every_input_bit_flipped_in_turn_changes_the_verdict_where_the_rule_says_it_must_and_nowhere_else(self):
        exp = expected_flip_table()
        self.assertEqual(self.flips, exp)
        changed = sorted(k for k, v in exp.items() if v != OK_XAPIC)
        self.assertEqual(changed, [("B", 10), ("B", 11), ("L", 8), ("L", 9), ("L", 10), ("L", 16), ("S", 8)], "seven bits matter, 121 do not")

    def test_plant_lint0_not_checked_makes_the_lint0_cases_read_differently(self):
        out = run_pure(flags=("-DPLANT_P3M4B_LINT0_NOT_CHECKED",))
        self.assertFalse(out.startswith("COMPILE-FAIL"), out)
        cases, flips, _ = parse_pure(out)
        diff = sorted(k for k in EXPECT_CASES if cases[k] != EXPECT_CASES[k])
        self.assertEqual(diff, [6, 7, 8, 9, 11], "exactly the LINT0 cases change")
        self.assertNotEqual(flips, expected_flip_table())
        self.assertEqual(sorted(k for k, v in expected_flip_table().items() if flips[k] != v), [("L", 8), ("L", 9), ("L", 10), ("L", 16)])

    def test_plant_the_software_enable_read_from_the_wrong_bit_makes_a_case_read_differently(self):
        span = pure_span()
        planted = span.replace("if (!((svr >> 8) & 1u))", "if (!((svr >> 9) & 1u))", 1)
        self.assertNotEqual(planted, span)
        cases, flips, _ = parse_pure(run_pure(span=planted))
        self.assertNotEqual(cases, EXPECT_CASES)
        self.assertNotEqual(flips, expected_flip_table())

    def test_plant_the_global_enable_read_from_the_wrong_bit_makes_a_case_read_differently(self):
        span = pure_span()
        planted = span.replace("if (!((apic_base >> 11) & 1u))", "if (!((apic_base >> 12) & 1u))", 1)
        self.assertNotEqual(planted, span)
        cases, flips, _ = parse_pure(run_pure(span=planted))
        self.assertNotEqual(cases, EXPECT_CASES)

    def test_the_span_names_no_body_symbol(self):
        span = _no_comments(pure_span())
        for banned in ("serial_", "vmm_", "rdmsr", "wrmsr", "volatile", "g_p3m4b", "__asm__"):
            self.assertNotIn(banned, span, banned)


# ============================================================================================
# THE CELLS: the checkers (each is run on a FILED serial and on a FRESH boot, and each is shown to red on a mutated copy)
# ============================================================================================
LAPIC_RE = re.compile(r"^P3M4B-LAPIC: (ok-xapic|ok-x2apic) IA32_APIC_BASE=0x([0-9a-f]{16}) SVR=0x([0-9a-f]{8}) LINT0=0x([0-9a-f]{8})$", re.M)
REFUSED_RE = re.compile(r"^P3M4B-LAPIC: refused: (.+) \(IA32_APIC_BASE=0x([0-9a-f]{16}) SVR=0x([0-9a-f]{8}) LINT0=0x([0-9a-f]{8})\); nothing is written$", re.M)
WRITE_RE = re.compile(r"^P3M4B-LAPICW off=0x([0-9a-f]{16}) size=(\d) val=0x([0-9a-f]{16}) \((.+)\)$", re.M)
SERVED_RE = re.compile(r"^P3M4B-SERVED: n=(\d+) \(an external-interrupt exit served with no wired line\)$", re.M)
FINAL_RE = re.compile(r"^P3M4B-FINAL: self-sent=(\d+) host-vectors=(\d+) spurious=(\d+) eoi-writes=(\d+) served-exits=(\d+) wired=(\d) armed=(\d) host-ticks-advanced=(\d+)$", re.M)
ROW_RE = re.compile(r"^BOX-ROW: seq=0x([0-9a-f]+) reason=0x([0-9a-f]+) addr=0x([0-9a-f]+) dir=(\w+) size=(\d+) value=0x([0-9a-f]+) verdict=(\w+)", re.M)
HEADER_RE = re.compile(r"^# boot (\S+): ended=(\w[\w-]*) elapsed=([0-9.]+) s", re.M)
END_RE = re.compile(r"^BOX-END: exits=(\d+) served=(\d+) refused=(\d+)", re.M)
STOP_REFUSED = "an exit the box does not serve"
STOP_NO_WAKE = "HLT with interrupts on and nothing that can wake the guest"
STOP_WINDOW = "BOX: guest stopped (no guest exit for 20 s)"
STOP_OWN_HALT = "BOX: guest stopped (HLT)"
VOLATILE_KINDS = ("BOX-TSC", "BOX-STAMP", "BOX-ROW", "BOX-CLASS", "BOX-GAP", "BOX-IRQ", "BOX-IRQ-DEV", "BOX-IRQ-DEV-WIRE", "BOX-VT", "BOX-SPAN", "BOX-END")


def with_header(tag, b):
    """a fresh boot's dict in the kept form (the header line first, as the filed serials carry it)."""
    return "# boot %s: ended=%s elapsed=%.1f s\n%s" % (tag, b["ended"], b["elapsed"], b["serial"])


def body_lines(serial):
    """the boot's own lines: the harness header lines (they begin `# `) name the build flags and are not the boot."""
    return [ln for ln in serial.splitlines() if not ln.startswith("# ")]


def ended_of(serial):
    m = HEADER_RE.search(serial)
    return (m.group(2), float(m.group(3))) if m else (None, None)


def writes_of(serial):
    return [(int(a, 16), int(sz), int(v, 16), why) for a, sz, v, why in WRITE_RE.findall(serial)]


def final_of(serial):
    m = FINAL_RE.findall(serial)
    return tuple(int(x) for x in m[0]) if len(m) == 1 else None


def refused_rows(serial):
    """BOX-ROW rows of the external-interrupt exit (reason 1) whose verdict is REFUSED."""
    return [r for r in ROW_RE.findall(serial) if int(r[1], 16) == 1 and r[6] == "REFUSED"]


def entered_state_problems(serial):
    m = LAPIC_RE.findall(serial)
    if len(m) != 1:
        return ["%d P3M4B-LAPIC success lines, expected exactly one" % len(m)]
    word, base, svr, lint0 = m[0]
    if (word, int(base, 16), int(svr, 16), int(lint0, 16)) != ("ok-xapic", LAB_BASE, LAB_SVR, LAB_LINT0):
        return ["the entered state is %s %s %s %s, expected ok-xapic %#x %#x %#x" % (word, base, svr, lint0, LAB_BASE, LAB_SVR, LAB_LINT0)]
    return []


def writes_problems(serial, n=N_SELF):
    """A3: every write the body made to the local APIC is one line; only the end-of-interrupt and, in the lab build, the interrupt command; n of each, the command first and each taken before the next is sent."""
    w = writes_of(serial)
    bad = []
    outside = sorted({hex(o) for o, _s, _v, _w in w} - {"0xb0", "0x300"})
    if outside:
        bad.append("a write outside the unit's two registers: %s" % outside)
    seq = [o for o, _s, _v, _w in w]
    if seq != [0x300, 0xB0] * n:
        bad.append("the writes are %s, expected %d x (interrupt command, end-of-interrupt)" % ([hex(o) for o in seq], n))
    for o, s, v, _why in w:
        if (o == 0x300 and (s, v) != (4, 0x40060)) or (o == 0xB0 and (s, v) != (4, 0)):
            bad.append("write %#x has size %d value %#x" % (o, s, v))
    return bad


def wired_cell_problems(serial, n=N_SELF):
    """CELL (ii), the self-interrupt cell with the line wired: the body takes N self-interrupts during the guest's run, the count equals N, the end-of-interrupt writes equal N, the 8259 timer
    advances (the guest's virtual line 0 and the host's own), the old-wire stage passes."""
    bad = []
    if ended_of(serial)[0] != "marker":
        bad.append("the boot ended by %r, expected the box's own stop" % (ended_of(serial)[0],))
    bad += entered_state_problems(serial) + writes_problems(serial, n)
    f = final_of(serial)
    if f is None:
        return bad + ["no single P3M4B-FINAL line"]
    sent, vec, spur, eoi, served, wired, armed, ticks = f
    if (sent, vec, spur, eoi, armed) != (n, n, 0, n, 1):
        bad.append("self-sent/host-vectors/spurious/eoi-writes/armed = %s, expected %s" % ((sent, vec, spur, eoi, armed), (n, n, 0, n, 1)))
    if wired != 1 or served != 0:
        bad.append("wired=%d served-exits=%d: with the line wired the exit is the wired path's, not this unit's" % (wired, served))
    if ticks < 3:
        bad.append("the host's own 8259 timer advanced %d ticks, expected 3 or more" % ticks)
    m = re.search(r"^BOX-IRQ: vector-base=0x[0-9a-f]+ raised-line0=(\d+) delivered=(\d+)", serial, flags=re.M)
    if not m or int(m.group(1)) == 0 or int(m.group(2)) == 0:
        bad.append("the guest's virtual timer line did not advance")
    w = re.search(r"^BOX-IRQ-DEV-WIRE: ext-int-exits=(\d+) without-receipt=(\d+)", serial, flags=re.M)
    if not w or int(w.group(2)) < n:
        bad.append("the wired path's own count of exits without a line receipt is %s, expected at least %d (the independent corroboration of the sends)" % (w.group(2) if w else None, n))
    if SERVED_RE.findall(serial):
        bad.append("a served-with-no-line line in a cell whose line is wired")
    if refused_rows(serial) or STOP_REFUSED in serial:
        bad.append("a refusal of the external-interrupt exit")
    for cid, ok, why in p3m1.both_conditions(serial):
        if not ok:
            bad.append("%s NOT MET: %s" % (cid, why))
    return bad


def noline_cell_problems(serial, n=N_SELF):
    """CELL (iii), the no-line cell, AS MEASURED (the line byte read as 0xff, N self-interrupts during the guest's run, message service armed): the box serves all N external-interrupt exits and does
    NOT end the guest at any of them (the exit that ended it before this unit is the refusal the plant restores): the guest runs on past the last served exit to its init's last line. The N served
    exits are read from the per-exit lines and from the N interrupt-command and end-of-interrupt writes. THE PLAN'S CLAUSE 'the guest reaches its marker, both sectors equal' IS NOT MET and is
    raised: with no wired line the stock guest's USB controller gets no interrupt at all, so no sector is read and the guest stalls in its shutdown until the driver's ceiling (the spike's fact 5 of
    C9-P3m4a: a guest the box never interrupts stalls in shutdown). The test pins that measured shape so a later unit that gives the guest a message path has to move it by name."""
    bad = []
    bad += entered_state_problems(serial)
    if not re.search(r"^BOX-IRQ-WIRE: not wired: the controller's interrupt-line byte is not a slave line \(8 to 15\)", serial, flags=re.M):
        bad.append("the box did not report the controller as not wired for want of a slave line")
    bad += writes_problems(serial, n)
    served = [int(x) for x in SERVED_RE.findall(serial)]
    if served != list(range(1, n + 1)):
        bad.append("served-exit lines %s, expected 1..%d" % (served, n))
    if refused_rows(serial) or STOP_REFUSED in serial or "BOX: guest stopped" in serial:
        bad.append("the box ended the guest (or refused an exit) during the run")
    lines = serial.splitlines()
    last_served = max((i for i, ln in enumerate(lines) if SERVED_RE.match(ln)), default=-1)
    h3_end = [i for i, ln in enumerate(lines) if ln.startswith("GCON: H3-END")]
    if not h3_end or h3_end[-1] < last_served:
        bad.append("the guest did not run on past the last served exit to its init's last line")
    return bad


def noline_sectors_clause_problems(serial):
    """the plan's 'both sectors equal' in the no-line cell, MEASURED: neither sector is read (the problems list is empty when the measured shape holds; it is the shape, not the plan's clause)."""
    bad = []
    if "H3-SECTOR /dev/sda open-failed" not in serial or "H3-SECTOR /dev/nvme0n1 open-failed" not in serial:
        bad.append("a sector was read in the no-line cell: the measured shape moved")
    if "H3-WAIT /dev/sda NOT found within 8000 ms" not in serial:
        bad.append("the stick appeared in the no-line cell: the measured shape moved")
    if ended_of(serial)[0] != "ceiling":
        bad.append("the no-line boot ended by %r, the measured shape is the driver's ceiling (the guest stalls in shutdown)" % (ended_of(serial)[0],))
    return bad


def plant_exit_problems(serial):
    """the control that can fail: the plant that restores the exit rule as it was ends the no-line cell at the FIRST external-interrupt exit with the failure fact 5 names."""
    bad = []
    if ended_of(serial)[0] != "marker":
        bad.append("the plant boot did not end by the box's own stop")
    if "BOX: guest stopped (%s)" % STOP_REFUSED not in serial:
        bad.append("the box did not stop with %r" % STOP_REFUSED)
    rows = refused_rows(serial)
    if len(rows) != 1:
        bad.append("%d refused external-interrupt rows, expected exactly one" % len(rows))
    f = final_of(serial)
    if f is None or f[0] != 1 or f[4] != 0:
        bad.append("P3M4B-FINAL %s: expected one self-interrupt sent and no exit served" % (f,))
    if SERVED_RE.findall(serial):
        bad.append("an exit was served by the plant build")
    end = END_RE.findall(serial)
    if len(end) != 1 or int(end[0][2]) != 1:
        bad.append("BOX-END refused= %s, expected 1" % (end,))
    return bad


def refuse_cell_problems(serial):
    """F1's refusal path on a real boot: the plant takes LINT0 as masked; ONE refusal line with its reason; nothing is written; message service is not armed; the stage is the unarmed stage."""
    bad = []
    if ended_of(serial)[0] != "marker":
        bad.append("the boot did not end by the box's own stop")
    r = REFUSED_RE.findall(serial)
    if len(r) != 1:
        bad.append("%d P3M4B-LAPIC refusal lines, expected exactly one" % len(r))
    else:
        reason, base, svr, lint0 = r[0]
        if not reason.startswith("LINT0 is masked or does not carry ExtINT") or int(lint0, 16) != LAB_LINT0 | 0x10000 or int(base, 16) != LAB_BASE or int(svr, 16) != LAB_SVR:
            bad.append("the refusal line is %r" % (r[0],))
    if len(re.findall(r"^P3M4B-LAPIC: ", serial, flags=re.M)) != 1:
        bad.append("more than the one P3M4B-LAPIC line")
    if writes_of(serial):
        bad.append("a write to the local APIC after a refusal: %s" % writes_of(serial))
    f = final_of(serial)
    if f is None or f[:5] != (0, 0, 0, 0, 0) or f[6] != 0:
        bad.append("P3M4B-FINAL %s: expected nothing sent, nothing taken, not armed" % (f,))
    for cid, ok, why in p3m1.both_conditions(serial):
        if not ok:
            bad.append("%s NOT MET: %s" % (cid, why))
    return bad


def idle_cell_problems(serial, n=N_SELF):
    """the idle, armed, no wired line, the tiny guest that halts with interrupts on and nothing to wake it: the box takes N message vectors in the idle loop and does not end the guest for
    `nothing can wake it`; the guest is ended by the loop's own bound (the window of virtual time) as the guest has nothing the box could deliver."""
    bad = []
    bad += entered_state_problems(serial) + writes_problems(serial, n)
    if ended_of(serial)[0] != "marker":
        bad.append("the boot did not end by the box's own stop")
    if STOP_NO_WAKE in serial:
        bad.append("the guest was ended for 'nothing that can wake the guest'")
    if STOP_WINDOW not in serial:
        bad.append("the guest was not ended by the loop's own bound (%r)" % STOP_WINDOW)
    f = final_of(serial)
    if f is None or (f[0], f[1], f[2], f[3], f[4], f[5], f[6]) != (n, n, 0, n, 0, 0, 1):
        bad.append("P3M4B-FINAL %s: expected %d sent, %d taken, %d end-of-interrupt writes, no exit served, no line wired, armed" % (f, n, n, n))
    end = END_RE.findall(serial)
    if len(end) != 1 or int(end[0][2]) != 0:
        bad.append("BOX-END refused= %s, expected 0" % (end,))
    return bad


def idle_plant_problems(serial):
    """the second plant (the idle rule unwidened) ends the same cell at the idle by the old text, after the first message."""
    bad = []
    if ended_of(serial)[0] != "marker":
        bad.append("the plant boot did not end by the box's own stop")
    if "BOX: guest stopped (%s)" % STOP_NO_WAKE not in serial:
        bad.append("the plant did not end the guest at the idle with %r" % STOP_NO_WAKE)
    f = final_of(serial)
    if f is None or f[0] != 1 or f[4] != 0:
        bad.append("P3M4B-FINAL %s: expected one self-interrupt sent" % (f,))
    return bad


def idle_bare_problems(serial, pre_edit_serial=None):
    """the same tiny guest with the controller and the no-line scenario only (not armed): the old rule's text, as the pre-edit tree gave it."""
    bad = []
    if ended_of(serial)[0] != "marker":
        bad.append("the boot did not end by the box's own stop")
    if "BOX: guest stopped (%s)" % STOP_NO_WAKE not in serial:
        bad.append("the unarmed build did not end the guest at the idle with the old text")
    if any("P3M4B" in ln for ln in body_lines(serial)):
        bad.append("a P3M4B line in an unarmed boot")
    if pre_edit_serial is not None and "BOX: guest stopped (%s)" % STOP_NO_WAKE not in pre_edit_serial:
        bad.append("the pre-edit serial does not carry the old text: the comparison is empty")
    return bad


# ---- the unarmed cell against the pre-edit boot ----
def _kind(ln):
    m = re.match(r"^(BOX[A-Z0-9-]*):", ln)
    return m.group(1) if m else None


def box_lines(serial):
    return [ln for ln in serial.splitlines() if _kind(ln) is not None]


def box_shape(serial):
    """the box's own lines, with every number of a run-to-run kind masked (the clock and the counters)."""
    out = []
    for ln in box_lines(serial):
        out.append(re.sub(r"0x[0-9a-f]+|\d+", "#", ln) if _kind(ln) in VOLATILE_KINDS else ln)
    return out


def kinds_that_differ(a, b):
    """the kinds of box line whose text is not the same in the two boots (compared line by line within a kind)."""
    ka, kb = {}, {}
    for ln in box_lines(a):
        ka.setdefault(_kind(ln), []).append(ln)
    for ln in box_lines(b):
        kb.setdefault(_kind(ln), []).append(ln)
    return sorted(k for k in set(ka) | set(kb) if ka.get(k) != kb.get(k))


# ---- the size-induced shift of the unflagged comparison (board :7632 archi, the family ruling; fence addendum of C9-P3m4d, board :7696 and :7700) ----
# The unflagged comparison for every C9-P3m4 unit reads 'byte-equal except the clock, the counters, and the size-induced shift derived from the two images'. THE ONE BODY of that derivation lives HERE, in the lowest module of the
# chain (C9-P3m4c and C9-P3m4d import this module and this module imports no family module): the two functions below were MOVED from the C9-P3m4d module, byte for byte, and that module reaches them by one alias each.
SIZE_KINDS = ("BOX-FRAMES", "BOX-POOL")      # the two box-line kinds that carry the shift (frame addresses; the pool's two counts)
SIZES_EVID = os.path.join(ROOT, "planning", "evidence", "C9-P3m4d-A-DEVICE-IS-SWITCHED-OVER-TO-MESSAGES-FROM-ITS-OWN-ROWS-AND-PUT-BACK-AS-FOUND")
IMAGE_SIZES_FILES = (os.path.join(SIZES_EVID, "image-sizes.txt"), os.path.join(SIZES_EVID, "image-sizes-bases-b-c.txt"))      # the images the family's cells booted; the second file is the two pre-edit bases (sha-bound, see its header)
IMAGE_ENDS_FILE = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-P5I2-THE-FAMILYS-SHIFT-IS-DERIVED-FROM-THE-IN-MEMORY-ENDS-V1", "image-ends.txt")      # sha256 -> the image's in-memory end, one row per image the comparator is fed (each row made by the one named command in that file's header)
MB_MAGIC = 0x1BADB002      # the loader's header magic (src/awigos/body/boot.S lines 46-53)
MB_SCAN = 8192      # the loader looks for the header in the first 8 KiB of the image


def _i(x):
    return int(x, 16)


def pages_of(nbytes):
    """the loader places the next object at the next page boundary after the image: whole pages, rounded up."""
    return (nbytes + 0xFFF) >> 12


def image_sizes():
    """{sha256: bytes} of the body images the family's cells booted, from the sizes tables of the C9-P3m4d evidence folder (each row's sha256 is the `# body` line of a cell; a size is never read off the current tree)."""
    out = {}
    for path in IMAGE_SIZES_FILES:
        if os.path.exists(path):
            for ln in _read(path).split("\n"):
                m = re.match(r"^([0-9a-f]{64}) (\d+) (\d+) ", ln)
                if m:
                    out[m.group(1)] = int(m.group(2))
    return out


def pages_of_end(end):
    """the loader places the module at the page after the page-rounded in-memory end of the image (its .bss included): whole pages, rounded up."""
    return (end + 0xFFF) >> 12


def image_end(data):
    """THE IN-MEMORY END OF A FLAT IMAGE, READ FROM THE IMAGE ITSELF (board :10988 (a)): the loader's header (src/awigos/body/boot.S lines 46-53) is found at a 4-byte step in the first 8 KiB; it must have flags bit 16 set, magic + flags + checksum equal to 0
    modulo 2^32 and header_addr minus load_addr equal to the header's offset in the file; the end is its bss_end_addr (the top the loader zeroes to; .bss is not in the file). Returns (end, problems): no header, a bad sum or an offset that disagrees gives (None, [the problem])."""
    data = bytes(data)[:MB_SCAN]
    for off in range(0, len(data) - 31, 4):
        if struct.unpack_from("<I", data, off)[0] == MB_MAGIC:
            break
    else:
        return None, ["no multiboot header in the first %d bytes of the image" % MB_SCAN]
    magic, flags, check, header_addr, load_addr, load_end, bss_end, _entry = struct.unpack_from("<8I", data, off)
    if not flags & 0x10000:
        return None, ["the loader header at %d does not carry the address fields (flags bit 16 is clear)" % off]
    if (magic + flags + check) & 0xFFFFFFFF:
        return None, ["the loader header at %d has a checksum that does not make magic + flags + checksum zero" % off]
    if header_addr - load_addr != off:
        return None, ["the loader header sits at file offset %d but header_addr - load_addr is %d" % (off, header_addr - load_addr)]
    if bss_end < load_end:
        return None, ["the loader header's bss_end_addr is below its load_end_addr"]
    return bss_end, []


def image_ends():
    """{sha256: in-memory end} of the body images the family's cells booted, from image-ends.txt (each row made by the one named command in that file's header and standing only where the rebuilt image's sha256 equals the cell's `# body` line;
    an end is never read off the current tree and never off a cell's MODULE line)."""
    out = {}
    if os.path.exists(IMAGE_ENDS_FILE):
        for ln in _read(IMAGE_ENDS_FILE).split("\n"):
            m = re.match(r"^([0-9a-f]{64}) 0x([0-9a-f]+) (\d+) ", ln)
            if m:
                out[m.group(1)] = int(m.group(2), 16)
    return out


def cell_end(text, table=None):
    """the in-memory end of the image a cell booted: its own `# body-end` line (a FRESH boot reads it from the header of the very image it used) or, for a filed cell, the row of image-ends.txt for its `# body <sha256>` line. (end, problems)."""
    table = image_ends() if table is None else table
    h = re.search(r"^# body ([0-9a-f]{64})", text, flags=re.M)
    live = re.search(r"^# body-end 0x([0-9a-f]+)$", text, flags=re.M)
    filed = table.get(h.group(1)) if h else None
    if live and filed is not None and int(live.group(1), 16) != filed:
        return int(live.group(1), 16), ["the image %s ends at 0x%x in the cell and at 0x%x in image-ends.txt" % (h.group(1)[:12], int(live.group(1), 16), filed)]
    if live:
        return int(live.group(1), 16), []
    if filed is None:
        return None, ["no in-memory end is filed or measured for the image %s" % (h.group(1)[:12] if h else "(a cell with no `# body` line)")]
    return filed, []


def derived_shift_pages(after, base, table=None):
    """THE SHIFT IS DERIVED, NEVER DECLARED (board :7632 condition 1, mended in its form at :10988 (a)): the two images' IN-MEMORY ENDS (each read from its own image: a fresh cell's `# body-end` line is the header of the image the boot used; a
    filed cell's end is the row of image-ends.txt for its `# body <sha256>` line), rounded up to pages, new minus old. The file bytes are no input. Returns (pages, problems)."""
    table = image_ends() if table is None else table
    if not all(re.search(r"^# body [0-9a-f]{64}", t, flags=re.M) for t in (after, base)):
        return None, ["a cell carries no `# body <sha256>` line"]
    ends, bad = [], []
    for t in (after, base):
        e, p = cell_end(t, table)
        if e is None:
            return None, p
        bad += p
        ends.append(e)
    return pages_of_end(ends[0]) - pages_of_end(ends[1]), bad


def size_shift(after, base, pages):
    """THE FIXED LIST OF EXCEPTIONS (board :7632 condition 2), each by the derived amount `pages` and nothing wider: the module's load address (`MODULE: phys`), the free-frame count (`PMM: init, free frames`), every frame address of
    BOX-FRAMES except the guest's RAM run (fixed at 0x1200000), and BOX-POOL's two counts. The cell must move by EXACTLY `pages` pages. Returns problems (empty only when each of the four moved by exactly that and nothing else in those lines differs)."""
    shift = pages << 12
    bad = []
    pm = lambda t: re.search(r"^MODULE: count=(0x[0-9a-f]+) phys=0x([0-9a-f]+) len=(0x[0-9a-f]+)", t, flags=re.M)
    a, b = pm(after), pm(base)
    if not a or not b:
        return ["no MODULE line"]
    if _i(a.group(2)) - _i(b.group(2)) != shift:
        bad.append("the module's load address moved by %#x, expected the derived %#x" % (_i(a.group(2)) - _i(b.group(2)), shift))
    if (a.group(1), a.group(3)) != (b.group(1), b.group(3)):
        bad.append("the MODULE line differs beyond its load address")
    fa = re.search(r"^BOX-FRAMES:(.*)$", after, flags=re.M)
    fb = re.search(r"^BOX-FRAMES:(.*)$", base, flags=re.M)
    if not fa or not fb:
        return bad + ["no BOX-FRAMES line"]
    ta, tb = fa.group(1).split(), fb.group(1).split()
    if len(ta) != len(tb):
        return bad + ["BOX-FRAMES names a different number of frames"]
    for x, y in zip(ta, tb):
        nx, ny = x.split("=")[0], y.split("=")[0]
        if nx != ny:
            bad.append("frame name %s against %s" % (nx, ny))
            continue
        ax, ay = _i(x.split("=0x")[1].split("/")[0]), _i(y.split("=0x")[1].split("/")[0])
        want = 0 if nx == "ram" else shift
        if ax - ay != want:
            bad.append("%s moved by %#x, expected %#x" % (nx, ax - ay, want))
        if x.split("/", 1)[1:] != y.split("/", 1)[1:]:
            bad.append("%s differs beyond its address" % nx)
    pa = re.search(r"^BOX-POOL: free frames before=0x([0-9a-f]+) after=0x([0-9a-f]+)", after, flags=re.M)
    pb = re.search(r"^BOX-POOL: free frames before=0x([0-9a-f]+) after=0x([0-9a-f]+)", base, flags=re.M)
    if not pa or not pb or _i(pb.group(1)) - _i(pa.group(1)) != pages or _i(pb.group(2)) - _i(pa.group(2)) != pages:
        bad.append("BOX-POOL's two counts did not move down by exactly the derived %d pages" % pages)
    ma = re.search(r"^PMM: init, free frames=0x([0-9a-f]+)", after, flags=re.M)
    mb = re.search(r"^PMM: init, free frames=0x([0-9a-f]+)", base, flags=re.M)
    if not ma or not mb or _i(mb.group(1)) - _i(ma.group(1)) != pages:
        bad.append("the free-frame count did not move down by exactly the derived %d pages" % pages)
    return bad


def with_body(serial, body, nbytes, end=None):
    """a fresh boot's serial that names the image it booted, as the filed serials do: `# body <sha256>` from the driver's own sha256sum line, `# body-bytes N` from the stat of the SAME image and, where `end` is given, `# body-end 0x<hex>`
    from the loader header of the SAME image (booted_image_end), after the header line (the form the C9-P3m4d cell driver writes; derived_shift_pages reads the end, the size stays as the record of the file)."""
    endline = "" if end is None else "# body-end 0x%x\n" % end
    return serial.replace("\n", "\n# body %s  (the image this boot used)\n# body-bytes %d\n%s" % (body.split()[0], nbytes, endline), 1)


def booted_image_bytes(plant):
    """GUEST: the byte size of the body.img the stage boot used (the driver's build for this plant word, cached, the same path boot_stage hashed): the fresh boot's size is MEASURED, never a constant."""
    d = p3m1._driver()
    out = d._build("p" + re.sub(r"\W+", "_", plant.lower()), plant) if plant else d._build("plain")
    return int(d._ssh("stat -c %%s %s/body.img" % out, timeout=30).stdout.decode().strip())


def booted_image_end(plant):
    """GUEST: the in-memory end of the body.img the stage boot used, READ FROM ITS OWN LOADER HEADER (the first 8 KiB of the same image that booted, the same path booted_image_bytes stats): the fresh boot's end is MEASURED, never a constant."""
    d = p3m1._driver()
    out = d._build("p" + re.sub(r"\W+", "_", plant.lower()), plant) if plant else d._build("plain")
    end, bad = image_end(d._ssh("head -c %d %s/body.img" % (MB_SCAN, out), timeout=30).stdout)
    assert end is not None, bad
    return end


def fake_header(end):
    """HOST, for the stub and the plants: the first bytes of a flat image whose loader header (byte 0) names `end` as its in-memory end."""
    flags = 0x10007
    return struct.pack("<8I", MB_MAGIC, flags, (-(MB_MAGIC + flags)) & 0xFFFFFFFF, 0x100000, 0x100000, 0x100000 + 0x200, end, 0x100030) + bytes(MB_SCAN - 32)


def grown_cell(serial, pages, nbytes, sha, end_pages=None):
    """HOST, for the plants: a filed cell as an image `pages` pages larger would have booted it (the module's load address, the free-frame count, every frame address but the guest RAM run and the pool's two counts moved by
    `pages`; the `# body` line names `sha`, `# body-bytes` is `nbytes` and `# body-end` is the cell's own end plus `end_pages` (default `pages`) pages times 0x1000: derived here from the filed cell's end, never typed;
    `end_pages` unequal to `pages` makes a cell that moved more or less than its image's end says). The shift is applied by hand here so the comparison is shown over cells whose true shift is known."""
    sh = pages << 12
    base_end, bad = cell_end(serial)
    assert base_end is not None, bad
    end = base_end + ((pages if end_pages is None else end_pages) << 12)
    out = re.sub(r"^# body [0-9a-f]{64}.*$", "# body %s  (a grown image)\n# body-bytes %d\n# body-end 0x%x" % (sha, nbytes, end), serial, count=1, flags=re.M)
    out = re.sub(r"^(MODULE: count=0x[0-9a-f]+ phys=0x)([0-9a-f]+)", lambda m: m.group(1) + "%016x" % (_i(m.group(2)) + sh), out, count=1, flags=re.M)
    out = re.sub(r"^(PMM: init, free frames=0x)([0-9a-f]+)", lambda m: m.group(1) + "%08x" % (_i(m.group(2)) - pages), out, count=1, flags=re.M)

    def frames(m):
        return m.group(1) + " ".join(x if x.startswith("ram=") else re.sub(r"=0x([0-9a-f]+)/", lambda n: "=0x%016x/" % (_i(n.group(1)) + sh), x, count=1) for x in m.group(2).split(" "))
    out = re.sub(r"^(BOX-FRAMES: )(.*)$", frames, out, count=1, flags=re.M)
    out = re.sub(r"^(BOX-POOL: free frames before=0x)([0-9a-f]+)( after=0x)([0-9a-f]+)", lambda m: m.group(1) + "%08x" % (_i(m.group(2)) - pages) + m.group(3) + "%08x" % (_i(m.group(4)) - pages), out, count=1, flags=re.M)
    return out


def offline_stage_boot(stage_boot, grown, tag, patches=()):
    """HOST: the LIVE caller's wiring run over a stub driver. `stage_boot` (a module's own) is called with the P3m1 driver replaced by a stub that answers the build path and the `stat` of the image (184388 bytes) and
    boot_stage replaced by one that serves `grown` (a cell as an image 3 pages larger would have booted) with the sha256sum line a real boot returns; the stub answers the header read (`head -c 8192`) with a loader header that names
    the grown cell's end. Returns what stage_boot makes: the serial that the live comparison reads, with its `# body <sha>`, MEASURED `# body-bytes N` and `# body-end` (read from that header) lines. No guest, no ssh, no lock."""
    import contextlib
    import sys
    from unittest import mock

    class _R:
        def __init__(self, out):
            self.stdout = out

    grown_end, grown_bad = cell_end(grown)
    assert grown_end is not None, grown_bad

    class _Drv:
        def _build(self, key, fault=""):
            return "/g/out-" + key

        def _ssh(self, cmd, timeout=0, data=None):
            if cmd.startswith("stat -c %s /g/out-plain/body.img"):
                return _R(b"184388\n")
            assert cmd == "head -c %d /g/out-plain/body.img" % MB_SCAN, cmd          # the header read of booted_image_end: the first bytes of the booted image, whose loader header names the grown cell's end
            return _R(fake_header(grown_end))
    boot = {"ended": "marker", "elapsed": 47.0, "serial": "\n".join(body_lines(grown)) + "\n", "body": "a" * 64 + "  /g/out-plain/body.img"}
    mod = sys.modules[stage_boot.__module__]
    try:
        with mock.patch.object(p3m1, "boot_stage", lambda *a, **k: boot), mock.patch.object(p3m1, "_driver", lambda: _Drv()), mock.patch.object(p3m1, "ceiling", lambda: 100):
            with contextlib.ExitStack() as stack:
                for name, repl in patches:
                    stack.enter_context(mock.patch.object(mod, name, repl))
                return stage_boot(tag, "both", "")
    finally:
        mod._CACHE.pop(tag, None)


def size_shift_plants(tc, compare, after, base):
    """HOST PLANTS of the size-shift clause (fence addendum :7700 conditions (2); archi's designed check: a one-page claim against a three-page truth must fault, the true three-page pair must pass), run on one module's
    comparator `compare(after, base, sizes=..., claimed_pages=...)` over a filed pair whose true shift is 0. Each case below was run once on the real function before it was written down. The cells are the filed `after`
    grown by the amount the case names (grown_cell), so the true shift of every pair is known."""
    import sys
    from unittest import mock
    sha3, sha1 = "a" * 64, "b" * 64
    g3 = grown_cell(after, 3, 184388, sha3)          # an image of 184388 bytes (46 pages) against the base's 172100 (43 pages): the true shift is 3
    tc.assertEqual(derived_shift_pages(g3, base), (3, []))
    tc.assertEqual(compare(g3, base, sizes=True), [], "the true three-page pair passes")
    tc.assertTrue(compare(g3, base), "without the derived allowance the grown cell reds on the size shift")
    for claim in (1, 2, 4):          # a CLAIMED shift that disagrees with the images' sizes faults
        tc.assertTrue(any("disagrees with the images' sizes" in p for p in compare(g3, base, sizes=True, claimed_pages=claim)), claim)
    tc.assertEqual(compare(g3, base, sizes=True, claimed_pages=3), [])
    for moved in (2, 4):             # a difference smaller or larger than the size delta (sizes say 3, the cell moved `moved`) still faults
        tc.assertTrue(compare(grown_cell(after, moved, 184388, sha3, end_pages=3), base, sizes=True), moved)
    pool = re.sub(r"(BOX-POOL: free frames before=0x[0-9a-f]+ after=0x)([0-9a-f]+)", lambda m: m.group(1) + "%08x" % (_i(m.group(2)) + 1), g3, count=1)
    tc.assertNotEqual(pool, g3)
    tc.assertTrue(compare(pool, base, sizes=True), "a pool count one page off the derived amount faults")
    other = g3.replace("BOX-IRQ-WIRE: line=11", "BOX-IRQ-WIRE: line=10", 1)
    tc.assertNotEqual(other, g3)
    tc.assertTrue(compare(other, base, sizes=True), "any OTHER differing box line stays red under the allowance")
    tc.assertTrue(compare(re.sub(r"^# body .*\n", "", g3, flags=re.M), base, sizes=True), "a cell that names no image gets no allowance")
    # the shift is DERIVED, never a constant: sizes that say ONE page (176200 bytes = 44 pages) against the base's 43
    g1 = grown_cell(after, 1, 176200, sha1)
    tc.assertEqual(derived_shift_pages(g1, base), (1, []))
    tc.assertEqual(compare(g1, base, sizes=True), [], "the true one-page pair passes")
    liar = grown_cell(after, 3, 176200, sha1, end_pages=1)          # the cell moved three pages, its image's END says one
    tc.assertTrue(compare(liar, base, sizes=True), "a cell that moved more than its sizes derive faults")
    me = sys.modules[__name__]
    with mock.patch.object(me, "derived_shift_pages", lambda a, b, table=None: (3, [])):          # THE PLANT: the shift made a constant three pages
        tc.assertTrue(compare(g1, base, sizes=True), "a constant shift faults the plant that moves the sizes (one page)")
        tc.assertEqual(compare(liar, base, sizes=True), [], "and the constant accepts the cell the ends do not support: the plant is what tells them apart")
    # THE PLANTS OF AWIG-SH1-P5I2 (board :10988 (a)): the file bytes are no input, and a shift from the file bytes that the ends do not give reds. `two` is a pair whose image file is ONE page larger (176200 bytes, 44 pages, against the base's 43)
    # while its in-memory END is TWO pages higher (the grown .bss), as P5I's fresh image is against the twin.
    sha_after = re.search(r"^# body ([0-9a-f]{64})", after, flags=re.M).group(1)
    sha_base = re.search(r"^# body ([0-9a-f]{64})", base, flags=re.M).group(1)

    def by_file_bytes(a, b, table=None):          # THE OLD DERIVATION put back: the two images' file bytes, rounded up to pages
        sizes, n = image_sizes(), []
        for t in (a, b):
            live = re.search(r"^# body-bytes (\d+)$", t, flags=re.M)
            n.append(int(live.group(1)) if live else sizes[re.search(r"^# body ([0-9a-f]{64})", t, flags=re.M).group(1)])
        return pages_of(n[0]) - pages_of(n[1]), []
    two = grown_cell(after, 2, 176200, sha1)
    tc.assertEqual(derived_shift_pages(two, base), (2, []))
    tc.assertEqual(by_file_bytes(two, base), (1, []))
    tc.assertEqual(compare(two, base, sizes=True), [], "the pair that moved two pages passes by the ends")
    with mock.patch.object(me, "derived_shift_pages", by_file_bytes):          # PLANT 1: the old derivation from the file bytes put back
        tc.assertTrue(any("expected the derived 0x1000" in p for p in compare(two, base, sizes=True)), "the file bytes give one page where the cell moved two: it reds again")
    off = dict(image_ends())
    off[sha_base] += 0x1000
    with mock.patch.object(me, "image_ends", lambda: off):          # PLANT 2: the base's row one page off
        tc.assertEqual(derived_shift_pages(two, base)[0], 1)
        tc.assertTrue(compare(two, base, sizes=True), "a table row one page off reds the pair")
    low = grown_cell(after, 2, 176200, sha1, end_pages=1)          # PLANT 3: a fresh cell whose own end says one page where it moved two
    tc.assertEqual(derived_shift_pages(low, base), (1, []))
    tc.assertTrue(compare(low, base, sizes=True), "a cell that moved more than its image's end gives reds")
    wrong = after.replace("\n", "\n# body-end 0x%x\n" % (image_ends()[sha_after] + 0x1000), 1)          # a live end that disagrees with the filed row of the same image
    tc.assertTrue(any("in image-ends.txt" in p for p in derived_shift_pages(wrong, base)[1]))
    tc.assertTrue(compare(wrong, base, sizes=True))
    tc.assertEqual(derived_shift_pages(re.sub(r"^# body ([0-9a-f]{64})", "# body " + "d" * 64, after, flags=re.M), base)[0], None, "an image with no filed and no measured end gets no allowance")


def _p3m4c_word(serial):
    """C9-P3m4c RE-POINT (documented flip): the edited tree's one printed word for the 0x1B row (`write:shadow`, F3) is set back to the pre-edit boot's (`write:not-named`) on that ONE row of the run side, so the
    comparison with a pre-C9-P3m4c boot still bites on every other word of every other line."""
    return "\n".join(ln.replace(" write:shadow", " write:not-named") if ln.startswith("BOX-SET: class=MSR ") and "range=0x000000000000001b " in ln else ln for ln in serial.split("\n"))


def _p3m4c_word_base(serial):
    """AWIG-RENAME-BULK: the same one-row setting-back as _p3m4c_word, for the BASE side of the guest comparison, whose cell is re-taken on the renamed tree (a tree that already prints `write:shadow`).
    Exactly the 0x1B MSR row's `write:shadow` becomes `write:not-named`; no other line is touched (a filed pre-edit base, which already says `write:not-named`, passes through unchanged)."""
    return _p3m4c_word(serial)


def p3m4c_word_changes_one_row_only(serial):
    """HOST check of the setting-back: the lines of `serial` that _p3m4c_word_base changes, as [(old, new)]; a re-taken base must change exactly one (the 0x1B row), a filed pre-edit base none."""
    a, b = serial.split("\n"), _p3m4c_word_base(serial).split("\n")
    assert len(a) == len(b)
    return [(x, y) for x, y in zip(a, b) if x != y]


def unarmed_problems(after, base, after2=None, sizes=False, claimed_pages=None):
    """A2 (i): the unarmed cell is the pre-edit boot: the box's lines are the base's with only the clock and the counters different; no line of the unit is there; the stage passes.
    sizes=True (board :7632, the family ruling; a fresh boot of a LATER tree whose image grew): 'byte-equal except the clock, the counters, and the size-induced shift derived from the two images' -- the shift is
    derived_shift_pages of the two cells' `# body` shas and byte sizes, the cell must move by exactly that (size_shift), and a claimed_pages that disagrees with it reds."""
    bad = []
    after = _p3m4c_word(after)
    after2 = None if after2 is None else _p3m4c_word(after2)
    if any("P3M4B" in ln for ln in body_lines(after)):
        bad.append("a P3M4B line in the unarmed (product) boot")
    differ = kinds_that_differ(after, base)
    pages = None
    if sizes:
        pages, dbad = derived_shift_pages(after, base)
        bad += dbad
        if pages is not None:
            if claimed_pages is not None and claimed_pages != pages:
                bad.append("a claimed shift of %d pages disagrees with the images' sizes (%d pages)" % (claimed_pages, pages))
            bad += size_shift(after, base, pages)
    outside = [k for k in differ if k not in VOLATILE_KINDS and not (pages is not None and k in SIZE_KINDS)]
    if outside:
        bad.append("box line kinds that differ from the base and are not clock or counters: %s" % outside)
    if pages is None and box_shape(after) != box_shape(base):
        bad.append("the box's lines differ from the base's in shape beyond the clock and the counters")
    if pages is not None:
        strip = lambda s: [ln for ln in box_shape(s) if _kind(ln) not in SIZE_KINDS]
        if strip(after) != strip(base):
            bad.append("the box's lines differ from the base's in shape beyond the clock, the counters and the size shift")
    if after2 is not None:
        noise = kinds_that_differ(after, after2)
        if [k for k in noise if k not in VOLATILE_KINDS]:
            bad.append("run-to-run noise outside the declared clock and counter kinds: %s" % noise)
    pool = re.search(r"^BOX-POOL: free frames before=0x([0-9a-f]+) after=0x([0-9a-f]+)$", after, flags=re.M)
    if not pool or pool.group(1) != pool.group(2):
        bad.append("BOX-POOL not whole")
    for cid, ok, why in p3m1.both_conditions(after):
        if not ok:
            bad.append("%s NOT MET: %s" % (cid, why))
    return bad


# ============================================================================================
# HOST: THE FILED CELLS (the cell serials kept in the evidence folder; each checker shown to red on a mutated copy)
# ============================================================================================
def _cell(name, folder=None):
    p = os.path.join(folder or CELLS, name)
    return _read(p) if os.path.exists(p) else None


def _need(tc, *names, folder=None):
    out = []
    for n in names:
        s = _cell(n, folder)
        if s is None:
            tc.skipTest("SKIP NO-CELLS: %s is not filed in %s" % (n, folder or CELLS))
        out.append(s)
    return out


def _drop(serial, pattern, count=1, nth=0):
    """the serial without the nth..(nth+count) lines that match `pattern` (a mutated copy)."""
    out, seen, dropped = [], 0, 0
    for ln in serial.split("\n"):
        if re.search(pattern, ln):
            if seen >= nth and dropped < count:
                seen += 1
                dropped += 1
                continue
            seen += 1
        out.append(ln)
    return "\n".join(out)


class TestFiledCells(unittest.TestCase):
    # ---- A2 (i): the unarmed cell ----
    def test_the_unarmed_cell_is_the_pre_edit_boot_beside_the_clock_and_the_counters(self):
        after, after2 = _need(self, "S-m4b-unarmed.txt", "S-m4b-unarmed2.txt")
        base, = _need(self, "S-both.txt", folder=BASE_CELLS)
        self.assertEqual(unarmed_problems(after, base, after2), [])
        self.assertEqual(unarmed_problems(after2, base, after), [])
        # board :7632: the same pair with the derived allowance: both cells' `# body` shas bind to a filed size, the derived shift is 0 pages, the pair passes
        self.assertEqual(derived_shift_pages(after, base), (0, []))
        self.assertEqual(unarmed_problems(after, base, after2, sizes=True), [])
        self.assertEqual(unarmed_problems(after2, base, after, sizes=True), [])
        self.assertGreaterEqual(len(box_lines(after)), 120)
        self.assertEqual(len(box_lines(after)), len(box_lines(base)))
        # the set of kinds that differ is the clock and the counters, and the run-to-run noise between two edited boots covers the same set
        self.assertTrue(set(kinds_that_differ(after, base)) <= set(VOLATILE_KINDS))
        self.assertTrue(set(kinds_that_differ(after, after2)) <= set(VOLATILE_KINDS))
        self.assertEqual(sorted(set(_kind(l) for l in box_lines(after))), sorted(set(_kind(l) for l in box_lines(base))), "no new kind of line and none gone")

    def test_control_the_unarmed_comparison_can_fail(self):
        after, base = _need(self, "S-m4b-unarmed.txt")[0], _need(self, "S-both.txt", folder=BASE_CELLS)[0]
        self.assertEqual(unarmed_problems(after, base), [])
        frames = re.search(r"^BOX-FRAMES: vmxon=0x([0-9a-f]+)", after, flags=re.M).group(1)
        self.assertNotEqual(unarmed_problems(after.replace("BOX-FRAMES: vmxon=0x" + frames, "BOX-FRAMES: vmxon=0x" + "%016x" % (int(frames, 16) + 0x2000), 1), base), [], "a shifted frame address is not a counter")
        self.assertNotEqual(unarmed_problems(after.replace("BOX-IRQ-WIRE: line=11", "BOX-IRQ-WIRE: line=10", 1), base), [])
        # C9-P3m4c RE-POINT: the one printed word of the 0x1B row is accepted and nothing else in a BOX-SET line is
        shadow = after.replace("range=0x000000000000001b what=read:host write:not-named", "range=0x000000000000001b what=read:host write:shadow", 1)
        self.assertEqual(unarmed_problems(shadow, base), [])
        self.assertNotEqual(unarmed_problems(shadow.replace("what=read:host write:shadow", "what=read:zero write:shadow", 1), base), [])
        self.assertNotEqual(unarmed_problems(after + "\nBOX-IRQ-WIRE: an extra line\n", base), [])
        self.assertNotEqual(unarmed_problems(_drop(after, r"^BOX-PCI-IRQ:", 1), base), [])
        self.assertNotEqual(unarmed_problems(after + "\nP3M4B-LAPIC: ok-xapic IA32_APIC_BASE=0x00000000fee00900 SVR=0x000001ff LINT0=0x00008700\n", base), [])
        self.assertNotEqual(unarmed_problems(re.sub(r"(BOX-POOL: free frames before=0x[0-9a-f]+ after=0x)[0-9a-f]+", r"\g<1>0000ee00", after, count=1), base), [])
        self.assertNotEqual(unarmed_problems(after.replace("BOX-END: exits=", "BOX-END: exits=1", 1).replace("refused=100", "refused=101", 1), base), [], "refused= is a counter of the volatile kind but the stage's own D-c reds it")
        # fence addendum :7700 (2): the size-shift clause can fail (plants), and the live call carries the derived shift with a MEASURED size
        size_shift_plants(self, unarmed_problems, after, base)
        fresh = offline_stage_boot(stage_boot, grown_cell(after, 3, 184388, "a" * 64), "tt-b-offline")          # the live caller's wiring over a stub driver: the measured size reaches the comparison
        self.assertEqual(unarmed_problems(fresh, base, sizes=True), [])
        self.assertTrue(unarmed_problems(fresh, base), "the same fresh boot without the allowance reds on the shift")
        src = _read(os.path.abspath(__file__))
        live = src[src.rindex("\nclass TestGuestCells"):]
        self.assertIn("sizes=True", live[live.index("def test_a2_i_the_unarmed_cell"):live.index("def test_a2_ii_the_self_interrupt_cell")])
        self.assertIn("booted_image_bytes(plant)", src[src.index("\ndef stage_boot("):src.index("\ndef tiny_boot(")])
        self.assertIn("booted_image_end(plant)", src[src.index("\ndef stage_boot("):src.index("\ndef tiny_boot(")])
        fresh = with_body("# boot x: ended=marker elapsed=1.0 s\nBOX-END: x\n", "%s  /tmp/p3m1-linux/out-plain/body.img" % ("c" * 64), 184388, 0x2d1924)
        self.assertEqual(re.findall(r"^# body ([0-9a-f]{64})", fresh, flags=re.M), ["c" * 64])
        self.assertEqual(re.findall(r"^# body-bytes (\d+)$", fresh, flags=re.M), ["184388"])
        self.assertEqual(re.findall(r"^# body-end 0x([0-9a-f]+)$", fresh, flags=re.M), ["2d1924"])
        # the fresh boot's end is read from the loader header of its image: the stub's header names the grown cell's end and stage_boot carries it into the cell
        grown = grown_cell(after, 3, 184388, "a" * 64)
        self.assertEqual(cell_end(offline_stage_boot(stage_boot, grown, "tt-b-offline-end")), cell_end(grown))

    def test_the_base_boot_is_the_pre_edit_tree_with_the_old_wire_stage_green(self):
        base = _need(self, "S-both.txt", folder=BASE_CELLS)[0]
        self.assertNotIn("P3M4B", base)
        for cid, ok, why in p3m1.both_conditions(base):
            self.assertTrue(ok, "%s: %s" % (cid, why))

    # ---- A2 (ii): the self-interrupt cell, the line wired ----
    def test_cell_ii_the_self_interrupt_cell(self):
        s, = _need(self, "S-m4b-self.txt")
        self.assertEqual(wired_cell_problems(s), [])

    def test_cell_ii_the_checker_reds_on_a_mutated_copy(self):
        s, = _need(self, "S-m4b-self.txt")
        self.assertEqual(wired_cell_problems(s), [])
        eoi = r"^P3M4B-LAPICW off=0x00000000000000b0"
        icr = r"^P3M4B-LAPICW off=0x0000000000000300"
        for name, bad in (
                ("an end-of-interrupt write missing", _drop(s, eoi, 1)),
                ("an interrupt command missing", _drop(s, icr, 1)),
                ("a write to the spurious-vector register", s.replace("P3M4B-FINAL:", "P3M4B-LAPICW off=0x00000000000000f0 size=4 val=0x00000000000001ff (spurious vector)\nP3M4B-FINAL:", 1)),
                ("a write to the task priority", s.replace("P3M4B-FINAL:", "P3M4B-LAPICW off=0x0000000000000080 size=4 val=0x0000000000000000 (task priority)\nP3M4B-FINAL:", 1)),
                ("a write to LINT0", s.replace("P3M4B-FINAL:", "P3M4B-LAPICW off=0x0000000000000350 size=4 val=0x0000000000000700 (LINT0)\nP3M4B-FINAL:", 1)),
                ("the end report counts one vector too few", re.sub(r"host-vectors=\d+", "host-vectors=7", s, count=1)),
                ("the end report counts one end-of-interrupt too many", re.sub(r"eoi-writes=\d+", "eoi-writes=9", s, count=1)),
                ("the host's timer did not advance", re.sub(r"host-ticks-advanced=\d+", "host-ticks-advanced=0", s, count=1)),
                ("the entered state is not the lab's", s.replace("LINT0=0x00008700", "LINT0=0x00018700", 1)),
                ("the boot ended by the ceiling", s.replace("ended=marker", "ended=ceiling", 1)),
                ("an exit refused", s.replace("BOX-END:", "BOX-ROW: seq=0x00000007 reason=0x00000001 addr=0x0000000000000000 dir=NONE size=0 value=0x0000000000000000 verdict=REFUSED sig=0 chain=0\nBOX-END:", 1)),
                ("the stick's sector line gone", _drop(s, r"H3-SECTOR /dev/sda read=512"))):
            self.assertNotEqual(bad, s, name)
            self.assertNotEqual(wired_cell_problems(bad), [], "not red: " + name)

    # ---- A2 (iii): the no-line cell, as measured; the plant; the second plant ----
    def test_cell_iii_the_no_line_cell_serves_every_exit_and_the_box_does_not_end_the_guest(self):
        s, = _need(self, "S-m4b-noline.txt")
        self.assertEqual(noline_cell_problems(s), [])

    def test_cell_iii_the_plans_clause_both_sectors_equal_is_not_met_and_the_measured_shape_is_pinned(self):
        s, = _need(self, "S-m4b-noline.txt")
        self.assertEqual(noline_sectors_clause_problems(s), [], "RAISED: see the close; the guest's USB controller gets no interrupt with no wired line")
        # the same shape with no self-interrupts at all (the lab's no-line flag alone, nothing armed): it does not depend on this unit's code
        bare, = _need(self, "S-m4b-noline-bare.txt")
        self.assertEqual(noline_sectors_clause_problems(bare), [])
        self.assertNotIn("P3M4B-LAPICW", bare)

    def test_cell_iii_the_checkers_red_on_a_mutated_copy(self):
        s, = _need(self, "S-m4b-noline.txt")
        for name, bad in (
                ("one served-exit line missing", _drop(s, r"^P3M4B-SERVED: n=5 ")),
                ("a served-exit line repeated", s.replace("P3M4B-SERVED: n=3 ", "P3M4B-SERVED: n=2 ", 1)),
                ("the box stopped the guest at an exit", s + "\nBOX: guest stopped (an exit the box does not serve)\n"),
                ("a refusal row", s + "\nBOX-ROW: seq=0x00000007 reason=0x00000001 addr=0x0000000000000000 dir=NONE size=0 value=0x0000000000000000 verdict=REFUSED sig=0 chain=0\n"),
                ("the guest's last line gone", _drop(s, r"^GCON: H3-END")),
                ("the controller reported as wired", s.replace("BOX-IRQ-WIRE: not wired:", "BOX-IRQ-WIRE: line=11", 1)),
                ("a write to LINT0", s.replace("GCON: H3-END", "P3M4B-LAPICW off=0x0000000000000350 size=4 val=0x0000000000000700 (LINT0)\nGCON: H3-END", 1)),
                ("an end-of-interrupt write missing", _drop(s, r"^P3M4B-LAPICW off=0x00000000000000b0", 1))):
            self.assertNotEqual(bad, s, name)
            self.assertNotEqual(noline_cell_problems(bad), [], "not red: " + name)
        sec = s.replace("H3-SECTOR /dev/sda open-failed", "H3-SECTOR /dev/sda read=512", 1)
        self.assertNotEqual(noline_sectors_clause_problems(sec), [], "the sectors-clause pin can fail")

    def test_the_plant_that_restores_the_exit_rule_ends_the_no_line_cell_at_the_first_exit_with_fact_fives_failure(self):
        s, = _need(self, "S-m4b-plant-exit.txt")
        self.assertEqual(plant_exit_problems(s), [])
        ok, = _need(self, "S-m4b-noline.txt")
        self.assertNotEqual(plant_exit_problems(ok), [], "the unplanted no-line cell is not the plant's ending: the control separates")
        self.assertNotEqual(noline_cell_problems(s), [], "and the plant's boot is not a served cell")

    def test_the_plant_checker_reds_on_a_mutated_copy(self):
        s, = _need(self, "S-m4b-plant-exit.txt")
        for name, bad in (("the stop text changed", s.replace("an exit the box does not serve", "an exit the box serves", 2)),
                          ("the refused row gone", _drop(s, r"^BOX-ROW: .* reason=0x00000001 .*verdict=REFUSED")),
                          ("an exit served", s.replace("BOX-END:", "P3M4B-SERVED: n=1 (an external-interrupt exit served with no wired line)\nBOX-END:", 1)),
                          ("the ceiling ended it", s.replace("ended=marker", "ended=ceiling", 1))):
            self.assertNotEqual(bad, s, name)
            self.assertNotEqual(plant_exit_problems(bad), [], "not red: " + name)

    def test_the_idle_is_served_with_no_wired_line_and_the_plant_ends_it_at_the_idle(self):
        s, = _need(self, "S-m4b-idle.txt")
        self.assertEqual(idle_cell_problems(s), [])
        p, = _need(self, "S-m4b-idle-plant.txt")
        self.assertEqual(idle_plant_problems(p), [])
        self.assertNotEqual(idle_plant_problems(s), [], "the unplanted idle is not the plant's ending")
        self.assertNotEqual(idle_cell_problems(p), [], "and the plant's boot is not a served idle")
        b, = _need(self, "S-m4b-idle-bare.txt")
        pre, = _need(self, "S-a2-unloaded.txt", folder=BASE_CELLS)
        self.assertEqual(idle_bare_problems(b, pre), [])

    def test_the_idle_checkers_red_on_a_mutated_copy(self):
        s, = _need(self, "S-m4b-idle.txt")
        p, = _need(self, "S-m4b-idle-plant.txt")
        b, = _need(self, "S-m4b-idle-bare.txt")
        for name, bad in (("the old text in the armed cell", s.replace(STOP_WINDOW, "BOX: guest stopped (%s)" % STOP_NO_WAKE, 1)),
                          ("a message vector uncounted", re.sub(r"host-vectors=\d+", "host-vectors=7", s, count=1)),
                          ("an end-of-interrupt write missing", _drop(s, r"^P3M4B-LAPICW off=0x00000000000000b0", 1)),
                          ("a write to the spurious vector", s.replace("P3M4B-FINAL:", "P3M4B-LAPICW off=0x00000000000000f0 size=4 val=0x00000000000001ff (spurious vector)\nP3M4B-FINAL:", 1)),
                          ("a refusal in BOX-END", s.replace("refused=0", "refused=1", 1))):
            self.assertNotEqual(bad, s, name)
            self.assertNotEqual(idle_cell_problems(bad), [], "not red: " + name)
        self.assertNotEqual(idle_plant_problems(p.replace(STOP_NO_WAKE, STOP_WINDOW[len("BOX: guest stopped ("):-1], 1)), [])
        self.assertNotEqual(idle_bare_problems(b.replace(STOP_NO_WAKE, "gone", 1)), [])
        self.assertNotEqual(idle_bare_problems(b, "BOX: guest stopped (HLT)"), [], "the pre-edit comparison cannot be empty")

    def test_the_refusal_cell_prints_one_line_with_its_reason_writes_nothing_and_arms_nothing(self):
        s, = _need(self, "S-m4b-refuse.txt")
        self.assertEqual(refuse_cell_problems(s), [])
        for name, bad in (("a second refusal line", s.replace("P3M4B-FINAL:", "P3M4B-LAPIC: refused: again (IA32_APIC_BASE=0x00000000fee00900 SVR=0x000001ff LINT0=0x00018700); nothing is written\nP3M4B-FINAL:", 1)),
                          ("a write after the refusal", s.replace("P3M4B-FINAL:", "P3M4B-LAPICW off=0x0000000000000350 size=4 val=0x0000000000000700 (LINT0)\nP3M4B-FINAL:", 1)),
                          ("the service armed", re.sub(r"armed=\d", "armed=1", s, count=1)),
                          ("a message vector sent", re.sub(r"self-sent=\d+", "self-sent=1", s, count=1)),
                          ("the reason words changed", s.replace("LINT0 is masked", "something else", 1))):
            self.assertNotEqual(bad, s, name)
            self.assertNotEqual(refuse_cell_problems(bad), [], "not red: " + name)

    def test_the_writes_list_of_every_cell_is_only_the_end_of_interrupt_and_the_lab_interrupt_command(self):
        total = 0
        for name in ("S-m4b-self.txt", "S-m4b-noline.txt", "S-m4b-plant-exit.txt", "S-m4b-refuse.txt", "S-m4b-idle.txt", "S-m4b-idle-plant.txt", "S-m4b-unarmed.txt", "S-m4b-unarmed2.txt",
                     "S-m4b-noline-bare.txt", "S-m4b-idle-bare.txt"):
            s, = _need(self, name)
            w = writes_of(s)
            self.assertEqual(sorted({hex(o) for o, _s, _v, _w in w} - {"0xb0", "0x300"}), [], name)
            total += len(w)
        self.assertGreater(total, 0)
        for name in ("S-m4b-unarmed.txt", "S-m4b-unarmed2.txt", "S-m4b-noline-bare.txt", "S-m4b-idle-bare.txt"):
            s, = _need(self, name)
            self.assertEqual(writes_of(s), [], name + ": the product build (and the no-line flag alone) writes nothing to the local APIC")


# ============================================================================================
# HOST: THE SCENARIO'S PREMISE (A0 (iii), stop (e)): no xHCI or NVM Express function in any filed lab cell already has a line byte outside 8 to 15
# ============================================================================================
_ROW_RE = re.compile(r"^DEVICE-DISCOVERY: (\{.*\}) \[record=")


def line_byte_census(root):
    """(tally of (kind, int_line) -> rows over every filed serial under planning/evidence, the number of rows the IDE function 00:01.1 prints with 0xff)."""
    import glob
    import json
    tally, ide_ff = {}, 0
    files = set(glob.glob(root + "/*/**/serial*.txt", recursive=True) + glob.glob(root + "/*/**/S-*.txt", recursive=True) + glob.glob(root + "/*/**/raw-*serial*.txt", recursive=True))
    for f in sorted(files):
        try:
            text = _read(f)
        except OSError:
            continue
        for ln in text.splitlines():
            m = _ROW_RE.match(ln)
            if not m:
                continue
            try:
                d = json.loads(m.group(1))["payload"]
            except (ValueError, KeyError):
                continue
            dev, cls, il = d.get("device"), d.get("class", ""), d.get("int_line")
            kind = "xhci" if dev == "pci-xhci" else ("nvme" if dev == "pci-stor" and cls.lower().startswith("0x0108") else None)
            if kind and il is not None:
                tally[(kind, il)] = tally.get((kind, il), 0) + 1
            if cls.lower() == "0x010180" and il == "0xff":
                ide_ff += 1
    return tally, ide_ff


class TestTheRenamedBase(unittest.TestCase):
    """AWIG-RENAME-BULK: the cell the guest test reads as the pre-edit boot is re-taken on the renamed tree (BASE_CELLS_RENAMED); these are the host facts the guest comparison stands on."""
    def _base(self):
        base = _cell("S-both.txt", BASE_CELLS_RENAMED)
        if base is None:
            self.skipTest("SKIP NO-CELLS: the re-taken pre-edit boot is not filed")
        return base

    def test_the_renamed_base_is_set_back_on_the_one_row_only(self):
        base = self._base()
        ch = p3m4c_word_changes_one_row_only(base)
        self.assertEqual(len(ch), 1, ch)
        old, new = ch[0]
        self.assertTrue(old.startswith("BOX-SET: class=MSR ") and "range=0x000000000000001b " in old and old.endswith(" write:shadow"), old)
        self.assertEqual(new, old.replace(" write:shadow", " write:not-named"))
        old_base = _cell("S-both.txt", BASE_CELLS)
        if old_base is not None:
            self.assertEqual(p3m4c_word_changes_one_row_only(old_base), [], "the filed pre-edit base already says write:not-named: nothing to set back")

    def test_the_renamed_base_names_its_image_and_its_measured_size(self):
        base = self._base()
        self.assertEqual(re.findall(r"^# body ([0-9a-f]{64})", base, flags=re.M), ["bddbc3f59194dbd6272f4fd384e6b0ce57d2a388532991d9a12a487f9a477e5e"])
        self.assertEqual(re.findall(r"^# body-bytes (\d+)$", base, flags=re.M), ["184388"])
        self.assertEqual(derived_shift_pages(base, base), (0, []), "the end the shift is derived from is the filed row of the cell's own image")
        self.assertEqual(derived_shift_pages(re.sub(r"^# body ([0-9a-f]{64})", "# body " + "e" * 64, base, flags=re.M), base)[0], None, "CONTROL: an image with no filed end and no end line gets no allowance (the red the guest gate showed)")

    def test_a_fresh_boot_of_the_same_image_reads_as_the_pre_edit_boot_through_the_guest_comparison(self):
        base = self._base()
        fresh = with_body(with_header("m4b-g-unarmed", {"ended": "marker", "elapsed": 47.0, "serial": "\n".join(body_lines(base)) + "\n"}), "bddbc3f59194dbd6272f4fd384e6b0ce57d2a388532991d9a12a487f9a477e5e  /g/out-plain/body.img", 184388, image_ends()[re.search(r"^# body ([0-9a-f]{64})", base, flags=re.M).group(1)])
        self.assertEqual(unarmed_problems(fresh, _p3m4c_word_base(base), sizes=True), [])
        self.assertNotEqual(unarmed_problems(fresh, base, sizes=True), [], "CONTROL: without the setting-back the renamed base reds the run side's own setting-back (the second red the gate would have shown)")
        bad = fresh.replace("BOX-IRQ-WIRE: line=11", "BOX-IRQ-WIRE: line=10", 1)
        self.assertNotEqual(bad, fresh)
        self.assertNotEqual(unarmed_problems(bad, _p3m4c_word_base(base), sizes=True), [], "any other differing box line stays red")


P5I_FRESH = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-P5I-ONE-PRODUCT-INIT-OF-THE-BOX-ON-THE-STICK-CHECKED-BY-ITS-DIGEST-V4", "READ-TWIN-CELLS", "cells-fresh")      # P5I's three kept fresh cells: read only


class TestTheInMemoryEnds(unittest.TestCase):
    """AWIG-SH1-P5I2 (board :10988 (a)): the allowed shift is derived from the two images' IN-MEMORY ENDS, each read from its own image (the loader header at byte 0); a filed cell's end is a row of image-ends.txt. Host only."""

    def test_the_end_is_read_from_the_loader_header_and_what_is_not_a_header_is_refused(self):
        for end in (0x2d3324, 0x2d1924, 0x2ce904):
            self.assertEqual(image_end(fake_header(end)), (end, []))
        good = bytearray(fake_header(0x2d3324))
        self.assertEqual(image_end(bytes(good)[:32])[0], 0x2d3324, "the header alone is enough")
        magic_at_8 = bytearray(8) + bytes(good)[:MB_SCAN - 8]
        self.assertEqual(image_end(bytes(magic_at_8)), (None, ["the loader header sits at file offset 8 but header_addr - load_addr is 0"]), "an offset that disagrees with the header's own addresses")
        self.assertEqual(image_end(bytes(MB_SCAN))[0], None, "no header")
        self.assertIn("no multiboot header", image_end(bytes(MB_SCAN))[1][0])
        late = bytes(MB_SCAN) + bytes(good)
        self.assertIsNone(image_end(late)[0], "a header past the first 8 KiB is not read")
        bad_sum = bytearray(good)
        bad_sum[8] ^= 1
        self.assertIn("checksum", image_end(bytes(bad_sum))[1][0])
        no_addr = bytearray(good)
        no_addr[4:8] = struct.pack("<I", 7)
        no_addr[8:12] = struct.pack("<I", (-(MB_MAGIC + 7)) & 0xFFFFFFFF)
        self.assertIn("bit 16", image_end(bytes(no_addr))[1][0])

    def test_the_table_rows_are_whole_and_each_names_its_pages(self):
        rows = [m for m in (re.match(r"^([0-9a-f]{64}) 0x([0-9a-f]+) (\d+) ", ln) for ln in _read(IMAGE_ENDS_FILE).split("\n")) if m]
        self.assertEqual(len(rows), len(image_ends()), "one row for each image")
        for m in rows:
            self.assertEqual(pages_of_end(int(m.group(2), 16)), int(m.group(3)), m.group(1)[:12])

    def _p5i_cell(self, name):
        path = os.path.join(P5I_FRESH, name)
        if not os.path.exists(path):
            self.skipTest("SKIP NO-CELLS: P5I's kept fresh cell %s is not filed" % name)
        return _read(path)

    def test_p5is_fresh_cell_moves_two_pages_by_the_ends_where_its_file_bytes_give_one(self):
        fresh = self._p5i_cell("p3m4b-unarmed-fresh.txt")
        base = _cell("S-both.txt", BASE_CELLS_RENAMED)
        if base is None:
            self.skipTest("SKIP NO-CELLS: the re-taken pre-edit boot is not filed")
        self.assertEqual(derived_shift_pages(fresh, base), (2, []))
        # this kept cell ended by its ceiling and holds no BOX-POOL line (board :10996): the only entry left is that one; the module, the 17 frames and the free-frame count all moved by the derived two pages
        self.assertEqual([p for p in size_shift(fresh, base, 2)], ["BOX-POOL's two counts did not move down by exactly the derived 2 pages"])
        one = size_shift(fresh, base, 1)
        self.assertTrue(any("the module's load address moved by 0x2000, expected the derived 0x1000" in p for p in one), "the file bytes' one page does not give the move: the module reds")
        self.assertGreater(len([p for p in one if "moved by 0x2000, expected 0x1000" in p]), 1, "and so do the frames")
        sizes = [int(re.search(r"^# body-bytes (\d+)$", t, flags=re.M).group(1)) for t in (fresh, base)]
        self.assertEqual(pages_of(sizes[0]) - pages_of(sizes[1]), 1, "the old derivation read one page from the same two cells")


class TestThePostRebaseDeltaOfEnclosureC(unittest.TestCase):
    """AWIG-RENAME-BULK (a base-pin re-point plus an ADDITION): `every other body file is the base` compares src/awigos/body/enclosure.c with the base text WITH
    the one deliberate g_gate_script hunk applied (rebase_pin.with_post_rebase_delta). The D2 and the plants of that transform, host-only."""
    REL = "src/awigos/body/enclosure.c"

    def _base(self):
        if not _GIT_OK:
            self.skipTest("SKIP NO-GIT: compares against the base commit")
        return _git_show(self.REL)

    def test_D2_the_base_with_the_hunk_applied_is_the_current_file_byte_for_byte(self):
        base = self._base()
        cur = pin_family.beside(_read(os.path.join(ROOT, self.REL)), "sh1_p5t")      # AWIG-SH1 P5T: enclosure.c beside the part's own mark (two marked lines in floor3_interp_run), the mend named in the close
        exp = rebase_pin.with_post_rebase_delta(self.REL, base)
        self.assertNotEqual(exp, base, "the hunk is applied")
        self.assertEqual(hashlib.sha256(exp.encode("utf-8")).hexdigest(), hashlib.sha256(cur.encode("utf-8")).hexdigest())
        self.assertEqual(exp, cur)

    def test_PLANT_a_second_differing_hunk_in_enclosure_c_still_reds(self):
        base = self._base()
        cur = _read(os.path.join(ROOT, self.REL))
        exp = rebase_pin.with_post_rebase_delta(self.REL, base)
        self.assertNotEqual(cur + "/* a second hunk */\n", exp)
        self.assertNotEqual(cur.replace("\n", "\n/* a line with no mark */\n", 1), exp)
        self.assertNotEqual(cur.replace("static const char g_gate_script[]", "static const char g_gate_script2[]", 1), exp)

    def test_PLANT_any_other_body_file_is_returned_as_the_base_so_a_difference_still_reds(self):
        base = self._base()
        for rel in ("src/awigos/body/kmain.c", "src/awigos/body/vmx.c", "src/awigos/kernel/attestation.py"):
            text = _git_show(rel)
            self.assertEqual(rebase_pin.with_post_rebase_delta(rel, text), text, rel + ": no hunk is applied to a file the delta does not name")
            self.assertNotEqual(text + "\n/* x */\n", rebase_pin.with_post_rebase_delta(rel, text), rel)

    def test_PLANT_a_moved_base_refuses_instead_of_matching(self):
        base = self._base()
        cur = _read(os.path.join(ROOT, self.REL))
        with self.assertRaises(AssertionError):
            rebase_pin.with_post_rebase_delta(self.REL, cur)         # the hunk's OLD text is not in the current file: not found once
        with self.assertRaises(AssertionError):
            rebase_pin.with_post_rebase_delta(self.REL, base + rebase_pin._ENC_OLD_1)      # the OLD text found twice


class TestThePremiseOfTheNoLineScenario(unittest.TestCase):
    def test_no_xhci_or_nvme_in_any_filed_lab_cell_has_a_line_byte_outside_8_to_15_and_the_reader_can_see_an_0xff(self):
        tally, ide_ff = line_byte_census(os.path.join(ROOT, "planning", "evidence"))
        self.assertGreater(ide_ff, 0, "CONTROL: the reader sees the IDE function's 0xff, so an 0xff on a presented device would be seen")
        self.assertGreaterEqual(sum(tally.values()), 100)
        self.assertEqual([(k, n) for k, n in tally.items() if not 0x08 <= int(k[1], 16) <= 0x0F], [])
        self.assertEqual(sorted({k[1] for k in tally}), ["0x0a", "0x0b"], "the lab presents its controllers on lines 10 and 11")
        planted = dict(tally)
        planted[("xhci", "0xff")] = 1
        self.assertNotEqual([(k, n) for k, n in planted.items() if not 0x08 <= int(k[1], 16) <= 0x0F], [], "the check can fail")


# ============================================================================================
# GUEST: FRESH BOOTS (the P3m1 and P3j drivers hold the guest lock and their own pidfile; the caller holds BOTH host locks and the 1.5 GiB floor)
# ============================================================================================
_LAB = "SCENARIO_P3M4B_SELF_IRQ"
_BOTH = "SCENARIO_P3M4B_SELF_IRQ -DSCENARIO_P3M4B_NO_LINE"
_IDLEB = "SCENARIO_P3M4B_SELF_IRQ -DSCENARIO_P3M4B_SELF_IRQ_IDLE -DSCENARIO_P3M4B_NO_LINE"
_CACHE = {}


def stage_boot(tag, shape, plant):
    if tag not in _CACHE:
        b = p3m1.boot_stage(tag, shape, p3m1.ceiling(), plant)
        _CACHE[tag] = with_body(with_header(tag, b), b["body"], booted_image_bytes(plant), booted_image_end(plant))      # the image this boot used, named and MEASURED: its size, and its end read from its own loader header (the size-shift clause reads the end)
    return _CACHE[tag]


def tiny_boot(tag, plant, wait_s=60):
    if tag not in _CACHE:
        d = p3j._driver()
        p3m1.p3l._host_mem_wait()
        out = d._build("p" + re.sub(r"\W+", "_", plant.lower()) if plant else "plain", plant)
        b = d._boot(out, [p3j._tiny_module("U")], tag, wait_s=wait_s, end_re="BODY-HALT|BOX: FAIL|BOX: none", extra="-device qemu-xhci")
        _CACHE[tag] = with_header(tag, b)
    return _CACHE[tag]


def tearDownModule():
    try:
        p3m1.tearDownModule()
    finally:
        p3j.tearDownModule()


class TestGuestCells(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p3m1._require_guest()

    def test_a2_i_the_unarmed_cell_is_the_pre_edit_boot_beside_the_clock_and_the_counters(self):
        base = _cell("S-both.txt", BASE_CELLS_RENAMED)
        if base is None:
            self.skipTest("SKIP NO-CELLS: the pre-edit boot is not filed")
        s = stage_boot("m4b-g-unarmed", "both", "")
        # AWIG-RENAME-BULK: the re-taken cell is a boot of the renamed rebase tree, which already carries C9-P3m4c's one printed word on the 0x1B row (`write:shadow`); the pre-edit boot this unit's
        # comparison was written against printed `write:not-named` there. unarmed_problems sets the run side's one word back to the pre-edit word; the same ONE row of the base is set back here
        # (only that row: TestFiledCells.test_the_renamed_base_is_set_back_on_the_one_row_only shows it changes no other line), so both sides read as the pre-edit boot did and every other word of every other line still has to be equal.
        base = _p3m4c_word_base(base)
        # board :7632 / fence addendum :7700: the fresh boot's image may be larger than the pre-edit base's (a later unit's edit grew it): the shift is DERIVED from the two images' byte sizes, never declared
        self.assertEqual(unarmed_problems(s, base, sizes=True), [])

    def test_a2_ii_the_self_interrupt_cell_with_the_line_wired(self):
        self.assertEqual(wired_cell_problems(stage_boot("m4b-g-self", "both", _LAB)), [])

    def test_a2_iii_the_no_line_cell_serves_every_exit_and_the_box_does_not_end_the_guest(self):
        s = stage_boot("m4b-g-noline", "nodisk", _BOTH)
        self.assertEqual(noline_cell_problems(s), [])
        self.assertEqual(noline_sectors_clause_problems(s), [])

    def test_a2_iii_the_plant_that_restores_the_exit_rule_ends_the_cell_at_the_first_exit(self):
        self.assertEqual(plant_exit_problems(stage_boot("m4b-g-plant-exit", "nodisk", "PLANT_P3M4B_NO_LINE_REFUSES -D" + _BOTH)), [])

    def test_f1_the_refusal_path_on_a_real_boot(self):
        self.assertEqual(refuse_cell_problems(stage_boot("m4b-g-refuse", "both", "PLANT_P3M4B_READ_LINT0_MASKED -D" + _LAB)), [])

    def test_f3_the_idle_is_served_and_the_plant_ends_it_at_the_idle(self):
        self.assertEqual(idle_cell_problems(tiny_boot("m4b-g-idle", _IDLEB)), [])
        self.assertEqual(idle_plant_problems(tiny_boot("m4b-g-idle-plant", "PLANT_P3M4B_IDLE_NOT_WIDENED -D" + _IDLEB)), [])
        self.assertEqual(idle_bare_problems(tiny_boot("m4b-g-idle-bare", "SCENARIO_P3M4B_NO_LINE")), [])


if __name__ == "__main__":
    unittest.main()
