# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body's own four-level page tables, a region of its virtual space where a device's register window is mapped
# with the uncacheable attribute selected by a page-attribute table entry the body reads, a screen framebuffer
# mapped beside it, per-enclosure maps that share the kernel half). Builds and boots the body and the stick in
# the pinned lab guest's nested qemu only, never on real hardware; the one device it reads is the lab's
# emulated controller. NON-GOAL: no offensive capability. Validate by building and reading. Full declaration:
# SCOPE-STATEMENT.md.
"""C9-P3i acceptance — THE BODY MAPS A DEVICE WINDOW, UNCACHED, WHEREVER THE FIRMWARE PUT IT, BESIDE THE SCREEN
(planning/exec/C9-P3i-THE-BODY-MAPS-A-DEVICE-WINDOW-UNCACHED-WHEREVER-THE-FIRMWARE-PUT-IT.md, plan sha256
69e618a3...ab69c2; archi's rulings :6514, :6645, :6702, :6705, countersign :6708).

The body (src/awigos/body/vmm.c) keeps ONE fixed PML4 entry, DEVICE_MAP_PML4_INDEX, over a PDPT of its own (installed in
vmm_init, copied BY VALUE by vmm_map_new, compared by vmm_map_kernel_half_matches) and maps a device range there
with 4 KiB leaves whose attribute bits select an UNCACHEABLE entry of IA32_PAT as read at the call;
vmm_map_device returns the VIRTUAL ADDRESS. The screen's vmm_map_high_range stays byte-unchanged. The self-check
is a BUILD FLAG (-DP3I_DEVMAP_CHECK; either plant implies it), so the product build adds no boot line.

CLASSES
  TestDerivation        host: the pure PAT / leaf-bit / physical-width functions are compiled out of vmm.c (the
                        P3I-DERIVE span) with the host compiler and driven; two mutants of the span red it (L19).
  TestStaticShape       host: the region's constants, the init and copy lines, the matcher, the flag-built check
                        (absent from a product object, present with the flag), vmm_map_high_range's pinned text,
                        no caller outside the flag, the file and attested counts (A4).
  TestA2DeviceWindow    guest: the gop shape (screen at 0x80000000, controller at 0xc000000000) and the vga shape
                        (controller at 0xfebb0000): the check's lines, the capability dword 0x01000040, the leaf
                        bits and the framebuffer entry read through the qemu monitor alone.
  TestA2Plants          guest: each plant reds exactly its own verdicts, with the green control beside it.
  TestA3EveryMapSeesIt  guest: the per-enclosure checks of A3 (within the same boots) and the margin floor (A4).

CEILINGS (BUILD-PROMPT-STANDARD_v3, "A ceiling is derived from the last measured run"; kind clause): the check
build's FIRST boot on each shape was the WATCHED RUN under a PROVISIONAL ceiling (3 x C9-P3h0's Q2 seconds:
gop 135 s, vga 133 s); it measured gop 42.56 s and vga 45.23 s; x 2, next 10 s derives the ceilings below for every
repeat (planning/evidence/C9-P3i-.../A2-watched-runs.txt). A boot over its ceiling is a STOP, not a retry.

Usage (guest-driven, from the repo root):
    PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3i_the_body_maps_a_device_window -v
"""
import base64
import gzip
import hashlib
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
import body_boot_guard as bbg  # noqa: E402  one nested boot at a time, own pidfile, never a name kill
import test_c9_p2a_machine_shapes as p2a  # noqa: E402  the cells' command lines, verbatim

BODY = os.path.join(ROOT, "src", "awigos", "body")
VMM_C = os.path.join(BODY, "vmm.c")
BODY_H = os.path.join(BODY, "body.h")
KMAIN_C = os.path.join(BODY, "kmain.c")

_SSH = p2a._SSH
_WD = "<HOME>/p3i-scratch"    # this unit's OWN guest scratch tree; never another unit's
RUNMOD = p2a.RUNMOD
HALT = "BODY-HALT"

# DERIVED ceilings (watched runs: gop 42.56 s -> 85.12 -> 90; vga 45.23 s -> 90.46 -> 100)
CEILING = {"gop": 90, "vga": 100}
PROVISIONAL = {"gop": 135, "vga": 133}   # 3 x C9-P3h0 Q2 (44.83 s, 44.16 s): the watched run's ceiling, kept for the record

FB_ENTRY_CONTROL = 0x800000E3             # A0 (v): the framebuffer's page-directory entry on the gop shape, unedited tree
CAP_DWORD = 0x01000040                    # the lab controller's capability dword: CAPLENGTH 0x40, HCIVERSION 0x0100
PWT, PCD, PATB = 0x8, 0x10, 0x80
ADDR = 0x000FFFFFFFFFF000
MARGIN_FLOOR = 100000                     # plan stop (f)
# vmm_map_high_range's text at the base (bf0c305cb): the screen's path stays byte-unchanged
HIGH_RANGE_SHA256 = "d3bdf5a70724459a7ccfadf4197c0acf8bd5d165f34252bb1c452d2600638dbd"


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ============================================================================================
# HOST — THE PURE FUNCTIONS, COMPILED OUT OF vmm.c
# ============================================================================================

def derive_span(text):
    """The P3I-DERIVE span of vmm.c: the pure integer functions, nothing else."""
    i = text.index("/* P3I-DERIVE:BEGIN")
    j = text.index("/* P3I-DERIVE:END */")
    return text[i:j]


def pat_of(entries):
    """The 64-bit IA32_PAT value whose entry i (byte i, low first) is entries[i]."""
    return sum(e << (8 * i) for i, e in enumerate(entries))


# memory types: 00 UC, 01 WC, 04 WT, 05 WP, 06 WB, 07 UC-
PATS = [
    pat_of([6, 4, 7, 0, 6, 4, 7, 0]),     # the DEFAULT 0x0007040600070406: entry 3 uncacheable
    pat_of([6, 4, 7, 1, 6, 4, 7, 0]),     # entry 3 write-combining
    pat_of([6, 4, 7, 7, 6, 4, 7, 0]),     # entry 3 UC- (weak): not the type the law names
    pat_of([6, 4, 7, 4, 6, 4, 7, 0]),     # entry 3 write-through
    pat_of([0, 0, 0, 6, 0, 0, 0, 6]),     # entries 0-2 uncacheable never stand in for entry 3
    pat_of([6, 6, 6, 6, 6, 6, 6, 6]),     # all write-back
    pat_of([6, 6, 6, 0, 6, 6, 6, 6]),     # only entry 3 uncacheable
    0,                                     # all zero: entry 3 is uncacheable
]

_HARNESS = r'''
#include <stdint.h>
#include <stdio.h>
%s
int main(void) {
    uint64_t pats[] = { %s };
    for (unsigned i = 0; i < sizeof pats / sizeof pats[0]; i++) {
        printf("uc %%016llx %%016llx\n", (unsigned long long)pats[i], (unsigned long long)p3i_uc_leaf_bits(pats[i]));
    }
    for (unsigned k = 0; k < 8; k++) { printf("entry %%u %%02x\n", k, p3i_pat_entry(0x0807060504030201ull, k)); }
    printf("width %%u %%u %%u %%u\n", p3i_phys_width(0x80000008u, 0x3028u), p3i_phys_width(0x80000007u, 0x3028u),
           p3i_phys_width(0x8000000au, 0x34u), p3i_phys_width(0u, 0x28u));
    return 0;
}
'''

NOT_UC = 0xFFFFFFFFFFFFFFFF


def run_derive(span_text):
    """Compile the span with a harness on the host and return its parsed output, or raise on a compile failure."""
    d = tempfile.mkdtemp(prefix="p3i-derive-")
    try:
        c = os.path.join(d, "h.c")
        with open(c, "w") as f:
            f.write(_HARNESS % (span_text, ", ".join("0x%016xull" % p for p in PATS)))
        exe = os.path.join(d, "h")
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Werror", "-o", exe, c], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise AssertionError("derive span did not compile:\n" + r.stderr[-1500:])
        out = subprocess.run([exe], capture_output=True, text=True, timeout=30, check=True).stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)
    uc, ent, width = {}, {}, None
    for ln in out.splitlines():
        p = ln.split()
        if p[0] == "uc":
            uc[int(p[1], 16)] = int(p[2], 16)
        elif p[0] == "entry":
            ent[int(p[1])] = int(p[2], 16)
        elif p[0] == "width":
            width = tuple(int(x) for x in p[1:])
    return uc, ent, width


