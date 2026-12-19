# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. Vocabulary is OS-architecture (the box's switch-over of a presented device function to message
# delivery counts the function switched only if its enable bit reads back set after the writes; the box decides the guest-facing interrupt line and the host's legacy line from the
# derivation over the function's rows, in an order that precedes the writes). NON-GOAL: no offensive capability. Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3m4d1 — SWITCHED MEANS THE ENABLE TOOK, OR THE FUNCTION IS PUT BACK AS FOUND (plan planning/exec/C9-P3m4d1-SWITCHED-MEANS-THE-ENABLE-TOOK-OR-THE-FUNCTION-IS-PUT-BACK-AS-FOUND.md,
RE-CUT 6, whole-file sha256 76a4918e…; the earlier cuts' hashes 83a16118…, ad025dc7…, dd34e193…, 55bd22b1…).

THE UNIT'S OWN MODULE. The first four classes are the A0 probes of the earlier cuts, kept as regression tests with their plants (they read the working vmx.c and hold on the base and on the landed edit alike);
the last class pins the LANDED EDIT against the base commit (vmx.c 496de4ac…).

  TestTheLegacyDecisionPrecedesTheOps   host: in box_run the C9-P3m4e decision (p3m4e_decide) and the host's line open (dvx_open) stand BEFORE the C9-P3m4d application (p3m4d_open); the decision
                                        reads the derivation over the rows (p3m4e_will -> p3m4d_derive) and neither the switched flag nor the switched count; every filed switch-over cell prints its
                                        BOX-IRQ-WIRE line before its first write. Each check shown to red on a plant.
  TestStopBTheEnableBitReadsBackOnEveryFiledCell
                                        host: the enable op of every filed switch-over cell (MSI control bit 0; MSI-X message control bit 15 set and bit 14 clear) reads back as written in the enable bit.
  TestARecut3PremisesOfTheCure          host: p3m4e_st is in box_run's frame and reachable at the quiet call line; the real dvx_open and dvx_close compiled and driven: a first call with wired 0
                                        prints the not-wired line and opens and closes nothing, a second call with wired 1 opens the host's line once and prints a second line, dvx_close closes once (a plant that
                                        acts on a closed decision, and one that closes an unopened line, each reds).
  TestARecut6TheLandedEdit              host: the edit as landed. Everything outside the lines and regions that wear the mark C9-P3m4d1 equals the base and no base line is removed (the counting line byte-intact); the
                                        d1 lines are counted by number and by site; the put-back holds exactly ONE call of the device writer, is defined and called once, and the call lies inside p3m4d_open's body
                                        (which returns first when the service is not armed), each with a plant; the plain-substring count of the old mark and the writer's callers are shown to be the hazard the
                                        d module's re-pointed pins cure (rule 35); the five family cuts equal the base; the REAL spans compiled and driven over a model of two functions: six scenarios of the cure and
                                        five plants, each plant shown to change the outcome.
  TestTheLabCellsFiled                  host: the cells booted on the real tool at the unit's hand (planning/evidence/C9-P3m4d1-.../recut6-cells/) read by cure_problems and screen_lines: the flipped cell
                                        (PLANT_P3M4D_NO_ENABLE completes: refused, put back as found, a second BOX-IRQ-WIRE line, the sector read), both functions refused with both sectors read, the NO-LINE mixed
                                        cell (one served by messages, one refused with its header byte given back and the SAVED reason printed, served by nothing as found), the unchanged path (f-msi, f-msix,
                                        f-nvme equal the C9-P3m4e tree's screens beside the counters) and the unflagged cell against its pre-edit twin; each checker is shown to red on a mutated copy.
  TestGuestCells                        guest-gated (the caller holds both locks, one boot at a time): the flipped cell, the both-refused cell and the mixed cell booted fresh, through the C9-P3m4d module's own cell
                                        machinery, with this unit's cells registered for the length of the class.
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3m4d1_switched_means_the_enable_took -v      (guest classes: through tools/test/gate.py or tools/test/run.py)
(binding read for the suite census: src/awigos/body/vmx.c)
"""
import difflib
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
EVD = os.path.join(ROOT, "planning", "evidence")
HERE_T = HERE
if HERE not in sys.path:
    sys.path.append(HERE)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)
import pin_family  # noqa: E402  (C9-MAINT-44: the family pin's one cut)


def _read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def _first_call(lines, call, after=1):
    """the first line number (1-based) at or after `after` holding the call and not a definition"""
    for i in range(after - 1, len(lines)):
        s = lines[i].lstrip()
        if call in lines[i] and not s.startswith("static") and not s.startswith("/*") and not s.startswith("*"):
            return i + 1
    return None


def order_problems(text):
    """the C9-P3m4e decision and the host's line open must stand before the C9-P3m4d application (the base's order); each missing call is a problem too"""
    lines = text.split("\n")
    start = next((i + 1 for i, s in enumerate(lines) if "THE QUIET BEFORE THE ENTRY: interrupts off" in s), 1)
    at = {}
    for name, call in (("decide", "p3m4e_decide(L"), ("open_line", "dvx_open(LNX())"), ("apply", "p3m4d_open(LNX())")):
        at[name] = _first_call(lines, call, 2700)
    out = ["call not found: %s" % k for k, v in at.items() if v is None]
    if out:
        return out
    if not at["decide"] < at["apply"]:
        out.append("p3m4e_decide (line %d) does not stand before p3m4d_open (line %d)" % (at["decide"], at["apply"]))
    if not at["open_line"] < at["apply"]:
        out.append("dvx_open (line %d) does not stand before p3m4d_open (line %d)" % (at["open_line"], at["apply"]))
    return out


def _fn_body(text, head):
    lines = text.split("\n")
    a = next((i for i, s in enumerate(lines) if s.startswith(head)), None)
    if a is None:
        return None
    b = next(i for i in range(a, len(lines)) if lines[i] == "}")
    return "\n".join(lines[a:b + 1])


def decision_problems(text):
    """the legacy decision is a function of the rows: p3m4e_will derives over a COPY of the rows; neither it nor p3m4e_decide reads the switched flag, the switched count or the plan's op list"""
    out = []
    will = _fn_body(text, "static uint32_t p3m4e_will")
    dec = _fn_body(text, "static void p3m4e_decide")
    if will is None or dec is None:
        return ["p3m4e_will or p3m4e_decide not found"]
    if "p3m4d_derive(" not in will:
        out.append("p3m4e_will does not derive over the rows")
    for nm, body in (("p3m4e_will", will), ("p3m4e_decide", dec)):
        for tok in ("->switched", ".switched", "g_p3m4d_nsw", "plan.nops", "->read"):
            if tok in body:
                out.append("%s reads %s (the decision would depend on the writes)" % (nm, tok))
    if "p3m4e_will(" not in dec:
        out.append("p3m4e_decide does not call p3m4e_will")
    return out


def wire_before_write_problems(serial):
    ls = serial.split("\n")
    wires = [i for i, s in enumerate(ls) if s.startswith("BOX-IRQ-WIRE:")]
    writes = [i for i, s in enumerate(ls) if s.startswith("P3M4D-W ")]
    if not writes:
        return []            # no switch-over in this cell: nothing to order
    if not wires:
        return ["a switch-over cell with no BOX-IRQ-WIRE line"]
    if not wires[0] < writes[0]:
        return ["BOX-IRQ-WIRE (line %d) is not before the first P3M4D-W (line %d)" % (wires[0] + 1, writes[0] + 1)]
    return []


def enable_problems(serial):
    """the enable op of each function: MSI control bit 0 equal to the write; MSI-X bit 15 equal to the write and bit 14 clear at read-back"""
    ls = serial.split("\n")
    en = {}
    for s in ls:
        m = re.match(r"P3M4D-BLOCK: write fn=(\S+) n=(\d+) .*\((MSI(?:-X)? control: enable[^)]*)\)", s)
        if m:
            en[(m.group(1), m.group(2))] = "msix" if "MSI-X" in m.group(3) else "msi"
    out = []
    for s in ls:
        m = re.match(r"P3M4D-W fn=(\S+) n=(\d+) .* val=(0x[0-9a-f]+)(?: read-back=(0x[0-9a-f]+))?", s)
        if not m or (m.group(1), m.group(2)) not in en:
            continue
        kind = en[(m.group(1), m.group(2))]
        v = int(m.group(3), 16)
        rb = int(m.group(4), 16) if m.group(4) else None
        if rb is None:
            out.append("%s %s: the enable write has no read-back" % (m.group(1), kind))
            continue
        bit = 0x8000 if kind == "msix" else 0x1
        if (v & bit) != (rb & bit):
            out.append("%s %s: wrote %s, read back %s (the enable bit differs)" % (m.group(1), kind, hex(v), hex(rb)))
        if kind == "msix" and (rb & 0x4000):
            out.append("%s msix: read back %s with the function mask set" % (m.group(1), hex(rb)))
    return out


