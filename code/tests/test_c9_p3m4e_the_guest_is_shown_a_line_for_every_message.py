# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. Vocabulary is OS-architecture (a freestanding body hosting a stock guest that expects a legacy
# level-triggered interrupt line: for every message-signalled interrupt the host receives from a switched device the body raises its virtual 8259 line once, gives the guest's copy of the
# device header a line byte when the real one names none, and keeps the host's own legacy line closed for a device it has switched). NON-GOAL: no offensive capability. Validate by
# building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3m4e — THE GUEST IS SHOWN A LINE FOR EVERY MESSAGE THE HOST RECEIVES (the fourth and last unit of the C9-P3m4 build; plan planning/exec/C9-P3m4e-THE-GUEST-IS-SHOWN-A-LINE-FOR-EVERY-MESSAGE-THE-HOST-RECEIVES.md).

  TestSourceShape         host: the edit is in vmx.c only; beside the unit's marked regions and lines vmx.c is the base (no line replaced or removed); the marked call sites; the unit writes no device
                          register; no scenario flag or plant is in the product build; the static state is one pointer and the guard (.data+.bss 512) and the stack stand; each check shown to red on a plant.
  TestPureChoice         host: the PURE span (the choice of the one virtual line) compiled with the host's compiler and driven over crafted inputs (the lab, the no-line machine, the mixed machine, a
                          taken candidate) beside four mutated spans that each red.
  TestTheCellCheckers    host: the cell checkers over model serials and mutated copies (each equality, the header byte, the closed legacy line, the writes comparison, the plants' outcomes).
  TestFiledCells         host: the cells filed in the unit's evidence folder, read by those checkers.
  TestTheLendIsGivenBack host: the lend of the legacy decision to the admission rule is restored BY FIELD (wired, line, the derived wline): the lend and give-back statements CUT OUT of vmx.c and compiled by the
                          host's compiler, driven over every pre-state; the filed cells' printed wired and line after the give-back (wired and unwired shapes); seven plants that leave it lent, and doctored serials.
  TestIrq0L4TiesToTheUnitsInjectedCount
                          host: IRQ0-L4's printed count + its first-injection row = the unit's printed injected + the guest's own line-4 count, three printed fields of one boot, over the filed flagged cells; doctored serials red it.
  TestTheNvmeCellsUsbShareIsOfItsOwnBoot
                          host: the switch-over unit's live nvme cell takes its USB share from the f-nvme boot ALONE (mtr :7757): the old form (a share given from another boot) reds a share perturbed by one, the same-boot form
                          does not; a relation broken within the boot reds the same-boot form; the live test's source carries no figure of another boot.
  TestGuestCells         guest-gated: fresh boots (both locks, one at a time, the floor) of the unflagged twin pair, the combined cell, the no-line cell, the mixed cell and the header plant; the IRQ0-L4 tie and the
                          lend's printed fields are read on those same fresh boots (no boot is added).
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3m4e_the_guest_is_shown_a_line_for_every_message -v
(binding read for the suite census: vmx.c)
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)
import pin_family  # noqa: E402  (C9-MAINT-44: the family pin's one cut)
import test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line as m4b  # noqa: E402  (its helpers: the preprocessor, the comment cut, the refused-row reader, the derived shift)
import test_c9_p3m4d_a_device_is_switched_over_and_put_back as m4d  # noqa: E402  (its cell machinery and its unflagged comparison)
import test_c9_p3m1_the_box_presents_the_controller_and_the_disk as p3m1  # noqa: E402
import test_c9_p3c_clock_served_to_a_boxed_guest as p3c  # noqa: E402  (a3b_static_verdict: the .data+.bss guard)
EVD = os.path.join(ROOT, "planning", "evidence")
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
BODY = os.path.join(ROOT, "src", "awigos", "body")
BUILD_SH = os.path.join(BODY, "build.sh")
# AWIG-RENAME-BULK: BASE_COMMIT is the tree the renamed source began from (the equality pins compare with it); HIST_COMMIT is the HEAD at the dispatch (board C9-P3m4e DISPATCHED
# line; vmx.c c3487a53... there), the pre-unit tree of the FLAT folder layout: the host builds of the base (the .bss and stack-frame deltas) archive it and build its own folders
BASE_COMMIT = rebase_pin.REBASE_COMMIT
HIST_COMMIT = "08e15c2638838969c5527d57f3140dd0ab1ab899"
EVC = os.path.join(EVD, "C9-P3m4e-THE-GUEST-IS-SHOWN-A-LINE-FOR-EVERY-MESSAGE-THE-HOST-RECEIVES")
CELLS = os.path.join(EVC, "cells")
EXPECTED_MARKED_LINES = 10      # the ten single marked lines of the hooks and the call sites (the two regions are counted apart)


def _read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)
_REGION = re.compile(r"/\* C9-P3m4e BEGIN.*?/\* C9-P3m4e END \*/\n\n", re.S)


def beside_p3m4e(src):
    """a source without the C9-P3m4e regions (and the blank line after each) and without any line that carries the C9-P3m4e mark. The unit REPLACES no base line, so nothing is dropped from the base side."""
    return pin_family.beside(src, "C9-P3m4e")      # the family's one cut (tests/pin_family.py); the last mark of the family


def _no_comments(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def regions(text):
    return [m.group(0) for m in _REGION.finditer(text)]


def marked_lines(text):
    """the code lines that carry the mark, outside the two regions."""
    cut = _REGION.sub("", text)
    return [ln.strip() for ln in cut.split("\n") if "C9-P3m4e" in ln and not ln.lstrip().startswith(("*", "/*"))]


def function_body(text, head):
    i = text.index(head)
    j = text.index("\n}\n", i)
    return text[i:j + 3]


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.pp = m4b.pp_text("src/awigos/body/vmx.c")
        cls.pp_lab = m4b.pp_text("src/awigos/body/vmx.c", ("SCENARIO_P3M4D_SWITCH",))


    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_beside_the_marked_regions_and_lines_vmx_c_is_the_base_and_the_unit_removes_no_line(self):
        base = _git_show("src/awigos/body/vmx.c")
        self.assertEqual(beside_p3m4e(self.vmx), beside_p3m4e(base))
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", BASE_COMMIT, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        removed = [ln for ln in r.stdout.decode().splitlines() if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "the unit adds lines and removes none: no replaced base line to name")
        # the cut has teeth: a changed base line, a removed base line and an edit under a foreign mark each red it
        for name, planted in (("a base line changed", self.vmx.replace("L->dv.injected++;", "L->dv.injected += 2;", 1)),
                              ("a base line removed", self.vmx.replace("    L->injected = 1;\n", "", 1)),
                              ("an edit under a foreign mark", self.vmx.replace("    p3m4e_collect(L);                                                           /* C9-P3m4e */\n",
                                                                               "    p3m4e_collect(L);                                                           /* C9-P3m4z */\n", 1))):
            self.assertNotEqual(planted, self.vmx, name)
            self.assertNotEqual(beside_p3m4e(planted), beside_p3m4e(base), name)

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_struct_lnx_gains_no_member(self):
        base = era_base.base_text(HIST_COMMIT, "src/awigos/body/vmx.c")      # AWIG-RENAME-BULK: the pre-unit commit, a historical sample
        body = lambda t: t[t.index("struct lnx {"):t.index("\n};\n", t.index("struct lnx {"))]
        self.assertEqual(body(self.vmx), body(base))
        self.assertNotEqual(body(self.vmx.replace("    uint8_t stamped;", "    uint8_t extra_member;\n    uint8_t stamped;", 1)), body(base))

    def test_the_marked_regions_are_two_and_the_marked_single_lines_are_the_ten_call_sites(self):
        self.assertEqual(len(re.findall(r"/\* C9-P3m4e BEGIN", self.vmx)), 2)
        self.assertEqual(len(regions(self.vmx)), 2)
        lines = marked_lines(self.vmx)
        self.assertEqual(len(lines), EXPECTED_MARKED_LINES, lines)
        for w in ("p3m4e_collect(L);", "p3m4e_injected(pi, line);", "if (!in) { p3m4e_pic_wrote(L, isr_m0, isr_s0); }", "p3m4e_idle(L);", "struct p3m4e_vl p3m4e_st;",
                  "for (uint32_t i = 0; i < sizeof(p3m4e_st); i++) { ((uint8_t *)&p3m4e_st)[i] = 0; }", "uint32_t p3m4e_lent = p3m4e_lend(L);", "p3m4e_decide(L, &p3m4e_st, p3m4e_lent);",
                  "if (lnx) { p3m4e_open(&p3m4e_st); }", "p3m4e_final(L);"):
            self.assertEqual(sum(1 for ln in lines if ln.startswith(w)), 1, w)
        # no code line of the unit names another unit's mark (the other units count THEIR marked lines, and a name here would be counted there)
        for ln in lines:
            for other in ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d"):
                self.assertNotIn(other, ln)
        # a third region, and an eleventh single line, each red the counts
        self.assertNotEqual(len(regions(self.vmx + "/* C9-P3m4e BEGIN x */\n/* C9-P3m4e END */\n\n")), 2)
        eleven = self.vmx.replace("    p3m4e_collect(L);                                                           /* C9-P3m4e */\n",
                                  "    p3m4e_collect(L);                                                           /* C9-P3m4e */\n    int x_; /* C9-P3m4e */\n", 1)
        self.assertNotEqual(eleven, self.vmx)
        self.assertEqual(len(marked_lines(eleven)), EXPECTED_MARKED_LINES + 1)

    def test_the_call_sites_stand_where_the_unit_needs_them(self):
        v = self.vmx
        dl = function_body(v, "static int lnx_deliver(struct lnx *L, uint32_t reason) {")
        self.assertTrue(dl.startswith("static int lnx_deliver(struct lnx *L, uint32_t reason) {\n    p3m4e_collect(L);"), "the raises are made before the pick")
        inj = function_body(v, "static void lnx_inject(struct lnx *L, uint32_t reason) {")
        self.assertLess(inj.index("pic_ack(L, pi, line);"), inj.index("p3m4e_injected(pi, line);"))
        self.assertIn("L->dv.injected++; }\n    p3m4e_injected(pi, line);", inj)
        idle = function_body(v, "static int lnx_idle(struct lnx *L) {")
        self.assertLess(idle.index("p3m4e_idle(L);"), idle.index("dvx_poll(L);"))
        self.assertLess(idle.index("p3m4e_idle(L);"), idle.index("if (pic_pick(L) >= 0) { break; }"))
        # the slip of this unit's first tree, kept as a probe: the idle wait's own pair stays contiguous (the idle module pins it), the hook stands ABOVE the clock read
        self.assertIn("uint64_t now = vnow(L);\n        ch0_poll(L, now);", idle)
        self.assertLess(idle.index("p3m4e_idle(L);"), idle.index("uint64_t now = vnow(L);"))
        slipped = v.replace("        p3m4e_idle(L);                                /* C9-P3m4e */\n        uint64_t now = vnow(L);\n", "        uint64_t now = vnow(L);\n        p3m4e_idle(L);                                /* C9-P3m4e */\n", 1)
        self.assertNotEqual(slipped, v)
        self.assertNotIn("uint64_t now = vnow(L);\n        ch0_poll(L, now);", function_body(slipped, "static int lnx_idle(struct lnx *L) {"))
        i, j, k, l = (v.index(s) for s in ("p3m4e_lend(L);", "        pcx_present_second(L);", "p3m4e_decide(L, &p3m4e_st, p3m4e_lent);", "if (lnx) { p3m4e_open(&p3m4e_st); }"))
        self.assertLess(v.index("        dvx_wire(L);"), i)
        self.assertLess(i, j)
        self.assertLess(j, k)
        self.assertLess(k, v.index("if (lnx) { dvx_open(LNX()); }"), "the line is decided before the host's line is opened")
        self.assertLess(v.index("if (lnx) { p3m4d_open(LNX()); }"), l, "the service is turned on after the switch-over's writes")
        self.assertLess(v.index("P3M4C_FINAL();"), v.index("p3m4e_final(L);"))
        self.assertLess(v.index("p3m4e_final(L);"), v.index('serial_puts("BOX-VT: ledger=")'))
        # the planted orders each red the order checks: the decision before the admission, and the open before the switch-over
        planted = v.replace("p3m4e_decide(L, &p3m4e_st, p3m4e_lent);  /* C9-P3m4e */\n", "", 1).replace("uint32_t p3m4e_lent = p3m4e_lend(L);     /* C9-P3m4e */\n",
                                                                                                      "uint32_t p3m4e_lent = p3m4e_lend(L);     /* C9-P3m4e */\np3m4e_decide(L, &p3m4e_st, p3m4e_lent);\n", 1)
        self.assertNotEqual(planted, v)
        self.assertGreater(planted.index("p3m4e_decide(L, &p3m4e_st, p3m4e_lent);"), 0)
        self.assertLess(planted.index("p3m4e_decide(L, &p3m4e_st, p3m4e_lent);"), planted.index("        pcx_present_second(L);"))

    def test_the_unit_writes_no_device_register_and_reads_one_header_byte(self):
        late = regions(self.vmx)[1]
        code = _no_comments(late)
        for banned in (r"\bpcx_outl\b", r"\bp3m4d_outw\b", r"\bvx_out[bwl]?\b", r"\boutb\b", r"\boutw\b", r"\boutl\b", r"\bvx_wrmsr\b", r"\bp3m4d_wr\b", r"\bvmm_map_device\b", r"\bfr_new\b", r"\bpmm_alloc\b", r"\*\s*\(\s*volatile"):
            self.assertIsNone(re.search(banned, code), banned)
        self.assertEqual(len(re.findall(r"\bpcx_cr\(", code)), 1, "the one read of the real configuration space")
        self.assertIn("pcx_cr(L->pcn.dev, L->pcn.fn, 0x3Cu)", code)
        # the guest-facing byte is the box's SHADOW header: the only stores into a header are into x[i]->cx[0x3C] (the lab stand-in and the line)
        self.assertEqual(len(re.findall(r"cx\[0x3C\]\s*=(?!=)", code)), 2, "the lab stand-in and the line")
        self.assertEqual(len(re.findall(r"\bcx\[", code)), 4, "the header is read at two more places (the real byte, the byte shown)")
        # planted: a port write added to the region reds the check
        planted = _no_comments(late.replace("    L->dv.wired = 1; L->dv.line =", "    pcx_outl(0xCFC, 0);\n    L->dv.wired = 1; L->dv.line =", 1))
        self.assertIsNotNone(re.search(r"\bpcx_outl\b", planted))

    def test_neither_a_scenario_flag_nor_a_plant_is_in_the_product_build(self):
        with open(BUILD_SH) as f:
            self.assertNotIn("P3M4E", f.read())
        for flag in ("PLANT_P3M4E_LEVEL_RESIDUAL", "PLANT_P3M4E_FOLD", "PLANT_P3M4E_HEADER_KEPT", "PLANT_P3M4E_LEGACY_OPEN"):
            self.assertIn(flag, self.vmx, flag)
            self.assertNotIn(flag, self.pp)
        self.assertIn("SCENARIO_P3M4B_NO_LINE", self.vmx)
        self.assertNotIn("cx[0x3C] = 0xFFu", self.pp, "the lab's stand-in is not in the product build")
        pp_nl = m4b.pp_text("src/awigos/body/vmx.c", ("SCENARIO_P3M4B_NO_LINE",))
        self.assertIn("cx[0x3C] = 0xFFu", pp_nl)
        # each plant changes the preprocessed lab text, in the place it names
        for flag, needle in (("PLANT_P3M4E_LEVEL_RESIDUAL", "v->withheld++; continue;"), ("PLANT_P3M4E_FOLD", "v->held = 1;"),
                             ("PLANT_P3M4E_HEADER_KEPT", "cx[0x3C] = (uint8_t)line"), ("PLANT_P3M4E_LEGACY_OPEN", "L->dv.why = \"every presented function")):
            on, off = m4b.pp_text("src/awigos/body/vmx.c", ("SCENARIO_P3M4D_SWITCH", flag)), self.pp_lab
            self.assertNotEqual(on, off, flag)
            self.assertEqual(needle in on, flag in ("PLANT_P3M4E_LEVEL_RESIDUAL", "PLANT_P3M4E_FOLD"), flag)
            self.assertEqual(needle in off, flag not in ("PLANT_P3M4E_LEVEL_RESIDUAL", "PLANT_P3M4E_FOLD"), flag)

    def test_the_product_build_has_no_state_but_one_pointer_and_the_unit_is_silent_unarmed(self):
        late = regions(self.vmx)[1]
        statics = re.findall(r"^static\s+(?:struct\s+\w+|uint\d+_t|int)\s+\*?\s*(g_p3m4e\w*)\s*[;=]", "".join(regions(self.vmx)), re.M)
        self.assertEqual(statics, ["g_p3m4e_st"])
        for name in ("p3m4e_collect", "p3m4e_injected", "p3m4e_pic_wrote", "p3m4e_idle", "p3m4e_final"):
            body = function_body(late, "static void %s(" % name)
            self.assertRegex(body, r"if \(!(?:g_p3m4e_st|v)\) \{ return; \}|if \(v && pi && ", name)       # unarmed, each returns at (or is gated by) its first test
        self.assertRegex(function_body(late, "static void p3m4e_open("), r"if \(!g_p3m4d_on \|\| !v->nsw \|\| !g_p3m4d_nsw\) \{ return; \}")
        self.assertRegex(function_body(late, "static uint32_t p3m4e_lend("), r"if \(!g_p3m4d_on ")
        self.assertRegex(function_body(late, "static void p3m4e_decide("), r"if \(!g_p3m4d_on\) \{ return; \}")


# ============================================================================================
# HOST: THE STATIC GUARD AND THE STACK, MEASURED ON A HOST BUILD OF THE WORKING TREE AND OF THE BASE (build.sh writes only into the folders below)
# ============================================================================================
def _body_dir(srcroot):
    """AWIG-RENAME-BULK: the body's folder inside a source root: the packaged src/awigos/body, or src/body for an archive of an old (flat-layout) commit."""
    pkg = os.path.join(srcroot, "src", "awigos", "body")
    return pkg if os.path.isdir(pkg) else os.path.join(srcroot, "src", "body")


def _build_vmx_o(srcroot, tag):
    out = tempfile.mkdtemp(prefix="p3m4e-build-%s-" % tag)
    body = _body_dir(srcroot)
    r = subprocess.run(["bash", os.path.join(body, "build.sh"), body, out, ""], capture_output=True, timeout=600, cwd=srcroot)
    if r.returncode != 0:
        return None, out, r.stderr.decode(errors="replace")[-2000:]
    return os.path.join(out, "vmx.o"), out, ""


def _frame_of(vmx_o, fn="box_run"):
    dis = subprocess.run(["objdump", "-d", "--no-show-raw-insn", vmx_o], capture_output=True, timeout=120).stdout.decode()
    m = re.search(r"<%s>:\n(?:.*\n)*?\s+[0-9a-f]+:\s+sub\s+\$0x([0-9a-f]+),%%rsp" % fn, dis)
    return int(m.group(1), 16) if m else None


class TestStaticGuardAndStack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("objdump") and shutil.which("size") and shutil.which("nm") and _GIT_OK):
            raise unittest.SkipTest("SKIP NO-TOOLS: a host compiler, binutils and the base commit are needed")
        cls.dirs = []
        cls.vmx_o, d, err = _build_vmx_o(ROOT, "tree")
        cls.dirs.append(d)
        cls.err = err
        base = tempfile.mkdtemp(prefix="p3m4e-base-")
        cls.dirs.append(base)
        ar = subprocess.run("git -C %s archive %s src | tar -x -C %s" % (ROOT, HIST_COMMIT, base), shell=True, capture_output=True, timeout=120)
        cls.base_o, d2, err2 = _build_vmx_o(base, "base") if ar.returncode == 0 else (None, base, "archive failed")
        cls.dirs.append(d2)

    @classmethod
    def tearDownClass(cls):
        for d in cls.dirs:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_static_guard_stands_and_the_unit_adds_eight_bytes_at_most(self):
        self.assertIsNotNone(self.vmx_o, self.err)
        nm = subprocess.run(["nm", "-S", self.vmx_o], capture_output=True).stdout.decode()
        size = subprocess.run(["size", self.vmx_o], capture_output=True).stdout.decode()
        hdr = subprocess.run(["objdump", "-h", self.vmx_o], capture_output=True).stdout.decode()
        self.assertEqual(p3c.a3b_static_verdict(nm, size, hdr), (True, "ok"))
        bss = int(re.search(r"^\s*\d+\s+\d+\s+(\d+)\s+\d+", size, re.M).group(1))
        self.assertLessEqual(bss, p3c.STATIC_STATE_MAX)
        self.assertIsNotNone(self.base_o)
        base_size = subprocess.run(["size", self.base_o], capture_output=True).stdout.decode()
        base_bss = int(re.search(r"^\s*\d+\s+\d+\s+(\d+)\s+\d+", base_size, re.M).group(1))
        self.assertLessEqual(bss - base_bss, 8, ".bss grew by more than the one pointer")
        statics = [ln for ln in nm.splitlines() if re.search(r"\sg_p3m4e", ln)]
        self.assertEqual(len(statics), 1, statics)
        self.assertTrue(statics[0].split()[1] == "0000000000000008", statics)

    def test_the_stack_frame_of_the_box_stays_small_beside_the_base(self):
        a, b = _frame_of(self.vmx_o), _frame_of(self.base_o)
        self.assertIsNotNone(a)
        self.assertIsNotNone(b)
        self.assertLess(a - b, 256, "box_run's frame grew by %d bytes" % (a - b))
        self.assertLess(a, 4096, "box_run's frame is a quarter of the 16 KiB boot stack at most")

    def test_the_checks_can_fail(self):
        # a frame reader that cannot find a function says so, and a bigger frame reds the bound
        self.assertIsNone(_frame_of(self.vmx_o, "no_such_function_here"))
        self.assertFalse(4096 - 100 < 256)
        nm = subprocess.run(["nm", "-S", self.vmx_o], capture_output=True).stdout.decode()
        size = subprocess.run(["size", self.vmx_o], capture_output=True).stdout.decode()
        hdr = subprocess.run(["objdump", "-h", self.vmx_o], capture_output=True).stdout.decode()
        fat = re.sub(r"(\n\s*\d+\s+\d+\s+)(\d+)(\s)", lambda m: m.group(1) + "600" + m.group(3), size, count=1)
        self.assertFalse(p3c.a3b_static_verdict(nm, fat, hdr)[0])