def derive_verdict(span_text):
    """(ok, why): the function outputs equal what the PAT format and the SDM's width rule require. The EXPECTED
    values are computed here from the format, never copied from the code under test."""
    uc, ent, width = run_derive(span_text)
    for p in PATS:
        want = (PWT | PCD) if ((p >> 24) & 0xFF) == 0x00 else NOT_UC
        if uc.get(p) != want:
            return False, "p3i_uc_leaf_bits(0x%016x) = %r, want 0x%x" % (p, uc.get(p), want)
    for k in range(8):
        if ent.get(k) != k + 1:
            return False, "p3i_pat_entry(0x0807060504030201, %d) = %r, want %d" % (k, ent.get(k), k + 1)
    if width != (0x28, 36, 0x34, 36):
        return False, "p3i_phys_width cases = %r, want (40, 36, 52, 36)" % (width,)
    return True, ""


class TestDerivation(unittest.TestCase):
    def test_the_real_span_derives_the_leaf_bits_from_the_pat_and_the_width_from_cpuid(self):
        ok, why = derive_verdict(derive_span(_read(VMM_C)))
        self.assertTrue(ok, why)

    def test_the_default_pat_selects_pwt_and_pcd_and_a_pat_without_an_uncacheable_entry_3_selects_nothing(self):
        uc, _, _ = run_derive(derive_span(_read(VMM_C)))
        self.assertEqual(PATS[0], 0x0007040600070406)                   # the default value, built from its entries
        self.assertEqual(uc[PATS[0]], PWT | PCD)                        # the default: entry 3 is UC
        self.assertEqual(uc[PATS[1]], NOT_UC)                           # entry 3 = write-combining
        self.assertEqual(uc[PATS[2]], NOT_UC)                           # entry 3 = UC- (weak): not the type the law names
        self.assertEqual(uc[PATS[3]], NOT_UC)                           # entry 3 = write-through
        self.assertEqual(uc[PATS[4]], NOT_UC)                           # entries 0-2 uncacheable never stand in for 3
        self.assertEqual(uc[PATS[5]], NOT_UC)                           # all write-back
        self.assertEqual(uc[PATS[6]], PWT | PCD)                        # only entry 3 uncacheable
        self.assertEqual(uc[0x0], PWT | PCD)                            # an all-zero PAT: entry 3 is UC

    def test_the_check_can_fail_two_mutants_of_the_span_red_it(self):
        real = derive_span(_read(VMM_C))
        m1 = real.replace("== 0x00u ?", "!= 0x00u ?")
        m2 = real.replace("p3i_pat_entry(pat, 3u) == 0x00u", "p3i_pat_entry(pat, 2u) == 0x00u")
        m3 = real.replace("return max_ext >= 0x80000008u ?", "return max_ext >= 0x80000000u ?")
        for name, m in (("inverted comparison", m1), ("wrong entry index", m2), ("width gate off by a leaf", m3)):
            self.assertNotEqual(m, real, "the mutant %r did not change the span" % name)
            ok, why = derive_verdict(m)
            self.assertFalse(ok, "mutant %r was not caught" % name)


# ============================================================================================
# HOST — THE SOURCE SHAPE
# ============================================================================================

def check_span(text):
    """vmm.c's flag-built self-check: from `#ifdef P3I_DEVMAP_CHECK` to its closing endif comment."""
    i = text.index("#ifdef P3I_DEVMAP_CHECK")
    j = text.index("#endif /* P3I_DEVMAP_CHECK */", i) + len("#endif /* P3I_DEVMAP_CHECK */")
    return text[i:j]


def high_range_text(text):
    i = text.index("int vmm_map_high_range(uint64_t phys, uint64_t len) {")
    return text[i:text.index("\n}\n", i) + 3]


_CFLAGS = ["-m64", "-mno-red-zone", "-mno-mmx", "-mno-sse", "-mno-sse2", "-ffreestanding", "-fno-pie",
           "-fno-stack-protector", "-nostdlib", "-Wall", "-Wextra", "-Werror", "-O2", "-std=gnu11", "-I" + BODY]


def host_object_symbols(*defs):
    """Compile vmm.c with the host's own compiler (the body's flags) and return the defined global symbols."""
    d = tempfile.mkdtemp(prefix="p3i-obj-")
    try:
        o = os.path.join(d, "vmm.o")
        r = subprocess.run(["gcc"] + _CFLAGS + ["-D" + x for x in defs] + ["-c", VMM_C, "-o", o],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise AssertionError("vmm.c did not compile (%s):\n%s" % (defs, r.stderr[-1500:]))
        nm = subprocess.run(["nm", "--defined-only", o], capture_output=True, text=True, timeout=30, check=True).stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return {ln.split()[-1] for ln in nm.splitlines() if ln.strip()}


def _no_comments(text):
    return re.sub(r"/\*.*?\*/", "", text, flags=re.S)


def vmx_device_map_verdict(text):
    """RE-MINT 1 of C9-P3k (A4b), RE-POINTED BY C9-P3m4d (RE-MINT 2, archi :7570 and :7572; the C9-P3k and C9-P3m4b form): vmx.c is the device map's first consumer. It may hold EXACTLY TWO lexical calls of `vmm_map_device(`, each
    with `DEV_UC` as its third argument: ONE inside a `C9-P3k BEGIN .. C9-P3k END` region (pcx_reach: the box's one page of a presented function's BAR 0), and ONE inside a `C9-P3m4d BEGIN .. C9-P3m4d END` region AND inside the ONE verdict function
    `p3m4d_table_map` (the page that holds MSI-X table entry 0, made only when the service is armed). It may reach a device by no other function (vmm_map_high_range, vmm_map(, a phys_to_virt of a bar or mmio address: a write-back
    reach); and it names neither DEVICE_MAP_PML4_INDEX nor P3I. A third call, a call outside its region, the new call outside its function, a call without DEV_UC, a missing call, all red it."""
    # RE-POINTED BY AWIG-SH1 K11 (mgr's word, a mechanical re-point; the property stays): vmx.c's device mappings are exactly the two below PLUS the one page map of the K11 walk, which is allowed ONLY as the one line
    # marked `sh1_k11` that defines `pcx_k11_map` with the arguments `phys, 0x1000ull, DEV_UC` (a page of the controller's BAR, mapped by its own call). A marked line of any other form, a second marked line,
    # and every further call, marked or not, still red it. The two calls are then judged on the text without that one line, exactly as before.
    marked = [ln for ln in text.splitlines() if re.search(r"\bvmm_map_device\s*\(", _no_comments(ln)) and re.search(r"\bsh1_k11\b", ln) and not ln.lstrip().startswith(("*", "/*"))]
    if marked:
        if len(marked) != 1:
            return False, "vmx.c holds %d marked calls of vmm_map_device(, expected one" % len(marked)
        if not re.fullmatch(r"static uint64_t pcx_k11_map\(uint64_t phys\) \{ return vmm_map_device\(phys, 0x1000ull, DEV_UC\); \}\s*/\* sh1_k11 \*/", marked[0].strip()):
            return False, "the marked call of vmm_map_device( is not the K11 walk's one page map (phys, 0x1000ull, DEV_UC)"
        text = "\n".join(ln for ln in text.splitlines() if ln != marked[0])
    code = _no_comments(text)
    calls = re.findall(r"\bvmm_map_device\s*\(([^;]*?)\)\s*;", code)
    n = len(re.findall(r"\bvmm_map_device\s*\(", code))
    if n != 2 or len(calls) != 2:
        return False, "vmx.c holds %d calls of vmm_map_device(, expected exactly two" % n
    k3 = "\n".join(re.findall(r"C9-P3k BEGIN.*?C9-P3k END", text, flags=re.S))
    if len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(k3))) != 1:
        return False, "the pcx_reach call of vmm_map_device( is not alone inside a C9-P3k BEGIN .. END region"
    k4 = "\n".join(re.findall(r"C9-P3m4d BEGIN.*?C9-P3m4d END", text, flags=re.S))
    if len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(k4))) != 1:
        return False, "the table-page call of vmm_map_device( is not alone inside a C9-P3m4d BEGIN .. END region"
    fi = re.search(r"^static uint64_t p3m4d_table_map\(uint64_t phys\) \{", text, flags=re.M)
    if not fi:
        return False, "p3m4d_table_map is not there"
    fe = text.find("\n}\n", fi.start())
    if len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(text[fi.start():fe]))) != 1:
        return False, "p3m4d_table_map does not hold exactly one call"
    for c in calls:
        args = [a.strip() for a in c.split(",")]
        if len(args) != 3 or args[2] != "DEV_UC":
            return False, "a call's third argument is %r, expected DEV_UC" % (args[2:] or None)
    for tok in ("vmm_map_high_range", "vmm_map("):
        if tok in code:
            return False, "vmx.c reaches a device by %s" % tok
    for m in re.finditer(r"phys_to_virt\s*\(([^)]*)\)", code):
        if re.search(r"bar|mmio", m.group(1), re.I):
            return False, "vmx.c reaches a bar or mmio address by a write-back phys_to_virt(%s)" % m.group(1)
    for tok in ("DEVICE_MAP_PML4_INDEX", "P3I"):
        if tok in text:
            return False, "vmx.c names %s" % tok
    return True, "ok"


