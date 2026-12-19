# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body hosting a stock guest, deriving from a device's own capability rows how to switch it from its legacy interrupt
# line to message-signalled interrupts). NON-GOAL: no offensive capability. This module so far holds the PREMISE PROBES of
# the unit's census (host only, read-only over kept files and source); the body is not edited and no device is written.
# Validated by reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3m4d — premise probes of the census (A0 (iii)), kept as regression tests (the charter: every verification probe lands as a test).
(planning/exec/C9-P3m4d-A-DEVICE-IS-SWITCHED-OVER-TO-MESSAGES-FROM-ITS-OWN-ROWS-AND-PUT-BACK-AS-FOUND.md, sha256 cfcf1e4c63742d4cc11435ffe2a8b65e0e976df58ea655e14f2ccedf2d2efe7e)

The unit was STOPPED at its census (plan section 7 (d)); the edit has not been made. Three facts of the tree the plan's text rests on were driven by command and are pinned here, each
with a control that can fail:

  P1  the MSI-X table of every lab function that has one (and of the HP's NVMe) lies outside the ONE page of BAR0 the body reaches (`vmm_map_device(x->bar, 0x1000ull, DEV_UC)` in pcx_reach).
  P2  in the lab's stage cells (the linux guest, no record disk) the scan that holds the translation units' GSTS prints AFTER the box's span, so no scan state exists at the switch.
  P3  the landed C9-P3m4b exports no local-APIC destination reader to vmx.c (the clone of C9-P3m4a had one in idt.c, not merged).

CLASSES
  TestPremisesOfTheCensus   host: P1, P2 and P3, each with a control on crafted input.
  TestSourceShape           host: the edit is in vmx.c only; beside the unit's marked regions and lines vmx.c is the base (no line replaced); six marked call sites; the vector equals idt.c's; no scenario flag or plant
                            in the product build; one writer, reached only when armed; the interrupt-disable bit and the local APIC untouched; exactly one new map call, with DEV_UC.
  TestPureDerivation        host: the PURE span compiled with the host's compiler and driven over crafted rows (the lab's four part types, the HP's three printed shapes, every refusal, the order of the checks, every command value),
                            the destination, the word, and the plants.
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3m4d_a_device_is_switched_over_and_put_back -v
(binding read for the suite census: vmx.c)
"""
import glob
import json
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
import test_c9_p3m4b_the_box_takes_a_message_with_no_wired_line as m4b  # noqa: E402  (its helpers: the preprocessor and the comment cut)
import test_c9_p3g0c_the_real_machines_own_answers as g0c  # noqa: E402  (the shared cut of the family: beside_p3m4b)
EVD = os.path.join(ROOT, "planning", "evidence")
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
VMM_C = os.path.join(ROOT, "src", "awigos", "body", "vmm.c")
IDT_C = os.path.join(ROOT, "src", "awigos", "body", "idt.c")
REACH = 0x1000      # the bytes of BAR0 the body maps for a presented function
# AWIG-RENAME-BULK: BASE_COMMIT is the tree the renamed source began from (equality pins); HIST_COMMIT is the pre-unit commit, "the HEAD printed before the first edit of round 2"
# (BASE-HEAD-round2.txt), read as a HISTORICAL sample through the era reader by the check of what the unit added to a struct
BASE_COMMIT = rebase_pin.REBASE_COMMIT
HIST_COMMIT = "d224d70470e191cc7cb9953a873a16b63a0e6ccf"
BODY = os.path.join(ROOT, "src", "awigos", "body")
BUILD_SH = os.path.join(BODY, "build.sh")


def _read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def _one(pattern):
    hits = glob.glob(os.path.join(EVD, pattern))
    assert len(hits) == 1, (pattern, hits)
    return hits[0]


# ═════════════ P1: the table against the one-page reach ═════════════
ROW_RE = re.compile(r'^DEVICE-DISCOVERY: (\{.*\}) \[record', re.M)


def msi_rows(serial_text):
    out = []
    for m in ROW_RE.finditer(serial_text):
        j = json.loads(m.group(1))["payload"]
        if j.get("device") == "pci-msi":
            out.append(j)
    return out


def table_inside_reach(row, reach=REACH):
    """True when the MSI-X table's entry 0 (16 bytes at the table offset) lies in BIR 0 inside [0, reach)."""
    tbl = int(row["tbl"], 16)
    return (tbl & 7) == 0 and (tbl & ~7) + 16 <= reach


# the HP's printed summary lines: `msi 03:00.0 msi=0x0186 msix=0x000f tbl=0+0x2000 pba=0+0x2100`
HP_RE = re.compile(r"^P3G0C-SUMMARY: msi (\S+) (?:msi=0x[0-9a-f]+ )?msix=0x[0-9a-f]+ tbl=(\d)\+(0x[0-9a-f]+)", re.M)


def hp_tables(text):
    return [(m.group(1), int(m.group(2)), int(m.group(3), 16)) for m in HP_RE.finditer(text)]


# ═════════════ P2: the order of the box and the scan in a serial ═════════════
def box_before_scan(serial_text):
    box_end = scan = None
    for i, ln in enumerate(serial_text.split("\n"), 1):
        if box_end is None and ln.startswith("BOX-END"):
            box_end = i
        if scan is None and ln.startswith("P3G0C-SUMMARY: begin"):
            scan = i
    return box_end, scan, (box_end is not None and scan is not None and box_end < scan)


# ═════════════ P3: a destination reader in idt.c ═════════════
# the clone's reader read the ID register at offset 0x20 of the local APIC page, or MSR 0x802 in x2APIC mode
DEST_RE = re.compile(r"0x802u?\b|\+\s*0x20u?\b|apic_dest|lapic_id|apic_id", re.I)


def has_dest_reader(c_text):
    return bool(DEST_RE.search(c_text))


class TestPremisesOfTheCensus(unittest.TestCase):
    def test_p1_every_lab_msix_table_lies_outside_the_bodys_one_page_reach(self):
        cells = _one("C9-P3g0f-*/cells")
        seen = 0
        for cell in ("pen-d0", "pen-nq35", "pen-n5", "pen-raid"):
            for r in msi_rows(_read(os.path.join(cells, "serial-%s.txt" % cell))):
                if r["capid"] == "0x11":
                    seen += 1
                    self.assertFalse(table_inside_reach(r), "%s %s: the table is inside the one-page reach, the plan's premise would hold" % (cell, r["bdf"]))
        self.assertGreaterEqual(seen, 8, "the cells hold at least eight MSI-X rows (the xHCI and the NVMe functions)")
        # the xHCI's table is at BAR0+0x3000 and the NVMe's at BAR0+0x2000 in the lab, as the rows print
        rows = {(c, r["bdf"]): (r["tbl"], r["pba"]) for c in ("pen-nq35",) for r in msi_rows(_read(os.path.join(cells, "serial-%s.txt" % c))) if r["capid"] == "0x11"}
        self.assertEqual(rows[("pen-nq35", "00:03.0")], ("0x00003000", "0x00003800"))
        self.assertEqual(rows[("pen-nq35", "00:04.0")], ("0x00002000", "0x00003000"))

    def test_p1_control_the_decoder_can_say_inside(self):
        self.assertTrue(table_inside_reach({"tbl": "0x00000800"}))                     # BIR 0, entry 0 at +0x800
        self.assertFalse(table_inside_reach({"tbl": "0x00000ff8"}))                    # entry 0 would end past the page
        self.assertFalse(table_inside_reach({"tbl": "0x00000804"}))                    # BIR 4 is another BAR
        self.assertFalse(table_inside_reach({"tbl": "0x00002000"}))

    def test_p1_the_hps_printed_nvme_and_raid_tables_are_outside_it_too(self):
        text = _read(_one("C9-P2l-THE-OWNERS-THIRD-BOOT/HP-THIRD-BOOT-2026-10-17-READ.md"))
        t = hp_tables(text)
        self.assertEqual(t, [("03:00.0", 0, 0x2000), ("00:0e.0", 4, 0x0)])
        for _bdf, bir, off in t:
            self.assertFalse(bir == 0 and off + 16 <= REACH)

    def test_p1_the_reach_is_one_page_in_the_source(self):
        v = _read(VMX_C)
        self.assertEqual(len(re.findall(r"x->va = vmm_map_device\(x->bar, 0x1000ull, DEV_UC\)", v)), 1, "pcx_reach maps exactly one page of BAR0")
        m = _read(VMM_C)
        self.assertIn("one unmapped guard page after each range", m)
        self.assertIn("range overlaps a different mapped range", m)

    def test_p2_the_scan_prints_after_the_box_in_the_stage_cells(self):
        for pat in ("C9-P3m4c-*/cells/S-m4c-both.txt", "C9-P3m4a-*/serials/raw-q4a-serial.txt"):
            be, sc, ok = box_before_scan(_read(_one(pat)))
            self.assertTrue(ok, "%s: the scan (line %s) does not follow the box's end (line %s)" % (pat, sc, be))

    def test_p2_control_the_order_check_can_say_no(self):
        good = "BOX-START: x\nBOX-END: y\nP3G0C-SUMMARY: begin mode=print\n"
        bad = "P3G0C-SUMMARY: begin mode=record\nBOX-START: x\nBOX-END: y\n"
        self.assertTrue(box_before_scan(good)[2])
        self.assertFalse(box_before_scan(bad)[2])
        self.assertFalse(box_before_scan("BOX-END: y\n")[2])

    def test_p3_the_landed_p3m4b_has_no_destination_reader(self):
        self.assertFalse(has_dest_reader(_read(IDT_C)), "a local-APIC destination reader has landed in idt.c: the C9-P3m4d census premise changed, re-take it")
        self.assertIn("uint32_t p3m4b_lapic_verdict(void)", _read(IDT_C))

    def test_p3_control_the_detector_finds_the_clones_reader(self):
        clone = _read(_one("C9-P3m4a-*/clone/clone-edit-idt.diff.txt"))
        self.assertTrue(has_dest_reader(clone))
        self.assertTrue(has_dest_reader("x = lm_rdmsr(0x802u);"))
        self.assertTrue(has_dest_reader("v = *(volatile uint32_t *)(va + 0x20u);"))
        self.assertFalse(has_dest_reader("svr = *(volatile uint32_t *)(g_p3m4b_va + 0xF0u);"))


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)
_REGION = re.compile(r"/\* C9-P3m4d BEGIN.*?/\* C9-P3m4d END \*/\n\n", re.S)


def pp_outside_d1(vmx_text, defs=()):
    """C9-P3m4d1 (RE-CUT 6, A4 (b) hunk 4): the product text (preprocessed, comments gone) of a vmx.c text with the regions and the lines of C9-P3m4d1 cut away by the family's one cut. The count of the writer's callers below is of
    THIS text; the put-back's own call is pinned, with its plants, in the C9-P3m4d1 module."""
    d = tempfile.mkdtemp(prefix="p3m4d-outside-d1-")
    try:
        f = os.path.join(d, "vmx.c")
        with open(f, "w", encoding="utf-8") as h:
            h.write(pin_family.beside(vmx_text, "C9-P3m4d1"))
        return m4b.pp_text(f, defs)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def beside_p3m4d(src):
    """a source without the C9-P3m4d regions (and the blank line after each) and without any line that carries the C9-P3m4d mark. The unit REPLACES no base line, so nothing is dropped from the base side."""
    return pin_family.beside(src, "C9-P3m4d")      # C9-MAINT-44: the cut lives once, in tests/pin_family.py; this unit and every later unit of the family (C9-P3m4e) are cut, no earlier one