# ============================================================================================
# HOST: THE PURE CHOICE OF THE ONE VIRTUAL LINE, COMPILED WITH THE HOST'S COMPILER AND DRIVEN OVER CRAFTED INPUTS
# ============================================================================================
def pure_span(text=None):
    src = text if text is not None else _read(VMX_C)
    i = src.index("/* P3M4E-PURE:BEGIN")
    j = src.index("/* P3M4E-PURE:END */") + len("/* P3M4E-PURE:END */")
    return src[i:j]


# name: (present, sw, real, wired, wline, expected line): written here from the plan's rule, not from the code
CASES = (
    ("lab-all-switched-wired", (1, 1), (1, 1), (11, 11), 1, 11, 11),                  # the lab: both functions carry 11, the legacy line is 11: kept
    ("lab-usb-alone-wired", (1, 0), (1, 0), (11, 0), 1, 11, 11),
    ("no-line-both", (1, 1), (1, 1), (255, 255), 0, 0, 11),                           # the HP's case: the byte 0xff, no legacy line: the first free of 11, 10, 9
    ("no-line-one-function", (1, 0), (1, 0), (255, 0), 0, 0, 11),
    ("no-line-absent-second-ignored", (1, 0), (1, 0), (255, 11), 0, 0, 11),           # a function that is not presented does not take a line
    ("real-names-another-line-kept", (1, 1), (1, 1), (10, 11), 1, 11, 10),            # all switched: the first switched function's real byte is kept
    ("real-eight-kept", (1, 0), (1, 0), (8, 0), 0, 0, 8),
    ("real-fifteen-kept", (1, 0), (1, 0), (15, 0), 0, 0, 15),
    ("real-seven-is-no-slave-line", (1, 0), (1, 0), (7, 0), 0, 0, 11),
    ("real-sixteen-is-no-slave-line", (1, 0), (1, 0), (16, 0), 0, 0, 11),
    ("mixed-second-switched-first-legacy", (1, 1), (0, 1), (11, 11), 1, 11, 11),      # the legacy line stays open for the first: the ONE line is the wired one
    ("mixed-wired-differs-from-the-switched-real", (1, 1), (0, 1), (11, 10), 1, 11, 11),
    ("mixed-unwired-legacy-function-holds-11", (1, 1), (0, 1), (11, 255), 0, 0, 10),   # edge-triggered legacy function on 11: not free
    ("two-candidates-taken", (1, 1), (0, 0), (11, 10), 0, 0, 9),                       # both unswitched functions hold 11 and 10: the third
)
_DRIVER = r"""
#include <stdint.h>
#include <stdio.h>
%(SPAN)s
int main(void) {
    static const struct { const char *n; uint8_t p[2], s[2], r[2]; uint32_t wired, wline; } c[] = {
%(ROWS)s
    };
    for (unsigned k = 0; k < sizeof c / sizeof c[0]; k++) {
        printf("LINE %%s %%u\n", c[k].n, (unsigned)p3m4e_pick_line(c[k].p, c[k].s, c[k].r, c[k].wired, c[k].wline));
    }
    return 0;
}
"""


def run_pure(span=None):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    rows = ",\n".join('        { "%s", { %d, %d }, { %d, %d }, { %d, %d }, %d, %d }' % (n, p[0], p[1], s[0], s[1], r[0], r[1], w, wl) for n, p, s, r, w, wl, _x in CASES)
    d = tempfile.mkdtemp(prefix="p3m4e-pure-")
    try:
        src = os.path.join(d, "t.c")
        with open(src, "w") as f:
            f.write(_DRIVER % {"SPAN": span if span is not None else pure_span(), "ROWS": rows})
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-Wextra", "-Werror", "-std=gnu11", src, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            return "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        return subprocess.run([exe], capture_output=True, timeout=60).stdout.decode()
    finally:
        shutil.rmtree(d, ignore_errors=True)


def pure_problems(out):
    if out is None:
        return ["no host compiler"]
    if out.startswith("COMPILE-FAIL"):
        return [out]
    got = {m.group(1): int(m.group(2)) for m in re.finditer(r"^LINE (\S+) (\d+)$", out, re.M)}
    return ["%s: line %s, expected %d" % (n, got.get(n), want) for n, _p, _s, _r, _w, _wl, want in CASES if got.get(n) != want]


class TestPureChoice(unittest.TestCase):
    def test_the_span_is_the_rules_on_every_crafted_input(self):
        self.assertEqual(pure_problems(run_pure()), [])

    def test_the_span_has_no_body_symbol_and_no_memory_access(self):
        code = _no_comments(pure_span())
        for banned in ("serial_", "vx_", "pcx_", "L->", "g_", "box.", "volatile", "__asm__", "row_add", "struct lnx"):
            self.assertNotIn(banned, code)

    def test_four_mutated_spans_each_red_the_cases(self):
        span = pure_span()
        for name, old, new in (
                ("the candidates reversed", "{ 11u, 10u, 9u }", "{ 9u, 10u, 11u }"),
                ("a taken candidate not skipped", "if (!taken) { return cand[c]; }", "if (1) { return cand[c]; }"),
                ("the wired line not shared", "if (wired && !all_sw) { return wline; }", "if (0) { return wline; }"),
                ("the real byte not kept", "real[i] >= 8u && real[i] <= 15u", "real[i] > 15u"),
                ("an absent function takes a line", "if (present[i] && !sw[i] && real[i] == cand[c])", "if (!sw[i] && real[i] == cand[c])"),
                ("the range of a slave line widened", "real[i] >= 8u && real[i] <= 15u", "real[i] >= 8u && real[i] <= 16u")):
            self.assertEqual(span.count(old), 1, name)
            bad = pure_problems(run_pure(span.replace(old, new)))
            self.assertNotEqual(bad, [], "not red: " + name)


