# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary as in the seL4/Xen/gVisor literature (a body that checks where a boot-loader module lies before it reads the module, a span, the
# edge of the body's own map, an early refusal with two lines, a stick image, a lab word). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu only (never on real hardware, never a host kernel load); the
# host half compiles the part's own functions with the host's compiler and drives them over spans, builds the body's objects with the body's flags, and reads the source. Validated by reading, by building, by the family's cut,
# and by the lab guest's one boot. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SH1-K13-BEFORE-THE-BODY-READS-A-MODULE-IT-CHECKS-THE-MODULES-PLACE-V2 (planning/exec/AWIG-SH1-K13-BEFORE-THE-BODY-READS-A-MODULE-IT-CHECKS-THE-MODULES-PLACE-V2.md; archi board :11395 and :11403; mtr's marked line :11402).

THE ONE CLAIM: BEFORE THE BODY READS A MODULE IT CHECKS THE MODULE's PLACE, AND WHERE IT CANNOT REACH IT THE SCREEN SAYS SO IN ONE LINE.
The list of modules is checked before its first read (before pmm_init), each module's span before the first read of its bytes; a span lies inside where its start is below its end and its end is at or below the edge of the map that
reads it. Where one does not, the body stops by its own early refusal: 'BOOT-REFUSED: module <n> lies at 0x<start> to 0x<end>, past the body's map at 0x<edge>: the body cannot read it' (or the list's form) and 'BODY-REFUSED-HALT'. On
the stick's build only (SHELL_ON_STICK); PLANT_SH1_K13_OFF leaves every line of the part out; PLANT_SH1_K13_EDGE (lab) sets the modules' edge to the first module's own start. No typed size and no typed hash of a made output stands in this file.

  HOST HALF   the mark and the family's cut over the part's lines; the sites by their text (the list's check before pmm_init, the modules' check before every read of a module, each shown able to fail); the part's own functions
              (the region of kmain.c) compiled with the host's compiler and driven over spans (a span inside, one whose end passes the edge, one that starts past it, one whose start is not below its end, the list's own span), the
              line's form for a module and for the list, the lab word's edge, the sabotage plant (the check let a span past the edge through reds the cases); the objects of kmain.c compiled with the body's flags (the word OFF
              equal to the start commit's, the product different); the suite census.
  GUEST HALF  (guest-gated; one boot under the shared guard; AWIGOS_K13_CLASSES=lab) the stick made by the one command over one commit with the build word PLANT_SH1_K13_EDGE, its one boot: the two lines whole and nothing after.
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

import pin_family  # noqa: E402  (the family's one cut)
import test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick as s3b  # noqa: E402  the stick's builder, its boot and its compile flags: imported, never copied

BODY = os.path.join(ROOT, "src", "awigos", "body")
MARK = "sh1_k13"
START = "40829c790"      # the commit the part started from: kmain.c at it, cut of this part's mark, is what the part leaves
GATE = "#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K13_OFF)"
KMAIN = "src/awigos/body/kmain.c"
HEX = r"0x[0-9a-f]{16}"
MODULE_LINE = re.compile(r"^BOOT-REFUSED: module (\d+) lies at (%s) to (%s), past the body's map at (%s): the body cannot read it$" % (HEX, HEX, HEX))
LIST_LINE = re.compile(r"^BOOT-REFUSED: the module list lies at (%s) to (%s), past the map at (%s)$" % (HEX, HEX, HEX))
HALT_LINE = "BODY-REFUSED-HALT"


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _bytes(path):
    with open(path, "rb") as f:
        return f.read()


def _git_show(rel, commit=START):
    t = pin_family._git_show(ROOT, commit, rel)
    if t is None:
        raise unittest.SkipTest("SKIP NO-GIT: the commit is not in this checkout")
    return t


def _own_cut(src):
    """src without the regions of THIS part's mark and of every LATER family mark (and the blank line after each) and without any line that carries one of those marks (as tests/pin_family.py.beside cuts)."""
    alt = "|".join(re.escape(m) for m in pin_family.FAMILY[pin_family.FAMILY.index(MARK):])
    cut = re.sub(r"/\* (%s) BEGIN.*?/\* \1 END \*/\n\n" % alt, "", src, flags=re.S)
    return "\n".join(ln for ln in cut.split("\n") if not re.search(r"(?:%s)\b" % alt, ln))


