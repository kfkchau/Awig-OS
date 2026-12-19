# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body, at bring-up, reading the extended-capability list of a USB host controller's register window with loads only, where the controller's own
# pointer says the list starts, so the legacy-support word the firmware holds can be recorded as an observation row; the window read is derived from
# the controller's own row and bounded by the neighbouring functions' windows). The code never stores to a device. Builds and boots the body in the
# pinned lab guest's nested emulator only, never on real hardware.
# NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3g0h acceptance — THE USB CONTROLLERS' LEGACY-SUPPORT LIST IS READ FROM THE START THE CONTROLLER ITSELF NAMES
(planning/exec/C9-P3g0h-THE-USB-CONTROLLERS-LEGACY-SUPPORT-LIST-IS-READ-FROM-THE-START-THE-CONTROLLER-ITSELF-NAMES.md, RE-MINT 1,
sha256 ca57d71948d1f36dcab850367e0fa08504319fe44c17fbc16b48096a297dca1d).

When the chain's start (xECP x 4, from HCCPARAMS1) lies beyond window one, the body maps the DISJOINT EXTENSION [first_len, end) through the same map call, `end` being
s + 15 x 0x3FC + 4 rounded up to a page and never past the cap (the distance to the next higher memory BAR among the scan's own rows; none higher: the derived end is its own
cap). A derived end past the cap is not mapped and the walk ends `truncated`, the reach saying why. Window one holding the start changes nothing.