def diskcheck_device_map_verdict(text):
    """RE-MINT 2 of C9-P3g0g (archi :7406; the C9-P3k form above): diskcheck.c is the device map's SECOND consumer. It may hold EXACTLY TWO lexical calls of `vmm_map_device(`, both inside the
    `C9-P3g0c BEGIN .. C9-P3g0c END` marked region, each with `DEV_UC` as its third argument: ONE in the function `pg_mmio_reach` (the product path: the scan's reach of a translation unit's page and
    of an xHCI's registers, by loads) and ONE under the build flag `SCENARIO_P3G0G_BOX_HELD_FIRST_PAGE` (the lab's stand-in for the body's own box, which maps the controller's first page before the
    scan). A third call, a call outside the region, a call without DEV_UC, a call outside the function or the flag it is named for, all red it. What it guarantees with vmx.c's verdict: a successful
    map prints no line, and the one line a REFUSED map prints (`DEVMAP: refused`) can come only from these two named places."""
    code = _no_comments(text)
    n = len(re.findall(r"\bvmm_map_device\s*\(", code))
    calls = re.findall(r"\bvmm_map_device\s*\(([^;]*?)\)\s*;", code)
    if n != 2 or len(calls) != 2:
        return False, "diskcheck.c holds %d calls of vmm_map_device(, expected exactly two" % n
    b, e = text.find("C9-P3g0c BEGIN"), text.find("C9-P3g0c END")
    if b < 0 or e < b:
        return False, "the C9-P3g0c marked region is not there"
    if len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(text[b:e]))) != 2:
        return False, "a call of vmm_map_device( is outside the C9-P3g0c BEGIN .. END region"
    for c in calls:
        args = [a.strip() for a in c.split(",")]
        if len(args) != 3 or args[2] != "DEV_UC":
            return False, "a call's third argument is %r, expected DEV_UC" % (args[2:] or None)
    fi = re.search(r"^static int pg_mmio_reach\(", text, flags=re.M)
    if not fi:
        return False, "pg_mmio_reach is not there"
    fe = text.find("\n}\n", fi.start())
    if len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(text[fi.start():fe]))) != 1:
        return False, "pg_mmio_reach does not hold exactly one call"
    m = re.search(r"#ifdef SCENARIO_P3G0G_BOX_HELD_FIRST_PAGE\n(.*?)#endif", text, flags=re.S)
    if not m or len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(m.group(1)))) != 1:
        return False, "the other call is not alone under #ifdef SCENARIO_P3G0G_BOX_HELD_FIRST_PAGE"
    return True, "ok"


def idt_device_map_verdict(text):
    """C9-P3m4b (archi :7491, ruling two; the C9-P3k and C9-P3g0g form, its THIRD application): idt.c is the device map's THIRD consumer. It may hold EXACTLY ONE lexical call of `vmm_map_device(`, inside a
    `C9-P3m4b BEGIN .. C9-P3m4b END` marked region, inside the ONE verdict function `p3m4b_lapic_verdict`, with `DEV_UC` as its third argument; it may reach a device by no other function
    (vmm_map_high_range, vmm_map(), and it names neither DEVICE_MAP_PML4_INDEX nor P3I. A second call, a call outside the region, a call outside the function, a call without DEV_UC, all red it.
    What it guarantees with the other verdicts: a successful map prints no line, and the one line a REFUSED map prints (`DEVMAP: refused`) can come only from these named places."""
    code = _no_comments(text)
    n = len(re.findall(r"\bvmm_map_device\s*\(", code))
    calls = re.findall(r"\bvmm_map_device\s*\(([^;]*?)\)\s*;", code)
    if n != 1 or len(calls) != 1:
        return False, "idt.c holds %d calls of vmm_map_device(, expected exactly one" % n
    inside = "\n".join(re.findall(r"C9-P3m4b BEGIN.*?C9-P3m4b END", text, flags=re.S))
    if len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(inside))) != 1:
        return False, "the one call of vmm_map_device( is outside a C9-P3m4b BEGIN .. END region"
    args = [a.strip() for a in calls[0].split(",")]
    if len(args) != 3 or args[2] != "DEV_UC":
        return False, "the call's third argument is %r, expected DEV_UC" % (args[2:] or None)
    fi = re.search(r"^uint32_t p3m4b_lapic_verdict\(void\) \{", text, flags=re.M)
    if not fi:
        return False, "p3m4b_lapic_verdict is not there"
    fe = text.find("\n}\n", fi.start())
    if len(re.findall(r"\bvmm_map_device\s*\(", _no_comments(text[fi.start():fe]))) != 1:
        return False, "p3m4b_lapic_verdict does not hold exactly one call"
    for tok in ("vmm_map_high_range", "vmm_map("):
        if tok in code:
            return False, "idt.c reaches a device by %s" % tok
    for tok in ("DEVICE_MAP_PML4_INDEX", "P3I"):
        if tok in text:
            return False, "idt.c names %s" % tok
    return True, "ok"