def region_of(text):
    """the part's one region: from its opening line to its closing line, whole."""
    a = text.index("/* %s BEGIN" % MARK)
    b = text.index("/* %s END */" % MARK) + len("/* %s END */" % MARK)
    return text[a:b]


# ═══════════════════ THE TEXT CHECKS (pure: each is shown able to fail below) ═══════════════════
def sites_problems(text):
    """the part's lines as they stand in kmain(): each call under the gate, the list's check before pmm_init (the first read of the list), the modules' check once the list is mapped and before every read of a module."""
    bad = []
    call_list = "    sh1_k13_check_list(mbi);   /* sh1_k13 */"
    call_mods = "        sh1_k13_check_modules(mods, mbi->mods_count);   /* sh1_k13 */"
    gate_marked = GATE + "   /* sh1_k13 */"
    for c in (call_list, call_mods):
        if text.count(c) != 1:
            bad.append("the call %r stands %d times, not once" % (c.strip(), text.count(c)))
            continue
        i = text.index(c)
        before = text[:i].rstrip("\n").split("\n")[-1].strip()
        after = text[i + len(c):].lstrip("\n").split("\n")[0].strip()
        if before != gate_marked.strip():
            bad.append("the call %r is not directly under the marked gate" % c.strip())
        if after != "#endif   /* sh1_k13 */":
            bad.append("the call %r is not directly closed by its marked #endif" % c.strip())
    if bad:
        return bad
    il, im = text.index(call_list), text.index(call_mods)
    pm = text.index("    pmm_init(mbi);")
    cp = text.index("    sh1_p5i_copy_words(mbi);")
    vm = text.index("    vmm_init();")
    if not il < pm < cp < vm:
        bad.append("the list's check does not stand before pmm_init, the first read of the list")
    mods_at = text.index("const struct mb_mod *mods = (const struct mb_mod *)phys_to_virt(mbi->mods_addr);")
    guard = text.index("/* SLOT0-GUARD:BEGIN */", mods_at)
    if not (vm < mods_at < im < guard):
        bad.append("the modules' check does not stand between the list's map and the slot-0 guard")
    for needle in ("phys_to_virt(mods[", "slot0_core_handed(mods,", "phys_to_virt(gstart)", "phys_to_virt(mstart)", "phys_to_virt(g_tree_module_phys)", "phys_to_virt(g_guest_module_phys)",
                   "phys_to_virt(g_segment_module_phys)", "phys_to_virt(g_worker_module_phys)"):
        j = text.find(needle, mods_at)
        if j >= 0 and j < im:
            bad.append("a read of a module (%s) stands before the modules' check" % needle)
    # the part's lines are all under the stick's gate: the region's own gate opens the first line after its comment and closes the line before the END mark
    reg = region_of(text)
    body = reg[reg.index("*/") + 2:].strip("\n").split("\n")
    if body[0] != GATE or body[-2] != "#endif" or body[-1] != "/* sh1_k13 END */":
        bad.append("the region is not wholly under the gate")
    return bad


def region_problems(text):
    """the region's shape: once, between boot_refuse_start and the next unit's region, names no gated token of the worker's, uses the early refusal and no other way to stop."""
    bad = []
    if text.count("/* %s BEGIN" % MARK) != 1 or text.count("/* %s END */" % MARK) != 1:
        return ["the region does not stand exactly once"]
    reg = region_of(text)
    at = text.index("/* %s BEGIN" % MARK)
    if not text.index("static void boot_refuse_start(const char *why) {") < at < text.index("/* sh1_p5i BEGIN"):
        bad.append("the region does not stand between boot_refuse_start and the next unit")
    for tok in ("WORKER_MODULE", "g_worker_module", "GOVWORK", "worker_module_elf", "WORKER-MODULE", "PLANT_WORKER_AS_CORE", "PLANT_SLOT0_UNGUARDED", "MODULE-SLOT-0", "worker_idx"):
        if tok in reg:
            bad.append("the region names the gated token %s" % tok)
    if len(re.findall(r"\bboot_refuse_start\(", reg)) != 2:
        bad.append("the region does not stop by boot_refuse_start in its two checks")
    for w in ("hlt", "asm", "serial_puts", "phys_to_virt", "vmm_map"):
        if w in re.sub(r"/\*.*?\*/", "", reg, flags=re.S):
            bad.append("the region's code names %s: it checks by reads of the list's fields only" % w)
    return bad