class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vmx = _read(VMX_C)
        cls.pp = m4b.pp_text("src/awigos/body/vmx.c")
        cls.pp_lab = m4b.pp_text("src/awigos/body/vmx.c", ("SCENARIO_P3M4D_SWITCH",))


    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_beside_the_marked_regions_and_lines_vmx_c_is_the_base_and_the_unit_replaces_no_line(self):
        base = _git_show("src/awigos/body/vmx.c")
        self.assertEqual(beside_p3m4d(self.vmx), beside_p3m4d(base))
        r = subprocess.run(["git", "-C", ROOT, "diff", "-U0", BASE_COMMIT, "--", "src/awigos/body/vmx.c"], capture_output=True, timeout=60)
        removed = [ln for ln in r.stdout.decode().splitlines() if ln.startswith("-") and not ln.startswith("---")]
        self.assertEqual(removed, [], "the unit adds lines and removes none: no replaced base line to name")

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_struct_lnx_gains_no_member(self):
        base = era_base.base_text(HIST_COMMIT, "src/awigos/body/vmx.c") if _GIT_OK else None
        body = lambda t: t[t.index("struct lnx {"):t.index("\n};\n", t.index("struct lnx {"))]
        self.assertEqual(body(self.vmx), body(base))

    def test_the_marked_regions_are_two_and_the_marked_single_lines_are_the_call_sites_and_the_frame_declaration(self):
        self.assertEqual(len(re.findall(r"/\* C9-P3m4d BEGIN", self.vmx)), 2)
        self.assertEqual(len(re.findall(r"/\* C9-P3m4d END \*/\n\n", self.vmx)), 2)
        # C9-P3m4d1 (RE-CUT 6, A4 (b) hunk 3): the count is of the WHOLE mark (C9-P3m4d followed by a word boundary, the form the registry itself uses: tests/pin_family.py mark_re), because a later unit's mark C9-P3m4d1 BEGINS with
        # this one and a plain substring count read its lines as this unit's (11 against 8). The lines of C9-P3m4d1 are counted by number and site in the C9-P3m4d1 module.
        own = lambda text: [ln.strip() for ln in _REGION.sub("", text).split("\n") if re.search(r"C9-P3m4d\b", ln) and not ln.lstrip().startswith(("*", "/*"))]   # the code lines that carry the mark (a comment line of C9-P3m4b's region that names this unit is not one)
        lines = own(self.vmx)
        self.assertEqual(len(lines), 8, lines)       # the six call sites and, since the .bss move, the two lines that declare and zero the unit's state in box_run's frame
        want = ["g_p3m4d_apic = v;", "if (lnx) { p3m4d_bringup(&pre, &pre2, &p3m4d_st); }", "if (lnx) { p3m4d_open(LNX()); }", "if (lnx) { p3m4d_close(LNX()); }",
                "struct p3m4d_state p3m4d_st;", "for (uint32_t i = 0; i < sizeof(p3m4d_st); i++) { ((uint8_t *)&p3m4d_st)[i] = 0; }"]
        for w in want:
            self.assertEqual(sum(1 for ln in lines if ln.startswith(w)), 1, w)
        self.assertEqual(sum(1 for ln in lines if ln.startswith("if (P3M4D_STOP(L)) { return 1; }")), 2)
        # the count has teeth both ways: a ninth line that wears THIS mark outside the regions is counted (9); a line that wears the later unit's mark C9-P3m4d1 is not this unit's (8); a mark that merely begins with it is not (8)
        site = "    if (lnx) { p3m4d_close(LNX()); }"
        self.assertIn(site, self.vmx)
        self.assertEqual(len(own(self.vmx.replace(site, "    int x_;   /* C9-P3m4d */\n" + site, 1))), 9)
        self.assertEqual(len(own(self.vmx.replace(site, "    int x_;   /* C9-P3m4d1 */\n" + site, 1))), 8)
        self.assertEqual(len(own(self.vmx.replace(site, "    int x_;   /* C9-P3m4dx */\n" + site, 1))), 8)

    def test_the_vector_is_the_one_c9_p3m4b_installs(self):
        idt = _read(IDT_C)
        m = re.search(r"#define P3M4B_VEC_MSG\s+(0x[0-9a-fA-F]+)u", idt)
        n = re.search(r"#define P3M4D_VEC\s+(0x[0-9a-fA-F]+)u", self.vmx)
        self.assertTrue(m and n)
        self.assertEqual(int(m.group(1), 16), int(n.group(1), 16))
        self.assertEqual(int(n.group(1), 16), 0x60)

    def test_neither_a_scenario_flag_nor_a_plant_is_in_the_product_build(self):
        with open(BUILD_SH) as f:
            self.assertNotIn("P3M4D", f.read())
        for flag in ("SCENARIO_P3M4D_SWITCH", "SCENARIO_P3M4D_BIR4", "PLANT_P3M4D_NO_ENABLE", "PLANT_P3M4D_NO_UNMASK", "PLANT_P3M4D_NO_BUSMASTER", "PLANT_P3M4D_NO_RESTORE"):
            self.assertIn(flag, self.vmx, flag)
        self.assertNotIn("p3m4d_stop", self.pp)
        self.assertIn("p3m4d_stop", self.pp_lab)
        for flag in ("PLANT_P3M4D_NO_ENABLE", "PLANT_P3M4D_NO_UNMASK", "PLANT_P3M4D_NO_BUSMASTER", "PLANT_P3M4D_NO_RESTORE"):
            self.assertNotIn("NOT RESTORED (the plant)", self.pp)

    def test_the_product_build_has_one_writer_and_it_is_reached_only_when_armed(self):
        pp = self.pp
        # the only store of a configuration data value (port 0xCFC) and the only store into a table is in p3m4d_wr
        self.assertEqual(len(re.findall(r"pcx_outl\(0xCFC,", pp)), 1)
        self.assertEqual(len(re.findall(r"p3m4d_outw\(", pp)), 2)          # the definition and the one call
        self.assertEqual(len(re.findall(r"\(f->tblva \+ f->tbl_off \+ o->off\) = v;", pp)), 1)
        fn = pp[pp.index("static int p3m4d_wr("):]
        fn = fn[:fn.index("\n}\n")]
        self.assertIn("pcx_outl(0xCFC, v)", fn)
        self.assertIn("f->tblva + f->tbl_off + o->off) = v", fn)
        # p3m4d_wr is called from the two functions that both begin by returning when the service is not armed
        # C9-P3m4d1 (RE-CUT 6, A4 (b) hunk 4): the count of 3 is of the text OUTSIDE the regions and lines of C9-P3m4d1 (that unit's put-back holds ONE more call, pinned exactly, with its plants, in the C9-P3m4d1 module: it is
        # defined once, called once, and the call lies inside p3m4d_open's body, which returns first when the service is not armed: an unarmed boot issues no device write for the new caller either)
        out = pp_outside_d1(self.vmx)
        self.assertEqual(len(re.findall(r"\bp3m4d_wr\(", out)), 3)         # the definition, the call in p3m4d_open, the call in p3m4d_close
        self.assertEqual(len(re.findall(r"\bp3m4d_wr\(", pp)), 4)          # and, in the whole product text, the put-back's one
        # the pin has teeth: a second call outside the marked lines is counted (4); a call on a line that wears the later mark is not this pin's (3)
        site = "        f->switched = 1; g_p3m4d_nsw++;\n"
        self.assertIn(site, self.vmx)
        self.assertEqual(len(re.findall(r"\bp3m4d_wr\(", pp_outside_d1(self.vmx.replace(site, site + "        (void)p3m4d_wr(f, 0, 0u);\n", 1)))), 4)
        self.assertEqual(len(re.findall(r"\bp3m4d_wr\(", pp_outside_d1(self.vmx.replace(site, site + "        (void)p3m4d_wr(f, 0, 0u);   /* C9-P3m4d1 */\n", 1)))), 3)
        for name in ("p3m4d_open", "p3m4d_close"):
            body = pp[pp.index("static void %s(" % name):]
            body = body[:body.index("\n}\n")]
            self.assertTrue(re.match(r"static void %s\(struct lnx \*L\) \{\s*if \(!g_p3m4d_on\) \{ return; \}" % name, body), name)
        # the armed word is set once, after the word-or-lab test; in the product build `lab` is the constant 0
        self.assertEqual(len(re.findall(r"g_p3m4d_on = 1;", pp)), 1)
        self.assertIn("if ((!word && !lab) || (!a->seen && !b->seen)) { return; }", pp)
        self.assertNotIn("0x12378086u", pp)
        self.assertIn("0x12378086u", self.pp_lab)

    def test_the_unit_never_writes_the_interrupt_disable_bit_and_touches_no_local_apic_register(self):
        v = self.vmx
        # bit 10 of the command register appears in the define, in the bound-on-writes test, and nowhere else
        uses = [ln.strip() for ln in v.split("\n") if "P3M4D_CMD_IDS" in ln]
        self.assertEqual(len(uses), 2, uses)
        self.assertTrue(any(ln.startswith("#define P3M4D_CMD_IDS") for ln in uses))
        self.assertTrue(any("((v ^ f->rows.cmd) & P3M4D_CMD_IDS) == 0u" in ln for ln in uses))
        # the unit reads the local APIC's identity by CPUID and MSR 0x802 only: no write of any model-specific register, no use of the page idt.c keeps
        unit = "".join(_REGION.findall(v))
        self.assertNotIn("g_p3m4b_va", unit)
        self.assertNotIn("vx_wrmsr", unit)
        self.assertEqual(re.findall(r"vx_rdmsr\((0x[0-9a-fA-F]+)u\)", unit), ["0x802"])
        self.assertEqual(len(re.findall(r'__asm__ volatile\("cpuid"', unit)), 1)

    def test_the_armed_word_is_set_from_the_command_line_word_or_the_lab_flag_on_the_lab_chipset_and_nowhere_else(self):
        """archi :7576 asked of the unit's module: C9-P3m4b's armed-test now leans on this. g_p3m4d_on is assigned `= 1` once, in p3m4d_bringup, after the test of the word and of the lab flag; the lab flag is
        compiled only under SCENARIO_P3M4D_SWITCH and tested against the lab's two emulated host bridges; g_p3m4b_armed is assigned in the product build once, inside p3m4d_open, behind that word."""
        pp = self.pp
        self.assertEqual(len(re.findall(r"\bg_p3m4d_on\s*=(?!=)", pp)), 2, "g_p3m4d_on = 0; at the head of the bring-up and g_p3m4d_on = 1; once")
        fn = pp[pp.index("static void p3m4d_bringup("):]
        fn = fn[:fn.index("\n}\n")]
        self.assertLess(fn.index("g_p3m4d_on = 0;"), fn.index("word = (uint32_t)p3m4d_word_on("))
        self.assertLess(fn.index("if ((!word && !lab) || (!a->seen && !b->seen)) { return; }"), fn.index("g_p3m4d_on = 1;"))
        self.assertEqual(len(re.findall(r"\bg_p3m4b_armed\s*=(?!=)", pp)), 1)
        self.assertNotIn("lab = ", fn.replace("lab = 0", ""), "the product build never assigns lab but zero")
        lab_src = self.vmx[self.vmx.index("static void p3m4d_bringup("):]
        self.assertIn("#ifdef SCENARIO_P3M4D_SWITCH", lab_src[:lab_src.index("\n}\n")])

    def test_the_family_mark_takes_exactly_the_four_marks_and_the_tooth_stays(self):
        """archi :7561 point 4 and :7577: the shared cut (p3g0c beside_p3m4b, the one p3g0d, p3g0e, p3g0f and p3g0g import) cuts exactly C9-P3m4b, -c, -d and -e, no wider class, and still compares every line that carries none of them."""
        cut = g0c.beside_p3m4b
        body = "int a;\nint b;\n"
        for m in ("b", "c", "d", "e"):
            reg = "/* C9-P3m4%s BEGIN x\n int z; \n/* C9-P3m4%s END */\n\n" % (m, m)
            self.assertEqual(cut(body + reg + "int c;\n"), cut(body + "int c;\n"), "region of mark " + m)
            self.assertEqual(cut(body + "int hook; /* C9-P3m4%s */\nint c;\n" % m), cut(body + "int c;\n"), "marked line of mark " + m)
        for m in ("a", "f", "g", "x"):
            reg = "/* C9-P3m4%s BEGIN x\n int z; \n/* C9-P3m4%s END */\n\n" % (m, m)
            self.assertNotEqual(cut(body + reg + "int c;\n"), cut(body + "int c;\n"), "a region of mark " + m + " is not the family's")
            self.assertNotEqual(cut(body + "int hook; /* C9-P3m4%s */\nint c;\n" % m), cut(body + "int c;\n"), "a marked line of mark " + m + " is not the family's")
        # a region must END with its own mark (the backreference): a b-region closed by a d-end swallows nothing it should not
        crossed = "/* C9-P3m4b BEGIN x\n int z; \n/* C9-P3m4d END */\n\nint tail;\n"
        self.assertIn(" int z; ", cut(crossed).split("\n"), "a b-region closed by a d-end is not a region: its body is compared")
        # the tooth: an unmarked line that differs reds whatever its text claims
        self.assertNotEqual(cut(body + "int c; /* the family mark is C9-P3m4 */\n"), cut(body + "int c;\n"))
        self.assertNotEqual(cut(body + "int d;\n"), cut(body + "int c;\n"))
        # and the real file: the unit's source is the base beside the family
        if _GIT_OK:
            self.assertEqual(cut(self.vmx), cut(_git_show("src/awigos/body/vmx.c")))

    def test_the_unit_keeps_only_a_handful_of_words_in_bss_and_the_guard_measure_passes(self):
        """archi :7695/:7696 (C), mgr's order: the unit's state lives in box_run's frame. The product object is compiled with the build's own flags; the guard module's own verdict function (read, not edited) is run over nm -S, size and objdump -h of it:
        .data+.bss at or under STATIC_STATE_MAX (512), and the statics the unit leaves are the named few, none of them a table."""
        if not (shutil.which("gcc") and shutil.which("nm") and shutil.which("size") and shutil.which("objdump")):
            self.skipTest("SKIP NO-BINUTILS")
        import test_c9_p3c_clock_served_to_a_boxed_guest as p3c

        def measure(extra_text="", defs=()):
            d = tempfile.mkdtemp(prefix="p3m4d-bss-")
            try:
                src = os.path.join(d, "vmx.c")
                with open(src, "w") as f:
                    f.write(self.vmx + extra_text)
                obj = os.path.join(d, "vmx.o")
                cf = ("-m64 -mno-red-zone -mno-mmx -mno-sse -mno-sse2 -ffreestanding -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables -fno-unwind-tables -nostdlib -O2 -std=gnu11").split()
                r = subprocess.run(["gcc"] + cf + ["-I", BODY] + ["-D" + x for x in defs] + ["-c", src, "-o", obj], capture_output=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace")[-300:])
                out = lambda *a: subprocess.run(list(a), capture_output=True, timeout=60).stdout.decode()
                return out("nm", "-S", obj), out("size", obj), out("objdump", "-h", obj)
            finally:
                shutil.rmtree(d, ignore_errors=True)
        nm, size, hdr = measure()
        self.assertEqual(p3c.a3b_static_verdict(nm, size, hdr), (True, "ok"))
        bss = int(re.search(r"^\s*\d+\s+\d+\s+(\d+)", size, re.M).group(1))
        self.assertLessEqual(bss, p3c.STATIC_STATE_MAX)
        names = sorted(n for _a, sz, t, n in re.findall(r"^([0-9a-f]+) ([0-9a-f]+) ([A-Za-z]) (\S+)$", nm, re.M) if t in "bBdD")
        # C9-P3m4e RE-POINT (documented flip, A0-named): the later unit of the family holds its state in box_run's frame as this unit does and reaches it by ONE pointer, g_p3m4e_st (8 bytes): the list gains that name and
        # nothing else; the old list is kept as the red (it no longer equals the .bss), and every symbol but the box page stays within 8 bytes, which the loop below still asserts
        old_names = sorted(["box", "g_guest_module_len", "g_guest_module_phys", "g_p3m4c_apicb", "g_p3m4b_armed", "g_p3m4b_served", "g_p3m4d_apic", "g_p3m4d_nsw", "g_p3m4d_on", "g_p3m4d_st"])
        self.assertEqual(names, sorted(old_names + ["g_p3m4e_st"]))
        self.assertNotEqual(names, old_names)
        for _a, sz, t, n in re.findall(r"^([0-9a-f]+) ([0-9a-f]+) ([A-Za-z]) (\S+)$", nm, re.M):
            if t in "bBdD" and n != "box":
                self.assertLessEqual(int(sz, 16), 8, n)
        # the can-fail plant: the unit's state put back into .bss (a file-scope copy of the struct) reds the guard's own verdict
        nm2, size2, hdr2 = measure("\nstatic volatile struct p3m4d_state g_plant_state;\nvoid p3m4d_plant_touch(unsigned i) { ((volatile uint8_t *)&g_plant_state)[i] = 1; }\n")
        ok, why = p3c.a3b_static_verdict(nm2, size2, hdr2)
        self.assertFalse(ok, why)
        self.assertIn("over", why)

    def test_the_state_is_born_zeroed_in_box_runs_frame_and_the_frame_pointer_is_cleared_at_the_close(self):
        v = self.vmx
        self.assertEqual(len(re.findall(r"^static struct p3m4d_state \*g_p3m4d_st;", v, flags=re.M)), 1)
        self.assertEqual(len(re.findall(r"\bg_p3m4d_st = st;", v)), 1)
        close = v[v.index("static void p3m4d_close(struct lnx *L) {"):]
        close = close[:close.index("\n}\n")]
        self.assertTrue(close.rstrip().endswith("g_p3m4d_st = 0;                                          /* the frame is about to be left */"))
        # the first statements of open and close are the armed test and then the frame's address
        for name in ("p3m4d_open", "p3m4d_close"):
            b = v[v.index("static void %s(struct lnx *L) {" % name):]
            b = b[:b.index("\n}\n")].split("\n")
            self.assertEqual(b[1], "    if (!g_p3m4d_on) { return; }")
            self.assertTrue(b[2].startswith("    struct p3m4d_state *st = g_p3m4d_st;"), name)

    def test_the_unit_adds_the_one_map_call_to_the_table_page_and_no_other_map(self):
        unit = "".join(_REGION.findall(self.vmx))
        self.assertEqual(re.findall(r"vmm_map_device\(([^)]*)\)", _no_comments_local(unit)), ["phys, 0x1000ull, DEV_UC"])
        self.assertNotIn("vmm_map_high_range", unit)

    def test_the_unit_never_edits_diskcheck_idt_or_isr(self):
        for n in ("diskcheck.c", "idt.c", "isr.S"):
            self.assertNotIn("C9-P3m4d", _read(os.path.join(BODY, n)), n)


def _no_comments_local(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


# ============================================================================================
# HOST: THE PURE DERIVATION, COMPILED WITH THE HOST'S COMPILER AND DRIVEN OVER CRAFTED ROWS
# ============================================================================================
def pure_span(text=None):
    src = text if text is not None else _read(VMX_C)
    i = src.index("/* P3M4D-PURE:BEGIN")
    j = src.index("/* P3M4D-PURE:END */") + len("/* P3M4D-PURE:END */")
    return src[i:j]


_DRIVER = r"""
#include <stdint.h>
#include <stdio.h>
%(SPAN)s
static void show(const char *name, const struct p3m4d_rows *r, uint32_t apic) {
    struct p3m4d_rows q = *r; q.apic = (uint8_t)apic;
    struct p3m4d_plan p;
    uint32_t ref = p3m4d_derive(&q, &p);
    printf("PLAN %%s kind=%%u refuse=%%u bar=%%u nops=%%u\n", name, (unsigned)p.kind, (unsigned)ref, (unsigned)p.bar, (unsigned)p.nops);
    for (unsigned k = 0; k < p.nops; k++) printf("OP %%s %%u %%u %%x %%x %%u\n", name, (unsigned)p.op[k].space, (unsigned)p.op[k].size, (unsigned)p.op[k].off, (unsigned)p.op[k].val, (unsigned)p.op[k].why);
}
static struct p3m4d_rows base(void) { struct p3m4d_rows r = {0}; r.presented = 1; r.apic = 1; r.dest_fits = 1; r.tbl_reach = 1; r.cmd = 0x0107; return r; }
int main(void) {
    struct p3m4d_rows r;
    r = base(); r.has_msi = 1; r.msi_off = 0x70; r.msi_ctl = 0x0088; show("labmsi", &r, 1);                                             /* the plain-MSI USB part */
    r = base(); r.has_msix = 1; r.msix_off = 0x90; r.msix_ctl = 0x000f; r.tbl = 0x3000; r.pba = 0x3800; show("labmsix", &r, 1);       /* the MSI-X USB part */
    r = base(); r.has_msix = 1; r.msix_off = 0x40; r.msix_ctl = 0x0040; r.tbl = 0x2000; r.pba = 0x3000; show("labnvme", &r, 1);       /* the NVMe, default shape */
    r = base(); r.has_msix = 1; r.msix_off = 0x40; r.msix_ctl = 0x0040; r.tbl = 0x2000; r.pba = 0x3000; r.cmd = 0x0103; show("labgig", &r, 1);   /* the gigabyte shape: bus-master clear */
    r = base(); r.has_msi = 1; r.msi_off = 0x50; r.msi_ctl = 0x0086; r.cmd = 0x0003; r.dest = 4; show("hpxhci", &r, 1);              /* the HP's USB controller: plain MSI, 64-bit, 8 vectors, off */
    r = base(); r.has_msi = 1; r.msi_off = 0x50; r.msi_ctl = 0x0186; r.has_msix = 1; r.msix_off = 0x70; r.msix_ctl = 0x000f; r.tbl = 0x2000; r.pba = 0x2100; show("hpnvme", &r, 1);   /* the HP's NVMe: both, the table in BAR 0 at +0x2000 */
    r = base(); r.has_msix = 1; r.msix_off = 0x68; r.msix_ctl = 0x0012; r.tbl = 0x00000004; r.pba = 0x00001004; show("hpraid", &r, 1);     /* the HP's RAID function: the table in BAR 4 */
    r = base(); r.has_msix = 1; r.msix_off = 0x68; r.msix_ctl = 0x0012; r.tbl = 0x00000000; r.pba = 0x00001002; show("pbabar2", &r, 1);   /* the pending-bit array in BAR 2 */
    r = base(); r.presented = 0; r.has_msi = 1; r.msi_off = 0x70; r.msi_ctl = 0x0088; show("notpresented", &r, 1);
    r = base(); show("nocap", &r, 1);
    r = base(); r.has_msi = 1; r.msi_off = 0x70; r.msi_ctl = 0x0088; show("apicrefused", &r, 0);
    r = base(); r.has_msi = 1; r.msi_off = 0x70; r.msi_ctl = 0x0088; r.dest_fits = 0; r.dest = 0x100; show("destbig", &r, 2);
    r = base(); r.has_msi = 1; r.msi_off = 0x70; r.msi_ctl = 0x0088; r.dest = 0xFF; show("destmax", &r, 2);
    r = base(); r.has_msix = 1; r.msix_off = 0x40; r.msix_ctl = 0x0040; r.tbl = 0x2000; r.pba = 0x3000; r.tbl_reach = 0; show("noreach", &r, 1);
    r = base(); r.has_msix = 1; r.msix_off = 0x40; r.msix_ctl = 0x0040; r.tbl = 0x0ff8; r.pba = 0x1000; show("cross", &r, 1);
    r = base(); r.has_msix = 1; r.msix_off = 0x40; r.msix_ctl = 0x0040; r.tbl = 0x0fe0; r.pba = 0x1000; show("crossok", &r, 1);           /* the control beside "cross": entry 0 ends at 0xff0, inside the page */
    r = base(); r.has_msi = 1; r.msi_off = 0x80; r.msi_ctl = 0x0000; show("msi32", &r, 1);                                           /* a 32-bit MSI capability */
    r = base(); r.has_msi = 1; r.msi_off = 0x80; r.msi_ctl = 0x00f0; show("msimme", &r, 1);                                          /* multiple-message-enable bits set: cleared to one vector */
    r = base(); r.has_msix = 1; r.msix_off = 0x40; r.msix_ctl = 0xc040; r.tbl = 0x2000; r.pba = 0x3000; show("fmaskset", &r, 1);       /* enable and function mask already set */
    r = base(); r.has_msi = 1; r.msi_off = 0x80; r.msi_ctl = 0x0080; r.cmd = 0x0403; show("idsfound", &r, 1);                         /* the interrupt-disable bit found SET and bus-master clear */
    /* the invariant over EVERY command value: the command register is written only where bus-master is clear, with exactly the value found plus bit 2, and bit 10 is never changed */
    unsigned bad = 0, wrote = 0, kinds = 0;
    for (unsigned cmd = 0; cmd < 0x10000u; cmd++) {
        for (unsigned kind = 0; kind < 2; kind++) {
            struct p3m4d_rows q = base(); q.cmd = (uint16_t)cmd;
            if (kind == 0) { q.has_msi = 1; q.msi_off = 0x70; q.msi_ctl = 0x0088; } else { q.has_msix = 1; q.msix_off = 0x40; q.msix_ctl = 0x0040; q.tbl = 0x2000; q.pba = 0x3000; }
            struct p3m4d_plan p; (void)p3m4d_derive(&q, &p);
            unsigned n04 = 0;
            for (unsigned k = 0; k < p.nops; k++) if (p.op[k].space == P3M4D_CFG && p.op[k].off == 4) {
                n04++; wrote++;
                if (p.op[k].size != 2 || p.op[k].val != (cmd | 4u) || (cmd & 4u) || ((p.op[k].val ^ cmd) & P3M4D_CMD_IDS)) bad++;
            }
            if (!(cmd & 4u) && n04 != 1) bad++;
            if ((cmd & 4u) && n04 != 0) bad++;
            kinds++;
        }
    }
    printf("INVARIANT bad=%%u wrote=%%u cases=%%u\n", bad, wrote, kinds);
    /* the destination */
    uint32_t d, s; int f;
    f = p3m4d_dest(1, 0x12000000u, 0x1234, &d, &s); printf("DEST xapic %%d %%x %%u\n", f, d, s);
    f = p3m4d_dest(1, 0xFFFFFFFFu, 0x1234, &d, &s); printf("DEST xapicmax %%d %%x %%u\n", f, d, s);
    f = p3m4d_dest(2, 0x12000000u, 0xFF, &d, &s); printf("DEST x2ok %%d %%x %%u\n", f, d, s);
    f = p3m4d_dest(2, 0x12000000u, 0x100, &d, &s); printf("DEST x2big %%d %%x %%u\n", f, d, s);
    f = p3m4d_dest(2, 0x12000000u, 0x100000001ull, &d, &s); printf("DEST x2huge %%d %%x %%u\n", f, d, s);
    f = p3m4d_dest(0, 0x12000000u, 0x01, &d, &s); printf("DEST none %%d %%x %%u\n", f, d, s);
    /* the word */
    static const char *w[] = { "awigos_msi=on", "console=ttyS0 awigos_msi=on rdinit=/init", "console=ttyS0 awigos_msi=on", "awigos_msi=on rdinit=/init", "awigos_msi=off", "awigos_msi=one",
        "xawigos_msi=on", "awigos_msi=on\n", "awigos_msi", "AWIGOS_MSI=ON", "console=ttyS0", "foo awigos_msi=on," , "", "foo  awigos_msi=on  bar" };
    for (unsigned k = 0; k < sizeof w / sizeof w[0]; k++) { unsigned n = 0; while (w[k][n]) n++; printf("WORD %%u %%d\n", k, p3m4d_word_on((const uint8_t *)w[k], n)); }
    { const uint8_t z[] = { 'a','w','i','g','o','s','_','m','s','i','=','o','n', 0, 'x' }; printf("WORD nul %%d\n", p3m4d_word_on(z, 15)); }
    { const uint8_t z[] = { 'a','w','i','g','o','s','_','m','s','i','=','o' }; printf("WORD cut %%d\n", p3m4d_word_on(z, 12)); }
    return 0;
}
"""


def run_pure(span=None, flags=()):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    d = tempfile.mkdtemp(prefix="p3m4d-pure-")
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
    plans, ops, other = {}, {}, {}
    for ln in out.splitlines():
        f = ln.split()
        if f[0] == "PLAN":
            plans[f[1]] = dict(kv.split("=") for kv in f[2:])
            ops[f[1]] = []
        elif f[0] == "OP":
            ops[f[1]].append((int(f[2]), int(f[3]), int(f[4], 16), int(f[5], 16), int(f[6])))
        else:
            other.setdefault(f[0], []).append(f[1:])
    return plans, ops, other


CFG, TBL = 0, 1
# the expected write sets, written here from the plan and the spike's measured serials (raw-q2b line 148 to 151, raw-q2e line 148, raw-q2g lines 152 to 157), not from the code
EXPECT_OPS = {
    "labmsi":  [(CFG, 4, 0x74, 0xfee00000, 2), (CFG, 4, 0x78, 0, 3), (CFG, 2, 0x7c, 0x60, 4), (CFG, 2, 0x72, 0x89, 5)],
    "labmsix": [(TBL, 4, 0, 0xfee00000, 6), (TBL, 4, 4, 0, 7), (TBL, 4, 8, 0x60, 8), (TBL, 4, 12, 0, 9), (CFG, 2, 0x92, 0x800f, 10)],
    "labnvme": [(TBL, 4, 0, 0xfee00000, 6), (TBL, 4, 4, 0, 7), (TBL, 4, 8, 0x60, 8), (TBL, 4, 12, 0, 9), (CFG, 2, 0x42, 0x8040, 10)],
    "labgig":  [(CFG, 2, 0x04, 0x0107, 1), (TBL, 4, 0, 0xfee00000, 6), (TBL, 4, 4, 0, 7), (TBL, 4, 8, 0x60, 8), (TBL, 4, 12, 0, 9), (CFG, 2, 0x42, 0x8040, 10)],
    "hpxhci":  [(CFG, 2, 0x04, 0x0007, 1), (CFG, 4, 0x54, 0xfee04000, 2), (CFG, 4, 0x58, 0, 3), (CFG, 2, 0x5c, 0x60, 4), (CFG, 2, 0x52, 0x87, 5)],
    "hpnvme":  [(TBL, 4, 0, 0xfee00000, 6), (TBL, 4, 4, 0, 7), (TBL, 4, 8, 0x60, 8), (TBL, 4, 12, 0, 9), (CFG, 2, 0x72, 0x800f, 10)],
    "msi32":   [(CFG, 4, 0x84, 0xfee00000, 2), (CFG, 2, 0x88, 0x60, 4), (CFG, 2, 0x82, 0x01, 5)],
    "msimme":  [(CFG, 4, 0x84, 0xfee00000, 2), (CFG, 4, 0x88, 0, 3), (CFG, 2, 0x8c, 0x60, 4), (CFG, 2, 0x82, 0x81, 5)],
    "fmaskset": [(TBL, 4, 0, 0xfee00000, 6), (TBL, 4, 4, 0, 7), (TBL, 4, 8, 0x60, 8), (TBL, 4, 12, 0, 9), (CFG, 2, 0x42, 0x8040, 10)],
    "idsfound": [(CFG, 2, 0x04, 0x0407, 1), (CFG, 4, 0x84, 0xfee00000, 2), (CFG, 4, 0x88, 0, 3), (CFG, 2, 0x8c, 0x60, 4), (CFG, 2, 0x82, 0x81, 5)],
    "destmax": [(CFG, 4, 0x74, 0xfee00000 | (0xFF << 12), 2), (CFG, 4, 0x78, 0, 3), (CFG, 2, 0x7c, 0x60, 4), (CFG, 2, 0x72, 0x89, 5)],
}
EXPECT_REFUSE = {"hpraid": (3, 4), "pbabar2": (3, 2), "notpresented": (1, 0), "nocap": (2, 0), "apicrefused": (5, 0), "destbig": (4, 0), "noreach": (6, 0), "cross": (7, 0)}


class TestPureDerivation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = run_pure()
        if out is None:
            raise unittest.SkipTest("SKIP NO-COMPILER: no gcc or cc on this host")
        if out.startswith("COMPILE-FAIL"):
            raise AssertionError(out)
        cls.plans, cls.ops, cls.other = parse_pure(out)

    def test_each_part_type_gets_the_measured_write_set_in_the_measured_order(self):
        for name, want in EXPECT_OPS.items():
            self.assertEqual(self.plans[name]["refuse"], "0", name)
            self.assertEqual(self.ops[name], want, name)
        self.assertEqual({n: self.plans[n]["kind"] for n in ("labmsi", "labmsix", "labnvme", "labgig", "hpxhci", "hpnvme", "msi32")},
                         {"labmsi": "1", "labmsix": "2", "labnvme": "2", "labgig": "2", "hpxhci": "1", "hpnvme": "2", "msi32": "1"})

    def test_each_derived_refusal_refuses_beside_the_legitimate_case_still_passing(self):
        """archi :7577 condition (3): the entered state refused, the table page unreachable and an entry that would cross a page each enter the crafted cases WITH a control that can fail."""
        pairs = (("apicrefused", "labmsi", 5), ("noreach", "labnvme", 6), ("cross", "crossok", 7))
        for refused, legit, code in pairs:
            self.assertEqual(int(self.plans[refused]["refuse"]), code, refused)
            self.assertEqual(self.ops[refused], [], refused)
            self.assertEqual(self.plans[legit]["refuse"], "0", legit)
            self.assertTrue(self.ops[legit], legit)
        # the same rows with the one condition fixed pass: labnvme is noreach with the table page reached; labmsi is apicrefused with a good state; crossok is cross with the entry inside the page
        self.assertEqual(self.ops["crossok"][0], (TBL, 4, 0, 0xfee00000, 6))
        # and a removed refusal lets the bad case write: the source plants
        span = pure_span()
        for old, case in (("if (r->apic != 1u && r->apic != 2u) { return p3m4d_refuse(p, P3M4D_R_APIC); }", "apicrefused"),
                          ("if (((r->tbl & ~7u) & 0xFFFu) + 16u > 0x1000u) { return p3m4d_refuse(p, P3M4D_R_CROSS); }", "cross")):
            self.assertIn(old, span)
            plans, ops, _o = parse_pure(run_pure(span=span.replace(old, "")))
            self.assertEqual(plans[case]["refuse"], "0", case)
            self.assertTrue(ops[case], case)

    def test_the_hps_three_printed_shapes(self):
        # plain MSI 64-bit off: the enable write is control 0x0086 | 1; the NVMe offering both takes MSI-X; the RAID function's table in BAR 4 is refused naming the BAR
        self.assertEqual(self.ops["hpxhci"][-1], (CFG, 2, 0x52, 0x87, 5))
        self.assertEqual(self.plans["hpnvme"]["kind"], "2")
        self.assertEqual(self.plans["hpraid"]["refuse"], "3")
        self.assertEqual(self.plans["hpraid"]["bar"], "4")
        self.assertEqual(self.plans["hpraid"]["nops"], "0")

    def test_every_refusal_names_its_reason_writes_nothing_and_the_order_of_the_checks_holds(self):
        for name, (code, bar) in EXPECT_REFUSE.items():
            self.assertEqual((int(self.plans[name]["refuse"]), int(self.plans[name]["bar"])), (code, bar), name)
            self.assertEqual(self.plans[name]["nops"], "0", name)
            self.assertEqual(self.ops[name], [], name)

    def test_the_gigabyte_shape_writes_bus_master_and_the_default_shape_does_not(self):
        self.assertEqual(self.ops["labgig"][0], (CFG, 2, 0x04, 0x0107, 1))
        self.assertNotIn(0x04, [o[2] for o in self.ops["labnvme"] if o[0] == CFG])

    def test_the_command_register_is_written_only_where_bus_master_is_clear_with_the_value_found_plus_bit_2_and_bit_10_never_changes(self):
        inv = self.other["INVARIANT"][0]
        self.assertEqual(inv, ["bad=0", "wrote=%d" % (2 * 0x8000), "cases=%d" % (2 * 0x10000)])
        self.assertEqual(self.ops["idsfound"][0][3], 0x0407)

    def test_the_destination_and_its_fit(self):
        d = {k[0]: k[1:] for k in self.other["DEST"]}
        self.assertEqual(d["xapic"], ["1", "12", "1"])
        self.assertEqual(d["xapicmax"], ["1", "ff", "1"])
        self.assertEqual(d["x2ok"], ["1", "ff", "2"])
        self.assertEqual(d["x2big"][0], "0")
        self.assertEqual(d["x2huge"][0], "0")
        self.assertEqual(d["none"], ["0", "0", "0"])
        self.assertEqual(self.ops["destmax"][0][3], 0xfeeff000)

    def test_the_word_is_a_whole_token_and_nothing_else(self):
        w = {int(k[0]): int(k[1]) for k in self.other["WORD"] if k[0].isdigit()}
        want = {0: 1, 1: 1, 2: 1, 3: 1, 4: 0, 5: 0, 6: 0, 7: 1, 8: 0, 9: 0, 10: 0, 11: 0, 12: 0, 13: 1}
        self.assertEqual(w, want)
        z = {k[0]: int(k[1]) for k in self.other["WORD"] if not k[0].isdigit()}
        self.assertEqual(z, {"nul": 1, "cut": 0})

    def test_the_span_names_no_body_symbol(self):
        span = pure_span()
        for tok in ("serial_", "pcx_", "vx_", "row_add", "phys_to_virt", "vmm_", "put_hex", "box.", "LNX"):
            self.assertNotIn(tok, span, tok)

    def test_plant_no_enable_drops_the_enable_write_of_both_kinds(self):
        out = run_pure(flags=("-DPLANT_P3M4D_NO_ENABLE",))
        plans, ops, _o = parse_pure(out)
        self.assertEqual(ops["labmsi"], EXPECT_OPS["labmsi"][:-1])
        self.assertEqual(ops["labmsix"], EXPECT_OPS["labmsix"][:-1])
        self.assertNotEqual(ops["labmsi"], self.ops["labmsi"])

    def test_plant_no_unmask_drops_only_the_vector_control_write(self):
        out = run_pure(flags=("-DPLANT_P3M4D_NO_UNMASK",))
        plans, ops, _o = parse_pure(out)
        self.assertEqual(ops["labmsix"], [o for o in EXPECT_OPS["labmsix"] if o[4] != 9])
        self.assertEqual(ops["labmsi"], self.ops["labmsi"])

    def test_plant_no_busmaster_drops_the_command_write(self):
        out = run_pure(flags=("-DPLANT_P3M4D_NO_BUSMASTER",))
        plans, ops, _o = parse_pure(out)
        self.assertEqual(ops["labgig"], EXPECT_OPS["labgig"][1:])
        self.assertEqual(ops["hpxhci"], EXPECT_OPS["hpxhci"][1:])

    def test_source_plants_the_checks_can_fail(self):
        span = pure_span()
        tbl = "if ((r->tbl & 7u) != 0u) { p->bar = (uint8_t)(r->tbl & 7u); return p3m4d_refuse(p, P3M4D_R_BIR); }"
        pba = "if ((r->pba & 7u) != 0u) { p->bar = (uint8_t)(r->pba & 7u); return p3m4d_refuse(p, P3M4D_R_BIR); }"
        # a refusal removed, the bus-master test inverted and the destination test dropped each read differently
        for edits, case in (([("if (!r->tbl_reach) { return p3m4d_refuse(p, P3M4D_R_NOMAP); }", "")], "noreach"),
                            ([("if (!(r->cmd & P3M4D_CMD_BM)) {", "if ((r->cmd & P3M4D_CMD_BM)) {")], "labgig"),
                            ([("if (!r->dest_fits) { return p3m4d_refuse(p, P3M4D_R_DEST); }", "")], "destbig"),
                            ([(tbl, ""), (pba, "")], "hpraid"),
                            ([(pba, "")], "pbabar2")):
            mut = span
            for old, new in edits:
                self.assertIn(old, span)
                mut = mut.replace(old, new)
            out = run_pure(span=mut)
            self.assertFalse(out.startswith("COMPILE-FAIL"), out[:300])
            plans, ops, _o = parse_pure(out)
            self.assertTrue(plans[case] != self.plans[case] or ops[case] != self.ops[case], case)


# ============================================================================================
# HOST: THE DEVICE BLOCK (BOTH MARKED REGIONS, as the body compiles them) OVER A MODEL OF TWO FUNCTIONS' CONFIGURATION SPACE AND TABLE
# ============================================================================================
def unit_text(src=None):
    src = src if src is not None else _read(VMX_C)
    return "\n".join(_REGION.findall(src))


_FN_DRIVER = r"""
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define V_REPORT 3u
#define DEV_UC 0
struct pcx { uint8_t present, bridge, seen, dev, fn, typebits, sz_lat[2]; uint32_t addr, caplen; uint64_t bar, size, foot, va; uint64_t pdpt, pd, pt; uint32_t id_hb, cls_hb, id_ct, cls_ct; uint32_t cmd0;
             uint8_t nvme; const char *why; };
struct dvx { uint8_t wired; };
struct lnx { struct pcx pcx, pcn; struct dvx dv; uint64_t tsc_hz, t_org; const char *stopmsg; };
static uint64_t g_guest_module_phys;
static uint8_t *phys_to_virt(uint64_t p) { return (uint8_t *)(uintptr_t)p; }
static inline uint32_t rd32(const uint8_t *b, uint32_t o) { return (uint32_t)b[o] | ((uint32_t)b[o + 1] << 8) | ((uint32_t)b[o + 2] << 16) | ((uint32_t)b[o + 3] << 24); }
static uint32_t g_p3m4b_armed, g_p3m4b_served; volatile uint32_t g_p3m4b_count, g_p3m4b_spur, g_p3m4b_eoi;
static void serial_puts(const char *s) { fputs(s, stdout); }
static void serial_putc(char c) { fputc(c, stdout); }
static void put_hex(uint64_t v) { printf("0x%%016llx", (unsigned long long)v); }
static void put_dec64(uint64_t v) { printf("%%llu", (unsigned long long)v); }
static uint64_t vx_rdmsr(uint32_t m) { (void)m; return 0; }
static uint64_t vx_rdtsc(void) { return 0; }
/* the model: two functions' configuration space and each one's table page; the latch the body writes to 0xCF8 */
static uint8_t cfg[2][256]; static uint8_t tpage[2][0x1000]; static uint8_t firstpage[2][0x1000]; static uint32_t latch;
static int fidx(uint32_t d) { return d == 4 ? 0 : d == 8 ? 1 : -1; }
static uint32_t pcx_cr(uint32_t d, uint32_t f, uint32_t off) { (void)f; int i = fidx(d); if (i < 0) return 0xFFFFFFFFu; off &= 0xFCu; uint32_t v; memcpy(&v, &cfg[i][off], 4); return v; }
#define NLOG 64
static struct { int i; uint32_t off, size, val; } wlog[NLOG]; static int nlog;
static void pcx_outl(uint16_t port, uint32_t v) {
    if (port == 0xCF8) { latch = v; return; }
    int i = fidx((latch >> 11) & 31u); uint32_t off = latch & 0xFCu;
    if (i >= 0) { memcpy(&cfg[i][off], &v, 4); if (nlog < NLOG) { wlog[nlog].i = i; wlog[nlog].off = off; wlog[nlog].size = 4; wlog[nlog++].val = v; } }
}
static void stub_outw(uint16_t port, uint16_t v) {
    int i = fidx((latch >> 11) & 31u); uint32_t off = (latch & 0xFCu) + (uint32_t)(port - 0xCFCu);
    if (i >= 0) { memcpy(&cfg[i][off], &v, 2); if (nlog < NLOG) { wlog[nlog].i = i; wlog[nlog].off = off; wlog[nlog].size = 2; wlog[nlog++].val = v; } }
}
static int nmap; static uint64_t lastmap;
static uint64_t vmm_map_device(uint64_t phys, uint64_t len, int attr) { (void)attr; (void)len; nmap++; lastmap = phys; return (uint64_t)(uintptr_t)tpage[(phys >> 28) & 1] + (phys & 0xFFFull); }
static int nrows; static unsigned rrs[16]; static uint64_t rv[16], rval[16];
static void row_add(uint32_t reason, uint64_t addr, uint32_t dir, uint32_t size, uint64_t value, uint32_t verdict) { (void)dir; (void)size; (void)verdict; if (nrows < 16) { rrs[nrows] = reason; rv[nrows] = addr; rval[nrows] = value; nrows++; } }
%(UNIT)s
static void setcap(int i, uint32_t cmd, uint32_t capptr) { memset(cfg[i], 0, 256); cfg[i][4] = (uint8_t)cmd; cfg[i][5] = (uint8_t)(cmd >> 8); cfg[i][6] = 0x10; cfg[i][0x34] = (uint8_t)capptr; }
static void put16(int i, uint32_t off, uint32_t v) { cfg[i][off] = (uint8_t)v; cfg[i][off + 1] = (uint8_t)(v >> 8); }
static void put32(int i, uint32_t off, uint32_t v) { memcpy(&cfg[i][off], &v, 4); }
static uint32_t tw(int i, uint32_t byteoff) { uint32_t v; memcpy(&v, &tpage[i][byteoff], 4); return v; }
static uint32_t cw(int i, uint32_t off) { uint32_t v; memcpy(&v, &cfg[i][off & ~3u], 4); return v; }
int main(int argc, char **argv) {
    int shape = argc > 1 ? argv[1][0] - '0' : 0;   /* 0 lab: xHCI MSI-X at 0x90 (table +0x3000), NVMe MSI-X at 0x40 (table +0x2000); 1: xHCI plain MSI; 2: gigabyte (NVMe bus-master clear); 3: the NVMe's BIR crafted to 4 */
    static struct lnx L; static struct pcx a, b;
    memset(&a, 0, sizeof a); memset(&b, 0, sizeof b);
    setcap(0, 0x0107, 0x90); setcap(1, 0x0107, 0x40);
    if (shape == 1) { setcap(0, 0x0107, 0x70); cfg[0][0x70] = 0x05; cfg[0][0x71] = 0; put16(0, 0x72, 0x0088); put32(0, 0x74, 0x11111111u); put32(0, 0x78, 0x22222222u); put16(0, 0x7c, 0x3333); }
    else { cfg[0][0x90] = 0x11; put16(0, 0x92, 0x000f); put32(0, 0x94, 0x3000); put32(0, 0x98, 0x3800); }
    cfg[1][0x40] = 0x11; cfg[1][0x41] = 0x80; put16(1, 0x42, 0x0040); put32(1, 0x44, shape == 3 ? 0x2004u : 0x2000u); put32(1, 0x48, 0x3000);
    if (shape == 2) { cfg[1][4] = 0x03; }
    for (int i = 0; i < 2; i++) for (int w = 0; w < 4; w++) { uint32_t v = (w == 3) ? 1u : 0xA5A50000u + (uint32_t)(i * 16 + w); memcpy(&tpage[i][(i == 0 ? 0x000 : 0x000) + 4 * w], &v, 4); }
    /* the tables sit in the table page at the offset the row names (tbl & 0xFFF), the model's tpage is the page vmm_map_device returns */
    memmove(&tpage[0][0x000], &tpage[0][0x000], 16);
    a.seen = 1; a.dev = 4; a.fn = 0; a.bar = 0x0000000000000000ull; a.va = (uint64_t)(uintptr_t)firstpage[0]; a.id_hb = 0x29c08086u;
    b.seen = 1; b.dev = 8; b.fn = 0; b.nvme = 1; b.bar = 0x10000000ull; b.va = (uint64_t)(uintptr_t)firstpage[1]; b.id_hb = 0x29c08086u;
    L.pcx = a; L.pcn = b; L.pcx.present = 1; L.pcn.present = 1; L.dv.wired = 1;
    g_p3m4d_apic = 1;
    static uint8_t cmdline[64 + 40]; memset(cmdline, 0, sizeof cmdline);
    { const char *c = "console=ttyS0 awigos_msi=on rdinit=/init"; uint32_t n = (uint32_t)strlen(c); uint32_t coff = 40; memcpy(&cmdline[32], &coff, 4); memcpy(&cmdline[36], &n, 4); memcpy(&cmdline[coff], c, n); }
    if (argc > 2 && argv[2][0] == 'w') g_guest_module_phys = (uint64_t)(uintptr_t)cmdline;
    uint8_t c0[2][256], t0[2][0x1000]; memcpy(c0, cfg, sizeof cfg); memcpy(t0, tpage, sizeof tpage);
    static struct p3m4d_state st;
    p3m4d_bringup(&a, &b, &st);
    printf("STATE on=%%u maps=%%d\n", g_p3m4d_on, nmap);
    p3m4d_open(&L);
    printf("STATE switched=%%u armed=%%u writes=%%u nlog=%%d\n", g_p3m4d_nsw, g_p3m4b_armed, st.nwrite, nlog);
    for (int k = 0; k < nlog; k++) printf("CFGW fn=%%d off=%%x size=%%u val=%%x\n", wlog[k].i, wlog[k].off, wlog[k].size, wlog[k].val);
    for (int i = 0; i < 2; i++) { printf("TBL fn=%%d", i); for (int w = 0; w < 4; w++) printf(" %%x", tw(i, 4 * w)); printf("\n"); }
    printf("CTL xhci cmd=%%x  nvme cmd=%%x  xhci msix-ctl=%%x msi-ctl=%%x  nvme msix-ctl=%%x\n", cw(0, 4) & 0xFFFF, cw(1, 4) & 0xFFFF, (cw(0, 0x90) >> 16) & 0xFFFF, (cw(0, 0x70) >> 16) & 0xFFFF, (cw(1, 0x40) >> 16) & 0xFFFF);
    printf("ROWS %%d", nrows); for (int k = 0; k < nrows; k++) printf(" %%x:%%llx:%%llx", rrs[k], (unsigned long long)rv[k], (unsigned long long)rval[k]); printf("\n");
    int mid = nlog;
    p3m4d_close(&L);
    printf("RESTORE writes=%%d\n", nlog - mid);
    for (int k = mid; k < nlog; k++) printf("CFGR fn=%%d off=%%x size=%%u val=%%x\n", wlog[k].i, wlog[k].off, wlog[k].size, wlog[k].val);
    printf("EQUAL cfg=%%d table=%%d\n", memcmp(c0, cfg, sizeof cfg) == 0, memcmp(t0, tpage, sizeof tpage) == 0);
    return 0;
}
"""


def run_fn(shape="0", word=False, flags=("-DSCENARIO_P3M4D_SWITCH",), unit=None):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    u = unit if unit is not None else unit_text()
    old = 'static inline void p3m4d_outw(uint16_t port, uint16_t v) { __asm__ volatile("outw %0, %1" : : "a"(v), "Nd"(port)); }'
    assert old in u
    u = u.replace(old, "static inline void p3m4d_outw(uint16_t port, uint16_t v) { stub_outw(port, v); }")
    d = tempfile.mkdtemp(prefix="p3m4d-fn-")
    try:
        src = os.path.join(d, "t.c")
        with open(src, "w") as f:
            f.write(_FN_DRIVER % {"UNIT": u})
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-std=gnu11"] + list(flags) + [src, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            return "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        return subprocess.run([exe, shape] + (["w"] if word else []), capture_output=True, timeout=60).stdout.decode()
    finally:
        shutil.rmtree(d, ignore_errors=True)


def addr_of(out):
    """the message address the block printed: 0xfee00000 | destination << 12 (the destination is the model host's own CPUID APIC ID, whatever it is)"""
    return 0xfee00000 | (int(re.search(r"destination=0x([0-9a-f]+)", out).group(1), 16) << 12)


def cfgw(out, tag="CFGW"):
    return [(int(m[0]), int(m[1], 16), int(m[2]), int(m[3], 16)) for m in re.findall(r"^%s fn=(\d+) off=([0-9a-f]+) size=(\d+) val=([0-9a-f]+)" % tag, out, flags=re.M)]


class TestTheDeviceBlock(unittest.TestCase):
    """The executor, compiled from the body's own text over a model of two functions: what it writes and in what order, that every register is read before it is written, that the restore returns every byte, and the plants."""
    @classmethod
    def setUpClass(cls):
        out = run_fn("0")
        if out is None:
            raise unittest.SkipTest("SKIP NO-COMPILER: no gcc or cc on this host")
        if out.startswith("COMPILE-FAIL"):
            raise AssertionError(out)
        cls.out = out

    def test_the_lab_flag_arms_the_service_on_the_lab_chipset_and_one_table_page_is_mapped_for_each_msix_table_past_the_first_page(self):
        self.assertIn("STATE on=1 maps=2", self.out)                    # the xHCI's table at +0x3000 and the NVMe's at +0x2000: one map each
        self.assertIn("STATE switched=2 armed=1", self.out)

    def test_the_configuration_writes_are_the_measured_ones_in_the_measured_order(self):
        # fn 0 (xHCI, MSI-X ctl 0x000f): the control word enable; fn 1 (NVMe): the control word enable. Table writes go through memory (see the TBL lines)
        self.assertEqual([(i, off, size, val) for i, off, size, val in cfgw(self.out)], [(0, 0x92, 2, 0x800f), (1, 0x42, 2, 0x8040)])

    def test_the_tables_hold_the_message_and_the_vector_with_the_entry_unmasked(self):
        a = "%x" % addr_of(self.out)
        self.assertIn("TBL fn=0 %s 0 60 0" % a, self.out)
        self.assertIn("TBL fn=1 %s 0 60 0" % a, self.out)
        self.assertEqual(int(re.search(r"message-address=0x([0-9a-f]+)", self.out).group(1), 16), addr_of(self.out))

    def test_every_register_is_put_back_as_found_and_the_restore_runs_in_reverse(self):
        self.assertIn("EQUAL cfg=1 table=1", self.out)
        r = cfgw(self.out, "CFGR")
        self.assertEqual(r, [(0, 0x92, 2, 0x000f), (1, 0x42, 2, 0x0040)])

    def test_the_prior_state_is_three_ledger_rows_a_function(self):
        m = re.search(r"^ROWS (\d+)", self.out, flags=re.M)
        self.assertEqual(int(m.group(1)), 6)
        rows = re.search(r"^ROWS \d+(.*)$", self.out, flags=re.M).group(1).split()
        self.assertEqual([r.split(":")[0] for r in rows], ["4d40", "4d41", "4d42"] * 2)
        # the state row packs the command register, the control word and the kind (2 = MSI-X): 0x0107 | 0x000f << 16 | 2 << 32
        self.assertEqual(int(rows[0].split(":")[2], 16), 0x0107 | (0x000f << 16) | (2 << 32))

    def test_the_block_names_every_write_before_the_first_is_made_and_each_is_read_back(self):
        o = self.out
        self.assertLess(o.index("P3M4D-BLOCK: end (the first write follows)"), o.index("P3M4D-W fn=00:04.0 n=1"))
        self.assertEqual(len(re.findall(r"^P3M4D-BLOCK: write fn=", o, flags=re.M)), 10)
        self.assertEqual(len(re.findall(r"^P3M4D-W fn=.* read-back=", o, flags=re.M)), 10)
        self.assertIn("destination=0x", o)
        self.assertIn("source=cpuid-leaf-1-ebx-31:24", o)
        self.assertIn("the translation unit's status is NOT read before the switch", o)
        self.assertIn("local-apic entered-state=ok-xapic", o)
        self.assertIn("armed-by=lab-flag", o)

    def test_the_plain_msi_shape_writes_address_data_then_the_enable_and_restores_all_of_them(self):
        out = run_fn("1")
        self.assertEqual(cfgw(out), [(0, 0x74, 4, 0xfee00000 | (int(re.search(r"destination=0x([0-9a-f]+)", out).group(1), 16) << 12)), (0, 0x78, 4, 0), (0, 0x7c, 2, 0x60), (0, 0x72, 2, 0x89), (1, 0x42, 2, 0x8040)])
        self.assertIn("EQUAL cfg=1 table=1", out)
        self.assertEqual(cfgw(out, "CFGR")[:4], [(0, 0x72, 2, 0x0088), (0, 0x7c, 2, 0x3333), (0, 0x78, 4, 0x22222222), (0, 0x74, 4, 0x11111111)])

    def test_the_gigabyte_shape_writes_bus_master_first_and_puts_it_back_last(self):
        out = run_fn("2")
        w = cfgw(out)
        self.assertEqual([x for x in w if x[0] == 1][0], (1, 0x04, 2, 0x0107))
        self.assertEqual([x for x in cfgw(out, "CFGR") if x[0] == 1][-1], (1, 0x04, 2, 0x0103))
        self.assertEqual([x for x in w if x[0] == 1][1:], [(1, 0x42, 2, 0x8040)])
        self.assertIn("EQUAL cfg=1 table=1", out)
        # the default shape writes no command register
        self.assertNotIn(0x04, [off for _i, off, _s, _v in cfgw(self.out)])

    def test_a_table_in_bar_4_is_refused_naming_the_bar_and_nothing_is_written_to_that_function(self):
        out = run_fn("3")
        self.assertIn("fn=00:08.0 REFUSED: an MSI-X table or pending-bit array lies in a BAR the box does not map (its BAR index is not 0) (BAR 4)", out)
        self.assertEqual([(i, off) for i, off, _s, _v in cfgw(out)], [(0, 0x92)])
        self.assertIn("STATE on=1 maps=1", out)                       # no table page is mapped for the refused function
        self.assertIn("EQUAL cfg=1 table=1", out)

    def test_the_word_arms_the_service_in_the_product_build_with_no_lab_flag(self):
        out = run_fn("0", word=True, flags=())
        self.assertIn("armed-by=word awigos_msi=on", out)
        self.assertIn("STATE switched=2 armed=1", out)
        # the same build with the word absent writes nothing, maps nothing and prints nothing
        quiet = run_fn("0", word=False, flags=())
        self.assertIn("STATE on=0 maps=0", quiet)
        self.assertIn("STATE switched=0 armed=0 writes=0 nlog=0", quiet)
        self.assertNotIn("P3M4D", quiet)
        self.assertIn("EQUAL cfg=1 table=1", quiet)

    def test_the_lab_flag_alone_arms_nothing_on_a_chipset_that_is_not_the_labs(self):
        u = unit_text().replace("0x12378086u || x->id_hb == 0x29c08086u", "0x12378086u || x->id_hb == 0x29c08086u + 1u")
        out = run_fn("0", unit=u)
        self.assertIn("STATE on=0 maps=0", out)
        self.assertNotIn("P3M4D", out)

    def test_plant_the_restore_skipped_leaves_the_bytes_different(self):
        out = run_fn("0", flags=("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_RESTORE"))
        self.assertIn("EQUAL cfg=0 table=0", out)
        self.assertIn("NOT RESTORED (the plant)", out)

    def test_plant_the_enable_omitted_writes_no_control_word(self):
        out = run_fn("0", flags=("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_ENABLE"))
        self.assertEqual(cfgw(out), [])
        # C9-P3m4d1 (RE-CUT 6, A4 (b) hunk 1): the writes were made and the enable never took, so each function is REFUSED, its writes put back as found at once, and none is counted switched: the table holds what it held
        self.assertIn("STATE switched=0", out)
        self.assertEqual(len(re.findall(r"REFUSED: the enable did not take: the control word reads back", out)), 2)
        self.assertEqual(len(re.findall(r"^P3M4D-AFTER .* EQUAL$", out, flags=re.M)), 8)
        self.assertNotIn("DIFFERENT", out)
        self.assertNotIn("TBL fn=0 %x 0 60 0" % addr_of(out), out)
        self.assertIn("TBL fn=0 a5a50000 a5a50001 a5a50002 1", out)
        # the expectation can fail: the same cell with the gate removed has the OLD outcome (counted switched, the table entry written), and with the put-back removed the table is not as found
        old = run_fn("0", flags=("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_ENABLE", "-DPLANT_P3M4D1_NO_GATE"))
        self.assertIn("STATE switched=2", old)
        self.assertNotIn("REFUSED", old)
        self.assertIn("TBL fn=0 %x 0 60 0" % addr_of(old), old)
        kept = run_fn("0", flags=("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_ENABLE", "-DPLANT_P3M4D1_NO_RESTORE"))
        self.assertIn("NOT RESTORED (the plant)", kept)
        self.assertIn("DIFFERENT", kept)
        self.assertIn("TBL fn=0 %x 0 60 0" % addr_of(kept), kept)

    def test_plant_the_unmask_omitted_leaves_the_entry_masked(self):
        out = run_fn("0", flags=("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_UNMASK"))
        self.assertIn("TBL fn=0 %x 0 60 1" % addr_of(out), out)

    def test_plant_the_bus_master_omitted_leaves_the_command_register_alone(self):
        out = run_fn("2", flags=("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_BUSMASTER"))
        self.assertNotIn(0x04, [off for _i, off, _s, _v in cfgw(out)])

    def test_the_bound_on_writes_refuses_a_write_outside_the_named_set_and_makes_none(self):
        # a derived op aimed at configuration offset 0x10 (a BAR) is refused by the executor itself, beside the derivation
        u = unit_text().replace("p3m4d_add(p, P3M4D_CFG, (uint32_t)r->msix_off + 2u, 2u,", "p3m4d_add(p, P3M4D_CFG, 0x10u, 4u,")
        out = run_fn("0", unit=u)
        self.assertIn("P3M4D-STOP: a write outside the named set REFUSED (nothing was written)", out)
        self.assertNotIn(0x10, [off for _i, off, _s, _v in cfgw(out)])
        # and an op that would change the interrupt-disable bit of the command register is refused too
        u2 = unit_text().replace("(uint32_t)(r->cmd | P3M4D_CMD_BM), 1u);", "(uint32_t)(r->cmd | P3M4D_CMD_BM | P3M4D_CMD_IDS), 1u);")
        out2 = run_fn("2", unit=u2)
        self.assertIn("P3M4D-STOP: a write outside the named set REFUSED (nothing was written)", out2)
        self.assertNotIn(0x04, [off for _i, off, _s, _v in cfgw(out2)])

    def test_the_table_is_written_only_through_the_page_the_one_map_returned(self):
        self.assertIn("STATE on=1 maps=2", self.out)


# ============================================================================================
# THE LAB CELLS: the driver (guest-gated; both host locks are the caller's), one boot at a time, a monitor hook that reads the emulator's own view after the box has ended
# ============================================================================================
import test_c9_p3m1_the_box_presents_the_controller_and_the_disk as p3m1  # noqa: E402
import test_c9_p3g0d_the_real_machines_disk_answers as g0d  # noqa: E402  (MON_PY: the monitor socket helper the earlier units uploaded to the guest)

EVC = os.path.join(EVD, "C9-P3m4d-A-DEVICE-IS-SWITCHED-OVER-TO-MESSAGES-FROM-ITS-OWN-ROWS-AND-PUT-BACK-AS-FOUND")
CELLS = os.path.join(EVC, "cells")
BASE_CELLS = os.path.join(EVC, "cells-base")
# AWIG-RENAME-BULK (SCREEN class, ruled): the guest test that compares a FRESH boot with the pre-edit cell reads the cell re-taken on the renamed tree (scripts/retake_cells.sh writes it); the host tests that compare two FILED cells keep the old pair
BASE_CELLS_RENAMED = os.path.join(EVC + "-renamed", "cells-base")
GWD = p3m1.WD                       # the guest's scratch folder of the P3m1 driver
FLAG = "SCENARIO_P3M4D_SWITCH -DP3M4D_STOP_SECS=150"      # the first attempt used 40 s: the stage had reached only the kernel boot / the module loads, so no device phase was shown
_NEC = "-drive if=none,id=stick,file=%s/stick.img,format=raw,readonly=on -device nec-usb-xhci%%s -device usb-storage,drive=stick" % GWD
SHAPES = {
    "both": p3m1.SHAPES["both"],                                                    # the MSI-X USB controller and the NVMe disk (default shape)
    "nodisk": p3m1.SHAPES["nodisk"],                                                # the MSI-X USB controller alone
    "msi": _NEC % ",msix=off",                                                      # the plain-MSI USB controller (the nec model with MSI-X off)
    "nocap": _NEC % ",msi=off,msix=off",                                            # a function that lists neither capability
    "gig": p3m1.SHAPES["both"] + " -device pci-testdev,addr=0x10,membar=1G -device pci-testdev,addr=0x11,membar=1G",   # the gigabyte shape: the NVMe's bus-master clear
    "q35i": "-machine q35 -device intel-iommu " + p3m1.STICK_DRIVE,                 # q35 with a translation unit present and remapping not enabled
}
CELL_DEFS = {   # name: (shape, build fault word list, word on the guest command line, ceiling seconds)
    "u-both": ("both", "", False, 200), "u-both2": ("both", "", False, 200), "u-nodisk": ("nodisk", "", False, 200), "u-nodisk2": ("nodisk", "", False, 200),
    "c-msi": ("msi", "", False, 200), "c-gig": ("gig", "", False, 130), "c-q35i": ("q35i", "", False, 200), "c-nocap": ("nocap", "", False, 200),
    "f-msi": ("msi", FLAG, False, 330), "f-msix": ("nodisk", FLAG, False, 330), "f-nvme": ("both", FLAG, False, 330), "f-gig": ("gig", FLAG, False, 330), "f-q35i": ("q35i", FLAG, False, 330),
    "f-word": ("both", "", True, 330),
    "r-bir4": ("both", FLAG + " -DSCENARIO_P3M4D_BIR4", False, 330), "r-nocap": ("nocap", FLAG, False, 330),
    "p-noenable": ("msi", "PLANT_P3M4D_NO_ENABLE -D" + FLAG, False, 330), "p-nounmask": ("both", "PLANT_P3M4D_NO_UNMASK -D" + FLAG, False, 330),
    "p-nobusmaster": ("gig", "PLANT_P3M4D_NO_BUSMASTER -D" + FLAG, False, 330), "p-norestore": ("nodisk", "PLANT_P3M4D_NO_RESTORE -D" + FLAG, False, 330),
    "b-both": ("both", "", False, 200), "b-nodisk": ("nodisk", "", False, 200),     # the pre-edit twin: built from `git archive` of BASE_COMMIT (P3M4D_TREE)
}
WORD_CMDLINE = "console=ttyS0,115200 earlyprintk=serial,ttyS0,115200 rdinit=/init panic=-1 awigos_msi=on"
QTRACE = ('-D %s/qlog-@TAG@.txt -trace "pci_nvme_irq_*" -trace "usb_xhci_irq_*" -trace usb_xhci_queue_event -trace pci_cfg_write -trace msix_write_config '
          '-trace "kvm_irqchip_update_msi_route" -monitor unix:%s/mon-@TAG@.sock,server,nowait') % (GWD, GWD)
_MEM_FLOOR_KB = 1572864          # 1536 MiB, never lowered


def _slots(serial):
    """the presented functions' slots (dev, fn) as the box printed them: BOX-PCI-IRQ lines."""
    return [(int(a, 16), int(b)) for a, b in re.findall(r"^BOX-PCI-IRQ: slot=00:([0-9a-f]+)\.(\d+)", serial, flags=re.M)]


def _dump_cmds(dev, fn):
    cmds = []
    for off in range(0, 256, 4):
        cmds += ["o /w 0xcf8 0x%08x" % (0x80000000 | (dev << 11) | (fn << 8) | off), "i /w 0xcfc"]      # HMP's /w is the 32-bit word (the first cell: `invalid char in format: 'l'`)
    return cmds


def parse_dump(raw):
    """{(dev, fn): bytes(256)} from the monitor's output of the dump commands: each `i /l 0xcfc` answers `0x........`; the commands come in the order of the request."""
    out, cur, vals = {}, None, []
    for m in re.finditer(r"=== CMD (.*?)\n(.*?)(?=\n=== CMD |\Z)", raw, flags=re.S):
        cmd, body = m.group(1), m.group(2)
        a = re.match(r"o /w 0xcf8 0x([0-9a-f]{8})", cmd)
        if a:
            v = int(a.group(1), 16)
            cur = ((v >> 11) & 31, (v >> 8) & 7)
            continue
        if cmd.startswith("i /w 0xcfc") and cur is not None:
            h = re.findall(r"0x([0-9a-f]{8})\b", body)            # the monitor echoes the typed line first (with its editing escapes): the answer is the last 8-digit hex
            out.setdefault(cur, bytearray()).extend((int(h[-1], 16) if h else 0xFFFFFFFF).to_bytes(4, "little"))
    return {k: bytes(v) for k, v in out.items()}


def parse_xp(raw):
    """{gpa: [4 words]} from `xp /4wx <gpa>` answers (the monitor echoes the typed line with its editing escapes first; the answer line is `<16 hex>: 0x........ 0x........ 0x........ 0x........`)."""
    out = {}
    for m in re.finditer(r"=== CMD xp /4wx 0x([0-9a-f]+)\n(.*?)(?=\n=== CMD |\Z)", raw, flags=re.S):
        for ln in m.group(2).split("\n"):
            w = re.match(r"^[0-9a-f]{8,16}:((?: 0x[0-9a-f]{8}){4})", ln)
            if w:
                out[int(m.group(1), 16)] = [int(x, 16) for x in w.group(1).split()]
                break
    return out


def parse_lapic_id(raw):
    """the emulator's own APIC id of CPU 0: `qom-get <cpu> apic-id` (this qemu's `info lapic` prints no ID line), else the ID line of `info lapic` when a build prints one."""
    m = re.search(r"=== CMD qom-get \S+ apic-id\n(.*?)(?=\n=== CMD |\Z)", raw, flags=re.S)
    if m:
        nums = re.findall(r"^\s*(?:0x)?([0-9]+|[0-9a-f]+x?[0-9a-f]*)\s*$", re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", m.group(1)), flags=re.M)
        for n in reversed(nums):
            try:
                return int(n, 0)
            except ValueError:
                continue
    m = re.search(r"=== CMD info lapic\n(.*?)(?=\n=== CMD |\Z)", raw, flags=re.S)
    if m:
        h = re.search(r"\bID\s*=?\s*(?:0x)?([0-9a-f]+)", m.group(1), flags=re.I)
        return int(h.group(1), 16) if h else None
    return None


def qlog_counts(qlog):
    """the emulator's own event counts from its trace log."""
    return {"nvme_irq_msix": len(re.findall(r"pci_nvme_irq_msix", qlog)), "nvme_irq_masked": len(re.findall(r"pci_nvme_irq_masked", qlog)),
            "nvme_irq_any": len(re.findall(r"pci_nvme_irq_", qlog)), "xhci_irq": len(re.findall(r"usb_xhci_irq_", qlog)), "xhci_events": len(re.findall(r"usb_xhci_queue_event", qlog)),
            "cfg_writes": len(re.findall(r"pci_cfg_write", qlog))}


def qlog_cfg_writes(qlog):
    """[(device, 'dev:fn', offset, value)] of the emulator's own config-write trace, in order."""
    out = []
    for m in re.finditer(r"pci_cfg_write (\S+) ([0-9a-f]{2}:[0-9a-f]{2}\.[0-9a-f]) @0x([0-9a-f]+) <- 0x([0-9a-f]+)", qlog):      # the emulator's form: `pci_cfg_write nvme 00:08.0 @0x42 <- 0x8040`
        out.append((m.group(1), m.group(2), int(m.group(3), 16), int(m.group(4), 16)))
    return out


def cell_module(d, tag, cmdline):
    """the stage's module built on the guest by the fixture's own build.sh with this command line, twice, the two blobs byte-identical (the P3m1 builder's rule, with a command line)."""
    p3m1._upload_fixture(d)
    kernel = d._kernel()
    outs = []
    for k in (1, 2):
        out = "%s/mod-%s-%d.img" % (GWD, tag, k)
        r = d._ssh("cd %s/clean/tests/fixtures/c9_p3m1_linux && bash build.sh %s both %s '%s'" % (GWD, kernel, out, cmdline), timeout=300)
        assert r.returncode == 0, "module build failed: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
        outs.append(r.stdout.decode(errors="replace"))
    blobs = [re.search(r"^BLOB sha256 (\S+)", o, re.M).group(1) for o in outs]
    assert blobs[0] == blobs[1], "the two module builds differ"
    return "%s/mod-%s-1.img" % (GWD, tag), outs[0]


def boot_with_monitor(d, out, mod, tag, extra, wait_s, end_re="BODY-HALT|BOX: FAIL|BOX: none", capture_at_ceiling=False):
    """p3e's _boot with the emulator's trace log and monitor: after the end marker (qemu still alive) the monitor reads the presented functions' configuration space, the table words and the APIC id, the trace log is fetched,
    and only then is the boot stopped by its own pid. Returns the dict of p3e's _boot plus mon (raw monitor output), qlog and the dump."""
    import body_boot_guard as _bbg
    tw = time.time()
    mem = p3m1.p3l._host_mem_wait()           # the floor again, immediately before the boot itself (the builds before it take minutes), inside the caller's locks
    FLOOR_WAITED[0] += time.time() - tw
    sys.stderr.write("MEMAVAILABLE-IMMEDIATELY-BEFORE-QEMU %s: %d MiB (floor %d) at %s\n" % (tag, mem // 1024, _MEM_FLOOR_KB // 1024, time.strftime("%H:%M:%S")))
    ser = "%s/serial-%s.txt" % (GWD, tag)
    pidf = "%s/qemu-%s.pid" % (GWD, tag)
    ql = "%s/qlog-%s.txt" % (GWD, tag)
    sock = "%s/mon-%s.sock" % (GWD, tag)
    extra = extra + " " + QTRACE.replace("@TAG@", tag)
    remote = (
        "READY=0; AVAIL=0; NESTED=1; "
        "for _k in $(seq 1 20); do AVAIL=$(free -m | awk '/Mem:/{print $7}'); NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; sleep 15; done; "
        "if [ \"$READY\" -ne 1 ]; then echo BOOT-SKIPPED avail=$AVAIL nested=$NESTED; exit 0; fi; "
        "rm -f %s %s %s %s; "
        "%ssetsid sudo -n timeout --signal=KILL %d %s -serial file:%s -kernel %s/body.img -initrd \"%s\" -pidfile %s </dev/null >/dev/null 2>&1 & sleep 2; echo launched"
        % (ser, pidf, ql, sock, _bbg.LOCKED, wait_s + 2 + 240, d._QEMU + " " + extra, ser, out, mod, pidf))      # the 240 s after the ceiling are the monitor's reading time; the boot is stopped by its own pid when it is read
    r = d._ssh(remote, timeout=60 + _bbg.LOCK_WAIT_S + wait_s)
    assert "BOOT-SKIPPED" not in r.stdout.decode(errors="replace"), r.stdout.decode(errors="replace")
    t0 = time.time()
    ended, started, deadline = "ceiling", False, time.time() + wait_s
    while time.time() < deadline + (0 if started else _bbg.LOCK_WAIT_S):
        rr = d._ssh("grep -aqE '%s' %s 2>/dev/null && echo HIT; [ -f %s ] && sudo -n kill -0 $(sudo -n cat %s) 2>/dev/null && echo RUNNING; true" % (end_re, ser, pidf, pidf), timeout=30)
        if b"HIT" in rr.stdout:
            ended = "marker"
            break
        if b"RUNNING" in rr.stdout:
            if not started:
                started, t0 = True, time.time()
                deadline = t0 + wait_s
        elif started:
            ended = "qemu-exited"
            break
        time.sleep(2)
    elapsed = time.time() - t0
    time.sleep(2)
    serial = d._ssh("cat %s 2>/dev/null; true" % ser, timeout=120).stdout.decode(errors="replace").replace("\r", "")
    mon, dump = "", {}
    if ended in ("marker", "ceiling") and (ended == "marker" or capture_at_ceiling):
        d._ssh("cat > %s/mon.py" % GWD, data=g0d.MON_PY.encode(), timeout=30)
        cmds = ["info lapic", "qom-get /machine/unattached/device[0] apic-id", "info cpus", "info pci"]
        for dev, fn in _slots(serial):
            cmds += _dump_cmds(dev, fn)
        mon = d._ssh("sudo -n python3 %s/mon.py %s 1.0 %s" % (GWD, sock, " ".join("'%s'" % c for c in cmds)), timeout=900).stdout.decode(errors="replace")
        dump = parse_dump(mon)
        # the table words: entry 0 of each function whose MSI-X locator the dump holds (BAR0 + table offset), read through the emulated memory
        xp = []
        for (dev, fn), b in dump.items():
            if b[0x34] and b[6] & 0x10:
                ptr = b[0x34] & 0xFC
                for _g in range(12):
                    if ptr < 0x40:
                        break
                    if b[ptr] == 0x11:
                        tbl = int.from_bytes(b[ptr + 4:ptr + 8], "little")
                        bar = (int.from_bytes(b[0x10:0x14], "little") & ~0xF) | ((int.from_bytes(b[0x14:0x18], "little") << 32) if ((b[0x10] >> 1) & 3) == 2 else 0)
                        if (tbl & 7) == 0:
                            xp.append("xp /4wx 0x%x" % (bar + (tbl & ~7)))
                        break
                    ptr = b[ptr + 1] & 0xFC
        if xp:
            mon += d._ssh("sudo -n python3 %s/mon.py %s 1.0 %s" % (GWD, sock, " ".join("'%s'" % c for c in xp)), timeout=300).stdout.decode(errors="replace")
    qlog = d._ssh("sudo -n grep -a -E 'pci_cfg_write|pci_nvme_irq|usb_xhci|msix|msi_route' %s 2>/dev/null | head -c 6000000; true" % ql, timeout=300).stdout.decode(errors="replace")
    d._ssh("_p=$(sudo -n cat %s 2>/dev/null || true); if [ -n \"$_p\" ] && grep -qaF -- %s /proc/$_p/cmdline 2>/dev/null; then sudo -n kill -9 $_p 2>/dev/null || true; fi; "
           "sudo -n rm -f %s %s %s; true" % (pidf, pidf, pidf, sock, ql), timeout=120)
    return {"serial": serial, "elapsed": elapsed, "ended": ended, "mon": mon, "qlog": qlog, "dump": dump}


_MODS = {}
FLOOR_WAITED = [0.0]          # seconds the batch waited for the 1536 MiB floor (read by the memory-hygiene call at the batch's end)


def run_cell(name, outdir):
    """one cell: the body built with the cell's flags (cached), the stage module (with the word on the command line for the word cell), the boot with the monitor; the files kept in outdir."""
    shape, fault, word, wait_s = CELL_DEFS[name]
    d = p3m1._driver()
    tw = time.time()
    mem = p3m1.p3l._host_mem_wait()
    FLOOR_WAITED[0] += time.time() - tw
    sys.stderr.write("MEMAVAILABLE-IMMEDIATELY-BEFORE-BOOT %s: %d MiB (floor %d) at %s\n" % (name, mem // 1024, _MEM_FLOOR_KB // 1024, time.strftime("%H:%M:%S")))
    before = p3m1._facts("before " + name)
    tag = "m4d-" + name
    key = "word" if word else "std"
    if key not in _MODS:       # the stage's module is built once per command line (twice, the two blobs byte-identical), not once per cell
        _MODS[key] = cell_module(d, key, WORD_CMDLINE) if word else p3m1.build_module(key)
    mod, build_out = _MODS[key]
    out = d._build("p" + re.sub(r"\W+", "_", fault.lower()), fault) if fault else d._build("plain")
    body = d._ssh("sha256sum %s/body.img" % out, timeout=30).stdout.decode(errors="replace").strip()
    nbytes = int(d._ssh("stat -c %%s %s/body.img" % out, timeout=30).stdout.decode().strip())      # the size of the image THIS boot used (board :7632 condition 1: the shift is derived from the byte sizes)
    nend, nend_bad = m4b.image_end(d._ssh("head -c %d %s/body.img" % (m4b.MB_SCAN, out), timeout=30).stdout)      # the in-memory end of THIS image, read from its own loader header (board :10988 (a): the shift is derived from the two ends)
    assert nend is not None, nend_bad
    for nm, data in (("stick.img", p3m1.stick_image()), ("nvme.img", p3m1.nvme_image())):
        w = d._ssh("cat > %s/%s" % (GWD, nm), data=data, timeout=60)
        assert w.returncode == 0, w.stderr.decode(errors="replace")
    img_before = d._ssh("cd %s && sha256sum stick.img nvme.img" % GWD, timeout=30).stdout.decode(errors="replace").strip()
    b = boot_with_monitor(d, out, mod, tag, SHAPES[shape], wait_s, capture_at_ceiling=(name.startswith("c-")))   # an UNFLAGGED control may be read at the ceiling: the unflagged box writes no device register and the guest's accesses are shadowed, so the emulator's configuration space is the as-found one
    img_after = d._ssh("cd %s && sha256sum stick.img nvme.img" % GWD, timeout=30).stdout.decode(errors="replace").strip()
    after = p3m1._facts("after " + name)
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "S-%s.txt" % name), "w") as f:
        f.write("# boot %s: ended=%s elapsed=%.1f s (ceiling %d s) shape=%s fault=%s word=%s\n" % (name, b["ended"], b["elapsed"], wait_s, shape, fault or "none", word))
        f.write("# %s\n# %s\n# body %s\n# body-bytes %d\n# body-end 0x%x\n# extra %r\n# images before: %s\n# images after: %s\n" % (before, after, body, nbytes, nend, SHAPES[shape], img_before.replace("\n", " | "), img_after.replace("\n", " | ")))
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
# THE CELL CHECKERS (pure over a cell's files; each shown to red on a mutated copy; the filed cells in the evidence folder are read by TestFiledCells, the fresh boots by TestGuestCells)
# ============================================================================================
def _i(x):
    return int(x, 16)


def parse_block(serial):
    """the box's P3M4D lines as a dict: the block header facts, per function the planned writes (n, space, off, size, old, new, why), the performed writes with their read-backs, the restores, the after-lines and the final line."""
    b = {"begin": None, "lapic": None, "dest": None, "src": None, "addr": None, "status_line": False, "fns": {}, "end_idx": None, "first_w_idx": None, "final": None, "stops": 0}
    for idx, ln in enumerate(serial.split("\n")):
        if ln.startswith("P3M4D-BLOCK: begin"):
            b["begin"] = (idx, re.search(r"armed-by=(word awigos_msi=on|word\+lab-flag|lab-flag)", ln).group(1))
        m = re.match(r"P3M4D-BLOCK: local-apic entered-state=(\S+)", ln)
        if m:
            b["lapic"] = m.group(1)
        m = re.match(r"P3M4D-BLOCK: destination=0x([0-9a-f]+) source=(\S+).* message-address=0x([0-9a-f]+)", ln)
        if m:
            b["dest"], b["src"], b["addr"] = _i(m.group(1)), m.group(2), _i(m.group(3))
        if "the translation unit's status is NOT read before the switch" in ln:
            b["status_line"] = True
        if ln.startswith("P3M4D-BLOCK: end (the first write follows)"):
            b["end_idx"] = idx
        m = re.match(r"P3M4D-BLOCK: fn=(\S+) class=(\S+) has-msi=(\d) has-msix=(\d) command=0x([0-9a-f]+)", ln)
        if m:
            f = b["fns"].setdefault(m.group(1), {"class": m.group(2), "plan": [], "w": [], "r": [], "after": [], "refused": None, "kind": None, "cmd": _i(m.group(5))})
        m = re.match(r"P3M4D-BLOCK: fn=(\S+) REFUSED: (.*); nothing is written to it", ln)
        if m and m.group(1) in b["fns"]:
            bar = re.search(r"\(BAR (\d)\)", m.group(2))
            b["fns"][m.group(1)]["refused"] = (m.group(2), bar.group(1) if bar else None)
        m = re.match(r"P3M4D-BLOCK: fn=(\S+) switch-over by (MSI-X|MSI) ", ln)
        if m:
            b["fns"][m.group(1)]["kind"] = m.group(2)
        m = re.match(r"P3M4D-BLOCK: write fn=(\S+) n=(\d+) (table-entry0\+|cfg off=)0x([0-9a-f]+) size=(\d+) old=0x([0-9a-f]+) new=0x([0-9a-f]+) \((.*)\)$", ln)
        if m:
            b["fns"][m.group(1)]["plan"].append((int(m.group(2)), "tbl" if m.group(3).startswith("table") else "cfg", _i(m.group(4)), int(m.group(5)), _i(m.group(6)), _i(m.group(7)), m.group(8)))
        m = re.match(r"P3M4D-W fn=(\S+) n=(\d+) (table-entry0\+|cfg off=)0x([0-9a-f]+) size=(\d+) val=0x([0-9a-f]+)(?: read-back=0x([0-9a-f]+))?", ln)
        if m:
            if b["first_w_idx"] is None:
                b["first_w_idx"] = idx
            b["fns"][m.group(1)]["w"].append((int(m.group(2)), "tbl" if m.group(3).startswith("table") else "cfg", _i(m.group(4)), int(m.group(5)), _i(m.group(6)), None if m.group(7) is None else _i(m.group(7))))
        m = re.match(r"P3M4D-R fn=(\S+) n=(\d+) (table-entry0\+|cfg off=)0x([0-9a-f]+) size=(\d+) val=0x([0-9a-f]+) \(as found\)", ln)
        if m:
            b["fns"][m.group(1)]["r"].append((int(m.group(2)), "tbl" if m.group(3).startswith("table") else "cfg", _i(m.group(4)), int(m.group(5)), _i(m.group(6))))
        m = re.match(r"P3M4D-AFTER fn=(\S+) n=(\d+) .* now=0x([0-9a-f]+) as-found=0x([0-9a-f]+) (EQUAL|DIFFERENT)", ln)
        if m:
            b["fns"][m.group(1)]["after"].append((int(m.group(2)), _i(m.group(3)), _i(m.group(4)), m.group(5)))
        m = re.match(r"P3M4D-FINAL: switched=(\d+) refused=(\d+) writes=(\d+) restores=(\d+) host-messages=(\d+) spurious=(\d+) eoi-writes=(\d+) served-exits=(\d+) wired=(\d)", ln)
        if m:
            b["final"] = dict(zip(("switched", "refused", "writes", "restores", "messages", "spurious", "eoi", "served", "wired"), map(int, m.groups())))
        if ln.startswith("P3M4D-STOP"):
            b["stops"] += 1
    return b


# the measured write sets (the spike's serials: raw-q2b 148 to 151, raw-q2e 148, raw-q2g 152 to 157), written by hand: (space, offset, size, value or 'addr' for the message address)
MSIX_USB = [("tbl", 0, 4, "addr"), ("tbl", 4, 4, 0), ("tbl", 8, 4, 0x60), ("tbl", 12, 4, 0), ("cfg", 0x92, 2, 0x800f)]
NVME_OPS = [("tbl", 0, 4, "addr"), ("tbl", 4, 4, 0), ("tbl", 8, 4, 0x60), ("tbl", 12, 4, 0), ("cfg", 0x42, 2, 0x8040)]
MSI_USB = [("cfg", 0x74, 4, "addr"), ("cfg", 0x78, 4, 0), ("cfg", 0x7c, 2, 0x60), ("cfg", 0x72, 2, 0x89)]
EXPECT_CELL = {   # cell kind: {bdf: (class, ops)}
    "msi": {"00:04.0": ("xhci", MSI_USB)}, "msix": {"00:04.0": ("xhci", MSIX_USB)}, "nvme": {"00:04.0": ("xhci", MSIX_USB), "00:08.0": ("nvme", NVME_OPS)},
    "gig": {"00:04.0": ("xhci", MSIX_USB), "00:08.0": ("nvme", [("cfg", 0x04, 2, 0x0107)] + NVME_OPS)}, "q35i": {"00:03.0": ("xhci", MSIX_USB)},
}


def _want(ops, addr):
    return [(sp, off, sz, addr if v == "addr" else v) for sp, off, sz, v in ops]


def usb_share_other_boot_problems(messages, nvme, share):
    """THE OLD FORM, kept as a function (C9-P3m4e, mtr board :7757): the host messages of one boot equal the emulator's NVMe count of that boot plus a USB share GIVEN from somewhere else (the filed f-msix cell, or a fresh
    f-msix boot). An exact equality between counts of two boots holds only while the USB message count is the same in both, and it moves by a message or two from boot to boot (84, 85, 86 host messages in cells that all
    complete), so this form can red with no fault anywhere. It stays for the filed cells (a filed share is a fixed number) and as the form the same-boot plants are shown to beat."""
    if nvme + share != messages:
        return ["host messages %d, the emulator's pci_nvme_irq_msix events %d plus the USB controller's %d" % (messages, nvme, share)]
    return []


def usb_share_same_boot_problems(messages, nvme, events):
    """THE SAME-BOOT FORM (C9-P3m4e, mtr board :7757): every quantity is read from ONE boot. The host's messages are the sum of the two functions' raises, so the USB share of this boot is the host total less the
    emulator's own NVMe count of this boot (no constant, no figure from another boot), and three relations must hold within the boot: the NVMe count the emulator reports is at most the host total; the USB controller
    sent at least one message (both functions are switched and the cell completes); and the share is at most the USB controller's own queued-event count of this boot (an interrupt needs an event queued; the emulator
    prints that count as usb_xhci_queue_event, one row per event)."""
    bad = []
    share = messages - nvme
    if nvme > messages:
        bad.append("the emulator reports %d NVMe messages, more than the %d host messages of the same boot" % (nvme, messages))
    elif share < 1:
        bad.append("the USB controller's share of this boot (host messages %d less the emulator's NVMe %d) is %d, not at least one" % (messages, nvme, share))
    elif share > events:
        bad.append("the USB controller's share of this boot (host messages %d less the emulator's NVMe %d = %d) is more than its own %d queued events" % (messages, nvme, share, events))
    return bad


def flagged_problems(serial, kind, mon="", qlog="", dump=None, control_dump=None, control_qlog="", control_mon="", messages_expected=True, usb_messages=None, same_boot=False):
    """A2 (ii)/(iii)/A3 over one flagged cell: the block, the writes in the measured order, the read-backs, the restore, the messages against the emulator's own count, the destination against the emulator's APIC id, the restore
    equalities against the unflagged control of the same shape (config bytes, the table entry's four words, the command register), and the writes list against the emulator's own trace."""
    bad = []
    b = parse_block(serial)
    if b["begin"] is None:
        return ["no block"]
    if b["lapic"] != "ok-xapic":
        bad.append("the entered-state word is %r, not ok-xapic" % (b["lapic"],))
    if not b["status_line"]:
        bad.append("the block does not say the status is not read")
    if b["src"] != "cpuid-leaf-1-ebx-31:24" or b["dest"] is None or b["addr"] != (0xfee00000 | (b["dest"] << 12)):
        bad.append("the destination line is wrong: %r %r %r" % (b["dest"], b["src"], b["addr"]))
    lap = parse_lapic_id(mon) if mon else None
    if lap is not None and b["dest"] is not None and lap != b["dest"]:
        bad.append("the destination %#x is not the emulator's own APIC id %#x" % (b["dest"], lap))
    if b["end_idx"] is None or b["first_w_idx"] is None or not b["end_idx"] < b["first_w_idx"]:
        bad.append("the block does not end before the first write")
    exp = EXPECT_CELL[kind]
    if sorted(b["fns"]) != sorted(exp):
        bad.append("functions %s, expected %s" % (sorted(b["fns"]), sorted(exp)))
    for bdf, (cls, ops) in exp.items():
        f = b["fns"].get(bdf)
        if not f:
            continue
        if f["class"] != cls or f["refused"]:
            bad.append("%s: class %s refused %s" % (bdf, f["class"], f["refused"]))
            continue
        want = _want(ops, b["addr"] or 0)
        plan = [(sp, off, sz, new) for _n, sp, off, sz, _old, new, _w in f["plan"]]
        done = [(sp, off, sz, val) for _n, sp, off, sz, val, _rb in f["w"]]
        if plan != want:
            bad.append("%s: the block's writes %s are not the measured set %s" % (bdf, plan, want))
        if done != plan:
            bad.append("%s: the writes made differ from the block's" % bdf)
        for n, sp, off, sz, val, rb in f["w"]:
            if rb != val:
                bad.append("%s: write %d read back %s, wrote %#x" % (bdf, n, None if rb is None else hex(rb), val))
        rest = [(sp, off, sz, val) for _n, sp, off, sz, val in f["r"]]
        olds = [(sp, off, sz, old) for _n, sp, off, sz, old, _new, _w in f["plan"]]
        if rest != list(reversed(olds)):
            bad.append("%s: the restore is not the old values in reverse order" % bdf)
        if not f["after"] or any(a[3] != "EQUAL" for a in f["after"]):
            bad.append("%s: the box's own read-back after the restore is not EQUAL everywhere" % bdf)
        for n, sp, off, sz, old, new, why in f["plan"]:
            if sp == "cfg" and off == 4 and ((old ^ new) & 0x400):
                bad.append("%s: the interrupt-disable bit is written" % bdf)
    fin = b["final"]
    if not fin or fin["switched"] != len(exp) or fin["refused"] != 0 or fin["writes"] != fin["restores"]:
        bad.append("the final line does not close the books: %r" % (fin,))
    if messages_expected and (not fin or fin["messages"] < 1):
        bad.append("the host received no message")
    if b["stops"]:
        bad.append("the executor refused a write outside the named set")
    # the emulator's own counts
    qc = qlog_counts(qlog) if qlog else None
    if qc is not None and "00:08.0" in exp and fin and messages_expected:
        # the host's vector is one for both functions: the total is the NVMe's (the emulator's own pci_nvme_irq_msix count) plus the USB controller's, which has NO emulator-side per-message counter (usb_xhci_irq_msix_use fires once, at first use);
        # its share is taken from the MSI-X USB controller's own cell (usb_messages), same stage, same order
        if same_boot:
            # C9-P3m4e (mtr :7757): the same-boot form; a share GIVEN from another boot is refused here, not ignored
            if usb_messages is not None:
                bad.append("a USB share of another boot was given with the same-boot form")
            bad += usb_share_same_boot_problems(fin["messages"], qc["nvme_irq_msix"], qc["xhci_events"])
        elif usb_messages is None:
            bad.append("the USB controller's share of the host's messages is not given: the equality with pci_nvme_irq_msix cannot be taken")
        else:
            bad += usb_share_other_boot_problems(fin["messages"], qc["nvme_irq_msix"], usb_messages)
        if qc["nvme_irq_msix"] < 1:
            bad.append("the emulator saw no MSI-X message from the NVMe")
    # the restore equalities: the emulator's configuration space after the run equals the unflagged control's, byte for byte, the table entry's words, the command register
    if dump is not None and control_dump is not None:
        for (dev, fn), by in dump.items():
            cb = control_dump.get((dev, fn))
            if cb is None:
                bad.append("no control dump of %02x:%d" % (dev, fn))
            elif by != cb:
                diff = [hex(i) for i in range(min(len(by), len(cb))) if by[i] != cb[i]]
                bad.append("%02x:%d configuration bytes differ from the control at %s" % (dev, fn, diff[:8]))
        xp, cxp = parse_xp(mon), parse_xp(control_mon)
        if xp != cxp or (kind != "msi" and not xp):         # the plain-MSI shape has no table
            bad.append("the table entry's four words differ from the control's or were not read: %r %r" % (xp, cxp))
    # A3: the emulator's own config-write trace minus the control's equals the block's writes and restores
    if qlog and control_qlog:
        extra = list(qlog_cfg_writes(qlog))
        for w in qlog_cfg_writes(control_qlog):
            if w in extra:
                extra.remove(w)
        named = []
        for bdf, f in b["fns"].items():
            key = bdf
            for _n, sp, off, sz, val, _rb in f["w"]:
                if sp == "cfg":
                    named.append((key, off, val))
            for _n, sp, off, sz, val in f["r"]:
                if sp == "cfg":
                    named.append((key, off, val))
        got = sorted((k, off, val) for _d, k, off, val in extra)
        if got != sorted(named):
            bad.append("the emulator saw configuration writes %s, the block names %s" % (got, sorted(named)))
    return bad


def _good_cell(kind="nvme", messages=5):
    """a model-made flagged cell: the device block's own output (both functions) with the final line's message count, a monitor with the APIC id, equal dumps and table words, and a trace log whose configuration writes are the block's."""
    out = run_fn("0")
    d = int(re.search(r"destination=0x([0-9a-f]+)", out).group(1), 16)
    out = re.sub(r"(P3M4D-FINAL: .*host-messages=)\d+", r"\g<1>%d" % messages, out)
    serial = "# boot m4d-f-nvme: ended=marker elapsed=70.0 s\n" + "\n".join(ln for ln in out.split("\n") if ln.startswith("P3M4D-")) + "\nBOX-END: exits=1 served=1 refused=0\nBODY-HALT\n"
    mon = "=== CMD info lapic\ndumping local APIC state for CPU 0\n\nLAPIC 0:\n  ID      = 0x%08x\n=== CMD xp /4wx 0xfebb3000\n00000000febb3000: 0xa5a50000 0xa5a50001 0xa5a50002 0x00000001\n=== CMD xp /4wx 0xfebb6000\n00000000febb6000: 0xa5a50010 0xa5a50011 0xa5a50012 0x00000001\n" % d
    dump = {(4, 0): bytes(range(256)), (8, 0): bytes(reversed(range(256)))}
    cfgw_ = [("xhci", "00:04.0", 0x92, 0x800f), ("nvme", "00:08.0", 0x42, 0x8040), ("xhci", "00:04.0", 0x92, 0x000f), ("nvme", "00:08.0", 0x42, 0x0040)]
    ql = "".join("1@1.0:pci_cfg_write %s %s @0x%x <- 0x%x\n" % (dv, k.replace(":", ":"), off, val) for dv, k, off, val in cfgw_) + "".join("1@1.%d:pci_nvme_irq_msix raising MSI-X IRQ vector 0\n" % i for i in range(messages - 1))      # one of the messages is the USB controller's
    pre = "1@0.1:pci_cfg_write nvme 00:08.0 @0x4 <- 0x107\n1@0.2:pci_cfg_write xhci 00:04.0 @0x4 <- 0x107\n"          # SeaBIOS's own writes, in both boots
    return serial, mon, pre + ql, dump, pre


class TestTheCellCheckers(unittest.TestCase):
    """the checkers on a model-made flagged cell: green on the good one, red on each mutated copy (a check that cannot fail is not written)."""
    @classmethod
    def setUpClass(cls):
        if shutil.which("gcc") is None:
            raise unittest.SkipTest("SKIP NO-COMPILER")
        cls.serial, cls.mon, cls.ql, cls.dump, cls.pre = _good_cell()

    def check(self, serial=None, mon=None, ql=None, dump=None, cdump=None, kind="nvme"):
        return flagged_problems(serial if serial is not None else self.serial, kind, mon if mon is not None else self.mon, ql if ql is not None else self.ql,
                                dump if dump is not None else self.dump, cdump if cdump is not None else self.dump, self.pre, self.mon, usb_messages=1)

    def test_the_good_cell_reads_green(self):
        self.assertEqual(self.check(), [])

    def test_each_mutation_reds_its_own_clause(self):
        s = self.serial
        muts = {
            "the entered state is x2apic": (s.replace("entered-state=ok-xapic", "entered-state=ok-x2apic"), "entered-state"),
            "the status line missing": (s.replace("the translation unit's status is NOT read before the switch", "x"), "status"),
            "the destination source changed": (s.replace("source=cpuid-leaf-1-ebx-31:24", "source=msr-0x802"), "destination line"),
            "the control write omitted from the block": (re.sub(r"P3M4D-BLOCK: write fn=00:08.0 n=5 .*\n", "", s), "measured set"),
            "a read-back differs": (re.sub(r"(P3M4D-W fn=00:08.0 n=5 .*read-back=)0x0000000000008040", r"\g<1>0x0000000000000040", s), "read back"),
            "an after line DIFFERENT": (s.replace("EQUAL", "DIFFERENT", 1), "EQUAL everywhere"),
            "the final line short of a switch": (s.replace("switched=2", "switched=1"), "close the books"),
            "no message": (re.sub(r"host-messages=\d+", "host-messages=0", s), "no message"),
            "the executor refused a write": (s + "P3M4D-STOP: a write outside the named set REFUSED (nothing was written)\n", "outside the named set"),
        }
        for name, (bad, needle) in muts.items():
            self.assertNotEqual(bad, s, name)
            probs = self.check(serial=bad)
            self.assertTrue(any(needle in p for p in probs), "%s: %r" % (name, probs))

    def test_the_message_count_must_equal_the_emulators_own_plus_the_usb_controllers_share(self):
        probs = self.check(serial=re.sub(r"host-messages=\d+", "host-messages=3", self.serial))     # 4 emulator events + 1 usb = 5 expected
        self.assertTrue(any("pci_nvme_irq_msix" in p for p in probs), probs)
        probs = flagged_problems(self.serial, "nvme", self.mon, self.ql, self.dump, self.dump, self.pre, self.mon)
        self.assertTrue(any("share of the host's messages is not given" in p for p in probs), probs)
        self.assertEqual(flagged_problems(self.serial, "nvme", self.mon, self.ql, self.dump, self.dump, self.pre, self.mon, usb_messages=1), [])

    def test_the_apic_id_must_equal_the_emulators(self):
        probs = self.check(mon=self.mon.replace("ID      = 0x", "ID      = 0x1"))
        self.assertTrue(any("APIC id" in p for p in probs), probs)

    def test_the_restore_equality_reds_on_a_changed_configuration_byte_or_table_word(self):
        d2 = dict(self.dump)
        d2[(8, 0)] = bytes(b ^ 1 if i == 0x42 else b for i, b in enumerate(self.dump[(8, 0)]))
        self.assertTrue(any("configuration bytes differ" in p for p in self.check(dump=d2)))
        self.assertTrue(any("table entry" in p for p in self.check(mon=self.mon.replace("0xa5a50012", "0xa5a50013"))))

    def test_the_writes_list_reds_on_a_register_the_block_does_not_name(self):
        probs = self.check(ql=self.ql + "1@2.0:pci_cfg_write nvme 00:08.0 @0x10 <- 0xfeb00000\n")
        self.assertTrue(any("the block names" in p for p in probs), probs)
        probs = self.check(ql=self.ql.replace("1@1.0:pci_cfg_write xhci 00:04.0 @0x92 <- 0x800f\n", "", 1))
        self.assertTrue(any("the block names" in p for p in probs), probs)

    def test_the_interrupt_disable_bit_written_reds(self):
        s = self.serial + ""
        bad = s.replace("P3M4D-BLOCK: write fn=00:08.0 n=5", "P3M4D-BLOCK: write fn=00:08.0 n=6 cfg off=0x0000000000000004 size=2 old=0x0000000000000107 new=0x0000000000000507 (command)\nP3M4D-BLOCK: write fn=00:08.0 n=5", 1)
        self.assertTrue(any("interrupt-disable" in p for p in self.check(serial=bad)))


def _kind_of(ln):
    return m4b._kind(ln)


IMAGE_SIZES = os.path.join(EVC, "image-sizes.txt")


def image_sizes():
    """{sha256: bytes} of the body images the unflagged cells booted, from image-sizes.txt (re-derived by a host rebuild whose sha256 equals the cells' `# body` line: see that file's header)."""
    out = {}
    if os.path.exists(IMAGE_SIZES):
        for ln in _read(IMAGE_SIZES).split("\n"):
            m = re.match(r"^([0-9a-f]{64}) (\d+) (\d+) ", ln)
            if m:
                out[m.group(1)] = int(m.group(2))
    return out


def pages_of(nbytes):
    """the loader places the next object at the next page boundary after the image: whole pages, rounded up."""
    return (nbytes + 0xFFF) >> 12


derived_shift_pages = m4b.derived_shift_pages      # MOVED to C9-P3m4b's module (fence addendum :7700): one body for the family, byte for byte; this name is the alias


def _kind_of(ln):
    return m4b._kind(ln)


size_shift = m4b.size_shift      # MOVED to C9-P3m4b's module (fence addendum :7700): one body for the family, byte for byte; this name is the alias


def unflagged_problems(after, base, after2=None, qlog="", base_qlog="", stage=True, sizes=False, claimed_pages=None):
    """A2 (i) and A3: the unflagged, word-absent cell is the pre-edit boot: the box's lines are the base's with only the clock and the counters different; no line of this unit; no ledger row more; no frame more; the emulator's own
    configuration-write trace equal to the pre-edit boot's (the writes list is EMPTY: the same SeaBIOS writes and none of the body's); the stage passes."""
    bad = []
    if any("P3M4D" in ln for ln in m4b.body_lines(after)):
        bad.append("a P3M4D line in the unflagged (product) boot")
    differ = m4b.kinds_that_differ(after, base)
    sizekinds = ("BOX-FRAMES", "BOX-POOL")
    pages = None
    if sizes:      # board :7632: byte-equal except the clock, the counters, and the size-induced shift DERIVED from the two images' byte sizes
        pages, dbad = derived_shift_pages(after, base)
        bad += dbad
        if pages is not None:
            if claimed_pages is not None and claimed_pages != pages:
                bad.append("a claimed shift of %d pages disagrees with the images' sizes (%d pages)" % (claimed_pages, pages))
            bad += size_shift(after, base, pages)
    outside = [k for k in differ if k not in m4b.VOLATILE_KINDS and not (pages is not None and k in sizekinds)]
    if outside:
        bad.append("box line kinds that differ from the base and are not clock or counters: %s" % outside)
    if pages is None and m4b.box_shape(after) != m4b.box_shape(base):
        bad.append("the box's lines differ from the base's in shape beyond the clock and the counters")
    if pages is not None:
        strip = lambda t: [ln for ln in m4b.box_shape(t) if _kind_of(ln) not in sizekinds]
        if strip(after) != strip(base):
            bad.append("the box's lines differ from the base's in shape beyond the clock, the counters and the size shift")
    if after2 is not None:
        noise = m4b.kinds_that_differ(after, after2)
        if [k for k in noise if k not in m4b.VOLATILE_KINDS]:
            bad.append("run-to-run noise outside the declared clock and counter kinds: %s" % noise)
    if len(re.findall(r"^BOX-ROW:", after, flags=re.M)) != len(re.findall(r"^BOX-ROW:", base, flags=re.M)):
        bad.append("the ledger holds a different number of rows from the pre-edit boot's")
    pool = re.search(r"^BOX-POOL: free frames before=0x([0-9a-f]+) after=0x([0-9a-f]+)$", after, flags=re.M)
    if not pool or pool.group(1) != pool.group(2):
        bad.append("BOX-POOL not whole")
    if m4b.ended_of(after)[0] != "marker":
        bad.append("the unflagged boot ended by %r, expected the box's own stop" % (m4b.ended_of(after)[0],))
    if qlog or base_qlog:
        if qlog_cfg_writes(qlog) != qlog_cfg_writes(base_qlog) or not qlog_cfg_writes(qlog):
            bad.append("the emulator's configuration-write trace differs from the pre-edit boot's (or is empty): the writes list is not the pre-edit one")
    for cid, ok, why in (p3m1.both_conditions(after) if stage else ()):
        if not ok:
            bad.append("%s NOT MET: %s" % (cid, why))
    if not stage:       # the controller alone: the stick's sector is read and the init ends
        if not re.search(r"H3-SECTOR /dev/sda read=512 first32=474f564f532d503348332d535449434b2d534543544f5230", after) or "H3-END" not in after:
            bad.append("the controller-alone stage did not read the stick's sector and end")
    return bad


def _wset(b, bdf):
    f = b["fns"].get(bdf)
    return [(sp, off, sz, val) for _n, sp, off, sz, val, _rb in f["w"]] if f else []


def plant_problems(serial, plant, mon="", qlog="", dump=None, control_dump=None, control_qlog="", usb_messages=None):
    """the plants: each omitted write gives its measured silence (the spike's q2d, q2i, q2h) and the skipped restore leaves the bytes different. Returns what is NOT as the control says."""
    bad = []
    b = parse_block(serial)
    fin = b["final"]
    if plant in ("noenable", "nounmask"):
        if fin is None or fin["messages"] != 0:
            bad.append("the host received messages with the %s write omitted: %r" % (plant, fin))
    if plant == "nobusmaster":     # the gigabyte shape: the NVMe is silent; the only host messages are the USB controller's own (its share, from its own cell)
        qc0 = qlog_counts(qlog) if qlog else {}
        if usb_messages is None:
            bad.append("the USB controller's share is not given")
        elif fin is None or fin["messages"] != usb_messages:
            bad.append("the host received %s messages, expected only the USB controller's %d, with the bus-master write omitted" % (None if fin is None else fin["messages"], usb_messages))
        if not qc0 or qc0.get("nvme_irq_msix", 0) != 0:
            bad.append("the emulator saw MSI-X messages from the NVMe with its bus-master clear")
    if plant == "noenable":
        for bdf, f in b["fns"].items():
            if any(sp == "cfg" and off in (0x72, 0x92, 0x42) for sp, off, sz, val in _wset(b, bdf)):
                bad.append("%s: the control word was written in the no-enable plant" % bdf)
    if plant == "nounmask":
        for bdf in b["fns"]:
            if any(sp == "tbl" and off == 12 for sp, off, sz, val in _wset(b, bdf)):
                bad.append("%s: the vector control was written in the no-unmask plant" % bdf)
        qc = qlog_counts(qlog) if qlog else {}
        if not qc or qc.get("nvme_irq_msix", 0) < 1:
            bad.append("the device raised no MSI-X event in the no-unmask plant: the silence is not the masked entry's")
    if plant == "nobusmaster":
        for bdf in b["fns"]:
            if any(sp == "cfg" and off == 4 for sp, off, sz, val in _wset(b, bdf)):
                bad.append("%s: the command register was written in the no-bus-master plant" % bdf)
    if plant == "norestore":
        if "NOT RESTORED (the plant)" not in serial:
            bad.append("the plant did not run")
        if not any(a[3] == "DIFFERENT" for f in b["fns"].values() for a in f["after"]):
            bad.append("the box's own read-back shows no DIFFERENT after a skipped restore")
        if dump is not None and control_dump is not None and all(dump.get(k) == control_dump.get(k) for k in dump):
            bad.append("the monitor's configuration bytes equal the control's after a skipped restore: the equality check cannot fail")
    return bad


def refusal_problems(serial, kind, bdf_refused, bar=None, reason_word=None, qlog="", control_qlog=""):
    """A2 (iv): the refused function prints its reason (and its BAR), is written nothing (the box's block names no write for it; the emulator saw no configuration write to it), and the other function still switches."""
    bad = []
    b = parse_block(serial)
    f = b["fns"].get(bdf_refused)
    if not f or not f["refused"]:
        return ["%s is not refused" % bdf_refused]
    if reason_word and reason_word not in f["refused"][0]:
        bad.append("the reason is %r" % (f["refused"][0],))
    if bar is not None and f["refused"][1] != str(bar):
        bad.append("the BAR named is %r, expected %s" % (f["refused"][1], bar))
    if f["plan"] or f["w"] or f["r"]:
        bad.append("writes are listed for the refused function")
    key = bdf_refused
    if qlog and control_qlog:
        extra = list(qlog_cfg_writes(qlog))
        for w in qlog_cfg_writes(control_qlog):
            if w in extra:
                extra.remove(w)
        if any(k == key for _d, k, off, val in extra):
            bad.append("the emulator saw a configuration write to the refused function")
    fin = b["final"]
    others = [x for x in b["fns"] if x != bdf_refused]
    if kind != "nocap" and (not others or not all(b["fns"][x]["w"] for x in others)):
        bad.append("the other function was not switched")
    if not fin or fin["refused"] != 1:
        bad.append("the final line does not count one refusal: %r" % (fin,))
    return bad


def word_problems(serial, qlog=""):
    """the word-carrying PRODUCT build (no scenario flag): armed by the word alone, the block printed with the entered-state word, the destination and its source, the first write after the block's end, every write read back; the guest then runs to the
    driver's ceiling (a product build has no stop rule and the box's end block is not printed): the emulator's own events show the device sent."""
    bad = []
    b = parse_block(serial)
    if b["begin"] is None or b["begin"][1] != "word awigos_msi=on":
        bad.append("not armed by the word alone: %r" % (b["begin"],))
    if b["lapic"] != "ok-xapic":
        bad.append("the entered-state word is %r" % (b["lapic"],))
    if b["end_idx"] is None or b["first_w_idx"] is None or not b["end_idx"] < b["first_w_idx"]:
        bad.append("the block does not end before the first write")
    for bdf, f in b["fns"].items():
        if not f["w"] or any(rb != val for _n, _sp, _off, _sz, val, rb in f["w"]):
            bad.append("%s: writes missing or a read-back differs" % bdf)
    if not qlog or qlog_counts(qlog)["nvme_irq_msix"] < 1:
        bad.append("the emulator saw no MSI-X message from the NVMe (or no trace log)")
    return bad


def _model_serial(shape, flags=("-DSCENARIO_P3M4D_SWITCH",), word=False, messages=0):
    out = run_fn(shape, word=word, flags=flags)
    out = re.sub(r"(P3M4D-FINAL: .*host-messages=)\d+", r"\g<1>%d" % messages, out)
    return "# boot m4d-model: ended=marker elapsed=1.0 s\n" + "\n".join(ln for ln in out.split("\n") if ln.startswith("P3M4D-")) + "\nBODY-HALT\n"


class TestThePlantAndRefusalCheckers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("gcc") is None:
            raise unittest.SkipTest("SKIP NO-COMPILER")

    def test_the_enable_omitted_plant_is_silent_and_a_message_in_it_reds(self):
        s = _model_serial("1", ("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_ENABLE"))
        self.assertEqual(plant_problems(s, "noenable"), [])
        self.assertTrue(plant_problems(_model_serial("1", ("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_ENABLE"), messages=2), "noenable"))
        # the control: the unplanted build DOES write the control word, so the same checker reds it
        self.assertTrue(plant_problems(_model_serial("1"), "noenable"))

    def test_the_unmask_omitted_plant_is_silent_with_device_events_and_reds_without_them(self):
        s = _model_serial("0", ("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_UNMASK"))
        ev = "1@1.0:pci_nvme_irq_msix raising MSI-X IRQ vector 0\n"
        self.assertEqual(plant_problems(s, "nounmask", qlog=ev), [])
        self.assertTrue(plant_problems(s, "nounmask", qlog=""))
        self.assertTrue(plant_problems(_model_serial("0"), "nounmask", qlog=ev))

    def test_the_bus_master_omitted_plant_writes_no_command_register(self):
        s = _model_serial("2", ("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_BUSMASTER"))
        self.assertEqual(plant_problems(s, "nobusmaster", qlog="1@1.0:pci_nvme_irq_pin x\n", usb_messages=0), [])
        self.assertTrue(plant_problems(_model_serial("2"), "nobusmaster", qlog="x\n", usb_messages=0))        # the unplanted build writes the command register
        self.assertTrue(plant_problems(_model_serial("2", ("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_BUSMASTER"), messages=1), "nobusmaster", qlog="x\n", usb_messages=0))      # a message nobody explains
        self.assertTrue(plant_problems(s, "nobusmaster", qlog="1@1.0:pci_nvme_irq_msix raising\n", usb_messages=0))       # the NVMe spoke with its bus-master clear

    def test_the_skipped_restore_plant_shows_different_and_the_equality_check_can_fail(self):
        s = _model_serial("0", ("-DSCENARIO_P3M4D_SWITCH", "-DPLANT_P3M4D_NO_RESTORE"))
        same = {(4, 0): bytes(256), (8, 0): bytes(256)}
        diff = {(4, 0): bytes(256), (8, 0): bytes(b ^ (i == 0x42) for i, b in enumerate(bytes(256)))}
        self.assertEqual(plant_problems(s, "norestore", dump=diff, control_dump=same), [])
        self.assertTrue(plant_problems(s, "norestore", dump=same, control_dump=same), "equal dumps after a skipped restore must red")
        self.assertTrue(plant_problems(_model_serial("0"), "norestore", dump=diff, control_dump=same))

    def test_a_table_in_bar_4_is_refused_naming_the_bar_and_nothing_is_written_to_it(self):
        s = _model_serial("3")
        self.assertEqual(refusal_problems(s, "bir4", "00:08.0", bar=4, reason_word="BAR the box does not map"), [])
        self.assertTrue(refusal_problems(s, "bir4", "00:08.0", bar=2))
        self.assertTrue(refusal_problems(s, "bir4", "00:04.0"), "the switched function is not a refused one")
        pre = "1@0.1:pci_cfg_write xhci 00:04.0 @0x4 <- 0x107\n"
        ql = pre + "1@1.0:pci_cfg_write nvme 00:08.0 @0x42 <- 0x8040\n"
        self.assertTrue(refusal_problems(s, "bir4", "00:08.0", bar=4, qlog=ql, control_qlog=pre))
        self.assertEqual(refusal_problems(s, "bir4", "00:08.0", bar=4, qlog=pre, control_qlog=pre), [])
        self.assertEqual(refusal_problems(s, "bir4", "00:08.0", bar=4, qlog="", control_qlog=""), [])

    def test_the_word_cell_reads_green_and_each_clause_reds(self):
        s = _model_serial("0", flags=(), word=True)
        ql = "1@1.0:pci_nvme_irq_msix raising MSI-X IRQ vector 0\n"
        self.assertEqual(word_problems(s, ql), [])
        self.assertTrue(word_problems(s.replace("armed-by=word awigos_msi=on", "armed-by=lab-flag"), ql))
        self.assertTrue(word_problems(s, ""))
        self.assertTrue(word_problems(s.replace("entered-state=ok-xapic", "entered-state=ok-x2apic"), ql))
        self.assertTrue(word_problems(re.sub(r"(P3M4D-W fn=00:08.0 n=5 .*read-back=)0x0*8040", r"\g<1>0x0000000000000040", s), ql))

    def test_the_unflagged_checker_reads_two_filed_edited_cells_green_and_each_clause_reds(self):
        folder = _one("C9-P3m4c-*/cells")
        a = _read(os.path.join(folder, "S-m4c-both.txt"))
        b = _read(os.path.join(folder, "S-m4c-both2.txt"))
        self.assertEqual(unflagged_problems(a, b, b), [])
        self.assertTrue(unflagged_problems(a + "P3M4D-BLOCK: begin\n", b, b))
        self.assertTrue(unflagged_problems(a.replace("BOX-END: exits=", "BOX-END: extra=1 exits=", 1), b, b))
        rows = re.findall(r"^BOX-ROW:.*$", a, flags=re.M)
        self.assertTrue(unflagged_problems(a.replace(rows[-1], rows[-1] + "\n" + rows[-1], 1), b, b))
        # the writes list: equal traces are green, a body write in the trace is red
        ql = "1@0.1:pci_cfg_write nvme 00:08.0 @0x4 <- 0x107\n"
        self.assertEqual(unflagged_problems(a, b, b, qlog=ql, base_qlog=ql), [])
        self.assertTrue(unflagged_problems(a, b, b, qlog=ql + "1@1.0:pci_cfg_write nvme 00:08.0 @0x42 <- 0x8040\n", base_qlog=ql))
        self.assertTrue(unflagged_problems(a, b, b, qlog="", base_qlog="x"), "an empty trace is no evidence")


# ============================================================================================
# HOST: THE FILED CELLS (the files the cell run keeps in the evidence folder: S- serial, M- monitor, Q- trace log)
# ============================================================================================
def _filed(name, folder=None):
    base = folder or CELLS
    sp = os.path.join(base, "S-%s.txt" % name)
    if not os.path.exists(sp):
        return None
    out = [_read(sp)]
    for pre in ("M", "Q"):
        fp = os.path.join(base, "%s-%s.txt" % (pre, name))
        out.append(_read(fp) if os.path.exists(fp) else "")
    return out


def _need_filed(tc, *names, folder=None):
    got = []
    for n in names:
        f = _filed(n, folder)
        if f is None:
            tc.skipTest("SKIP NO-CELLS: %s is not filed in %s" % (n, folder or CELLS))
        got.append(f)
    return got


def usb_share(folder=None):
    """the USB controller's share of the host's messages in a cell that switches both functions: taken from the MSI-X USB controller's own cell (f-msix: same stage, same order), as flagged_of does; None when that cell is not filed."""
    u = _filed("f-msix", folder)
    if not u:
        return None
    fin = parse_block(u[0])["final"]
    return fin["messages"] if fin else None


def flagged_of(kind, cell, control, tc=None, folder=None, ctl_folder=None):
    (s, m, q), (cs, cm, cq) = [_filed(cell, folder), _filed(control, ctl_folder or folder)]
    usb = usb_share(folder) if kind in ("nvme", "gig") else None      # the USB controller's share of the host's messages: its own cell's (same stage, same order)
    return flagged_problems(s, kind, m, q, parse_dump(m), parse_dump(cm), cq, cm, usb_messages=usb)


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

    def test_the_unflagged_cells_are_the_pre_edit_boots_beside_the_clock_and_the_counters_with_an_empty_writes_list(self):
        for shape, cells in (("both", ("u-both", "u-both2", "b-both")), ("nodisk", ("u-nodisk", "u-nodisk2", "b-nodisk"))):
            a, a2 = _need_filed(self, cells[0], cells[1])
            (b,) = _need_filed(self, cells[2], folder=BASE_CELLS)
            # board :7632 (archi): 'byte-equal except the clock, the counters, and the size-induced shift derived from the two images': the shift is computed from the images' byte sizes (image-sizes.txt), never declared;
            # without the derived allowance the same cells red on BOX-FRAMES and BOX-POOL.
            self.assertEqual(unflagged_problems(a[0], b[0], a2[0], a[2], b[2], stage=(shape == "both"), sizes=True), [], shape)
            self.assertTrue(unflagged_problems(a[0], b[0], a2[0], a[2], b[2], stage=(shape == "both")), "without the derived allowance the unflagged cell reds on the size shift")

    def test_the_size_shift_is_derived_from_the_images_byte_sizes_and_the_clause_can_fail(self):
        """board :7632 (archi): the unflagged comparison for every C9-P3m4 unit reads 'byte-equal except the clock, the counters, and the size-induced shift derived from the two images'. (1) the shift is computed from the images' byte
        sizes (image-sizes.txt: 184388 and 172100 bytes, 46 and 43 pages) and the cell must move by exactly that; (2) the exceptions are the module's load address, the free-frame count, every frame address except the guest RAM run and the
        pool's two counts; (3) the plants: a two-page claim, a moved frame, an unmoved pool, and a claim that disagrees with the sizes."""
        a, a2 = _need_filed(self, "u-both", "u-both2")
        (b,) = _need_filed(self, "b-both", folder=BASE_CELLS)
        table = image_sizes()
        ends = m4b.image_ends()
        self.assertEqual(sorted(table.values()), [172100, 184388, 184388])      # the pre-edit twin; the final image and the old edited image (same byte count, different sha): the file sizes, kept as the record; the shift reads the ENDS (board :10988 (a))
        pages, dbad = derived_shift_pages(a[0], b[0])
        self.assertEqual((pages, dbad), (3, []))
        self.assertEqual(pages_of(184388) - pages_of(172100), 3)
        self.assertEqual(size_shift(a[0], b[0], 3), [])
        self.assertEqual(unflagged_problems(a[0], b[0], a2[0], sizes=True), [])
        self.assertTrue(unflagged_problems(a[0], b[0], a2[0]), "without the derived allowance the unflagged cell reds on the shift")
        # the plant that was asked for: a CLAIMED shift that disagrees with the images' sizes reds (a two-page claim, and a four-page claim)
        for claim in (2, 4):
            self.assertTrue(any("disagrees with the images' sizes" in p for p in unflagged_problems(a[0], b[0], a2[0], sizes=True, claimed_pages=claim)), claim)
        self.assertEqual(unflagged_problems(a[0], b[0], a2[0], sizes=True, claimed_pages=3), [])
        # ends that disagree with the cell (the derived shift is 2 pages, the cell moved 3) red the cell
        sha = re.search(r"^# body ([0-9a-f]{64})", a[0], flags=re.M).group(1)
        small = dict(ends)
        small[sha] = ends[sha] - 0x1000
        self.assertEqual(derived_shift_pages(a[0], b[0], small)[0], 2)
        both = a[0].replace("\n", "\n# body-end 0x%x\n" % ends[sha], 1)          # a measured end that equals the filed row of the same image: no problem
        self.assertEqual(derived_shift_pages(both, b[0]), (3, []))
        self.assertTrue(any("in image-ends.txt" in p for p in derived_shift_pages(both, b[0], small)[1]))      # a measured end that disagrees with a wrong filed row: red
        self.assertTrue(size_shift(a[0], b[0], 2), "the cell moved 3 pages, not the derived 2")
        # one frame address moved by something other than the derived amount reds the clause
        mut = re.sub(r"(gdata=0x)([0-9a-f]{16})", lambda m: m.group(1) + "%016x" % (_i(m.group(2)) + 0x1000), a[0], count=1)
        self.assertTrue(size_shift(mut, b[0], 3))
        # the guest RAM run is NOT in the list: a moved RAM run reds
        mut_ram = a[0].replace("ram=0x0000000001200000/alloc", "ram=0x0000000001203000/alloc", 1)
        self.assertNotEqual(mut_ram, a[0])
        self.assertTrue(size_shift(mut_ram, b[0], 3))
        # a pool count that does not move with the module reds it
        mut2 = a[0].replace("BOX-POOL: free frames before=0x0000ee69 after=0x0000ee69", "BOX-POOL: free frames before=0x0000ee6c after=0x0000ee6c")
        self.assertNotEqual(mut2, a[0])
        self.assertTrue(size_shift(mut2, b[0], 3))
        # the free-frame count and the load address are on the list and each is checked
        self.assertTrue(size_shift(a[0].replace("PMM: init, free frames=0x0000ee6e", "PMM: init, free frames=0x0000ee6d"), b[0], 3))
        self.assertTrue(size_shift(a[0].replace("phys=0x00000000002d3000", "phys=0x00000000002d4000"), b[0], 3))
        # any OTHER differing box line stays red: one changed word of a BOX-SET line
        other = a[0].replace("BOX-SET: begin", "BOX-SET: begun", 1)
        self.assertNotEqual(other, a[0])
        self.assertTrue(unflagged_problems(other, b[0], a2[0], sizes=True))
        # the sizes file binds to the cells it was derived for: each filed unflagged cell's `# body` sha has a size
        for n in ("u-both", "u-both2", "u-nodisk", "u-nodisk2", "c-msi", "c-q35i", "c-nocap"):
            f = _filed(n)
            if f:
                self.assertIn(re.search(r"^# body ([0-9a-f]{64})", f[0], flags=re.M).group(1), table, n)
                self.assertIn(re.search(r"^# body ([0-9a-f]{64})", f[0], flags=re.M).group(1), ends, n)      # and has an in-memory end in image-ends.txt

    def test_a_fresh_boots_serial_derives_its_shift_from_its_own_measured_image_and_a_wrong_size_reds(self):
        """the live pair of the unflagged cell: a fresh boot's image may not be in image-ends.txt (another toolchain), so run_cell writes `# body-end 0x<hex>` (the end read from the loader header of the image the boot used); the shift is derived from it."""
        a, a2 = _need_filed(self, "u-both", "u-both2")
        (b,) = _need_filed(self, "b-both", folder=BASE_CELLS)
        sha = re.search(r"^# body ([0-9a-f]{64})", a[0], flags=re.M).group(1)
        ends = m4b.image_ends()
        bsha = re.search(r"^# body ([0-9a-f]{64})", b[0], flags=re.M).group(1)
        fresh_s = a[0].replace(sha, "f" * 64, 1).replace("\n", "\n# body-bytes 184388\n# body-end 0x%x\n" % ends[sha], 1)
        self.assertEqual(derived_shift_pages(fresh_s, b[0]), (3, []))
        self.assertEqual(unflagged_problems(fresh_s, b[0], None, "", "", sizes=True), [])
        bad = fresh_s.replace("# body-end 0x%x" % ends[sha], "# body-end 0x%x" % ends[bsha])      # a measured end that gives a zero shift while the cell moved 3 pages
        self.assertTrue(unflagged_problems(bad, b[0], None, "", "", sizes=True))
        both = a[0].replace("\n", "\n# body-end 0x%x\n" % (ends[sha] + 0x1000), 1)             # a measured end that disagrees with the filed row of the same sha
        self.assertTrue(any("in image-ends.txt" in p for p in derived_shift_pages(both, b[0])[1]))
        self.assertEqual(derived_shift_pages(fresh_s.replace("# body-end 0x%x\n" % ends[sha], ""), b[0])[0], None)

    def test_each_live_call_passes_what_its_filed_cell_form_passes(self):
        """the pairs of TestGuestCells (live) and TestFiledCells (filed), read: unflagged -> sizes=True; nvme -> usb_messages from f-msix; msi -> no share needed (flagged_of passes none for kind msi);
        bir4 -> refusal_problems with the u-both control's trace; noenable -> plant_problems with the c-msi control. The source of each live test carries the filed form's distinguishing argument."""
        src = _read(os.path.abspath(__file__))
        live = src[src.rindex("\nclass TestGuestCells"):]
        self.assertIn("sizes=True", live[live.index("def test_a2_i_the_unflagged_cell_is_the_pre_edit_boot"):live.index("def test_a2_ii_the_nvme_cell")])
        # C9-P3m4d1 (RE-CUT 6, A4 (b) hunk 2): the live nvme test reads the f-nvme boot alone (same_boot=True), so the pin names THAT call, in the test's own slice; the two strings of the old form were kept alive by a comment, and the
        # comment no longer carries them. `usb_messages=usb` is also a REAL argument of other calls, so the pin stays scoped to this slice.
        real = 'flagged_problems(s, "nvme", m, q, parse_dump(m), parse_dump(cm), cq, cm, same_boot=True)'
        pin = lambda t: real in t and "usb_messages=usb" not in t and "usb_share()" not in t
        nv = live[live.index("def test_a2_ii_the_nvme_cell"):live.index("def test_a2_ii_the_plain_msi_cell")]
        self.assertTrue(pin(nv))
        self.assertFalse(pin(nv.replace(", same_boot=True", "")), "the live test with the re-pointed argument removed reds the pin")
        self.assertFalse(pin(nv + "        # usb_messages=usb\n"), "a decoy of the old form kept alive in a comment reds the pin")
        self.assertIn('flagged_problems(s, "msi", m, q, parse_dump(m), parse_dump(cm), cq, cm)', live)
        self.assertIn('self._control("c-msi")', live[live.index("def test_a2_ii_the_plain_msi_cell"):live.index("def test_a2_iv_the_bir_4_cell_refuses")])
        self.assertIn('refusal_problems(s, "bir4", "00:04.0", bar=4, reason_word="BAR the box does not map", qlog=q, control_qlog=cq)', live)
        self.assertIn('self._control("u-both")', live[live.index("def test_a2_iv_the_bir_4_cell_refuses"):live.index("def test_a2_the_enable_omitted_plant_is_silent")])
        self.assertIn('plant_problems(s, "noenable", m, q, parse_dump(m), parse_dump(cm), cq)', live)
        self.assertIn('self._control("c-msi")', live[live.index("def test_a2_the_enable_omitted_plant_is_silent"):])

    def test_the_plain_msi_usb_cell(self):
        _need_filed(self, "f-msi", "c-msi")
        self.assertEqual(flagged_of("msi", "f-msi", "c-msi"), [])

    def test_the_msix_usb_cell(self):
        _need_filed(self, "f-msix", "u-nodisk")
        self.assertEqual(flagged_of("msix", "f-msix", "u-nodisk"), [])

    def test_the_nvme_default_cell_message_count_equals_the_emulators(self):
        _need_filed(self, "f-nvme", "u-both")
        self.assertEqual(flagged_of("nvme", "f-nvme", "u-both"), [])

    def test_the_nvme_gigabyte_cell_writes_bus_master_and_receives(self):
        _need_filed(self, "f-gig", "c-gig")
        self.assertEqual(flagged_of("gig", "f-gig", "c-gig"), [])

    def test_the_translation_unit_cell_proceeds_without_a_status_read(self):
        _need_filed(self, "f-q35i", "c-q35i")
        self.assertEqual(flagged_of("q35i", "f-q35i", "c-q35i"), [])
        self.assertIn("fw-dmar-gsts", _filed("f-q35i")[0], "the scan after the guest read the unit's status")

    def test_the_word_carrying_product_build(self):
        s, m, q = _need_filed(self, "f-word")[0]
        self.assertEqual(word_problems(s, q), [])

    def test_the_refusal_cells(self):
        s, m, q = _need_filed(self, "r-bir4")[0]
        cq = _filed("u-both")[2] if _filed("u-both") else ""
        self.assertEqual(refusal_problems(s, "bir4", "00:04.0", bar=4, reason_word="BAR the box does not map", qlog=q, control_qlog=cq), [])
        s2, m2, q2 = _need_filed(self, "r-nocap")[0]
        cq2 = _filed("c-nocap")[2] if _filed("c-nocap") else ""
        self.assertEqual(refusal_problems(s2, "nocap", "00:04.0", reason_word="neither", qlog=q2, control_qlog=cq2), [])

    def test_the_plant_cells_give_the_measured_silences_and_the_skipped_restore_reds_the_equality(self):
        for cell, plant, ctl in (("p-noenable", "noenable", "c-msi"), ("p-nounmask", "nounmask", "u-both"), ("p-nobusmaster", "nobusmaster", "c-gig"), ("p-norestore", "norestore", "u-nodisk")):
            (s, m, q), (cs, cm, cq) = _need_filed(self, cell)[0], _need_filed(self, ctl)[0]
            u = _filed("f-msix")
            usb = parse_block(u[0])["final"]["messages"] if u else None
            self.assertEqual(plant_problems(s, plant, m, q, parse_dump(m), parse_dump(cm), cq, usb_messages=usb), [], cell)


# ============================================================================================
# GUEST: the same checkers on fresh boots (the caller holds BOTH host locks, sweep first; the floor is re-read inside the lock before each boot)
# ============================================================================================
_CACHE = {}


def fresh(name):
    if name not in _CACHE:
        d = tempfile.mkdtemp(prefix="p3m4d-fresh-")
        b = run_cell(name, d)
        # the fresh serial carries the booted image's own sha, measured byte size and in-memory end (read from its own loader header), as the kept S- file's header does (derived_shift_pages reads the end)
        _CACHE[name] = (m4b.with_header(name, b) + "", b["mon"], b["qlog"])
        _CACHE[name] = (m4b.with_body(_CACHE[name][0], b["body_sha"], b["body_bytes"], b["body_end"]), b["mon"], b["qlog"])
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

    def _control(self, name):
        f = _filed(name)
        if f is None:
            self.skipTest("SKIP NO-CELLS: the control %s is not filed" % name)
        return f

    def test_a2_i_the_unflagged_cell_is_the_pre_edit_boot(self):
        b = _filed("b-both", BASE_CELLS_RENAMED)
        if b is None:
            self.skipTest("SKIP NO-CELLS: the pre-edit boot is not filed")
        s, m, q = fresh("u-both")
        # board :7632: 'byte-equal except the clock, the counters, and the size-induced shift derived from the two images' -- the same form as the filed-cell test (sizes=True): the fresh boot's image
        # is matched by the `# body <sha>` line and measured by the `# body-bytes` line run_cell writes (the size of the freshly built image), the twin's from image-sizes.txt
        self.assertEqual(unflagged_problems(s, b[0], None, q, b[2], stage=True, sizes=True), [])

    def test_a2_ii_the_nvme_cell(self):
        cs, cm, cq = self._control("u-both")
        # C9-P3m4e RE-POINT, SECOND FORM (mtr board :7757; the first form is the C9-P3m4e unit's hunk 2). The quantities of one equality come from ONE boot. The first form took the USB share from the filed f-msix boot (a boot
        # the guest STALLED in), and the second form from a fresh f-msix boot (64): both are figures of ANOTHER boot, and an exact equality across two boots holds only while the USB message count is the same in both (it failed once
        # in five runs: host messages 84 against a share of 64). Now the f-nvme boot is read alone: flagged_problems(..., same_boot=True) takes the host messages less the emulator's own NVMe count
        # of THIS boot as the USB share and checks it against the USB controller's own queued events of this boot (usb_share_same_boot_problems); no f-msix boot is taken. The old form is kept as usb_share_other_boot_problems
        # and its red is kept in the C9-P3m4e module (test_the_switch_over_units_filed_usb_share_reds_a_cell_that_completes). C9-P3m4d1: test_each_live_call_passes_what_its_filed_cell_form_passes reads THIS call's real argument.
        s, m, q = fresh("f-nvme")
        self.assertEqual(flagged_problems(s, "nvme", m, q, parse_dump(m), parse_dump(cm), cq, cm, same_boot=True), [])

    def test_a2_ii_the_plain_msi_cell(self):
        cs, cm, cq = self._control("c-msi")
        s, m, q = fresh("f-msi")
        self.assertEqual(flagged_problems(s, "msi", m, q, parse_dump(m), parse_dump(cm), cq, cm), [])

    def test_a2_iv_the_bir_4_cell_refuses(self):
        cs, cm, cq = self._control("u-both")
        s, m, q = fresh("r-bir4")
        self.assertEqual(refusal_problems(s, "bir4", "00:04.0", bar=4, reason_word="BAR the box does not map", qlog=q, control_qlog=cq), [])

    def test_a2_the_enable_omitted_plant_is_silent(self):
        cs, cm, cq = self._control("c-msi")
        s, m, q = fresh("p-noenable")
        self.assertEqual(plant_problems(s, "noenable", m, q, parse_dump(m), parse_dump(cm), cq), [])


if __name__ == "__main__":
    unittest.main()