class TestStaticShape(unittest.TestCase):
    def test_the_region_constants_in_body_h(self):
        h = _read(BODY_H)
        m = re.search(r"#define DEVICE_MAP_PML4_INDEX (\d+)", h)
        self.assertTrue(m, "DEVICE_MAP_PML4_INDEX is not defined in body.h")
        idx = int(m.group(1))
        self.assertEqual(idx, 257, "the next PML4 entry above the direct map's 256")
        self.assertIn("DEV_BASE   (0xffff000000000000ull | ((uint64_t)DEVICE_MAP_PML4_INDEX << 39))", h)
        base = 0xffff000000000000 | (idx << 39)
        self.assertEqual(base, 0xffff808000000000)
        self.assertEqual((base >> 39) & 0x1FF, idx, "DEV_BASE lands in the entry named")
        self.assertIn("#define DEV_UC     1", h)
        self.assertIn("uint64_t vmm_map_device(uint64_t phys, uint64_t len, int attr);", h)
        self.assertIn("DIRECT_MAP_BASE  0xffff800000000000ull", h)    # the direct map's own entry untouched (256)

    def test_the_entry_is_installed_in_vmm_init_before_cr3_and_copied_and_compared(self):
        v = _read(VMM_C)
        init = v[v.index("void vmm_init(void) {"):v.index("int vmm_map_high_range")]
        self.assertIn("pml4[DEVICE_MAP_PML4_INDEX] = ((uint64_t)(uintptr_t)&pdpt_dev[0]) | PAGE_PRESENT | PAGE_RW;", init)
        self.assertLess(init.index("pml4[DEVICE_MAP_PML4_INDEX]"), init.index("mov %0, %%cr3"),
                        "the device entry must exist before the body's own PML4 is loaded (before any map is made)")
        new = v[v.index("uint64_t vmm_map_new(void) {"):v.index("void vmm_switch(")]
        self.assertIn("np[DEVICE_MAP_PML4_INDEX] = pml4[DEVICE_MAP_PML4_INDEX];", new)
        self.assertIn("#ifndef PLANT_P3I_PML4_NOT_COPIED", new)
        match = v[v.index("int vmm_map_kernel_half_matches"):]
        self.assertIn("root[DEVICE_MAP_PML4_INDEX] != pml4[DEVICE_MAP_PML4_INDEX]", match)
        self.assertIn("root[DIRECT_MAP_PML4_INDEX] != pml4[DIRECT_MAP_PML4_INDEX]", match, "the direct map's entry is still compared")

    def test_vmm_init_takes_no_frame_from_the_allocator(self):
        # A0 (iv) FINDING, as a regression: pmm_alloc returns the LOWEST free frame, which on a -kernel/-initrd boot is
        # the frame the loader's module descriptors stand on; a frame zeroed there at vmm_init empties the module list
        # (P3e/P3f booted with 'MODULE: count=1 phys=0 len=0', 'BOX: none'). The device region's PDPT is a static page.
        v = _read(VMM_C)
        init = v[v.index("void vmm_init(void) {"):v.index("int vmm_map_high_range")]
        self.assertNotIn("pmm_alloc", init)
        self.assertIn("static uint64_t pdpt_dev[512] __attribute__((aligned(4096)));", v)

    def test_the_screens_vmm_map_high_range_is_byte_unchanged(self):
        t = high_range_text(_read(VMM_C))
        self.assertEqual(hashlib.sha256(t.encode()).hexdigest(), HIGH_RANGE_SHA256)
        self.assertEqual(len(t.splitlines()), 21)

    def test_the_check_is_a_build_flag_absent_from_the_product_object(self):
        prod = host_object_symbols()
        self.assertIn("vmm_map_device", prod)
        self.assertNotIn("p3i_devmap_check", prod, "the self-check is linked into the PRODUCT build")
        for d in (["P3I_DEVMAP_CHECK"], ["PLANT_P3I_NO_PWT_PCD"], ["PLANT_P3I_PML4_NOT_COPIED"]):
            self.assertIn("p3i_devmap_check", host_object_symbols(*d), "the flag %s does not build the check" % d[0])

    def test_the_plants_imply_the_check_flag_in_body_h(self):
        h = _read(BODY_H)
        self.assertIn("#if defined(PLANT_P3I_NO_PWT_PCD) || defined(PLANT_P3I_PML4_NOT_COPIED)", h)
        self.assertIn("#define P3I_DEVMAP_CHECK", h)

    def test_nothing_calls_vmm_map_device_outside_the_check_so_the_product_boot_adds_no_line(self):
        v = _read(VMM_C)
        stripped = v.replace(check_span(v), "")
        for name in sorted(os.listdir(BODY)):
            if not name.endswith((".c", ".S", ".h")):
                continue
            text = stripped if name == "vmm.c" else _read(os.path.join(BODY, name))
            if name == "vmx.c":
                # RE-POINTED BY C9-P3k (A4b): vmx.c holds exactly one call, inside a marked C9-P3k region, with DEV_UC; see vmx_device_map_verdict
                self.assertEqual(vmx_device_map_verdict(text), (True, "ok"))
                continue
            if name == "diskcheck.c":
                # RE-POINTED BY C9-P3g0g (RE-MINT 2, archi :7406): diskcheck.c holds exactly two calls, both inside the C9-P3g0c marked region with DEV_UC, one in pg_mmio_reach and one under
                # SCENARIO_P3G0G_BOX_HELD_FIRST_PAGE; the product boot adds no line on SUCCESS and one `DEVMAP: refused` line only on a refused overlap (a box boot, the unit's real-box cell shows it)
                self.assertEqual(diskcheck_device_map_verdict(text), (True, "ok"))
                continue
            if name == "idt.c":
                # RE-POINTED BY C9-P3m4b (archi :7491, ruling two): idt.c holds exactly one call, in the verdict function p3m4b_lapic_verdict, inside a marked C9-P3m4b region, with DEV_UC; the
                # product boot adds no line on SUCCESS (see idt_device_map_verdict)
                self.assertEqual(idt_device_map_verdict(text), (True, "ok"))
                continue
            calls = [ln for ln in text.splitlines()
                     if "vmm_map_device(" in ln and not ln.lstrip().startswith(("uint64_t vmm_map_device", "/*", "*"))
                     and "uint64_t vmm_map_device(uint64_t phys" not in ln]
            self.assertEqual(calls, [], "%s calls vmm_map_device outside the flag-built check: %r" % (name, calls))

    def test_kmain_carries_exactly_the_flag_built_call(self):
        k = _read(KMAIN_C).splitlines()
        hits = [i for i, ln in enumerate(k) if "P3I" in ln or "p3i_" in ln]
        self.assertEqual(len(hits), 2, [k[i] for i in hits])
        self.assertEqual(k[hits[0]].strip(), "#ifdef P3I_DEVMAP_CHECK")
        self.assertTrue(k[hits[1]].strip().startswith("p3i_devmap_check();"))
        self.assertEqual(hits[1], hits[0] + 1)
        self.assertEqual(k[hits[1] + 1].strip(), "#endif")
        self.assertIn('serial_puts("VMM: paging enabled\\n");', k[hits[0] - 1])

    def test_the_vmx_consumer_rule_holds_and_each_planted_breach_reds_beside_its_green_control(self):
        text = _read(os.path.join(BODY, "vmx.c"))
        self.assertEqual(vmx_device_map_verdict(text), (True, "ok"))                       # the control
        call = "x->va = vmm_map_device(x->bar, 0x1000ull, DEV_UC);"
        tcall = "return vmm_map_device(phys, 0x1000ull, DEV_UC);"
        kcall = "static uint64_t pcx_k11_map(uint64_t phys) { return vmm_map_device(phys, 0x1000ull, DEV_UC); }   /* sh1_k11 */"
        self.assertEqual(text.count(kcall), 1, "the K11 walk's one page map, as the one marked line")
        tk = text                                                                          # the tree's text with the K11 line: the plants of the K11 call break it
        text = tk.replace(kcall, "")                                                       # the earlier plants break the two calls as before, on the text without the K11 line (its own call text is the same as the table-page call's)
        self.assertEqual(text.count(call), 1)
        self.assertEqual(text.count(tcall), 1)
        self.assertEqual(vmx_device_map_verdict(text), (True, "ok"), "without the K11 line the two calls are green as before")
        pl = {
            # AWIG-SH1 K11: one plant for each way the marked call can be broken beside its green control (the control is the tree's own text above)
            "a third unmarked call": tk.replace(kcall, kcall + "\nstatic uint64_t zz(uint64_t b) { return vmm_map_device(b, 0x1000ull, DEV_UC); }"),
            "the marked call with another memory type": tk.replace(kcall, kcall.replace("DEV_UC", "0")),
            "the marked call with another length": tk.replace(kcall, kcall.replace("0x1000ull", "0x2000ull")),
            "a fourth call, marked": tk.replace(kcall, kcall + "\nstatic uint64_t zz(uint64_t b) { return vmm_map_device(b, 0x1000ull, DEV_UC); }   /* sh1_k11 */"),
            "a marked call in another function": tk.replace(kcall, kcall.replace("pcx_k11_map", "pcx_k11_zz")),
            "the K11 call unmarked beside the two": tk.replace(kcall, kcall.replace("   /* sh1_k11 */", "")),
            "a second call, inside the region": text.replace(call, call + "\n    x->va = vmm_map_device(x->bar, 0x2000ull, DEV_UC);"),
            "a second call, outside the region": text + "\nstatic void zz(void) { (void)vmm_map_device(0x1000ull, 1, DEV_UC); }\n",
            "the one call moved outside the region": text.replace(call, "x->va = 0;").replace("void box_run(void) {",
                "static void zz(uint64_t b) { (void)vmm_map_device(b, 0x1000ull, DEV_UC); }\nvoid box_run(void) {", 1),
            "the third argument is not DEV_UC": text.replace(call, "x->va = vmm_map_device(x->bar, 0x1000ull, 0);"),
            "a device mapping by vmm_map_high_range": text.replace(call, call + "\n    (void)vmm_map_high_range(x->bar, 0x1000ull);"),
            "a device mapping by vmm_map_high_range instead of the one call": text.replace(call, "x->va = (uint64_t)vmm_map_high_range(x->bar, 0x1000ull);"),
            "a write-back reach of the bar": text.replace(call, call + "\n    volatile uint32_t *wb = (volatile uint32_t *)phys_to_virt(x->bar);"),
            "the name DEVICE_MAP_PML4_INDEX": text.replace(call, call + "\n    /* DEVICE_MAP_PML4_INDEX */ uint64_t k = DEVICE_MAP_PML4_INDEX;"),
            "the name P3I": text.replace(call, call + "\n    /* P3I */"),
            # C9-P3m4d: one plant for each way the NEW call can be broken
            "the table-page call is missing": text.replace(tcall, "return 0;"),
            "a third call, inside the C9-P3m4d region and the function": text.replace(tcall, tcall + "\n    (void)vmm_map_device(phys + 0x1000ull, 0x1000ull, DEV_UC);"),
            "the table-page call moved outside its region": text.replace(tcall, "return 0;").replace("void box_run(void) {",
                "static uint64_t zz(uint64_t b) { return vmm_map_device(b, 0x1000ull, DEV_UC); }\nvoid box_run(void) {", 1),
            "the table-page call moved to another function inside the region": text.replace(tcall, "return 0;").replace("static void p3m4d_bdf(const struct p3m4d_fn *f) {",
                "static uint64_t zz(uint64_t b) { return vmm_map_device(b, 0x1000ull, DEV_UC); }\nstatic void p3m4d_bdf(const struct p3m4d_fn *f) {", 1),
            "the table-page call's third argument is not DEV_UC": text.replace(tcall, "return vmm_map_device(phys, 0x1000ull, 0);"),
            "a device mapping by vmm_map_high_range beside the new call": text.replace(tcall, tcall + "\n    (void)vmm_map_high_range(phys, 0x1000ull);"),
        }
        for name, bad in pl.items():
            self.assertNotEqual(bad, text, name)
            self.assertNotEqual(bad, tk, name)
            ok, why = vmx_device_map_verdict(bad)
            self.assertFalse(ok, "not red: " + name)
        # the controls stay green when a comment merely names the function or the old guard's words
        self.assertEqual(vmx_device_map_verdict(text.replace(call, call + "\n    /* vmm_map_device( is only called above */")), (True, "ok"))

    def test_the_diskcheck_consumer_rule_holds_and_each_planted_breach_reds_beside_its_green_control(self):
        text = _read(os.path.join(BODY, "diskcheck.c"))
        self.assertEqual(diskcheck_device_map_verdict(text), (True, "ok"))                 # the control
        call = "uint64_t v = vmm_map_device(phys, len, DEV_UC);"
        scen = "(void)vmm_map_device(base, 0x1000ull, DEV_UC);"
        self.assertEqual(text.count(call), 1)
        self.assertEqual(text.count(scen), 1)
        pl = {
            "a third call, inside the region": text.replace(call, call + "\n    (void)vmm_map_device(phys, len, DEV_UC);"),
            "a third call, outside the region": text + "\nstatic void zz(void) { (void)vmm_map_device(0x1000ull, 1, DEV_UC); }\n",
            "the product call moved outside the region": text.replace(call, "uint64_t v = 0;").replace("/* C9-P3g0c END */",
                "/* C9-P3g0c END */\nstatic void zz(uint64_t b) { (void)vmm_map_device(b, 0x1000ull, DEV_UC); }", 1),
            "the third argument is not DEV_UC (the product call)": text.replace(call, "uint64_t v = vmm_map_device(phys, len, 0);"),
            "the third argument is not DEV_UC (the scenario call)": text.replace(scen, "(void)vmm_map_device(base, 0x1000ull, 0);"),
            "the scenario call is not under its flag": text.replace("#ifdef SCENARIO_P3G0G_BOX_HELD_FIRST_PAGE", "#if 1"),
            "the product call is not in pg_mmio_reach": text.replace(call, "uint64_t v = 0;").replace("static void pg_dmar_status(void) {",
                "static void zz(uint64_t b) { (void)vmm_map_device(b, 0x1000ull, DEV_UC); }\nstatic void pg_dmar_status(void) {", 1),
        }
        for name, bad in pl.items():
            self.assertNotEqual(bad, text, name)
            ok, why = diskcheck_device_map_verdict(bad)
            self.assertFalse(ok, "not red: " + name)
        # the controls stay green when a comment or a string merely names the function
        self.assertEqual(diskcheck_device_map_verdict(text.replace(call, call + "\n    /* vmm_map_device( is only called above and under the flag */")), (True, "ok"))
        self.assertIn("refused-by-vmm_map_device-see-the-DEVMAP-line", text)

    def test_the_idt_consumer_rule_holds_and_each_planted_breach_reds_beside_its_green_control(self):
        """C9-P3m4b (archi :7491 ruling two): one plant for each way the verdict can be broken, beside its green control."""
        text = _read(os.path.join(BODY, "idt.c"))
        self.assertEqual(idt_device_map_verdict(text), (True, "ok"))                       # the control
        call = "uint64_t va = vmm_map_device(base & 0xFFFFFFFFFF000ull, 0x1000ull, DEV_UC);"
        self.assertEqual(text.count(call), 1)
        pl = {
            "a second call, inside the region and the function": text.replace(call, call + "\n            (void)vmm_map_device(base, 0x1000ull, DEV_UC);"),
            "a second call, outside the region": text + "\nstatic void zz(void) { (void)vmm_map_device(0x1000ull, 1, DEV_UC); }\n",
            "the call moved outside the region": text.replace(call, "uint64_t va = 0;").replace("void isr_dispatch(struct isr_frame *f) {",
                "static void zz(uint64_t b) { (void)vmm_map_device(b, 0x1000ull, DEV_UC); }\nvoid isr_dispatch(struct isr_frame *f) {", 1),
            "the call moved to another function inside the region": text.replace(call, "uint64_t va = 0;").replace("static void p3m4b_eoi(void) {",
                "static void p3m4b_eoi(void) {\n    (void)vmm_map_device(0xfee00000ull, 0x1000ull, DEV_UC);", 1),
            "the third argument is not DEV_UC": text.replace(call, "uint64_t va = vmm_map_device(base & 0xFFFFFFFFFF000ull, 0x1000ull, 0);"),
            "a device mapping by vmm_map_high_range": text.replace(call, call + "\n            (void)vmm_map_high_range(base, 0x1000ull);"),
            "the name DEVICE_MAP_PML4_INDEX": text.replace(call, call + "\n            /* DEVICE_MAP_PML4_INDEX */ uint64_t k = DEVICE_MAP_PML4_INDEX;"),
            "the name P3I": text.replace(call, call + "\n            /* P3I */"),
            "no call at all": text.replace(call, "uint64_t va = 0;"),
        }
        for name, bad in pl.items():
            self.assertNotEqual(bad, text, name)
            ok, why = idt_device_map_verdict(bad)
            self.assertFalse(ok, "not red: " + name)
        # the controls stay green when a comment merely names the function
        self.assertEqual(idt_device_map_verdict(text.replace(call, call + "\n            /* vmm_map_device( is only called above */")), (True, "ok"))


    def test_the_fence_files_not_touched(self):
        # console.c, idt.c and vmx.c are other units' fences: nothing of this unit's names appears in them
        for name in ("console.c", "idt.c", "vmx.c"):
            t = _read(os.path.join(BODY, name))
            if name == "vmx.c":
                # RE-POINTED BY C9-P3k (A4b): vmx.c is the device map's first consumer; the same verdict, not a name ban
                self.assertEqual(vmx_device_map_verdict(t), (True, "ok"))
                continue
            if name == "idt.c":
                # RE-POINTED BY C9-P3m4b (archi :7491, ruling two): idt.c is the device map's third consumer; the same verdict, not a name ban
                self.assertEqual(idt_device_map_verdict(t), (True, "ok"))
                continue
            for tok in ("vmm_map_device", "DEVICE_MAP_PML4_INDEX", "DEV_UC", "P3I"):
                self.assertNotIn(tok, t, "%s names %s" % (name, tok))
        self.assertIn("vmm_map_high_range(g_fb_phys, g_fb_len)", _read(os.path.join(BODY, "console.c")))