# ═══════════════════ THE HOST DRIVER (the region's own text, compiled with the host's compiler) ═══════════════════
DRIVER_C = r"""#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "body.h"
static void boot_refuse_start(const char *why) __attribute__((noreturn, unused));
static void boot_refuse_start(const char *why) { printf("BOOT-REFUSED: %s\nBODY-REFUSED-HALT\n", why); exit(3); }
@REGION@
static uint64_t num(const char *s) { return strtoull(s, 0, 0); }
int main(int argc, char **argv) {
    if (argc >= 5 && !strcmp(argv[1], "inside")) { printf("INSIDE %d\n", sh1_k13_inside(num(argv[2]), num(argv[3]), num(argv[4]))); return 0; }
    if (argc >= 4 && !strcmp(argv[1], "list")) {      /* list <flags> <count> <addr> */
        struct mb_info mbi; memset(&mbi, 0, sizeof mbi);
        mbi.flags = (uint32_t)num(argv[2]); mbi.mods_count = (uint32_t)num(argv[3]); mbi.mods_addr = (uint32_t)num(argv[4]);
        sh1_k13_check_list(&mbi); printf("PASSED\n"); return 0;
    }
    if (argc >= 3 && !strcmp(argv[1], "mods")) {      /* mods <count> <start> <end> ... */
        uint32_t n = (uint32_t)num(argv[2]); struct mb_mod m[16]; memset(m, 0, sizeof m);
        for (uint32_t i = 0; i < n; i++) { m[i].mod_start = (uint32_t)num(argv[3 + 2 * i]); m[i].mod_end = (uint32_t)num(argv[4 + 2 * i]); }
        sh1_k13_check_modules(m, n); printf("PASSED\n"); return 0;
    }
    return 2;
}
"""


def build_driver(region, plant=None):
    d = tempfile.mkdtemp(prefix="k13-drv-")
    with open(os.path.join(d, "driver.c"), "w") as f:
        f.write(DRIVER_C.replace('#include "body.h"', '#include "%s/body.h"' % BODY).replace("@REGION@", region))
    defs = ["-DSHELL_ON_STICK"] + (["-D%s" % plant] if plant else [])
    r = subprocess.run(["gcc", "-O1", "-Wall", "-Wextra", "-Werror", "-Wno-unused-function", "-I" + BODY] + defs + ["-o", os.path.join(d, "drv"), os.path.join(d, "driver.c")], capture_output=True)
    assert r.returncode == 0, r.stderr.decode()
    return d


def drive(d, *args):
    r = subprocess.run([os.path.join(d, "drv")] + [str(a) for a in args], capture_output=True, timeout=30)
    return r.returncode, r.stdout.decode().replace("\r", "").strip().split("\n")


GIB = 1 << 30
MB_MODS = 8        # the multiboot flag bit of the modules' fields, read from body.h by the test below


