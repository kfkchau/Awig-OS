# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body, at bring-up, reading PCI configuration space by port I/O and recording what it read as observation rows through the
# emitter that already records the USB and NVMe controllers' rows; this unit adds the same rows for the other mass-storage
# controllers, the SATA/AHCI, IDE, SCSI and RAID classes, and a line of the end-of-boot summary). The code is read-only toward
# the machine. Builds and boots the body in the pinned lab guest's nested emulator only, never on real hardware.
# NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3g0e acceptance — THE REAL MACHINE'S OTHER STORAGE CONTROLLERS ANSWER THEIR INTERRUPT PIN AND CAPABILITIES ON THE SCREEN
(planning/exec/C9-P3g0e-THE-REAL-MACHINES-OTHER-STORAGE-CONTROLLERS-ANSWER-THEIR-INTERRUPT-PIN-AND-CAPABILITIES-ON-THE-SCREEN.md,
sha256 daad4d26ca170906a352bff4fd38ccc50015961577e19ebd24cf4c931196f440).

The boot scan (C9-P3g0c, C9-P3g0d) recorded the interrupt line and pin, the command and status words, BAR0 and the capability
ids of the USB controller and of an NVM Express controller; a machine whose disk is a SATA/AHCI, IDE, SCSI or RAID controller
got its id and class and nothing more. For each function whose base class is 0x01 (mass storage) but is not 0x010802, up to
four, it now writes two rows (`pci-stor`, `pci-stor-caps`) with the SAME field names the xHCI's and the NVMe's rows use, and
the end-of-boot summary shows the count (`stor=<n>` after `nvme=<n>` on the `pci functions=` line) and one
`stor <bdf> class= command= line= pin= caps=` line per function, at most two, then a count. Configuration space only: nothing
is read from a controller's memory registers or BARs.

CLASSES
  TestSourceShape      host: the edit lives in the marked region; diskcheck.c beside the region, kmain.c and the files the plan
                       forbids are byte-equal to BASE_COMMIT (vmx.c to its P3m1 hash); the caps walker is ONE function for the
                       rows and ONE for the summary; the region still writes no device; the row kinds and their field names;
                       both plants exist; the ROW-KINDS.txt listing equals the source's kinds. Each check has a plant that reds it.
  TestFiledCells       host: the checkers run on the cell serials FILED in the evidence folder: the storage rows equal the
                       emulator's own `info pci` (IRQ, pin) and its own read of the function's configuration space through the
                       emulated I/O ports (class, line, pin, command, status, capability ids); the cell with no mass-storage
                       controller prints stor=0 and no row; the two plants red their cells; the xHCI trio and the NVMe trio and
                       their summary lines are byte-equal to the C9-P3g0d cells of the same shape; every row within 256 bytes;
                       the summary block within 24 lines and 150 columns, last.
  TestGuestCells       guest: the same checkers on fresh boots.
This module starts no nested emulator of its own: its boots go through the P2a and O01B helpers, which hold the guest lock and
their own pidfile (tests/body_boot_guard.py).
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3g0e_the_real_machines_other_storage_answers -v
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from)
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import body_boot_guard as bbg  # noqa: E402,F401
import test_c9_p3g0c_the_real_machines_own_answers as g0c  # noqa: E402
import test_c9_p3g0d_the_real_machines_disk_answers as g0d  # noqa: E402

EVID = os.path.join(ROOT, "planning", "evidence",
                    "C9-P3g0e-THE-REAL-MACHINES-OTHER-STORAGE-CONTROLLERS-ANSWER-THEIR-INTERRUPT-PIN-AND-CAPABILITIES-ON-THE-SCREEN")
CELLS = os.path.join(EVID, "cells")
OLD_CELLS = g0d.CELLS            # the C9-P3g0d cells: the before side of the trio equality
DISKCHECK_C = g0c.DISKCHECK_C
KMAIN_C = g0c.KMAIN_C

# the tree before this unit's first edit (src/awigos/body is byte-equal to it outside diskcheck.c's marked region)
# AWIG-RENAME-BULK: BASE_COMMIT stays the unit's own (pre-rename) base and is read ONLY for the fixed object below (the old vmx.c and its P3m1 hash);
# every comparison with the head reads the rebase commit instead (the same tree but for the rename's words and paths, plus the marked units landed since).
BASE_COMMIT = "c6749272a927318a748bfcc190012fb5eb45901e"
REBASE = rebase_pin.REBASE_COMMIT
VMX_P3M1_SHA256 = "7e0565fd1172a3414b58d48b0125560a044ad74aaebfc3a095787f7d0b33b347"

STOR_KINDS = ("pci-stor", "pci-stor-caps")
STOR_FIELDS = {"pci-stor": ["source", "bdf", "class", "command", "status", "int_line", "int_pin"],
               "pci-stor-caps": ["source", "bdf", "caps", "dmar"]}
XHCI_KINDS = g0d.XHCI_KINDS
NVME_KINDS = g0d.NVME_KINDS
MAX_STOR = 4
SHOWN_STOR = 2
SUMMARY_PREFIX = g0c.SUMMARY_PREFIX
ROW_BOUND = g0c.ROW_BOUND
NVME_CLASS = "0x010802"

FILES_THAT_MUST_NOT_MOVE = g0d.FILES_THAT_MUST_NOT_MOVE   # build.sh boot.S pmm.c vmm.c vmx.c idt.c console.c attestation.py + kmain.c


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(REBASE, rel) if era_base.commit_present(REBASE) else None


def _old_show(rel):
    """rel at the unit's own pre-rename BASE_COMMIT (a fixed historical object, read through the era reader)."""
    return era_base.base_text(BASE_COMMIT, rel)


_GIT_OK = era_base.commit_present(REBASE)


# ============================================================================================
# THE SERIAL AND THE EMULATOR'S OWN LISTING, READ (the checkers; each is run on a filed cell and on a fresh boot)
# ============================================================================================
def stor_rows(serial):
    """{kind: [payload dict]} for the two storage kinds, in print order."""
    out = {k: [] for k in STOR_KINDS}
    for d, _t in g0c.scan_rows(serial):
        if d["device"] in out:
            out[d["device"]].append(d)
    return out


def rows_text(serial, kinds):
    return g0d.rows_text(serial, kinds)


# the emulator's own names for the mass-storage classes (its `info pci` prints a class it has no name for as `Class <decimal>`)
STOR_NAMES = ("SCSI controller", "SCSI storage controller", "IDE controller", "Floppy controller", "IPI controller", "RAID controller",
              "ATA controller", "SATA controller", "SAS controller", "Storage controller", "Mass storage controller")


