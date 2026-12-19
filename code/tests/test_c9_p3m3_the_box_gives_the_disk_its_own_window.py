# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture and hardware
# virtualisation vocabulary as in the Qubes/Xen/seL4 literature (a hardware-virtualised stock Linux guest under a
# freestanding body; the PCI bus the body presents to the guest, two functions, the USB host controller and an NVM Express
# storage controller; the second-level page tables the body builds so the guest reaches each function's register window,
# derived from where each window lies). NON-GOAL: no offensive capability. Built and booted in the lab guest's nested qemu
# only, never on real hardware, never a host kernel load; the controllers, the stick and the disk are the lab's EMULATED
# devices, both images mounted read only. The planted differences are REAL alternate compiled builds (-DPLANT_BOX_*), mutated
# copies of the pure span driven on the host, and mutations of kept serials. Validated by building and reading a real booted
# body (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-P3m3-THE-BOX-GIVES-THE-DISK-ITS-OWN-WINDOW-WHEREVER-ITS-REGISTERS-LIE
(planning/exec/C9-P3m3-THE-BOX-GIVES-THE-DISK-ITS-OWN-WINDOW-WHEREVER-ITS-REGISTERS-LIE.md, plan sha256
005050acae621dd57ff371ec113031a0c475bf81c1cd07d8511f4ee08a86bedb, RE-MINT 1; archi :7315 and :7388, countersign :7393; mtr :7394).

  THE RULE (one walk, pcx_build in the PCX-PURE span of src/awigos/body/vmx.c, for BOTH presented functions): a function's window tables are derived from where its BAR0 lies.
      a BAR at or above 512 GiB REFUSES with a why= naming the bound; guest RAM's gigabyte refuses; the declared window's gigabyte reuses the declared page directory;
      any other gigabyte in the first PML4 slot takes a new page directory or reuses the earlier function's when the slot holds exactly it; a page-directory slot is free
      (a new page table), holds exactly the earlier function's page table (the 2 MiB is shared, the leaves must not overlap) or is taken by something else (a refusal naming it).
  THE HOST CLASSES drive that very code, compiled with the host's compiler over a model of the box's tables, for every case of the rule, with plants.
  THE GUEST CLASSES (one boot per class, so each can be run alone under both locks) are the stage of C9-P3m1 (its fixture reused, its init unchanged) on the shapes the
  A0 probe fixed (A0-probe.txt): the SAME-2-MiB control, ANOTHER 2 MiB (the control plus an `edu` pad and a disk whose BAR is 1 MiB), ANOTHER GIGABYTE (the control plus two
  `pci-testdev` pads of 1 GiB), the plants PLANT_BOX_NO_WINDOW and PLANT_BOX_SECOND_FRAMES_KEPT on the gigabyte shape, and the default-slot boot of P3m1 (the ruled choice).
  THE ANOTHER-GIGABYTE SHAPE'S ACCEPTANCE (re-mint 2, archi :7407): FIVE HALVES in place of D-a's disk sector line and D-b's second driver row, D-c and D-d in full (five_halves()): the window lines,
  the guest's register writes through the window and the controller starting (the nested emulator's own trace), the box's real-command line 0x103 (the disk) beside 0x107 (the controller), the stock
  kernel reading the STICK's sector with the disk window built and BOX-POOL equal, and the disk probe naming the lab limit (the firmware leaves the disk's bus-master bit clear above 4 GiB and the box
  writes nothing to a device). The HP's disk is this very shape (pdpt[1] against the controller's pdpt[384]) and its firmware left both bus-master bits set: the HP is the FIRST FULL SIGHTING of a
  sector read through a window of its own. The another-2-MiB shape and the control keep D-a to D-d in full.
  NAMED, NOT CLAIMED (plan stop (g), as re-minted): the HP's order (controller high, disk low) and a window at or above 512 GiB have no lab shape (the lab reports 39 physical
  address bits); both are driven in the host matrix only and were never lab-booted.