def case_problems(d, d_edge):
    """A2 (1) and (2): every case of the check and of the line's form, over the built driver `d` (and `d_edge`, the build with the lab word). -> the list of what is wrong; empty = every case holds."""
    bad = []

    def want(label, got, expect):
        if got != expect:
            bad.append("%s: got %r, expected %r" % (label, got, expect))
    # (1) the span: inside; end exactly at the edge (inside); end past the edge; start past the edge; start not below end (equal, above); zero start
    for label, s, e, ex in (("inside", 0x1780000, 0x3000000, 1), ("the end is the edge", 0x2000000, GIB, 1), ("the end passes the edge", 0x2000000, GIB + 1, 0),
                            ("starts past the edge", GIB + 0x1000, GIB + 0x2000, 0), ("start equals end", 0x2000000, 0x2000000, 0), ("start above end", 0x3000000, 0x2000000, 0),
                            ("starts at zero", 0, 0x1000, 1)):
        rc, out = drive(d, "inside", s, e, GIB)
        want("span " + label, (rc, out[0]), (0, "INSIDE %d" % ex))
    # the modules: all inside passes; the first refusal names its module by number; the refusal's two lines and the stop
    rc, out = drive(d, "mods", 3, 0x1780000, 0x1800000, 0x1800000, 0x2000000, 0x2000000, 0x3000000)
    want("three modules inside", (rc, out), (0, ["PASSED"]))
    rc, out = drive(d, "mods", 3, 0x1780000, 0x1800000, 0x1800000, GIB + 0x1000, 0x2000000, 0x3000000)
    m = MODULE_LINE.match(out[0]) if out else None
    want("the second module's end passes the edge: stop", (rc, len(out), out[-1] if out else None), (3, 2, HALT_LINE))
    if not m:
        bad.append("the module's line is not in its form: %r" % (out,))
    else:
        want("the line names module 1, its start, its end and the edge", (int(m.group(1)), int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)), (1, 0x1800000, GIB + 0x1000, GIB))
    rc, out = drive(d, "mods", 12, *([0x1000, 0x2000] * 11 + [GIB, GIB + 0x1000]))
    m = MODULE_LINE.match(out[0]) if out else None
    want("module 11 (two decimal digits) starting at the edge", (rc, m and int(m.group(1)), m and int(m.group(2), 16)), (3, 11, GIB))
    rc, out = drive(d, "mods", 1, 0x5000, 0x5000)
    want("a module whose start is not below its end is refused", (rc, bool(MODULE_LINE.match(out[0])) if out else None), (3, True))
    # the list's own span: its place and the count of its entries (16 bytes each), against the lesser of the boot's map and the direct map
    rc, out = drive(d, "list", MB_MODS, 6, 0x9000)
    want("the list inside", (rc, out), (0, ["PASSED"]))
    rc, out = drive(d, "list", 0, 6, GIB + 0x1000)
    want("no modules flag: nothing to check", (rc, out), (0, ["PASSED"]))
    rc, out = drive(d, "list", MB_MODS, 0, GIB + 0x1000)
    want("no entries: nothing to check", (rc, out), (0, ["PASSED"]))
    rc, out = drive(d, "list", MB_MODS, 6, GIB - 6 * 16)
    want("the list ends at the edge: inside", (rc, out), (0, ["PASSED"]))
    rc, out = drive(d, "list", MB_MODS, 6, GIB - 6 * 16 + 1)
    m = LIST_LINE.match(out[0]) if out else None
    want("the list's end passes the edge by one byte: stop", (rc, len(out), out[-1] if out else None, bool(m)), (3, 2, HALT_LINE, True))
    if m:
        want("the list's line names its start, its end and the edge", tuple(int(x, 16) for x in m.groups()), (GIB - 6 * 16 + 1, GIB + 1, GIB))
    rc, out = drive(d, "list", MB_MODS, 0xFFFFFFFF, 0x9000)
    want("a count that carries the list past the edge", (rc, bool(LIST_LINE.match(out[0])) if out else None), (3, True))
    rc, out = drive(d, "list", MB_MODS, 2, 0xFFFFFFF0)
    want("a list placed at the top of 32 bits", (rc, bool(LIST_LINE.match(out[0])) if out else None), (3, True))
    # the lab word: the modules' edge is the first module's own start, so that module lies past it; the list keeps its own edge
    rc, out = drive(d_edge, "mods", 2, 0x1780000, 0x1800000, 0x1800000, 0x2000000)
    m = MODULE_LINE.match(out[0]) if out else None
    want("the lab word: module 0 refused", (rc, len(out), out[-1] if out else None, bool(m)), (3, 2, HALT_LINE, True))
    if m:
        want("the lab word: the edge is module 0's own start", (int(m.group(1)), int(m.group(2), 16), int(m.group(4), 16)), (0, 0x1780000, 0x1780000))
    rc, out = drive(d_edge, "list", MB_MODS, 6, 0x9000)
    want("the lab word: the list's check keeps its edge, the list passes", (rc, out), (0, ["PASSED"]))
    return bad