def stor_in_info_pci(text):
    """{bdf: entry} for the functions the emulator lists as a mass-storage controller OTHER than NVM Express. A name from STOR_NAMES, or
    `Class <n>` with n in 256..511 (base class 0x01 in decimal) except 264 (0x0108, the NVM Express subclass, which has its own rows)."""
    out = {}
    for b, f in g0d.info_pci_functions(text).items():
        d = f["desc"]
        m = re.match(r"Class (\d+)$", d)
        if d in STOR_NAMES or (m and 256 <= int(m.group(1)) <= 511 and int(m.group(1)) != 264):
            out[b] = f
    return out


def summary_stor_lines(serial):
    return [ln for ln in g0c.summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "stor ")]


def summary_stor_count(serial):
    ln = g0d.summary_pci_functions_line(serial)
    m = re.search(r" nvme=\d+ stor=(\d+)$", ln or "")
    return int(m.group(1)) if m else None


def parse_summary_stor(line):
    """{"bdf","class","command","line","pin","caps"} from `P3G0C-SUMMARY: stor 00:1f.2 class=010601 command=0x7 line=0xa pin=1 caps=...`."""
    m = re.match(re.escape(SUMMARY_PREFIX) + r"stor ([0-9a-f]{2}:[0-9a-f]{2}\.\d) class=([0-9a-f]{6}) command=(0x[0-9a-f]+) "
                 r"line=(0x[0-9a-f]+) pin=(\d+) caps=(.*)$", line)
    if not m:
        return None
    return {"bdf": m.group(1), "class": m.group(2), "command": int(m.group(3), 16), "line": int(m.group(4), 16),
            "pin": int(m.group(5)), "caps": m.group(6)}


def expected_dmar(serial, bdf):
    """the `dmar` field the body must print for a function: the translation units whose scope names it (an endpoint scope row), then every unit
    that covers all devices of segment 0, else `none` (the form pg_dmar_field prints); read from the SAME serial's own fw-dmar rows."""
    out = ""
    for d, _ in g0c.scan_rows(serial):
        if d["device"] == "fw-dmar-scope" and d.get("type") == 1 and d.get("bdf") == bdf:
            out += ("rmrr" if "RMRR" in d.get("source", "") else "drhd") + "%d " % d["unit"]
    for d, _ in g0c.scan_rows(serial):
        if d["device"] == "fw-dmar-unit" and d.get("include_pci_all") and d.get("segment") == 0:
            out += "drhd%d(all) " % d["unit"]
    return out or "none"


def check_stor_cell(serial, infopci, cfgs):
    """Every storage finding of one boot against the emulator's own listing. `cfgs` is {bdf: dump text}. Returns a list of problems; an
    empty list means the rows and the summary equal the emulator's `info pci` and its own read of the function's configuration space. A
    plant (a wrong pin offset, a dropped walk branch) must make this list non-empty -- the check can fail."""
    bad = []
    listed = stor_in_info_pci(infopci)
    rows = stor_rows(serial)
    walked = [d["bdf"] for d, _ in g0c.scan_rows(serial)
              if d["device"] == "pci-fn" and d.get("class", "").startswith("0x01") and d.get("class") != NVME_CLASS]
    if sorted(walked) != sorted(listed):
        bad.append("pci-fn rows of base class 0x01 (not %s) %s != the emulator's mass-storage functions %s" % (NVME_CLASS, sorted(walked), sorted(listed)))
    first = walked[:MAX_STOR]   # the walk's print order; it keeps the first four
    for kind in STOR_KINDS:
        got = [d["bdf"] for d in rows[kind]]
        if got != first:
            bad.append("%s rows for %s, expected %s (the first %d the walk found)" % (kind, got, first, MAX_STOR))
    n = summary_stor_count(serial)
    if n != len(listed):
        bad.append("summary stor=%r, the emulator lists %d" % (n, len(listed)))
    shown = [parse_summary_stor(ln) for ln in summary_stor_lines(serial)]
    if len(shown) != min(len(listed), SHOWN_STOR) or any(s is None for s in shown):
        bad.append("summary shows %d stor lines, expected %d (a line that did not parse counts)" % (len(shown), min(len(listed), SHOWN_STOR)))
    if [s["bdf"] for s in shown if s] != first[:SHOWN_STOR]:
        bad.append("summary stor lines are for %s, expected %s" % ([s["bdf"] for s in shown if s], first[:SHOWN_STOR]))
    more = [ln for ln in g0c.summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "stor: ")]
    want_more = max(len(listed) - SHOWN_STOR, 0)
    if want_more:
        if more != [SUMMARY_PREFIX + "stor: %d more not listed" % want_more]:
            bad.append("summary 'more not listed' line is %r, expected %d more" % (more, want_more))
    elif more:
        bad.append("summary says more storage controllers are not listed, none are")
    for bdf in first:
        e = listed.get(bdf)
        r0 = next((d for d in rows["pci-stor"] if d["bdf"] == bdf), None)
        r1 = next((d for d in rows["pci-stor-caps"] if d["bdf"] == bdf), None)
        if not (r0 and r1) or e is None:
            continue
        for kind, row in (("pci-stor", r0), ("pci-stor-caps", r1)):
            keys = [k for k in row if k not in ("kind", "device", "present")]
            if keys != STOR_FIELDS[kind]:
                bad.append("%s field order for %s: %s" % (kind, bdf, keys))
        want_line, want_pin = ("0x%02x" % e["irq"], "0x%02x" % e["pin"]) if e["irq"] is not None else (None, "0x00")
        if want_line is not None and r0["int_line"] != want_line:
            bad.append("%s int_line %s != info pci IRQ %s" % (bdf, r0["int_line"], want_line))
        if r0["int_pin"] != want_pin:
            bad.append("%s int_pin %s != info pci pin %s" % (bdf, r0["int_pin"], want_pin))
        if r1["dmar"] != expected_dmar(serial, bdf):
            bad.append("%s dmar %r != %r (the serial's own translation-unit rows)" % (bdf, r1["dmar"], expected_dmar(serial, bdf)))
        if bdf in cfgs:
            cfg = g0d.parse_cfg(cfgs[bdf])
            cls = cfg[0x0B] << 16 | cfg[0x0A] << 8 | cfg[0x09]
            if cfg[0x0B] != 0x01:
                bad.append("%s configuration base class %#x is not mass storage" % (bdf, cfg[0x0B]))
            if r0["class"] != "0x%06x" % cls:
                bad.append("%s class %s != configuration bytes 0x09..0x0B %#08x" % (bdf, r0["class"], cls))
            if r0["int_line"] != "0x%02x" % cfg[0x3C]:
                bad.append("%s int_line %s != configuration byte 0x3C %#x" % (bdf, r0["int_line"], cfg[0x3C]))
            if r0["int_pin"] != "0x%02x" % cfg[0x3D]:
                bad.append("%s int_pin %s != configuration byte 0x3D %#x" % (bdf, r0["int_pin"], cfg[0x3D]))
            if r0["command"] != "0x%04x" % (cfg[4] | cfg[5] << 8):
                bad.append("%s command %s != configuration word 0x04" % (bdf, r0["command"]))
            if r0["status"] != "0x%04x" % (cfg[6] | cfg[7] << 8):
                bad.append("%s status %s != configuration word 0x06" % (bdf, r0["status"]))
            caps = g0d.cfg_caps(cfg)
            if r1["caps"] != g0d.caps_text(caps):
                bad.append("%s caps %r != the emulator's capability chain %r" % (bdf, r1["caps"], g0d.caps_text(caps)))
            s = next((x for x in shown if x and x["bdf"] == bdf), None)
            if s is not None:
                if s["line"] != cfg[0x3C] or s["pin"] != cfg[0x3D] or s["command"] != (cfg[4] | cfg[5] << 8):
                    bad.append("%s summary line/pin/command %r differs from the configuration bytes" % (bdf, s))
                want_caps = "".join("%x@%x " % (i, p) for i, p in caps[:8]) if caps else "none"
                if s["caps"] != want_caps:
                    bad.append("%s summary caps %r != %r" % (bdf, s["caps"], want_caps))
                if s["class"] != "%06x" % cls:
                    bad.append("%s summary class %s != configuration class %06x" % (bdf, s["class"], cls))
    return bad