# ============================================================================================
# THE CELLS: the lab shapes of the plan (rule 18), their flags, and the driver. Every boot is one cell; the caller holds BOTH host locks and the floor is read again before each boot.
# ============================================================================================
FLAG = "SCENARIO_P3M4D_SWITCH -DP3M4D_STOP_SECS=200"              # the switch-over armed in the lab build; the lab's stop rule after 200 s of the host's TSC (a stall ends there, a run that completes never reaches it)
NOLINE = " -DSCENARIO_P3M4B_NO_LINE"                              # the controller's interrupt-line byte read as 0xff (the HP's own), the unit's stand-in
CELL_DEFS = {   # name: (shape, build fault word list, word on the guest command line, ceiling seconds)
    "b-both": ("both", "", False, 200), "b-nodisk": ("nodisk", "", False, 200),                  # the pre-edit twin: built from `git archive` of BASE_COMMIT (P3M4E_TREE)
    "u-both": ("both", "", False, 200), "u-both2": ("both", "", False, 200), "u-nodisk": ("nodisk", "", False, 200),
    "e-msi": ("msi", FLAG, False, 330), "e-msix": ("nodisk", FLAG, False, 330), "e-nvme": ("both", FLAG, False, 330), "e-gig": ("gig", FLAG, False, 330),
    "e-word": ("both", "", True, 330),                            # the PRODUCT build with the word on the command line
    "e-noline": ("both", FLAG + NOLINE, False, 330), "e-noline-msix": ("nodisk", FLAG + NOLINE, False, 330),
    "e-mixed": ("both", FLAG + " -DSCENARIO_P3M4D_BIR4", False, 330),
    "p-level": ("both", "PLANT_P3M4E_LEVEL_RESIDUAL -D" + FLAG, False, 330), "p-fold": ("both", "PLANT_P3M4E_FOLD -D" + FLAG, False, 330),
    "p-hdr": ("both", "PLANT_P3M4E_HEADER_KEPT -D" + FLAG + NOLINE, False, 330), "p-legacy": ("both", "PLANT_P3M4E_LEGACY_OPEN -D" + FLAG, False, 330),
}
_MODS = {}
WD = p3m1.WD


def run_cell(name, outdir):
    """one cell: the body built with the cell's flags (cached), the stage's module (with the word on the command line for the word cell), the boot with the monitor; the files kept in outdir. The unit's cell machinery is the
    switch-over unit's (boot_with_monitor, cell_module); only the cell table is this unit's."""
    shape, fault, word, wait_s = CELL_DEFS[name]
    d = p3m1._driver()
    tw = time.time()
    mem = p3m1.p3l._host_mem_wait()
    m4d.FLOOR_WAITED[0] += time.time() - tw
    sys.stderr.write("MEMAVAILABLE-IMMEDIATELY-BEFORE-BOOT %s: %d MiB (floor %d) at %s\n" % (name, mem // 1024, m4d._MEM_FLOOR_KB // 1024, time.strftime("%H:%M:%S")))
    before = p3m1._facts("before " + name)
    tag = "m4e-" + name
    key = "word" if word else "std"
    if key not in _MODS:
        _MODS[key] = m4d.cell_module(d, key, m4d.WORD_CMDLINE) if word else p3m1.build_module(key)
    mod, build_out = _MODS[key]
    out = d._build("p" + re.sub(r"\W+", "_", fault.lower()), fault) if fault else d._build("plain")
    body = d._ssh("sha256sum %s/body.img" % out, timeout=30).stdout.decode(errors="replace").strip()
    nbytes = int(d._ssh("stat -c %%s %s/body.img" % out, timeout=30).stdout.decode().strip())      # the size of the image THIS boot used (board :7632 condition 1)
    nend, nend_bad = m4b.image_end(d._ssh("head -c %d %s/body.img" % (m4b.MB_SCAN, out), timeout=30).stdout)      # the in-memory end of THIS image, read from its own loader header (board :10988 (a): the shift is derived from the two ends)
    assert nend is not None, nend_bad
    for nm, data in (("stick.img", p3m1.stick_image()), ("nvme.img", p3m1.nvme_image())):
        w = d._ssh("cat > %s/%s" % (WD, nm), data=data, timeout=60)
        assert w.returncode == 0, w.stderr.decode(errors="replace")
    img_before = d._ssh("cd %s && sha256sum stick.img nvme.img" % WD, timeout=30).stdout.decode(errors="replace").strip()
    b = m4d.boot_with_monitor(d, out, mod, tag, m4d.SHAPES[shape], wait_s, capture_at_ceiling=name.startswith(("u-", "b-")))
    img_after = d._ssh("cd %s && sha256sum stick.img nvme.img" % WD, timeout=30).stdout.decode(errors="replace").strip()
    after = p3m1._facts("after " + name)
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "S-%s.txt" % name), "w") as f:
        f.write("# boot %s: ended=%s elapsed=%.1f s (ceiling %d s) shape=%s fault=%s word=%s\n" % (name, b["ended"], b["elapsed"], wait_s, shape, fault or "none", word))
        f.write("# %s\n# %s\n# body %s\n# body-bytes %d\n# body-end 0x%x\n# extra %r\n# images before: %s\n# images after: %s\n" % (before, after, body, nbytes, nend, m4d.SHAPES[shape], img_before.replace("\n", " | "), img_after.replace("\n", " | ")))
        f.write("# build:\n" + "".join("# " + ln + "\n" for ln in build_out.strip().split("\n")))
        f.write(b["serial"])
    with open(os.path.join(outdir, "M-%s.txt" % name), "w") as f:
        f.write(b["mon"])
    with open(os.path.join(outdir, "Q-%s.txt" % name), "w") as f:
        f.write(b["qlog"])
    sys.stderr.write("CELL-DONE %s ended=%s elapsed=%.1f\n" % (name, b["ended"], b["elapsed"]))
    b["body_sha"], b["body_bytes"], b["body_end"] = body.split()[0], nbytes, nend
    return b


# ============================================================================================
# THE CELL CHECKERS (pure over a serial; each shown to red on a model made wrong; the filed cells are read by TestFiledCells, the fresh boots by TestGuestCells)
# ============================================================================================
LINE_FN_RE = re.compile(r"^P3M4E-LINE: fn=(\S+) real-line-byte=(\d+) guest-line-byte=(\d+) \((.*)\)$", re.M)
LINE_V_RE = re.compile(r"^P3M4E-LINE: virtual-line=(\d+) \(slave bit (\d+)\); switched=(\d+) legacy-line=(.*)$", re.M)
FINAL_RE = re.compile(r"^P3M4E-FINAL: virtual-line=(\d+) host-vectors=(\d+) vectors-counted=(\d+) virtual-raises=(\d+) raised-onto-pending=(\d+) injected=(\d+) handled=(\d+) "
                      r"not-shown=(\d+) legacy-host-received=(\d+) legacy-line=(open|closed) virtual-irr-at-end=(\d)$", re.M)
IRQ_DEV_RE = re.compile(r"^BOX-IRQ-DEV: line=(\d+) host-received=(\d+) injected=(\d+) handled=(\d+)$", re.M)
WIRE_LINE_RE = re.compile(r"^BOX-IRQ-WIRE: (.*)$", re.M)
FIN_KEYS = ("vline", "vectors", "counted", "raises", "merged", "injected", "handled", "notshown", "legacy_rx", "legacy", "irr_end")


def parse_e(serial):
    """the unit's lines as a dict: per switched function (real byte, guest byte, word), the virtual-line line, the final line."""
    fns = {m.group(1): (int(m.group(2)), int(m.group(3)), m.group(4)) for m in LINE_FN_RE.finditer(serial)}
    v = LINE_V_RE.findall(serial)
    f = FINAL_RE.findall(serial)
    fin = None
    if len(f) == 1:
        fin = dict(zip(FIN_KEYS, [int(x) if x.isdigit() else x for x in f[0]]))
    return {"fns": fns, "vlines": v, "final": fin, "nfinal": len(f)}


def irq_rows_guest(serial):
    """the guest's own interrupt rows for line 11 (the guest-side corroboration: the guest took interrupts on the line the box showed it)."""
    return p3m1.irq_rows(serial)


def stage_problems(serial, stage):
    """the stage's own sector lines: `both` is D-a (both sectors equal, in order, after both waits); `alone` is the controller alone (the stick's sector read and the init's end)."""
    bad = []
    if stage == "both":
        tag, ok, why = p3m1.cond_a(serial)
        if not ok:
            bad.append("%s NOT MET: %s" % (tag, why))
    else:
        if not re.search(r"H3-SECTOR /dev/sda read=512 first32=474f564f532d503348332d535449434b2d534543544f5230", serial) or "H3-END" not in serial:
            bad.append("the controller-alone stage did not read the stick's sector and end")
    return bad


def e_problems(serial, kind, stage="both", nfn=2):
    """A2 (ii)/(iii)/(iv) over one cell with the service on. kind: 'all' (every presented function switched: the lab line wired before the unit) or 'noline' (the line byte read as 0xff) or 'mixed' (one function left on the legacy line)."""
    bad = []
    e = parse_e(serial)
    fin = e["final"]
    if fin is None or len(e["vlines"]) != 1:
        return ["%d P3M4E-FINAL lines and %d virtual-line lines, expected one of each" % (e["nfinal"], len(e["vlines"]))]
    vline, bit, nsw, legacy = int(e["vlines"][0][0]), int(e["vlines"][0][1]), int(e["vlines"][0][2]), e["vlines"][0][3]
    if bit != vline - 8 or not 8 <= vline <= 15:
        bad.append("the virtual line %d (slave bit %d) is not a slave line" % (vline, bit))
    want_sw = 1 if kind == "mixed" else nfn
    if nsw != want_sw or len(e["fns"]) != want_sw:
        bad.append("%d functions switched and %d lines printed, expected %d" % (nsw, len(e["fns"]), want_sw))
    for bdf, (real, guest, _w) in e["fns"].items():
        if guest != vline:
            bad.append("%s: the guest is shown line %d, the virtual line is %d" % (bdf, guest, vline))
        if kind == "noline" and real != 255:
            bad.append("%s: the real byte as read is %d, the no-line cell reads 255" % (bdf, real))
        if kind in ("all", "mixed") and real != guest:
            bad.append("%s: the lab's real byte %d is not kept (guest %d)" % (bdf, real, guest))
    if fin["vline"] != vline:
        bad.append("the final line names line %d, the decision %d" % (fin["vline"], vline))
    # the equalities of the plan (A2 ii): host vectors N = virtual raises N; injected = raises less merged; handled = injected
    if fin["vectors"] < 1:
        bad.append("the host received no message")
    if not (fin["vectors"] == fin["counted"] == fin["raises"]) or fin["notshown"] != 0:
        bad.append("host vectors %d, counted %d, virtual raises %d, not shown %d: not equal / not zero" % (fin["vectors"], fin["counted"], fin["raises"], fin["notshown"]))
    if kind != "mixed" and fin["injected"] + fin["irr_end"] != fin["raises"] - fin["merged"]:
        bad.append("injected %d (+ %d pending at the end) is not raises %d less merged %d" % (fin["injected"], fin["irr_end"], fin["raises"], fin["merged"]))
    if fin["handled"] != fin["injected"]:
        bad.append("handled %d is not injected %d" % (fin["handled"], fin["injected"]))
    if kind in ("all", "noline"):
        if fin["legacy_rx"] != 0:
            bad.append("the host's legacy line received %d for a switched function" % fin["legacy_rx"])
        if fin["legacy"] != "closed" or not legacy.startswith(("closed", "not wired")):
            bad.append("the legacy line is not closed (final %s, line %r)" % (fin["legacy"], legacy))
        if IRQ_DEV_RE.search(serial):
            bad.append("a BOX-IRQ-DEV line: the legacy line was reported as wired")
    else:
        if fin["legacy"] != "open" or not legacy.startswith("open"):
            bad.append("the mixed cell's legacy line is not open (final %s, line %r)" % (fin["legacy"], legacy))
        d = IRQ_DEV_RE.search(serial)
        w = re.search(r"^BOX-IRQ-DEV-WIRE: ext-int-exits=(\d+) without-receipt=(\d+) virtual-raised=(\d+) ", serial, re.M)
        if not d or not w or int(d.group(2)) < 1:
            bad.append("no legacy receipts for the function left on its legacy line")
        else:
            # ONE virtual line carries both: BOX-IRQ-DEV's injected and handled count every injection of it (the legacy receipts and the messages), so the legacy half is read from its own report
            # (host-received = virtual-raised), the message half from the unit's, and the line's total lies between the messages alone and both halves less the messages that merged
            rx, dinj, dh, lraised = int(d.group(2)), int(d.group(3)), int(d.group(4)), int(w.group(3))
            if rx != lraised or rx != fin["legacy_rx"]:
                bad.append("legacy receipts %d, legacy raises %d, the unit's legacy-host-received %d: not equal" % (rx, lraised, fin["legacy_rx"]))
            if (dinj, dh) != (fin["injected"], fin["handled"]):
                bad.append("the two reports of the one line's injections differ: BOX-IRQ-DEV %s, the unit's %s" % ((dinj, dh), (fin["injected"], fin["handled"])))
            tot = lraised + fin["raises"] - fin["merged"]
            if not (fin["raises"] - fin["merged"] <= fin["injected"] + fin["irr_end"] <= tot):
                bad.append("injected %d (+ %d pending at the end) is outside [messages alone %d, both halves less merged %d]" % (fin["injected"], fin["irr_end"], fin["raises"] - fin["merged"], tot))
    if kind == "noline":
        w = WIRE_LINE_RE.search(serial)
        if not w or not w.group(1).startswith("not wired: every presented function is switched") and not w.group(1).startswith("not wired: the controller's interrupt-line byte is not a slave line"):
            bad.append("BOX-IRQ-WIRE does not report the legacy line as not wired")
    # no refusal of the message exit and no `an exit the box does not serve` (A2 iii)
    if m4b.refused_rows(serial) or m4b.STOP_REFUSED in serial:
        bad.append("a refusal row or `%s`" % m4b.STOP_REFUSED)
    bad += stage_problems(serial, stage)
    rows = irq_rows_guest(serial)
    if len(rows) < 1 or not all(r[1] >= 1 for r in rows[-1:]):
        bad.append("the guest's own interrupt rows for line 11 are absent or zero")
    return bad