# ═══════════════════ THE LAB's VERDICT (pure: shown able to fail below) ═══════════════════
def refusal_problems(serial):
    """A2 (5): the two lines whole, the module's first, the second directly after it, and no line after them; the edge the line names is the module's own start (the lab word's)."""
    bad = []
    lines = [ln for ln in serial.replace("\r", "").split("\n")]
    at = [i for i, ln in enumerate(lines) if ln.startswith("BOOT-REFUSED: ")]
    if len(at) != 1:
        return ["BOOT-REFUSED stands %d times, not once" % len(at)]
    i = at[0]
    m = MODULE_LINE.match(lines[i])
    if not m:
        return ["the module's line is not whole in its form: %r" % lines[i]]
    if int(m.group(1)) != 0:
        bad.append("the line names module %s, not module 0" % m.group(1))
    s, e, edge = int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)
    if edge != s or not e > s:
        bad.append("the edge %#x is not the module's own start %#x, or the end %#x is not above it" % (edge, s, e))
    if i + 1 >= len(lines) or lines[i + 1] != HALT_LINE:
        bad.append("BODY-REFUSED-HALT does not stand directly after the module's line")
    after = [ln for ln in lines[i + 2:] if ln.strip()]
    if after:
        bad.append("a line stands after BODY-REFUSED-HALT: %r" % after[0])
    if not any(ln.startswith("VMM: paging enabled") for ln in lines[:i]):
        bad.append("the module's refusal does not stand after the map (VMM: paging enabled)")
    return bad


GOOD_SERIAL = ("Awig OS body: memory bring-up (nested guest, no Linux beneath)\nPMM: init, free frames=0x0000f1ee\nVMM: paging enabled\n"
               "BOOT-REFUSED: module 0 lies at 0x0000000001780000 to 0x00000000019a0000, past the body's map at 0x0000000001780000: the body cannot read it\nBODY-REFUSED-HALT\n")