def _filed_cells():
    return sorted(glob.glob(os.path.join(EVD, "C9-P3m4[de]-*", "cells*", "S-*.txt")))


class TestTheLegacyDecisionPrecedesTheOps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = _read(VMX_C)

    def test_the_base_decides_the_line_before_it_applies_the_ops(self):
        self.assertEqual(order_problems(self.src), [])

    def test_the_order_check_reds_a_source_with_the_application_moved_first(self):
        lines = self.src.split("\n")
        i = next(k for k, s in enumerate(lines) if "if (lnx) { p3m4d_open(LNX()); }" in s)
        j = next(k for k, s in enumerate(lines) if "uint32_t p3m4e_lent = p3m4e_lend(L);" in s)
        self.assertLess(j, i)
        mutated = lines[:j] + [lines[i]] + lines[j:i] + lines[i + 1:]     # the application call cut out of its place and put before the decision
        text = "\n".join(mutated)
        self.assertEqual(len(mutated), len(lines))
        self.assertTrue(order_problems(text), "the check passes a source whose application stands first")
        # and a source with a call missing is a problem, not a pass
        self.assertTrue(order_problems(self.src.replace("p3m4e_decide(L", "p3m4e_gone(L")))

    def test_the_decision_reads_the_derivation_and_not_the_outcome_of_the_writes(self):
        self.assertEqual(decision_problems(self.src), [])

    def test_the_decision_check_reds_a_decision_that_reads_the_switched_flag(self):
        mutated = self.src.replace("r.presented = (uint8_t)(presented ? 1u : 0u);",
                                   "r.presented = (uint8_t)(presented ? 1u : 0u); if (s->fn[i].switched) { return 1u; }", 1)
        self.assertNotEqual(mutated, self.src)
        self.assertTrue(decision_problems(mutated))
        mutated2 = self.src.replace("    if (!nsw) { return; }", "    if (!nsw || !g_p3m4d_nsw) { return; }", 1)
        self.assertNotEqual(mutated2, self.src)
        self.assertTrue(decision_problems(mutated2))
        self.assertTrue(decision_problems(self.src.replace("p3m4d_derive(&r, &p)", "0", 1)))

    def test_every_filed_switch_over_cell_prints_the_line_decision_before_its_first_write(self):
        cells = _filed_cells()
        self.assertGreaterEqual(len(cells), 30, "the glob found too few cells to mean anything")
        n = 0
        for p in cells:
            t = _read(p)
            self.assertEqual(wire_before_write_problems(t), [], p)
            n += 1 if "P3M4D-W " in t else 0
        self.assertGreaterEqual(n, 20, "too few cells carry a switch-over write")

    def test_the_serial_check_reds_a_cell_whose_wire_line_comes_after_the_first_write(self):
        p = os.path.join(glob.glob(os.path.join(EVD, "C9-P3m4e-*", "price-m4d-guest-cells"))[0], "S-p-noenable.txt")
        ls = _read(p).split("\n")
        w = next(i for i, s in enumerate(ls) if s.startswith("BOX-IRQ-WIRE:"))
        f = next(i for i, s in enumerate(ls) if s.startswith("P3M4D-W "))
        self.assertLess(w, f)
        self.assertEqual(wire_before_write_problems("\n".join(ls)), [])
        swapped = ls[:]
        swapped[w], swapped[f] = swapped[f], swapped[w]
        self.assertTrue(wire_before_write_problems("\n".join(swapped)))
        self.assertTrue(wire_before_write_problems("\n".join(s for s in ls if not s.startswith("BOX-IRQ-WIRE:"))))

    def test_the_filed_plant_cell_shows_the_closed_line_and_the_stall_the_plan_means_to_cure(self):
        p = os.path.join(glob.glob(os.path.join(EVD, "C9-P3m4e-*", "price-m4d-guest-cells"))[0], "S-p-noenable.txt")
        t = _read(p)
        self.assertIn("BOX-IRQ-WIRE: not wired: every presented function is switched to messages", t)
        self.assertIn("BOX: guest stopped (P3M4D scenario stop (time))", t)
        self.assertRegex(t, r"P3M4D-FINAL: switched=1 refused=0 ")


class TestStopBTheEnableBitReadsBackOnEveryFiledCell(unittest.TestCase):
    def test_no_filed_cell_reads_its_enable_bit_back_differently(self):
        cells = _filed_cells()
        self.assertGreaterEqual(len(cells), 30)
        seen = 0
        for p in cells:
            t = _read(p)
            self.assertEqual(enable_problems(t), [], p)
            seen += len(re.findall(r"\(MSI(?:-X)? control: enable", t))
        self.assertGreaterEqual(seen, 30, "too few enable ops were checked")

    def test_the_check_reds_a_clear_enable_bit_and_a_set_function_mask(self):
        d = glob.glob(os.path.join(EVD, "C9-P3m4e-*", "cells"))[0]
        msix = _read(os.path.join(d, "S-e-msix.txt"))
        msi = _read(os.path.join(d, "S-e-msi.txt"))
        self.assertEqual(enable_problems(msix), [])
        self.assertEqual(enable_problems(msi), [])
        self.assertTrue(enable_problems(msix.replace("read-back=0x000000000000800f", "read-back=0x000000000000000f")))
        self.assertTrue(enable_problems(msix.replace("read-back=0x000000000000800f", "read-back=0x000000000000c00f")))
        self.assertTrue(enable_problems(msi.replace("read-back=0x0000000000000089", "read-back=0x0000000000000088")))
        # a read-only bit that differs while the enable bit agrees is NOT a problem (the comparison is on the bit)
        self.assertEqual(enable_problems(msix.replace("read-back=0x000000000000800f", "read-back=0x000000000000800e")), [])


# ============================================================================================
# RE-CUT 3, A0 (ii): THE PREMISES THE CURE RESTS ON, DRIVEN ON THE REAL TEXT (they hold at the base and must hold after the cure)
# ============================================================================================
def _box_run_text(text):
    a = text.index("void box_run(")
    b = text.index("\n}\n", a)
    return text[a:b + 3]


def frame_problems(text):
    """p3m4e_st (the e state) is declared at box_run's function scope, before the decision and before the quiet-before-the-entry call line, so a call line there can name it"""
    body = _box_run_text(text)
    lines = body.split("\n")
    decl = next((i for i, s in enumerate(lines) if s.startswith("    struct p3m4e_vl p3m4e_st;")), None)
    use = next((i for i, s in enumerate(lines) if s.startswith("    if (lnx) { p3m4e_open(&p3m4e_st); }")), None)
    dec = next((i for i, s in enumerate(lines) if s.startswith("        p3m4e_decide(L, &p3m4e_st, p3m4e_lent);")), None)
    out = []
    if decl is None:
        return ["p3m4e_st is not declared at box_run's function scope (four spaces)"]
    if use is None or dec is None:
        return ["the p3m4e_open call line or the p3m4e_decide call line was not found"]
    if not decl < dec:
        out.append("p3m4e_st (line %d) is declared after the decision (line %d)" % (decl, dec))
    if not decl < use:
        out.append("p3m4e_st (line %d) is declared after the call line (line %d)" % (decl, use))
    if any(s == "}" for s in lines[decl:use]):
        out.append("a function ends between the declaration and the call line")
    return out