# ============================================================================================
# THE CHECK'S OUTPUT, PARSED (host-testable on planted serials)
# ============================================================================================

_VERDICT = re.compile(r"^DEVMAP-CHECK (\S+): (PASS|FAIL)$", re.M)
_KV = re.compile(r"(\w+)=0x([0-9a-f]+)")


def verdicts(serial):
    return {n: v for n, v in _VERDICT.findall(serial.replace("\r", ""))}


def check_line(serial, head):
    """{key: int} of the first DEVMAP-CHECK line that starts with `head` and carries key=0x.. pairs."""
    for ln in serial.replace("\r", "").split("\n"):
        if ln.startswith("DEVMAP-CHECK " + head + " ") or ln.startswith("DEVMAP-CHECK " + head + "\t"):
            return {k: int(v, 16) for k, v in _KV.findall(ln)}
    return {}


ALL_NAMES = ("map-xhci", "capability", "leaf-bits", "repeat-same-va", "refuse-overlap", "refuse-len0", "refuse-wrap",
             "refuse-past-width", "refuse-under-cap", "maps-entry-equal", "maps-kernel-half", "maps-dword",
             "map-vga-bar2", "ALL")


def planted_serial(failing=()):
    lines = ["DEVMAP-CHECK pat IA32_PAT=0x0007040600070406 entry3=0x0000000000000000 physbits=0x0000000000000028"]
    lines += ["DEVMAP-CHECK %s: %s" % (n, "FAIL" if (n in failing or (n == "ALL" and failing)) else "PASS") for n in ALL_NAMES]
    return "\n".join(lines) + "\n"


class TestBootFunctionRendersWithoutHostMemory(unittest.TestCase):
    def test_boot_itself_does_not_wait_on_the_hosts_free_memory(self):
        # the boot guard renders _boot's commands with time.sleep stubbed; a host-memory wait inside it would raise on a
        # loaded host and render nothing (seen in the first closing sweep: "no boot command rendered"). The wait is the
        # callers' step: every caller of _boot waits first.
        import inspect
        body = inspect.getsource(_boot)
        self.assertNotIn("_await_host_memory()", body.split('"""')[2])
        src = inspect.getsource(sys.modules[__name__])
        for caller in ("\ndef check_boot(", "\n    def test_the_module_descriptors_are_intact_after_vmm_init("):
            seg = src[src.index(caller) + 1:]
            seg = seg[:seg.index(" _boot(")]
            self.assertIn("_await_host_memory()", seg, caller)