def writes_vs_switch_over(serial, d_serial, bdfs):
    """A3: the writes list of this unit's cell equals the switch-over unit's for the same cell, function by function (space, offset, size, value), and each is read back and restored as the switch-over's is."""
    bad = []
    a, b = m4d.parse_block(serial), m4d.parse_block(d_serial)
    if a["begin"] is None or b["begin"] is None:
        return ["no block in one of the cells"]
    for bdf in bdfs:
        if m4d._wset(a, bdf) != m4d._wset(b, bdf) or not m4d._wset(a, bdf):
            bad.append("%s: writes %s against the switch-over unit's %s" % (bdf, m4d._wset(a, bdf), m4d._wset(b, bdf)))
        fa, fb = a["fns"].get(bdf), b["fns"].get(bdf)
        if fa and fb and fb["r"] and [r[1:] for r in fa["r"]] != [r[1:] for r in fb["r"]]:      # the switch-over unit's word cell is a product build that ran to the ceiling: it prints no restore, so there is nothing to equal there
            bad.append("%s: the restore differs from the switch-over unit's" % bdf)
        if fa and (not fa["after"] or any(x[3] != "EQUAL" for x in fa["after"])):
            bad.append("%s: the box's own read-back after the restore is absent or not EQUAL" % bdf)
    if a["final"] and b["final"] and (a["final"]["writes"], a["final"]["restores"]) != (b["final"]["writes"], b["final"]["restores"]):
        bad.append("writes/restores %s against %s" % ((a["final"]["writes"], a["final"]["restores"]), (b["final"]["writes"], b["final"]["restores"])))
    return bad


def unflagged_e_problems(after, base, after2=None, qlog="", base_qlog="", stage=True):
    """A2 (i) and A3: the word-absent cell is the pre-edit boot except the clock, the counters and the size-induced shift DERIVED from the two images; nothing of this unit's is printed; the old-wire cell's BOX-IRQ-DEV is
    equal and nonzero as before; the emulator's configuration-write trace equals the twin's (the writes list is the pre-edit one: empty of the body's)."""
    bad = list(m4d.unflagged_problems(after, base, after2, qlog, base_qlog, stage=stage, sizes=True))
    if "P3M4E" in after:
        bad.append("a P3M4E line in the unflagged boot")
    for t, nm in ((after, "the cell"), (base, "the twin")):
        d = IRQ_DEV_RE.search(t)
        if not d or not (int(d.group(2)) == int(d.group(3)) == int(d.group(4)) > 0):
            bad.append("%s: the old wire's BOX-IRQ-DEV is missing or not equal and nonzero" % nm)
    return bad


# ============================================================================================
# HOST: THE CELL CHECKERS OVER MODEL SERIALS (the switch-over unit's filed unflagged cells are the stage's text; the unit's lines are made here), AND ONE MUTATION EACH
# ============================================================================================
def _d_filed(name):
    f = m4d._filed(name)
    return f


def model_cell(kind="all", stage="both"):
    """a cell with the service on, made from the switch-over unit's filed UNFLAGGED cell of the same stage (the guest's own lines, whose sectors are equal), the old wire's reports taken out and the unit's lines put in.
    None when that cell is not filed."""
    f = _d_filed("u-both" if stage == "both" else "u-nodisk")
    if f is None:
        return None
    t = f[0]
    old_dev = IRQ_DEV_RE.search(t).group(0)
    old_wire = re.search(r"^BOX-IRQ-WIRE: .*$", t, re.M).group(0)
    t = re.sub(r"^BOX-IRQ-DEV(?:-WIRE)?: .*\n", "", t, flags=re.M)
    real = 255 if kind == "noline" else 11
    fns = [("00:04.0", real)] + ([("00:08.0", real)] if stage == "both" else [])
    if kind == "mixed":
        fns = [("00:08.0", 11)]
    if kind == "noline":
        t = t.replace(old_wire, "BOX-IRQ-WIRE: not wired: every presented function is switched to messages: the host's legacy line stays closed (they reach the guest on the virtual line) (no device interrupt reaches the guest, as before)")
    elif kind == "all":
        t = t.replace(old_wire, "BOX-IRQ-WIRE: not wired: every presented function is switched to messages: the host's legacy line stays closed (they reach the guest on the virtual line) (no device interrupt reaches the guest, as before)")
    lines = []
    for bdf, r in fns:
        lines.append("P3M4E-LINE: fn=%s real-line-byte=%d guest-line-byte=11 (%s)" % (bdf, r, "kept: the real byte already names the virtual slave line" if r == 11 else "the virtual slave line: the real byte names none, or another"))
    if kind == "mixed":
        lines.append("P3M4E-LINE: virtual-line=11 (slave bit 3); switched=1 legacy-line=open for the presented function that is not switched")
    else:
        lines.append("P3M4E-LINE: virtual-line=11 (slave bit 3); switched=%d legacy-line=%s" % (len(fns), "closed (every presented function is switched)" if kind == "all" else "not wired (every presented function is switched)"))
    final = ("P3M4E-FINAL: virtual-line=11 host-vectors=86 vectors-counted=86 virtual-raises=86 raised-onto-pending=1 injected=85 handled=85 not-shown=0 legacy-host-received=0 "
             "legacy-line=closed virtual-irr-at-end=0")
    if kind == "mixed":
        # the measured shape of the switch-over unit's refusal cell with the line shown: 59 legacy receipts and 22 messages on ONE virtual line, one message raise merged, 80 injections of the line, all handled
        final = final.replace("host-vectors=86 vectors-counted=86 virtual-raises=86", "host-vectors=22 vectors-counted=22 virtual-raises=22").replace("raised-onto-pending=1 injected=85 handled=85", "raised-onto-pending=1 injected=80 handled=80").replace(
            "legacy-host-received=0 legacy-line=closed", "legacy-host-received=59 legacy-line=open")
        lines.append(final)
        dev = ("BOX-IRQ-DEV: line=11 host-received=59 injected=80 handled=80\nBOX-IRQ-DEV-WIRE: ext-int-exits=69 without-receipt=10 virtual-raised=59 host-line-reopened=59 host-slave-irr=0x0000000000000000 "
               "host-slave-mask=0x00000000000000f7 (line 11 = slave bit 3: not asserted)")
        t = t.replace("BOX-VT:", "\n".join(lines) + "\n" + dev + "\nBOX-VT:", 1)
    else:
        lines.append(final)
        t = t.replace("BOX-VT:", "\n".join(lines) + "\nBOX-VT:", 1)
    return t


MUTATIONS = {      # name: (kind, old, new): each one makes the model wrong in the one way its name says, and e_problems must say so
    "a vector not raised": ("all", "virtual-raises=86 ", "virtual-raises=85 "),
    "a vector doubled": ("all", "virtual-raises=86 ", "virtual-raises=87 "),
    "injected short of the raises less merged": ("all", "injected=85 handled=85", "injected=84 handled=84"),
    "handled short of injected": ("all", "handled=85", "handled=84"),
    "the legacy line received": ("all", "legacy-host-received=0", "legacy-host-received=3"),
    "the legacy line open": ("all", "legacy-line=closed virtual", "legacy-line=open virtual"),
    "a message withheld": ("all", "not-shown=0", "not-shown=2"),
    "the guest shown another line": ("all", "guest-line-byte=11 (kept", "guest-line-byte=10 (kept"),
    "no message at all": ("all", "host-vectors=86 vectors-counted=86 virtual-raises=86", "host-vectors=0 vectors-counted=0 virtual-raises=0"),
    "the header left at 0xff": ("noline", "guest-line-byte=11 (the virtual", "guest-line-byte=255 (the virtual"),
    "a refusal row of the message exit": ("all", "BOX-VT:", "BOX: guest stopped (an exit the box does not serve)\nBOX-VT:"),
    "a sector lost": ("all", "[sda] Attached SCSI disk", "[sda] Detached"),
    "the legacy report left in": ("noline", "BOX-VT:", "BOX-IRQ-DEV: line=11 host-received=5 injected=5 handled=5\nBOX-VT:"),
    "the mixed cell's legacy line closed": ("mixed", "legacy-line=open virtual", "legacy-line=closed virtual"),
    "the mixed cell without legacy receipts": ("mixed", "BOX-IRQ-DEV: line=11 host-received=59", "BOX-IRQ-DEV: line=11 host-received=0"),
    "the mixed cell's line total beyond both halves": ("mixed", "injected=80 handled=80\nBOX-IRQ-DEV-WIRE", "injected=82 handled=82\nBOX-IRQ-DEV-WIRE"),
}


class TestTheCellCheckers(unittest.TestCase):
    def test_the_models_are_clean(self):
        for kind, stage in (("all", "both"), ("all", "alone"), ("noline", "both"), ("mixed", "both")):
            t = model_cell(kind, stage)
            if t is None:
                self.skipTest("SKIP NO-CELLS: the switch-over unit's unflagged cells are not filed")
            self.assertEqual(e_problems(t, kind, stage, nfn=2 if stage == "both" else 1), [], (kind, stage))

    def test_each_mutation_reds_the_checker(self):
        for name, (kind, old, new) in MUTATIONS.items():
            t = model_cell(kind, "both")
            if t is None:
                self.skipTest("SKIP NO-CELLS: the switch-over unit's unflagged cells are not filed")
            self.assertIn(old, t, name)
            bad = e_problems(t.replace(old, new, 1), kind, "both")
            self.assertNotEqual(bad, [], "not red: " + name)

    def test_the_equalities_of_the_plan_are_read_not_assumed(self):
        t = model_cell("all", "both")
        if t is None:
            self.skipTest("SKIP NO-CELLS: the switch-over unit's unflagged cells are not filed")
        # a raise onto a pending one is counted as merged: injected = raises less merged
        self.assertEqual(e_problems(t.replace("raised-onto-pending=1 injected=85 handled=85", "raised-onto-pending=3 injected=83 handled=83"), "all"), [])
        self.assertNotEqual(e_problems(t.replace("raised-onto-pending=1 injected=85 handled=85", "raised-onto-pending=3 injected=85 handled=85"), "all"), [])
        # one raise pending at the guest's end is accounted by the end flag and by nothing else
        self.assertEqual(e_problems(t.replace("injected=85 handled=85 not-shown=0 legacy-host-received=0 legacy-line=closed virtual-irr-at-end=0",
                                              "injected=84 handled=84 not-shown=0 legacy-host-received=0 legacy-line=closed virtual-irr-at-end=1"), "all"), [])
        self.assertNotEqual(e_problems(t.replace("injected=85 handled=85", "injected=84 handled=84"), "all"), [])

    def test_the_writes_comparison_is_the_switch_over_units_and_reds_on_one_changed_write(self):
        d = _d_filed("f-nvme")
        if d is None:
            self.skipTest("SKIP NO-CELLS: the switch-over unit's f-nvme is not filed")
        s = d[0]
        self.assertEqual(writes_vs_switch_over(s, s, ["00:04.0", "00:08.0"]), [])
        m = re.search(r"^(P3M4D-W fn=00:08.0 n=5 .* val=0x)([0-9a-f]+)( read-back=0x)([0-9a-f]+)$", s, re.M)
        self.assertIsNotNone(m)
        other = s.replace(m.group(0), m.group(1) + "00008041" + m.group(3) + "00008041", 1)
        self.assertNotEqual(writes_vs_switch_over(other, s, ["00:04.0", "00:08.0"]), [])
        gone = "\n".join(ln for ln in s.split("\n") if not ln.startswith("P3M4D-W fn=00:08.0 n=3 "))
        self.assertNotEqual(writes_vs_switch_over(gone, s, ["00:04.0", "00:08.0"]), [])

    def test_the_unflagged_checker_reds_a_line_of_the_unit_and_a_missing_old_wire(self):
        f = _d_filed("u-both")
        b = m4d._filed("b-both", m4d.BASE_CELLS)
        if f is None or b is None:
            self.skipTest("SKIP NO-CELLS: the switch-over unit's twin cells are not filed")
        # the switch-over unit's own pair (different images, sizes in its image-sizes.txt) is clean through this unit's wrapper, so the wrapper adds nothing but its two clauses
        self.assertEqual(unflagged_e_problems(f[0], b[0], None, f[2], b[2]), [])
        self.assertNotEqual(unflagged_e_problems(f[0].replace("BOX-VT:", "P3M4E-FINAL: virtual-line=11\nBOX-VT:", 1), b[0], None, f[2], b[2]), [])
        self.assertNotEqual(unflagged_e_problems(re.sub(r"^BOX-IRQ-DEV: .*\n", "", f[0], flags=re.M), b[0], None, f[2], b[2]), [])
        self.assertNotEqual(unflagged_e_problems(re.sub(r"(BOX-IRQ-DEV: line=11 host-received=81 injected=)81", r"\g<1>80", f[0], count=1), b[0], None, f[2], b[2]), [])


# ============================================================================================
# THE PLANTS' OUTCOMES AS MEASURED (each checker states the shape the plant's boot has, so a later change to the unit has to move it by name; each is shown to red on the control cell)
# ============================================================================================
def sectors_read(serial):
    return sorted(set(re.findall(r"H3-SECTOR /dev/(\S+) read=512", serial)))


def header_plant_problems(serial):
    """PLANT_P3M4E_HEADER_KEPT on the no-line cell: the guest is shown the byte 0xff, its drivers end their probe (the C9-P3k walk's Q4 failure, reproduced), no message is sent, neither sector is read."""
    bad = []
    e = parse_e(serial)
    if not e["fns"] or any(g != 255 for _r, g, _w in e["fns"].values()):
        bad.append("the guest-facing byte is not left at 255 on every switched function: %r" % (e["fns"],))
    for dev in ("0000:00:04.0", "0000:00:08.0"):
        if not re.search(r"(?:xhci_hcd|nvme): probe of %s failed with error -22" % re.escape(dev), serial):
            bad.append("no `probe of %s failed with error -22` line: the driver's probe did not end on the line" % dev)
    if sectors_read(serial):
        bad.append("a sector was read: %s" % sectors_read(serial))
    if "H3-WAIT /dev/sda NOT found" not in serial:
        bad.append("the stick appeared")
    fin = e["final"]
    if not fin or fin["vectors"] != 0 or fin["raises"] != 0:
        bad.append("a message was received or raised: %r" % (fin,))
    return bad


def level_plant_problems(serial):
    """PLANT_P3M4E_LEVEL_RESIDUAL, AS MEASURED: the second message of each pair is not shown, a cause stays set with no new message, and the guest STALLS: neither sector is read and the box's own lab stop rule (200 s of the host's TSC)
    ends the boot; every host message was counted and the ones not shown are counted as such. The unit does not handle this; the control cell (e-nvme: the same cell without the plant) completes."""
    bad = []
    e = parse_e(serial)
    fin = e["final"]
    if "BOX: guest stopped (P3M4D scenario stop (time))" not in serial:
        bad.append("the boot was not ended by the lab's stop rule: the guest did not stall")
    if sectors_read(serial):
        bad.append("a sector was read: the plant did not stall the guest (%s)" % sectors_read(serial))
    if not fin or fin["notshown"] < 1 or fin["vectors"] != fin["raises"] + fin["notshown"] or fin["vectors"] != fin["counted"]:
        bad.append("the counts do not show messages withheld and the rest raised: %r" % (fin,))
    return bad