Usage (guest-driven, from the repo root; one boot class at a time under both host locks, sweep lock first):
    AWIGOS_P3M3_KEEP=1 PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3m3_the_box_gives_the_disk_its_own_window.TestStageGigabyte -v
    (AWIGOS_P3M3_KEEP=1 keeps the boot's serial as evidence S-<tag>.txt; AWIGOS_P3M3_EVID names another folder)
"""
import hashlib
import importlib.util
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
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import pin_family  # noqa: E402  (C9-MAINT-44: the family pin's one cut)

import test_c9_p3e_a_linux_kernel_runs_in_the_box as p3e  # noqa: E402  the driver (a separate copy is loaded below), the row readers
import test_c9_p3k_the_box_presents_the_controller as p3k  # noqa: E402  the pure span and the struct text, to compile and drive
import test_c9_p3l_the_stock_kernel_binds_the_driver as p3l  # noqa: E402  the stick image, the report reader, the shared helpers
import test_c9_p3m1_the_box_presents_the_controller_and_the_disk as p3m1  # noqa: E402  the stage's conditions, its images, its fixture

EVID_DIR = os.path.join(ROOT, "planning", "evidence", "C9-P3m3-THE-BOX-GIVES-THE-DISK-ITS-OWN-WINDOW-WHEREVER-ITS-REGISTERS-LIE")
EVID = os.environ.get("AWIGOS_P3M3_EVID") or EVID_DIR
VMX_C = os.path.join(ROOT, "src", "awigos", "body", "vmx.c")
BODY_DIR = os.path.join(ROOT, "src", "awigos", "body")
FIXTURE = p3m1.FIXTURE                  # the C9-P3m1 fixture, reused, its init unchanged (plan A3)
WD = "/tmp/p3m3-linux"                  # the guest's scratch folder of this module (removed at tearDownModule)

# the dispatch base of this unit (`git rev-parse HEAD` printed before the first edit) and the hashes the plan holds fixed (A7)
# AWIG-RENAME-BULK: BASE_COMMIT stays the unit's own (pre-rename) base and is read ONLY for the fixed objects (the old idt.c and vmx.c and their hashes); every
# comparison with the head reads the rebase commit instead (the same tree but for the rename's words and paths, plus the marked units landed since).
BASE_COMMIT = "983d7c7319ed6736078356670cc79a7c23f27294"
REBASE = rebase_pin.REBASE_COMMIT
# vmm.c is a file in the tree: re-hashed after the rename (old figure 26ad2713...; the file differs from its old blob by the transform only). kmain.c's typed figure LEFT with AWIG-SH1 P5I (the part B edits the file under its own mark):
# its comparison is the branch of test_what_the_plan_holds_fixed_is_fixed below, kmain.c beside the mark `sh1_p5i` against the rebase commit's file; the fixed object stays the old commit's kmain.c (a3a89948..., hashpin_check EQUAL).
# idt.c's figure is the hash of the OLD commit's file, which is read below at BASE_COMMIT.
FIXED_SHA256 = {"vmm.c": "7769910f2957e22d4f9f12af7b80b991dc3f3077ab9e029274c8fe7821c0c45f",
                "idt.c": "7146ff48d0d50f9d28702d7fc6f51c0f9816bc1f3b4a3e26c6409b33dd23b6e5"}
BASE_VMX_SHA256 = "7e0565fd1172a3414b58d48b0125560a044ad74aaebfc3a095787f7d0b33b347"

CONTROL_ELAPSED_S = 44.4                # C9-P3m1's measured S-both (board :7239 on its repeat), the figure the plan names; the control's ceiling follows the repeat rule
PROVISIONAL_S = 200                     # the first boot of each NEW shape, LABELLED an estimate
HELD_WORDS = ("declared window's pd, new pt", "declared window's pd, the first function's pt", "new pd, new pt")   # the words held boots carry (plus the first two in the serials)
ALL_WORDS = HELD_WORDS + ("the first function's pd, new pt", "the first function's pd and pt")

derive10 = p3l.derive10


def _read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def kept(name):
    return _read(os.path.join(EVID, name))


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(REBASE, rel) if era_base.commit_present(REBASE) else None


def _old_show(rel):
    """rel at the unit's own pre-rename BASE_COMMIT (a fixed historical object, read through the era reader); None only when that commit is absent."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


# C9-P3m4b RE-POINT (documented flip, A0-named): idt.c and vmx.c carry the C9-P3m4b unit. A source is compared with every C9-P3m4b BEGIN..END region (and the blank line after it) cut
# out and every line that carries the C9-P3m4b mark dropped, on both sides: the unit's hooks are pure additions on marked lines.


# C9-P3m4c RE-POINT (documented flip, A0-named; the same form): the C9-P3m4c regions and marked lines are cut on both sides, and the two lines that unit replaces are dropped from the base side too.
_P3M4C_REPLACED = ("    { 0x00000176u, H_NONE, H_VMCS }, { 0x000001A0u, H_HOST, H_NONE }, { 0x0000001Bu, H_HOST, H_NONE },",
                   '        static const char *const how[4] = { "not-named", "vmcs", "host", "zero" };')


# C9-P3m4d RE-POINT (archi :7561 point 4, the family mark): exactly the four marks C9-P3m4b, -c, -d and -e in one expression and no wider class; the tooth stays (a line with none of the four marks is compared).


def _beside_p3m4b(src):
    return pin_family.beside(src, "C9-P3m4b", replaced=_P3M4C_REPLACED)      # C9-MAINT-44: the cut lives once, in tests/pin_family.py


# ═══════════════════════════ THE RULE ON THE HOST: the pure span compiled and driven over a model of the box's tables ═══════════════════════════
# The model: frames are 0x100000 + 0x1000 * k. Frame 0 is the box's PDPT (pdpt[0] = the guest's RAM page directory, pdpt[3] = the declared window's, frame 1), frame 1 is the
# declared window's page directory (its one slot, pd3[503], holds the LAPIC page table, frame 2). The allocator hands out frames 4 up and counts them; `lim` makes it run out.
_MATRIX_C = r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
%(STRUCT)s
%(SPAN)s
static uint64_t tab[64][512];
static int nalloc, lim = 1000;
static uint64_t FR(int k) { return 0x100000ull + 0x1000ull * (uint64_t)k; }
static uint64_t dummy[512];
static uint64_t *TP(uint64_t fr) { if (fr < 0x100000ull || fr >= 0x100000ull + 0x1000ull * 64) { return dummy; } return tab[(fr - 0x100000ull) / 0x1000ull]; }   /* a table that is not one of the model's reads as empty */
static uint64_t m_rd(const void *c, uint64_t t, uint32_t i) { (void)c; return TP(t)[i]; }
static void m_wr(const void *c, uint64_t t, uint32_t i, uint64_t v) { (void)c; TP(t)[i] = v; }
static uint64_t m_alloc(const void *c) { (void)c; if (nalloc >= lim) { return 0; } return FR(4 + nalloc++); }
static struct pcx_env E;
static void reset(void) {
    memset(tab, 0, sizeof tab); nalloc = 0; lim = 1000;
    E.rd = m_rd; E.wr = m_wr; E.alloc = m_alloc; E.ctx = 0; E.pdpt0 = FR(0); E.pd3 = FR(1);
    TP(FR(0))[0] = FR(3) | 7u; TP(FR(0))[3] = FR(1) | 7u;           /* the RAM gigabyte's page directory, the declared window's */
    TP(FR(1))[503] = FR(2) | 7u;                                    /* the declared window's one 2 MiB */
}
static int bad;
#define CHK(c) do { if (!(c)) { printf("FAIL line %%d: %%s\n", __LINE__, #c); bad = 1; } } while (0)
static int sameS(const char *a, const char *b) { return a && b && strcmp(a, b) == 0; }
static struct pcx mk(uint64_t bar, uint64_t size) { struct pcx x; memset(&x, 0, sizeof x); x.bar = bar; x.size = size; return x; }
static int leaves_at(uint64_t pt, const struct pcx *x) {
    int n = 0;
    for (uint64_t o = 0; o < x->size; o += 0x1000ull) { if (TP(pt)[((x->bar + o) >> 12) & 511u] == ((x->bar + o) | PCX_EPT_RW_UC)) { n++; } }
    return n;
}
int main(void) {
    struct pcx a, b;
    int r;
    /* the report's words: the three the held boots carry, byte for byte, and the two the new cases add */
    CHK(sameS(pcx_tables_word(PCX_K_DECL, PCX_K_NEW), "declared window's pd, new pt"));
    CHK(sameS(pcx_tables_word(PCX_K_DECL, PCX_K_SHARE), "declared window's pd, the first function's pt"));
    CHK(sameS(pcx_tables_word(PCX_K_NEW, PCX_K_NEW), "new pd, new pt"));
    CHK(sameS(pcx_tables_word(PCX_K_SHARE, PCX_K_NEW), "the first function's pd, new pt"));
    CHK(sameS(pcx_tables_word(PCX_K_SHARE, PCX_K_SHARE), "the first function's pd and pt"));
    /* (1) guest RAM's gigabyte refuses, for either function; nothing is taken */
    reset(); a = mk(0x20000000ull, 0x4000);
    CHK(pcx_build(&E, &a, 0) == 0 && sameS(a.why, "BAR0 lies in the guest's RAM gigabyte") && nalloc == 0);
    reset(); a = mk(0xfebb0000ull, 0x4000); r = pcx_build(&E, &a, 0); CHK(r == 1);
    b = mk(0x3ffff000ull, 0x1000);
    CHK(pcx_build(&E, &b, &a) == 0 && sameS(b.why, "BAR0 lies in the guest's RAM gigabyte") && nalloc == 1);
    /* (2) THE 2^39 BOUND, BOTH DIRECTIONS: an address at 512 GiB refuses with its why= printed, one just below does not */
    reset(); a = mk(0x8000000000ull, 0x1000);
    CHK(pcx_build(&E, &a, 0) == 0 && sameS(a.why, "BAR0 lies at or above 512 GiB (the box builds no window outside its first PML4 slot)") && nalloc == 0);
    printf("PCX-REFUSAL-AT-2^39: %%s\n", a.why);
    reset(); a = mk(0x8000200000ull, 0x2000); CHK(pcx_build(&E, &a, 0) == 0 && a.why != 0 && nalloc == 0);        /* pml4[1], pdpt[0], pd[1] */
    reset(); a = mk(0x10000000000ull, 0x1000); CHK(pcx_build(&E, &a, 0) == 0 && a.why != 0 && nalloc == 0);       /* 1 TiB */
    reset(); a = mk(0xc000000000ull, 0x4000); CHK(pcx_build(&E, &a, 0) == 0 && a.why != 0 && nalloc == 0);        /* the P3i UEFI shape: pml4[1] */
    reset(); a = mk(0x7ffffff000ull, 0x1000);
    CHK(pcx_build(&E, &a, 0) == 1 && a.why == 0 && nalloc == 2 && a.k3 == PCX_K_NEW && a.k2 == PCX_K_NEW);        /* one page below 2^39: pdpt[511] pd[511] */
    CHK(TP(FR(0))[511] == (a.pd | 7u) && TP(a.pd)[511] == (a.pt | 7u) && TP(a.pt)[511] == (0x7ffffff000ull | PCX_EPT_RW_UC));
    reset(); a = mk(0x7ffffff000ull, 0x1000); CHK(pcx_build(&E, &a, 0) == 1);
    b = mk(0x8000001000ull, 0x1000); CHK(pcx_build(&E, &b, &a) == 0 && b.why != 0 && nalloc == 2);                /* the second function, just above: refuses too */
    /* (3) the declared window's gigabyte: the first function takes a page table of its own in the declared page directory (the lab's, held boots) */
    reset(); a = mk(0xfebb0000ull, 0x4000);
    CHK(pcx_build(&E, &a, 0) == 1 && a.k3 == PCX_K_DECL && a.k2 == PCX_K_NEW && nalloc == 1 && a.pd == 0 && a.pt == FR(4) && a.shared == 0);
    CHK(sameS(pcx_tables_word(a.k3, a.k2), "declared window's pd, new pt"));
    CHK(TP(FR(1))[501] == (FR(4) | 7u) && leaves_at(a.pt, &a) == 4);                                              /* pd3[501] -> the page table; four leaves */
    CHK(TP(FR(1))[503] == (FR(2) | 7u));                                                                          /* the declared window's slot is untouched */
    /* (3a) the second function in the SAME 2 MiB: it shares the first's page table, takes no frame (the held boots) */
    b = mk(0xfebb4000ull, 0x2000);
    CHK(pcx_build(&E, &b, &a) == 1 && b.k3 == PCX_K_DECL && b.k2 == PCX_K_SHARE && nalloc == 1 && b.pd == 0 && b.pt == 0 && b.shared == 1);
    CHK(sameS(pcx_tables_word(b.k3, b.k2), "declared window's pd, the first function's pt") && leaves_at(a.pt, &b) == 2 && leaves_at(a.pt, &a) == 4);
    /* (3b) the second function in ANOTHER 2 MiB of the same gigabyte (the lab's 2 MiB shape): a page table of its own in the declared page directory */
    reset(); a = mk(0xfebb0000ull, 0x4000); CHK(pcx_build(&E, &a, 0) == 1);
    b = mk(0xfe900000ull, 0x2000);
    CHK(pcx_build(&E, &b, &a) == 1 && b.k3 == PCX_K_DECL && b.k2 == PCX_K_NEW && nalloc == 2 && b.pd == 0 && b.pt == FR(5) && b.shared == 0);
    CHK(TP(FR(1))[500] == (FR(5) | 7u) && TP(FR(1))[501] == (FR(4) | 7u) && leaves_at(b.pt, &b) == 2);
    /* (3c) overlap inside the shared 2 MiB refuses; so does the declared window's own 2 MiB (pd3[503]); frames taken stay zero */
    reset(); a = mk(0xfebb0000ull, 0x4000); CHK(pcx_build(&E, &a, 0) == 1);
    b = mk(0xfebb2000ull, 0x2000); CHK(pcx_build(&E, &b, &a) == 0 && sameS(b.why, "BAR0 overlaps the first function's window") && nalloc == 1);
    b = mk(0xfee00000ull, 0x1000); CHK(pcx_build(&E, &b, &a) == 0 && sameS(b.why, "BAR0 lies in the declared window's 2 MiB") && nalloc == 1);
    reset(); a = mk(0xfee00000ull, 0x1000);
    CHK(pcx_build(&E, &a, 0) == 0 && sameS(a.why, "BAR0 lies in the declared window's 2 MiB") && nalloc == 0);      /* the first function too */
    /* (4) another gigabyte inside the first PML4 slot (the HP's disk: 0x54000000 = pdpt[1] pd[160]; the lab's gigabyte shape: 0x7f40000000 = pdpt[509] pd[0]) */
    reset(); a = mk(0x54000000ull, 0x2000);
    CHK(pcx_build(&E, &a, 0) == 1 && a.k3 == PCX_K_NEW && a.k2 == PCX_K_NEW && nalloc == 2 && a.pd == FR(4) && a.pt == FR(5));
    CHK(sameS(pcx_tables_word(a.k3, a.k2), "new pd, new pt") && TP(FR(0))[1] == (FR(4) | 7u) && TP(FR(4))[160] == (FR(5) | 7u) && leaves_at(a.pt, &a) == 2);
    reset(); a = mk(0x7f40000000ull, 0x4000);
    CHK(pcx_build(&E, &a, 0) == 1 && a.k3 == PCX_K_NEW && a.k2 == PCX_K_NEW && nalloc == 2 && TP(FR(0))[509] == (a.pd | 7u) && TP(a.pd)[0] == (a.pt | 7u));
    /* (4a) the second function in the first's own 2 MiB: both tables shared, no frame; in the first's gigabyte, another 2 MiB: its page directory shared, a page table of its own;
     *      in another gigabyte: two frames of its own */
    reset(); a = mk(0x54000000ull, 0x2000); CHK(pcx_build(&E, &a, 0) == 1);
    b = mk(0x54002000ull, 0x2000);
    CHK(pcx_build(&E, &b, &a) == 1 && b.k3 == PCX_K_SHARE && b.k2 == PCX_K_SHARE && nalloc == 2 && b.pd == 0 && b.pt == 0);
    CHK(sameS(pcx_tables_word(b.k3, b.k2), "the first function's pd and pt") && leaves_at(a.pt, &b) == 2);
    b = mk(0x54200000ull, 0x2000);
    CHK(pcx_build(&E, &b, &a) == 1 && b.k3 == PCX_K_SHARE && b.k2 == PCX_K_NEW && nalloc == 3 && b.pd == 0 && b.pt == FR(6) && TP(FR(4))[161] == (FR(6) | 7u));
    CHK(sameS(pcx_tables_word(b.k3, b.k2), "the first function's pd, new pt"));
    b = mk(0x7f40000000ull, 0x2000);
    CHK(pcx_build(&E, &b, &a) == 1 && b.k3 == PCX_K_NEW && b.k2 == PCX_K_NEW && nalloc == 5 && b.pd == FR(7) && b.pt == FR(8));
    /* (5) THE HP'S TWO ADDRESSES, IN BOTH ORDERS (the stick's controller 0x6003220000 = pdpt[384] pd[25]; the disk 0x54000000 = pdpt[1] pd[160]): each takes a page directory and a
     *     page table of its own; the controller high and the disk low (the HP's order, never lab-booted) and the reverse */
    reset(); a = mk(0x6003220000ull, 0x4000); CHK(pcx_build(&E, &a, 0) == 1 && nalloc == 2);
    CHK(TP(FR(0))[384] == (a.pd | 7u) && TP(a.pd)[25] == (a.pt | 7u) && leaves_at(a.pt, &a) == 4 && sameS(pcx_tables_word(a.k3, a.k2), "new pd, new pt"));
    b = mk(0x54000000ull, 0x2000);
    CHK(pcx_build(&E, &b, &a) == 1 && b.k3 == PCX_K_NEW && b.k2 == PCX_K_NEW && nalloc == 4 && TP(FR(0))[1] == (b.pd | 7u) && TP(b.pd)[160] == (b.pt | 7u) && leaves_at(b.pt, &b) == 2);
    CHK(a.pd != b.pd && a.pt != b.pt && TP(FR(0))[384] == (a.pd | 7u));                                            /* neither disturbs the other */
    reset(); a = mk(0x54000000ull, 0x2000); CHK(pcx_build(&E, &a, 0) == 1 && nalloc == 2);
    b = mk(0x6003220000ull, 0x4000);
    CHK(pcx_build(&E, &b, &a) == 1 && b.k3 == PCX_K_NEW && b.k2 == PCX_K_NEW && nalloc == 4 && TP(FR(0))[384] == (b.pd | 7u) && TP(b.pd)[25] == (b.pt | 7u) && leaves_at(b.pt, &b) == 4);
    CHK(TP(FR(0))[1] == (a.pd | 7u) && TP(a.pd)[160] == (a.pt | 7u));
    /* (6) A SLOT TAKEN BY SOMETHING THAT IS NOT THE EARLIER FUNCTION'S OWN TABLE REFUSES, and is not overwritten */
    reset(); TP(FR(0))[7] = 0xdead000ull | 7u; a = mk(0x1c0000000ull, 0x2000);                                       /* pdpt[7] holds a foreign table */
    CHK(pcx_build(&E, &a, 0) == 0 && sameS(a.why, "the PDPT slot of BAR0 is taken") && nalloc == 0 && TP(FR(0))[7] == (0xdead000ull | 7u));
    reset(); a = mk(0x54000000ull, 0x2000); CHK(pcx_build(&E, &a, 0) == 1);
    TP(FR(0))[5] = 0xbeef000ull | 7u; b = mk(0x140000000ull, 0x2000);                                              /* pdpt[5] foreign, not the first's page directory */
    CHK(pcx_build(&E, &b, &a) == 0 && sameS(b.why, "the PDPT slot of BAR0 is taken") && TP(FR(0))[5] == (0xbeef000ull | 7u) && nalloc == 2);
    TP(a.pd)[162] = 0xcafe000ull | 7u; b = mk(0x54400000ull, 0x2000);                                               /* the first's pd slot 162 holds a foreign table */
    CHK(pcx_build(&E, &b, &a) == 0 && sameS(b.why, "the page-directory slot of BAR0 is taken") && TP(a.pd)[162] == (0xcafe000ull | 7u) && nalloc == 2);
    reset(); TP(FR(1))[500] = 0xfeed000ull | 7u; a = mk(0xfe900000ull, 0x2000);                                      /* the declared page directory's slot 500 is foreign */
    CHK(pcx_build(&E, &a, 0) == 0 && sameS(a.why, "BAR0 lies in the declared window's 2 MiB") && nalloc == 0 && TP(FR(1))[500] == (0xfeed000ull | 7u));
    /* (7) OUT OF FRAMES: the function reports it and the frames it did take stay recorded (free_all returns them); nothing is linked */
    reset(); lim = 1; a = mk(0x54000000ull, 0x2000);
    CHK(pcx_build(&E, &a, 0) == 0 && sameS(a.why, "out of frames for the window's tables") && a.pd == FR(4) && a.pt == 0 && nalloc == 1 && TP(FR(0))[1] == 0);
    reset(); lim = 0; a = mk(0xfebb0000ull, 0x4000);
    CHK(pcx_build(&E, &a, 0) == 0 && sameS(a.why, "out of frames for the window's tables") && a.pt == 0 && TP(FR(1))[501] == 0);
    /* (8) the frames each function takes, summed over the shapes of the lab: the control 1 (first) + 0 (second); 2 MiB shape 1 + 1; gigabyte shape 1 + 2 */
    reset(); a = mk(0xfebb0000ull, 0x4000); pcx_build(&E, &a, 0); b = mk(0xfebb4000ull, 0x2000); pcx_build(&E, &b, &a); CHK(nalloc == 1);
    reset(); a = mk(0xfebb0000ull, 0x4000); pcx_build(&E, &a, 0); b = mk(0xfe900000ull, 0x2000); pcx_build(&E, &b, &a); CHK(nalloc == 2);
    reset(); a = mk(0xfebb0000ull, 0x4000); pcx_build(&E, &a, 0); b = mk(0x7f40000000ull, 0x2000); pcx_build(&E, &b, &a); CHK(nalloc == 3);
    printf(bad ? "RED\n" : "GREEN\n");
    return bad;
}
'''


def pure_span(text):
    return p3k.pure_span(text)


def run_matrix(text, mutate=None, defs=()):
    """Compile the pure span (optionally mutated, optionally with -D flags) with the host compiler against the matrix and run it. Returns (rc, output). The scratch folder is made
    inside one folder that this call removes on every return."""
    span = pure_span(text)
    for a, b in ([mutate] if isinstance(mutate, tuple) else (mutate or [])):
        if span.count(a) != 1:
            raise AssertionError("mutant anchor %r appears %d times" % (a[:60], span.count(a)))
        span = span.replace(a, b)
    src = _MATRIX_C % {"STRUCT": p3k.struct_pcx(text), "SPAN": span}
    d = tempfile.mkdtemp(prefix="p3m3-matrix-")
    try:
        c, exe = os.path.join(d, "m.c"), os.path.join(d, "m")
        with open(c, "w") as f:
            f.write(src)
        r = subprocess.run(["gcc", "-O1", "-Wall", "-Wno-unused-function", "-Wno-unused-variable"] + ["-D" + x for x in defs] + ["-o", exe, c], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return 2, "COMPILE: " + r.stderr[-900:]
        r = subprocess.run([exe], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


class TestTheRuleOnTheHost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(VMX_C)

    def test_green_on_the_product_every_case_of_the_rule(self):
        rc, out = run_matrix(self.text)
        self.assertEqual((rc, out.strip().split("\n")[-1]), (0, "GREEN"), out)
        self.assertIn("PCX-REFUSAL-AT-2^39: BAR0 lies at or above 512 GiB", out)
        sys.stderr.write("\nP3M3-MATRIX %s\n" % out.strip().replace("\n", " | "))

    def _must_red(self, name, mutate=None, defs=()):
        rc, out = run_matrix(self.text, mutate=mutate, defs=defs)
        self.assertEqual(rc, 1, "%s: not red (rc=%d): %s" % (name, rc, out[-300:]))
        self.assertIn("FAIL line", out, name)

    def test_each_rule_reverted_reds_its_case(self):
        """Rule 16: each plant is a one-line revert of the span, run RED on the real code before it was written down."""
        plants = (
            ("a PDPT slot taken by a foreign table is taken over", ('        else { x->why = "the PDPT slot of BAR0 is taken"; return 0; }', "        else { k3 = PCX_K_NEW; }")),
            ("the earlier function's page directory is reused where the slot is not its own", ("        else if (f && f->pd && t3 == (f->pd | 7u)) {", "        else if (f && f->pd) {")),
            ("guest RAM's gigabyte is admitted", ("    if (i3 == 0u) { x->why =", "    if (0) { x->why =")),
            ("the 512 GiB bound is dropped", ("    if (x->bar >= PCX_PML4_BOUND) {", "    if (0) {")),
            ("the 512 GiB bound is off by one (an address AT 2^39 is admitted)", ("    if (x->bar >= PCX_PML4_BOUND) {", "    if (x->bar > PCX_PML4_BOUND) {")),
            ("the 512 GiB bound is too low (an address just below 2^39 refuses)", ("    if (x->bar >= PCX_PML4_BOUND) {", "    if (x->bar >= (PCX_PML4_BOUND >> 1)) {")),
            ("any non-empty page-directory slot is taken for the first function's page table", ("        else if (f && f->pt && t2 == (f->pt | 7u)) {", "        else if (f && f->pt) {")),
            ("the overlap of two windows in one 2 MiB is not checked", ("!= 0) { x->why = \"BAR0 overlaps the first function's window\"; return 0; }", "!= 0 && 0) { x->why = \"BAR0 overlaps the first function's window\"; return 0; }")),
            ("the page table is not linked into its page directory", ("    if (k2 == PCX_K_NEW) { e->wr(e->ctx, pd_fr, (uint32_t)i2, pt_fr | 7u); }", "")),
            ("the page directory is not linked into the PDPT", ("    if (k3 == PCX_K_NEW) { e->wr(e->ctx, e->pdpt0, (uint32_t)i3, pd_fr | 7u); }", "")),
            ("a second function in the declared gigabyte takes a frame it should share", ("        if (t2 == 0) { k2 = PCX_K_NEW; }\n        else if (f && f->pt", "        if (t2 == 0 || f) { k2 = PCX_K_NEW; }\n        else if (f && f->pt")),
            ("the held word of the shared page table is changed", ('"declared window\'s pd, the first function\'s pt"', '"declared window\'s pd, the first function pt"')),
        )
        for name, m in plants:
            self._must_red(name, mutate=m)

    def test_the_leaves_plant_flag_reds_the_matrix(self):
        self._must_red("PLANT_BOX_NO_WINDOW leaves the leaves out", defs=("PLANT_BOX_NO_WINDOW",))

    def test_the_frames_kept_plant_leaves_the_second_functions_frames_unrecorded(self):
        """PLANT_BOX_SECOND_FRAMES_KEPT forgets the frames the second function took, so nothing returns them: the matrix that expects recorded frames reds (the body's lf[] list
        and BOX-POOL are the other halves, read in the source class and the stage)."""
        self._must_red("PLANT_BOX_SECOND_FRAMES_KEPT forgets the frames", defs=("PLANT_BOX_SECOND_FRAMES_KEPT",))

    def test_the_matrix_can_fail_on_a_planted_compile_error_it_is_not_a_never_ran_green(self):
        rc, out = run_matrix(self.text, mutate=("static int pcx_build(", "static int pcx_buildX("))
        self.assertEqual(rc, 2, out[-200:])                                  # the driver names pcx_build: a rename cannot pass


def _function_text(text, name):
    i = text.index(name)
    i = text.rfind("\n", 0, i) + 1
    j = text.index("\n}\n", i) + 3
    return text[i:j]


def code_of(s):
    return p3k.p3f.strip_comments(s)


def one_rule_verdict(text):
    """THE ONE RULE (plan F1: 'the same derivation in two forms is the patch shape this estate refuses'): both functions derive their tables through pcx_build and neither spells a walk of
    its own; the second function takes no frame itself (its frames come from the rule's allocator callback); the span holds the one walk; free_all returns the second function's frames."""
    first = code_of(_function_text(text, "static void pcx_present(struct lnx *L, uint64_t *pml4, uint64_t *pdpt) {"))
    second = code_of(_function_text(text, "static void pcx_present_second(struct lnx *L) {"))
    why = []
    if first.count("pcx_build(") != 1 or "pcx_build(&e, x, 0)" not in first:
        why.append("pcx_present does not derive its window through pcx_build(&e, x, 0)")
    if second.count("pcx_build(") != 1 or "pcx_build(&e, x, f)" not in second:
        why.append("pcx_present_second does not derive its window through pcx_build(&e, x, f)")
    for nm, code in (("pcx_present", first), ("pcx_present_second", second)):
        for tok in ("pt_t", "pdpt_t", "pd_t", ">> 21", ">> 30", "fr_new(", "L->pd3", "vmm_map_device(", "pcx_outl(", "PCX_EPT_RW_UC"):
            if tok in code:
                why.append("%s spells a walk, a frame or a device access of its own: %r" % (nm, tok))
    if len(re.findall(r"\bpcx_build\s*\(", code_of(text))) != 3:
        why.append("pcx_build is not defined once and called twice (%d mentions)" % len(re.findall(r"\bpcx_build\s*\(", code_of(text))))
    span = code_of(pure_span(text))
    if span.count("static int pcx_build(") != 1:
        why.append("the span does not hold the one walk")
    lf = [ln for ln in text.split("\n") if "uint64_t *lf[]" in ln]
    if len(lf) != 1 or "&L->pcn.pd" not in lf[0] or "&L->pcn.pt" not in lf[0] or "&L->pcx.pdpt" not in lf[0]:
        why.append("free_all's lf[] list does not return the second function's page directory and page table beside the first's")
    elif "C9-P3k" not in lf[0] and "C9-P3m1" not in lf[0]:
        why.append("free_all's lf[] line lost its C9-P3k mark (the base comparison drops marked lines only)")
    return (not why), "; ".join(why) or "ok"


class TestTheSourceOfTheBox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _read(VMX_C)

    def test_both_functions_use_the_one_rule_and_free_all_returns_the_second_functions_frames(self):
        ok, why = one_rule_verdict(self.text)
        self.assertTrue(ok, why)
        f2 = _function_text(self.text, "static void pcx_present_second(struct lnx *L) {")
        f1 = _function_text(self.text, "static void pcx_present(struct lnx *L, uint64_t *pml4, uint64_t *pdpt) {")
        for name, old, new in (
                ("the second function walks its own tables", "    if (!pcx_build(&e, x, f)) { return; }", "    uint64_t *pt_t = (uint64_t *)phys_to_virt(f->pt); (void)pt_t;\n    if (!pcx_build(&e, x, f)) { return; }"),
                ("the second function takes a frame itself", "    pcx_shape(x);", "    (void)fr_new();\n    pcx_shape(x);"),
                ("the second function no longer derives through the rule", "    if (!pcx_build(&e, x, f)) { return; }", "    if (0) { return; }"),
                ("a second device map in the second function", "    pcx_shape(x);", "    (void)vmm_map_device(x->bar, 0x1000ull, DEV_UC);\n    pcx_shape(x);")):
            self.assertEqual(f2.count(old), 1, name)
            planted = self.text.replace(f2, f2.replace(old, new))
            self.assertFalse(one_rule_verdict(planted)[0], "not red: " + name)
        planted = self.text.replace(f1, f1.replace("    if (!pcx_build(&e, x, 0)) { return; }", "    uint64_t *pdpt_t = pdpt; (void)pdpt_t;\n    if (!pcx_build(&e, x, 0)) { return; }"))
        self.assertNotEqual(planted, self.text)
        self.assertFalse(one_rule_verdict(planted)[0], "not red: the first function walks its own tables")
        lf_old = "&L->pcx.pt, &L->pcn.pd, &L->pcn.pt };"
        self.assertEqual(self.text.count(lf_old), 1)
        self.assertFalse(one_rule_verdict(self.text.replace(lf_old, "&L->pcx.pt };"))[0], "not red: lf[] without the second function's frames")
        self.assertFalse(one_rule_verdict(self.text.replace("&L->pcn.pt };", "&L->pcn.pd };"))[0])

    def test_the_held_strings_are_in_the_source_byte_for_byte(self):
        for s in HELD_WORDS + ("BAR0 lies in the guest's RAM gigabyte", "the PDPT slot of BAR0 is taken", "BAR0 lies in the declared window's 2 MiB",
                               "BAR0 overlaps the first function's window", "out of frames for the window's tables"):
            self.assertIn('"%s"' % s, self.text, s)
        self.assertNotIn("a second mapping is not built", code_of(self.text))      # the replaced refusal is gone from the code
        self.assertIn("BAR0 lies at or above 512 GiB", self.text)
        self.assertIn("#define PCX_PML4_BOUND  0x8000000000ull", self.text)

    def test_what_the_plan_holds_fixed_is_fixed(self):
        for name, h in FIXED_SHA256.items():
            with open(os.path.join(BODY_DIR, name), "rb") as f:
                if name == "idt.c":      # C9-P3m4b RE-POINT: the fixed OBJECT is the base commit's idt.c (it still hashes to the figure), and beside the unit's regions and marked lines idt.c is that file
                    base_idt_old, base_idt = _old_show("src/awigos/body/idt.c"), _git_show("src/awigos/body/idt.c")
                    if base_idt is not None:
                        self.assertEqual(hashlib.sha256(base_idt_old.encode()).hexdigest(), h, name)
                        self.assertEqual(_beside_p3m4b(f.read().decode("utf-8")), _beside_p3m4b(base_idt), name)
                    continue
                self.assertEqual(hashlib.sha256(f.read()).hexdigest(), h, name)
        base_kmain = _git_show("src/awigos/body/kmain.c")      # AWIG-SH1 P5I: kmain.c is the rebase commit's file beside the part's own mark (no typed hash: one guard for one property)
        if base_kmain is not None:
            with open(os.path.join(BODY_DIR, "kmain.c"), encoding="utf-8") as f:
                self.assertEqual(pin_family.beside(f.read(), "sh1_p5i"), pin_family.beside(base_kmain, "sh1_p5i"), "kmain.c")
        base = _git_show("src/awigos/body/vmx.c")
        if base is None:
            self.skipTest("SKIP NO-GIT: the base commit is not in this checkout")
        self.assertEqual(hashlib.sha256(_old_show("src/awigos/body/vmx.c").encode()).hexdigest(), BASE_VMX_SHA256)   # the fixed object the pair is measured against (the old commit's vmx.c)
        for fn_name in ("static const char *pcx_second_why(int wired, uint32_t wline, uint32_t rline, uint32_t pin) {",):
            self.assertEqual(_function_text(self.text, fn_name), _function_text(base, fn_name), "the line gate moved")
        ip6b = re.compile(r"/\* C9-IP6b BEGIN.*?/\* C9-IP6b END \*/", re.S)               # the dvx_ span, the interrupt path, byte-equal to the base
        self.assertEqual([_beside_p3m4b(x) for x in ip6b.findall(self.text)], [_beside_p3m4b(x) for x in ip6b.findall(base)])   # cut on both sides: the base is the rebase commit
        self.assertGreaterEqual(len(ip6b.findall(self.text)), 3)
        tampered = self.text.replace("static void dvx_poll(struct lnx *L) {", "static void dvx_poll(struct lnx *L) {\n    (void)0;", 1)
        self.assertNotEqual([_beside_p3m4b(x) for x in ip6b.findall(tampered)], [_beside_p3m4b(x) for x in ip6b.findall(base)])                 # the comparison can fail

    def test_the_edit_stays_in_the_marked_regions_and_their_marked_hooks(self):
        """Beside the C9-P3k regions and the lines that carry a presentation mark, vmx.c is the base (the P3g0c form): this unit adds no line outside them."""
        base = _git_show("src/awigos/body/vmx.c")
        if base is None:
            self.skipTest("SKIP NO-GIT: the base commit is not in this checkout")
        region = re.compile(r"/\* C9-P3k BEGIN.*?/\* C9-P3k END \*/", re.S)

        def beside(src):
            return "\n".join(ln for ln in region.sub("", _beside_p3m4b(src)).split("\n") if "C9-P3k" not in ln and "C9-P3m1" not in ln)
        self.assertEqual(beside(self.text), beside(base))
        planted = self.text.replace("static void on_cpuid(struct lnx *L) {", "static void on_cpuid(struct lnx *L) {\n    (void)0;", 1)
        self.assertNotEqual(planted, self.text)
        self.assertNotEqual(beside(planted), beside(base))

    def test_the_product_and_each_plant_build_compile_clean(self):
        """-Wall -Wextra with the body's flags, stderr empty (the C9-IP6a standard), for the product and for each plant flag this unit adds or touches."""
        with tempfile.TemporaryDirectory(prefix="p3m3-cc-") as d:
            cf = ("-m64 -mno-red-zone -mno-mmx -mno-sse -mno-sse2 -ffreestanding -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables "
                  "-fno-unwind-tables -nostdlib -O2 -std=gnu11 -Wall -Wextra").split()
            for flag in (None, "PLANT_BOX_NO_WINDOW", "PLANT_BOX_SECOND_FRAMES_KEPT", "PLANT_BOX_SECOND_UNWIRED", "PLANT_BOX_NO_HOSTBRIDGE"):
                r = subprocess.run(["gcc"] + cf + (["-D" + flag] if flag else []) + ["-I", BODY_DIR, "-c", VMX_C, "-o", os.path.join(d, "v.o")], capture_output=True, text=True, timeout=300)
                self.assertEqual((r.returncode, r.stderr), (0, ""), "%s: %s" % (flag, r.stderr[-300:]))

    def test_the_state_stays_one_frame_with_a_margin(self):
        """STOP (d): the two functions' state lives in the one frame of struct lnx. The host sizeof by a probe compile with the body's flags."""
        with tempfile.TemporaryDirectory(prefix="p3m3-size-") as d:
            def sizeof(text):
                c, o = os.path.join(d, "p.c"), os.path.join(d, "p.o")
                with open(c, "w") as f:
                    f.write(text + "\nchar awigos_probe_lnx[sizeof(struct lnx)];\n")
                cf = ("-m64 -mno-red-zone -mno-mmx -mno-sse -mno-sse2 -ffreestanding -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables "
                      "-fno-unwind-tables -nostdlib -O2 -std=gnu11").split()
                r = subprocess.run(["gcc"] + cf + ["-I", BODY_DIR, "-c", c, "-o", o], capture_output=True, text=True, timeout=300)
                if r.returncode != 0:
                    return None, r.stderr[-300:]
                nm = subprocess.run(["nm", "-S", o], capture_output=True, text=True).stdout
                return int([ln.split()[1] for ln in nm.split("\n") if "awigos_probe_lnx" in ln][0], 16), ""
            n, err = sizeof(self.text)
            self.assertIsNotNone(n, err)
            sys.stderr.write("P3M3-SIZEOF struct lnx = %d of 4096 bytes (margin %d; C9-P3m1 closed at 2824)\n" % (n, 4096 - n))
            self.assertLessEqual(n, 4096)
            self.assertGreater(4096 - n, 512)
            n2, err2 = sizeof(self.text.replace("    struct pcx pcn;", "    struct pcx pcn; struct pcx pcm[4];", 1))
            self.assertTrue(n2 is None or n2 > 4096, "the plant fits: %r %r" % (n2, err2))

    def test_the_second_function_is_still_presented_after_the_line_is_decided(self):
        ok, why = p3m1.order_verdict(self.text)
        self.assertTrue(ok, why)


# ═══════════════════════════ THE STAGE: the conditions over a serial (host-pure, so each can be planted) ═══════════════════════════
WINDOW_RE = p3k.WINDOW_RE
POOL_RE = p3e.POOL_RE
W_DECL_NEW, W_DECL_SHARE, W_NEW_NEW = HELD_WORDS
# per shape: the two BOX-PCI-WINDOW lines the box prints, in order (the controller, then the disk): (BAR0, leaves, (pml4, pdpt, pd), tables words) and the frames the box takes for both
SHAPE_EXPECT = {
    "both": ([(0xfebb0000, 4, (0, 3, 501), W_DECL_NEW), (0xfebb4000, 2, (0, 3, 501), W_DECL_SHARE)], 1),
    "two_mib": ([(0xfebb0000, 4, (0, 3, 501), W_DECL_NEW), (0xfe900000, 2, (0, 3, 500), W_DECL_NEW)], 2),
    "gigabyte": ([(0xfebb0000, 4, (0, 3, 501), W_DECL_NEW), (0x7f40000000, 2, (0, 509, 0), W_NEW_NEW)], 3),
}


def windows(serial):
    return [dict(bar=int(m.group(1), 16), size=int(m.group(2), 16), leaves=int(m.group(4)), at=(int(m.group(5)), int(m.group(6)), int(m.group(7))), tables=m.group(8))
            for m in WINDOW_RE.finditer(serial)]


def cond_w(serial, shape, tag="D-c-window"):
    """`BOX-PCI-WINDOW` for each function shows ITS OWN placement and the `tables=` words of the rule (plan A3 D-c), and nothing but the two lines."""
    want, _ = SHAPE_EXPECT[shape]
    got = windows(serial)
    ok = len(got) == len(want) and all((g["bar"], g["leaves"], g["at"], g["tables"]) == w for g, w in zip(got, want))
    return (tag, ok, "windows read %s; expected %s" % ([(hex(g["bar"]), g["leaves"], g["at"], g["tables"]) for g in got], [(hex(w[0]),) + w[1:] for w in want]))


def pool_of(serial):
    m = POOL_RE.search(serial)
    return None if m is None else (int(m.group(1), 16), int(m.group(2), 16))


def stage_conditions(serial, shape):
    """D-a, D-b, D-c of C9-P3m1 (its own readers: both sector lines equal to their images, the interrupt report and both drivers' row, the one stop the guest's HLT with refused equal to
    the P3m1 figure and the pool whole) and D-c's window line of this unit."""
    return p3m1.both_conditions(serial) + [cond_w(serial, shape)]


REPORT_RE = re.compile(r"^(BOX-PCI: |BOX-PCI-WINDOW: |BOX-PCI-IRQ: |BOX-PCI-REGS: when=before-guest|BOX-IRQ-WIRE: )", re.M)


def report_lines(serial):
    """The box's report lines before the guest runs, whole: the two BOX-PCI lines, the two BOX-PCI-WINDOW lines, the two BOX-PCI-IRQ lines, the two before-guest register dumps and
    BOX-IRQ-WIRE. (The after-guest dumps and BOX-PCI-END count what the guest did and move with timing: they are not report lines.)"""
    return [ln for ln in serial.split("\n") if REPORT_RE.match(ln)]


def header_of(serial):
    return p3m1.header_of(serial)


def ceiling_of(shape):
    if shape in ("both", "defslot"):
        return derive10(CONTROL_ELAPSED_S) if shape == "both" else p3m1.ceiling()
    e = NEW_SHAPE_ELAPSED_S.get(shape)
    return PROVISIONAL_S if e is None else derive10(e)


# the first (WATCHED) boot of each new shape ran under the PROVISIONAL 200 s, an estimate; its measured elapsed fixes the repeat ceiling (filled after the watched run, kept in S-*-watched.txt)
NEW_SHAPE_ELAPSED_S = {"two_mib": 47.2, "gigabyte": 42.2}      # two_mib: the watched run S-two-mib-watched-run.txt, 47.2 s under the provisional 200 s -> 100 s; gigabyte: S-gigabyte-stick-watched-run.txt, 42.2 s -> 90 s


# ═══════════════════════════ the host-side driver: a copy of the P3e module's own, guest-gated and lazy ═══════════════════════════
_DRV = {}
_LOG = []
P3L_FIXTURE = p3m1.P3L_FIXTURE


def _driver():
    if "m" not in _DRV:
        spec = importlib.util.spec_from_file_location("_p3e_driver_for_p3m3", p3e.__file__)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        m._WD = WD
        _DRV["m"] = m
    return _DRV["m"]


def _require_guest():
    _driver()._require_guest()


def _facts(label):
    d = _driver()
    r = d._ssh("echo uname=$(uname -r) nested-qemu=$(ps -eo comm | grep -c '^qemu-system') guest-avail-mib=$(free -m | awk '/Mem:/{print $7}')", timeout=60)
    line = "P3M3-FACTS %s %s host-MemAvailable-MiB=%d %s" % (time.strftime("%H:%M:%S"), label, p3l._host_mem_kb() // 1024, r.stdout.decode(errors="replace").strip())
    sys.stderr.write(line + "\n")
    return line


def build_module(tag, stage="both"):
    """The stage's module built on the guest by a fixture's own build.sh: stage `both` is the C9-P3m1 fixture unchanged (the stick and the disk), stage `stick` the C9-P3l fixture unchanged
    (the stick alone: the kernel's NVM Express driver is never loaded, so the disk's window is built and never touched). Returns (guest path, build output)."""
    d = _driver()
    d._seed()
    data = subprocess.run(["tar", "-czf", "-", "--exclude=__pycache__", "-C", ROOT, "tests/fixtures/c9_p3m1_linux", "tests/fixtures/c9_p3l_linux"], capture_output=True, timeout=60, check=True).stdout
    r = d._ssh("mkdir -p %s/clean && tar -xzf - -C %s/clean" % (WD, WD), timeout=120, data=data)
    assert r.returncode == 0, r.stderr.decode(errors="replace")
    kernel = d._kernel()
    out = "%s/mod-%s.img" % (WD, tag)
    folder = "c9_p3m1_linux" if stage == "both" else "c9_p3l_linux"
    r = d._ssh("cd %s/clean/tests/fixtures/%s && bash build.sh %s %s %s" % (WD, folder, kernel, stage, out), timeout=300)
    assert r.returncode == 0, "module build failed: " + r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
    return out, r.stdout.decode(errors="replace")


STICK_DRIVE = "-drive if=none,id=stick,file=%s/stick.img,format=raw,readonly=on -device qemu-xhci -device usb-storage,drive=stick" % WD
NVME_DRIVE = "-drive if=none,id=nvme0,file=%s/nvme.img,format=raw,readonly=on -device nvme,drive=nvme0,serial=%s" % (WD, p3m1.NVME_SERIAL)
SHAPES = {
    "both": STICK_DRIVE + " " + NVME_DRIVE + ",addr=0x8",                                                    # the control: the P3m1 shape, both BARs in one 2 MiB
    "two_mib": STICK_DRIVE + " " + NVME_DRIVE + ",addr=0x8,max_ioqpairs=65535 -device edu,addr=0x9",         # ANOTHER 2 MiB: a 1 MiB disk BAR below the pad, the controller above it (A0-probe run 2)
    "gigabyte": STICK_DRIVE + " " + NVME_DRIVE + ",addr=0x8 -device pci-testdev,addr=0x10,membar=1G -device pci-testdev,addr=0x11,membar=1G",    # ANOTHER GIGABYTE (A0-probe run 5)
    "defslot": STICK_DRIVE + " " + NVME_DRIVE,                                                               # the disk on its default slot: its real line is 10, only line 11 is wired
}
QTRACE = " -trace pci_nvme_mmio_* -trace pci_nvme_err_* -D %s/qlog.txt" % WD       # the nested emulator's own log of the disk's register traffic (the lab's side of the window)
PLANT_NO_WINDOW = "PLANT_BOX_NO_WINDOW"
PLANT_FRAMES_KEPT = "PLANT_BOX_SECOND_FRAMES_KEPT"


def boot_stage(tag, shape, wait_s, plant="", stage="both", trace=False):
    """One boot of the finished box (or of the planted build) with the stage's module and the devices of `shape`. Returns the boot dict plus its facts (and, with `trace`, the nested
    emulator's log of the disk's register traffic)."""
    d = _driver()
    p3l._host_mem_wait()
    before = _facts("before " + tag)
    mod, build_out = build_module(tag, stage)
    out = d._build("p" + re.sub(r"\W+", "_", plant.lower()), plant) if plant else d._build("plain")
    body = d._ssh("sha256sum %s/body.img" % out, timeout=30).stdout.decode(errors="replace").strip()
    for name, data in (("stick.img", p3m1.stick_image()), ("nvme.img", p3m1.nvme_image())):
        w = d._ssh("cat > %s/%s" % (WD, name), data=data, timeout=60)
        assert w.returncode == 0, w.stderr.decode(errors="replace")
    img_before = d._ssh("cd %s && sha256sum stick.img nvme.img" % WD, timeout=30).stdout.decode(errors="replace").strip()
    extra = SHAPES[shape] + (QTRACE if trace else "")
    b = d._boot(out, [mod], tag, wait_s=wait_s, extra=extra)
    img_after = d._ssh("cd %s && sha256sum stick.img nvme.img" % WD, timeout=30).stdout.decode(errors="replace").strip()
    qlog = d._ssh("sudo -n cat %s/qlog.txt 2>/dev/null; true" % WD, timeout=60).stdout.decode(errors="replace") if trace else ""
    after = _facts("after " + tag)
    b = dict(b, body=body, build=build_out, before=before, after=after, extra=extra, wait_s=wait_s, img_before=img_before, img_after=img_after, plant=plant, shape=shape, stage=stage, qlog=qlog)
    _LOG.append((tag, round(b["elapsed"], 1), wait_s))
    if os.environ.get("AWIGOS_P3M3_KEEP") == "1":
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "S-%s.txt" % tag), "w") as f:
            f.write("# boot %s: ended=%s elapsed=%.1f s (ceiling %d s) shape=%s plant=%s stage=%s (qemu launched to the box's stop or the ceiling; the clock starts at the pidfile)\n"
                    % (tag, b["ended"], b["elapsed"], wait_s, shape, plant or "none", stage))
            f.write("# %s\n# %s\n# body %s\n# extra %r\n# images before: %s\n# images after: %s\n" % (before, after, body, extra, img_before.replace("\n", " | "), img_after.replace("\n", " | ")))
            f.write("# build:\n" + "".join("# " + ln + "\n" for ln in build_out.strip().split("\n")))
            f.write(b["serial"])
        if qlog:
            with open(os.path.join(EVID, "S-%s-qemu-trace.txt" % tag), "w") as f:
                f.write("# the nested emulator's own trace of the disk's register traffic (-trace pci_nvme_mmio_* pci_nvme_err_*), boot %s, %d lines\n" % (tag, len(qlog.split("\n"))))
                f.write(qlog)
    return b


def tearDownModule():
    d = _DRV.get("m")
    if d is not None and d._SEEDED["done"]:
        import body_boot_guard as _bbg
        d._ssh("for _pf in $(find %s -name 'qemu*.pid' 2>/dev/null); do _p=$(sudo -n cat $_pf 2>/dev/null); "
               "[ -n \"$_p\" ] && grep -qaF -- $_pf /proc/$_p/cmdline 2>/dev/null && sudo -n kill -9 $_p; done; true" % WD, timeout=60)
        d._ssh(_bbg.remove_own(WD, privileged=True), timeout=120)
    if _LOG:
        sys.stderr.write("\nP3M3-BOOT-LOG (tag, elapsed s, ceiling s) %r\n" % (_LOG,))


def _print_conditions(label, conds, boot=None):
    for cid, ok, why in conds:
        sys.stderr.write("P3M3 %s %s %s: %s\n" % (label, cid, "MET" if ok else "NOT MET", why))
    if boot is not None:
        sys.stderr.write("P3M3 %s elapsed %.1f s of the ceiling %d s (ended=%s)\n" % (label, boot["elapsed"], boot["wait_s"], boot["ended"]))


# ═══════════════════════════ the stick-alone stage and the lab's limit on the gigabyte shape (host-pure readers, so each can be planted) ═══════════════════════════
BOXPCI_REGS_BEFORE_RE = re.compile(r"^BOX-PCI-REGS: when=before-guest real-command=0x([0-9a-f]{16}) real-BAR0=0x([0-9a-f]{16})", re.M)


def real_commands(serial):
    """The REAL command register of each presented function as the firmware left it before the guest ran (the controller's, then the disk's): bit 2 is bus mastering, the device's DMA."""
    return [int(m.group(1), 16) for m in BOXPCI_REGS_BEFORE_RE.finditer(serial)]


def stick_stage_conditions(serial, shape):
    """The stick alone on a finished box that also presents the disk (the disk's driver is never loaded): the stick's lines of C9-P3m1's D-a (the controller, the node, the first sector equal
    to its image), the one stop the guest's own HLT, BOX-POOL whole (every frame either window took came back), both BOX-PCI lines and the window lines of the shape."""
    p = p3m1.pieces(serial)
    stick_ok = all(p[k] for k in p3m1.STICK_PIECES) and p["first32_sda"] == p3m1.stick_image()[:32].hex()
    pool = pool_of(serial)
    stops = re.findall(r"^BOX: guest stopped \(([^)]*)\)$", serial, re.M)
    m = p3e.END_RE.search(serial)
    refused = int(m.group(3)) if m else None
    return [("S-a", stick_ok, "the stick's lines %r and its sector equal to its image: %s" % ({k: p[k] for k in p3m1.STICK_PIECES}, p["first32_sda"] == p3m1.stick_image()[:32].hex())),
            ("S-c", stops == ["HLT"] and pool is not None and pool[0] == pool[1] and len(p3m1.BOXPCI_PRESENTED_RE.findall(serial)) == 2 and refused == p3m1.REFUSED_EXPECT,
             "stops %r; BOX-POOL %r; BOX-PCI presented %d times; BOX-END refused=%s (expected %d, the P3m1 figure)" % (stops, pool, len(p3m1.BOXPCI_PRESENTED_RE.findall(serial)), refused, p3m1.REFUSED_EXPECT)),
            cond_w(serial, shape, "S-window")]


QL_WRITE_RE = re.compile(r"^pci_nvme_mmio_write addr 0x([0-9a-f]+) data 0x([0-9a-f]+) size 4$", re.M)
QL_ERR_RE = re.compile(r"^pci_nvme_err_addr_read addr 0x([0-9a-f]+)$", re.M)


def disk_probe_verdict(serial, qlog):
    """THE LAB'S LIMIT, read: on the gigabyte shape the disk's window is live (the guest's driver programs the device THROUGH the box's new window: the nested emulator's own log carries the
    driver's writes of the admin queue attributes, both queue addresses and the enable bit, and the controller's start succeeds) but the stage cannot read the disk's sector, because the
    firmware (SeaBIOS) cannot initialise a controller placed above 4 GiB and leaves its bus-master bit clear, and the box writes nothing to a device: the controller's first DMA read of the
    guest's admin queue is refused (`pci_nvme_err_addr_read` at the queue address the guest wrote). True when the serial and the log show exactly that."""
    why = []
    p = p3m1.pieces(serial)
    cmds = real_commands(serial)
    if len(cmds) != 2 or not (cmds[0] & 4) or (cmds[1] & 4):
        why.append("the real command registers before the guest (controller, disk) are %r: expected the controller's bus-master bit set and the disk's clear" % ([hex(c) for c in cmds],))
    if not (p["usb"] and p["sda"]) or not p["nvme"]:
        why.append("the stick's controller and the disk's driver did not both start (usb :%d, sda :%d, nvme pci function :%d)" % (p["usb"], p["sda"], p["nvme"]))
    if p["queues"] or p["wait_nvme"] or p["sec_nvme"]:
        why.append("a disk line is present although the lab cannot serve it (%r)" % {k: p[k] for k in p3m1.DISK_PIECES})
    writes = dict((int(a, 16), int(v, 16)) for a, v in QL_WRITE_RE.findall(qlog))
    for off, name in ((0x24, "AQA"), (0x28, "ASQ"), (0x30, "ACQ")):
        if off not in writes:
            why.append("the emulator's log carries no guest write of %s: the driver never reached the device through the window" % name)
    if "wrote MMIO, config controller config=0x460061" not in qlog or "pci_nvme_mmio_start_success" not in qlog:
        why.append("the guest's enable (CC = 0x460061) and the controller's start are not in the emulator's log")
    errs = QL_ERR_RE.findall(qlog)
    if not errs or (0x28 in writes and int(errs[0], 16) != writes[0x28]):
        why.append("the first refused DMA read is not the admin submission queue the guest wrote (%r against ASQ %s)" % (errs[:1], hex(writes.get(0x28, 0))))
    return (not why), ("; ".join(why) if why else "the driver programmed the device through the new window (AQA, ASQ, ACQ, enable: the controller started) and the controller's first DMA read at the queue %s was refused; the disk's bus-master bit was clear before the guest ran" % hex(writes[0x28]))


# ═══════════════════════════ host-only: the kept serials of the stages, each condition shown RED on a mutation (rule 16) ═══════════════════════════
def drop_line(serial, rx):
    return p3m1.drop_line(serial, rx)


class TestTheKeptStageSerials(unittest.TestCase):
    """The unit's own boots, kept as evidence (S-*.txt). The conditions are read over them; each is shown RED beside the green control by a mutation of the kept serial."""

    @classmethod
    def setUpClass(cls):
        cls.both, cls.two = kept("S-both.txt"), kept("S-two-mib.txt")
        cls.two_w, cls.gig_stick = kept("S-two-mib-watched-run.txt"), kept("S-gigabyte-stick.txt")
        cls.gig, cls.qlog = kept("S-gigabyte.txt"), kept("S-gigabyte-qemu-trace.txt")

    def _red(self, serial, shape, cond):
        return dict((c, ok) for c, ok, _ in stage_conditions(serial, shape))[cond]

    def test_the_control_and_the_two_mib_shape_are_green_and_the_control_is_byte_equal_to_p3m1s(self):
        for s, shape in ((self.both, "both"), (self.two, "two_mib"), (self.two_w, "two_mib")):
            conds = stage_conditions(s, shape)
            self.assertTrue(all(ok for _, ok, _ in conds), conds)
            self.assertTrue(p3m1.line_bytes_agree(s))
            pool = pool_of(s)
            self.assertEqual(pool[0], pool[1])
        self.assertEqual(report_lines(self.both), report_lines(_read(os.path.join(p3m1.EVID_DIR, "S-both.txt"))))
        self.assertEqual(len(report_lines(self.both)), 9)               # two BOX-PCI, two BOX-PCI-WINDOW, two BOX-PCI-IRQ, two before-guest register dumps, BOX-IRQ-WIRE
        # the report lines of the 2 MiB shape differ from the control's in the disk's window and its before-guest registers, and nowhere else's keys
        self.assertNotEqual(report_lines(self.two), report_lines(self.both))
        self.assertEqual([ln for ln in report_lines(self.two) if ln.startswith("BOX-PCI-WINDOW")][0], [ln for ln in report_lines(self.both) if ln.startswith("BOX-PCI-WINDOW")][0])

    def test_the_ceilings_follow_the_rule_and_the_first_boot_of_each_new_shape_was_provisional(self):
        self.assertEqual(ceiling_of("both"), 90)                              # derive10(44.4)
        self.assertEqual(ceiling_of("two_mib"), derive10(47.2))
        self.assertEqual(ceiling_of("gigabyte"), derive10(42.2))
        h = header_of(self.two_w)
        self.assertEqual((h[0], h[1], h[2]), ("marker", 47.2, PROVISIONAL_S))   # the WATCHED run, under the provisional 200 s, an estimate
        hs = header_of(kept("S-gigabyte-stick-watched-run.txt"))
        self.assertEqual((hs[0], hs[1], hs[2]), ("marker", 42.2, PROVISIONAL_S))
        for s, shape in ((self.both, "both"), (self.two, "two_mib")):
            h = header_of(s)
            self.assertEqual((h[0], h[2]), ("marker", ceiling_of(shape)))
            self.assertLess(h[1], h[2])
        h = header_of(self.gig_stick)
        self.assertEqual((h[0], h[2]), ("marker", ceiling_of("gigabyte")))
        self.assertLess(h[1], h[2])

    def test_the_images_are_read_only_and_equal_before_and_after_in_every_kept_boot(self):
        for name in ("S-both.txt", "S-two-mib.txt", "S-gigabyte-stick.txt", "S-gigabyte.txt", "S-plant-no-window.txt", "S-plant-frames-kept.txt", "S-defslot.txt"):
            s = kept(name)
            m, n = re.search(r"^# images before: (.*)$", s, re.M), re.search(r"^# images after: (.*)$", s, re.M)
            self.assertEqual(m.group(1), n.group(1), name)
            self.assertIn(p3l.STICK_IMAGE_SHA256, m.group(1))
            self.assertIn(p3m1.NVME_IMAGE_SHA256, m.group(1))
            self.assertEqual(len(re.findall(r"uname=6\.8\.0-134-generic", s)), 2, name)

    def test_the_window_condition_reds_on_each_wrong_placement_and_word(self):
        s = self.two
        lines = [ln for ln in s.split("\n") if ln.startswith("BOX-PCI-WINDOW")]
        self.assertEqual(len(lines), 2)
        for name, bad in (
                ("the disk's page directory slot is the controller's", s.replace(lines[1], lines[1].replace("pd[500]", "pd[501]"))),
                ("the disk is said to share the first function's table", s.replace(lines[1], lines[1].replace("tables=declared window's pd, new pt", "tables=declared window's pd, the first function's pt"))),
                ("the disk's gigabyte is wrong", s.replace(lines[1], lines[1].replace("pdpt[3]", "pdpt[4]"))),
                ("the disk's window has no leaves", s.replace(lines[1], lines[1].replace("leaves=2", "leaves=0"))),
                ("the disk's window line is gone", drop_line(s, r"^BOX-PCI-WINDOW: BAR0=0x0*fe900000")),
                ("the controller's window line is gone", drop_line(s, r"^BOX-PCI-WINDOW: BAR0=0x0*febb0000"))):
            self.assertNotEqual(bad, s, name)
            self.assertFalse(self._red(bad, "two_mib", "D-c-window"), "not red: " + name)
        self.assertFalse(self._red(self.both, "two_mib", "D-c-window"))      # the control is not the 2 MiB shape: the check tells them apart
        self.assertFalse(self._red(self.two, "both", "D-c-window"))

    def test_the_pool_condition_reds_when_the_second_functions_frame_does_not_come_back(self):
        s = self.two
        before, after = pool_of(s)
        bad = re.sub(r"(BOX-POOL: free frames before=0x[0-9a-f]+ after=0x)[0-9a-f]+", lambda m: m.group(1) + "%08x" % (after - 1), s)
        self.assertNotEqual(bad, s)
        self.assertFalse(self._red(bad, "two_mib", "D-c"))
        self.assertTrue(self._red(s, "two_mib", "D-c"))

    def test_the_stage_conditions_of_c9_p3m1_still_red_on_the_kept_2_mib_serial_when_a_piece_is_dropped(self):
        s = self.two
        for name, bad in (("the disk's sector line dropped", drop_line(s, r"-SECTOR /dev/nvme0n1")),
                          ("the stick's sector line dropped", drop_line(s, r"-SECTOR /dev/sda")),
                          ("the queues line dropped", drop_line(s, r"1/0/0 default/read/poll queues")),
                          ("a zero report", re.sub(r"BOX-IRQ-DEV: line=11 host-received=\d+ injected=\d+ handled=\d+", "BOX-IRQ-DEV: line=11 host-received=0 injected=0 handled=0", s))):
            self.assertNotEqual(bad, s, name)
            self.assertFalse(all(ok for _, ok, _ in stage_conditions(bad, "two_mib")), "not red: " + name)

    def test_the_gigabyte_stick_stage_is_green_and_each_condition_can_fail(self):
        s = self.gig_stick
        conds = stick_stage_conditions(s, "gigabyte")
        self.assertTrue(all(ok for _, ok, _ in conds), conds)
        pool = pool_of(s)
        self.assertEqual(pool[0], pool[1])
        lines = [ln for ln in s.split("\n") if ln.startswith("BOX-PCI-WINDOW")]
        self.assertEqual(len(lines), 2)
        self.assertIn("pml4[0] pdpt[509] pd[0] tables=new pd, new pt", lines[1])
        for name, bad, cond in (
                ("the pool not whole", re.sub(r"(BOX-POOL: free frames before=0x[0-9a-f]+ after=0x)[0-9a-f]+", lambda m: m.group(1) + "%08x" % (pool[1] - 2), s), "S-c"),
                ("the stick's sector dropped", drop_line(s, r"-SECTOR /dev/sda"), "S-a"),
                ("the disk's window said to share a table", s.replace(lines[1], lines[1].replace("tables=new pd, new pt", "tables=declared window's pd, the first function's pt")), "S-window"),
                ("the disk's window in the wrong gigabyte", s.replace(lines[1], lines[1].replace("pdpt[509]", "pdpt[3]")), "S-window"),
                ("a stop that is not the guest's halt", s.replace("BOX: guest stopped (HLT)", "BOX: guest stopped (EPT violation)"), "S-c")):
            self.assertNotEqual(bad, s, name)
            self.assertFalse(dict((c, ok) for c, ok, _ in stick_stage_conditions(bad, "gigabyte"))[cond], "not red: " + name)

    def test_the_labs_limit_on_the_gigabyte_shape_is_read_from_the_serial_and_the_emulators_own_log(self):
        ok, why = disk_probe_verdict(self.gig, self.qlog)
        self.assertTrue(ok, why)
        self.assertEqual(header_of(self.gig)[0], "ceiling")
        # the first boot of that shape (the whole stage, under the provisional 200 s) is the same limit seen from the stage's side: no queues line, no node, no sector, the serial at the ceiling
        first = kept("S-gigabyte-first-full-stage-no-disk-sector.txt")
        p = p3m1.pieces(first)
        self.assertTrue(p["usb"] and p["sda"] and p["nvme"])
        self.assertFalse(p["queues"] or p["wait_nvme"] or p["sec_nvme"])
        self.assertEqual(header_of(first)[0], "ceiling")
        self.assertFalse(p3m1.cond_a(first)[1])
        # each half of the reading can fail
        w = [int(a, 16) for a, v in QL_WRITE_RE.findall(self.qlog) if a == "28"]
        for name, s, q in (
                ("the disk's bus-master bit set", re.sub(r"(BOX-PCI-REGS: when=before-guest real-command=0x)0*103( real-BAR0=0x0*7f40000004)", r"\g<1>0000000000000107\2", self.gig), self.qlog),
                ("no guest write of the admin queue attributes", self.gig, re.sub(r"^pci_nvme_mmio_write addr 0x24 .*$", "", self.qlog, flags=re.M)),
                ("no guest write of the submission queue", self.gig, re.sub(r"^pci_nvme_mmio_write addr 0x28 .*$", "", self.qlog, flags=re.M)),
                ("no enable", self.gig, self.qlog.replace("config=0x460061", "config=0x460060")),
                ("the refused read is elsewhere", self.gig, re.sub(r"(pci_nvme_err_addr_read addr 0x)[0-9a-f]+", r"\g<1>1000", self.qlog)),
                ("no refused read", self.gig, re.sub(r"^pci_nvme_err_addr_read .*$", "", self.qlog, flags=re.M)),
                ("a queues line present", self.gig + "\nGCON: [    9.000000] nvme nvme0: 1/0/0 default/read/poll queues\n", self.qlog)):
            self.assertNotEqual((s, q), (self.gig, self.qlog), name)
            self.assertFalse(disk_probe_verdict(s, q)[0], "not red: " + name)
        self.assertTrue(w)

    def test_the_gigabyte_shape_meets_the_five_halves_and_each_can_fail(self):
        stick, probe, ql = self.gig_stick, self.gig, self.qlog
        halves = five_halves(stick, probe, ql)
        self.assertEqual([h for h, ok, _ in halves if not ok], [], halves)
        self.assertEqual(len(halves), 5)
        self.assertEqual(stick_stage_conditions(stick, "gigabyte")[1][1], True)           # D-c: the stop, the pool and the refused figure of P3m1
        regs = re.search(r"(BOX-PCI-REGS: when=before-guest real-command=0x)0*103( real-BAR0=0x0*7f40000004)", probe)
        self.assertIsNotNone(regs)
        for name, args, half in (
                ("the disk's window said to be in the wrong gigabyte (probe boot)", (stick, probe.replace("pdpt[509]", "pdpt[3]"), ql), "a-window-lines"),
                ("no guest register write in the trace", (stick, probe, re.sub(r"^pci_nvme_mmio_write addr 0x30 .*$", "", ql, flags=re.M)), "b-register-writes-and-start"),
                ("the controller never started", (stick, probe, ql.replace("pci_nvme_mmio_start_success", "pci_nvme_mmio_start_failed")), "b-register-writes-and-start"),
                ("the disk's bus-master bit set", (stick, probe.replace(regs.group(0), regs.group(1) + "0000000000000107" + regs.group(2)), ql), "c-command-registers"),
                ("the stick's pool not whole", (re.sub(r"(BOX-POOL: free frames before=0x[0-9a-f]+ after=0x)[0-9a-f]+", lambda m: m.group(1) + "0000ee00", stick), probe, ql), "d-stick-read-window-built-pool-equal"),
                ("the stick's refused figure moved", (re.sub(r"refused=100 ", "refused=106 ", stick), probe, ql), "d-stick-read-window-built-pool-equal"),
                ("the disk probe shows a queues line", (stick, probe + "\nGCON: [    9.000000] nvme nvme0: 1/0/0 default/read/poll queues\n", ql), "e-lab-limit-named")):
            self.assertNotEqual(args, (stick, probe, ql), name)
            got = dict((h, ok) for h, ok, _ in five_halves(*args))
            self.assertFalse(got[half], "not red: " + name)

    def test_plant_no_window_reds_the_stage_by_an_exit_at_the_first_touch(self):
        s = kept("S-plant-no-window.txt")
        conds = stage_conditions(s, "two_mib")
        self.assertFalse(dict((c, ok) for c, ok, _ in conds)["D-a"])
        self.assertFalse(dict((c, ok) for c, ok, _ in conds)["D-c-window"])
        p = p3m1.pieces(s)
        self.assertEqual([k for k in p3m1.DISK_PIECES if p[k]], [])
        self.assertEqual(re.findall(r"^BOX: guest stopped \(([^)]*)\)$", s, re.M), ["EPT violation"])
        self.assertTrue(all(w["leaves"] == 0 for w in windows(s)))
        self.assertEqual(len(windows(s)), 2)                                  # both windows were built and reported: only the leaves are gone
        self.assertEqual(plant_of(s), "PLANT_BOX_NO_WINDOW")

    def test_plant_frames_kept_reds_the_pool_beside_the_green_gigabyte_stick_boot(self):
        s = kept("S-plant-frames-kept.txt")
        conds = dict((c, ok) for c, ok, _ in stick_stage_conditions(s, "gigabyte"))
        self.assertTrue(conds["S-a"] and conds["S-window"])
        self.assertFalse(conds["S-c"])
        b, a = pool_of(s)
        self.assertEqual(b - a, 2)                                            # the second function's page directory and page table
        self.assertEqual(plant_of(s), "PLANT_BOX_SECOND_FRAMES_KEPT")
        self.assertEqual(plant_of(self.gig_stick), "none")

    def test_the_ruled_choice_still_holds_on_the_finished_box(self):
        s = kept("S-defslot.txt")
        ok, why = p3m1.ruled_choice(s)
        self.assertTrue(ok, why)
        self.assertEqual(header_of(s)[0], "marker")
        self.assertFalse(p3m1.ruled_choice(self.two)[0])                      # the green shape is not the ruled-choice shape
        bad = s.replace("real-interrupt-line=10 wired-line=11", "real-interrupt-line=11 wired-line=11")
        self.assertNotEqual(bad, s)
        self.assertFalse(p3m1.ruled_choice(bad)[0])


def plant_of(serial):
    m = re.search(r"^# boot \S+: .* plant=(\S+) ", serial, re.M)
    return None if m is None else m.group(1)


def five_halves(stick_serial, probe_serial, qlog):
    """THE ANOTHER-GIGABYTE SHAPE'S ACCEPTANCE (plan re-mint 2, archi :7407): five halves in place of D-a's disk sector line and D-b's second driver row, D-c and D-d in full.
    (a) the window lines of the shape (read on BOTH boots); (b) the trace of the guest's register writes through the window and the controller starting; (c) the box's `BOX-PCI-REGS
    real-command=` line showing 0x103 for the disk beside the controller's 0x107; (d) the stock kernel reading the STICK's sector in the same shape with the disk window built, BOX-POOL equal,
    the stop the guest's HLT and BOX-END refused equal to the P3m1 figure (D-c); (e) the disk probe naming the lab limit. Returns [(half, ok, why)]."""
    out = []
    wa, wb = cond_w(stick_serial, "gigabyte"), cond_w(probe_serial, "gigabyte")
    out.append(("a-window-lines", wa[1] and wb[1], "stick boot %s; probe boot %s" % (wa[1], wb[1])))
    writes = dict((int(a, 16), int(v, 16)) for a, v in QL_WRITE_RE.findall(qlog))
    b_ok = all(k in writes for k in (0x24, 0x28, 0x30)) and "wrote MMIO, config controller config=0x460061" in qlog and "pci_nvme_mmio_start_success" in qlog
    out.append(("b-register-writes-and-start", b_ok, "guest writes at %s; enable and start in the log: %s" % ([hex(k) for k in sorted(writes)], b_ok)))
    cmds = real_commands(probe_serial)
    out.append(("c-command-registers", len(cmds) == 2 and cmds[0] == 0x107 and cmds[1] == 0x103, "real-command before the guest: %s (controller, disk)" % ([hex(c) for c in cmds],)))
    sc = dict((c, ok) for c, ok, _ in stick_stage_conditions(stick_serial, "gigabyte"))
    out.append(("d-stick-read-window-built-pool-equal", all(sc.values()), "stick stage conditions %r" % (sc,)))
    ok, why = disk_probe_verdict(probe_serial, qlog)
    out.append(("e-lab-limit-named", ok, why))
    return out


# ═══════════════════════════ guest-gated: the boots (one boot per class, so each can be run alone under both locks) ═══════════════════════════
class _StageBoot(unittest.TestCase):
    TAG = SHAPE = PLANT = None
    STAGE = "both"
    TRACE = False
    boot = None

    @classmethod
    def setUpClass(cls):
        _require_guest()
        cls.boot = boot_stage(cls.TAG, cls.SHAPE, cls.WAIT_S if hasattr(cls, "WAIT_S") else ceiling_of(cls.SHAPE), cls.PLANT or "", cls.STAGE, cls.TRACE)

    def _images_unchanged(self):
        self.assertEqual(self.boot["img_before"], self.boot["img_after"])
        self.assertIn(p3l.STICK_IMAGE_SHA256, self.boot["img_before"])
        self.assertIn(p3m1.NVME_IMAGE_SHA256, self.boot["img_before"])

    def _uname_around(self):
        for k in ("before", "after"):
            self.assertIn("uname=6.8.0-134-generic", self.boot[k])

    def _green(self):
        conds = stage_conditions(self.boot["serial"], self.SHAPE)
        _print_conditions(self.TAG.upper(), conds, self.boot)
        self.assertLess(self.boot["elapsed"], self.boot["wait_s"])                      # D-d
        self.assertEqual(self.boot["ended"], "marker")
        for cid, ok, why in conds:
            self.assertTrue(ok, "%s NOT MET: %s" % (cid, why))
        self.assertTrue(p3m1.line_bytes_agree(self.boot["serial"]))
        pool = pool_of(self.boot["serial"])
        self.assertIsNotNone(pool)
        self.assertEqual(pool[0], pool[1], "BOX-POOL: the frames the windows took came back")
        self._images_unchanged()
        self._uname_around()


class TestStageControl(_StageBoot):
    TAG, SHAPE = "both", "both"

    def test_the_control_is_the_p3m1_shape_and_its_report_lines_are_byte_equal_to_p3m1s(self):
        self._green()
        ref = _read(os.path.join(p3m1.EVID_DIR, "S-both.txt"))
        self.assertEqual(report_lines(self.boot["serial"]), report_lines(ref))


class TestStageAnotherTwoMiB(_StageBoot):
    TAG, SHAPE = "two-mib", "two_mib"

    def test_the_disk_in_another_2_mib_is_presented_and_both_sectors_are_read(self):
        self._green()
        pool = pool_of(self.boot["serial"])
        sys.stderr.write("P3M3 TWO-MIB BOX-POOL before=%#x after=%#x (the second function took a page table of its own in the declared page directory; returned)\n" % pool)


class TestStageGigabyteStick(_StageBoot):
    TAG, SHAPE, STAGE = "gigabyte-stick", "gigabyte", "stick"

    def test_the_disks_own_gigabyte_is_built_and_returned_while_the_stock_kernel_reads_the_stick(self):
        conds = stick_stage_conditions(self.boot["serial"], self.SHAPE)
        _print_conditions("GIGABYTE-STICK", conds, self.boot)
        self.assertEqual(self.boot["ended"], "marker")
        self.assertLess(self.boot["elapsed"], self.boot["wait_s"])
        for cid, ok, why in conds:
            self.assertTrue(ok, "%s NOT MET: %s" % (cid, why))
        pool = pool_of(self.boot["serial"])
        sys.stderr.write("P3M3 GIGABYTE-STICK BOX-POOL before=%#x after=%#x (three frames taken by the two windows: one page table, one page directory and one page table; all returned)\n" % pool)
        self._images_unchanged()
        self._uname_around()


class TestStageGigabyteDiskProbe(_StageBoot):
    TAG, SHAPE, TRACE = "gigabyte", "gigabyte", True
    WAIT_S = 90                                       # the probe is ENDED by its ceiling (the guest's driver waits for a completion that cannot come): 90 s, an estimate, labelled

    def test_the_window_is_live_and_the_labs_limit_is_the_firmwares_unset_bus_master_bit(self):
        serial = self.boot["serial"]
        ok, why = disk_probe_verdict(serial, self.boot["qlog"])
        _print_conditions("GIGABYTE-DISK-PROBE", [("lab-limit", ok, why), cond_w(serial, "gigabyte")], self.boot)
        self.assertTrue(ok, why)
        self.assertTrue(cond_w(serial, "gigabyte")[1])
        self.assertEqual(self.boot["ended"], "ceiling")
        self._images_unchanged()
        self._uname_around()


class TestPlantNoWindow(_StageBoot):
    TAG, SHAPE, PLANT = "plant-no-window", "two_mib", PLANT_NO_WINDOW

    def test_the_leaves_left_out_end_the_guest_at_its_first_touch_and_the_disks_lines_are_absent(self):
        serial = self.boot["serial"]
        conds = stage_conditions(serial, self.SHAPE)
        _print_conditions("PLANT-NO-WINDOW", conds, self.boot)
        d = dict((c, ok) for c, ok, _ in conds)
        self.assertFalse(d["D-a"])
        p = p3m1.pieces(serial)
        self.assertEqual([k for k in p3m1.DISK_PIECES if p[k]], [], "the disk's lines are absent")
        stops = re.findall(r"^BOX: guest stopped \(([^)]*)\)$", serial, re.M)
        self.assertTrue(stops == ["EPT violation"] or (stops == [] and self.boot["ended"] == "ceiling"), "a NAMED stop (the EPT violation at the window's first touch) or the ceiling: %r %s" % (stops, self.boot["ended"]))
        self.assertEqual(len(windows(serial)), 2)                                      # the box built and reported both windows: only the leaves are gone
        self.assertTrue(all(w["leaves"] == 0 for w in windows(serial)))


class TestPlantFramesKept(_StageBoot):
    TAG, SHAPE, PLANT, STAGE = "plant-frames-kept", "gigabyte", PLANT_FRAMES_KEPT, "stick"

    def test_the_second_functions_frames_not_returned_red_the_pool_beside_the_green_gigabyte_stick_boot(self):
        serial = self.boot["serial"]
        conds = stick_stage_conditions(serial, self.SHAPE)
        _print_conditions("PLANT-FRAMES-KEPT", conds, self.boot)
        d = dict((c, ok) for c, ok, _ in conds)
        self.assertTrue(d["S-a"] and d["S-window"], "the stage itself works: only the pool is wrong")
        self.assertFalse(d["S-c"])
        before, after = pool_of(serial)
        self.assertEqual(before - after, 2, "the second function's page directory and page table were not returned")


class TestRuledChoiceStillMet(_StageBoot):
    TAG, SHAPE = "defslot", "defslot"

    def test_the_disk_on_its_default_slot_is_still_left_absent_with_the_mismatch_named(self):
        ok, why = p3m1.ruled_choice(self.boot["serial"])
        _print_conditions("DEFSLOT", [("ruled-choice", ok, why)], self.boot)
        self.assertTrue(ok, why)
        self.assertLess(self.boot["elapsed"], self.boot["wait_s"])
        self.assertEqual(self.boot["ended"], "marker")


if __name__ == "__main__":
    unittest.main()