class TestParserCanFail(unittest.TestCase):
    def test_a_green_serial_parses_green_and_a_planted_failure_parses_red(self):
        g = verdicts(planted_serial())
        self.assertEqual(sorted(g), sorted(ALL_NAMES))
        self.assertTrue(all(v == "PASS" for v in g.values()))
        r = verdicts(planted_serial(("leaf-bits",)))
        self.assertEqual(r["leaf-bits"], "FAIL")
        self.assertEqual(r["ALL"], "FAIL")
        self.assertEqual(r["capability"], "PASS")

    def test_the_kv_reader_reads_hex_pairs(self):
        s = "DEVMAP-CHECK capability dword=0x0000000001000040 want=0x0000000001000040\n"
        self.assertEqual(check_line(s, "capability"), {"dword": CAP_DWORD, "want": CAP_DWORD})


# ============================================================================================
# THE GUEST — seed, builds, boots (one nested boot at a time, under the guest lock, own pidfile)
# ============================================================================================

def _guest_reachable():
    return p2a._guest_reachable()


def _require_guest():
    if os.environ.get("AWIGOS_GUEST_BLOCKED") or not _guest_reachable():
        raise unittest.SkipTest(
            "SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")


def _ssh(cmd, timeout=120, data=None, check=False):
    return subprocess.run(_SSH + [cmd], input=data, capture_output=True, timeout=timeout, check=check)


_DONE = {}


def _seed():
    """post/ = this working tree (src, tests, tools/probe) in the guest's own scratch folder."""
    if "seed" in _DONE:
        return
    post = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "src", "tests", "tools/probe"],
                          capture_output=True, timeout=180, check=True).stdout
    r = _ssh("%s; rm -rf %s && mkdir -p %s/post && tar -xzf - -C %s/post"
             % (bbg.kill_own_under(_WD), _WD, _WD, _WD), timeout=300, data=post)
    assert r.returncode == 0, "guest seed failed: " + r.stderr.decode(errors="replace")
    _DONE["seed"] = True


def _build(fault=""):
    """The stick's body (LEDGER=1, as C9-P2a/P2b) with `fault` as build.sh's third argument (-D<fault>)."""
    key = ("build", fault)
    if key in _DONE:
        return _DONE[key]
    _seed()
    out = "%s/post/out-ledger%s" % (_WD, ("-" + fault) if fault else "")
    r = _ssh("cd %s/post/src/awigos && LEDGER=1 bash body/build.sh body %s %s > %s.log 2>&1" % (_WD, out, fault, out), timeout=900)
    if r.returncode != 0:
        tail = _ssh("tail -40 %s.log" % out, timeout=30).stdout.decode(errors="replace")
        raise AssertionError("guest build (%s) failed:\n%s" % (fault, tail))
    _DONE[key] = out
    return out


def _stick(fault=""):
    """probe.img for the tree: the ledger body, the probe tree, the carried segment, then mkprobe.sh."""
    key = ("stick", fault)
    if key in _DONE:
        return _DONE[key]
    out = _build(fault)
    t = "%s/post" % _WD
    tag = "a"
    tree_img = "%s/probetree-%s.img" % (out, tag)
    seg = "%s/probeseg-%s.img" % (out, tag)
    r = _ssh("cd %s && AWIGOS_PROBETREE=1 AWIGOS_RUNMOD=%s PYTHONPATH=src python3 src/awigos/body/mkdisk.py %s && "
             "PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s && "
             "cp %s %s/probetree.img && cp %s %s/probeseg.img"
             % (t, RUNMOD, tree_img, seg, out, out, tree_img, tree_img, out, seg, out), timeout=600)
    assert r.returncode == 0, "probetree/mkseg failed: " + (r.stdout + r.stderr).decode(errors="replace")[-2000:]
    probe = "%s/probe%s-%s.img" % (_WD, ("-" + fault) if fault else "", tag)
    r = _ssh("bash %s/tools/probe/mkprobe.sh %s %s/mkprobe-work-%s %s" % (t, out, _WD, fault or "product", probe), timeout=600)
    assert r.returncode == 0, "mkprobe.sh failed:\n" + (r.stdout + r.stderr).decode(errors="replace")[-3000:]
    _DONE[key] = probe
    return probe


def _second():
    path = "%s/second.img" % _WD
    _ssh("test -s %s || dd if=/dev/urandom of=%s bs=1M count=5 2>/dev/null" % (path, path), timeout=60, check=True)
    return path


# The guest-side driver: waits for the boot's own pidfile, times it from that moment to the marker, and answers one
# JSON line (after the marker it reads the monitor's `final` commands).
_DRIVER = r'''
import json, os, socket, sys, time
cfg = json.loads(sys.argv[1])
def text():
    try:
        return open(cfg["serial"], "rb").read()
    except OSError:
        return b""
def alive():
    try:
        os.kill(int(open(cfg["pidfile"]).read().strip()), 0)
        return True
    except Exception:
        return False
def hmp(cmds):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(60)
    s.connect(cfg["monitor"])
    buf = b""
    def prompt():
        nonlocal buf
        while not buf.rstrip().endswith(b"(qemu)"):
            d = s.recv(65536)
            if not d:
                break
            buf += d
        o, buf = buf, b""
        return o.decode("latin-1")
    prompt()
    res = []
    for c in cmds:
        s.sendall(c.encode() + b"\n")
        res.append(prompt())
    s.close()
    return res
out = {}
t = time.time()
while not os.path.exists(cfg["pidfile"]):
    if time.time() - t > cfg["lock_wait"]:
        print(json.dumps({"error": "no pidfile"})); sys.exit(0)
    time.sleep(0.1)
t0 = time.time()
while cfg["marker"].encode() not in text() and time.time() - t0 < cfg["budget"] and alive():
    time.sleep(0.1)
out["found"] = cfg["marker"].encode() in text()
# qemu's own start (its pidfile's mtime) to the serial file's last write (the marker line; nothing is written after)
time.sleep(0.5)
start = os.stat(cfg["pidfile"]).st_mtime if os.path.exists(cfg["pidfile"]) else t0
out["elapsed_s"] = round((os.stat(cfg["serial"]).st_mtime if out["found"] else time.time()) - start, 2)
if out["found"] and cfg.get("final"):
    time.sleep(1.0)
    out["final"] = hmp(cfg["final"])
print(json.dumps(out))
'''


def _qemu_line(tag, tail):
    ser = "%s/serial-%s.txt" % (_WD, tag)
    pidfile = "%s/qemu-%s.pid" % (_WD, tag)
    mon = "%s/mon-%s.sock" % (_WD, tag)
    q = "qemu-system-x86_64 -display none -no-reboot -pidfile %s -serial file:%s -monitor unix:%s,server,nowait %s" % (
        pidfile, ser, mon, tail)
    return q, ser, pidfile, mon


HOST_MIN_AVAIL_KIB = 1536 * 1024    # the host itself must hold 1.5 GiB free before a nested boot


def _await_host_memory(polls=40, step_s=15):
    """The HOST's MemAvailable checked before every boot: below 1.5 GiB the boot WAITS and rechecks, never starts."""
    for _ in range(polls):
        with open("/proc/meminfo") as f:
            avail = next((int(ln.split()[1]) for ln in f if ln.startswith("MemAvailable:")), 0)
        if avail >= HOST_MIN_AVAIL_KIB:
            return avail
        time.sleep(step_s)
    raise AssertionError("host MemAvailable %d KiB < 1.5 GiB after %d polls; no boot started" % (avail, polls))


def _shq(s):
    return "'" + s.replace("'", "'\\''") + "'"


