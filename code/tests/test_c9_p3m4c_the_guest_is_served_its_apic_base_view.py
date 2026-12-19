# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body hosting a stock guest, answering the guest's reads and writes of the local-interrupt-controller base register from
# a guest-facing value instead of passing the host's value through, so a host that entered x2APIC mode does not end a
# guest that was never offered x2APIC). NON-GOAL: no offensive capability. The body is built and booted in the pinned lab
# guest's nested emulator only, never on real hardware; the one write of the register (the host's own switch to x2APIC mode)
# exists in a lab build only. Validated by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3m4c acceptance — THE GUEST IS SERVED ITS OWN APIC-BASE VIEW WHATEVER MODE THE HOST ENTERED
(planning/exec/C9-P3m4c-THE-GUEST-IS-SERVED-ITS-OWN-APIC-BASE-VIEW-WHATEVER-MODE-THE-HOST-ENTERED.md,
sha256 12dc1d4574a2cba55e9890b26909df06b63726d0078ab02cf88c05e47b8c96fe; archi's countersign and both rulings :7507, mtr's clear :7508).

  F1  a guest read of IA32_APIC_BASE (MSR 0x1B) returns the guest-facing view: the host's value with bit 10 (x2APIC mode) clear, every other bit as held.
  F2  a guest write is SERVED into a one-word shadow and never passed to the host; a later read returns it (bit 10 clear); a write that sets bit 10 ends the guest by name.
  F3  the MSR table's printed line for the row changes by ONE word (`write:not-named` becomes `write:shadow`), no other transcript line.