def check_cell(serial, infopci, cfgs):
    """both families: the NVM Express rows by the C9-P3g0d checker, the other storage rows by this unit's."""
    return g0d.check_cell(serial, infopci, cfgs) + check_stor_cell(serial, infopci, cfgs)


def common_checks(tc, serial):
    f = g0c.facts(serial)
    tc.assertEqual(f["too_long"], 0, "a row passed the emitter's buffer")
    tc.assertLessEqual(f["max_row"], ROW_BOUND)
    ok, why = g0c.summary_is_last(serial)
    tc.assertTrue(ok, why)
    tc.assertEqual(sorted(set(f["kinds"]) - set(g0c.ROW_KINDS)), [])
    return f


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
class TestSourceShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dc = _read(DISKCHECK_C)
        cls.km = _read(KMAIN_C)

    def _region(self):
        return g0c.region_of(self.dc)[1]

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_diskcheck_beside_the_region_and_the_call_is_the_base(self):
        self.assertEqual(g0c.diskcheck_beside(self.dc), g0c.diskcheck_beside(_git_show("src/awigos/body/diskcheck.c")))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_plant_an_edit_beside_the_region_reds_the_comparison(self):
        tampered = self.dc.replace("int match = mem_eq(fresh, stored, 64);", "int match = 1;", 1)
        self.assertNotEqual(tampered, self.dc)
        self.assertNotEqual(g0c.diskcheck_beside(tampered), g0c.diskcheck_beside(_git_show("src/awigos/body/diskcheck.c")))

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_the_files_the_plan_forbids_are_the_base(self):
        for rel in FILES_THAT_MUST_NOT_MOVE:
            if rel == g0c.VMX_REL:                  # C9-P3m3 RE-POINT (the C9-P3g0d form): beside the presentation, vmx.c is the base
                self.assertEqual(g0c.vmx_beside_presentation(_read(os.path.join(ROOT, rel))), g0c.vmx_beside_presentation(_git_show(rel)), rel)
                continue
            if rel == "src/awigos/body/idt.c":              # C9-P3m4b RE-POINT (the form in the C9-P3g0c module): beside the C9-P3m4b regions and marked lines, idt.c is the base
                self.assertEqual(g0c.beside_p3m4b(_read(os.path.join(ROOT, rel))), g0c.beside_p3m4b(_git_show(rel)), rel)
                continue
            if rel == "src/awigos/body/kmain.c":            # AWIG-SH1 P5I RE-POINT: beside the part's own mark `sh1_p5i` (regions and marked lines), kmain.c is the base
                self.assertEqual(g0c.beside_sh1_p5i(_read(os.path.join(ROOT, rel))), g0c.beside_sh1_p5i(_git_show(rel)), rel)
                continue
            if rel == "src/awigos/body/build.sh":                            # AWIG-SH1 S3B RE-POINT: beside the family's cut of sh1_s3b (the switch's two marked lines), build.sh is the base
                import pin_family as _pf
                self.assertEqual(_pf.beside(_read(os.path.join(ROOT, rel)), "sh1_s3b"), _git_show(rel), rel)
                continue
            if rel == "src/awigos/body/pmm.c":              # AWIG-SW6-T0 RE-POINT: beside the part's own mark `sh1_sw6t0` (one region and the blank line after it), pmm.c is the base
                import re as _re
                self.assertEqual(_re.sub(r"/\* sh1_sw6t0 BEGIN.*?/\* sh1_sw6t0 END \*/\n\n", "", _read(os.path.join(ROOT, rel)), flags=_re.S), _git_show(rel), rel)
                continue
            self.assertEqual(_read(os.path.join(ROOT, rel)), _git_show(rel), rel)

    def test_vmx_c_is_at_its_p3m1_hash(self):
        # C9-P3m3 RE-POINT (documented flip, A0-named; the form C9-P3m1 gave the C9-P3g0c and C9-P3g0d modules): the whole-file pin reds on every lawful edit of the presentation, so it
        # moves to the FIXED OBJECT and to the property: the base commit's vmx.c still hashes to the P3m1 figure, and beside the C9-P3k regions and the marked lines vmx.c is that file.
        self.assertEqual(hashlib.sha256(_old_show(g0c.VMX_REL).encode("utf-8")).hexdigest(), VMX_P3M1_SHA256)   # the fixed object: the old commit's vmx.c
        base = _git_show(g0c.VMX_REL)
        now = _read(os.path.join(ROOT, g0c.VMX_REL))
        self.assertEqual(g0c.vmx_beside_presentation(now), g0c.vmx_beside_presentation(base))
        planted = now.replace("static void on_cpuid(struct lnx *L) {", "static void on_cpuid(struct lnx *L) {\n    (void)0;", 1)
        self.assertNotEqual(planted, now)
        self.assertNotEqual(g0c.vmx_beside_presentation(planted), g0c.vmx_beside_presentation(base))   # the cut keeps its teeth: an edit beside the presentation reds it

    @unittest.skipUnless(_GIT_OK, "SKIP NO-GIT: compares against the base commit")
    def test_plant_an_edit_to_kmain_reds_the_comparison(self):
        self.assertNotEqual(self.km + "\n// extra\n", _git_show("src/awigos/body/kmain.c"))

    def test_the_region_is_still_marked_once_and_writes_no_device(self):
        region = self._region()
        w = g0c.device_writes_in(region)
        self.assertEqual(w["outl_ports"], ["0xCF8"], "the one port written is the PCI address register")
        self.assertEqual((w["outl_count"], w["other_writes"]), (1, []))
        planted = region + '\n    __asm__ volatile("outl %0, %1" : : "a"(1u), "Nd"((uint16_t)0xCFC));\n'
        self.assertEqual(g0c.device_writes_in(planted)["outl_count"], 2, "PLANT: a second out reds the one-port check")

    def test_the_storage_row_kinds_are_written_with_the_xhci_and_nvme_field_names(self):
        region = self._region()
        kinds = g0c.row_kinds_in(region)
        for k in STOR_KINDS:
            self.assertIn(k, kinds)
        self.assertEqual(kinds, tuple(sorted(g0c.ROW_KINDS)))
        self.assertEqual(len(g0c.ROW_KINDS), 30)   # C9-P3g0f RE-POINT: 26 + pci-msi; C9-P3g0g RE-POINT: + fw-dmar-status + fw-dmar-gsts + pci-xhci-legsup
        body = region[region.index("static void pg_stor("):]
        body = body[:body.index("\nstatic void pg_walk(")]
        for key in ("class", "command", "status", "int_line", "int_pin"):
            self.assertIn('"%s"' % key, body)
        self.assertIn("pg_caps_field(&r, b, d, f);", body)
        self.assertIn("pg_dmar_field(&r, b, d, f, 0, 0);", body)
        self.assertEqual(body.count("pg_emit(&r, 1);"), 2, "two rows")
        # no BAR is read: the body has no mapping for a controller's registers (plan s7 (d))
        self.assertNotIn("0x10)", body)
        self.assertNotIn("0x24)", body)

    def test_the_caps_walkers_are_shared_the_rows_one_the_summary_one(self):
        region = self._region()
        self.assertEqual(len(re.findall(r"^static void pg_caps_field\(", region, flags=re.M)), 1)
        self.assertEqual(len(re.findall(r"pg_caps_field\(&r, b, d, f\);", region)), 3, "xHCI, NVMe and storage rows call the one walker")
        self.assertEqual(len(re.findall(r"^static void sl_capids\(", region, flags=re.M)), 1)
        self.assertEqual(len(re.findall(r"sl_capids\(b, d, f\);", region)), 2, "the NVMe line and the storage line share the summary's walker")
        self.assertEqual(region.count("guard++ < 8u"), 2, "the summary's capability loop is written twice only: the xHCI line's own, and the shared one")

    def test_the_walk_selects_the_storage_class_in_one_place(self):
        region = self._region()
        self.assertEqual(len(re.findall(r"c3 == 0x01u && \(cls >> 8\) != 0x010802u", region)), 1)
        self.assertIn("#define PG_MAXSTOR  4", region)
        self.assertEqual(region.count("#ifndef PLANT_P3G0E_NO_STOR_BRANCH"), 1)
        self.assertIn("pg_nbridge = pg_nusb = pg_nnvme = pg_nstor = 0;", region, "the tally is reset by every scan")

    def test_the_pin_is_read_from_offset_0x3d_and_the_plant_from_0x3e(self):
        region = self._region()
        self.assertRegex(region, r"#ifdef PLANT_P3G0E_PIN_FROM_3E\n#define PG_STOR_PIN_OFF 0x3Eu\n#else\n#define PG_STOR_PIN_OFF 0x3Du\n#endif")
        self.assertEqual(region.count("PG_STOR_PIN_OFF"), 4)   # two #defines, the row's read, the summary's read
        self.assertEqual(len(re.findall(r"pg_cfg8\(b, d, f, PG_STOR_PIN_OFF\)", region)), 2, "the row and the summary read the same macro")
        stor = region[region.index("static void pg_stor("):]
        stor = stor[:stor.index("\nstatic void pg_walk(")]
        self.assertNotIn("0x3D)", stor, "no literal pin offset in the storage row builder")

    def test_the_summary_additions_stay_inside_the_bounds_by_construction(self):
        region = self._region()
        self.assertIn("#define PG_SUMLINES 24", region)
        self.assertIn("#define PG_SUMCOLS  150", region)
        self.assertIn('sl_s(" xhci="); sl_d(pg_nusb); sl_s(" nvme="); sl_d(pg_nnvme); sl_s(" stor="); sl_d(pg_nstor); sl_close(0);', region)
        self.assertIn("i < pg_nstor && i < PG_MAXSTOR && i < 2u", region, "at most two controller lines")
        self.assertIn('if (pg_nstor > 2u) { sl_open(); sl_s("stor: ")', region, "then one count line")

    def test_the_xhci_and_nvme_rows_are_still_built_by_the_same_calls(self):
        region = self._region()
        for k in XHCI_KINDS + NVME_KINDS:
            self.assertEqual(region.count('pg_head(&r, "%s")' % k), 1)
        self.assertIn('pg_usb_drhd[idx] : 0', region)

    def test_the_two_p3g0e_plants_exist_in_the_source(self):
        region = self._region()
        self.assertIn("#ifdef PLANT_P3G0E_PIN_FROM_3E", region)
        self.assertIn("#ifndef PLANT_P3G0E_NO_STOR_BRANCH", region)

    def test_the_row_kinds_listing_equals_the_source(self):
        p = os.path.join(EVID, "ROW-KINDS.txt")
        if not os.path.exists(p):
            self.skipTest("SKIP NO-CELLS: ROW-KINDS.txt is not filed in %s" % EVID)
        listed = tuple(sorted(re.findall(r"^([a-z0-9-]+)\s+fields:", _read(p), flags=re.M)))
        seen_not = re.search(r"KINDS NOT SEEN IN ANY FILED CELL: (\[.*\])", _read(p))
        absent = eval(seen_not.group(1)) if seen_not else []   # a literal list the listing wrote itself
        # C9-P3g0f RE-POINT (documented flip, A0-named): this listing is the filed record of what C9-P3g0e wrote (26 kinds); the kind C9-P3g0f adds is in its own ROW-KINDS.txt
        self.assertEqual(tuple(sorted(set(listed) | set(absent))), tuple(sorted(set(g0c.ROW_KINDS) - {"pci-msi", "fw-dmar-status", "fw-dmar-gsts", "pci-xhci-legsup"})))   # C9-P3g0g RE-POINT: and the three kinds it adds
        for k in STOR_KINDS:
            self.assertIn(k, listed)
            line = re.search(r"^%s\s+fields: (.*)$" % k, _read(p), flags=re.M).group(1).split(", ")
            self.assertEqual(line, STOR_FIELDS[k], k)