_DVX_DRIVER = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
%(DVX)s
struct pcx { uint8_t present; };
struct lnx { struct pcx pcx; struct dvx dv; };
static int g_open, g_close, g_fail; static unsigned g_line;
uint32_t hostirq_open(uint32_t line) { g_open++; g_line = line; return g_fail ? 0u : 1u; }
void hostirq_close(void) { g_close++; }
uint32_t hostirq_state(void) { return 0x77; }
static void serial_puts(const char *s) { fputs(s, stdout); }
static void put_dec64(uint64_t v) { printf("%%llu", (unsigned long long)v); }
static void put_hex(uint64_t v) { printf("0x%%llx", (unsigned long long)v); }
%(OPEN)s
%(CLOSE)s
int main(int argc, char **argv) {
    static struct lnx L;
    int scen = atoi(argv[1]);
    L.pcx.present = 1; L.dv.elcr = 0x800;
    if (scen == 1) { L.dv.wired = 0; L.dv.why = "decided closed"; dvx_open(&L); dvx_close(&L); }                                   /* a first call, wired 0 */
    if (scen == 2) { L.dv.wired = 1; L.dv.line = 11; dvx_open(&L); dvx_close(&L); }                                              /* a first call, wired 1 */
    if (scen == 3) { L.dv.wired = 0; L.dv.why = "decided closed"; dvx_open(&L); L.dv.wired = 1; L.dv.line = 11; L.dv.why = 0; dvx_open(&L); dvx_close(&L); }   /* the cure's sequence */
    if (scen == 4) { L.dv.wired = 1; L.dv.line = 11; g_fail = 1; dvx_open(&L); dvx_close(&L); }                                  /* the host refuses to open the line */
    printf("COUNTS opens=%%d closes=%%d line=%%u wired-at-end=%%u\n", g_open, g_close, g_line, L.dv.wired);
    return 0;
}
"""


def run_dvx(scen, text=None, plant=None):
    """the real dvx_open and dvx_close, cut out of vmx.c, compiled by the host and driven; stdout, or None when there is no compiler"""
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    src = text if text is not None else _read(VMX_C)
    dvx = re.search(r"struct dvx \{.*?\n\};", src, re.S).group(0)
    op = _fn_body(src, "static void dvx_open(")
    cl = _fn_body(src, "static void dvx_close(")
    if plant:
        assert op.count(plant[0]) == 1 or cl.count(plant[0]) == 1, plant
        op, cl = op.replace(plant[0], plant[1], 1), cl.replace(plant[0], plant[1], 1)
    d = tempfile.mkdtemp(prefix="p3m4d1-dvx-")
    try:
        p = os.path.join(d, "t.c")
        with open(p, "w") as f:
            f.write(_DVX_DRIVER % {"DVX": dvx, "OPEN": op, "CLOSE": cl})
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-Werror", "-std=gnu11", p, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            return "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        return subprocess.run([exe, str(scen)], capture_output=True, timeout=60).stdout.decode()
    finally:
        shutil.rmtree(d, ignore_errors=True)


def dvx_problems(outs):
    """outs: scenario number -> stdout. The second dvx_open the cure makes is safe when: a first call with wired 0 prints the not-wired line and opens and closes nothing; a first call with wired 1 opens and closes the host's line once;
    a first call with wired 0 then a second with wired 1 prints two lines, opens ONCE and closes ONCE; a failed open leaves wired 0 and one closed count of nothing"""
    out = []

    def cnt(s):
        m = re.search(r"COUNTS opens=(-?\d+) closes=(-?\d+) line=(\d+) wired-at-end=(\d+)", s or "")
        return tuple(int(x) for x in m.groups()) if m else None

    def wires(s):
        return [ln for ln in (s or "").split("\n") if ln.startswith("BOX-IRQ-WIRE:")]
    c1, c2, c3, c4 = (cnt(outs.get(k)) for k in (1, 2, 3, 4))
    if None in (c1, c2, c3, c4):
        return ["a scenario printed no COUNTS line: %r" % {k: (v or "")[:80] for k, v in outs.items()}]
    if c1[:2] != (0, 0) or len(wires(outs[1])) != 1 or "not wired: decided closed" not in outs[1]:
        out.append("first call, wired 0: must print one not-wired line and open and close nothing: %r" % (outs[1][:200],))
    if c2[:3] != (1, 1, 11) or len(wires(outs[2])) != 1 or "line=11" not in outs[2]:
        out.append("first call, wired 1: must print one wired line and open and close the line once: %r" % (outs[2][:200],))
    if c3[:3] != (1, 1, 11) or len(wires(outs[3])) != 2 or "not wired: decided closed" not in wires(outs[3])[0] or "line=11" not in wires(outs[3])[1]:
        out.append("wired 0 then wired 1: must print two lines (not wired, then wired), open ONCE and close ONCE: %r" % (outs[3][:300],))
    if c4[0] != 1 or c4[1] != 0 or c4[3] != 0 or "could not be opened" not in outs[4]:
        out.append("a refused open must leave the line unwired and closed: %r" % (outs[4][:200],))
    return out


class TestARecut3PremisesOfTheCure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = _read(VMX_C)

    def test_p3m4e_st_is_in_the_frame_and_reachable_at_the_quiet_call_line(self):
        self.assertEqual(frame_problems(self.src), [])

    def test_the_frame_check_reds_a_state_declared_after_the_call_line_or_not_at_function_scope(self):
        late = self.src.replace("    struct p3m4e_vl p3m4e_st;                    /* C9-P3m4e: the unit's state lives in this frame as well */\n", "", 1)
        self.assertNotEqual(late, self.src)
        self.assertTrue(frame_problems(late))
        nested = self.src.replace("    struct p3m4e_vl p3m4e_st;", "        struct p3m4e_vl p3m4e_st;", 1)
        self.assertNotEqual(nested, self.src)
        self.assertTrue(frame_problems(nested))

    def test_a_second_dvx_open_is_safe_and_dvx_close_closes_once(self):
        outs = {k: run_dvx(k) for k in (1, 2, 3, 4)}
        if outs[1] is None:
            self.skipTest("SKIP NO-COMPILER")
        for k, v in outs.items():
            self.assertFalse(v.startswith("COMPILE-FAIL"), v)
        self.assertEqual(dvx_problems(outs), [])

    def test_the_dvx_check_reds_an_open_that_acts_on_a_closed_decision_and_a_close_that_closes_unopened(self):
        if run_dvx(1) is None:
            self.skipTest("SKIP NO-COMPILER")
        for plant in (("if (d->wired && !hostirq_open(d->line))", "if (!hostirq_open(d->line))"),       # opens the host's line although the decision is closed
                      ("    if (!d->wired) { return; }\n    d->hstate", "    d->hstate")):                       # closes a line that was never opened
            outs = {k: run_dvx(k, plant=plant) for k in (1, 2, 3, 4)}
            for v in outs.values():
                self.assertFalse(v.startswith("COMPILE-FAIL"), v)
            self.assertTrue(dvx_problems(outs), plant)


# ============================================================================================
# RE-CUT 6: THE LANDED EDIT, AGAINST THE BASE COMMIT (vmx.c 496de4ac…, the tree the unit was cut from)
# ============================================================================================
# AWIG-RENAME-BULK: two commits. HIST_COMMIT is the dispatch head of RE-CUT 5 and 6 (vmx.c at it is the same bytes as at RE-CUT 6's A0 head: BASE_VMX_SHA below),
# read as a HISTORICAL sample through the era reader (the hash pin and the word-invariant count deltas between the pre-unit tree and the head need the real pre-unit text).
# BASE_COMMIT is the tree the renamed source began from: the equality pins (beside the marked lines, the family cuts, no removed line) compare with it.
HIST_COMMIT = "ebe698e9c6eaf9d61ec3a543c9a1e6b6c12c926d"
BASE_COMMIT = rebase_pin.REBASE_COMMIT
BASE_VMX_SHA = "496de4ac898e5dcbf65e1f2a9dc90b60840dc40650f66111e3f767571388f048"
EV5 = os.path.join(EVD, "C9-P3m4d1-SWITCHED-MEANS-THE-ENABLE-TOOK-OR-THE-FUNCTION-IS-PUT-BACK-AS-FOUND")
DRIVER = os.path.join(EV5, "recut5_trial_driver.py")      # the cut-5 driver, unchanged: it reads the REAL spans out of the vmx.c it is given (the d regions with the nested d1 region, the e pure span, the e decision, the d1 reconcile)
FIVE = ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3m4d1", "sh1_p5i", "sh1_p5t", "sh1_p5k", "sh1_s3b", "sw6_t2", "sh1_sw6t0", "sh1_k3", "sh1_k5", "sh1_k7", "sh1_k8", "sh1_k9", "sh1_k11", "sh1_k12", "sh1_k13", "sh1_k14", "sh1_k15", "sh1_k25", "sh1_k24", "sh1_k27")      # the registry as it stands, in landing order (AWIG-SH1 P5I, P5T, P5K and S3B appended their marks)
_E_REGION = re.compile(r"/\* C9-P3m4e BEGIN.*?/\* C9-P3m4e END \*/\n\n", re.S)
_D_REGION = re.compile(r"/\* C9-P3m4d BEGIN.*?/\* C9-P3m4d END \*/\n\n", re.S)
_D1_REGION = re.compile(r"/\* C9-P3m4d1 BEGIN.*?/\* C9-P3m4d1 END \*/\n\n", re.S)
N_D1_REGIONS = 2
N_D1_SINGLES = 10        # the ten single marked lines; the two regions are counted apart
N_D1_ADDED = 95          # 85 lines in the two regions (50 and 35, each with its blank line) and the ten single lines
# the ten single marked lines, each by the text it begins with (one each)
D1_SITES = ("const char *d1why;", "#define P3M4D_R_ENABLE ", "#ifndef PLANT_P3M4D1_NO_ENABLE_MSI ", "#ifndef PLANT_P3M4D1_NO_ENABLE_MSIX ", "case P3M4D_R_ENABLE:",
            "if (p3m4d1_refused(st, f)) { p3m4d1_putback(st, f); f->switched = 0; g_p3m4d_nsw--; }", "p3m4e_st.d1why = L->dv.why;", "if (lnx) { p3m4d1_reconcile(LNX(), &p3m4e_st); }")


def _git_base_vmx(commit=None):
    """AWIG-RENAME-R1: vmx.c at BASE_COMMIT (or at `commit`) through the era reader (either layout); None only when the commit is absent; a path absent at a present commit FAILS (tests/era_base.py)."""
    commit = commit or BASE_COMMIT
    return era_base.base_text(commit, "src/awigos/body/vmx.c") if era_base.commit_present(commit) else None


def run_driver(vmx_text, args, flags=""):
    """the driver (evidence): the real spans of the source compiled by the host and driven over the model; its full stdout, or None when there is no compiler"""
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    d = tempfile.mkdtemp(prefix="p3m4d1-drv-")
    try:
        f = os.path.join(d, "vmx.c")
        with open(f, "w", encoding="utf-8") as h:
            h.write(vmx_text)
        env = dict(os.environ, D1_FLAGS=flags)
        r = subprocess.run([sys.executable, DRIVER, f] + [str(a) for a in args], capture_output=True, timeout=180, env=env)
        return r.stdout.decode(errors="replace") + ("\nDRIVER-STDERR " + r.stderr.decode(errors="replace")[-400:] if r.returncode else "")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def substring_count_lines(text):
    """the d module's OLD count (a plain substring: the code lines outside the d regions that CONTAIN C9-P3m4d): the hazard of a mark that is a prefix of another (rule 35)"""
    cut = _D_REGION.sub("", text)
    return [ln.strip() for ln in cut.split("\n") if "C9-P3m4d" in ln and not ln.lstrip().startswith(("*", "/*"))]