def fold_plant_problems(serial):
    """PLANT_P3M4E_FOLD: two vectors are shown as ONE raise (the spike's hold plant: 81 vectors, 71 raises, nothing lost, nothing doubled): the boot completes with both sectors equal, raises are fewer than vectors, every raise was injected
    once and handled once (nothing doubled), no refusal."""
    bad = []
    e = parse_e(serial)
    fin = e["final"]
    if not fin:
        return ["no P3M4E-FINAL"]
    folded = fin["vectors"] - fin["raises"]
    if folded < 1:
        bad.append("no vector was folded into another's raise (vectors %d, raises %d)" % (fin["vectors"], fin["raises"]))
    if fin["injected"] + fin["irr_end"] != fin["raises"] - fin["merged"] or fin["handled"] != fin["injected"]:
        bad.append("a raise was lost or doubled: raises %d merged %d injected %d handled %d" % (fin["raises"], fin["merged"], fin["injected"], fin["handled"]))
    if fin["legacy_rx"] != 0 or m4b.refused_rows(serial) or m4b.STOP_REFUSED in serial:
        bad.append("a legacy receipt or a refusal")
    bad += stage_problems(serial, "both")
    return bad


def legacy_plant_problems(serial):
    """PLANT_P3M4E_LEGACY_OPEN, AS MEASURED: the host's legacy line is OPEN for the switched functions (the box reports it wired and open) and the host's receipts are still 0, because a function in message mode asserts no legacy line: the zero
    check cannot red on this cell (the plan expected receipts above 0; THAT IS RAISED), while the closed-line clauses do (e_problems names them) and the mixed cell, whose unswitched function keeps the line, shows the receipts the zero check reds on."""
    bad = []
    e = parse_e(serial)
    fin = e["final"]
    if not re.search(r"^BOX-IRQ-WIRE: line=\d+ ", serial, re.M):
        bad.append("the box did not report the legacy line wired and open")
    d = IRQ_DEV_RE.search(serial)
    if not d:
        bad.append("no BOX-IRQ-DEV line: the legacy line was not open")
    elif int(d.group(2)) != 0:
        bad.append("the legacy line received %s (the plant's measured shape is 0)" % d.group(2))
    if not fin or fin["legacy"] != "open" or fin["legacy_rx"] != 0:
        bad.append("the unit's final line does not say open with 0 receipts: %r" % (fin,))
    if not any("legacy line is not closed" in b or "BOX-IRQ-DEV" in b for b in e_problems(serial, "all", "both")):
        bad.append("the closed-line clauses of the checker do not red the open line")
    return bad


# ============================================================================================
# HOST: THE FILED CELLS
# ============================================================================================
CELL_KINDS = {      # cell: (kind, stage, functions switched, the switch-over unit's filed cell of the same shape, the functions whose writes are compared)
    "e-nvme": ("all", "both", 2, "f-nvme", ["00:04.0", "00:08.0"]), "e-gig": ("all", "both", 2, "f-gig", ["00:04.0", "00:08.0"]),
    "e-msix": ("all", "alone", 1, "f-msix", ["00:04.0"]), "e-msi": ("all", "alone", 1, "f-msi", ["00:04.0"]),
    "e-word": ("all", "both", 2, "f-word", ["00:04.0", "00:08.0"]),
    "e-noline": ("noline", "both", 2, "f-nvme", ["00:04.0", "00:08.0"]), "e-noline-msix": ("noline", "alone", 1, "f-msix", ["00:04.0"]),
    "e-mixed": ("mixed", "both", 2, "r-bir4", ["00:08.0"]),
}
IMAGE_SIZES = os.path.join(EVC, "image-sizes.txt")


def _filed(name, folder=None):
    return m4d._filed(name, folder or CELLS)


def _need(tc, *names, folder=None):
    got = []
    for n in names:
        f = _filed(n, folder)
        if f is None:
            tc.skipTest("SKIP NO-CELLS: %s is not filed in %s" % (n, folder or CELLS))
        got.append(f)
    return got


BASE_CELLS = os.path.join(EVC, "cells-base")
# AWIG-RENAME-BULK (SCREEN class, ruled): the guest test that compares a FRESH boot with the pre-edit cell reads the cell re-taken on the renamed tree (scripts/retake_cells.sh writes it); the host tests that compare two FILED cells keep the old pair
BASE_CELLS_RENAMED = os.path.join(EVC + "-renamed", "cells-base")


def trace_writes(qlog):
    return sorted(m4d.qlog_cfg_writes(qlog))


class TestFiledCells(unittest.TestCase):
    def test_a_fresh_cell_writes_the_end_read_from_its_own_image_beside_its_size_and_hands_it_to_the_comparison(self):
        """AWIG-SH1-P5I2: run_cell reads the in-memory end from the loader header of the body.img the boot used (the first 8 KiB, by image_end), writes it as `# body-end` and hands it on; the fresh serial is built by with_body with it."""
        src = _read(os.path.abspath(__file__))
        cell = src[src.index("\ndef run_cell("):src.index("\n    return b\n", src.index("\ndef run_cell("))]
        self.assertIn("m4b.image_end(", cell)
        self.assertIn("head -c", cell)
        self.assertIn("# body-end 0x%x", cell)
        self.assertIn('b["body_end"]', cell)
        live = src[src.index("\ndef fresh("):src.index("\ndef tearDownModule(")]
        self.assertIn('b["body_end"]', live)

    def test_the_unflagged_cells_are_the_pre_edit_boots_beside_the_clock_the_counters_and_the_derived_shift(self):
        for shape, cells in (("both", ("u-both", "u-both2", "b-both")), ("nodisk", ("u-nodisk", None, "b-nodisk"))):
            a = _need(self, cells[0])[0]
            a2 = _need(self, cells[1])[0] if cells[1] else None
            b = _need(self, cells[2], folder=BASE_CELLS)[0]
            self.assertEqual(unflagged_e_problems(a[0], b[0], a2[0] if a2 else None, a[2], b[2], stage=(shape == "both")), [], shape)
            pages, bad = m4b.derived_shift_pages(a[0], b[0])
            self.assertEqual(bad, [])
            self.assertEqual(pages, 0, "both images are the same number of pages: the shift derived from the two sizes is zero (and is derived, not declared)")

    def test_the_image_sizes_file_names_every_image_the_cells_booted_and_each_row_is_the_cells_own(self):
        self.assertTrue(os.path.exists(IMAGE_SIZES), "image-sizes.txt is not filed")
        rows = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in (re.match(r"^([0-9a-f]{64}) (\d+) (\d+) ", ln) for ln in _read(IMAGE_SIZES).split("\n")) if m}
        seen = {}
        for folder in (CELLS, BASE_CELLS):
            for p in sorted(glob.glob(os.path.join(folder, "S-*.txt"))):
                t = _read(p)
                h, n = re.search(r"^# body ([0-9a-f]{64})", t, re.M), re.search(r"^# body-bytes (\d+)", t, re.M)
                self.assertTrue(h and n, p)
                seen.setdefault(h.group(1), set()).add(int(n.group(1)))
        if not seen:
            self.skipTest("SKIP NO-CELLS: no cell is filed")
        for sha, sizes in seen.items():
            self.assertEqual(len(sizes), 1, "one image, one size: " + sha)
            self.assertIn(sha, rows, "the image %s is not in image-sizes.txt" % sha[:12])
            self.assertEqual(rows[sha][0], list(sizes)[0])
            self.assertEqual(rows[sha][1], m4d.pages_of(rows[sha][0]))

    def test_each_flagged_cell_meets_the_plans_equalities_and_the_guests_own_lines(self):
        for name, (kind, stage, nfn, _d, _b) in CELL_KINDS.items():
            s = _need(self, name)[0]
            self.assertEqual(e_problems(s[0], kind, stage, nfn=nfn), [], name)
            self.assertEqual(m4b.ended_of(s[0])[0], "marker", name)
            self.assertNotIn("scenario stop", s[0], name + ": the lab's stop rule did not have to end the boot")

    def test_the_writes_list_of_each_cell_is_the_switch_over_units_and_so_is_the_emulators_own_trace(self):
        for name, (kind, stage, nfn, dcell, bdfs) in CELL_KINDS.items():
            s = _need(self, name)[0]
            d = _filed(dcell, m4d.CELLS)
            if d is None:
                self.skipTest("SKIP NO-CELLS: the switch-over unit's %s is not filed" % dcell)
            self.assertEqual(writes_vs_switch_over(s[0], d[0], bdfs), [], name)
            sq, dq = _filed(name)[2], d[2]
            if dcell == "f-word":
                # the switch-over unit's word cell is a product build read at the ceiling, before any restore: its trace holds the switch-over's writes; this cell ran to its end, so its trace holds those and the restores
                rest = list(trace_writes(sq))
                for w in trace_writes(dq):
                    self.assertIn(w, rest, name)
                    rest.remove(w)
                cfg_restores = sum(1 for v in m4d.parse_block(s[0])["fns"].values() for r in v["r"] if r[1] == "cfg")
                self.assertEqual(len(rest), cfg_restores, name + ": what the trace holds beyond the switch-over's writes is the box's configuration-space restores")
            else:
                self.assertEqual(trace_writes(sq), trace_writes(dq), name + ": the emulator saw the same configuration writes as in the switch-over unit's cell")
            self.assertTrue(trace_writes(sq), name)

    def test_the_switch_over_units_filed_usb_share_reds_a_cell_that_completes(self):
        """the red kept of the one re-point in the switch-over unit's module (its live nvme class): that unit's checker, given the share of the filed cell the guest STALLED in (1 message), reds a cell that completes
        (86 messages: the emulator's 22 for the disk plus the controller's 64), and given the share of a completed controller-alone cell it is clean."""
        got = m4d._filed("f-nvme", os.path.join(EVC, "price-m4d-guest-cells"))
        usb = m4d._filed("f-msix", os.path.join(EVC, "price-m4d-guest-cells"))
        ctl = m4d._filed("u-both", m4d.CELLS)
        if got is None or usb is None or ctl is None:
            self.skipTest("SKIP NO-CELLS: the pricing cells are not filed")
        filed_share = m4d.usb_share()
        live_share = m4d.parse_block(usb[0])["final"]["messages"]
        args = (got[0], "nvme", got[1], got[2], m4d.parse_dump(got[1]), m4d.parse_dump(ctl[1]), ctl[2], ctl[1])
        self.assertNotEqual(m4d.flagged_problems(*args, usb_messages=filed_share), [], "the old share does not red the completed cell: the re-point has no reason")
        self.assertEqual(m4d.flagged_problems(*args, usb_messages=live_share), [])

    def test_the_no_line_cells_show_the_virtual_line_in_the_header_and_no_refusal(self):
        for name in ("e-noline", "e-noline-msix"):
            s = _need(self, name)[0][0]
            e = parse_e(s)
            self.assertTrue(e["fns"] and all(r == 255 and g == 11 for r, g, _w in e["fns"].values()), e["fns"])
            self.assertEqual(m4b.refused_rows(s), [], name)
            self.assertNotIn(m4b.STOP_REFUSED, s, name)
            self.assertRegex(s, r"(?m)^BOX-PCI-IRQ: slot=00:\d+\.\d+ shadow interrupt-line byte=11 pin=1$")
        # beside it, the plant that leaves the byte at 0xff is the cell the P3k walk saw (the control can fail)
        h = _need(self, "p-hdr")[0][0]
        self.assertEqual(header_plant_problems(h), [])
        self.assertNotEqual(header_plant_problems(_need(self, "e-noline")[0][0]), [], "the header checker cannot red the control: it is no check")
        self.assertNotEqual(e_problems(h, "noline", "both"), [], "the plant's cell reds the unit's own checker")

    def test_the_mixed_cell_has_messages_for_one_function_and_legacy_receipts_for_the_other(self):
        s = _need(self, "e-mixed")[0][0]
        e = parse_e(s)
        d = IRQ_DEV_RE.search(s)
        self.assertEqual(list(e["fns"]), ["00:08.0"])
        self.assertGreaterEqual(e["final"]["vectors"], 1)
        self.assertGreaterEqual(int(d.group(2)), 1)
        # the zero check that holds on the all-switched cells reds here: it can fail
        self.assertTrue(any("legacy line received" in b for b in e_problems(s, "all", "both")), "the zero check cannot red a cell whose legacy line received")

    def test_the_plants_outcomes_are_as_measured_and_each_checker_reds_the_control(self):
        control = _need(self, "e-nvme")[0][0]
        for cell, checker in (("p-hdr", header_plant_problems), ("p-level", level_plant_problems), ("p-fold", fold_plant_problems), ("p-legacy", legacy_plant_problems)):
            s = _need(self, cell)[0][0]
            self.assertEqual(checker(s), [], cell)
            self.assertNotEqual(checker(control), [], cell + ": the checker cannot red the control cell")
        # the level-residual cell and its control: the control completes, the plant's boot reads neither sector
        self.assertEqual(sectors_read(control), ["nvme0n1", "sda"])
        self.assertEqual(sectors_read(_need(self, "p-level")[0][0]), [])

    def test_level_residual_not_handled_measured_as_a_stall(self):
        """the line the close states: `level-residual: not handled, measured as a stall (...)`: this test is the measurement's record and reds when the unit starts to handle it."""
        s = _need(self, "p-level")[0][0]
        fin = parse_e(s)["final"]
        self.assertEqual(level_plant_problems(s), [])
        self.assertGreater(fin["notshown"], 0)
        self.assertEqual(fin["vectors"], fin["raises"] + fin["notshown"])
        collect = function_body(m4b.pp_text("src/awigos/body/vmx.c"), "static void p3m4e_collect(struct lnx *L) {")
        self.assertNotIn("continue;", collect, "the product build's collect has no branch that holds a vector back: the level residual has no handler")
        self.assertNotIn("withheld", collect)