# ============================================================================================
# HOST: THE CHECKERS ON THE FILED CELLS (and the controls that can fail)
# ============================================================================================
def _cell(name, folder=None):
    p = os.path.join(folder or CELLS, name)
    return _read(p) if os.path.exists(p) else None


def _need(tc, *names):
    got = [_cell(n) for n in names]
    if any(g is None for g in got):
        tc.skipTest("SKIP NO-CELLS: %s not filed in %s" % (", ".join(n for n, g in zip(names, got) if g is None), CELLS))
    return got


def _cfgs(stem, folder=None):
    """{bdf: dump text} for the cfg-<stem>-<bb_dd.f>.txt files filed beside a cell."""
    folder = folder or CELLS
    out = {}
    if os.path.isdir(folder):
        for fn in os.listdir(folder):
            m = re.match(r"cfg-%s-([0-9a-f]{2})_([0-9a-f]{2})\.(\d)\.txt$" % re.escape(stem), fn)
            if m:
                out["%s:%s.%s" % m.groups()] = _read(os.path.join(folder, fn))
    return out


def _cellset(tc, stem):
    s, i = _need(tc, "serial-%s.txt" % stem, "infopci-%s.txt" % stem)
    return s, i, _cfgs(stem)


PEN_STOR_CELLS = ("pen-d0", "pen-q35", "pen-q35i", "pen-nq35", "pen-br", "pen-n1", "pen-n3", "pen-n5", "pen-nbr", "pen-s5", "pen-raid")
TRIO_PEN = ("d0", "q35i", "br", "n1", "n3", "n5", "nq35", "nbr")   # the shapes the C9-P3g0d cells filed
TRIO_REC = ("d0", "n1", "n3")