CLASSES
  TestSourceShape   host: the new code lives in the marked region of src/awigos/body/diskcheck.c; one lexical map call still serves both windows (two in the file, the guards' count); the extension is a
                    disjoint range; the walk goes through pg_xlegsup; the cap reads only the BAR rows; the plants and the scenario exist.
  TestPureWindow    host: the PG-PURE span compiled with the host's compiler and driven over crafted buffers through a two-window reader: the derivation, the cap, the window
                    choice, a chain at 0x8000 inside a 0xC000 window with a BIOS-owned semaphore, the neighbour beyond the cap, the 16-header bound, xECP 0xFFFF; the plants
                    (xECP as bytes, no cap, no widening, an extension that overlaps window one, a 17-header budget) each making a case read differently.
  TestFiledCells    host: the cells filed in the evidence folder: every unflagged cell's scan rows and summary byte-equal to its C9-P3r twin; every scenario cell's row equal to
                    the unflagged cell's and to the emulator's own read through its monitor; the controls and plants red.
  TestGuestCells    guest: fresh boots (the default cell, and the scenario build).
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3g0h_the_usb_legacy_support_list_window -v
"""
import json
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
import body_boot_guard as bbg  # noqa: E402,F401
import test_c9_p3g0c_the_real_machines_own_answers as g0c  # noqa: E402
import test_c9_p3g0g_the_real_machines_dmar_and_usb_legacy_status as g0g  # noqa: E402
import test_c9_p3i_the_body_maps_a_device_window as p3i  # noqa: E402

EVID = os.path.join(ROOT, "planning", "evidence",
                    "C9-P3g0h-THE-USB-CONTROLLERS-LEGACY-SUPPORT-LIST-IS-READ-FROM-THE-START-THE-CONTROLLER-ITSELF-NAMES")
CELLS = os.path.join(EVID, "cells")
P3R_CELLS = os.path.join(ROOT, "planning", "evidence",
                         "C9-P3r-THE-SECOND-STICK-IS-MADE-FROM-THIS-TREE-AND-ITS-NEW-ROWS-ARE-CHECKED-ON-THE-SCREEN-OF-THAT-VERY-IMAGE")
P3G0G_CELLS = g0g.CELLS
DISKCHECK_C = g0c.DISKCHECK_C
SUMMARY_PREFIX = g0c.SUMMARY_PREFIX
LEG_KIND = g0g.LEG_KIND


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _cell(name, folder=None):
    p = os.path.join(folder or CELLS, name)
    return _read(p) if os.path.exists(p) else None


def _need(tc, *names, folder=None):
    got = [_cell(n, folder) for n in names]
    if any(g is None for g in got):
        tc.skipTest("SKIP NO-CELLS: %s not filed in %s" % (", ".join(n for n, g in zip(names, got) if g is None), folder or CELLS))
    return got


def scan_lines(serial):
    """every line the scan wrote that a reader of the screen sees: the scan rows (payload device in ROW_KINDS) and the summary block, in order. The clock, block and network rows
    and the harness lines are not the scan's."""
    out = []
    for ln in serial.splitlines():
        m = g0c._ROW_RE.match(ln)
        if ln.startswith(SUMMARY_PREFIX) or (m and json.loads(m.group(1))["payload"].get("device") in g0c.ROW_KINDS):
            out.append(ln)
    return out


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dc = _read(DISKCHECK_C)
        cls.region = g0c.region_of(cls.dc)[1]

    def _fn(self, name):
        i = re.search(r"^static (?:inline )?(?:void|int|unsigned|uint32_t|uint64_t) %s\(" % re.escape(name), self.region, flags=re.M).start()
        return self.region[i:self.region.index("\n}\n", i)]

    def _pure(self):
        i = self.region.index("/* PG-PURE:BEGIN")
        return self.region[i:self.region.index("/* PG-PURE:END */")]

    def test_one_lexical_map_call_serves_both_windows_and_the_guards_count_of_two_stands(self):
        code = g0c.code_only(self.region)
        self.assertEqual(re.findall(r"\bvmm_map\w*\(", code), ["vmm_map_device(", "vmm_map_device("], "pg_mmio_reach, and the P3g0g scenario's stand-in for the box")
        self.assertEqual(self._fn("pg_mmio_reach").count("vmm_map_device("), 1)
        self.assertEqual(p3i.diskcheck_device_map_verdict(self.dc), (True, "ok"))
        self.assertEqual(g0c.device_writes_in(self.region)["map_device_calls"], 2)
        self.assertEqual(g0c.device_writes_in(self.region)["other_writes"], [])
        # the extension goes through the one reach, not a call of its own
        ext = self._fn("pg_ext_map")
        self.assertEqual(len(re.findall(r"pg_mmio_reach\(x->base \+ start, len, ", ext)), 1)
        self.assertNotIn("vmm_map", g0c.code_only(ext))

    def test_the_walk_goes_through_pg_xlegsup_and_pg_xwalk_is_not_called_beside_it(self):
        leg = g0c.code_only(self._fn("pg_legsup"))
        self.assertIn("pg_xlegsup(pg_mmio_rd, &m, wlen, pg_cap_of(base, bars, pg_bar_rows(bars)), pg_ext_map, &x, &pg_lg[i])", leg)
        self.assertNotIn("pg_xwalk(", leg)
        calls = re.findall(r"\bpg_xwalk\(", g0c.code_only(self._pure()))
        self.assertEqual(len(calls), 3, "the definition, the first walk and the two-window walk, all inside the pure span")

    def test_the_extension_is_a_disjoint_range_that_starts_where_window_one_ends(self):
        pure = self._pure()
        body = g0c.code_only(self._fn("pg_xlegsup"))
        self.assertIn("start = pg_xext_start(wlen);", body)
        self.assertIn("ext(ectx, start, need - start, &rd2, &c2)", body)
        self.assertIn("W.len1 = wlen; W.rd2 = rd2; W.c2 = c2; W.len2 = need - wlen;", body)
        self.assertRegex(g0c.code_only(pure), r"#else\s+return first_len;\s+#endif")
        # the derivation: dwords, the sixteen-header budget, a page up, the cap
        need = g0c.code_only(self._fn("pg_xwin_need"))
        self.assertIn("s = xecp * 4u;", need)
        self.assertIn("end = s + (PG_XH_MAXHDR - 1u) * PG_XH_HDRSTEP + 4u;", need)
        self.assertIn("end = (end + 0xFFFu) & ~0xFFFu;", need)
        self.assertIn("if (cap != 0u && (uint64_t)end > cap) { *over = 1; return 0u; }", need)
        self.assertIn("#define PG_XH_HDRSTEP  0x3FCu", pure)

    def test_the_cap_reads_the_bar_rows_the_scan_printed_and_nothing_else(self):
        rows = g0c.code_only(self._fn("pg_bar_rows"))
        self.assertEqual(sorted(set(re.findall(r"pg_(usb|nv|sf|sc)\[", rows))), ["nv", "usb"], "the xHCI and NVMe functions: the only two kinds whose rows print a BAR")
        self.assertIn("pg_bar0_mem(", rows)
        # and every one of those loads is a configuration-space read
        mem = g0c.code_only(self._fn("pg_bar0_mem"))
        self.assertEqual(sorted(re.findall(r"pg_cfg\(b, d, f, (0x\d+)\)", mem)), ["0x10", "0x14"])
        self.assertNotIn("volatile", mem)

    def test_the_new_code_adds_no_store_no_volatile_and_no_register_beyond_the_header_dwords(self):
        code = g0c.code_only(self.region)
        self.assertEqual(re.findall(r"\*\s*\(\s*volatile[^)]*\)[^;=]*(?<![=!<>])=(?!=)", code), [], "a store through a volatile pointer")
        self.assertEqual(len(re.findall(r"volatile", re.sub(r'__asm__ volatile', "", code))), 2, "still exactly the two loads of pg_mmio_rd")
        walk = self._fn("pg_xwalk")
        self.assertEqual(re.findall(r"rd\(ctx, ([^,]+), 4u\)", walk), ["PG_XH_HCC1", "off"])
        pure = g0c.code_only(self._pure())
        self.assertEqual(sorted(set(re.findall(r"\brd[12]?\(", pure))), ["rd(", "rd1(", "rd2("])
        self.assertNotIn("0x34", pure.replace("0x3FC", ""))

    def test_the_scenario_and_the_plants_exist_and_the_scenario_is_the_only_new_print(self):
        for flag in ("SCENARIO_P3G0H_WINDOW_ONE_0X20", "PLANT_P3G0H_XECP_IN_BYTES", "PLANT_P3G0H_NO_CAP", "PLANT_P3G0H_NO_WIDEN", "PLANT_P3G0H_EXT_OVERLAPS"):
            self.assertIn("#ifdef %s" % flag, self.region, flag)
        code = g0c.code_only(self.region)
        scen = re.search(r"#ifdef SCENARIO_P3G0H_WINDOW_ONE_0X20\n(.*?)#else", self._fn("pg_ext_map") + "\n#else", flags=re.S)
        self.assertIsNotNone(scen)
        self.assertIn("P3G0H-SCENARIO: extension start=0x", scen.group(1))
        self.assertEqual(code.count("P3G0H-SCENARIO"), 1, "the one line printed only under the scenario flag")
        self.assertNotIn("vmm_map", g0c.code_only(scen.group(1)), "the scenario makes NO second map")

    def test_the_reach_texts_of_the_two_unreached_cases_are_in_the_source(self):
        leg = self._fn("pg_legsup") + self._fn("pg_ext_map")
        self.assertIn('how = "ext-past-the-next-bar-not-mapped";', leg)
        self.assertIn('x->how2 = "ext-not-mapped";', leg)
        self.assertIn("else if (xhow == 3) { how = x.how2; }", leg)

    def test_the_row_kinds_and_the_fields_are_those_of_p3g0g(self):
        self.assertEqual(g0c.row_kinds_in(self.region), tuple(sorted(g0c.ROW_KINDS)))
        self.assertEqual(len(re.findall(r"pg_head\(&r, \"%s\"\)" % LEG_KIND, self.region)), 1)


# ============================================================================================
# HOST: THE PURE SPAN, COMPILED AND DRIVEN OVER CRAFTED BYTES THROUGH A TWO-WINDOW READER
# ============================================================================================
_DRIVER = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
%(SPAN)s
static uint8_t buf[0x30000];
static uint32_t asked[128]; static int nasked; static int nreq; static uint32_t req_start[8], req_len[8];
static uint32_t FIRST;          /* window one's length as the walk is told */
static uint32_t REFUSE_BELOW;   /* the device map's own law: a range that overlaps window one is refused */
static void note(uint32_t off, unsigned width) { if (nasked < 128) { asked[nasked] = (width == 4 ? off : 0xFFFF0000u | off); } nasked++; }
static uint64_t rd1(void *ctx, uint32_t off, unsigned width) {
    (void)ctx; note(off, width);
    uint64_t v = 0; for (unsigned i = 0; i < width; i++) { v |= (uint64_t)(off + i < sizeof buf ? buf[off + i] : 0xFF) << (8 * i); } return v;
}
static uint32_t base2;
static uint64_t rd2(void *ctx, uint32_t off, unsigned width) {
    (void)ctx; note(base2 + off, width);
    uint32_t a = base2 + off; uint64_t v = 0; for (unsigned i = 0; i < width; i++) { v |= (uint64_t)(a + i < sizeof buf ? buf[a + i] : 0xFF) << (8 * i); } return v;
}
static int ext(void *ectx, uint32_t start, uint32_t len, pg_rd_t *rd, void **rctx) {
    (void)ectx;
    if (nreq < 8) { req_start[nreq] = start; req_len[nreq] = len; } nreq++;
    if (start < REFUSE_BELOW) { return 0; }
    base2 = start; *rd = rd2; *rctx = 0; return 1;
}
static void put32(uint32_t off, uint32_t v) { for (int i = 0; i < 4; i++) buf[off + i] = (uint8_t)(v >> (8 * i)); }
static void run(const char *tag, uint32_t first, uint64_t cap) {
    struct pg_xw w; int how;
    nasked = 0; nreq = 0; FIRST = first; REFUSE_BELOW = first;
    how = pg_xlegsup(rd1, 0, first, cap, ext, 0, &w);
    printf("%%s how=%%d n=%%u trunc=%%u have=%%u allones=%%u legsup=%%08x hcc=%%08x nreq=%%d", tag, how, w.n, w.truncated, w.have, w.allones, w.legsup, w.hcc1, nreq);
    if (nreq) printf(" req=%%x+%%x", req_start[0], req_len[0]);
    printf(" ids=");
    for (uint32_t k = 0; k < w.n; k++) printf("%%02x@%%x,", w.id[k], w.off[k]);
    printf(" asked=");
    for (int k = 0; k < nasked && k < 128; k++) printf("%%x,", asked[k]);
    printf("\n");
}
int main(void) {
    int over; uint64_t bars[4];
    (void)pg_cut_pairs; (void)pg_dmar_read;   /* the P3g0g functions of the span this driver does not exercise: referenced so the strict compile stays quiet */
    /* THE DERIVATION: hcc1, first_len, cap -> need, over */
    static const struct { uint32_t hcc, first; uint64_t cap; } D[] = {
        {0x20007fc1u, 0x4000u, 0x10000u}, {0x20007fc1u, 0x4000u, 0xA000u}, {0x20007fc1u, 0x4000u, 0u}, {0x00087001u, 0x4000u, 0u}, {0x00087001u, 0x20u, 0u},
        {0x20007fc1u, 0x1000u, 0x10000u}, {0xFFFF0001u, 0x4000u, 0u}, {0xFFFF0001u, 0x4000u, 0x10000u}, {0x00007001u, 0x4000u, 0u}, {0x0FFF0001u, 0x4000u, 0u},
        {0x10000001u, 0x4000u, 0u}, {0x00000001u, 0x4000u, 0u}, {0x20007fc1u, 0x4000u, 0xBFFFu}, {0x20007fc1u, 0x4000u, 0xC000u}};
    for (unsigned k = 0; k < sizeof D / sizeof D[0]; k++) { uint32_t n = pg_xwin_need(D[k].hcc, D[k].first, D[k].cap, &over); printf("NEED %%08x %%x %%llx -> %%x over=%%d\n", D[k].hcc, D[k].first, (unsigned long long)D[k].cap, n, over); }
    /* THE CAP: the HP's two controllers, unsorted, with a duplicate and a lower one */
    bars[0] = 0x6003230000ull; bars[1] = 0x6003220000ull; bars[2] = 0x6003220000ull; bars[3] = 0x0ull;
    printf("CAP hp14 %%llx\n", (unsigned long long)pg_cap_of(0x6003220000ull, bars, 4));
    printf("CAP hp0d %%llx\n", (unsigned long long)pg_cap_of(0x6003230000ull, bars, 4));
    bars[0] = 0x6003228000ull; bars[1] = 0x6003240000ull;
    printf("CAP nearest %%llx\n", (unsigned long long)pg_cap_of(0x6003220000ull, bars, 2));
    printf("CAP none %%llx\n", (unsigned long long)pg_cap_of(0x6003220000ull, bars, 0));
    printf("EXTSTART %%x %%x\n", pg_xext_start(0x4000u), pg_xext_start(0x1000u));
    /* a: the HP's shape: chain start 0x8000 (xECP 0x2000), a 0xC000 window needed, two headers, the second is legacy support with the BIOS-owned bit */
    memset(buf, 0, sizeof buf); put32(0x10, 0x20007fc1u); put32(0x8000, 0x00001002u); put32(0x8040, 0x01010001u); put32(0x8044, 0xBADBADu);
    run("A", 0x4000u, 0x10000u);
    /* a2: the same bytes, no higher BAR in the rows (cap 0) */
    run("A2", 0x4000u, 0u);
    /* a3: the same, in a box boot (window one 0x1000) */
    run("A3", 0x1000u, 0x10000u);
    /* b: the cap is 0xA000, under the derived end 0xC000: nothing is mapped, nothing is read past window one, the walk is truncated */
    run("B", 0x4000u, 0xA000u);
    /* c: a neighbour's legacy-support header sits at 0xA000, past the cap 0x9000, chain start 0x8000 inside the cap but the derived end past it: not mapped */
    memset(buf, 0, sizeof buf); put32(0x10, 0x20007fc1u); put32(0x8000, 0x00000002u); put32(0xA000, 0x01010001u);
    run("C", 0x4000u, 0x9000u);
    /* d: the chain starts inside window one and its next leaves the window: nothing changes, no extension is asked for */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00000fc1u + (0x3FF0u / 4u << 16)); put32(0x3FF0, 0x00001002u); put32(0x4030, 0x01010001u);
    run("D", 0x4000u, 0x10000u);
    /* e: 20 headers in the extension, each next one dword: the budget of sixteen ends it */
    memset(buf, 0, sizeof buf); put32(0x10, 0x20007fc1u); for (int k = 0; k < 20; k++) put32(0x8000 + 4 * k, 0x00000102u);
    run("E", 0x4000u, 0x10000u);
    /* e2: exactly sixteen headers and the last ends the list */
    memset(buf, 0, sizeof buf); put32(0x10, 0x20007fc1u); for (int k = 0; k < 15; k++) put32(0x8000 + 4 * k, 0x00000102u); put32(0x8000 + 60, 0x00000002u);
    run("E2", 0x4000u, 0x10000u);
    /* f: a header whose next is 0 ends the list (the relative pointer only moves forward): one header, no loop */
    memset(buf, 0, sizeof buf); put32(0x10, 0x20007fc1u); put32(0x8000, 0x00000002u);
    run("F", 0x4000u, 0x10000u);
    /* g: xECP 0xFFFF: the derivation does not overflow (end 0x44000), the cap refuses it, with no cap the walk still ends */
    memset(buf, 0, sizeof buf); put32(0x10, 0xFFFF0001u);
    run("G1", 0x4000u, 0x10000u);
    run("G2", 0x4000u, 0u);
    /* h: a controller reading all ones asks for nothing beyond HCCPARAMS1 */
    memset(buf, 0xFF, sizeof buf);
    run("H", 0x4000u, 0x10000u);
    /* i: a header at the very end of the derived window: the last dword of 0xC000 (0xBFFC): asked for, whole inside window two */
    memset(buf, 0, sizeof buf); put32(0x10, 0x20007fc1u); put32(0x8000, 0x0000FF02u); put32(0x8000 + 0xFF * 4, 0x00000102u); put32(0x8000 + 0xFF * 4 + 4, 0x00000002u);
    run("I", 0x4000u, 0x10000u);
    /* j: the lab scenario: window one told as 0x20 bytes, the chain at byte 0x20 (xECP 8): the extension is [0x20, 0x4000) */
    memset(buf, 0, sizeof buf); put32(0x10, 0x00087001u); put32(0x20, 0x01000402u); put32(0x30, 0x02000002u);
    run("J", 0x20u, 0u);
    /* k: the same chain with window one the real 0x4000: nothing changes (the unflagged cells) */
    run("K", 0x4000u, 0u);
    /* l: the two-window reader's walls */
    { struct pg_win2 W; W.rd1 = rd1; W.c1 = 0; W.len1 = 0x4000; W.rd2 = rd2; W.c2 = 0; W.len2 = 0x8000; base2 = 0x4000; nasked = 0;
      printf("WIN2 a=%%llx b=%%llx c=%%llx d=%%llx e=%%llx\n", (unsigned long long)(pg_win2_rd(&W, 0x3FFCu, 4u) != ~0ull), (unsigned long long)(pg_win2_rd(&W, 0x3FFEu, 4u) == ~0ull),
             (unsigned long long)(pg_win2_rd(&W, 0x4000u, 4u) != ~0ull || 1), (unsigned long long)(pg_win2_rd(&W, 0xBFFCu, 4u) != ~0ull), (unsigned long long)(pg_win2_rd(&W, 0xBFFEu, 4u) == ~0ull));
      printf("WIN2 asked=%%d past=%%llx\n", nasked, (unsigned long long)(pg_win2_rd(&W, 0xC000u, 4u) == ~0ull)); }
    return 0;
}
'''


def _compile_and_run(flags=(), mutate=None):
    cc = shutil.which("gcc") or shutil.which("cc")
    if not cc:
        return None
    span = g0g.pure_span()
    if mutate:
        for a, b in mutate:
            assert a in span, a
            span = span.replace(a, b)
    d = tempfile.mkdtemp(prefix="p3g0h-pure-")
    try:
        src = os.path.join(d, "t.c")
        with open(src, "w") as f:
            f.write(_DRIVER % {"SPAN": span})
        exe = os.path.join(d, "t")
        r = subprocess.run([cc, "-O1", "-Wall", "-Wextra", "-Werror", "-std=gnu11"] + list(flags) + [src, "-o", exe], capture_output=True, timeout=120)
        if r.returncode != 0:
            return "COMPILE-FAIL " + r.stderr.decode(errors="replace")
        out = subprocess.run([exe], capture_output=True, timeout=60)
        return out.stdout.decode()
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _runs(text):
    out = {}
    for ln in text.splitlines():
        f = ln.split()
        if f and f[0] in ("A", "A2", "A3", "B", "C", "D", "E", "E2", "F", "G1", "G2", "H", "I", "J", "K"):
            out[f[0]] = dict(kv.split("=", 1) for kv in f[1:] if "=" in kv)
    return out


def _lines(text, head):
    return [ln for ln in text.splitlines() if ln.startswith(head + " ")]


class TestPureWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = _compile_and_run()
        if cls.out is None:
            raise unittest.SkipTest("SKIP NO-COMPILER: no gcc or cc on this host")
        if cls.out.startswith("COMPILE-FAIL"):
            raise AssertionError(cls.out)
        cls.r = _runs(cls.out)

    def test_the_window_is_derived_from_the_controllers_own_row(self):
        need = {tuple(ln.split()[1:4]): tuple(ln.split()[5:7]) for ln in _lines(self.out, "NEED")}
        # the HP's 00:14.0: hccparams1 0x20007fc1 -> xECP 0x2000 dwords = byte 0x8000 -> 0x8000 + 15 x 0x3FC + 4 = 0xBBC8, a page up = 0xC000, inside the 0x10000 to the next controller
        self.assertEqual(need[("20007fc1", "4000", "10000")], ("c000", "over=0"))
        self.assertEqual(need[("20007fc1", "1000", "10000")], ("c000", "over=0"), "the same in a box boot")
        self.assertEqual(need[("20007fc1", "4000", "0")], ("c000", "over=0"), "no higher BAR in the rows: the derived end is its own cap")
        # the cap: a derived end past it is not mapped
        self.assertEqual(need[("20007fc1", "4000", "a000")], ("0", "over=1"))
        self.assertEqual(need[("20007fc1", "4000", "bfff")], ("0", "over=1"), "one byte under the derived end")
        self.assertEqual(need[("20007fc1", "4000", "c000")], ("c000", "over=0"), "exactly the derived end fits")
        # nothing changes when window one holds the start: the lab's chain at byte 0x20, an empty list, a start whose header dword just fits
        self.assertEqual(need[("00087001", "4000", "0")], ("0", "over=0"))
        self.assertEqual(need[("00000001", "4000", "0")], ("0", "over=0"), "xECP 0 is an empty list")
        self.assertEqual(need[("00007001", "4000", "0")], ("0", "over=0"), "xECP 0 again in other bits: the field is bits 31:16")
        self.assertEqual(need[("0fff0001", "4000", "0")], ("0", "over=0"), "xECP 0xFFF = byte 0x3FFC: its dword ends exactly at 0x4000, inside window one")
        self.assertEqual(need[("10000001", "4000", "0")], ("8000", "over=0"), "xECP 0x1000 = byte 0x4000: the first dword past window one; 0x4000 + 15 x 0x3FC + 4 = 0x7BC8, a page up")
        # the lab scenario: window one told as 0x20 bytes, the chain at 0x20, the extension reaches 0x4000
        self.assertEqual(need[("00087001", "20", "0")], ("4000", "over=0"))
        # xECP 0xFFFF does not overflow: s = 0x3FFFC, end 0x43BC0, a page up 0x44000; a cap refuses it
        self.assertEqual(need[("ffff0001", "4000", "0")], ("44000", "over=0"))
        self.assertEqual(need[("ffff0001", "4000", "10000")], ("0", "over=1"))

    def test_the_cap_is_the_distance_to_the_next_higher_bar_among_the_rows(self):
        caps = {ln.split()[1]: ln.split()[2] for ln in _lines(self.out, "CAP")}
        self.assertEqual(caps["hp14"], "10000", "00:14.0 at 0x6003220000, the other controller at 0x6003230000")
        self.assertEqual(caps["hp0d"], "0", "the highest BAR in the rows has no neighbour above it: the derived end is its own cap")
        self.assertEqual(caps["nearest"], "8000", "the nearest of two higher bases")
        self.assertEqual(caps["none"], "0")
        ext = _lines(self.out, "EXTSTART")[0].split()
        self.assertEqual(ext[1:], ["4000", "1000"], "the extension starts exactly where window one ends")

    def test_a_chain_at_0x8000_is_found_and_a_bios_owned_semaphore_read(self):
        a = self.r["A"]
        self.assertEqual((a["how"], a["n"], a["trunc"], a["have"], a["legsup"]), ("1", "2", "0", "1", "01010001"))
        self.assertEqual(int(a["legsup"], 16) >> 16 & 1, 1, "bit 16, HC BIOS Owned Semaphore, set in the crafted bytes and read back as printed")
        self.assertEqual(a["ids"], "02@8000,01@8040,")
        self.assertEqual(a["req"], "4000+8000", "one extension request: starts at window one's end, 0xC000 less 0x4000 long")
        asked = a["asked"].split(",")[:-1]
        # HCCPARAMS1 twice (the first walk, then the two-window walk), then the two header dwords: USBLEGCTLSTS (0x8044, holding junk) is never asked for
        self.assertEqual(asked, ["10", "10", "8000", "8040"])
        for tok in asked:
            self.assertLess(int(tok, 16), 0xC000)
        self.assertEqual(self.r["A2"]["ids"], a["ids"], "no higher BAR: the same read")
        self.assertEqual(self.r["A3"]["ids"], a["ids"], "in a box boot (window one 0x1000) the same chain is found")
        self.assertEqual(self.r["A3"]["req"], "1000+b000")

    def test_a_chain_start_beyond_the_cap_is_never_mapped_and_nothing_past_window_one_is_read(self):
        b = self.r["B"]
        self.assertEqual((b["how"], b["n"], b["trunc"], b["have"], b["nreq"]), ("2", "0", "1", "0", "0"))
        self.assertEqual(b["asked"], "10,", "only HCCPARAMS1 was asked for")
        c = self.r["C"]
        self.assertEqual((c["how"], c["trunc"], c["have"], c["nreq"], c["asked"]), ("2", "1", "0", "0", "10,"), "a neighbour's header at 0xA000 is never read")

    def test_a_start_inside_window_one_changes_nothing(self):
        d = self.r["D"]
        self.assertEqual((d["how"], d["n"], d["trunc"], d["nreq"]), ("0", "1", "1", "0"))
        self.assertNotIn("4030", d["asked"], "the header at 0x4030 is past window one and not asked for")
        k = self.r["K"]
        self.assertEqual((k["how"], k["trunc"], k["n"], k["nreq"]), ("0", "0", "2", "0"), "the lab's chain at 0x20 with the real window: the walk as it always was")

    def test_sixteen_headers_end_the_extended_walk_and_a_list_that_ends_there_is_complete(self):
        e = self.r["E"]
        self.assertEqual((e["how"], e["n"], e["trunc"]), ("1", "16", "1"))
        self.assertEqual(len(e["asked"].split(",")) - 1, 2 + 16, "HCCPARAMS1 twice and sixteen headers, no seventeenth")
        e2 = self.r["E2"]
        self.assertEqual((e2["n"], e2["trunc"]), ("16", "0"))
        offs = [int(t.split("@")[1], 16) for t in e["ids"].split(",") if t]
        self.assertEqual(offs, sorted(set(offs)), "every offset is strictly larger than the one before")

    def test_a_zero_next_ends_the_list_and_the_pointer_only_moves_forward(self):
        f = self.r["F"]
        self.assertEqual((f["how"], f["n"], f["trunc"], f["ids"]), ("1", "1", "0", "02@8000,"))

    def test_xecp_0xffff_does_not_overflow_and_a_controller_reading_all_ones_asks_for_nothing_more(self):
        g1, g2 = self.r["G1"], self.r["G2"]
        self.assertEqual((g1["how"], g1["nreq"], g1["asked"]), ("2", "0", "10,"))
        self.assertEqual(g2["how"], "1")
        self.assertEqual(g2["req"], "4000+40000")
        self.assertLessEqual(int(g2["n"]), 16)
        h = self.r["H"]
        self.assertEqual((h["how"], h["allones"], h["nreq"], h["asked"]), ("0", "1", "0", "10,"))

    def test_the_longest_hop_a_header_can_make_stays_inside_the_derived_window(self):
        i = self.r["I"]
        asked = [int(t, 16) for t in i["asked"].split(",") if t]
        self.assertLessEqual(max(asked) + 4, 0xC000)
        self.assertEqual((i["how"], i["n"], i["trunc"], i["ids"]), ("1", "3", "0", "02@8000,02@83fc,02@8400,"), "a header that moves the walk by 255 dwords lands 0x3FC bytes on")

    def test_the_lab_scenario_reads_the_lab_chain_through_the_extension(self):
        j, k = self.r["J"], self.r["K"]
        self.assertEqual((j["how"], j["req"]), ("1", "20+3fe0"), "window one told as 0x20 bytes: the extension is [0x20, 0x4000)")
        for key in ("n", "trunc", "have", "legsup", "hcc", "ids"):
            self.assertEqual(j[key], k[key], "the scenario's row fields equal the unflagged cell's: " + key)
        self.assertEqual(j["ids"], "02@20,02@30,")

    def test_the_two_window_reader_has_walls(self):
        w = _lines(self.out, "WIN2")
        a, b, c, d, e = [x.split("=")[1] for x in w[0].split()[1:]]
        self.assertEqual((a, b, d, e), ("1", "1", "1", "1"), "a read ending exactly at a window's end is served; one that straddles the join or the end is answered all-ones")
        self.assertIn("past=1", w[1])

    # ---- the controls and the plants: each must make a case read differently
    def test_plant_xecp_taken_as_bytes_never_widens_and_the_hp_shape_stays_truncated(self):
        r = _runs(_compile_and_run(["-DPLANT_P3G0H_XECP_IN_BYTES"]))
        self.assertEqual((r["A"]["how"], r["A"]["trunc"], r["A"]["have"]), ("0", "1", "0"))
        self.assertNotEqual((r["A"]["have"], r["A"]["ids"]), (self.r["A"]["have"], self.r["A"]["ids"]))
        self.assertEqual(r["J"]["trunc"], "1", "the scenario reds: its row would say truncated")

    def test_plant_no_cap_lets_the_walk_read_past_the_neighbour(self):
        r = _runs(_compile_and_run(["-DPLANT_P3G0H_NO_CAP"]))
        self.assertEqual(r["B"]["how"], "1", "the honest walk refuses (how 2); with the cap removed the extension is mapped")
        asked = [int(t, 16) for t in r["C"]["asked"].split(",") if t]
        self.assertTrue(any(a >= 0x4000 for a in asked), "the plant reads past window one into the neighbour's range")
        self.assertEqual(r["C"]["have"], "0", "the neighbour's header at 0xA000 is past the chain this crafted buffer holds, but the request itself went there")
        self.assertEqual(self.r["C"]["asked"], "10,")

    def test_plant_no_widening_prints_truncated_for_the_scenario(self):
        r = _runs(_compile_and_run(["-DPLANT_P3G0H_NO_WIDEN"]))
        self.assertEqual((r["J"]["trunc"], r["J"]["n"], r["J"]["how"]), ("1", "0", "0"))
        self.assertEqual((r["A"]["trunc"], r["A"]["have"]), ("1", "0"))

    def test_plant_an_extension_that_overlaps_window_one_is_refused_and_the_walk_ends_truncated(self):
        r = _runs(_compile_and_run(["-DPLANT_P3G0H_EXT_OVERLAPS"]))
        self.assertEqual((r["A"]["how"], r["A"]["trunc"], r["A"]["have"]), ("3", "1", "0"))
        self.assertEqual(r["A"]["req"], "3000+9000", "the plant's request starts below window one's end")
        self.assertLess(int(r["A"]["req"].split("+")[0], 16), 0x4000)

    def test_plant_a_budget_of_seventeen_headers_reds_the_sixteen_case(self):
        r = _runs(_compile_and_run(mutate=[("#define PG_XH_MAXHDR   16u", "#define PG_XH_MAXHDR   17u")]))
        self.assertNotEqual((r["E"]["n"], r["E"]["trunc"]), (self.r["E"]["n"], self.r["E"]["trunc"]))

    def test_plant_the_derivation_in_bytes_for_the_headers_reds_the_chain(self):
        r = _runs(_compile_and_run(["-DPLANT_P3G0G_WALK_IN_BYTES"]))
        self.assertNotEqual(r["A"]["ids"], self.r["A"]["ids"])


# ============================================================================================
# HOST: THE FILED CELLS
# ============================================================================================
UNFLAGGED = ("d0", "q35i", "nq35", "nbr", "n3")
SCEN = ("d0", "nq35", "nbr", "x4")


def _check(tc, serial, mmio):
    bad = g0g.check_cell(serial, mmio)
    tc.assertEqual(bad, [])
    g0g.common_checks(tc, serial)


class TestFiledCells(unittest.TestCase):
    def test_every_unflagged_cell_is_byte_equal_to_its_p3r_twin(self):
        n = 0
        for stem in UNFLAGGED:
            after = _cell("serial-pen-%s.txt" % stem)
            before = _cell("serial-pen-%s.txt" % stem, P3R_CELLS + "/cells")
            if after is None or before is None:
                self.skipTest("SKIP NO-CELLS: pen-%s is not filed beside its P3r twin" % stem)
            a, b = scan_lines(after), scan_lines(before)
            self.assertEqual(a, b, "%s: every row and summary line equals the C9-P3r cell of the same shape" % stem)
            n += len(a)
            self.assertNotIn("P3G0H-SCENARIO", after)
        self.assertGreaterEqual(n, 300)

    def test_control_the_byte_equality_can_fail(self):
        after = _cell("serial-pen-nq35.txt")
        before = _cell("serial-pen-nq35.txt", P3R_CELLS + "/cells")
        if after is None or before is None:
            self.skipTest("SKIP NO-CELLS: pen-nq35 is not filed beside its P3r twin")
        self.assertNotEqual(scan_lines(after.replace('"walk":"complete"', '"walk":"truncated"', 1)), scan_lines(before))
        self.assertNotEqual(scan_lines(after.replace("walk", "wulk", 1)), scan_lines(before))

    def test_every_unflagged_cell_equals_the_emulators_own_read(self):
        for stem in UNFLAGGED + ("x4", "q35i"):
            s, m = _need(self, "serial-pen-%s.txt" % stem, "mmio-pen-%s.txt" % stem)
            _check(self, s, m)

    def test_every_scenario_cell_prints_the_unflagged_cells_legsup_row_and_the_emulators_values(self):
        n = 0
        for stem in SCEN:
            s, m = _need(self, "serial-scen-%s.txt" % stem, "mmio-scen-%s.txt" % stem)
            u, = _need(self, "serial-pen-%s.txt" % stem)
            _check(self, s, m)
            self.assertEqual([d for d in g0g.leg_rows(s)], [d for d in g0g.leg_rows(u)], stem + ": the row equals the unflagged cell's")
            self.assertEqual(scan_lines(s), scan_lines(u), stem + ": every row and summary line equals the unflagged cell's")
            asks = [ln for ln in s.splitlines() if ln.startswith("P3G0H-SCENARIO: extension start=0x")]
            self.assertEqual(len(asks), len(g0g.leg_rows(s)), stem + ": one extension request per xHCI, printed from the boot log")
            for ln in asks:
                self.assertEqual(ln, "P3G0H-SCENARIO: extension start=0x00000020 len=0x00003fe0 read through the mapped first window, no second map")
            n += len(asks)
        self.assertGreaterEqual(n, 4)

    def test_the_scenario_cell_walk_is_complete_where_the_window_one_told_to_the_walk_alone_would_say_truncated(self):
        s, = _need(self, "serial-scen-d0.txt")
        r, = g0g.leg_rows(s)
        self.assertEqual((r["hccparams1"], r["extcaps"], r["walk"], r["reach"]), ("0x00087001", "02@20 02@30 ", "complete", "device"))
        nw, = _need(self, "serial-plant-nowiden.txt")
        r2, = g0g.leg_rows(nw)
        self.assertEqual((r2["walk"], r2["extcaps"]), ("truncated", "none"), "the control: with the widening disabled the scenario reaches the case and says truncated")
        self.assertEqual(r2["reach"], "device")
        self.assertNotIn("P3G0H-SCENARIO: extension", nw, "no extension was asked for")

    def test_plant_the_pointer_in_bytes_reds_the_scenario_cell(self):
        s, m = _need(self, "serial-plant-xecpbytes.txt", "mmio-plant-xecpbytes.txt")
        bad = g0g.check_cell(s, m)
        self.assertTrue(any("walk" in b or "extcaps" in b for b in bad), bad)
        nw, nm = _need(self, "serial-plant-nowiden.txt", "mmio-plant-nowiden.txt")
        self.assertTrue(any("walk" in b or "extcaps" in b for b in g0g.check_cell(nw, nm)), "the no-widening control reds the checker too")
        honest, hm = _need(self, "serial-scen-nq35.txt", "mmio-scen-nq35.txt")
        self.assertEqual(g0g.check_cell(honest, hm), [])

    def test_the_real_box_boot_adds_no_refusal_line_beyond_the_one_it_always_had(self):
        s, = _need(self, "serial-box-both.txt")
        old = _cell("serial-box-both.txt", P3G0G_CELLS)
        self.assertIn("BOX-PCI: host-bridge=", s)
        refused = [ln for ln in s.splitlines() if ln.startswith("DEVMAP: refused:")]
        self.assertEqual(refused, ["DEVMAP: refused: range overlaps a different mapped range"])
        rows = g0g.leg_rows(s)
        self.assertEqual([d["reach"] for d in rows], ["device-0x1000"])
        self.assertEqual((rows[0]["hccparams1"], rows[0]["walk"]), ("0x00087001", "complete"))
        if old is not None:
            self.assertEqual([d for d in g0g.leg_rows(old)], rows, "the row equals the P3g0g box boot's")
        g0g.common_checks(self, s)

    def test_the_rec_cells_equal_the_p3g0g_rec_cells(self):
        for stem in ("rec-d0", "rec-n1"):
            s = _cell("serial-%s.txt" % stem)
            old = _cell("serial-%s.txt" % stem, P3G0G_CELLS)
            if s is None or old is None:
                self.skipTest("SKIP NO-CELLS: %s" % stem)
            self.assertEqual(scan_lines(s), scan_lines(old), stem)

    def test_the_row_kinds_listing_is_unchanged(self):
        p = os.path.join(EVID, "ROW-KINDS.txt")
        q = os.path.join(g0g.EVID, "ROW-KINDS.txt")
        if not (os.path.exists(p) and os.path.exists(q)):
            self.skipTest("SKIP NO-CELLS: ROW-KINDS.txt")
        kinds = lambda path: re.findall(r"^([a-z0-9-]+)\s+fields: (.*)$", _read(path), flags=re.M)
        self.assertEqual(kinds(p), kinds(q), "no kind added or removed and no field list moved: the kinds and their field orders equal P3g0g's listing")
        self.assertEqual(sorted(k for k, _ in kinds(p)), sorted(set(k for k, _ in kinds(p)) & set(g0c.ROW_KINDS)))

    def test_every_filed_serial_is_inside_the_row_bound_and_the_block_inside_24_by_150(self):
        seen = 0
        for fn in sorted(os.listdir(CELLS)) if os.path.isdir(CELLS) else []:
            if fn.startswith("serial-"):
                s = _read(os.path.join(CELLS, fn))
                g0g.common_checks(self, s)
                seen += 1
        if not seen:
            self.skipTest("SKIP NO-CELLS: no serial is filed in %s" % CELLS)


# ============================================================================================
# GUEST: FRESH BOOTS
# ============================================================================================
class TestGuestCells(g0g.TestGuestCells):
    """the P3g0g guest class, run on this tree (the default and the q35 cells: the unflagged shapes, the new code on the path but not taken), plus the scenario build."""

    def _boot_scenario(self, tag, flag):
        """a boot of the stick built with `flag` (build.sh turns its third argument into -D<flag>). The P2a helpers build ONCE per process and cache the body and the stick, so the
        caches are cleared before the flagged build (or the flag never reaches the build) and again after it (or a later plain boot would reuse the flagged image)."""
        import re as _re
        p2a = self.p2a
        orig = p2a._ssh
        caches = (p2a._BUILT, p2a._PROBETREE, p2a._SEGMENTS, p2a._PROBE_IMG)
        for c in caches:
            c.clear()
        p2a._SECOND_DISK_PATH = None      # the re-seeded work folder no longer holds the second disk the old path names

        def _ssh_fault(cmd, *a, **k):
            if "bash body/build.sh body" in cmd:
                cmd = _re.sub(r"(build\.sh body \S+) >", r"\1 '%s' >" % flag, cmd, count=1)
            return orig(cmd, *a, **k)
        p2a._ssh = _ssh_fault
        try:
            before = orig("pgrep -ax qemu-system-x86 | cut -c1-120; true", timeout=30).stdout.decode(errors="replace")
            try:
                return self._boot(tag)
            except AssertionError as e:
                tail = orig("ls -la --time-style=+%%T %s | tail -12; pgrep -ax qemu-system-x86 | cut -c1-120; tail -c 600 %s/serial-%s.txt 2>/dev/null; true" % (p2a._WD, p2a._WD, tag), timeout=30).stdout.decode(errors="replace")
                raise AssertionError("%s\nnested qemu before the boot: %r\nafter:\n%s" % (e, before, tail))
        finally:
            p2a._ssh = orig
            for c in caches:
                c.clear()
            p2a._SECOND_DISK_PATH = None

    def test_the_scenario_build_prints_the_default_cells_legsup_row_through_the_extension(self):
        s, m = self._boot_scenario("h-scen-d0", "SCENARIO_P3G0H_WINDOW_ONE_0X20")
        self.assertEqual(g0g.check_cell(s, m), [])
        r, = g0g.leg_rows(s)
        self.assertEqual((r["hccparams1"], r["extcaps"], r["walk"]), ("0x00087001", "02@20 02@30 ", "complete"))
        self.assertIn("P3G0H-SCENARIO: extension start=0x00000020 len=0x00003fe0", s)


if __name__ == "__main__":
    unittest.main()