def _boot(tag, tail, marker=HALT, budget_s=300, final=None, keep=False):
    """ONE nested boot: memory and the nested count checked first (never stacked), the qemu under the guest lock
    with its own pidfile, the driver above timing it, then the boot stopped by its own pidfile (or, with keep=True,
    left halted for the caller's monitor reads; the caller stops it with _stop(tag)). Returns (serial, result).
    The HOST's own memory wait (_await_host_memory) is the CALLER's step before this one, so rendering this function's
    commands (tests/test_c7_maint_body_boot_guard.py) never depends on the host's free memory."""
    q, ser, pidfile, mon = _qemu_line(tag, tail)
    remote = (
        "READY=0; for _k in $(seq 1 40); do AVAIL=$(free -m | awk '/Mem:/{print $7}'); "
        "NESTED=$(pgrep -c -x qemu-system-x86); "
        "if [ \"$AVAIL\" -ge 1000 ] && [ \"$NESTED\" -eq 0 ]; then READY=1; break; fi; sleep 15; done; "
        "[ \"$READY\" -eq 1 ] || { echo BOOT-SKIPPED; exit 0; }; "
        "rm -f %s %s %s; setsid %stimeout --signal=KILL %d %s </dev/null >%s/qemu-%s.out 2>&1 & "
        "echo LAUNCHED" % (ser, pidfile, mon, bbg.LOCKED, budget_s + 60, q, _WD, tag))
    r = _ssh(remote, timeout=900)
    if b"LAUNCHED" not in r.stdout:
        raise AssertionError("boot %s not launched: %s" % (tag, r.stdout.decode(errors="replace")))
    cfg = dict(serial=ser, pidfile=pidfile, monitor=mon, marker=marker, budget=budget_s,
               lock_wait=bbg.LOCK_WAIT_S, final=final)
    res = {}
    try:
        d = _ssh("python3 - %s" % _shq(json.dumps(cfg)), timeout=bbg.LOCK_WAIT_S + budget_s + 120,
                 data=_DRIVER.encode())
        try:
            res = json.loads(d.stdout.decode(errors="replace").strip().splitlines()[-1])
        except (ValueError, IndexError):
            res = {"error": (d.stdout + d.stderr).decode(errors="replace")[-800:]}
    finally:
        if not (keep and res.get("found")):
            _ssh(bbg.kill_own(pidfile), timeout=60)
    s = _ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout
    return s, res


def _stop(tag):
    _ssh(bbg.kill_own("%s/qemu-%s.pid" % (_WD, tag)), timeout=60)


_HMP = r'''
import json, socket, sys
cfg = json.loads(sys.argv[1])
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.settimeout(120)
s.connect(cfg["monitor"])
buf = b""
def prompt():
    global buf
    while not buf.rstrip().endswith(b"(qemu)"):
        d = s.recv(65536)
        if not d:
            break
        buf += d
    o, buf = buf, b""
    return o.decode("latin-1")
prompt()
res = []
for c in cfg["cmds"]:
    s.sendall(c.encode() + b"\n")
    res.append(prompt())
print(json.dumps(res))
'''


def _hmp(tag, cmds):
    """Monitor commands to a boot left halted by _boot(keep=True); memory is read through the monitor alone."""
    cfg = dict(monitor="%s/mon-%s.sock" % (_WD, tag), cmds=cmds)
    r = _ssh("python3 - %s" % _shq(json.dumps(cfg)), timeout=300, data=_HMP.encode())
    out = json.loads(r.stdout.decode(errors="replace").strip().splitlines()[-1])
    for c, o in zip(cmds, out):
        assert not re.search(r"invalid char|Try \"help|Could not|unknown command|Error", o), \
            "monitor refused %r: %r" % (c, o[-300:])
    return out


def _xp(tag, addr):
    r = _hmp(tag, ["xp /1gx 0x%x" % addr])[0]
    m = re.search(r":\s+0x([0-9a-f]{16})", r)
    assert m, "xp 0x%x: %r" % (addr, r[-200:])
    return int(m.group(1), 16)


def _cell_tail(cell, probe):
    return p2a._cell_qemu_tail(cell, probe, _second())


_BOOTS = {}


def check_boot(shape, fault="P3I_DEVMAP_CHECK"):
    """One check-build boot on a screen shape (gop = cell D0, OVMF; vga = cell R1-FW-SEABIOS), cached. Returns a dict:
    serial, elapsed, ceiling, cr3, the walk of the framebuffer's entry and of the device leaves read through the
    monitor, and the controller's BAR0 from `info pci`."""
    key = (shape, fault)
    if key in _BOOTS:
        return _BOOTS[key]
    cell = {"gop": "D0", "vga": "R1-FW-SEABIOS"}[shape]
    tag = "a2-%s-%s" % (shape, fault.lower())
    probe = _stick(fault)
    ceiling = CEILING[shape]
    _await_host_memory()
    s, res = _boot(tag, _cell_tail(cell, probe), budget_s=ceiling, final=["info pci", "info registers"], keep=True)
    out = dict(serial=s.decode("latin-1"), res=res, shape=shape, fault=fault, ceiling=ceiling,
               elapsed=res.get("elapsed_s"), walk={})
    try:
        if res.get("found"):
            pci, regs = res["final"][0], res["final"][1]
            cr3 = int(re.search(r"CR3=([0-9a-f]{16})", regs).group(1), 16)
            w = out["walk"]
            w["cr3"] = cr3
            bars = re.findall(r"Bus\s+\d+, device\s+\d+, function\s+\d+:(.*?)(?=\n\s*Bus\s+\d+,|\Z)", pci, re.S)
            xh = [b for b in bars if "USB controller" in b]
            w["xhci_bar0"] = int(re.search(r"BAR0: (?:32|64) bit (?:prefetchable )?memory at (0x[0-9a-f]+)", xh[0]).group(1), 16) if xh else None
            pml4_256 = _xp(tag, cr3 + 256 * 8)
            w["pml4[256]"] = pml4_256
            w["pml4[257]"] = _xp(tag, cr3 + 257 * 8)
            hi = pml4_256 & ADDR
            for slot in (0, 2, 3):
                w["pdpt_high[%d]" % slot] = _xp(tag, hi + slot * 8)
            if w["pdpt_high[2]"] & 1:
                w["fb_pd[0]"] = _xp(tag, w["pdpt_high[2]"] & ADDR)
            m = check_line(out["serial"], "map-xhci")
            va = m.get("va")
            if va and (w["pml4[257]"] & 1):
                dev = w["pml4[257]"] & ADDR
                pd = _xp(tag, dev + ((va >> 30) & 0x1FF) * 8) & ADDR
                pt = _xp(tag, pd + ((va >> 21) & 0x1FF) * 8) & ADDR
                i1 = (va >> 12) & 0x1FF
                w["leaf[0]"] = _xp(tag, pt + i1 * 8)
                w["leaf[3]"] = _xp(tag, pt + (i1 + 3) * 8)
                w["guard"] = _xp(tag, pt + (i1 + 4) * 8)
    finally:
        _stop(tag)
    _BOOTS[key] = out
    return out


def kill_own_guest():
    _ssh(bbg.kill_own_under(_WD), timeout=120)


def tearDownModule():
    if os.environ.get("AWIGOS_GUEST_BLOCKED"):
        return
    try:
        _ssh("%s; rm -rf %s; true" % (bbg.kill_own_under(_WD), _WD), timeout=120)
    except Exception:
        pass


class _GuestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _require_guest()