class TestFiledCells(unittest.TestCase):
    def test_every_pen_cell_equals_the_emulators_own_listing(self):
        for stem in PEN_STOR_CELLS:
            s, i, cfg = _cellset(self, stem)
            self.assertGreaterEqual(len(stor_in_info_pci(i)), 1, stem)
            self.assertGreaterEqual(len(cfg), 1, stem + ": the emulator's own configuration read is filed")
            self.assertEqual(check_cell(s, i, cfg), [], stem)
            common_checks(self, s)
            self.assertIn("mode=print", g0c.summary_block(s)[0])

    def test_the_record_cells_equal_the_emulators_own_listing_and_read_back(self):
        for stem in ("rec-d0", "rec-n1"):
            s, i, cfg = _cellset(self, stem)
            self.assertEqual(check_cell(s, i, cfg), [], stem)
            f = common_checks(self, s)
            self.assertIn("mode=record", g0c.summary_block(s)[0])
            rec, = _need(self, "record-%s.json" % stem)
            ondisk = g0c.ondisk_rows(json.loads(rec))
            self.assertEqual(ondisk, [d for d, _ in f["rows"]], "the on-disk rows are the printed rows")
            for k in STOR_KINDS:
                self.assertTrue(any(d["device"] == k for d in ondisk), "%s rides the record" % k)

    def test_the_ide_function_lists_no_capability_and_the_ahci_function_lists_its_chain(self):
        s, i, cfg = _cellset(self, "pen-d0")
        e = next(iter(stor_in_info_pci(i).values()))
        self.assertEqual(e["id"], "8086:7010")
        rows = stor_rows(s)
        self.assertEqual((rows["pci-stor"][0]["class"], rows["pci-stor-caps"][0]["caps"]), ("0x010180", "none"))
        c = g0d.parse_cfg(next(iter(cfg.values())))
        self.assertFalse((c[6] | c[7] << 8) & 0x10, "status bit 4 clear: the function lists no capabilities")
        s2, i2, cfg2 = _cellset(self, "pen-q35i")
        e2 = next(iter(stor_in_info_pci(i2).values()))
        self.assertEqual(e2["id"], "8086:2922")
        r2 = stor_rows(s2)
        self.assertEqual(r2["pci-stor"][0]["class"], "0x010601")
        self.assertNotEqual(r2["pci-stor-caps"][0]["caps"], "none")
        self.assertEqual(r2["pci-stor"][0]["int_pin"], "0x%02x" % e2["pin"])
        self.assertEqual(r2["pci-stor"][0]["int_line"], "0x%02x" % e2["irq"])
        c2 = g0d.parse_cfg(next(iter(cfg2.values())))
        self.assertNotEqual(c2[0x3D], c2[0x3E], "the pin byte and the minimum-grant byte differ here, so the 0x3E plant is a differing value")

    def test_the_translation_units_scope_names_the_ahci_function(self):
        s, i, _c = _cellset(self, "pen-q35i")
        self.assertEqual(stor_rows(s)["pci-stor-caps"][0]["dmar"], "drhd0 ")
        s0, i0, _c0 = _cellset(self, "pen-d0")
        self.assertEqual(stor_rows(s0)["pci-stor-caps"][0]["dmar"], "none")

    def test_the_nvme_beside_the_ahci_function_writes_both_families(self):
        s, i, cfg = _cellset(self, "pen-nq35")
        self.assertEqual(len(g0d.nvme_in_info_pci(i)), 1)
        self.assertEqual(len(stor_in_info_pci(i)), 1)
        self.assertEqual((g0d.summary_nvme_count(s), summary_stor_count(s)), (1, 1))
        self.assertEqual([len(v) for v in g0d.nvme_rows(s).values()], [1, 1, 1])
        self.assertEqual([len(v) for v in stor_rows(s).values()], [1, 1])
        self.assertEqual(check_cell(s, i, cfg), [])

    def test_a_raid_controller_beside_the_ide_function_writes_its_two_rows(self):
        s, i, cfg = _cellset(self, "pen-raid")
        listed = stor_in_info_pci(i)
        self.assertEqual(sorted(f["desc"] for f in listed.values()), ["IDE controller", "RAID controller"])
        rows = stor_rows(s)
        self.assertEqual([d["class"] for d in rows["pci-stor"]], ["0x010180", "0x010400"])
        self.assertEqual((summary_stor_count(s), len(summary_stor_lines(s))), (2, 2))
        raid = next(d for d in rows["pci-stor"] if d["class"] == "0x010400")
        self.assertEqual(raid["int_pin"], "0x01")
        self.assertNotEqual(next(d for d in rows["pci-stor-caps"] if d["bdf"] == raid["bdf"])["caps"], "none")
        self.assertEqual(check_cell(s, i, cfg), [])

    def test_a_raid_a_scsi_and_a_second_ahci_function_are_found_and_the_count_is_capped(self):
        s, i, cfg = _cellset(self, "pen-s5")
        listed = stor_in_info_pci(i)
        self.assertEqual(len(listed), 5)
        descs = sorted(f["desc"] for f in listed.values())
        self.assertIn("RAID controller", descs)
        self.assertIn("SATA controller", descs)
        self.assertEqual((summary_stor_count(s), len(summary_stor_lines(s))), (5, SHOWN_STOR))
        self.assertIn(SUMMARY_PREFIX + "stor: 3 more not listed", g0c.summary_block(s))
        self.assertEqual([len(v) for v in stor_rows(s).values()], [MAX_STOR] * 2, "at most four controllers write rows")
        self.assertEqual(check_cell(s, i, cfg), [])
        self.assertLessEqual(len(g0c.summary_block(s)), 24)

    def test_control_the_cell_with_no_mass_storage_controller_prints_zero_and_no_row(self):
        s, i = _need(self, "serial-pen-nosata.txt", "infopci-pen-nosata.txt")
        self.assertEqual(stor_in_info_pci(i), {})
        self.assertEqual(summary_stor_count(s), 0)
        self.assertEqual(summary_stor_lines(s), [])
        self.assertEqual(rows_text(s, STOR_KINDS), [])
        self.assertEqual([d["bdf"] for d, _ in g0c.scan_rows(s) if d["device"] == "pci-fn" and d.get("class", "").startswith("0x01")], [])
        self.assertEqual(check_stor_cell(s, i, {}), [])
        common_checks(self, s)

    def test_control_the_check_can_fail_on_a_cell_that_has_a_controller(self):
        s, i = _need(self, "serial-pen-nosata.txt", "infopci-pen-d0.txt")
        self.assertNotEqual(check_stor_cell(s, i, {}), [], "a boot that shows no storage controller, against an emulator that lists one, is a problem")

    def test_plant_the_pin_read_from_0x3e_reds_the_cell_by_a_differing_value(self):
        s, i, cfg = _cellset(self, "plant-pin3e")
        bad = check_stor_cell(s, i, cfg)
        self.assertTrue(any("int_pin" in b for b in bad), bad)
        self.assertTrue(any("summary line/pin/command" in b for b in bad), bad)
        e = next(iter(stor_in_info_pci(i).values()))
        row = stor_rows(s)["pci-stor"][0]
        self.assertNotEqual(row["int_pin"], "0x%02x" % e["pin"])
        honest, hi, hc = _cellset(self, "pen-q35")
        self.assertEqual(check_stor_cell(honest, hi, hc), [], "the same cell without the plant is clean")

    def test_plant_the_dropped_storage_branch_reds_the_cell_by_missing_rows(self):
        s, i, cfg = _cellset(self, "plant-nobranch")
        bad = check_stor_cell(s, i, cfg)
        self.assertTrue(any("rows for []" in b for b in bad), bad)
        self.assertEqual(summary_stor_count(s), 0)
        self.assertEqual(rows_text(s, STOR_KINDS), [])
        self.assertGreaterEqual(len(stor_in_info_pci(i)), 1)

    def test_the_xhci_trio_and_the_nvme_trio_are_byte_equal_to_the_c9_p3g0d_cells(self):
        nx = nn = 0
        for cell in TRIO_PEN + tuple("rec-" + c for c in TRIO_REC):
            stem = cell if cell.startswith("rec-") else "pen-" + cell
            after = _cell("serial-%s.txt" % stem)
            before = _cell("serial-%s.txt" % stem, OLD_CELLS)
            if after is None or before is None:
                self.skipTest("SKIP NO-CELLS: %s is not filed beside both units" % stem)
            for kinds, prefix in ((XHCI_KINDS, "xhci "), (NVME_KINDS, "nvme ")):
                b, a = rows_text(before, kinds), rows_text(after, kinds)
                self.assertEqual(a, b, "%s %s rows" % (stem, prefix))
                self.assertEqual([ln for ln in g0c.summary_block(after) if ln.startswith(SUMMARY_PREFIX + prefix)],
                                 [ln for ln in g0c.summary_block(before) if ln.startswith(SUMMARY_PREFIX + prefix)], "%s %s lines" % (stem, prefix))
                if kinds is XHCI_KINDS:
                    nx += len(b)
                else:
                    nn += len(b)
        self.assertGreaterEqual(nx, 24)
        self.assertGreaterEqual(nn, 15, "the NVMe trio was compared on every cell that has one (n1, n3, n5, nq35, nbr, rec-n1, rec-n3)")

    def test_control_the_trio_comparison_can_fail(self):
        after, = _need(self, "serial-pen-n1.txt")
        before = _cell("serial-pen-n1.txt", OLD_CELLS)
        if before is None:
            self.skipTest("SKIP NO-CELLS: the C9-P3g0d cell n1 is not filed")
        planted = after.replace('"int_pin":"0x01"', '"int_pin":"0x00"', 1)
        self.assertNotEqual(planted, after)
        self.assertNotEqual(rows_text(planted, XHCI_KINDS), rows_text(before, XHCI_KINDS))
        planted2 = after.replace(" nvme 00:", " nvme 01:", 1) if " nvme 00:" in after else after.replace("P3G0C-SUMMARY: nvme 00:", "P3G0C-SUMMARY: nvme 01:", 1)
        self.assertNotEqual(planted2, after)
        self.assertNotEqual([ln for ln in g0c.summary_block(planted2) if ln.startswith(SUMMARY_PREFIX + "nvme ")],
                            [ln for ln in g0c.summary_block(before) if ln.startswith(SUMMARY_PREFIX + "nvme ")])

    def test_every_scan_row_is_within_the_buffer_bound_in_every_cell(self):
        seen = 0
        for fn in sorted(os.listdir(CELLS)) if os.path.isdir(CELLS) else []:
            if fn.startswith("serial-"):
                f = common_checks(self, _read(os.path.join(CELLS, fn)))
                self.assertLessEqual(f["max_row"], ROW_BOUND, fn)
                seen += 1
        if not seen:
            self.skipTest("SKIP NO-CELLS: no serial is filed in %s" % CELLS)

    def test_the_summary_block_is_counted_by_script_inside_its_bounds_in_every_cell(self):
        seen = 0
        for fn in sorted(os.listdir(CELLS)) if os.path.isdir(CELLS) else []:
            if fn.startswith("serial-"):
                s = _read(os.path.join(CELLS, fn))
                block = g0c.summary_block(s)
                self.assertLessEqual(len(block), 24, fn)
                self.assertLessEqual(max(len(ln) for ln in block), 150, fn)
                self.assertTrue(g0c.summary_is_last(s)[0], fn)
                seen += 1
        if not seen:
            self.skipTest("SKIP NO-CELLS: no serial is filed in %s" % CELLS)

    def test_control_the_summary_position_check_reds_a_line_after_it(self):
        s, = _need(self, "serial-pen-d0.txt")
        self.assertTrue(g0c.summary_is_last(s)[0])
        self.assertFalse(g0c.summary_is_last(s.replace("BODY-HALT", "XX\nBODY-HALT"))[0])