# ═══════════════════ THE HOST HALF ═══════════════════
class TestK13TheMarkAndTheCut(unittest.TestCase):
    """THE GUARDS in the family pin's own form: every line the part adds stands under its own mark, in pure additions, and the cut shows what the part started from."""

    def test_the_mark_ends_the_family_after_the_earlier_parts(self):
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(MARK) + 1], "sh1_k14")
        self.assertEqual(pin_family.FAMILY[pin_family.FAMILY.index(MARK) - 1], "sh1_k12")

    def test_kmain_c_beside_the_mark_equals_the_start_commits_and_the_part_only_adds(self):
        cur = _read(os.path.join(ROOT, KMAIN))
        base = _git_show(KMAIN)
        self.assertEqual(pin_family.beside(cur, MARK), pin_family.beside(base, MARK))
        self.assertEqual(_own_cut(cur), base, "the file cut of this part's mark is the file at the start commit")
        self.assertGreater(len(cur.split("\n")), len(base.split("\n")))

    def test_no_other_body_file_names_the_part_s_functions(self):
        for name in sorted(os.listdir(BODY)):
            p = os.path.join(BODY, name)
            if name == "kmain.c" or not os.path.isfile(p) or name.endswith((".pyc", ".pyo")):
                continue
            try:
                text = _read(p)
            except UnicodeDecodeError:
                continue
            self.assertNotIn("sh1_k13_", text, name)

    def test_the_sites_stand_as_the_text_says_and_the_region_is_whole(self):
        cur = _read(os.path.join(ROOT, KMAIN))
        self.assertEqual(sites_problems(cur), [])
        self.assertEqual(region_problems(cur), [])

    def test_each_site_check_can_fail(self):
        cur = _read(os.path.join(ROOT, KMAIN))
        call_list = "    sh1_k13_check_list(mbi);   /* sh1_k13 */\n"
        call_mods = "        sh1_k13_check_modules(mods, mbi->mods_count);   /* sh1_k13 */\n"
        grp_list = GATE + "   /* sh1_k13 */\n" + call_list + "#endif   /* sh1_k13 */\n"
        grp_mods = GATE + "   /* sh1_k13 */\n" + call_mods + "#endif   /* sh1_k13 */\n"
        self.assertIn(grp_list, cur)
        self.assertIn(grp_mods, cur)
        late = cur.replace(grp_list, "").replace("    pmm_init(mbi);\n", "    pmm_init(mbi);\n" + grp_list, 1)
        self.assertNotEqual(late, cur)
        self.assertNotEqual(sites_problems(late), [], "the list's check after pmm_init must red")
        absent = cur.replace(grp_mods, "")
        self.assertNotEqual(sites_problems(absent), [], "the modules' check absent must red")
        after_guard = cur.replace(grp_mods, "").replace("        g_sealed_module_phys = mods[0].mod_start;\n", grp_mods + "        g_sealed_module_phys = mods[0].mod_start;\n", 1)
        self.assertNotEqual(sites_problems(after_guard), [], "the modules' check after the slot-0 guard must red")
        ungated = cur.replace(grp_mods, call_mods, 1)
        self.assertNotEqual(sites_problems(ungated), [], "a call outside its gate must red")
        twice = cur.replace(grp_list, grp_list + grp_list, 1)
        self.assertNotEqual(sites_problems(twice), [], "a call twice must red")
        self.assertNotEqual(region_problems(cur.replace("boot_refuse_start(sh1_k13_say(1,", "serial_puts(sh1_k13_say(1,")), [], "a check that stops any other way than by the early refusal must red")
        self.assertNotEqual(region_problems(cur.replace("static int sh1_k13_inside(", "/* WORKER_MODULE */ static int sh1_k13_inside(")), [], "a gated token in the region must red")

    def test_the_boot_map_the_list_is_checked_against_is_the_one_boot_s_fills(self):
        """the part's one typed reach (SH1_K13_BOOT_MAP) is read against boot.S's loop that fills the scaffold's page directory, and the direct map's cap."""
        cur = _read(os.path.join(ROOT, KMAIN))
        m = re.search(r"#define SH1_K13_BOOT_MAP \((\d+)ull \* (0x[0-9a-f]+)ull\)", cur)
        self.assertTrue(m, "the part's boot-map definition")
        boot = _read(os.path.join(BODY, "boot.S"))
        pages = int(re.search(r"cmpl \$(\d+), %ecx", boot).group(1))
        shift = int(re.search(r"shll \$(\d+), %eax", boot).group(1))
        self.assertEqual(int(m.group(1)), pages)
        self.assertEqual(int(m.group(2), 16), 1 << shift)
        bh = _read(os.path.join(BODY, "body.h"))
        d = re.search(r"#define DIRECT_MAP_MAX\s+\((\d+)ull \* (\d+)ull \* (\d+)ull\)", bh)
        self.assertEqual(int(d.group(1)) * int(d.group(2)) * int(d.group(3)), pages << shift)

    def test_the_modules_flag_the_driver_sets_is_the_body_s(self):
        bh = _read(os.path.join(BODY, "body.h"))
        m = re.search(r"#define MB_FLAG_MODS\s+\(1u << (\d+)\)", bh)
        self.assertTrue(m, "MB_FLAG_MODS in body.h")
        self.assertEqual(1 << int(m.group(1)), MB_MODS)