class TestA2DeviceWindow(_GuestCase):
    """The check build, both shapes: the controller reached wherever the firmware put it, the screen unchanged."""

    def _boot(self, shape):
        b = check_boot(shape)
        self.assertTrue(b["res"].get("found"), "boot did not reach BODY-HALT: %r" % (b["res"],))
        self.assertLessEqual(b["elapsed"], b["ceiling"], "boot %.2f s over its derived ceiling %d s" % (b["elapsed"], b["ceiling"]))
        print("A2 %s: boot %.2f s against derived ceiling %d s (provisional was %d s): UNDER" % (
            shape, b["elapsed"], b["ceiling"], PROVISIONAL[shape]))
        return b

    def _verdicts_green(self, b):
        v = verdicts(b["serial"])
        self.assertEqual(sorted(v), sorted(ALL_NAMES), "the check's verdict lines")
        bad = {k: x for k, x in v.items() if x != "PASS"}
        self.assertEqual(bad, {}, "the check reds: %r" % bad)

    def _capability_and_leaf(self, b, bar0):
        c = check_line(b["serial"], "capability")
        self.assertEqual(c.get("dword"), CAP_DWORD, "the controller's capability dword")
        x = check_line(b["serial"], "xhci")
        self.assertEqual(x.get("bar0"), bar0, "the BAR0 the body read from config space")
        self.assertEqual(b["walk"]["xhci_bar0"], bar0, "the monitor's own info pci agrees")
        m = check_line(b["serial"], "map-xhci")
        self.assertEqual(m.get("phys"), bar0)
        self.assertEqual(m.get("va") >> 48, 0xFFFF, "a canonical higher-half address")
        self.assertEqual((m.get("va") >> 39) & 0x1FF, 257, "VA lies in the device region's PML4 entry")
        # the leaf AS THE MONITOR READS IT from the machine's memory, independent of the body's own report
        w = b["walk"]
        self.assertTrue(w["pml4[257]"] & 1, "pml4[257] present")
        for k, page in (("leaf[0]", 0), ("leaf[3]", 3)):
            leaf = w[k]
            self.assertEqual(leaf & 0x3, 0x3, "%s present+writable: 0x%x" % (k, leaf))
            self.assertEqual(leaf & (PWT | PCD | PATB), PWT | PCD, "%s carries PWT|PCD and not PAT: 0x%x" % (k, leaf))
            self.assertEqual(leaf & ADDR, bar0 + 0x1000 * page, "%s maps the controller's page %d" % (k, page))
        self.assertEqual(w["guard"], 0, "the page after the range is left unmapped")

    def test_a2_gop_the_controller_beyond_512_gib_beside_the_screen(self):
        b = self._boot("gop")
        self._verdicts_green(b)
        self._capability_and_leaf(b, 0xC000000000)             # slot 768: past the 512 slots the screen's facility can index
        self.assertGreaterEqual(0xC000000000 >> 30, 512)
        # the second range IN THE SCREEN'S 1 GiB SLOT: the std VGA's BAR2 at 0x810a0000 (slot 2, the framebuffer's)
        v = check_line(b["serial"], "map-vga-bar2")
        self.assertEqual(v.get("phys"), 0x810A0000)
        self.assertEqual(v.get("slot"), 2)
        self.assertNotEqual(v.get("va"), 0)
        self.assertEqual(v.get("pte") & (PWT | PCD | PATB), PWT | PCD)
        # the screen is unchanged: write-back, the A0 (v) value, read through the monitor
        w = b["walk"]
        self.assertEqual(w["fb_pd[0]"], FB_ENTRY_CONTROL, "the framebuffer's entry is the unedited tree's")
        self.assertEqual(w["fb_pd[0]"] & (PWT | PCD), 0, "the screen stays write-back")
        self.assertEqual(w["pdpt_high[3]"], 0, "the screen's facility mapped nothing in slot 3")

    def test_a2_vga_the_controller_at_the_firmware_window(self):
        b = self._boot("vga")
        self._verdicts_green(b)
        self._capability_and_leaf(b, 0xFEBB0000)
        w = b["walk"]
        self.assertEqual(w["pdpt_high[2]"], 0, "no screen mapping on the text-mode shape")
        self.assertEqual(w["pdpt_high[3]"], 0, "the screen's spare directory is untouched: the device path does not use it")

    def test_a2_the_pat_and_width_the_body_read(self):
        b = self._boot("vga")
        p = check_line(b["serial"], "pat")
        self.assertEqual(p.get("IA32_PAT"), 0x0007040600070406)
        self.assertEqual(p.get("entry3"), 0)
        self.assertEqual(p.get("physbits"), 40)


class TestA2Plants(_GuestCase):
    """Each plant reds exactly its own verdicts; the green control is the check build's own boot on the same shape."""

    SHAPE = "vga"

    def _control(self):
        b = check_boot(self.SHAPE)
        self.assertTrue(b["res"].get("found"))
        v = verdicts(b["serial"])
        self.assertTrue(v and all(x == "PASS" for x in v.values()), "the control must be green: %r" % v)
        return b

    def test_plant_no_pwt_pcd_reds_the_leaf_bit_check_and_names_the_bits(self):
        self._control()
        p = check_boot(self.SHAPE, "PLANT_P3I_NO_PWT_PCD")
        self.assertTrue(p["res"].get("found"), p["res"])
        self.assertLessEqual(p["elapsed"], p["ceiling"], "plant boot %.2f s over its ceiling" % p["elapsed"])
        v = verdicts(p["serial"])
        self.assertEqual(v.get("leaf-bits"), "FAIL")
        self.assertEqual(v.get("ALL"), "FAIL")
        self.assertIn("DEVMAP-CHECK leaf: bit PWT (0x8) is not set", p["serial"])
        self.assertIn("DEVMAP-CHECK leaf: bit PCD (0x10) is not set", p["serial"])
        others = {k: x for k, x in v.items() if k not in ("leaf-bits", "ALL") and x != "PASS"}
        self.assertEqual(others, {}, "the plant must red only the leaf-bit check: %r" % others)
        # and the monitor sees the leaf WITHOUT the bits (the plant is real, not a printed claim)
        self.assertEqual(p["walk"]["leaf[0]"] & (PWT | PCD), 0)
        print("PLANT NO_PWT_PCD: boot %.2f s (ceiling %d s); leaf-bits FAIL, ALL FAIL, others PASS" % (p["elapsed"], p["ceiling"]))

    def test_plant_pml4_not_copied_reds_the_per_enclosure_checks(self):
        self._control()
        p = check_boot(self.SHAPE, "PLANT_P3I_PML4_NOT_COPIED")
        self.assertTrue(p["res"].get("found"), p["res"])
        self.assertLessEqual(p["elapsed"], p["ceiling"], "plant boot %.2f s over its ceiling" % p["elapsed"])
        v = verdicts(p["serial"])
        for name in ("maps-entry-equal", "maps-kernel-half", "maps-dword", "ALL"):
            self.assertEqual(v.get(name), "FAIL", name)
        others = {k: x for k, x in v.items() if k not in ("maps-entry-equal", "maps-kernel-half", "maps-dword", "ALL") and x != "PASS"}
        self.assertEqual(others, {}, "the plant must red only the per-enclosure checks: %r" % others)
        print("PLANT PML4_NOT_COPIED: boot %.2f s (ceiling %d s); maps-entry-equal, maps-kernel-half, maps-dword, ALL FAIL; others PASS"
              % (p["elapsed"], p["ceiling"]))


class TestModuleListSurvivesInit(_GuestCase):
    """The A0 (iv) finding as a boot: the PRODUCT body on a -kernel/-initrd boot (sealed.img,core.img) still sees both
    modules, with their lengths, after vmm_init (the boot ends at BODY-REFUSED-HALT: no record is mounted).
    CEILING DERIVED from the watched run: the first boot ran under a PROVISIONAL 30 s (nearest kind: C9-MAINT-8 A0
    control c2-ledger, 12.1 s x 2, next 10 s) and measured 0.77 s (0.58 s on its repeat); 0.77 x 2, next 10 s = 10 s."""

    CEILING = 10

    def test_the_module_descriptors_are_intact_after_vmm_init(self):
        out = _build("")
        _stick("")                                   # stages out/sealed.img and out/core.img
        tail = "-cpu qemu64 -m 256 -kernel %s/body.img -initrd %s/sealed.img,%s/core.img" % (out, out, out)
        # sealed.img + core.img with no record mounted: the body refuses the start by name (the module list is already read)
        _await_host_memory()
        s, res = _boot("modlist", tail, marker="BODY-REFUSED-HALT", budget_s=self.CEILING)
        ser = s.decode("latin-1").replace("\r", "")
        self.assertTrue(res.get("found"), (res, ser[-600:]))
        print("MODULE-LIST boot: %.2f s against derived ceiling %d s (provisional was 30 s)" % (res["elapsed_s"], self.CEILING))
        self.assertLessEqual(res["elapsed_s"], self.CEILING)
        m = re.search(r"^MODULE: count=0x([0-9a-f]{8}) phys=0x([0-9a-f]{16}) len=0x([0-9a-f]{16})$", ser, re.M)
        self.assertTrue(m, ser[:800])
        self.assertEqual(int(m.group(1), 16), 2)
        self.assertNotEqual(int(m.group(2), 16), 0)
        self.assertGreater(int(m.group(3), 16), 0)
        self.assertNotRegex(ser, r"(?m)^DEVMAP")        # the product build adds no device-map line


class TestA3AndA4Guest(_GuestCase):
    def test_a3_every_enclosure_map_sees_the_region_on_both_shapes(self):
        for shape in ("gop", "vga"):
            b = check_boot(shape)
            v = verdicts(b["serial"])
            for name in ("maps-entry-equal", "maps-kernel-half", "maps-dword"):
                self.assertEqual(v.get(name), "PASS", "%s on %s" % (name, shape))
            m = check_line(b["serial"], "maps")
            self.assertEqual(m.get("new_entry"), m.get("boot_entry"))
            self.assertEqual(b["walk"]["pml4[257]"], m.get("boot_entry"), "the monitor reads the same entry the body printed")

    def test_a4_the_product_build_keeps_the_link_margin_above_the_floor(self):
        out = _build("")
        r = _ssh("readelf -s %s/body.elf | awk '$8==\"_bss_end\"{print $2}'" % out, timeout=60)
        bss = int(r.stdout.decode().split()[0], 16)
        margin = 0x400000 - bss
        print("A4 product (LEDGER) build: _bss_end=0x%x margin=%d B (floor %d)" % (bss, margin, MARGIN_FLOOR))
        self.assertGreaterEqual(margin, MARGIN_FLOOR)


if __name__ == "__main__":
    unittest.main()