# ============================================================================================
# HOST: THE LEND IS GIVEN BACK (mtr :7749 condition (a), sharpened by archi :7750), AND IRQ0-L4 TIES TO THE UNIT'S OWN INJECTED COUNT (archi :7750, the printed-is-not-compared law :7644)
# ============================================================================================
# THE LEND. Before the second function's admission the unit lends the legacy decision to the UNCHANGED pcx_second_why for one call: p3m4e_lend SAVES two fields of the first function's
# decision (dv.wired and dv.line, packed in one word with a flag bit) and sets them to (1, the second function's real line byte); p3m4e_decide GIVES BACK: it writes the two saved fields
# and DERIVES the third, pcn.wline, from them by the rule pcx_present_second itself uses (wline = wired ? line : 0). The state is restored when all THREE equal the values the pre-lend state
# stands for: wired and line as they were, and wline as the base code's own line (read below from pcx_present_second) would have set it from them.
# WHAT THE TEST READS, AND WHY IT IS THE C CODE'S EVIDENCE AND NOT A MIRROR'S: the four statements below are CUT OUT OF src/awigos/body/vmx.c AT TEST TIME by pattern (the lend word, the lend's set, the
# give-back, the base derivation of wline) and COMPILED, verbatim, by the host's compiler; only the scaffolding around them is this module's (the struct dvx text is cut from vmx.c too; the
# pcn record holds the three fields the statements name; pcx_cr is a stub returning the second function's real line byte). The rows the compiled text prints are then driven over EVERY
# pre-state (wired 0 or 1, line 0 to 255, the second function's real byte 0 to 255). The unit's own cells print part of the same fact from the real C: P3M4E-LINE's legacy-line words
# (the wired field after the give-back), and in the mixed shape BOX-IRQ-WIRE and BOX-IRQ-DEV (wired and line after the give-back).
# THE NAMED LIMIT OF THE FILED CELLS: in every wired filed cell the second function's real byte equals the first's wired line (the lab's 11), so the lent state equals the pre-lend state
# there and a left-lent defect cannot show; only the unwired cell (the no-line shape) separates lent from restored, and only in the wired field. pcn.wline is printed nowhere in a cell where
# the second function is presented. The by-field proof of line and wline therefore rests on the compiled text, and the cells corroborate wired (both shapes) and line (the mixed shape).
def _stmt(text, pat, what):
    m = re.search(pat, text, re.M)
    assert m, "vmx.c holds no " + what
    return m.group(1)


def lend_pieces(src=None):
    """the statements of the lend and the give-back, cut out of vmx.c: (lend word, lend set, give-back, base derivation of wline, the struct dvx text)."""
    src = src if src is not None else _read(VMX_C)
    late = regions(src)[1]
    lend = function_body(late, "static uint32_t p3m4e_lend(struct lnx *L) {")
    decide = function_body(late, "static void p3m4e_decide(struct lnx *L, struct p3m4e_vl *v, uint32_t lent) {")
    second = function_body(src, "static void pcx_present_second(struct lnx *L) {")
    dvx = re.search(r"struct dvx \{.*?\n\};", src, re.S)
    assert dvx, "vmx.c holds no struct dvx"
    return {"word": _stmt(lend, r"^\s*(uint32_t lent = [^\n]*;)\s*$", "lend word"),
            "set": _stmt(lend, r"^\s*(L->dv\.wired = 1;[^\n]*;)\s*$", "lend set"),
            "giveback": _stmt(decide, r"^\s*(if \(lent\) \{[^\n]*\})\s*$", "give-back"),
            "base": _stmt(second, r"(x->wline = [^;]*;)", "base derivation of wline"),
            "dvx": dvx.group(0)}


_LEND_DRIVER = r"""
#include <stdint.h>
#include <stdio.h>
%(DVX)s
struct pcn_s { uint8_t dev, fn, wline; };
struct lnx { struct dvx dv; struct pcn_s pcn; };
static uint32_t g_real;
static uint32_t pcx_cr(uint32_t d, uint32_t f, uint32_t off) { (void)d; (void)f; return off == 0x3Cu ? g_real : 0xA5A5A5A5u; }
static uint32_t lend(struct lnx *L) {
    %(WORD)s
    %(SET)s
    return lent;
}
static void give_back(struct lnx *L, uint32_t lent) {
    %(GIVEBACK)s
}
static void base_wline(struct lnx *L) {
    struct pcn_s *x = &L->pcn;
    %(BASE)s
}
int main(void) {
    for (unsigned w = 0; w < 2; w++) {
        for (unsigned l = 0; l < 256; l++) {
            for (unsigned r = 0; r < 256; r++) {
                struct lnx L = { 0 };
                struct lnx R;
                L.dv.wired = (uint8_t)w; L.dv.line = (uint8_t)l; L.pcn.wline = 0xEE; g_real = r;
                R = L; base_wline(&R);                                  /* what the base code derives from the pre-lend state */
                unsigned ref = R.pcn.wline;
                uint32_t lent = lend(&L);
                unsigned lw = L.dv.wired, ll = L.dv.line;
                base_wline(&L);                                         /* pcx_present_second runs inside the lent window */
                unsigned lwl = L.pcn.wline;
                give_back(&L, lent);
                printf("ROW %%u %%u %%u ref=%%u lent=%%u,%%u,%%u,%%u post=%%u,%%u,%%u\n", w, l, r, ref, lent != 0, lw, ll, lwl, L.dv.wired, L.dv.line, L.pcn.wline);
            }
        }
    }
    return 0;
}
"""
_LEND_ROW = re.compile(r"^ROW (\d+) (\d+) (\d+) ref=(\d+) lent=(\d+),(\d+),(\d+),(\d+) post=(\d+),(\d+),(\d+)$", re.M)
_LEND_CACHE = {}


def lend_rows(plant=None):
    """compile the cut-out statements (with `plant` = [(piece, old, new)] applied to the pieces first) and drive them over every pre-state; {(wired, line, real): row} or an error string. None: no compiler."""
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    key = repr(plant)
    if key in _LEND_CACHE:
        return _LEND_CACHE[key]
    p = lend_pieces()
    for piece, old, new in (plant or ()):
        assert p[piece].count(old) == 1, "the plant does not apply once: %s / %s" % (piece, old)
        p[piece] = p[piece].replace(old, new, 1)
    d = tempfile.mkdtemp(prefix="p3m4e-lend-")
    try:
        src = os.path.join(d, "t.c")
        with open(src, "w") as f:
            f.write(_LEND_DRIVER % {"DVX": p["dvx"], "WORD": p["word"], "SET": p["set"], "GIVEBACK": p["giveback"], "BASE": p["base"]})
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-Wextra", "-Werror", "-std=gnu11", src, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            out = "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        else:
            txt = subprocess.run([exe], capture_output=True, timeout=120).stdout.decode()
            out = {(int(m.group(1)), int(m.group(2)), int(m.group(3))): tuple(int(g) for g in m.groups()[3:]) for m in _LEND_ROW.finditer(txt)}
    finally:
        shutil.rmtree(d, ignore_errors=True)
    _LEND_CACHE[key] = out
    return out


def lend_problems(rows):
    """over every pre-state: the lend DID lend (flag set, wired 1, line = the real byte, the derived wline follows the lent pair), and after the give-back wired, line and wline equal the pre-lend values."""
    if rows is None:
        return ["no host compiler"]
    if isinstance(rows, str):
        return [rows]
    if len(rows) != 2 * 256 * 256:
        return ["%d rows, expected %d" % (len(rows), 2 * 256 * 256)]
    bad = {"wired": [], "line": [], "wline": [], "not-lent": [], "base": []}
    for (w, l, r), (ref, flag, lw, ll, lwl, pw, pl, pwl) in rows.items():
        if ref != (l if w else 0):
            bad["base"].append((w, l, r))
        if not (flag == 1 and lw == 1 and ll == r and lwl == ll):
            bad["not-lent"].append((w, l, r))
        if pw != w:
            bad["wired"].append((w, l, r))
        if pl != l:
            bad["line"].append((w, l, r))
        if pwl != ref:
            bad["wline"].append((w, l, r))
    return ["%s: %d pre-states, first %s (wired, line, real byte)" % (k, len(v), v[0]) for k, v in bad.items() if v]


# the plants: each leaves the state (or the derived field) as the lend set it. Every one is an edit of a COPY of the cut-out statement; vmx.c in the tree is never edited.
LEND_PLANTS = {
    "the give-back leaves the whole state lent": [("giveback", "if (lent) {", "if (0) {")],
    "the give-back does not restore wired": [("giveback", "L->dv.wired = (uint8_t)(lent & 1u); ", "")],
    "the give-back does not restore line": [("giveback", "L->dv.line = (uint8_t)((lent >> 8) & 0xFFu); ", "")],
    "the give-back does not re-derive wline": [("giveback", " L->pcn.wline = L->dv.wired ? L->dv.line : 0u;", "")],
    "the give-back derives wline without the wired test": [("giveback", "L->dv.wired ? L->dv.line : 0u", "L->dv.line")],
    "the lend word has no flag bit (the unwired pre-state packs to 0 and is never given back)": [("word", "0x10000u | ", "")],
    "the lend word packs the line at the wrong shift": [("word", "<< 8", "<< 7")],
}


def lend_cell_facts(serial):
    """from one flagged cell's serial: (the first function's real line byte r1, the second's r2, the wired field as printed after the give-back, the line as printed or None). Raises LookupError when a line is absent."""
    e = parse_e(serial)
    v = LINE_V_RE.search(serial)
    if not v or "00:08.0" not in e["fns"]:
        raise LookupError("no P3M4E-LINE for the second function")
    r2 = e["fns"]["00:08.0"][0]
    if "00:04.0" in e["fns"]:
        r1 = e["fns"]["00:04.0"][0]
    else:                                         # the first function is not switched: its shadow byte is the real one (the unit changes the header of a switched function only)
        m = re.search(r"^BOX-PCI-IRQ: slot=00:4\.0 shadow interrupt-line byte=(\d+) pin=\d+$", serial, re.M)
        if not m:
            raise LookupError("no real line byte for the first function")
        r1 = int(m.group(1))
    legacy = v.group(4)
    if legacy.startswith("open for the presented function that is not switched"):
        w = WIRE_LINE_RE.search(serial)                     # dvx_open prints AFTER the give-back
        d = IRQ_DEV_RE.search(serial)                       # dvx_final prints the dv.line at the end
        wired = 1 if (w and w.group(1).startswith("line=")) else 0
        line = int(re.match(r"line=(\d+) ", w.group(1)).group(1)) if wired else None
        if wired and (not d or int(d.group(1)) != line):
            raise LookupError("BOX-IRQ-WIRE and BOX-IRQ-DEV name different lines")
        return r1, r2, wired, line
    if legacy.startswith("closed"):
        return r1, r2, 1, None                              # P3M4E-LINE's was_wired: the wired field after the give-back
    if legacy.startswith("not wired"):
        return r1, r2, 0, None
    raise LookupError("legacy-line words not recognised: %r" % legacy)


def lend_cell_problems(serial, rows=None):
    """the cell's printed post-give-back wired (and line where printed) equal the pre-lend values: the pre-lend wired is dvx_wire's decision from the first function's real byte (the branch `line < 8u || line > 15u`
    refuses; read from vmx.c below), the pre-lend line is that byte; and the compiled give-back, given that pre-state and the second function's real byte, returns the same."""
    rows = rows if rows is not None else lend_rows()
    if rows is None or isinstance(rows, str):
        return ["no rows: %r" % (rows,)]
    try:
        r1, r2, p_wired, p_line = lend_cell_facts(serial)
    except LookupError as ex:
        return [str(ex)]
    pre_w = 1 if 8 <= r1 <= 15 else 0
    pre_l = r1 if pre_w else 0
    bad = []
    if p_wired != pre_w:
        bad.append("wired: the cell prints %d after the give-back, the pre-lend decision from the real byte %d is %d" % (p_wired, r1, pre_w))
    if p_line is not None and p_line != pre_l:
        bad.append("line: the cell prints %d after the give-back, the pre-lend line is %d" % (p_line, pre_l))
    row = rows.get((pre_w, pre_l, r2))
    if row is None or (row[5], row[6], row[7]) != (pre_w, pre_l, pre_l if pre_w else 0):
        bad.append("the compiled give-back returns %r for the pre-state (%d, %d) with real byte %d" % (row, pre_w, pre_l, r2))
    return bad


def dvx_wire_rule_in_source(src=None):
    """the branch dvx_wire refuses a line byte on, read from vmx.c: the rule lend_cell_problems applies to the printed real byte."""
    body = function_body(src if src is not None else _read(VMX_C), "static void dvx_wire(struct lnx *L) {")
    return "line < 8u || line > 15u" in body and "else { d->line = (uint8_t)line; d->wired = 1; }" in body


# IRQ0-L4. The box's class table counts, for the delivery class, REPEATS (lnx_inject: the first injection of a slot is a full row, every later one increments the count). Slot 1 holds every
# injection but the timer's: the UART's line 4 and the virtual line. So, in ONE boot:   IRQ0-L4 exits + (full rows of slot 1)  =  the unit's injected  +  the UART's injections,
# and the UART's injections are the guest's own count for line 4 (its /proc/interrupts, last print). Three printed fields of one boot, no filed constant: nothing is stated about 86 or 88.
L4_RE = re.compile(r"^BOX-CLASS: IRQ0-L4 kind=device exits=(\d+) first=(\d+)$", re.M)
ROW_INJECT_RE = re.compile(r"^BOX-ROW: seq=\S+ reason=\S+ addr=0x([0-9a-f]+) dir=NONE size=\d+ value=\S+ verdict=INJECT ", re.M)
VECBASE_RE = re.compile(r"^BOX-IRQ: vector-base=0x([0-9a-f]+) ", re.M)
TTY_ROW_RE = re.compile(r"\b4: +(\d+) +XT-PIC +ttyS0\b")


def l4_problems(serial):
    e = parse_e(serial)
    fin = e["final"]
    l4, vb = L4_RE.findall(serial), VECBASE_RE.findall(serial)
    if fin is None or len(l4) != 1 or len(vb) != 1:
        return ["%s P3M4E-FINAL, %d IRQ0-L4 rows, %d vector-base lines: expected one of each" % ("one" if fin else "no", len(l4), len(vb))]
    timer_vec = int(vb[0], 16)
    full = [a for a in ROW_INJECT_RE.findall(serial) if int(a, 16) != timer_vec]       # the full rows of slot 1: an injection whose vector is not the timer's
    tty = [int(m.group(1)) for _n, ln in p3m1.healed_lines(serial) for m in TTY_ROW_RE.finditer(ln)]
    bad = []
    if len(full) != 1:
        bad.append("%d full injection rows outside the timer's vector, expected the one first-injection row of the class" % len(full))
    if not tty:
        return bad + ["the guest printed no interrupt row for line 4 (ttyS0)"]
    left, right = int(l4[0][0]) + len(full), fin["injected"] + tty[-1]
    if left != right:
        bad.append("IRQ0-L4 exits %s + %d full row = %d, the unit's injected %d + the guest's line-4 count %d = %d" % (l4[0][0], len(full), left, fin["injected"], tty[-1], right))
    return bad