CLASSES
  TestSourceShape      host: the edit is in vmx.c only (every other body file is the base); beside the unit's marked regions and marked lines vmx.c is the base but for the two lines it replaces; the
                       scenario flag and the plants are not in the product build; the product build writes IA32_APIC_BASE nowhere, the lab build once; the row's read and write directions.
  TestPureDerivation   host: the PURE span compiled with the host's compiler and driven over crafted values (bit 10 set gives the same value with bit 10 clear, bit 10 clear gives the same value,
                       every other bit passes, each bit flipped in turn), with one plant (the read that keeps bit 10) and three source plants.
  TestFiledCells       host: the checkers on the cell serials FILED in the evidence folder, each shown to red on a mutated copy: the unflagged cells against the pre-edit boot, the flagged cell
                       read line by line, the plant that restores the pass-through, the plant that serves the write and returns bit 10.
  TestGuestCells       guest: the same checkers on fresh boots (the P3m1 driver; both locks are the caller's).
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3m4c_the_guest_is_served_its_apic_base_view -v
"""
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
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)
import pin_family  # noqa: E402  (C9-MAINT-44: the family pin's one cut)
import body_boot_guard as bbg  # noqa: E402,F401  (the boots below go through the P3m1 driver, which uses the shared guard)
import test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line as m4b  # noqa: E402  (its helpers read and compare box transcripts)
import test_c9_p3m1_the_box_presents_the_controller_and_the_disk as p3m1  # noqa: E402

BODY = os.path.join(ROOT, "src", "awigos", "body")
VMX_C, BUILD_SH = os.path.join(BODY, "vmx.c"), os.path.join(BODY, "build.sh")
EVID = os.path.join(ROOT, "planning", "evidence", "C9-P3m4c-THE-GUEST-IS-SERVED-ITS-OWN-APIC-BASE-VIEW-WHATEVER-MODE-THE-HOST-ENTERED")
CELLS = os.path.join(EVID, "cells")
BASE_CELLS = os.path.join(EVID, "cells-base")      # the tree before this unit's first edit, booted (the unflagged cells' before side)
# AWIG-RENAME-BULK (SCREEN class, ruled): the guest test that compares a FRESH boot with the pre-edit cell reads the cell re-taken on the renamed tree (scripts/retake_cells.sh writes it); the host tests that compare two FILED cells keep the old pair
BASE_CELLS_RENAMED = os.path.join(EVID + "-renamed", "cells-base")
# the tree the renamed source began from (AWIG-RENAME-BULK re-point); the nothing-else-moves comparison is against it. It was the tree before this
# unit's first edit (HEAD printed before the first edit): "8387634a830c3a6f33b4426bd51aa14ae997d11d"
BASE_COMMIT = rebase_pin.REBASE_COMMIT
# AWIG-RENAME-BULK: the pre-unit commit, read as a HISTORICAL sample (through the era reader) by the checks of what the unit added to a struct
HIST_COMMIT = "8387634a830c3a6f33b4426bd51aa14ae997d11d"
HOST_EXTD = 1 << 10
LAB_BASE = 0xfee00900             # the lab's entered value of IA32_APIC_BASE (the C9-P3m4b close printed it; this unit's cells print it again)

# AWIG-RENAME-BULK: the two lines of vmx.c this unit once REPLACED (a row and a `how` table line) are not in the tree at the rebase commit; the
# comparisons below are now "since the rebase commit nothing outside the marked regions and lines changed, and no line was removed".


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)
_no_comments = m4b._no_comments
pp_text = m4b.pp_text

# C9-P3m4d RE-POINT (archi :7561 point 4, the family mark): this unit's own cut also takes the later units' marks and no wider class. C9-MAINT-44: the cut lives once, in tests/pin_family.py (own mark and every later mark of its FAMILY)


def beside_p3m4c(src, replaced=()):
    """a source without the C9-P3m4c regions, without any line that carries the C9-P3m4c mark and without the lines the unit replaces (`replaced`, the base side only)."""
    return pin_family.beside(src, "C9-P3m4c", replaced=replaced)


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.pp = pp_text("src/awigos/body/vmx.c")
        cls.pp_lab = pp_text("src/awigos/body/vmx.c", ("SCENARIO_P3M4C_HOST_X2APIC",))
        cls.pp_pass = pp_text("src/awigos/body/vmx.c", ("PLANT_P3M4C_PASS_THROUGH",))


    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_beside_the_marked_regions_and_lines_vmx_c_is_the_base_but_for_the_two_replaced_lines(self):
        # AWIG-RENAME-BULK born-clean form: the base is the rebase commit; beside the same marks nothing differs and there is no replaced line to name
        base = _git_show("src/awigos/body/vmx.c")
        self.assertEqual(beside_p3m4c(self.vmx), beside_p3m4c(base))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_the_unit_removes_exactly_the_two_lines_it_replaces(self):
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", BASE_COMMIT, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        removed = [ln[1:] for ln in r.stdout.decode().splitlines() if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [])       # AWIG-RENAME-BULK born-clean form: since the rebase commit no line of vmx.c was removed

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_struct_lnx_gains_no_member_the_state_is_one_file_scope_word(self):
        base = era_base.base_text(HIST_COMMIT, "src/awigos/body/vmx.c") if _GIT_OK else None
        body = lambda t: t[t.index("struct lnx {"):t.index("\n};\n", t.index("struct lnx {"))]
        self.assertEqual(body(self.vmx), body(base))
        self.assertEqual(len(re.findall(r"^static uint64_t g_p3m4c_apicb;", self.vmx, flags=re.M)), 1)

    def test_the_marked_regions_are_two_and_well_formed(self):
        self.assertEqual(len(re.findall(r"/\* C9-P3m4c BEGIN", self.vmx)), 2)
        self.assertEqual(len(re.findall(r"/\* C9-P3m4c END \*/\n\n", self.vmx)), 2)

    def test_neither_the_scenario_flag_nor_a_plant_is_in_the_product_build(self):
        with open(BUILD_SH) as f:
            self.assertNotIn("P3M4C", f.read())
        for flag in ("SCENARIO_P3M4C_HOST_X2APIC", "PLANT_P3M4C_PASS_THROUGH", "PLANT_P3M4C_READ_UNMASKED"):
            self.assertIn(flag, self.vmx, flag)
        for word in ("P3M4C-HOST-APIC-BASE", "P3M4C-GUEST-READ", "P3M4C-GUEST-WRITE", "P3M4C-FINAL", "g_p3m4c_h0", "g_p3m4c_rd"):
            self.assertNotIn(word, self.pp, word)
            self.assertIn(word, self.pp_lab, word)
            self.assertNotIn(word, self.pp_pass, word)

    def test_the_product_build_writes_ia32_apic_base_nowhere_and_the_lab_build_once(self):
        self.assertEqual(re.findall(r"vx_wrmsr\s*\(\s*0x1B", self.pp, flags=re.I), [])
        self.assertEqual(len(re.findall(r"vx_wrmsr\s*\(\s*0x1B", self.pp_lab, flags=re.I)), 1)
        self.assertEqual(len(re.findall(r"vx_wrmsr\s*\(\s*0x1B", self.pp_pass, flags=re.I)), 0)
        # every other write of a model-specific register in the product build takes the register from a variable: the table's host-write rows (below) or on_msr's own `m`
        calls = re.findall(r"vx_wrmsr\s*\(\s*([^,]+),", self.pp)
        self.assertTrue(all(not re.match(r"0x", c.strip(), flags=re.I) or int(c.strip().rstrip("uU"), 16) != 0x1B for c in calls), calls)

    @staticmethod
    def _rows(pp):
        return {int(m[0], 16): (int(m[1]), int(m[2])) for m in re.findall(r"\{\s*0x([0-9A-Fa-f]+)u,\s*(\d+)u,\s*(\d+)u\s*\}", pp)}

    def test_the_rows_read_the_host_and_write_the_shadow_and_no_other_row_is_a_shadow(self):
        rows = self._rows(self.pp)
        self.assertEqual(rows[0x1B], (2, 4), "read: host, write: shadow")
        self.assertEqual([hex(m) for m, (rd, wr) in sorted(rows.items()) if wr == 4], ["0x1b"])
        # the generic host-write loops (the save and the restore) take a row only where the write direction is the host (2): the 0x1B row is not one
        self.assertNotEqual(rows[0x1B][1], 2)
        self.assertEqual(self._rows(self.pp_pass)[0x1B], (2, 0), "the plant restores the old row: read host, write not named")

    def test_the_printed_directions_have_five_names_and_the_new_one_is_shadow(self):
        m = re.search(r'how\[5\] = \{ ([^}]*) \}', self.vmx)
        self.assertIsNotNone(m)
        self.assertEqual(re.findall(r'"([^"]*)"', m.group(1)), ["not-named", "vmcs", "host", "zero", "shadow"])

    def test_the_two_calls_in_on_msr(self):
        self.assertIn("if (m == 0x1Bu) { out = p3m4c_read(out); }", self.vmx)
        self.assertIn("if (how == H_SHADOW && m == 0x1Bu && p3m4c_write(L, v)) { return 1; }", self.vmx)
        self.assertEqual(len(re.findall(r"p3m4c_write\(L, v\)", self.vmx)), 1)
        self.assertEqual(len(re.findall(r"p3m4c_read\(out\)", self.vmx)), 1)


# ============================================================================================
# HOST: THE PURE DERIVATION, COMPILED WITH THE HOST'S COMPILER AND DRIVEN OVER CRAFTED VALUES
# ============================================================================================
def pure_span(text=None):
    src = text if text is not None else _read(VMX_C)
    i = src.index("/* P3M4C-PURE:BEGIN")
    j = src.index("/* P3M4C-PURE:END */") + len("/* P3M4C-PURE:END */")
    return src[i:j]


_DRIVER = r'''
#include <stdint.h>
#include <stdio.h>
%(SPAN)s
#define H (1ull << 63)
int main(void) {
    static const struct { uint64_t host, shadow; } c[] = {
        {0xfee00900ull, 0},                       /* 0  an xAPIC host, nothing written: the host's value, exactly */
        {0xfee00d00ull, 0},                       /* 1  an x2APIC host (bit 10): the same value with bit 10 clear */
        {0xfee00d00ull, 0xfee00100ull | H},       /* 2  the write the spike's guest made (0xfee00100), held: read back as written */
        {0xfee00900ull, 0xfee00100ull | H},       /* 3  the same on an xAPIC host */
        {0xfee00900ull, 0ull | H},                /* 4  a held write of ZERO reads back zero, not the host's value */
        {0xfee00d00ull, 0xfee00500ull | H},       /* 5  a held value that somehow carries bit 10 still reads with bit 10 clear */
        {0xfee00d00ull, 0xfee00100ull},           /* 6  a shadow without the held mark is no write: the host's view */
    };
    for (unsigned k = 0; k < sizeof c / sizeof c[0]; k++) printf("CASE %%u %%llx\n", k, (unsigned long long)p3m4c_view(c[k].host, c[k].shadow));
    printf("CASE 7 %%llx\n", (unsigned long long)p3m4c_view(0xfee00d00ull, p3m4c_hold(0ull)));                  /* 7  a served write of ZERO, held by the unit's own hold: reads back zero */
    printf("CASE 8 %%llx\n", (unsigned long long)p3m4c_view(0xfee00d00ull, p3m4c_hold(0xfee00100ull)));         /* 8  the spike's write, held by the unit's own hold, on an x2APIC host: read back as written */
    for (int b = 0; b < 64; b++) printf("FLIPH %%d %%llx\n", b, (unsigned long long)p3m4c_view(0xfee00900ull ^ (1ull << b), 0));
    for (int b = 0; b < 64; b++) printf("FLIPS %%d %%llx\n", b, (unsigned long long)p3m4c_view(0xfee00d00ull, (0xfee00100ull | H) ^ (1ull << b)));
    for (int b = 0; b < 64; b++) printf("REFUSE %%d %%d\n", b, p3m4c_write_refused(0xfee00100ull ^ (1ull << b)));
    printf("REFUSEX %%d %%d %%d\n", p3m4c_write_refused(0xfee00d00ull), p3m4c_write_refused(0xfee00900ull), p3m4c_write_refused(0xfee00100ull));
    printf("HOLD %%llx %%llx\n", (unsigned long long)p3m4c_hold(0xfee00100ull), (unsigned long long)p3m4c_hold(0ull));
    return 0;
}
'''


def run_pure(span=None, flags=()):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    d = tempfile.mkdtemp(prefix="p3m4c-pure-")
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


def parse_pure(out):
    d = {"CASE": {}, "FLIPH": {}, "FLIPS": {}, "REFUSE": {}}
    other = {}
    for ln in out.splitlines():
        f = ln.split()
        if f[0] == "CASE":
            d["CASE"][int(f[1])] = int(f[2], 16)
        elif f[0] in ("FLIPH", "FLIPS"):
            d[f[0]][int(f[1])] = int(f[2], 16)
        elif f[0] == "REFUSE":
            d["REFUSE"][int(f[1])] = int(f[2])
        else:
            other[f[0]] = tuple(int(x, 16) if f[0] == "HOLD" else int(x) for x in f[1:])
    d.update(other)
    return d


H63 = 1 << 63
# the cases, written here from the rule of the plan (bit 10 cleared, every other bit as held; a held write wins over the host once there is one) and not from the code
EXPECT_CASES = {0: 0xfee00900, 1: 0xfee00900, 2: 0xfee00100, 3: 0xfee00100, 4: 0, 5: 0xfee00100, 6: 0xfee00900, 7: 0, 8: 0xfee00100}


def expected_flip_tables():
    """the output after each single bit of an input is flipped from the base value, from the rule: host bits pass unchanged except bit 10 (cleared whatever it was); the held shadow's bits pass
    unchanged except bit 10 (cleared) and bit 63 (the held mark: cleared, the shadow is no write, the host's view stands)."""
    base_h = 0xfee00900
    fh = {b: (base_h ^ (1 << b)) if b != 10 else base_h for b in range(64)}
    base_s = 0xfee00100
    fs = {b: (base_s ^ (1 << b)) if b not in (10, 63) else base_s for b in range(64)}
    fs[63] = 0xfee00900                      # the held mark cleared: no write, and the host's value 0xfee00d00 reads with bit 10 clear
    return fh, fs


class TestPureDerivation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = run_pure()
        if out is None:
            raise unittest.SkipTest("SKIP NO-COMPILER: no gcc or cc on this host")
        if out.startswith("COMPILE-FAIL"):
            raise AssertionError(out)
        cls.d = parse_pure(out)

    def test_the_crafted_cases_read_as_the_rule_says(self):
        self.assertEqual(self.d["CASE"], EXPECT_CASES)

    def test_bit_10_set_gives_the_same_value_with_bit_10_clear_and_bit_10_clear_gives_the_same_value(self):
        self.assertEqual(self.d["CASE"][1], 0xfee00d00 & ~HOST_EXTD)
        self.assertEqual(self.d["CASE"][0], 0xfee00900)
        self.assertEqual(self.d["CASE"][1], self.d["CASE"][0], "the xAPIC view of the x2APIC host's base is the xAPIC host's value")

    def test_the_spikes_measured_write_is_read_back_as_written_on_either_host(self):
        self.assertEqual(self.d["CASE"][2], 0xfee00100)
        self.assertEqual(self.d["CASE"][3], 0xfee00100)
        self.assertEqual(self.d["HOLD"][0], 0xfee00100 | H63)

    def test_a_held_write_of_zero_is_a_write(self):
        self.assertEqual(self.d["CASE"][4], 0)
        self.assertEqual(self.d["HOLD"][1], H63)

    def test_every_input_bit_flipped_in_turn_changes_the_output_where_the_rule_says_and_nowhere_else(self):
        fh, fs = expected_flip_tables()
        self.assertEqual(self.d["FLIPH"], fh)
        self.assertEqual(self.d["FLIPS"], fs)
        base_h = self.d["CASE"][0]
        self.assertEqual(sorted(b for b, v in self.d["FLIPH"].items() if v == base_h), [10], "bit 10 of the host's value changes nothing the guest sees; 63 other bits do")

    def test_only_a_write_that_sets_bit_10_is_refused_and_each_other_bit_flipped_is_served(self):
        self.assertEqual({b for b, v in self.d["REFUSE"].items() if v}, {10})
        self.assertEqual(self.d["REFUSEX"], (1, 0, 0), "0xfee00d00 asks for x2APIC mode; 0xfee00900 and the spike's 0xfee00100 do not")

    def test_the_span_names_no_body_symbol(self):
        span = _no_comments(pure_span())
        for banned in ("serial_", "vmm_", "rdmsr", "wrmsr", "volatile", "g_p3m4c", "__asm__", "box.", "row_add", "struct lnx"):
            self.assertNotIn(banned, span, banned)

    def test_plant_the_read_that_keeps_bit_10_makes_the_x2apic_cases_read_differently(self):
        out = run_pure(flags=("-DPLANT_P3M4C_READ_UNMASKED",))
        self.assertFalse(out.startswith("COMPILE-FAIL"), out)
        d = parse_pure(out)
        diff = sorted(k for k in EXPECT_CASES if d["CASE"][k] != EXPECT_CASES[k])
        self.assertEqual(diff, [1, 5, 6], "exactly the cases whose held or host value carries bit 10")
        self.assertEqual(d["CASE"][1], 0xfee00d00)
        self.assertNotEqual(d["FLIPH"], expected_flip_tables()[0])

    def test_plant_the_refusal_read_from_the_wrong_bit_makes_the_refusals_read_differently(self):
        span = pure_span()
        planted = span.replace("(v >> 10) & 1u", "(v >> 11) & 1u", 1)
        self.assertNotEqual(planted, span)
        d = parse_pure(run_pure(span=planted))
        self.assertNotEqual({b for b, v in d["REFUSE"].items() if v}, {10})
        self.assertEqual(d["REFUSEX"][0], 1, "0xfee00d00 has bit 11 too: this case alone cannot tell the two bits apart, the flip table can")

    def test_plant_the_hold_that_forgets_its_mark_makes_a_served_write_read_as_the_host(self):
        span = pure_span()
        planted = span.replace("return v | P3M4C_HELD;", "return v;", 1)
        self.assertNotEqual(planted, span)
        d = parse_pure(run_pure(span=planted))
        self.assertEqual(sorted(k for k in EXPECT_CASES if d["CASE"][k] != EXPECT_CASES[k]), [7, 8], "a served write is forgotten: the guest reads the host again")
        self.assertNotEqual(d["HOLD"], (0xfee00100 | H63, H63))

    def test_plant_the_view_that_forgets_the_guests_write_reads_the_host_always(self):
        span = pure_span()
        planted = span.replace("(shadow & ~P3M4C_HELD) : host", "host : host", 1)
        self.assertNotEqual(planted, span)
        d = parse_pure(run_pure(span=planted))
        self.assertEqual(sorted(k for k in EXPECT_CASES if d["CASE"][k] != EXPECT_CASES[k]), [2, 3, 4, 5, 7, 8])


# ============================================================================================
# HOST: THE TWO FUNCTIONS ON_MSR CALLS, THE UNIT'S OWN TEXT COMPILED WITH THE HOST'S COMPILER OVER STUBS OF THE BOX'S ROW AND STATE
# ============================================================================================
def _function_text(src, head):
    i = src.index(head)
    j = src.index("\n}\n", i) + 3
    return src[i:j]


_FN_DRIVER = r"""
#include <stdint.h>
#include <stdio.h>
struct lnx { const char *stopmsg; };
#define R_WRMSR 7u
#define V_REFUSED 9u
static int g_rows; static uint32_t g_reason, g_dir, g_verdict; static uint64_t g_addr, g_val;
static void row_add(uint32_t reason, uint64_t addr, uint32_t dir, uint32_t size, uint64_t value, uint32_t verdict) { (void)size; g_rows++; g_reason = reason; g_addr = addr; g_dir = dir; g_val = value; g_verdict = verdict; }
%(SPAN)s
static uint64_t g_p3m4c_apicb;
%(READ)s
%(WRITE)s
int main(void) {
    struct lnx L = { 0 };
    /* a read before any write: the host's value with bit 10 clear */
    printf("R0 %%llx\n", (unsigned long long)p3m4c_read(0xfee00d00ull));
    /* the spike's write: served, held, nothing refused, and read back as written */
    int r1 = p3m4c_write(&L, 0xfee00100ull);
    printf("W1 ret=%%d rows=%%d stop=%%s shadow=%%llx\n", r1, g_rows, L.stopmsg ? L.stopmsg : "none", (unsigned long long)g_p3m4c_apicb);
    printf("R1 %%llx\n", (unsigned long long)p3m4c_read(0xfee00d00ull));
    /* the guest's second write (what the plant cell measured): served, read back */
    int r2 = p3m4c_write(&L, 0xfee00900ull);
    printf("W2 ret=%%d rows=%%d shadow=%%llx\n", r2, g_rows, (unsigned long long)g_p3m4c_apicb);
    printf("R2 %%llx\n", (unsigned long long)p3m4c_read(0xfee00d00ull));
    /* a write of zero is a write */
    int r3 = p3m4c_write(&L, 0ull);
    printf("W3 ret=%%d rows=%%d shadow=%%llx\n", r3, g_rows, (unsigned long long)g_p3m4c_apicb);
    printf("R3 %%llx\n", (unsigned long long)p3m4c_read(0xfee00d00ull));
    /* a write that sets bit 10: refused with its reason, a refused row, the shadow untouched */
    uint64_t before = g_p3m4c_apicb;
    int r4 = p3m4c_write(&L, 0xfee00d00ull);
    printf("W4 ret=%%d rows=%%d reason=%%u addr=%%llx dir=%%u val=%%llx verdict=%%u shadow-unchanged=%%d stop=%%s\n", r4, g_rows, g_reason, (unsigned long long)g_addr, g_dir, (unsigned long long)g_val, g_verdict, g_p3m4c_apicb == before, L.stopmsg ? L.stopmsg : "none");
    return 0;
}
"""


def run_fn(flags=(), src=None):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    text = src if src is not None else _read(VMX_C)
    d = tempfile.mkdtemp(prefix="p3m4c-fn-")
    try:
        path = os.path.join(d, "t.c")
        body = _FN_DRIVER % {"SPAN": pure_span(text), "READ": _function_text(text, "static uint64_t p3m4c_read(uint64_t host) {"),
                             "WRITE": _function_text(text, "__attribute__((unused)) static int p3m4c_write(struct lnx *L, uint64_t v) {")}
        with open(path, "w") as f:
            f.write(body)
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-Wextra", "-Werror", "-std=gnu11"] + list(flags) + [path, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            return "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        return subprocess.run([exe], capture_output=True, timeout=60).stdout.decode()
    finally:
        shutil.rmtree(d, ignore_errors=True)


class TestTheTwoFunctions(unittest.TestCase):
    """the unit's own p3m4c_read and p3m4c_write, cut out of vmx.c and compiled over stubs: the reads and writes the guest makes, in order."""
    @classmethod
    def setUpClass(cls):
        out = run_fn()
        if out is None:
            raise unittest.SkipTest("SKIP NO-COMPILER: no gcc or cc on this host")
        if out.startswith("COMPILE-FAIL"):
            raise AssertionError(out)
        cls.out = {ln.split(None, 1)[0]: ln.split(None, 1)[1] for ln in out.splitlines()}

    def test_a_read_before_any_write_is_the_hosts_value_with_bit_10_clear(self):
        self.assertEqual(self.out["R0"], "fee00900")

    def test_the_spikes_write_is_served_held_and_read_back_as_written(self):
        self.assertEqual(self.out["W1"], "ret=0 rows=0 stop=none shadow=%x" % (0xfee00100 | H63))
        self.assertEqual(self.out["R1"], "fee00100")

    def test_the_guests_next_write_is_served_and_read_back_and_a_write_of_zero_is_a_write(self):
        self.assertEqual(self.out["W2"], "ret=0 rows=0 shadow=%x" % (0xfee00900 | H63))
        self.assertEqual(self.out["R2"], "fee00900")
        self.assertEqual(self.out["W3"], "ret=0 rows=0 shadow=%x" % H63)
        self.assertEqual(self.out["R3"], "0")

    def test_a_write_that_sets_bit_10_ends_the_guest_by_name_with_a_refused_row_and_leaves_the_shadow(self):
        self.assertEqual(self.out["W4"], "ret=1 rows=1 reason=7 addr=1b dir=0 val=fee00d00 verdict=9 shadow-unchanged=1 stop=%s" % STOP_APIC)

    def test_the_named_reason_is_the_one_the_cells_grep_for(self):
        self.assertIn(STOP_APIC, _read(VMX_C))

    def test_plant_the_refusal_removed_serves_the_x2apic_request(self):
        src = _read(VMX_C)
        planted = src.replace("if (p3m4c_write_refused(v)) {", "if (0 && p3m4c_write_refused(v)) {", 1)
        self.assertNotEqual(planted, src)
        out = run_fn(src=planted)
        self.assertFalse(out.startswith("COMPILE-FAIL"), out)
        w4 = [ln for ln in out.splitlines() if ln.startswith("W4")][0]
        self.assertIn("ret=0 rows=0 ", w4)
        self.assertIn("stop=none", w4)

    def test_plant_the_write_passed_through_to_the_pass_through_build_makes_the_read_the_hosts_value(self):
        out = run_fn(flags=("-DPLANT_P3M4C_PASS_THROUGH",))
        self.assertFalse(out.startswith("COMPILE-FAIL"), out)
        d = {ln.split(None, 1)[0]: ln.split(None, 1)[1] for ln in out.splitlines()}
        self.assertEqual(d["R0"], "fee00d00", "the plant build shows the guest the host's value with bit 10 set")
        self.assertEqual(d["R1"], "fee00d00", "and forgets what the guest wrote")

    def test_plant_the_shadow_not_kept_makes_the_read_after_a_write_the_host_again(self):
        src = _read(VMX_C)
        planted = src.replace("    g_p3m4c_apicb = p3m4c_hold(v);\n", "    (void)p3m4c_hold(v);\n", 1)
        self.assertNotEqual(planted, src)
        d = {ln.split(None, 1)[0]: ln.split(None, 1)[1] for ln in run_fn(src=planted).splitlines()}
        self.assertEqual(d["R1"], "fee00900", "the guest's write is forgotten")


# ============================================================================================
# THE CELLS: the checkers (each is run on a FILED serial and on a FRESH boot, and each is shown to red on a mutated copy)
# ============================================================================================
HOST_RE = re.compile(r"^P3M4C-HOST-APIC-BASE: before-switch=0x([0-9a-f]{16}) after-switch=0x([0-9a-f]{16}) x2apic=(\d)$", re.M)
READ_RE = re.compile(r"^P3M4C-GUEST-READ: n=(\d+) host=0x([0-9a-f]{16}) served=0x([0-9a-f]{16})$", re.M)
WROTE_RE = re.compile(r"^P3M4C-GUEST-WRITE: n=(\d+) value=0x([0-9a-f]{16}) served into the shadow, not passed to the host$", re.M)
WREF_RE = re.compile(r"^P3M4C-GUEST-WRITE: value=0x([0-9a-f]{16}) refused \(bit 10 set\)$", re.M)
FINAL_RE = re.compile(r"^P3M4C-FINAL: host-before-switch=0x([0-9a-f]{16}) host-after-switch=0x([0-9a-f]{16}) host-after-run=0x([0-9a-f]{16}) guest-reads=(\d+) guest-writes-served=(\d+) "
                      r"guest-writes-refused=(\d+) shadow=0x([0-9a-f]{16})$", re.M)
EVENT_RE = re.compile(r"^P3M4C-GUEST-(?:READ: n=\d+ host=0x([0-9a-f]{16}) served=0x([0-9a-f]{16})|WRITE: (?:n=\d+ )?value=0x([0-9a-f]{16}))", re.M)
STOP_NAME = "an MSR the box does not name"
STOP_APIC = "a write of IA32_APIC_BASE that asks for the x2APIC mode this box never offered"
HELD = 1 << 63


def msr_rows(serial, addr=0x1B):
    """BOX-ROW rows of the register: (reason, dir, value, verdict)."""
    return [(int(r[1], 16), r[3], int(r[5], 16), r[6]) for r in m4b.ROW_RE.findall(serial) if int(r[2], 16) == addr]


def box_set_msr_line(serial, msr=0x1B):
    out = [ln for ln in serial.splitlines() if ln.startswith("BOX-SET: class=MSR ") and "range=0x%016x " % msr in ln]
    return out


def unflagged_problems(after, base, after2=None, stage=True, sizes=False, claimed_pages=None):
    """A2 (i): the unflagged cell is the pre-edit boot: the box's lines are the base's with only the clock and the counters different AND the ONE printed word of F3 (the 0x1B row's write direction:
    `write:not-named` becomes `write:shadow`); no line of this unit; the stage passes.
    sizes=True (board :7632, the family ruling; a fresh boot of a LATER tree whose image grew): ... and the size-induced shift DERIVED from the two images (m4b.derived_shift_pages / m4b.size_shift, the one body of the family);
    a claimed_pages that disagrees with the derived shift reds."""
    bad = []
    if any(ln.startswith("P3M4C") for ln in m4b.body_lines(after)):
        bad.append("a P3M4C line in the unflagged (product) boot")
    differ = m4b.kinds_that_differ(after, base)
    pages = None
    if sizes:
        pages, dbad = m4b.derived_shift_pages(after, base)
        bad += dbad
        if pages is not None:
            if claimed_pages is not None and claimed_pages != pages:
                bad.append("a claimed shift of %d pages disagrees with the images' sizes (%d pages)" % (claimed_pages, pages))
            bad += m4b.size_shift(after, base, pages)
    outside = [k for k in differ if k not in m4b.VOLATILE_KINDS and k != "BOX-SET" and not (pages is not None and k in m4b.SIZE_KINDS)]
    if outside:
        bad.append("box line kinds that differ from the base and are not clock, counters or the one printed word: %s" % outside)
    a, b = box_set_msr_line(after), box_set_msr_line(base)
    if len(a) != 1 or len(b) != 1:
        bad.append("the 0x1B MSR row is printed %d times after and %d times before, expected once each" % (len(a), len(b)))
    else:
        if " write:not-named" not in b[0]:
            bad.append("the pre-edit boot's 0x1B row does not say write:not-named: the comparison is empty")
        if a[0] != b[0].replace(" write:not-named", " write:shadow"):
            bad.append("the 0x1B row after is not the row before with the one word changed: %r" % (a[0],))
    set_a = [ln for ln in after.splitlines() if ln.startswith("BOX-SET:")]
    set_b = [ln for ln in base.splitlines() if ln.startswith("BOX-SET:")]
    if len(set_a) != len(set_b) or sum(1 for x, y in zip(set_a, set_b) if x != y) != 1:
        bad.append("BOX-SET lines differ in %d places, expected exactly 1" % (sum(1 for x, y in zip(set_a, set_b) if x != y) if len(set_a) == len(set_b) else -1))
    norm = lambda s: [ln.replace(" write:shadow", " write:not-named") if ln.startswith("BOX-SET: class=MSR ") and "range=0x%016x " % 0x1B in ln else ln for ln in m4b.box_shape(s)]
    if pages is None and norm(after) != m4b.box_shape(base):
        bad.append("the box's lines differ from the base's in shape beyond the clock, the counters and the one word")
    if pages is not None:
        strip = lambda ls: [ln for ln in ls if m4b._kind(ln) not in m4b.SIZE_KINDS]
        if strip(norm(after)) != strip(m4b.box_shape(base)):
            bad.append("the box's lines differ from the base's in shape beyond the clock, the counters, the one word and the size shift")
    if after2 is not None:
        noise = m4b.kinds_that_differ(after, after2)
        if [k for k in noise if k not in m4b.VOLATILE_KINDS]:
            bad.append("run-to-run noise outside the declared clock and counter kinds: %s" % noise)
    pool = re.search(r"^BOX-POOL: free frames before=0x([0-9a-f]+) after=0x([0-9a-f]+)$", after, flags=re.M)
    if not pool or pool.group(1) != pool.group(2):
        bad.append("BOX-POOL not whole")
    if STOP_NAME in after:
        bad.append("an MSR the box does not name, in an unflagged boot")
    if m4b.ended_of(after)[0] != "marker":
        bad.append("the unflagged boot ended by %r, expected the box's own stop" % (m4b.ended_of(after)[0],))
    for cid, ok, why in (p3m1.both_conditions(after) if stage else ()):
        if not ok:
            bad.append("%s NOT MET: %s" % (cid, why))
    return bad


def flagged_problems(serial, stage=True):
    """A2 (ii): the host entered x2APIC mode (bit 10 set in the value the box reads before it runs); the guest's reads show bit 10 CLEAR, every one served as the rule says; its writes are served and
    never reach the host; the guest reaches its marker, both sectors equal; ZERO `an MSR the box does not name` rows; the host's value is the same before and after the run."""
    bad = []
    if m4b.ended_of(serial)[0] != "marker":
        bad.append("the boot ended by %r, expected the box's own stop" % (m4b.ended_of(serial)[0],))
    h = HOST_RE.findall(serial)
    if len(h) != 1:
        return bad + ["%d P3M4C-HOST-APIC-BASE lines, expected exactly one" % len(h)]
    before, after_sw, x2 = int(h[0][0], 16), int(h[0][1], 16), int(h[0][2])
    if before & HOST_EXTD or not (before >> 11) & 1:
        bad.append("the host's value before the switch is %#x: expected xAPIC enabled (bit 11 set, bit 10 clear)" % before)
    if not after_sw & HOST_EXTD or x2 != 1 or after_sw != before | HOST_EXTD:
        bad.append("the host's value after the switch is %#x, expected %#x (bit 10 set)" % (after_sw, before | HOST_EXTD))
    shadow = 0
    nr = nw = 0
    for rd_host, rd_served, wr_val in EVENT_RE.findall(serial):
        if rd_host:
            nr += 1
            host, served = int(rd_host, 16), int(rd_served, 16)
            want = ((shadow & ~HELD) if shadow & HELD else host) & ~HOST_EXTD
            if served != want:
                bad.append("read %d: served %#x, expected %#x (host %#x, shadow %#x)" % (nr, served, want, host, shadow))
            if served & HOST_EXTD:
                bad.append("read %d: the guest was shown bit 10 set (%#x)" % (nr, served))
            if host != after_sw:
                bad.append("read %d: the host's value is %#x, expected the switched value %#x" % (nr, host, after_sw))
        else:
            nw += 1
            shadow = int(wr_val, 16) | HELD
    if nr == 0:
        bad.append("the guest never read the register: the flagged cell shows nothing")
    if WREF_RE.findall(serial):
        bad.append("a guest write was refused")
    if STOP_NAME in serial or STOP_APIC in serial:
        bad.append("the box ended the guest at the register")
    if [r for r in msr_rows(serial) if r[3] == "REFUSED"]:
        bad.append("a refused BOX-ROW on MSR 0x1b")
    f = FINAL_RE.findall(serial)
    if len(f) != 1:
        bad.append("%d P3M4C-FINAL lines, expected exactly one" % len(f))
    else:
        b0, b1, run, reads, wrote, refused, sh = (int(x, 16) if i in (0, 1, 2, 6) else int(x) for i, x in enumerate(f[0]))
        if (b0, b1) != (before, after_sw):
            bad.append("P3M4C-FINAL repeats the switch values wrongly")
        if run != after_sw:
            bad.append("the host's value changed across the guest's run: %#x before, %#x after (a guest write reached the host)" % (after_sw, run))
        if (reads, wrote, refused) != (nr, nw, 0):
            bad.append("P3M4C-FINAL counts %s, the lines show %s" % ((reads, wrote, refused), (nr, nw, 0)))
        if sh != shadow:
            bad.append("P3M4C-FINAL shadow %#x, expected %#x" % (sh, shadow))
    for cid, ok, why in (p3m1.both_conditions(serial) if stage else ()):
        if not ok:
            bad.append("%s NOT MET: %s" % (cid, why))
    return bad


def plant_pass_problems(serial):
    """the control that can fail: the plant that restores the pass-through ends the flagged cell at the guest's first write of the register, REFUSED, the spike's q1x."""
    bad = []
    if m4b.ended_of(serial)[0] != "marker":
        bad.append("the plant boot did not end by the box's own stop")
    if "BOX: guest stopped (%s)" % STOP_NAME not in serial:
        bad.append("the box did not stop with %r" % STOP_NAME)
    rows = [r for r in msr_rows(serial) if r[3] == "REFUSED"]
    if len(rows) != 1 or rows[0][1] != "OUT" or rows[0][0] != 0x20:
        bad.append("refused rows on MSR 0x1b: %s, expected exactly one write (reason 0x20)" % (rows,))
    reads = READ_RE.findall(serial)
    if not reads or not all(int(h, 16) == int(s, 16) and int(s, 16) & HOST_EXTD for _n, h, s in reads):
        bad.append("the guest's reads were not the host's x2APIC value passed through")
    if WROTE_RE.findall(serial):
        bad.append("a write was served by the plant build")
    return bad


def plant_unmasked_problems(serial):
    """the second control: the plant that serves the write but returns the value unmasked: the guest's read shows bit 10 set (the cell's row is greped for it)."""
    bad = []
    if m4b.ended_of(serial)[0] != "marker":
        bad.append("the plant boot did not end by the box's own stop")
    shown = [(int(n), int(s, 16)) for n, _h, s in READ_RE.findall(serial) if int(s, 16) & HOST_EXTD]
    if not shown:
        bad.append("no read of the plant boot shows bit 10 set")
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


class TestFiledCells(unittest.TestCase):
    # ---- A2 (i): the unflagged cells ----
    def test_the_unflagged_cells_are_the_pre_edit_boots_beside_the_clock_the_counters_and_the_one_word(self):
        for shape in ("both", "nodisk"):
            after, after2 = _need(self, "S-m4c-%s.txt" % shape, "S-m4c-%s2.txt" % shape)
            base, = _need(self, "S-m4c-base-%s.txt" % shape, folder=BASE_CELLS)
            self.assertEqual(unflagged_problems(after, base, after2, stage=(shape == "both")), [], shape)
            self.assertEqual(unflagged_problems(after2, base, after, stage=(shape == "both")), [], shape)
            # board :7632: the same pairs with the derived allowance: both cells' `# body` shas bind to a filed size, the derived shift is 0 pages, the pair passes
            self.assertEqual(m4b.derived_shift_pages(after, base), (0, []), shape)
            self.assertEqual(unflagged_problems(after, base, after2, stage=(shape == "both"), sizes=True), [], shape)
            self.assertEqual(unflagged_problems(after2, base, after, stage=(shape == "both"), sizes=True), [], shape)
            self.assertGreaterEqual(len(m4b.box_lines(after)), 100)
            self.assertEqual(len(m4b.box_lines(after)), len(m4b.box_lines(base)))

    def test_control_the_unflagged_comparison_can_fail(self):
        after, = _need(self, "S-m4c-both.txt")
        base, = _need(self, "S-m4c-base-both.txt", folder=BASE_CELLS)
        self.assertEqual(unflagged_problems(after, base), [])
        row = box_set_msr_line(after)[0]
        self.assertNotEqual(unflagged_problems(after.replace(row, row.replace("write:shadow", "write:not-named")), base), [], "the word unchanged: F3 is not done")
        self.assertNotEqual(unflagged_problems(after.replace(row, row.replace("write:shadow", "write:dropped")), base), [], "the wrong word")
        self.assertNotEqual(unflagged_problems(after.replace("read:host write:shadow", "read:zero write:shadow", 1), base), [], "a second word changed in the row")
        other = [ln for ln in after.splitlines() if ln.startswith("BOX-SET: class=MSR ") and "range=0x%016x " % 0x1B not in ln][0]
        self.assertNotEqual(unflagged_problems(after.replace(other, other.replace("read:", "read:x", 1)), base), [], "another row changed")
        self.assertNotEqual(unflagged_problems(after + "\nP3M4C-FINAL: x\n", base), [], "a P3M4C line in a product boot")
        frames = re.search(r"BOX-FRAMES: vmxon=0x([0-9a-f]+)", after).group(1)
        self.assertNotEqual(unflagged_problems(after.replace("BOX-FRAMES: vmxon=0x" + frames, "BOX-FRAMES: vmxon=0x%016x" % (int(frames, 16) + 0x2000), 1), base), [], "a shifted frame address")
        self.assertNotEqual(unflagged_problems(after.replace("BOX-IRQ-WIRE: line=11", "BOX-IRQ-WIRE: line=10", 1), base), [])
        # fence addendum :7700 (2): the size-shift clause (the one body in C9-P3m4b's module) can fail through THIS comparator, and the live call carries the derived shift with a MEASURED size
        m4b.size_shift_plants(self, unflagged_problems, after, base)
        fresh = m4b.offline_stage_boot(stage_boot, m4b.grown_cell(after, 3, 184388, "a" * 64), "tt-c-offline", patches=(("_floor_before_each_boot", lambda: None),))      # the live caller's wiring over a stub driver
        self.assertEqual(unflagged_problems(fresh, base, sizes=True), [])
        self.assertTrue(unflagged_problems(fresh, base), "the same fresh boot without the allowance reds on the shift")
        src = _read(os.path.abspath(__file__))
        live = src[src.rindex("\nclass TestGuestCells"):]
        self.assertIn("sizes=True", live[live.index("def test_a2_i_the_unflagged_cell"):live.index("def test_a2_ii_the_flagged_cell")])
        self.assertIn("m4b.booted_image_bytes(plant)", src[src.index("\ndef stage_boot("):src.index("\ndef tearDownModule(")])
        self.assertIn("m4b.booted_image_end(plant)", src[src.index("\ndef stage_boot("):src.index("\ndef tearDownModule(")])
        self.assertIsNone(re.search(r"^def (derived_shift_pages|size_shift)\b", src, flags=re.M), "the derivation has one body, in C9-P3m4b's module")

    # ---- A2 (ii): the flagged cell ----
    def test_the_flagged_cell_the_guest_sees_bit_10_clear_its_writes_are_served_and_it_reaches_its_marker(self):
        s, = _need(self, "S-m4c-flag-both.txt")
        self.assertEqual(flagged_problems(s), [])
        h = HOST_RE.findall(s)[0]
        self.assertTrue(int(h[1], 16) & HOST_EXTD, "the host's value read before the box runs shows bit 10 set")
        self.assertGreaterEqual(len(READ_RE.findall(s)), 1)
        self.assertEqual(msr_rows(s)[0][3], "SERVED") if msr_rows(s) else None

    def test_control_the_flagged_checker_can_fail_on_each_clause(self):
        s, = _need(self, "S-m4c-flag-both.txt")
        self.assertEqual(flagged_problems(s), [])
        rd = READ_RE.findall(s)[0]
        line = "P3M4C-GUEST-READ: n=%s host=0x%s served=0x%s" % rd
        shown = line.replace("served=0x" + rd[2], "served=0x%016x" % (int(rd[2], 16) | HOST_EXTD))
        self.assertNotEqual(flagged_problems(s.replace(line, shown)), [], "a read that shows bit 10 set")
        self.assertNotEqual(flagged_problems(s.replace("x2apic=1", "x2apic=0")), [], "the host did not enter x2APIC")
        self.assertNotEqual(flagged_problems(s + "\nBOX: guest stopped (an MSR the box does not name)\n"), [], "the guest was ended at the register")
        self.assertEqual(flagged_problems(s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (HLT)")), [], "the box's own stop at the guest's halt is not an end at the register")
        self.assertNotEqual(flagged_problems(s + "\nP3M4C-GUEST-WRITE: value=0x00000000fee00500 refused (bit 10 set)\n"), [], "a refused write")
        self.assertNotEqual(flagged_problems(re.sub(r"host-after-run=0x[0-9a-f]{16}", "host-after-run=0x00000000fee00100", s)), [], "a guest write that reached the host")
        self.assertNotEqual(flagged_problems(s.replace("H3-SECTOR /dev/sda", "H3-SECTOR-X /dev/sda")), [], "a sector line missing")
        self.assertNotEqual(flagged_problems("\n".join(ln for ln in s.splitlines() if not ln.startswith("P3M4C-GUEST-READ"))), [], "no read shown")
        self.assertNotEqual(flagged_problems(s.replace("guest-reads=", "guest-reads=9")), [], "the counts disagree with the lines")

    def test_the_plant_that_restores_the_pass_through_ends_the_flagged_cell_at_the_first_write(self):
        s, = _need(self, "S-m4c-plant-pass.txt")
        self.assertEqual(plant_pass_problems(s), [])
        self.assertNotEqual(flagged_problems(s), [], "the flagged checker reds on the plant's boot")
        f, = _need(self, "S-m4c-flag-both.txt")
        self.assertNotEqual(plant_pass_problems(f), [], "the plant checker reds on the good boot")

    def test_the_plant_that_serves_the_write_and_returns_the_unmasked_value_shows_bit_10_set_on_read(self):
        s, = _need(self, "S-m4c-plant-unmasked.txt")
        self.assertEqual(plant_unmasked_problems(s), [])
        self.assertTrue(any("served bit 10" in p or "bit 10 set" in p for p in flagged_problems(s)), flagged_problems(s))
        f, = _need(self, "S-m4c-flag-both.txt")
        self.assertNotEqual(plant_unmasked_problems(f), [], "the plant checker reds on the good boot")

    def test_the_old_wire_flagged_cell_with_the_controller_alone(self):
        s, = _need(self, "S-m4c-flag-nodisk.txt")
        self.assertEqual(flagged_problems(s, stage=False), [])
        self.assertTrue(HOST_RE.findall(s) and READ_RE.findall(s))


def pre_edit_word_back(serial):
    """AWIG-RENAME-BULK: a cell re-taken on the renamed tree prints this unit's word (`write:shadow`) on the 0x1B MSR row; set that ONE row back to the pre-edit word (`write:not-named`) so it reads as the pre-edit boot
    this unit's comparison is written against. A filed pre-edit cell (already `write:not-named`) passes through unchanged; no other line is touched."""
    return "\n".join(ln.replace(" write:shadow", " write:not-named") if ln.startswith("BOX-SET: class=MSR ") and "range=0x%016x " % 0x1B in ln else ln for ln in serial.split("\n"))


class TestRenamedBase(unittest.TestCase):
    """AWIG-RENAME-BULK: the host facts the guest comparison stands on (the cell it reads is re-taken on the renamed tree: BASE_CELLS_RENAMED)."""
    def _base(self):
        base = _cell("S-m4c-base-both.txt", BASE_CELLS_RENAMED)
        if base is None:
            self.skipTest("SKIP NO-CELLS: the re-taken pre-edit boot is not filed")
        return base

    def test_the_renamed_base_is_set_back_on_the_one_row_only(self):
        base = self._base()
        a, b = base.split("\n"), pre_edit_word_back(base).split("\n")
        self.assertEqual(len(a), len(b))
        ch = [(x, y) for x, y in zip(a, b) if x != y]
        self.assertEqual(len(ch), 1, ch)
        self.assertTrue(ch[0][0].endswith(" write:shadow") and "range=0x000000000000001b " in ch[0][0], ch[0][0])
        self.assertEqual(ch[0][1], ch[0][0].replace(" write:shadow", " write:not-named"))
        old = _cell("S-m4c-base-both.txt", BASE_CELLS)
        if old is not None:
            self.assertEqual(pre_edit_word_back(old), old, "the filed pre-edit base already says write:not-named")

    def test_the_renamed_base_names_its_image_and_its_measured_size(self):
        base = self._base()
        self.assertEqual(re.findall(r"^# body ([0-9a-f]{64})", base, flags=re.M), ["bddbc3f59194dbd6272f4fd384e6b0ce57d2a388532991d9a12a487f9a477e5e"])
        self.assertEqual(re.findall(r"^# body-bytes (\d+)$", base, flags=re.M), ["184388"])
        self.assertEqual(m4b.derived_shift_pages(base, base), (0, []))
        self.assertIsNone(m4b.derived_shift_pages(re.sub(r"^# body ([0-9a-f]{64})", "# body " + "e" * 64, base, flags=re.M), base)[0], "CONTROL: an image with no filed end and no end line gets no allowance")

    def test_p5is_kept_fresh_cells_move_two_pages_by_the_ends_and_their_four_kinds_all_move_by_it(self):
        base = self._base()
        for name, left in (("p3m4c-run2-fresh-marker.txt", []), ("p3m4c-run1-fresh-ceiling.txt", ["BOX-POOL's two counts did not move down by exactly the derived 2 pages"])):      # the ceiling-ended boot holds no BOX-POOL line (board :10996)
            path = os.path.join(m4b.P5I_FRESH, name)
            if not os.path.exists(path):
                self.skipTest("SKIP NO-CELLS: P5I's kept fresh cell %s is not filed" % name)
            fresh = _read(path)
            self.assertEqual(m4b.derived_shift_pages(fresh, base), (2, []), name)
            self.assertEqual(m4b.size_shift(fresh, base, 2), left, name)
            self.assertTrue(m4b.size_shift(fresh, base, 1), name + ": the file bytes' one page reds")

    def test_a_fresh_boot_of_the_same_image_reads_as_the_pre_edit_boot_with_the_one_word_changed(self):
        base = self._base()
        fresh = m4b.with_body(m4b.with_header("m4c-g-both", {"ended": "marker", "elapsed": 47.0, "serial": "\n".join(m4b.body_lines(base)) + "\n"}),
                              "bddbc3f59194dbd6272f4fd384e6b0ce57d2a388532991d9a12a487f9a477e5e  /g/out-plain/body.img", 184388)
        self.assertEqual(unflagged_problems(fresh, pre_edit_word_back(base), sizes=True), [])
        self.assertNotEqual(unflagged_problems(fresh, base, sizes=True), [], "CONTROL: against the renamed base as it is, the unit's one-word assertion cannot hold")
        self.assertNotEqual(unflagged_problems(fresh.replace("BOX-IRQ-WIRE: line=11", "BOX-IRQ-WIRE: line=10", 1), pre_edit_word_back(base), sizes=True), [], "any other differing box line stays red")


# ============================================================================================
# GUEST: fresh boots by the P3m1 driver (the caller holds BOTH locks, sweep first)
# ============================================================================================
_CACHE = {}
X2 = "SCENARIO_P3M4C_HOST_X2APIC"


def _floor_before_each_boot():
    """the boot clause, kept at the moment of the boot itself: the driver's `_boot` waits for host MemAvailable at or above 1.5 GiB and prints the reading immediately before the qemu starts (the build before it takes
    minutes, so a reading taken earlier is not the reading at the boot)."""
    d = p3m1._driver()
    if not getattr(d, "_p3m4c_floor", False):
        orig = d._boot

        def boot(*a, **k):
            mem = p3m1.p3l._host_mem_wait()
            sys.stderr.write("MEMAVAILABLE-IMMEDIATELY-BEFORE-BOOT: %d MiB (floor 1536)\n" % (mem // 1024))
            return orig(*a, **k)
        d._boot = boot
        d._p3m4c_floor = True


def stage_boot(tag, shape, plant):
    if tag not in _CACHE:
        _floor_before_each_boot()
        b = p3m1.boot_stage(tag, shape, p3m1.ceiling(), plant)
        _CACHE[tag] = m4b.with_body(m4b.with_header(tag, b), b["body"], m4b.booted_image_bytes(plant), m4b.booted_image_end(plant))      # the image this boot used, named and MEASURED: its size, and its end read from its own loader header (the size-shift clause reads the end)
    return _CACHE[tag]


def tearDownModule():
    try:
        p3m1.tearDownModule()
    except Exception:
        pass


class TestGuestCells(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p3m1._require_guest()

    def test_a2_i_the_unflagged_cell_is_the_pre_edit_boot_beside_the_clock_the_counters_and_the_one_word(self):
        base = _cell("S-m4c-base-both.txt", BASE_CELLS_RENAMED)
        if base is None:
            self.skipTest("SKIP NO-CELLS: the pre-edit boot is not filed")
        # AWIG-RENAME-BULK: the re-taken cell is a boot of the renamed rebase tree, which already prints this unit's one word (`write:shadow`); the pre-edit boot this comparison is written against printed
        # `write:not-named` on the 0x1B row. The base is set back on that ONE row (TestRenamedBase shows it changes no other line), so the assertion below is the unit's own, unloosened: the pre-edit row
        # says write:not-named and the fresh boot's row is that row with the one word changed.
        base = pre_edit_word_back(base)
        # board :7632 / fence addendum :7700: the fresh boot's image may be larger than the pre-edit base's (a later unit's edit grew it): the shift is DERIVED from the two images' byte sizes, never declared
        self.assertEqual(unflagged_problems(stage_boot("m4c-g-both", "both", ""), base, sizes=True), [])

    def test_a2_ii_the_flagged_cell(self):
        self.assertEqual(flagged_problems(stage_boot("m4c-g-flag", "both", X2)), [])

    def test_a2_ii_the_plant_that_restores_the_pass_through_ends_the_flagged_cell_at_the_first_write(self):
        self.assertEqual(plant_pass_problems(stage_boot("m4c-g-plant-pass", "both", "PLANT_P3M4C_PASS_THROUGH -D" + X2)), [])

    def test_a2_ii_the_plant_that_returns_the_unmasked_value_shows_bit_10_set(self):
        self.assertEqual(plant_unmasked_problems(stage_boot("m4c-g-plant-unmasked", "both", "PLANT_P3M4C_READ_UNMASKED -D" + X2)), [])


if __name__ == "__main__":
    unittest.main()