# ============================================================================================
# HOST: THE RE-POINTED EXPECTATIONS OF THE THREE TRANSCRIPT MODULES (A4)
# ============================================================================================
class TestTranscriptModulesNameTheNewKinds(unittest.TestCase):
    """C9-P3g0e A4 re-points: tests/test_o01b.py, tests/test_c7_maint_lost_record_row_repair.py and tests/test_c9_p2b_boot_on_the_screen.py each carry
    a tuple of the scan's row kinds that SETS ASIDE the scan's rows from their old three-row assertions. Every boot they make has a disk on the IDE bus,
    so every one of them now writes pci-stor and pci-stor-caps. The tuple must name both, or a body boot reds on an unmasked row."""
    FILES = ("tests/test_o01b.py", "tests/test_c7_maint_lost_record_row_repair.py", "tests/test_c9_p2b_boot_on_the_screen.py")

    def _tuple(self, rel):
        src = _read(os.path.join(ROOT, rel))
        m = re.search(r"^_P3G0C_KINDS = \((.*?)\)\n", src, flags=re.M | re.S)
        self.assertIsNotNone(m, rel)
        return tuple(re.findall(r'"([a-z0-9-]+)"', m.group(1)))

    def test_each_tuple_names_both_storage_kinds_and_every_other_scan_kind(self):
        for rel in self.FILES:
            t = self._tuple(rel)
            for k in STOR_KINDS:
                self.assertIn(k, t, rel)
            # the tuple is the scan's kinds as that unit knew them plus this unit's two (it never carried the NVMe kinds; its boots have none)
            # C9-P3g0f RE-POINT: the p2b tuple also names pci-msi (its stick boots carry an xHCI); o01b's and lost_record's boots have none, so theirs do not
            self.assertEqual(set(g0c.ROW_KINDS) - set(t), set(NVME_KINDS) | ({"fw-dmar-status", "fw-dmar-gsts"} if rel.endswith("p2b_boot_on_the_screen.py") else {"pci-msi", "fw-dmar-status", "fw-dmar-gsts", "pci-xhci-legsup"}), rel)   # C9-P3g0g RE-POINT: p2b names pci-xhci-legsup (its stick boots carry an xHCI), no tuple names fw-dmar-status or fw-dmar-gsts (no boot of theirs has a translation unit)

    def test_control_the_pre_repoint_tuple_leaves_a_storage_row_unmasked(self):
        row = ('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"pci-stor","present":true,"source":"pci-config",'
               '"bdf":"00:01.1","class":"0x010180","command":"0x0005","status":"0x0280","int_line":"0x00","int_pin":"0x00"}} [record=none]')
        for rel in self.FILES:
            t = self._tuple(rel)
            old = tuple(k for k in t if k not in STOR_KINDS)
            pat = lambda kinds: re.compile(r'^(P3G0C-SUMMARY: |DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(' + "|".join(kinds) + r')")')
            self.assertIsNone(pat(old).match(row), "%s: the old tuple does not set the storage row aside (the red the re-point removes)" % rel)
            self.assertIsNotNone(pat(t).match(row), rel)