class TestK13TheCheckDriven(unittest.TestCase):
    """A2 (1) to (3), host half: the region's own text compiled with the host's compiler, driven over the spans; each case shown able to fail."""

    @classmethod
    def setUpClass(cls):
        if not shutil.which("gcc"):
            raise unittest.SkipTest("SKIP NO-GCC")
        cls.region = region_of(_read(os.path.join(ROOT, KMAIN)))
        cls.d = build_driver(cls.region)
        cls.d_edge = build_driver(cls.region, "PLANT_SH1_K13_EDGE")
        cls.made = [cls.d, cls.d_edge]

    @classmethod
    def tearDownClass(cls):
        for d in cls.made:
            shutil.rmtree(d, ignore_errors=True)

    def test_every_case_of_the_check_and_of_the_line_holds(self):
        self.assertEqual(case_problems(self.d, self.d_edge), [])

    def test_the_sabotage_plant_the_check_let_a_span_past_the_edge_through_reds_the_cases(self):
        """in a scratch copy of the region (never the real file): the end test loosened so a span past the edge is let through; the cases red; the real region stays green."""
        bad_region = self.region.replace("return start < end && end <= edge;", "return start < end && end <= edge + (1ull << 40);")
        self.assertNotEqual(bad_region, self.region)
        d = build_driver(bad_region)
        d_edge = build_driver(bad_region, "PLANT_SH1_K13_EDGE")
        self.made += [d, d_edge]
        probs = case_problems(d, d_edge)
        self.assertTrue(any("passes the edge" in p or "past the edge" in p for p in probs), probs)
        starts = self.region.replace("return start < end && end <= edge;", "return start <= end && end <= edge;")
        d2 = build_driver(starts)
        self.made.append(d2)
        self.assertTrue(any("not below" in p or "start equals end" in p or "start above end" in p for p in case_problems(d2, self.d_edge)))
        self.assertEqual(case_problems(self.d, self.d_edge), [])

    def test_the_line_is_the_one_form_for_a_module_and_for_the_list(self):
        rc, out = drive(self.d, "mods", 1, 0x1780000, GIB + 0x10)
        self.assertEqual(out, ["BOOT-REFUSED: module 0 lies at 0x0000000001780000 to 0x0000000040000010, past the body's map at 0x0000000040000000: the body cannot read it", HALT_LINE])
        rc, out = drive(self.d, "list", MB_MODS, 6, GIB)
        self.assertEqual(out, ["BOOT-REFUSED: the module list lies at 0x0000000040000000 to 0x0000000040000060, past the map at 0x0000000040000000", HALT_LINE])


class TestK13TheLabVerdict(unittest.TestCase):
    """A2 (5)'s verdict, pure: the good serial passes and each defect reds."""

    def test_the_good_serial_passes(self):
        self.assertEqual(refusal_problems(GOOD_SERIAL), [])

    def test_each_defect_reds(self):
        for label, bad in (("no refusal", GOOD_SERIAL.replace("BOOT-REFUSED", "BOOT-OK")),
                           ("the module's line cut short", GOOD_SERIAL.replace(": the body cannot read it", "")),
                           ("the halt line missing", GOOD_SERIAL.replace(HALT_LINE + "\n", "")),
                           ("a line after the halt", GOOD_SERIAL + "MODULE: count=0x00000006\n"),
                           ("module 1 named", GOOD_SERIAL.replace("module 0", "module 1")),
                           ("the edge is not the module's start", GOOD_SERIAL.replace("map at 0x0000000001780000", "map at 0x0000000040000000")),
                           ("before the map", GOOD_SERIAL.replace("VMM: paging enabled\n", "")),
                           ("the line twice", GOOD_SERIAL + GOOD_SERIAL.split("\n")[3] + "\n")):
            self.assertNotEqual(refusal_problems(bad), [], label)