def l4_source_shape_problems(src=None):
    """the arithmetic above is the code's: lnx_inject counts the first injection of a slot as a full row and every later one as a repeat, slot 1 is every line but the timer's, and the class row prints the repeats."""
    src = src if src is not None else _read(VMX_C)
    inj = function_body(src, "static void lnx_inject(struct lnx *L, uint32_t reason) {")
    bad = []
    if "uint32_t slot = CL_IRQ * 2u + (pi == 0u && line == 0u ? 0u : 1u);" not in inj:
        bad.append("slot 1 is not every line but the timer's")
    if not re.search(r"if \(L->first\[slot\] == 0\) \{ L->first\[slot\] = L->nexit; row_add\(.*?\); \}\s*else \{ L->cnt\[slot\]\+\+;", inj, re.S):
        bad.append("the first injection of a slot is not a full row, or a later one is not a repeat")
    pr = function_body(src, "static void lnx_class_print(const struct lnx *L) {")
    if 'put_dec64(L->cnt[slot]);' not in pr:
        bad.append("the class row does not print the repeats")
    return bad


class TestTheLendIsGivenBack(unittest.TestCase):
    """mtr :7749 condition (a) and archi :7750: the legacy decision lent to the unchanged admission rule is restored BY FIELD (wired, line, and the derived wline) on the wired and the unwired shapes; a plant that leaves it lent reds."""

    def test_the_four_statements_are_cut_out_of_vmx_c_and_stand_where_the_unit_says(self):
        src = _read(VMX_C)
        p = lend_pieces()
        for k in ("word", "set", "giveback", "base", "dvx"):
            self.assertTrue(p[k].strip(), k)
        late = regions(src)[1]
        lend = function_body(late, "static uint32_t p3m4e_lend(struct lnx *L) {")
        decide = function_body(late, "static void p3m4e_decide(struct lnx *L, struct p3m4e_vl *v, uint32_t lent) {")
        # the lend writes the legacy decision in ONE statement, after both guards, and returns the saved word; nothing else in the function writes a dv field
        self.assertEqual(len(re.findall(r"L->dv\.\w+\s*=(?!=)", lend)), 2, "the lend sets exactly wired and line")
        self.assertLess(lend.index("return 0u;"), lend.index("L->dv.wired = 1;"))
        self.assertIn("return lent;", lend)
        # the give-back is the FIRST statement of the decision after the declarations, writes exactly the three fields, and runs before the all-switched undo
        self.assertEqual(len(re.findall(r"L->(?:dv\.wired|dv\.line|pcn\.wline)\s*=(?!=)", p["giveback"])), 3)
        self.assertLess(decide.index(p["giveback"]), decide.index("if (!g_p3m4d_on) { return; }"))
        self.assertLess(decide.index(p["giveback"]), decide.index("L->dv.wired = 0;"))
        # wline is assigned at exactly two places in the file: the base derivation (pcx_present_second) and the give-back; it is a byte, and the base rule is the rule the give-back re-derives
        self.assertEqual(len(re.findall(r"(?:->|\.)wline\s*=(?!=)", src)), 2)
        self.assertRegex(src, r"uint8_t\s+nvme, shared, gated, rline, wline;")
        self.assertEqual(p["base"], "x->wline = L->dv.wired ? L->dv.line : 0u;")
        self.assertIn("L->pcn.wline = L->dv.wired ? L->dv.line : 0u;", p["giveback"])
        # the rule the cells' pre-lend wired is read by is dvx_wire's own
        self.assertTrue(dvx_wire_rule_in_source())
        self.assertFalse(dvx_wire_rule_in_source(src.replace("line < 8u || line > 15u", "line < 0u", 1)), "the rule check can fail")

    def test_the_compiled_statements_restore_wired_line_and_the_derived_wline_over_every_pre_state(self):
        rows = lend_rows()
        if rows is None:
            self.skipTest("SKIP NO-CC: a host compiler is needed")
        self.assertEqual(lend_problems(rows), [])
        # the two shapes the lab has, named: the wired cell (1, 11, real 11) and the unwired cell (0, 0, real 255)
        for key, post in (((1, 11, 11), (1, 11, 11)), ((0, 0, 255), (0, 0, 0))):
            ref, flag, lw, ll, lwl, pw, pl, pwl = rows[key]
            self.assertEqual((pw, pl, pwl), post, key)
            self.assertEqual(ref, post[2], key)

    def test_the_lend_does_lend_and_the_give_back_has_work_to_do(self):
        """a harness that lent nothing would pass the restoration trivially: the lent state is read between the two calls. On the unwired pre-state the lent state differs in wired, line and the derived wline."""
        rows = lend_rows()
        if rows is None:
            self.skipTest("SKIP NO-CC: a host compiler is needed")
        ref, flag, lw, ll, lwl, pw, pl, pwl = rows[(0, 0, 255)]
        self.assertEqual((flag, lw, ll, lwl), (1, 1, 255, 255))
        self.assertEqual((ref, pw, pl, pwl), (0, 0, 0, 0))
        self.assertTrue(all(r[1] == 1 and r[2] == 1 and r[3] == key[2] for key, r in rows.items()))
        differs = sum(1 for key, r in rows.items() if (r[2], r[3], r[4]) != (key[0], key[1], r[0]))
        self.assertGreater(differs, 100000, "the lent state differs from the pre-lend state in nearly every pre-state")
        # the lab's wired cell is the one shape where the lend is a no-op: the lent state equals the pre-lend state
        r = rows[(1, 11, 11)]
        self.assertEqual((r[2], r[3], r[4]), (1, 11, 11))

    def test_each_plant_that_leaves_the_state_lent_reds(self):
        if lend_rows() is None:
            self.skipTest("SKIP NO-CC: a host compiler is needed")
        self.assertEqual(lend_problems(lend_rows()), [])
        for name, plant in LEND_PLANTS.items():
            self.assertNotEqual(lend_problems(lend_rows(plant)), [], "not red: " + name)
        # the plants are not the same plant: the flag-bit plant reds ONLY the unwired pre-state with line 0 (the no-line cell's own shape), which no wired pre-state can show
        flag = lend_problems(lend_rows(LEND_PLANTS["the lend word has no flag bit (the unwired pre-state packs to 0 and is never given back)"]))
        self.assertTrue(any(s.startswith("wired: 256 pre-states, first (0, 0, ") for s in flag), flag)
        # a plant that does not apply once is refused, not passed
        with self.assertRaises(AssertionError):
            lend_rows([("giveback", "no such text", "x")])

    def test_the_filed_cells_print_the_restored_wired_and_line_and_the_compiled_give_back_agrees(self):
        rows = lend_rows()
        if rows is None:
            self.skipTest("SKIP NO-CC: a host compiler is needed")
        seen = {}
        for name in ("e-nvme", "e-gig", "e-word", "e-noline", "e-mixed"):
            s = _need(self, name)[0][0]
            self.assertEqual(lend_cell_problems(s, rows), [], name)
            seen[name] = lend_cell_facts(s)
        # the wired shapes: the pre-lend decision is read independently from the word-absent boot of the same hardware, which prints dvx_wire's own decision (BOX-IRQ-WIRE line=11)
        twin = _need(self, "u-both")[0][0]
        self.assertRegex(twin, r"(?m)^BOX-IRQ-WIRE: line=11 ")
        for name in ("e-nvme", "e-gig", "e-word", "e-mixed"):
            r1, r2, wired, line = seen[name]
            self.assertEqual((r1, wired), (11, 1), name)
            self.assertEqual(r1, r2, name + ": the lab's second function carries the first's byte, so the lent state equals the pre-lend state in this cell (the limit named above)")
        self.assertEqual(seen["e-mixed"][3], 11, "the mixed cell prints the restored line: BOX-IRQ-WIRE and BOX-IRQ-DEV both say 11")
        # the unwired shape: the first function's real byte is 0xff, the decision was `not wired`, the unit prints `not wired` after the give-back; a left-lent state would print `closed` (wired 1)
        r1, r2, wired, line = seen["e-noline"]
        self.assertEqual((r1, r2, wired), (255, 255, 0))
        ref, flag, lw, ll, lwl, pw, pl, pwl = rows[(0, 0, r2)]
        self.assertEqual((lw, pw), (1, 0), "the lent wired is 1 and the restored is 0: this cell can tell the two apart")

    def test_the_cell_checker_reds_a_doctored_serial_where_the_state_was_left_lent_or_dropped(self):
        rows = lend_rows()
        if rows is None:
            self.skipTest("SKIP NO-CC: a host compiler is needed")

        def planted(cell, *edits):
            t = _need(self, cell)[0][0]
            for old, new in edits:
                self.assertEqual(t.count(old), 1, (cell, old))
                t = t.replace(old, new, 1)
            return t
        # the unwired cell with the state left LENT (wired 1 after the give-back): the legacy words say `closed`
        self.assertNotEqual(lend_cell_problems(planted("e-noline", ("legacy-line=not wired (every", "legacy-line=closed (every")), rows), [])
        # the wired cell with the wired field dropped by the give-back
        self.assertNotEqual(lend_cell_problems(planted("e-nvme", ("legacy-line=closed (every", "legacy-line=not wired (every")), rows), [])
        # the mixed cell: wired dropped; and the line given back as another (both of its printers say so, as the real code would print one value)
        self.assertNotEqual(lend_cell_problems(planted("e-mixed", ("BOX-IRQ-WIRE: line=11 (", "BOX-IRQ-WIRE: not wired: x (")), rows), [])
        bad = lend_cell_problems(planted("e-mixed", ("BOX-IRQ-WIRE: line=11 (", "BOX-IRQ-WIRE: line=10 ("), ("BOX-IRQ-DEV: line=11 ", "BOX-IRQ-DEV: line=10 ")), rows)
        self.assertTrue(any(b.startswith("line:") for b in bad), bad)
        # and a compiled give-back that leaves the state lent reds the same cell check
        leave = lend_rows(LEND_PLANTS["the give-back leaves the whole state lent"])
        self.assertNotEqual(lend_cell_problems(_need(self, "e-noline")[0][0], leave), [])


class TestIrq0L4TiesToTheUnitsInjectedCount(unittest.TestCase):
    """archi :7750 under the printed-is-not-compared law (:7644): IRQ0-L4's printed count and the unit's own printed injected count, two fields of the SAME boot, compared to each other."""

    def test_the_arithmetic_is_the_codes(self):
        self.assertEqual(l4_source_shape_problems(), [])
        planted = _read(VMX_C).replace("else { L->cnt[slot]++;", "else { L->cnt[slot] += 2;", 1)
        self.assertNotEqual(planted, _read(VMX_C))
        self.assertNotEqual(l4_source_shape_problems(planted), [], "the shape check can fail")

    def test_every_filed_cell_with_the_service_on_ties_irq0_l4_to_the_units_injected_count(self):
        for name in list(CELL_KINDS) + ["p-fold", "p-hdr", "p-legacy"]:
            s = _need(self, name)[0][0]
            self.assertEqual(l4_problems(s), [], name)

    def test_a_doctored_serial_where_the_two_differ_reds(self):
        for name in ("e-nvme", "e-mixed", "e-noline-msix"):
            t = _need(self, name)[0][0]
            exits = L4_RE.search(t).group(1)
            inj = FINAL_RE.search(t).group(6)
            for label, doctored in (("IRQ0-L4 one short", t.replace("IRQ0-L4 kind=device exits=%s " % exits, "IRQ0-L4 kind=device exits=%d " % (int(exits) - 1), 1)),
                                    ("IRQ0-L4 one over", t.replace("IRQ0-L4 kind=device exits=%s " % exits, "IRQ0-L4 kind=device exits=%d " % (int(exits) + 1), 1)),
                                    ("the unit's injected one short", re.sub(r"( raised-onto-pending=\d+ injected=)%s " % inj, r"\g<1>%d " % (int(inj) - 1), t, count=1)),
                                    ("the unit's injected one over", re.sub(r"( raised-onto-pending=\d+ injected=)%s " % inj, r"\g<1>%d " % (int(inj) + 1), t, count=1)),
                                    ("the guest's line-4 count one over", re.sub(r"(4: +)3( +XT-PIC +ttyS0)", r"\g<1>4\2", t))):
                self.assertNotEqual(doctored, t, name + " " + label)
                self.assertNotEqual(l4_problems(doctored), [], "not red: %s / %s" % (name, label))
        # a cell with no unit line, and one with two class rows, are refused, not passed
        t = _need(self, "e-nvme")[0][0]
        self.assertNotEqual(l4_problems(re.sub(r"^P3M4E-FINAL: .*\n", "", t, flags=re.M)), [])
        row = L4_RE.search(t).group(0)
        self.assertNotEqual(l4_problems(t.replace(row, row + "\n" + row, 1)), [])

    def test_the_equality_is_not_the_filed_numbers(self):
        """no constant: the relation holds on cells whose counts differ (88 and 66 and 82 exits), and moving the unit's count and the class count together by the same amount keeps it, so the check reads the relation and not a value."""
        a, b, c = (_need(self, n)[0][0] for n in ("e-nvme", "e-msix", "e-mixed"))
        self.assertEqual(len({L4_RE.search(x).group(1) for x in (a, b, c)}), 3)
        exits, inj = L4_RE.search(a).group(1), FINAL_RE.search(a).group(6)
        moved = a.replace("IRQ0-L4 kind=device exits=%s " % exits, "IRQ0-L4 kind=device exits=%d " % (int(exits) + 5), 1)
        moved = re.sub(r"( raised-onto-pending=\d+ injected=)%s " % inj, r"\g<1>%d " % (int(inj) + 5), moved, count=1)
        self.assertEqual(l4_problems(moved), [])


# ============================================================================================
# HOST: THE SWITCH-OVER UNIT'S LIVE NVME CELL TAKES ITS USB SHARE FROM ITS OWN BOOT (mtr board :7757)
# ============================================================================================
NVME_LIVE_HEAD, NVME_LIVE_NEXT = "def test_a2_ii_the_nvme_cell", "def test_a2_ii_the_plain_msi_cell"