def whole_mark_count_lines(text):
    """the d module's re-pointed count (C9-P3m4d followed by a word boundary, the registry's own form)"""
    cut = _D_REGION.sub("", text)
    return [ln.strip() for ln in cut.split("\n") if re.search(r"C9-P3m4d\b", ln) and not ln.lstrip().startswith(("*", "/*"))]


def _strip_comments(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def _body(text, head):
    """the text of the function whose definition line begins with `head`, to its closing brace on a line of its own (comments stripped); '' when absent"""
    t = _strip_comments(text)
    i = t.find(head)
    if i < 0:
        return ""
    j = t.find("\n}\n", i)
    return t[i:j + 3] if j >= 0 else t[i:]


def writer_problems(text):
    """the property the d module's writer-callers pin guards, kept for the put-back (plan A4 (b) (4)): the put-back holds exactly ONE call of the device writer, is defined once and called once, and the one
    call lies inside p3m4d_open's body, which returns first when the service is not armed (so an unarmed boot issues no device write for the new caller either)."""
    t = _strip_comments(text)
    out = []
    put = _body(text, "static void p3m4d1_putback(")
    if not put:
        return ["p3m4d1_putback is not defined"]
    n = len(re.findall(r"\bp3m4d_wr\(", put))
    if n != 1:
        out.append("the put-back holds %d calls of the writer, not 1" % n)
    if len(re.findall(r"\bp3m4d1_putback\(", t)) != 2:
        out.append("p3m4d1_putback is not defined once and called once (%d mentions with a paren)" % len(re.findall(r"\bp3m4d1_putback\(", t)))
    opn = _body(text, "static void p3m4d_open(")
    if len(re.findall(r"\bp3m4d1_putback\(", opn)) != 1:
        out.append("the one call of the put-back does not lie inside p3m4d_open's body")
    if not re.match(r"static void p3m4d_open\(struct lnx \*L\) \{\s*if \(!g_p3m4d_on\) \{ return; \}", opn):
        out.append("p3m4d_open does not begin by returning when the service is not armed")
    # no other function than the put-back, the open and the close names the writer
    owners = []
    for m in re.finditer(r"\bp3m4d_wr\(", t):
        k = t.rfind("\nstatic ", 0, m.start())
        owners.append(t[k + 1:t.index("(", k)].split()[-1] if k >= 0 else "?")
    if sorted(set(owners)) != ["p3m4d1_putback", "p3m4d_close", "p3m4d_open", "p3m4d_wr"]:
        out.append("the writer is named by %r" % sorted(set(owners)))
    return out


class TestARecut6TheLandedEdit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _git_base_vmx()
        cls.hist = _git_base_vmx(HIST_COMMIT)
        if cls.base is None or cls.hist is None:
            raise unittest.SkipTest("SKIP NO-GIT: the base source is taken from the dispatch head")
        cls.now = _read(VMX_C)

    def test_the_base_is_the_tree_the_unit_was_cut_from(self):
        import hashlib
        self.assertEqual(hashlib.sha256(self.hist.encode("utf-8")).hexdigest(), BASE_VMX_SHA)

    def test_everything_outside_the_marked_lines_is_the_base_no_base_line_is_removed_and_the_counting_line_stands(self):
        b, n = self.base.split("\n"), self.now.split("\n")
        self.assertEqual(pin_family.beside(self.now, "C9-P3m4d1"), pin_family.beside(self.base, "C9-P3m4d1"))
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", BASE_COMMIT, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        removed = [ln for ln in r.stdout.decode().splitlines() if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "the unit is purely additive: it removes and changes no base line")
        self.assertEqual(self.now.count("        f->switched = 1; g_p3m4d_nsw++;\n"), 1)
        self.assertEqual(self.base.count("        f->switched = 1; g_p3m4d_nsw++;\n"), 1)
        i = n.index("        f->switched = 1; g_p3m4d_nsw++;")
        self.assertTrue(n[i + 1].lstrip().startswith("if (p3m4d1_refused(st, f)) {") and "C9-P3m4d1" in n[i + 1], "the gate stands on the line AFTER the counting line")
        # the check can fail: the same source with one added line stripped of its mark, and with one base line changed, is not the base beside the pin
        sab = self.now.replace("    if (lnx) { p3m4d1_reconcile(LNX(), &p3m4e_st); }   /* C9-P3m4d1 */\n", "    if (lnx) { p3m4d1_reconcile(LNX(), &p3m4e_st); }\n", 1)
        self.assertNotEqual(sab, self.now)
        self.assertNotEqual(pin_family.beside(sab, "C9-P3m4d1"), pin_family.beside(self.base, "C9-P3m4d1"))
        self.assertNotEqual(pin_family.beside(self.now.replace("        f->switched = 1; g_p3m4d_nsw++;\n", "        f->switched = 1; g_p3m4d_nsw += 1;\n", 1), "C9-P3m4d1"), pin_family.beside(self.base, "C9-P3m4d1"))

    def test_the_d1_lines_are_two_regions_and_ten_single_lines_at_named_sites(self):
        regs = _D1_REGION.findall(self.now)
        self.assertEqual((len(re.findall(r"/\* C9-P3m4d1 BEGIN", self.now)), len(re.findall(r"/\* C9-P3m4d1 END \*/\n\n", self.now)), len(regs)), (N_D1_REGIONS, N_D1_REGIONS, N_D1_REGIONS))
        singles = [ln.strip() for ln in _D1_REGION.sub("", self.now).split("\n") if re.search(r"C9-P3m4d1\b", ln)]
        self.assertEqual(len(singles), N_D1_SINGLES, singles)
        for w in D1_SITES:
            self.assertEqual(sum(1 for ln in singles if ln.startswith(w)), 1, w)
        self.assertEqual(sum(1 for ln in singles if ln.startswith("#endif")), 2)
        self.assertEqual(sum(r.count("\n") for r in regs) + len(singles), N_D1_ADDED)
        # the first region lies inside the C9-P3m4d body region (before p3m4d_open), the second after the C9-P3m4e late region and before the box's timer
        dreg = _D_REGION.findall(self.now)
        self.assertEqual(sum(1 for r in dreg if "/* C9-P3m4d1 BEGIN" in r), 1)
        self.assertLess(self.now.index("static void p3m4d1_reconcile("), self.now.index("/* The box's own timer expired."))
        self.assertGreater(self.now.index("static void p3m4d1_reconcile("), self.now.rindex("/* C9-P3m4e END */"))
        # the call order in box_run: the save, the decision, the line open, the application, the reconcile, the e open
        order = [self.now.index(w) for w in ("p3m4e_st.d1why = L->dv.why;", "p3m4e_decide(L, &p3m4e_st, p3m4e_lent);", "if (lnx) { dvx_open(LNX()); }", "if (lnx) { p3m4d_open(LNX()); }",
                                             "if (lnx) { p3m4d1_reconcile(LNX(), &p3m4e_st); }", "if (lnx) { p3m4e_open(&p3m4e_st); }")]
        self.assertEqual(order, sorted(order))
        # a surplus marked line is counted, a missing mark is not a d1 line
        more = self.now.replace("p3m4e_st.d1why = L->dv.why;              /* C9-P3m4d1 */\n", "p3m4e_st.d1why = L->dv.why;              /* C9-P3m4d1 */\n    int x_; /* C9-P3m4d1 */\n", 1)
        self.assertNotEqual(more, self.now)
        self.assertEqual(len([ln for ln in _D1_REGION.sub("", more).split("\n") if re.search(r"C9-P3m4d1\b", ln)]), N_D1_SINGLES + 1)

    def test_the_put_back_holds_exactly_one_writer_call_defined_once_called_once_inside_p3m4d_open(self):
        self.assertEqual(writer_problems(self.now), [])
        # plants: a second writer call in the put-back; the put-back called from a second place (outside p3m4d_open); the put-back's one call moved out of p3m4d_open; a call of the writer in a new function; open without its armed return
        call = "        if (p3m4d_wr(f, o, f->prior[k - 1u])) { st->nrest++; }\n"
        self.assertEqual(self.now.count(call), 2)
        k = self.now.index(call, self.now.index("static void p3m4d1_putback("))
        for name, planted in (("a second writer call in the put-back", self.now[:k] + call + self.now[k:]),
                              ("the put-back called from the close", self.now.replace("    struct p3m4d_state *st = g_p3m4d_st;                     /* box_run's frame (set at the bring-up) */\n    for (uint32_t i = 0; i < 2u; i++) {\n        struct p3m4d_fn *f = &st->fn[i];\n        if (!f->switched) { continue; }",
                                                                                   "    struct p3m4d_state *st = g_p3m4d_st;                     /* box_run's frame (set at the bring-up) */\n    for (uint32_t i = 0; i < 2u; i++) {\n        struct p3m4d_fn *f = &st->fn[i];\n        p3m4d1_putback(st, f);\n        if (!f->switched) { continue; }", 1)),
                              ("the put-back's call moved out of p3m4d_open", self.now.replace("        if (p3m4d1_refused(st, f)) { p3m4d1_putback(st, f); f->switched = 0; g_p3m4d_nsw--; }   /* C9-P3m4d1 */\n",
                                                                                                "        if (p3m4d1_refused(st, f)) { f->switched = 0; g_p3m4d_nsw--; }   /* C9-P3m4d1 */\n", 1).replace("static void p3m4d_close(struct lnx *L) {\n", "static void p3m4d_close(struct lnx *L) {\n    if (0) { p3m4d1_putback(g_p3m4d_st, &g_p3m4d_st->fn[0]); }\n", 1)),
                              ("a writer call in another function", self.now.replace("static void p3m4d1_putback(", "static void p3m4d1_other(struct p3m4d_fn *f, const struct p3m4d_op *o) { (void)p3m4d_wr(f, o, 0u); }\nstatic void p3m4d1_putback(", 1)),
                              ("p3m4d_open without its armed return", self.now.replace("static void p3m4d_open(struct lnx *L) {\n    if (!g_p3m4d_on) { return; }\n", "static void p3m4d_open(struct lnx *L) {\n", 1))):
            self.assertNotEqual(planted, self.now, name)
            self.assertTrue(writer_problems(planted), name)

    def test_the_old_substring_counts_are_the_hazard_rule_35_names_and_the_re_pointed_counts_hold(self):
        # the d module's mark count: the plain substring reads the d1 lines outside d's regions as d's (the mark C9-P3m4d1 BEGINS with C9-P3m4d); the whole-mark count does not
        self.assertEqual((len(substring_count_lines(self.hist)), len(whole_mark_count_lines(self.hist))), (8, 8))
        self.assertEqual(len(whole_mark_count_lines(self.now)), 8)
        self.assertEqual(len(substring_count_lines(self.now)), 11, "the plain-substring count reads three d1 lines (the struct field, the save, the reconcile call) as d's: rule 35")
        # the d module's writer-caller count: 3 in the base, 4 in the whole product text (the put-back's one), 3 outside the d1 lines
        wr = lambda x: len(re.findall(r"\bp3m4d_wr\(", _strip_comments(x)))
        self.assertEqual((wr(self.hist), wr(self.now)), (3, 4))
        self.assertEqual(wr(pin_family.beside(self.now, "C9-P3m4d1")), 3)
        # the e module's pinned region: identical in base and now but for the one struct field of the first region; its marked-line list is the same ten lines; the file-wide stores into the shadow header are 2 and 3
        eb, et = _E_REGION.findall(self.hist), _E_REGION.findall(self.now)
        self.assertEqual((len(eb), len(et)), (2, 2))
        self.assertEqual(eb[1], et[1], "the late C9-P3m4e region is byte-equal: the e module's store and cx[ counts do not move")
        self.assertEqual([ln for ln in et[0].split("\n") if ln not in set(eb[0].split("\n"))], [ln for ln in et[0].split("\n") if "d1why" in ln])
        e_lines = lambda x: [ln.strip() for ln in _E_REGION.sub("", x).split("\n") if "C9-P3m4e" in ln and not ln.lstrip().startswith(("*", "/*"))]
        self.assertEqual(len(e_lines(self.hist)), 10)
        self.assertEqual(e_lines(self.now), e_lines(self.hist), "the e module's marked-line list is the same ten lines")
        st = lambda x: len(re.findall(r"cx\[0x3C\]\s*=(?!=)", _strip_comments(x)))
        self.assertEqual((st(self.hist), st(self.now)), (2, 3))

    def test_the_five_family_cuts_equal_the_base(self):
        saved = pin_family.FAMILY
        try:
            self.assertEqual(pin_family.FAMILY, FIVE)
            for own in FIVE[:FIVE.index("sh1_p5k")]:      # the cut of sh1_p5k and of every later mark leaves the earlier parts' lines in vmx.c, which the base lacks: those cuts are read in their own modules against their start commits (AWIG-SH1 P5K, S3B)
                self.assertEqual(pin_family.beside(self.now, own), pin_family.beside(self.base, own), own)
        finally:
            pin_family.FAMILY = saved

    def test_the_cure_over_the_real_spans_six_scenarios(self):
        out = {k: run_driver(self.now, a, f) for k, (a, f) in {
            "S1": ((0, 0, 0, 1), ""), "S2": ((0, 0, 1, 1), ""), "S3": ((0, 3, 0, 1), ""), "S4": ((1, 2, 2, 1), ""), "S5": ((0, 1, 1, 0), ""),
            "S6": ((0, 0, 1, 0), "-DSCENARIO_P3M4B_NO_LINE")}.items()}
        if out["S1"] is None:
            self.skipTest("SKIP NO-COMPILER")
        for k, v in out.items():
            self.assertNotIn("DRIVER-STDERR", v, k)
        wires = lambda v: [ln for ln in v.split("\n") if ln.startswith("BOX-IRQ-WIRE:")]
        # S1 every enable takes: SILENT (no refusal, no second wire line, the host line not opened), both counted
        self.assertIn("-- after p3m4d_open: switched=2 refused=0", out["S1"])
        self.assertEqual(len(wires(out["S1"])), 1)
        self.assertIn("hostirq_open calls=0 (+0)", out["S1"])
        self.assertNotIn("REFUSED", out["S1"])
        # S2 the second function's enable never takes (the legacy line was wired): REFUSED with its reason, put back (every AFTER line EQUAL), not counted, a SECOND wire line, the host line opened ONCE
        s2 = out["S2"]
        self.assertIn("-- after p3m4d_open: switched=1 refused=1", s2)
        self.assertRegex(s2, r"P3M4D-BLOCK: fn=00:08\.0 REFUSED: the enable did not take: the control word reads back 0x0000000000000040;")
        self.assertEqual(len(wires(s2)), 2)
        self.assertTrue(wires(s2)[1].startswith("BOX-IRQ-WIRE: line=11 "))
        self.assertIn("hostirq_open calls=1 (+1)", s2)
        self.assertEqual(len(re.findall(r"P3M4D-AFTER fn=00:08\.0 .* EQUAL", s2)), 5)
        self.assertNotIn("DIFFERENT", s2)
        self.assertIn("P3M4E-LINE: virtual-line=11 (slave bit 3); switched=1 legacy-line=open for the presented function that is not switched", s2)
        # S3 the MSI-X function mask forced set: refused although bit 15 is set
        self.assertRegex(out["S3"], r"fn=00:04\.0 REFUSED: the enable did not take: the control word reads back 0x000000000000c00f")
        # S4 a READ-ONLY bit differs while the enable bit takes: SWITCHED (a whole-word equality would refuse)
        self.assertIn("-- after p3m4d_open: switched=2 refused=0", out["S4"])
        self.assertNotIn("REFUSED", out["S4"])
        # S5 neither takes and no line was wired: nothing switched, the original reason printed on the second line
        self.assertIn("-- after p3m4d_open: switched=0 refused=2", out["S5"])
        self.assertEqual(len(wires(out["S5"])), 2)
        self.assertIn("not wired: the controller's interrupt-line byte is not a slave line", wires(out["S5"])[1])
        # S6 the NO-LINE MIXED shape: one confirmed, one refused; the refused one's header byte (0xff, the stand-in) is given back; the SAVED reason is printed, never 'unknown'; nothing is opened
        s6 = out["S6"]
        self.assertIn("-- after p3m4d_open: switched=1 refused=1", s6)
        self.assertIn("hdr0=11 hdr1=255", s6)
        self.assertIn("hostirq_open calls=0 (+0)", s6)
        self.assertEqual(len(wires(s6)), 2)
        self.assertNotIn("unknown", wires(s6)[1])
        self.assertIn("not wired: the controller's interrupt-line byte is not a slave line", wires(s6)[1])

    def test_each_plant_changes_the_outcome_a_check_that_can_fail(self):
        base_s2 = run_driver(self.now, (0, 0, 1, 1))
        if base_s2 is None:
            self.skipTest("SKIP NO-COMPILER")
        # the gate removed: the function whose enable did not take is COUNTED switched
        p1 = run_driver(self.now, (0, 0, 1, 1), "-DPLANT_P3M4D1_NO_GATE")
        self.assertIn("-- after p3m4d_open: switched=2 refused=0", p1)
        self.assertNotIn("REFUSED", p1)
        self.assertIn("-- after p3m4d_open: switched=1 refused=1", base_s2)
        # the restore removed: the refused function's writes are NOT undone (the AFTER lines are DIFFERENT, the put-back rows say so)
        p2 = run_driver(self.now, (0, 0, 1, 1), "-DPLANT_P3M4D1_NO_RESTORE")
        self.assertIn("NOT RESTORED (the plant)", p2)
        self.assertRegex(p2, r"P3M4D-AFTER fn=00:08\.0 .* DIFFERENT")
        self.assertNotIn("DIFFERENT", base_s2)
        # the wrong bit (MSI bit 1): a function whose enable TOOK is refused
        p3 = run_driver(self.now, (1, 0, 0, 1), "-DPLANT_P3M4D1_WRONG_BIT")
        self.assertRegex(p3, r"fn=00:04\.0 REFUSED")
        self.assertNotIn("REFUSED", run_driver(self.now, (1, 0, 0, 1)))
        # the reconcile removed: the legacy line stays closed for the refused function, the header decision still counts two
        p4 = run_driver(self.now, (0, 0, 1, 1), "-DPLANT_P3M4D1_NO_RECONCILE")
        self.assertIn("hostirq_open calls=0 (+0)", p4)
        self.assertIn("v.nsw=2 v.all=1", p4)
        self.assertEqual(len([ln for ln in p4.split("\n") if ln.startswith("BOX-IRQ-WIRE:")]), 1)
        # the saved reason not given back: the no-line mixed cell prints `not wired: unknown`
        p5 = run_driver(self.now, (0, 0, 1, 0), "-DSCENARIO_P3M4B_NO_LINE -DPLANT_P3M4D1_NO_REASON")
        self.assertIn("BOX-IRQ-WIRE: not wired: unknown", p5)
        self.assertNotIn("BOX-IRQ-WIRE: not wired: unknown", run_driver(self.now, (0, 0, 1, 0), "-DSCENARIO_P3M4B_NO_LINE"))
        # the per-kind plant wrappers (the lab's way to fail ONE kind): the plain-MSI function's enable op is omitted under _MSI, the MSI-X one under _MSIX
        m = run_driver(self.now, (1, 0, 0, 1), "-DPLANT_P3M4D1_NO_ENABLE_MSI")
        self.assertRegex(m, r"fn=00:04\.0 REFUSED")
        self.assertNotRegex(m, r"fn=00:08\.0 REFUSED")
        x = run_driver(self.now, (1, 0, 0, 1), "-DPLANT_P3M4D1_NO_ENABLE_MSIX")
        self.assertRegex(x, r"fn=00:08\.0 REFUSED")
        self.assertNotRegex(x, r"fn=00:04\.0 REFUSED")


# ============================================================================================
# THE LAB CELLS ON THE REAL TOOL (RE-CUT 6, A2): the cell definitions, the checkers (pure over a cell's serial, each shown to red on a mutated copy), the filed cells (host), the fresh boots (guest-gated)
# ============================================================================================
CELLS6 = os.path.join(EV5, "recut6-cells")
E_EVD = os.path.join(EVD, "C9-P3m4e-THE-GUEST-IS-SHOWN-A-LINE-FOR-EVERY-MESSAGE-THE-HOST-RECEIVES", "cells")


def register_cells(m4d):
    """the cells this unit adds to the C9-P3m4d module's cell machinery (its SHAPES and CELL_DEFS), added for the length of a boot batch and taken out again by unregister_cells:
    d1-noenable-both   the MSI-X USB controller and the NVMe disk, the enable ops of BOTH left out (PLANT_P3M4D_NO_ENABLE): both refused, put back, both on the legacy line (A2 (i), both sectors read)
    d1-mixed           the NO-LINE shape (the real line byte read as 0xff), a plain-MSI USB controller and the NVMe disk, the NVMe's MSI-X enable alone left out (PLANT_P3M4D1_NO_ENABLE_MSIX): A2 (iv)
    d1-mixkind-ok      the same shape with no plant: both enables take, both switched (the control of d1-mixed)"""
    m4d.SHAPES["mixkind"] = m4d._NEC % ",msix=off" + " " + m4d.p3m1.NVME_DRIVE + ",addr=0x8"
    m4d.CELL_DEFS["d1-noenable-both"] = ("both", "PLANT_P3M4D_NO_ENABLE -D" + m4d.FLAG, False, 330)
    m4d.CELL_DEFS["d1-mixed"] = ("mixkind", "PLANT_P3M4D1_NO_ENABLE_MSIX -D" + m4d.FLAG + " -DSCENARIO_P3M4B_NO_LINE", False, 330)
    m4d.CELL_DEFS["d1-mixkind-ok"] = ("mixkind", m4d.FLAG + " -DSCENARIO_P3M4B_NO_LINE", False, 330)


def unregister_cells(m4d):
    m4d.SHAPES.pop("mixkind", None)
    for k in ("d1-noenable-both", "d1-mixed", "d1-mixkind-ok"):
        m4d.CELL_DEFS.pop(k, None)


def _filed6(name, folder=None):
    sp = os.path.join(folder or CELLS6, "S-%s.txt" % name)
    return _read(sp) if os.path.exists(sp) else None


def _filed6_q(name):
    qp = os.path.join(CELLS6, "Q-%s.txt" % name)
    return _read(qp) if os.path.exists(qp) else ""


def cure_problems(serial, refused=(), switched=0, second_wire=None, completes=True):
    """what is wrong with a cell that ran the cure, as the plan A2 states it (a list; empty when the cell is exactly as stated):
    refused       the bdfs that carry the printed refusal `the enable did not take: the control word reads back` (exactly these), each put back as found: every P3M4D-AFTER line EQUAL, none DIFFERENT anywhere
    switched      the P3M4D-FINAL count of switched functions; refused= is len(refused)
    second_wire   None: no refusal, exactly ONE BOX-IRQ-WIRE line; 'open': a second line that opens the host's line (`line=`); 'reason': a second line that is the saved not-wired reason, never `unknown`
    completes     the guest ended by its own HLT and read the USB disk's sector; a stop by the lab's time rule is the old stall"""
    bad = []
    ls = serial.split("\n")
    ref_rows = [ln for ln in ls if ln.startswith("P3M4D-BLOCK: fn=") and "REFUSED: the enable did not take: the control word reads back" in ln]
    got = sorted(re.match(r"P3M4D-BLOCK: fn=(\S+)", ln).group(1) for ln in ref_rows)
    if got != sorted(refused):
        bad.append("the enable-refusal rows name %r, expected %r" % (got, sorted(refused)))
    if "DIFFERENT" in serial:
        bad.append("a P3M4D-AFTER line reads DIFFERENT: a put-back is not as found")
    if refused and not any("P3M4D-AFTER fn=%s" % r in ln and ln.endswith(" EQUAL") for r in refused for ln in ls):
        bad.append("no EQUAL after-line for a refused function")
    for r in refused:      # A3: in a refused cell the writes are the planned ones, then their reverse (the put-back's rows run n = N .. 1)
        w = [int(m.group(1)) for ln in ls for m in [re.match(r"P3M4D-W fn=%s n=(\d+) " % re.escape(r), ln)] if m]
        rv = [int(m.group(1)) for ln in ls for m in [re.match(r"P3M4D-R fn=%s n=(\d+) " % re.escape(r), ln)] if m]
        if not w or w != list(range(1, len(w) + 1)) or rv != list(reversed(w)):
            bad.append("%s: the writes %r and the put-back %r are not the planned ones then their reverse" % (r, w, rv))
    fin = [ln for ln in ls if ln.startswith("P3M4D-FINAL:")]
    if len(fin) != 1:
        bad.append("P3M4D-FINAL appears %d times" % len(fin))
    elif not re.search(r"switched=%d refused=%d " % (switched, len(refused)), fin[0]):
        bad.append("P3M4D-FINAL is %r, expected switched=%d refused=%d" % (fin[0][:90], switched, len(refused)))
    wires = [ln for ln in ls if ln.startswith("BOX-IRQ-WIRE:")]
    if second_wire is None:
        if len(wires) != 1:
            bad.append("%d BOX-IRQ-WIRE lines, expected exactly one (the reconcile is silent when every enable took)" % len(wires))
    else:
        if len(wires) != 2:
            bad.append("%d BOX-IRQ-WIRE lines, expected two (the second is the cure made visible)" % len(wires))
        elif second_wire == "open" and not wires[1].startswith("BOX-IRQ-WIRE: line="):
            bad.append("the second wire line does not open the host's line: %r" % wires[1][:90])
        elif second_wire == "reason" and ("unknown" in wires[1] or "not wired: the controller's interrupt-line byte is not a slave line" not in wires[1]):
            bad.append("the second wire line is not the saved reason: %r" % wires[1][:120])
    if completes:
        if "BOX: guest stopped (HLT)" not in serial:
            bad.append("the guest did not end by its own HLT")
        if "P3M4D scenario stop (time)" in serial:
            bad.append("the lab's time rule stopped the guest: the stall")
        if not re.search(r"H3-SECTOR /dev/sda read=512 ", serial):
            bad.append("the USB disk's sector was not read")
    if switched:
        # the e unit's own accounting: every host vector is raised once; a raise onto a pending one is merged (the line holds one request); what was injected was handled
        m = re.search(r"^P3M4E-FINAL: .*host-vectors=(\d+) vectors-counted=(\d+) virtual-raises=(\d+) raised-onto-pending=(\d+) injected=(\d+) handled=(\d+) ", serial, flags=re.M)
        v = [int(x) for x in m.groups()] if m else None
        if not v or not (v[0] == v[1] == v[2] == v[4] + v[3]) or v[4] != v[5] or v[0] == 0:
            bad.append("P3M4E-FINAL: the switched function was not served by messages (host-vectors, counted, raises, merged, injected, handled): %r" % (v,))
    if second_wire == "open" and refused:
        m = re.search(r"^BOX-IRQ-DEV: line=\d+ host-received=(\d+) injected=(\d+) handled=(\d+)", serial, flags=re.M)
        if not m or not (m.group(1) == m.group(2) == m.group(3)) or int(m.group(1)) == 0:
            bad.append("the refused function was not served on the legacy line: %r" % ((m.groups() if m else None),))
    return bad


def screen_lines(serial):
    """the lines of a flagged cell that the unchanged path must keep, with the counters, the digits that vary and the message address (it carries the host CPU's APIC id) masked: the block, the writes, the put-backs, the after-lines,
    the wire line, the line decision, the final lines and the sector reads"""
    keep = ("P3M4D-BLOCK", "P3M4D-W ", "P3M4D-R ", "P3M4D-AFTER", "P3M4D-FINAL", "P3M4E-LINE", "P3M4E-FINAL", "BOX-IRQ-WIRE", "BOX-IRQ-DEV")
    out = []
    for ln in serial.split("\n"):
        if ln.startswith(keep) or "H3-SECTOR" in ln:
            ln = re.sub(r"fee[0-9a-f]{2}000", "feeXX000", ln)
            ln = re.sub(r"destination=0x[0-9a-f]+", "destination=#", ln)
            if ln.startswith(("P3M4D-FINAL", "P3M4E-FINAL", "BOX-IRQ-DEV")):
                ln = re.sub(r"=\d+", "=#", ln)
            out.append(ln)
    return out


class TestTheLabCellsFiled(unittest.TestCase):
    """the cells booted on the real tool at the unit's hand (recut6-cells/), read by the checkers above; each checker shown to red on a mutated copy of the cell it passes"""
    def _need(self, *names):
        got = [_filed6(n) for n in names]
        if any(g is None for g in got):
            self.skipTest("SKIP NO-CELLS: %s not filed" % [n for n, g in zip(names, got) if g is None])
        return got

    def test_a2_i_the_flipped_cell_completes_refused_put_back_and_on_the_legacy_line(self):
        s, = self._need("p-noenable")
        self.assertEqual(cure_problems(s, refused=("00:04.0",), switched=0, second_wire="open"), [])
        # the control, the same cell without the plant (the plain-MSI controller, every enable taking), is silent: one wire line, switched
        c, = self._need("f-msi")
        self.assertEqual(cure_problems(c, refused=(), switched=1, second_wire=None), [])
        # the checker can fail: each mutation of the flipped cell reds it
        for name, bad in (("the second wire line gone", s.replace("BOX-IRQ-WIRE: line=11", "BOX-X: line=11", 1)),
                          ("an after-line DIFFERENT", s.replace("as-found=0x0000000000000000 EQUAL", "as-found=0x0000000000000001 DIFFERENT", 1)),
                          ("the guest stopped by the time rule", s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (P3M4D scenario stop (time))", 1)),
                          ("the refusal row gone", s.replace("REFUSED: the enable did not take", "REFUSED: no refusal", 1)),
                          ("counted switched", s.replace("P3M4D-FINAL: switched=0 refused=1", "P3M4D-FINAL: switched=1 refused=0", 1)),
                          ("the sector not read", s.replace("H3-SECTOR /dev/sda read=512 ", "H3-SECTOR /dev/sda open-failed ", 1)),
                          ("the put-back not in reverse order", s.replace("P3M4D-R fn=00:04.0 n=1 ", "P3M4D-R fn=00:04.0 n=9 ", 1).replace("P3M4D-R fn=00:04.0 n=3 ", "P3M4D-R fn=00:04.0 n=1 ", 1).replace("P3M4D-R fn=00:04.0 n=9 ", "P3M4D-R fn=00:04.0 n=3 ", 1))):
            self.assertNotEqual(bad, s, name)
            self.assertTrue(cure_problems(bad, refused=("00:04.0",), switched=0, second_wire="open"), name)
        self.assertTrue(cure_problems(s, refused=(), switched=0, second_wire=None), "a refused cell is not the silent one")

    def test_a2_i_both_functions_refused_both_sectors_read(self):
        s, = self._need("d1-noenable-both")
        self.assertEqual(cure_problems(s, refused=("00:04.0", "00:08.0"), switched=0, second_wire="open"), [])
        self.assertRegex(s, r"H3-SECTOR /dev/nvme0n1 read=512 ")
        self.assertTrue(cure_problems(s.replace("REFUSED: the enable did not take", "REFUSED: x", 1), refused=("00:04.0", "00:08.0"), switched=0, second_wire="open"))

    def test_a2_iv_the_mixed_cell_on_the_no_line_shape_serves_one_refuses_one_and_prints_the_saved_reason(self):
        s, c = self._need("d1-mixed", "d1-mixkind-ok")
        self.assertEqual(cure_problems(s, refused=("00:08.0",), switched=1, second_wire="reason"), [])
        # the refused no-line function returns to its as-found NOTHING, the machine's own truth: the disk is not there, the USB disk is served by messages (the cap, stated)
        self.assertRegex(s, r"H3-SECTOR /dev/nvme0n1 open-failed")
        self.assertRegex(s, r"P3M4E-LINE: fn=00:04\.0 real-line-byte=255 guest-line-byte=11 ")
        self.assertNotRegex(s, r"P3M4E-LINE: fn=00:08\.0")
        # its header byte was given back: the second function is not among the P3M4E-LINE rows (a function still switched has one)
        self.assertEqual(cure_problems(c, refused=(), switched=2, second_wire=None), [])
        self.assertRegex(c, r"P3M4E-LINE: fn=00:08\.0 ")
        for name, bad in (("the saved reason printed as unknown", s.replace("BOX-IRQ-WIRE: not wired: the controller's interrupt-line byte is not a slave line", "BOX-IRQ-WIRE: not wired: unknown", 1)),
                          ("the refused function counted", s.replace("P3M4D-FINAL: switched=1 refused=1", "P3M4D-FINAL: switched=2 refused=0", 1)),
                          ("the confirmed function not served by messages", re.sub(r"(P3M4E-FINAL: .*injected=)\d+", r"\g<1>0", s, count=1))):
            self.assertNotEqual(bad, s, name)
            self.assertTrue(cure_problems(bad, refused=("00:08.0",), switched=1, second_wire="reason"), name)

    def test_a2_iii_the_unflagged_cell_is_the_pre_edit_boot_beside_the_clock_the_counters_and_the_derived_shift(self):
        import test_c9_p3m4d_a_device_is_switched_over_and_put_back as m4d      # the d unit's own comparison, read as it stands (its sizes tables, its derived shift)
        s, = self._need("u-both")
        b = m4d._filed("b-both", m4d.BASE_CELLS)
        if b is None:
            self.skipTest("SKIP NO-CELLS: the pre-edit twin b-both is not filed")
        q = _filed6_q("u-both")
        self.assertEqual(m4d.unflagged_problems(s, b[0], None, q, b[2], stage=True, sizes=True), [])
        # the comparison can fail: a block line in an unflagged cell, and a changed counter row
        self.assertTrue(m4d.unflagged_problems(s + "P3M4D-BLOCK: begin\n", b[0], None, q, b[2], stage=True, sizes=True))
        self.assertTrue(m4d.unflagged_problems(s.replace("BOX-END: exits=", "BOX-END: extra=1 exits=", 1), b[0], None, q, b[2], stage=True, sizes=True))

    def test_a2_ii_the_unchanged_path_every_enable_taking_equals_the_e_units_screens_beside_the_counters(self):
        pairs = (("f-msi", "e-msi"), ("f-msix", "e-msix"), ("f-nvme", "e-nvme"))
        for mine, theirs in pairs:
            m, e = _filed6(mine), _filed6(theirs, E_EVD)
            if m is None or e is None:
                self.skipTest("SKIP NO-CELLS: %s or %s not filed" % (mine, theirs))
            a, b = screen_lines(m), screen_lines(e)
            self.assertTrue(a, mine)
            self.assertEqual(a, b, "%s differs from the C9-P3m4e tree's %s beside the counters" % (mine, theirs))
            self.assertEqual(cure_problems(m, refused=(), switched=len(re.findall(r"^P3M4E-LINE: fn=", m, flags=re.M)), second_wire=None), [])
            # the comparison can fail: an extra line, and a changed line that is not a counter
            self.assertNotEqual(screen_lines(m.replace("BOX-IRQ-WIRE:", "BOX-IRQ-WIRE: x\nBOX-IRQ-WIRE:", 1)), b)
            self.assertNotEqual(screen_lines(m.replace("(kept: the real byte", "(changed: the real byte", 1) if "(kept: the real byte" in m else m.replace("P3M4D-W fn=", "P3M4D-W fn=X", 1)), b)


class TestGuestCells(unittest.TestCase):
    """the cells of this unit booted fresh on the real tool (the guest-gated class: the caller holds both locks, one boot at a time; the gate tool's job). The cells are registered for the length of the class."""
    @classmethod
    def setUpClass(cls):
        import test_c9_p3m4d_a_device_is_switched_over_and_put_back as m4d      # noqa: E402  (the cell machinery; imported here so the unit's other classes stay light)
        cls.m4d = m4d
        m4d.p3m1._require_guest()
        register_cells(m4d)

    @classmethod
    def tearDownClass(cls):
        unregister_cells(cls.m4d)
        try:
            cls.m4d.p3m1.tearDownModule()
        except Exception:
            pass

    def test_a2_i_the_flipped_cell_completes(self):
        s, m, q = self.m4d.fresh("p-noenable")
        self.assertEqual(cure_problems(s, refused=("00:04.0",), switched=0, second_wire="open"), [])

    def test_a2_i_both_functions_refused_both_sectors_read(self):
        s, m, q = self.m4d.fresh("d1-noenable-both")
        self.assertEqual(cure_problems(s, refused=("00:04.0", "00:08.0"), switched=0, second_wire="open"), [])
        self.assertRegex(s, r"H3-SECTOR /dev/nvme0n1 read=512 ")

    def test_a2_iv_the_mixed_cell_on_the_no_line_shape(self):
        s, m, q = self.m4d.fresh("d1-mixed")
        self.assertEqual(cure_problems(s, refused=("00:08.0",), switched=1, second_wire="reason"), [])
        self.assertRegex(s, r"H3-SECTOR /dev/nvme0n1 open-failed")


if __name__ == "__main__":
    unittest.main()