class TestK13TheObjects(unittest.TestCase):
    """A2 (4): kmain.c compiled with the body's flags. With the stick's define unset every form is byte-equal to the start commit's; with the define set and the part's word OFF it is byte-equal to the start commit's compiled with the define set; with
    the define set it differs, and the lab word makes it differ again; no warning names the part's own symbols."""

    @classmethod
    def setUpClass(cls):
        if not (shutil.which("gcc") and shutil.which("nm")):
            raise unittest.SkipTest("SKIP NO-GCC")
        cls.d = tempfile.mkdtemp(prefix="k13-obj-")
        cls.full, cls.base = os.path.join(cls.d, "full"), os.path.join(cls.d, "base")
        for dst in (cls.full, cls.base):
            shutil.copytree(BODY, dst, ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(cls.base, "kmain.c"), "w", encoding="utf-8") as f:
            f.write(_git_show(KMAIN))
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def _cc(self, tree, form, extra=()):
        flags = [("-I" + tree) if f.startswith("-I") else f for f in s3b._flags()]
        type(self).n += 1
        out = os.path.join(self.d, "kmain-%d.o" % self.n)
        r = subprocess.run(["gcc"] + flags + s3b.FORMS[form] + list(extra) + ["-c", os.path.join(tree, "kmain.c"), "-o", out], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr.decode()[-800:])
        return out, r.stderr.decode()

    def test_with_the_stick_s_define_unset_every_form_equals_the_start_commit_s(self):
        for form in s3b.FORMS:
            a, _w = self._cc(self.full, form)
            b, _w2 = self._cc(self.base, form)
            self.assertEqual(_bytes(a), _bytes(b), form)

    def test_with_the_define_set_and_the_part_s_word_off_every_form_equals_the_start_commit_s(self):
        for form in s3b.FORMS:
            a, _w = self._cc(self.full, form, ("-DSHELL_ON_STICK", "-DPLANT_SH1_K13_OFF", "-DPLANT_SH1_K25_OFF"))
            b, _w2 = self._cc(self.base, form, ("-DSHELL_ON_STICK",))
            self.assertEqual(_bytes(a), _bytes(b), form)

    def test_with_the_define_set_the_product_differs_the_lab_word_differs_again_and_no_warning_names_the_part(self):
        a, _w = self._cc(self.full, "ledger", ("-DSHELL_ON_STICK", "-DPLANT_SH1_K13_OFF"))
        b, warn = self._cc(self.full, "ledger", ("-DSHELL_ON_STICK",))
        c, warn2 = self._cc(self.full, "ledger", ("-DSHELL_ON_STICK", "-DPLANT_SH1_K13_EDGE"))
        self.assertNotEqual(_bytes(a), _bytes(b))
        self.assertNotEqual(_bytes(b), _bytes(c))
        for ln in (warn + warn2).split("\n"):
            if "warning" in ln:
                self.assertNotIn("sh1_k13", ln)
        nm = subprocess.run(["nm", a], capture_output=True).stdout.decode()
        self.assertNotIn("sh1_k13", nm)


class TestK13SuiteEntry(unittest.TestCase):
    """the module census: one line in tests/suite_classes.py, its binding read a literal of this file, and no word of the qemu line in this file (it boots through s3b's own functions)."""

    def test_the_census_line_and_its_binding_read(self):
        import suite_classes
        name = os.path.splitext(os.path.basename(__file__))[0]
        self.assertEqual(suite_classes.SUITE_CLASSES[name], (suite_classes.TREE_BOUND, "kmain.c"))
        self.assertIn("kmain.c", _read(__file__))

    def test_this_module_never_writes_the_qemu_word_of_the_boot_guard_census(self):
        self.assertNotIn("qemu-system-" + "x86_64", _read(__file__))


# ═══════════════════ THE GUEST HALF ═══════════════════
# The guest half builds and boots only inside the lab guest (EP-00 rule 9), by the one command and the shared guard (s3b's own functions); AWIGOS_K13_CLASSES=lab selects it.
def _lab_selected():
    sel = os.environ.get("AWIGOS_K13_CLASSES")
    return sel is None or "lab" in [x.strip() for x in sel.split(",")]


class TestK13TheStickBootsUnderTheLabWord(unittest.TestCase):
    """A2 (5), THE LAB: the stick made over one commit with the build word PLANT_SH1_K13_EDGE (the modules' edge at the first module's own start), booted once; the two lines whole on the serial and no line after them for the settle."""
    SETTLE_S = 60

    @classmethod
    def setUpClass(cls):
        if not _lab_selected():
            raise unittest.SkipTest("not in this window (AWIGOS_K13_CLASSES)")
        s3b._p2i()._require_guest()
        s3b._mem_wait()

    @classmethod
    def tearDownClass(cls):
        s3b.tearDownModule()

    def test_5_the_first_module_past_the_edge_shows_the_two_lines_whole_and_the_body_stops(self):
        res = s3b.make_stick("k13", s3b.NOLINE + " -DPLANT_SH1_K13_EDGE")
        b = s3b._boot_stick("%s/probe.img" % res["gdir"], "k13", s3b.BOOT_BASE_S, until=HALT_LINE, settle=self.SETTLE_S)
        self.assertEqual(b["ended"], "marker", "the refusal did not come")
        self.assertEqual(refusal_problems(b["serial"]), [])


if __name__ == "__main__":
    unittest.main()