def live_nvme_cell_problems(src=None):
    """the live nvme test of the switch-over unit's module, read as code (its # comments cut): it must take the USB share from the f-nvme boot ALONE (same_boot=True), keep no figure of another boot (no share given, no
    usb_share call, no f-msix boot), and boot f-nvme once."""
    src = src if src is not None else _read(m4d.__file__.replace(".pyc", ".py"))
    live = src[src.rindex("\nclass TestGuestCells"):]          # the live class (the host class of that module names the test in a string)
    body = live[live.index(NVME_LIVE_HEAD):live.index(NVME_LIVE_NEXT)]
    code = "\n".join(re.sub(r"\s#.*$", "", ln) for ln in body.split("\n") if not ln.lstrip().startswith("#"))
    bad = []
    if "same_boot=True" not in code:
        bad.append("the live nvme test does not take the same-boot form")
    for needle in ("usb_messages", "usb_share", "f-msix"):
        if needle in code:
            bad.append("the live nvme test carries %r: a figure of another boot" % needle)
    if code.count('fresh("f-nvme")') != 1:
        bad.append("the live nvme test does not boot f-nvme exactly once")
    return bad


class TestTheNvmeCellsUsbShareIsOfItsOwnBoot(unittest.TestCase):
    """mtr :7757: the quantities of one equality come from ONE boot. The old form (a share given from another boot, kept as m4d.usb_share_other_boot_problems and as flagged_problems(..., usb_messages=N)) reds a boot
    whose own USB count differs from the given share by one; the same-boot form (m4d.usb_share_same_boot_problems, flagged_problems(..., same_boot=True)) reads the host messages, the emulator's NVMe count and the USB
    controller's own queued events of the one boot. Every plant ran once on the real functions (plants-usb-share.py) before it was written down here."""

    def _cell(self, name, kind, ctl_name, folder):
        got, ctl = m4d._filed(name, folder), m4d._filed(ctl_name, m4d.CELLS)
        if got is None or ctl is None:
            self.skipTest("SKIP NO-CELLS: %s or its control %s is not filed" % (name, ctl_name))
        return got, ctl, kind

    def _forms(self, serial, got, ctl, kind, share=None):
        args = (serial, kind, got[1], got[2], m4d.parse_dump(got[1]), m4d.parse_dump(ctl[1]), ctl[2], ctl[1])
        return m4d.flagged_problems(*args, usb_messages=share), m4d.flagged_problems(*args, same_boot=True)

    def _cases(self):
        price = os.path.join(EVC, "price-m4d-guest-cells")
        return [self._cell("f-nvme", "nvme", "u-both", price), self._cell("e-nvme", "nvme", "u-both", CELLS), self._cell("e-gig", "gig", "c-gig", CELLS)]

    def _own(self, got):
        qc, fin = m4d.qlog_counts(got[2]), m4d.parse_block(got[0])["final"]
        return fin["messages"], qc["nvme_irq_msix"], qc["xhci_events"]

    def test_the_boots_own_share_is_clean_in_both_forms_and_differs_between_completed_boots(self):
        shares = set()
        for got, ctl, kind in self._cases():
            msgs, nvme, events = self._own(got)
            shares.add(msgs - nvme)
            old, new = self._forms(got[0], got, ctl, kind, share=msgs - nvme)
            self.assertEqual((old, new), ([], []), kind)
            self.assertEqual(m4d.usb_share_same_boot_problems(msgs, nvme, events), [])
            self.assertEqual(m4d.usb_share_other_boot_problems(msgs, nvme, msgs - nvme), [])
        self.assertEqual(shares, {63, 64}, "completed boots of the same shape differ in the USB share, which is the reason for the cure")

    def test_a_share_of_another_boot_perturbed_by_one_reds_the_old_form_and_not_the_new(self):
        for got, ctl, kind in self._cases():
            msgs, nvme, events = self._own(got)
            for delta in (-2, -1, 1, 2):
                old, new = self._forms(got[0], got, ctl, kind, share=msgs - nvme + delta)
                self.assertNotEqual(old, [], (kind, delta))
                self.assertTrue(any("pci_nvme_irq_msix" in p for p in old), old)
                self.assertEqual(new, [], (kind, delta))
        # the real second boot: the gigabyte cell completed with 63 USB messages (85 host messages), the other boots with 64; the share of the other boot reds the old form on it
        gig, ctl, kind = self._cell("e-gig", "gig", "c-gig", CELLS)
        old, new = self._forms(gig[0], gig, ctl, kind, share=64)
        self.assertNotEqual(old, [])
        self.assertEqual(new, [])

    def test_this_boots_own_usb_count_moving_by_one_reds_the_old_form_and_not_the_new(self):
        """the failure that was filed: the share given stays 64, this boot's host messages are 84 (or 85, 87)."""
        got, ctl, kind = self._cell("f-nvme", "nvme", "u-both", os.path.join(EVC, "price-m4d-guest-cells"))
        msgs, nvme, events = self._own(got)
        for delta in (-2, -1, 1):
            moved = re.sub(r"(P3M4D-FINAL: .*?host-messages=)\d+", lambda mm: mm.group(1) + str(msgs + delta), got[0])
            self.assertNotEqual(moved, got[0])
            old, new = self._forms(moved, got, ctl, kind, share=msgs - nvme)
            self.assertNotEqual(old, [], delta)
            self.assertEqual(new, [], delta)

    def test_a_relation_broken_within_the_boot_reds_the_new_form(self):
        got, ctl, kind = self._cell("f-nvme", "nvme", "u-both", os.path.join(EVC, "price-m4d-guest-cells"))
        msgs, nvme, events = self._own(got)

        def with_messages(n):
            return re.sub(r"(P3M4D-FINAL: .*?host-messages=)\d+", lambda mm: mm.group(1) + str(n), got[0])
        no_events = re.sub(r"^.*usb_xhci_queue_event.*\n", "", got[2], flags=re.M)
        more_nvme = got[2] + "".join("1@9.%d:pci_nvme_irq_msix raising MSI-X IRQ vector 0\n" % i for i in range(msgs))
        plants = {
            "the host received fewer messages than the emulator's NVMe count": (with_messages(nvme - 1), got[2], "more than the"),
            "the host messages equal the NVMe count: the USB controller sent none": (with_messages(nvme), got[2], "not at least one"),
            "the USB share is one above its own queued events": (with_messages(nvme + events + 1), got[2], "more than its own"),
            "the boot has no queued-event row for the USB controller": (got[0], no_events, "more than its own 0 queued"),
            "the emulator reports more NVMe messages than the host total": (got[0], more_nvme, "more than the"),
        }
        args = lambda s, q: (s, kind, got[1], q, m4d.parse_dump(got[1]), m4d.parse_dump(ctl[1]), ctl[2], ctl[1])
        self.assertEqual(m4d.flagged_problems(*args(got[0], got[2]), same_boot=True), [], "the control: the unplanted boot is clean")
        for name, (s, q, needle) in plants.items():
            probs = m4d.flagged_problems(*args(s, q), same_boot=True)
            self.assertTrue(any(needle in p for p in probs), "%s: %r" % (name, probs))
        # the helper alone, on the numbers
        self.assertEqual(m4d.usb_share_same_boot_problems(86, 22, 89), [])
        for nums in ((21, 22, 89), (22, 22, 89), (112, 22, 89), (86, 22, 0)):
            self.assertNotEqual(m4d.usb_share_same_boot_problems(*nums), [], nums)
        self.assertEqual(m4d.usb_share_same_boot_problems(111, 22, 89), [], "the share equal to its own events is allowed")

    def test_the_same_boot_form_refuses_a_share_of_another_boot_given_with_it(self):
        got, ctl, kind = self._cell("f-nvme", "nvme", "u-both", os.path.join(EVC, "price-m4d-guest-cells"))
        probs = m4d.flagged_problems(got[0], kind, got[1], got[2], m4d.parse_dump(got[1]), m4d.parse_dump(ctl[1]), ctl[2], ctl[1], usb_messages=64, same_boot=True)
        self.assertTrue(any("another boot was given" in p for p in probs), probs)
        none = m4d.flagged_problems(got[0], kind, got[1], got[2], m4d.parse_dump(got[1]), m4d.parse_dump(ctl[1]), ctl[2], ctl[1])
        self.assertTrue(any("share of the host's messages is not given" in p for p in none), none)

    def test_every_filed_switch_over_cell_reads_the_same_in_the_new_form_as_in_the_old(self):
        """the filed cells of the switch-over unit (a filed share is a fixed number, so they stay on the old form): the new form reads the same verdict on each, and the filed-cell caller is unchanged."""
        pairs = (("f-nvme", "nvme", "u-both"), ("f-gig", "gig", "c-gig"))
        for cell, kind, ctl_name in pairs:
            got, ctl = m4d._filed(cell, m4d.CELLS), m4d._filed(ctl_name, m4d.CELLS)
            if got is None or ctl is None:
                self.skipTest("SKIP NO-CELLS: %s or %s is not filed" % (cell, ctl_name))
            old = m4d.flagged_of(kind, cell, ctl_name)
            _o, new = self._forms(got[0], got, ctl, kind, share=None)
            self.assertEqual((old, new), ([], []), cell)

    def test_the_live_nvme_test_reads_the_f_nvme_boot_alone_and_the_old_form_in_its_place_reds_the_reading(self):
        self.assertEqual(live_nvme_cell_problems(), [])
        src = _read(m4d.__file__.replace(".pyc", ".py"))
        old_first = src.replace('same_boot=True), [])', 'usb_messages=usb), [])', 1)         # the call with a share given
        self.assertNotEqual(old_first, src)
        self.assertNotEqual(live_nvme_cell_problems(old_first), [])
        second = src.replace('        s, m, q = fresh("f-nvme")\n        self.assertEqual(flagged_problems(s, "nvme", m, q, parse_dump(m), parse_dump(cm), cq, cm, same_boot=True)',
                             '        usb = parse_block(fresh("f-msix")[0])["final"]["messages"]\n        s, m, q = fresh("f-nvme")\n        self.assertEqual(flagged_problems(s, "nvme", m, q, parse_dump(m), parse_dump(cm), cq, cm, same_boot=True)', 1)
        self.assertNotEqual(second, src)
        self.assertTrue(any("f-msix" in p for p in live_nvme_cell_problems(second)))
        filed = src.replace('        s, m, q = fresh("f-nvme")\n        self.assertEqual(flagged_problems(s, "nvme", m, q, parse_dump(m), parse_dump(cm), cq, cm, same_boot=True)',
                            '        usb = usb_share()\n        s, m, q = fresh("f-nvme")\n        self.assertEqual(flagged_problems(s, "nvme", m, q, parse_dump(m), parse_dump(cm), cq, cm, same_boot=True)', 1)
        self.assertNotEqual(filed, src)
        self.assertTrue(any("usb_share" in p for p in live_nvme_cell_problems(filed)))


# ============================================================================================
# GUEST-GATED: THE FRESH BOOTS (both locks, one at a time, the floor read again before each boot; the filed pre-edit twin is the base of the unflagged comparison)
# ============================================================================================
_CACHE = {}


def fresh(name):
    if name not in _CACHE:
        d = tempfile.mkdtemp(prefix="p3m4e-fresh-")
        try:
            b = run_cell(name, d)
        finally:
            shutil.rmtree(d, ignore_errors=True)      # the kept files of a fresh boot are not wanted: the boot's text is held in memory below, and nothing of this module is left in /tmp
        text = m4b.with_header(name, b)
        text = m4b.with_body(text, b["body_sha"], b["body_bytes"], b["body_end"])      # the fresh serial carries the booted image's own sha, measured size and in-memory end read from its loader header (derived_shift_pages reads the end)
        _CACHE[name] = (text, b["mon"], b["qlog"])
    return _CACHE[name]


def tearDownModule():
    try:
        p3m1.tearDownModule()
    except Exception:
        pass


class TestGuestCells(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p3m1._require_guest()

    def test_a2_i_the_unflagged_cell_is_the_pre_edit_boot_beside_the_clock_the_counters_and_the_derived_shift(self):
        b = _filed("b-both", BASE_CELLS_RENAMED)
        if b is None:
            self.skipTest("SKIP NO-CELLS: the pre-edit twin is not filed")
        s, m, q = fresh("u-both")
        self.assertEqual(unflagged_e_problems(s, b[0], None, q, b[2], stage=True), [])

    def test_a2_ii_the_combined_cell_every_message_raises_once_and_both_sectors_are_equal(self):
        d = _filed("f-nvme", m4d.CELLS)
        s, m, q = fresh("e-nvme")
        self.assertEqual(e_problems(s, "all", "both"), [])
        if d is not None:
            self.assertEqual(writes_vs_switch_over(s, d[0], ["00:04.0", "00:08.0"]), [])
            self.assertEqual(trace_writes(q), trace_writes(d[2]))

    def test_a2_iii_the_no_line_cell_is_the_hps_case_end_to_end(self):
        s, m, q = fresh("e-noline")
        self.assertEqual(e_problems(s, "noline", "both"), [])
        self.assertEqual(m4b.refused_rows(s), [])

    def test_a2_iv_the_mixed_cell_messages_for_one_function_legacy_receipts_for_the_other(self):
        s, m, q = fresh("e-mixed")
        self.assertEqual(e_problems(s, "mixed", "both"), [])

    def test_a2_vi_irq0_l4_ties_to_the_units_injected_count_in_a_fresh_flagged_cell(self):
        """archi :7750: two printed fields of the SAME fresh boot compared to each other (the combined cell, whose boot test_a2_ii also uses: one boot, held in memory)."""
        s, m, q = fresh("e-nvme")
        self.assertEqual(l4_problems(s), [])

    def test_a2_vii_the_lend_is_given_back_in_the_fresh_wired_unwired_and_mixed_cells(self):
        """mtr :7749 (a): the cells' printed wired (and line) after the give-back equal the pre-lend values, in the cells test_a2_ii, _iii and _iv boot (held in memory)."""
        rows = lend_rows()
        self.assertEqual(lend_problems(rows), [])
        for name in ("e-nvme", "e-noline", "e-mixed"):
            self.assertEqual(lend_cell_problems(fresh(name)[0], rows), [], name)

    def test_a2_v_the_header_plant_ends_at_the_drivers_probe(self):
        s, m, q = fresh("p-hdr")
        self.assertEqual(header_plant_problems(s), [])
        self.assertNotEqual(header_plant_problems(fresh("e-noline")[0]), [])


if __name__ == "__main__":
    unittest.main()