# ============================================================================================
# GUEST: FRESH BOOTS (the P2a and O01B helpers hold the guest lock and their own pidfile)
# ============================================================================================
def _guest_ok():
    return g0c._guest_ok()


MON_PY = g0d.MON_PY


def _dump_cmds(bdf):
    b, d, f = [int(x, 16) for x in re.match(r"([0-9a-f]+):([0-9a-f]+)\.(\d)", bdf).groups()]
    cmds = []
    for off in range(0, 256, 4):
        cmds += ["o /w 0xcf8 0x%08x" % (0x80000000 | (b << 16) | (d << 11) | (f << 8) | off), "i /w 0xcfc"]
    return cmds


class TestGuestCells(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not _guest_ok():   # LAZY: never at import (the body's own CPython has no fork/exec for ssh)
            raise unittest.SkipTest("SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested emulator over SSH -p 2222")
        import test_c9_p2a_machine_shapes as p2a
        cls.p2a = p2a
        cls.cache = {}

    @classmethod
    def tearDownClass(cls):
        try:
            cls.p2a.tearDownModule()
        except Exception:
            pass

    def _stick(self, tag, fault=""):
        p2a = self.p2a
        if not fault:
            return p2a._probe_img()
        key = ("stick", fault)
        if key in self.cache:
            return self.cache[key]
        p2a._build()   # seeds the guest scratch ONCE (a second seed would wipe the images already built there)
        wd = p2a._WD
        out = "%s/out-%s" % (wd, tag)
        r = p2a._ssh("cd %s/clean/src/awigos && LEDGER=1 bash body/build.sh body %s %s > %s.log 2>&1" % (wd, out, fault, out), timeout=600)
        self.assertEqual(r.returncode, 0, "guest build with %s failed" % fault)
        tree = p2a._probe_tree()
        seg = "%s/probeseg-%s.img" % (wd, tag)
        r = p2a._ssh("cd %s/clean && PYTHONPATH=src python3 tools/probe/mkseg.py %s %s/core.img %s/sealed.img %s" % (wd, seg, out, out, tree), timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr.decode(errors="replace"))
        p2a._ssh("cp %s %s/probetree.img && cp %s %s/probeseg.img" % (tree, out, seg, out), timeout=60, check=True)
        probe = "%s/probe-%s.img" % (wd, tag)
        r = p2a._ssh("bash %s/clean/tools/probe/mkprobe.sh %s %s/mkprobe-work-%s %s" % (wd, out, wd, tag, probe), timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout.decode(errors="replace"))
        self.cache[key] = probe
        return probe

    def _boot(self, tag, machine="", extra="", sec=True, fault=""):
        """a pen boot of the stick; (serial, `info pci` text, {bdf: configuration dump}) for every mass-storage function the emulator lists."""
        key = (tag, machine, extra, sec, fault)
        if key in self.cache:
            return self.cache[key]
        p2a = self.p2a
        probe = self._stick(tag, fault)
        wd = p2a._WD
        p2a._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
        second = ("-drive file=%s,format=raw,if=ide,index=2 " % p2a._second_disk()) if sec else ""
        tail = ("%s -m 256 -cpu qemu64 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on -device qemu-xhci "
                "-device usb-storage,drive=stick,bootindex=0 %s-bios /usr/share/ovmf/OVMF.fd %s" % (machine, probe, second, extra))
        mon = "%s/mon-%s.sock" % (wd, tag)
        pidfile, ser = p2a._run_boot_background(tail, tag, mon, wait_s=100)
        try:
            hit = p2a._wait_for_marker(ser, "BODY-HALT", budget_s=100, step_s=2)
            info, cfgs = "", {}
            if hit:
                time.sleep(1)
                info = p2a._ssh("python3 %s/mon.py %s 1.5 'info pci'" % (wd, mon), timeout=60).stdout.decode(errors="replace")
                for bdf in list(stor_in_info_pci(info)):
                    cfgs[bdf] = p2a._ssh("python3 %s/mon.py %s 2.0 %s" % (wd, mon, " ".join("'%s'" % c for c in _dump_cmds(bdf))),
                                         timeout=300).stdout.decode(errors="replace")
            text = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
        finally:
            p2a._kill_pidfile(pidfile)
        self.assertTrue(hit, "the boot reached BODY-HALT inside its ceiling")
        self.cache[key] = (text, info, cfgs)
        return self.cache[key]

    def test_default_cell_ide_function_equals_the_emulators_own_listing(self):
        s, i, c = self._boot("g-d0")
        self.assertEqual(len(stor_in_info_pci(i)), 1)
        self.assertEqual(check_cell(s, i, c), [])
        common_checks(self, s)

    def test_q35_cell_with_the_translation_unit_ahci_function_equals_the_emulators_own_listing(self):
        s, i, c = self._boot("g-q35i", machine="-machine q35", extra="-device intel-iommu")
        self.assertEqual(check_cell(s, i, c), [])
        self.assertEqual(stor_rows(s)["pci-stor-caps"][0]["dmar"], "drhd0 ")
        common_checks(self, s)

    def test_q35_cell_with_an_nvme_beside_it_writes_both_families(self):
        p2a = self.p2a
        p2a._ssh("cat > %s/mon.py" % p2a._WD, data=MON_PY.encode(), timeout=30, check=True)
        p2a._ssh("[ -s %s/nv0.img ] || truncate -s 8M %s/nv0.img" % (p2a._WD, p2a._WD), timeout=30, check=True)
        s, i, c = self._boot("g-nq35", machine="-machine q35", extra="-drive if=none,id=nv0,format=raw,file=%s/nv0.img -device nvme,serial=p3g0e0,drive=nv0" % p2a._WD)
        self.assertEqual((g0d.summary_nvme_count(s), summary_stor_count(s)), (1, 1))
        self.assertEqual(check_cell(s, i, c), [])
        common_checks(self, s)

    def test_cell_with_no_mass_storage_controller_prints_zero_and_no_row(self):
        s, i, c = self._boot("g-nosata", machine="-machine q35,sata=off", sec=False)
        self.assertEqual(stor_in_info_pci(i), {})
        self.assertEqual((summary_stor_count(s), rows_text(s, STOR_KINDS), summary_stor_lines(s)), (0, [], []))
        common_checks(self, s)

    def test_plant_pin_from_0x3e_reds_the_cell(self):
        s, i, c = self._boot("g-pin3e", machine="-machine q35", fault="PLANT_P3G0E_PIN_FROM_3E")
        self.assertTrue(any("int_pin" in b for b in check_stor_cell(s, i, c)))

    def test_plant_dropped_storage_branch_reds_the_cell(self):
        s, i, c = self._boot("g-nobranch", machine="-machine q35", fault="PLANT_P3G0E_NO_STOR_BRANCH")
        self.assertTrue(any("rows for []" in b for b in check_stor_cell(s, i, c)))
        self.assertEqual(summary_stor_count(s), 0)

    def test_record_cell_rows_read_back_equal_to_the_serial(self):
        import test_o01b as o
        old_wd, old_q = o._WD, o._QEMU
        try:
            out = o._build("src")
            wd = o._WD
            o._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
            mon = "%s/mon-p3g0e-rec.sock" % wd
            o._QEMU = old_q + " -monitor unix:%s,server,nowait" % mon
            img = o._mkdisk("p3g0e")
            b = o._boot(out, img, o._PAIR, "p3g0e-rec", o._FULL, 100)
            s = b["serial"]
            f = common_checks(self, s)
            self.assertIn("mode=record", g0c.summary_block(s)[0])
            self.assertEqual(summary_stor_count(s), 1)
            rec = o._record(img)
            self.assertEqual(g0c.ondisk_rows(rec), [d for d, _ in f["rows"]])
            for k in STOR_KINDS:
                self.assertTrue(any(d["device"] == k for d, _ in f["rows"]))
        finally:
            o._WD, o._QEMU = old_wd, old_q
            o._ssh(o._bbg.remove_own(o._WD), timeout=120)


if __name__ == "__main__":
    unittest.main()
