# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body, at bring-up, reading PCI configuration space by port I/O and recording what it read as observation rows through the
# emitter that already records the USB controller's rows; this unit adds the same rows for an NVMe storage controller and a
# line of the end-of-boot summary). The code is read-only toward the machine. Builds and boots the body in the pinned lab
# guest's nested emulator only, never on real hardware. NON-GOAL: no offensive capability. Validate by building and reading.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-P3g0d acceptance — THE REAL MACHINE'S DISK ANSWERS ITS INTERRUPT PIN AND CAPABILITIES ON THE SCREEN
(planning/exec/C9-P3g0d-THE-REAL-MACHINES-DISK-ANSWERS-ITS-INTERRUPT-PIN-AND-CAPABILITIES-ON-THE-SCREEN.md,
sha256 088620ae35dc3264618bc83e3f68c309f5f88a9285e767f7a37599ee8b538ccb; archi :7217, mtr :7218).

The boot scan (C9-P3g0c) recorded the interrupt line and pin, BAR0 and the capability ids of the USB controller only. For each
function of class 0x010802 (mass storage, NVM subclass, NVM Express interface), up to four, it now writes three rows with the SAME
field names the xHCI's trio uses (`pci-nvme`, `pci-nvme-bar`, `pci-nvme-caps`) and the end-of-boot summary shows the count
(`nvme=<n>` on the `pci functions=` line) and one `nvme <bdf> id= command= line= pin= caps=` line per function, at most two, then a
count. Configuration space only: nothing is read from the device's memory registers.

CLASSES
  TestSourceShape      host: the edit lives in the marked region; diskcheck.c beside the region, kmain.c and the files the plan
                       forbids are byte-equal to BASE_COMMIT; the caps walker is ONE shared function; the region still writes no
                       device (its one `outl` is the PCI address port); the NVMe row kinds and their field names; both plants
                       exist; the ROW-KINDS.txt listing equals the source's kinds. Each check has a plant that reds it (L19).
  TestFiledCells       host: the checkers run on the cell serials FILED in the evidence folder: the NVMe rows equal the emulator's
                       own `info pci` (IRQ, pin, BAR) and its own read of the function's configuration space through the
                       emulated I/O ports (line, pin, BAR, capability ids), in the pen cells AND the record cell; the default
                       cell prints nvme=0 and no NVMe row; the two plants red their cells; the xHCI trio is byte-equal to the
                       C9-P3g0c cells; every row within 256 bytes; the summary block within 24 lines and 150 columns, last.
  TestGuestCells      guest: the same checkers on fresh boots (pen cell with `-device nvme`, the default cell, both plants, the
                       record cell).
This module starts no nested emulator of its own: its boots go through the P2a and O01B helpers, which hold the guest lock and
their own pidfile (tests/body_boot_guard.py).
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3g0d_the_real_machines_disk_answers -v
"""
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
import era_base  # noqa: E402  (AWIG-RENAME-R1: the base-commit read, tests/era_base.py)
import rebase_pin  # noqa: E402  (AWIG-RENAME-BULK: the commit the renamed tree began from, tests/rebase_pin.py)
import body_boot_guard as bbg  # noqa: E402,F401
import test_c9_p3g0c_the_real_machines_own_answers as g0c  # noqa: E402

EVID = os.path.join(ROOT, "planning", "evidence",
                    "C9-P3g0d-THE-REAL-MACHINES-DISK-ANSWERS-ITS-INTERRUPT-PIN-AND-CAPABILITIES-ON-THE-SCREEN")
CELLS = os.path.join(EVID, "cells")
OLD_CELLS = g0c.CELLS
DISKCHECK_C = g0c.DISKCHECK_C
KMAIN_C = g0c.KMAIN_C

# the tree the renamed source began from (src/awigos/body is byte-equal to it outside diskcheck.c's marked region);
# AWIG-RENAME-BULK: was the commit before this unit's first edit, "904ca89df302d02e743e99754cc674347050e704" (equality pin, re-pointed)
BASE_COMMIT = rebase_pin.REBASE_COMMIT

NVME_KINDS = ("pci-nvme", "pci-nvme-bar", "pci-nvme-caps")
NVME_FIELDS = {"pci-nvme": ["source", "bdf", "progif", "command", "status", "int_line", "int_pin"],
               "pci-nvme-bar": ["source", "bdf", "bar0", "bar1", "bar0_64"],
               "pci-nvme-caps": ["source", "bdf", "caps", "dmar"]}
XHCI_KINDS = ("pci-xhci", "pci-xhci-bar", "pci-xhci-caps")
MAX_NVME = 4
SHOWN_NVME = 2
SUMMARY_PREFIX = g0c.SUMMARY_PREFIX
ROW_BOUND = g0c.ROW_BOUND
NVME_CLASS = "0x010802"

FILES_THAT_MUST_NOT_MOVE = g0c.FILES_THAT_MUST_NOT_MOVE + ("src/awigos/body/kmain.c",)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _git_show(rel):
    """AWIG-RENAME-R1: rel at BASE_COMMIT through the era reader (either layout); None only when the base commit is absent (no history); a path absent at a present commit FAILS (tests/era_base.py)."""
    return era_base.base_text(BASE_COMMIT, rel) if era_base.commit_present(BASE_COMMIT) else None


_GIT_OK = era_base.commit_present(BASE_COMMIT)


# ============================================================================================
# THE SERIAL AND THE EMULATOR'S OWN LISTING, READ (the checkers; each is run on a filed cell and on a fresh boot)
# ============================================================================================
def nvme_rows(serial):
    """{kind: [payload dict]} for the NVMe kinds, in print order."""
    out = {k: [] for k in NVME_KINDS}
    for d, _t in g0c.scan_rows(serial):
        if d["device"] in out:
            out[d["device"]].append(d)
    return out


def rows_text(serial, kinds):
    """the printed JSON text of every scan row of the given kinds, in print order (byte-equality is on this text)."""
    out = []
    for ln in serial.splitlines():
        m = g0c._ROW_RE.match(ln)
        if m and json.loads(m.group(1))["payload"].get("device") in kinds:
            out.append(m.group(1))
    return out


def info_pci_functions(text):
    """{bdf: {"desc","id","irq","pin","bars"}} from the emulator monitor's `info pci`. `irq` is None when the emulator prints no IRQ line
    (its interrupt-pin byte is 0); `pin` is 0 then, else 1..4 for the letter A..D; `bars` maps n -> (is64, address)."""
    funcs, cur = {}, None
    for ln in text.splitlines():
        m = re.match(r"\s*Bus\s+(\d+), device\s+(\d+), function (\d+):", ln)
        if m:
            cur = "%02x:%02x.%d" % (int(m.group(1)), int(m.group(2)), int(m.group(3)))
            funcs[cur] = {"desc": "", "id": "", "irq": None, "pin": 0, "bars": {}}
            continue
        if not cur:
            continue
        m = re.search(r"^\s+(.+?): PCI device ([0-9a-f]{4}):([0-9a-f]{4})", ln)
        if m:
            funcs[cur]["desc"], funcs[cur]["id"] = m.group(1), m.group(2) + ":" + m.group(3)
            continue
        m = re.search(r"IRQ (\d+), pin ([A-D])", ln)
        if m:
            funcs[cur]["irq"], funcs[cur]["pin"] = int(m.group(1)), "ABCD".index(m.group(2)) + 1
            continue
        m = re.search(r"BAR(\d): (\d+) bit (?:prefetchable )?memory at (0x[0-9a-f]+)", ln)
        if m:
            funcs[cur]["bars"][int(m.group(1))] = (m.group(2) == "64", int(m.group(3), 16))
    return funcs


def nvme_in_info_pci(text):
    """{bdf: entry} for the functions the emulator lists as an NVM Express controller (its description, and the 1b36:0010 id)."""
    # the lab's emulator (8.2.2) has no name for class 0x0108 and prints `Class 0264` (0x0108 in decimal); the QEMU NVMe model is 1b36:0010
    return {b: f for b, f in info_pci_functions(text).items() if "Non-Volatile memory" in f["desc"] or f["desc"] == "Class 0264"}


def parse_cfg(text):
    """the 256 configuration bytes of one function from the driver's dump (64 reads of `i /w 0xcfc` after `o /w 0xcf8 <addr>`)."""
    # the emulator answers `portl[0x0cfc] = 0x00101b36` (the l is the access size); the echo of the typed command carries terminal escapes
    vals = re.findall(r"port\w?\[0x0*cfc\]\s*=\s*0x([0-9a-fA-F]+)", text)
    if len(vals) != 64:
        raise ValueError("expected 64 dword reads, found %d" % len(vals))
    b = bytearray()
    for v in vals:
        b += int(v, 16).to_bytes(4, "little")
    return bytes(b)


def cfg_caps(cfg):
    """the capability list as the body walks it: the status word's bit 4, the pointer at 0x34 (low two bits clear), at most 12
    entries, stopping below offset 0x40. Returns [(id, offset)]; [] when there is no list."""
    out = []
    if not (cfg[0x06] | (cfg[0x07] << 8)) & 0x10:
        return out
    ptr, guard = cfg[0x34] & 0xFC, 0
    while ptr >= 0x40 and guard < 12:
        guard += 1
        out.append((cfg[ptr], ptr))
        ptr = cfg[ptr + 1] & 0xFC
    return out


def caps_text(caps):
    """the `caps` field's value as the xHCI's walker prints it (and the NVMe's, the same function): `11@90 ` per entry, `none` for no list."""
    return "".join("%02x@%02x " % (i, p) for i, p in caps) if caps else "none"


def summary_block(serial):
    return g0c.summary_block(serial)


def summary_nvme_lines(serial):
    return [ln for ln in summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "nvme ")]


def summary_pci_functions_line(serial):
    ls = [ln for ln in summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "pci functions=")]
    return ls[0] if len(ls) == 1 else None


def summary_nvme_count(serial):
    ln = summary_pci_functions_line(serial)
    m = re.search(r" nvme=(\d+)(?: stor=\d+)?$", ln or "")   # C9-P3g0e RE-POINT: the line may now end ` stor=<count>`; the C9-P3g0d cells' lines end at nvme=
    return int(m.group(1)) if m else None


def parse_summary_nvme(line):
    """{"bdf","id","command","line","pin","caps"} from `P3G0C-SUMMARY: nvme 00:04.0 id=1b36:0010 command=0x7 line=0xb pin=1 caps=...`."""
    m = re.match(re.escape(SUMMARY_PREFIX) + r"nvme ([0-9a-f]{2}:[0-9a-f]{2}\.\d) id=([0-9a-f]{4}:[0-9a-f]{4}) command=(0x[0-9a-f]+) "
                 r"line=(0x[0-9a-f]+) pin=(\d+) caps=(.*)$", line)
    if not m:
        return None
    return {"bdf": m.group(1), "id": m.group(2), "command": int(m.group(3), 16), "line": int(m.group(4), 16),
            "pin": int(m.group(5)), "caps": m.group(6)}


def check_cell(serial, infopci, cfgs):
    """Every NVMe finding of one boot against the emulator's own listing. `cfgs` is {bdf: dump text}. Returns a list of problems;
    an empty list means the rows and the summary equal the emulator's `info pci` and its own read of the function's configuration
    space. A plant (a wrong pin offset, a dropped walk branch) must make this list non-empty -- the check can fail."""
    bad = []
    listed = nvme_in_info_pci(infopci)
    rows = nvme_rows(serial)
    walked = sorted(d["bdf"] for d, _ in g0c.scan_rows(serial) if d["device"] == "pci-fn" and d.get("class") == NVME_CLASS)
    if walked != sorted(listed):
        bad.append("pci-fn rows of class %s %s != the emulator's NVMe functions %s" % (NVME_CLASS, walked, sorted(listed)))
    first = sorted(listed)[:MAX_NVME]   # the walk visits bus, device, function in order, and keeps the first four
    for kind in NVME_KINDS:
        got = [d["bdf"] for d in rows[kind]]
        if got != first:
            bad.append("%s rows for %s, expected %s (the first %d of the emulator's list)" % (kind, got, first, MAX_NVME))
    n = summary_nvme_count(serial)
    if n != len(listed):
        bad.append("summary nvme=%r, the emulator lists %d" % (n, len(listed)))
    shown = [parse_summary_nvme(ln) for ln in summary_nvme_lines(serial)]
    if len(shown) != min(len(listed), SHOWN_NVME):
        bad.append("summary shows %d nvme lines, expected %d" % (len(shown), min(len(listed), SHOWN_NVME)))
    more = [ln for ln in summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "nvme: ")]
    want_more = max(len(listed) - SHOWN_NVME, 0)
    if want_more:
        if more != [SUMMARY_PREFIX + "nvme: %d more not listed" % want_more]:
            bad.append("summary 'more not listed' line is %r, expected %d more" % (more, want_more))
    elif more:
        bad.append("summary says more NVMe controllers are not listed, none are")
    for bdf in first:
        e = listed[bdf]
        r0 = next((d for d in rows["pci-nvme"] if d["bdf"] == bdf), None)
        r1 = next((d for d in rows["pci-nvme-bar"] if d["bdf"] == bdf), None)
        r2 = next((d for d in rows["pci-nvme-caps"] if d["bdf"] == bdf), None)
        if not (r0 and r1 and r2):
            continue
        for kind, row in (("pci-nvme", r0), ("pci-nvme-bar", r1), ("pci-nvme-caps", r2)):
            if list(k for k in row if k not in ("kind", "device", "present")) != NVME_FIELDS[kind][:len([k for k in row if k not in ("kind", "device", "present")])] \
                    and kind != "pci-nvme-bar":
                bad.append("%s field order for %s: %s" % (kind, bdf, list(row)))
        if r0["progif"] != "0x02":
            bad.append("%s progif %s != 0x02" % (bdf, r0["progif"]))
        want_line, want_pin = ("0x%02x" % e["irq"], "0x%02x" % e["pin"]) if e["irq"] is not None else (None, "0x00")
        if want_line is not None and r0["int_line"] != want_line:
            bad.append("%s int_line %s != info pci IRQ %s" % (bdf, r0["int_line"], want_line))
        if r0["int_pin"] != want_pin:
            bad.append("%s int_pin %s != info pci pin %s" % (bdf, r0["int_pin"], want_pin))
        if 0 in e["bars"]:
            is64, addr = e["bars"][0]
            got = int(r1["bar0_64"], 16) if "bar0_64" in r1 else (int(r1["bar0"], 16) & ~0xF)
            if got != addr:
                bad.append("%s BAR0 %s != info pci BAR0 %#x" % (bdf, r1.get("bar0_64", r1["bar0"]), addr))
            if ("bar0_64" in r1) != is64:
                bad.append("%s bar0_64 presence %s != info pci 64-bit %s" % (bdf, "bar0_64" in r1, is64))
        if bdf in cfgs:
            cfg = parse_cfg(cfgs[bdf])
            if r0["int_line"] != "0x%02x" % cfg[0x3C]:
                bad.append("%s int_line %s != configuration byte 0x3C %#x" % (bdf, r0["int_line"], cfg[0x3C]))
            if r0["int_pin"] != "0x%02x" % cfg[0x3D]:
                bad.append("%s int_pin %s != configuration byte 0x3D %#x" % (bdf, r0["int_pin"], cfg[0x3D]))
            if r0["command"] != "0x%04x" % (cfg[4] | cfg[5] << 8):
                bad.append("%s command %s != configuration word 0x04" % (bdf, r0["command"]))
            if r0["status"] != "0x%04x" % (cfg[6] | cfg[7] << 8):
                bad.append("%s status %s != configuration word 0x06" % (bdf, r0["status"]))
            caps = cfg_caps(cfg)
            if r2["caps"] != caps_text(caps):
                bad.append("%s caps %r != the emulator's capability chain %r" % (bdf, r2["caps"], caps_text(caps)))
            bar0 = cfg[0x10] | cfg[0x11] << 8 | cfg[0x12] << 16 | cfg[0x13] << 24
            if int(r1["bar0"], 16) != bar0:
                bad.append("%s bar0 %s != configuration dword 0x10 %#x" % (bdf, r1["bar0"], bar0))
            s = next((x for x in shown if x and x["bdf"] == bdf), None)
            if s is not None:
                if s["line"] != cfg[0x3C] or s["pin"] != cfg[0x3D] or s["command"] != (cfg[4] | cfg[5] << 8):
                    bad.append("%s summary line/pin/command %r differs from the configuration bytes" % (bdf, s))
                want_caps = "".join("%x@%x " % (i, p) for i, p in caps[:8]) if caps else "none"
                if s["caps"] != want_caps:
                    bad.append("%s summary caps %r != %r" % (bdf, s["caps"], want_caps))
                if s["id"] != e["id"]:
                    bad.append("%s summary id %s != info pci %s" % (bdf, s["id"], e["id"]))
    return bad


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
            if rel == g0c.VMX_REL:                  # C9-P3m1 RE-POINT (see the C9-P3g0c module): beside the presentation, vmx.c is the base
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

    def test_the_nvme_row_kinds_are_written_with_the_xhci_field_names(self):
        region = self._region()
        kinds = g0c.row_kinds_in(region)
        for k in NVME_KINDS:
            self.assertIn(k, kinds)
        self.assertEqual(kinds, tuple(sorted(g0c.ROW_KINDS)))
        body = region[region.index("static void pg_nvme("):]
        body = body[:body.index("\nstatic void pg_walk(")]
        for key in ("progif", "command", "status", "int_line", "int_pin", "bar0", "bar1", "bar0_64", "caps"):
            self.assertIn('"%s"' % key, body if key != "caps" else region)
        self.assertIn("pg_dmar_field(&r, b, d, f, 0, 0);", body)

    def test_the_caps_walker_is_one_shared_function(self):
        region = self._region()
        self.assertEqual(len(re.findall(r"^static void pg_caps_field\(", region, flags=re.M)), 1)
        # C9-P3g0e RE-POINT (documented flip, A0-named): the storage rows of C9-P3g0e are a third caller of the SAME walker
        self.assertEqual(len(re.findall(r"pg_caps_field\(&r, b, d, f\);", region)), 3, "the xHCI's rows, the NVMe's and the storage rows all call it")
        self.assertEqual(region.count('pg_key(r, "caps")'), 1, "the capability walk is written once")
        self.assertEqual(region.count('pg_key(&r, "caps")'), 0, "no inline copy of the walk is left in a row builder")
        self.assertEqual(len(re.findall(r"^static void pg_dmar_field\(", region, flags=re.M)), 1)

    def test_the_walk_selects_the_nvme_class_in_one_place(self):
        region = self._region()
        self.assertEqual(len(re.findall(r"\(cls >> 8\) == 0x010802u", region)), 1)
        self.assertIn("#define PG_MAXNVME  4", region)
        self.assertEqual(region.count("#ifndef PLANT_P3G0D_NO_NVME_BRANCH"), 1)

    def test_the_pin_is_read_from_offset_0x3d_and_the_plant_from_0x3e(self):
        region = self._region()
        self.assertRegex(region, r"#ifdef PLANT_P3G0D_PIN_FROM_3E\n#define PG_NVME_PIN_OFF 0x3Eu\n#else\n#define PG_NVME_PIN_OFF 0x3Du\n#endif")
        # two #defines (default and plant), one read in the row, one in the summary line
        self.assertEqual(region.count("PG_NVME_PIN_OFF"), 4)
        self.assertEqual(len(re.findall(r"pg_cfg8\(b, d, f, PG_NVME_PIN_OFF\)", region)), 2, "the row and the summary read the same macro")
        self.assertNotIn("0x3D)", self._region().split("static void pg_nvme(")[1].split("static void pg_walk(")[0], "no literal pin offset in the NVMe row builder")

    def test_the_summary_additions_stay_inside_the_bounds_by_construction(self):
        region = self._region()
        self.assertIn("#define PG_SUMLINES 24", region)
        self.assertIn("#define PG_SUMCOLS  150", region)
        # C9-P3g0e RE-POINT (documented flip, A0-named): the same line now ends with ` stor=<count>` after ` nvme=<count>`
        self.assertIn('sl_s(" xhci="); sl_d(pg_nusb); sl_s(" nvme="); sl_d(pg_nnvme); sl_s(" stor="); sl_d(pg_nstor); sl_close(0);', region)
        self.assertIn("i < pg_nnvme && i < PG_MAXNVME && i < 2u", region, "at most two controller lines")
        self.assertIn('if (pg_nnvme > 2u) { sl_open(); sl_s("nvme: ")', region, "then one count line")

    def test_the_xhci_rows_are_still_built_by_the_same_calls(self):
        region = self._region()
        for k in XHCI_KINDS:
            self.assertEqual(region.count('pg_head(&r, "%s")' % k), 1)
        self.assertIn('pg_usb_drhd[idx] : 0', region)

    def test_the_two_p3g0d_plants_exist_in_the_source(self):
        region = self._region()
        self.assertIn("#ifdef PLANT_P3G0D_PIN_FROM_3E", region)
        self.assertIn("#ifndef PLANT_P3G0D_NO_NVME_BRANCH", region)

    def test_the_row_kinds_listing_equals_the_source(self):
        p = os.path.join(EVID, "ROW-KINDS.txt")
        if not os.path.exists(p):
            self.skipTest("SKIP NO-CELLS: ROW-KINDS.txt is not filed in %s" % EVID)
        listed = tuple(sorted(re.findall(r"^([a-z0-9-]+)\s+fields:", _read(p), flags=re.M)))
        seen_not = re.search(r"KINDS NOT SEEN IN ANY FILED CELL: (\[.*\])", _read(p))
        absent = eval(seen_not.group(1)) if seen_not else []   # a literal list the listing wrote itself
        # C9-P3g0e RE-POINT (documented flip, A0-named): this listing is the filed record of what C9-P3g0d wrote (24 kinds); the two kinds
        # C9-P3g0e adds are listed in its own ROW-KINDS.txt, so the documented set minus them is what this file must equal.
        self.assertEqual(tuple(sorted(set(listed) | set(absent))), tuple(sorted(set(g0c.ROW_KINDS) - {"pci-stor", "pci-stor-caps", "pci-msi", "fw-dmar-status", "fw-dmar-gsts", "pci-xhci-legsup"})))   # C9-P3g0f RE-POINT: and the one kind it adds; C9-P3g0g RE-POINT: and the two it adds
        for k in NVME_KINDS:
            self.assertIn(k, listed)
            line = re.search(r"^%s\s+fields: (.*)$" % k, _read(p), flags=re.M).group(1).split(", ")
            self.assertEqual(line, NVME_FIELDS[k], k)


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


def _cfgs(stem):
    """{bdf: dump text} for the cfg-<stem>-<bb_dd.f>.txt files filed beside a cell."""
    out = {}
    if os.path.isdir(CELLS):
        for fn in os.listdir(CELLS):
            m = re.match(r"cfg-%s-([0-9a-f]{2})_([0-9a-f]{2})\.(\d)\.txt$" % re.escape(stem), fn)
            if m:
                out["%s:%s.%s" % m.groups()] = _read(os.path.join(CELLS, fn))
    return out


def _cellset(tc, stem):
    s, i = _need(tc, "serial-%s.txt" % stem, "infopci-%s.txt" % stem)
    return s, i, _cfgs(stem)


PEN_NVME_CELLS = ("pen-n1", "pen-nq35", "pen-n3", "pen-n5", "pen-nbr")


class TestFiledCells(unittest.TestCase):
    def test_every_pen_cell_with_an_nvme_equals_the_emulators_own_listing(self):
        for stem in PEN_NVME_CELLS:
            s, i, cfg = _cellset(self, stem)
            self.assertGreaterEqual(len(nvme_in_info_pci(i)), 1, stem)
            self.assertGreaterEqual(len(cfg), 1, stem + ": the emulator's own configuration read is filed")
            self.assertEqual(check_cell(s, i, cfg), [], stem)
            common_checks(self, s)
            self.assertIn("mode=print", summary_block(s)[0])

    def test_the_record_cell_equals_the_emulators_own_listing_and_reads_back(self):
        for stem in ("rec-n1", "rec-n3"):
            s, i, cfg = _cellset(self, stem)
            self.assertEqual(check_cell(s, i, cfg), [], stem)
            f = common_checks(self, s)
            self.assertIn("mode=record", summary_block(s)[0])
            rec, = _need(self, "record-%s.json" % stem)
            ondisk = g0c.ondisk_rows(json.loads(rec))
            self.assertEqual(ondisk, [d for d, _ in f["rows"]], "the on-disk rows are the printed rows")
            for k in NVME_KINDS:
                self.assertTrue(any(d["device"] == k for d in ondisk), "%s rides the record" % k)

    def test_the_pin_the_nvme_presents_and_the_capabilities_it_lists_are_in_the_filed_cell(self):
        s, i, cfg = _cellset(self, "pen-n1")
        e = next(iter(nvme_in_info_pci(i).values()))
        self.assertEqual(e["id"], "1b36:0010")
        rows = nvme_rows(s)
        self.assertEqual(len(rows["pci-nvme"]), 1)
        self.assertEqual(rows["pci-nvme"][0]["int_pin"], "0x%02x" % e["pin"])
        self.assertEqual(rows["pci-nvme"][0]["int_line"], "0x%02x" % e["irq"])
        c = parse_cfg(next(iter(cfg.values())))
        self.assertNotEqual(c[0x3D], c[0x3E], "the pin byte and the minimum-grant byte differ here, so the 0x3E plant is a differing value")
        self.assertNotEqual(rows["pci-nvme-caps"][0]["caps"], "none")

    def test_the_nvme_behind_a_bridge_is_found(self):
        s, i, cfg = _cellset(self, "pen-nbr")
        listed = nvme_in_info_pci(i)
        self.assertTrue(all(not b.startswith("00:") for b in listed), "the lab put it on a secondary bus: %s" % sorted(listed))
        self.assertEqual(check_cell(s, i, cfg), [])

    def test_three_controllers_show_two_lines_and_a_count_and_five_write_four_rows(self):
        s3, i3, c3 = _cellset(self, "pen-n3")
        self.assertEqual((summary_nvme_count(s3), len(summary_nvme_lines(s3))), (3, 2))
        self.assertIn(SUMMARY_PREFIX + "nvme: 1 more not listed", summary_block(s3))
        s5, i5, c5 = _cellset(self, "pen-n5")
        self.assertEqual(summary_nvme_count(s5), 5)
        self.assertEqual([len(v) for v in nvme_rows(s5).values()], [MAX_NVME] * 3, "at most four controllers write rows")
        self.assertIn(SUMMARY_PREFIX + "nvme: 3 more not listed", summary_block(s5))
        for s in (s3, s5):
            self.assertTrue(g0c.summary_is_last(s)[0])
            self.assertLessEqual(len(summary_block(s)), 24)

    def test_control_the_default_cell_with_no_nvme_prints_zero_and_no_row(self):
        s, i = _need(self, "serial-pen-d0.txt", "infopci-pen-d0.txt")
        self.assertEqual(nvme_in_info_pci(i), {})
        self.assertEqual(summary_nvme_count(s), 0)
        self.assertEqual(summary_nvme_lines(s), [])
        self.assertEqual(rows_text(s, NVME_KINDS), [])
        self.assertEqual(check_cell(s, i, {}), [])
        common_checks(self, s)
        s2 = _cell("serial-rec-d0.txt")
        if s2 is not None:
            self.assertEqual((summary_nvme_count(s2), rows_text(s2, NVME_KINDS)), (0, []))

    def test_control_the_check_can_fail_on_a_cell_that_has_an_nvme(self):
        s, i = _need(self, "serial-pen-d0.txt", "infopci-pen-n1.txt")
        self.assertNotEqual(check_cell(s, i, {}), [], "a boot that shows no NVMe, against an emulator that lists one, is a problem")

    def test_plant_the_pin_read_from_0x3e_reds_the_cell_by_a_differing_value(self):
        s, i, cfg = _cellset(self, "plant-pin3e")
        bad = check_cell(s, i, cfg)
        self.assertTrue(any("int_pin" in b for b in bad), bad)
        self.assertTrue(any("summary line/pin/command" in b for b in bad), bad)
        e = next(iter(nvme_in_info_pci(i).values()))
        row = nvme_rows(s)["pci-nvme"][0]
        self.assertNotEqual(row["int_pin"], "0x%02x" % e["pin"])
        honest, hi, hc = _cellset(self, "pen-n1")
        self.assertEqual(check_cell(honest, hi, hc), [], "the same cell without the plant is clean")

    def test_plant_the_dropped_nvme_branch_reds_the_cell_by_missing_rows(self):
        s, i, cfg = _cellset(self, "plant-nobranch")
        bad = check_cell(s, i, cfg)
        self.assertTrue(any("rows for []" in b for b in bad), bad)
        self.assertEqual(summary_nvme_count(s), 0)
        self.assertEqual(rows_text(s, NVME_KINDS), [])
        self.assertGreaterEqual(len(nvme_in_info_pci(i)), 1)

    def test_the_xhci_trio_is_byte_equal_to_the_c9_p3g0c_cells(self):
        n = 0
        for cell in ("d0", "q35i", "br"):
            after, = _need(self, "serial-pen-%s.txt" % cell)
            before = _cell("serial-pen-%s.txt" % cell, OLD_CELLS)
            if before is None:
                self.skipTest("SKIP NO-CELLS: the C9-P3g0c cell %s is not filed" % cell)
            b, a = rows_text(before, XHCI_KINDS), rows_text(after, XHCI_KINDS)
            self.assertGreaterEqual(len(b), 3, cell)
            self.assertEqual(a, b, cell)
            n += len(b)
            # the xHCI lines of the summary are equal too
            self.assertEqual([ln for ln in summary_block(after) if ln.startswith(SUMMARY_PREFIX + "xhci ")],
                             [ln for ln in summary_block(before) if ln.startswith(SUMMARY_PREFIX + "xhci ")], cell)
        self.assertGreaterEqual(n, 12)

    def test_control_the_trio_comparison_can_fail(self):
        after, = _need(self, "serial-pen-d0.txt")
        before = _cell("serial-pen-d0.txt", OLD_CELLS)
        if before is None:
            self.skipTest("SKIP NO-CELLS: the C9-P3g0c cell d0 is not filed")
        planted = after.replace('"int_pin":"0x01"', '"int_pin":"0x00"', 1)
        self.assertNotEqual(planted, after)
        self.assertNotEqual(rows_text(planted, XHCI_KINDS), rows_text(before, XHCI_KINDS))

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
                block = summary_block(s)
                self.assertLessEqual(len(block), 24, fn)
                self.assertLessEqual(max(len(ln) for ln in block), 150, fn)
                self.assertTrue(g0c.summary_is_last(s)[0], fn)
                seen += 1
        if not seen:
            self.skipTest("SKIP NO-CELLS: no serial is filed in %s" % CELLS)

    def test_control_the_summary_position_check_reds_a_line_after_it(self):
        s, = _need(self, "serial-pen-n1.txt")
        self.assertTrue(g0c.summary_is_last(s)[0])
        self.assertFalse(g0c.summary_is_last(s.replace("BODY-HALT", "XX\nBODY-HALT"))[0])


# ============================================================================================
# GUEST: FRESH BOOTS (the P2a and O01B helpers hold the guest lock and their own pidfile)
# ============================================================================================
def _guest_ok():
    return g0c._guest_ok()


MON_PY = r'''
import socket, sys, time
s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
s.connect(sys.argv[1]); s.settimeout(0.25)
def drain(total):
    buf = b""; end = time.time() + total
    while time.time() < end:
        try:
            d = s.recv(65536)
            if not d: break
            buf += d
            if buf.rstrip().endswith(b"(qemu)"): break
        except socket.timeout:
            if buf.rstrip().endswith(b"(qemu)"): break
    return buf
drain(0.8)
settle = float(sys.argv[2])
for c in sys.argv[3:]:
    s.send((c + "\n").encode())
    out = drain(settle)
    sys.stdout.write("=== CMD " + c + "\n" + out.decode(errors="replace").replace("\r", "") + "\n")
'''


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

    def _boot(self, tag, nvme, fault=""):
        """a pen boot of the stick with `nvme` NVMe controllers beside it; (serial, `info pci` text, {bdf: configuration dump})."""
        key = (tag, nvme, fault)
        if key in self.cache:
            return self.cache[key]
        p2a = self.p2a
        probe = self._stick(tag, fault)
        sec = p2a._second_disk()
        wd = p2a._WD
        p2a._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
        extra = ""
        for k in range(nvme):
            p2a._ssh("[ -s %s/nv%d.img ] || truncate -s 8M %s/nv%d.img" % (wd, k, wd, k), timeout=30, check=True)
            extra += (" -drive if=none,id=nv%d,format=raw,file=%s/nv%d.img -device nvme,serial=p3g0d%d,drive=nv%d" % (k, wd, k, k, k))
        tail = ("-m 256 -cpu qemu64 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on -device qemu-xhci "
                "-device usb-storage,drive=stick,bootindex=0 -drive file=%s,format=raw,if=ide,index=2 -bios /usr/share/ovmf/OVMF.fd%s"
                % (probe, sec, extra))
        mon = "%s/mon-%s.sock" % (wd, tag)
        pidfile, ser = p2a._run_boot_background(tail, tag, mon, wait_s=100)
        try:
            hit = p2a._wait_for_marker(ser, "BODY-HALT", budget_s=100, step_s=2)
            info, cfgs = "", {}
            if hit:
                time.sleep(1)
                info = p2a._ssh("python3 %s/mon.py %s 1.5 'info pci'" % (wd, mon), timeout=60).stdout.decode(errors="replace")
                for bdf in nvme_in_info_pci(info):
                    b, d, f = [int(x, 16) for x in re.match(r"([0-9a-f]+):([0-9a-f]+)\.(\d)", bdf).groups()]
                    cmds = []
                    for off in range(0, 256, 4):
                        cmds += ["o /w 0xcf8 0x%08x" % (0x80000000 | (b << 16) | (d << 11) | (f << 8) | off), "i /w 0xcfc"]
                    cfgs[bdf] = p2a._ssh("python3 %s/mon.py %s 2.0 %s" % (wd, mon, " ".join("'%s'" % c for c in cmds)),
                                         timeout=300).stdout.decode(errors="replace")
            text = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
        finally:
            p2a._kill_pidfile(pidfile)
        self.assertTrue(hit, "the boot reached BODY-HALT inside its ceiling")
        self.cache[key] = (text, info, cfgs)
        return self.cache[key]

    def test_pen_cell_with_an_nvme_equals_the_emulators_own_listing(self):
        s, i, c = self._boot("g-n1", 1)
        self.assertEqual(len(nvme_in_info_pci(i)), 1)
        self.assertEqual(check_cell(s, i, c), [])
        common_checks(self, s)

    def test_default_cell_with_no_nvme_prints_zero_and_no_row(self):
        s, i, c = self._boot("g-d0", 0)
        self.assertEqual((summary_nvme_count(s), rows_text(s, NVME_KINDS), summary_nvme_lines(s)), (0, [], []))
        common_checks(self, s)

    def test_plant_pin_from_0x3e_reds_the_cell(self):
        s, i, c = self._boot("g-pin3e", 1, fault="PLANT_P3G0D_PIN_FROM_3E")
        self.assertTrue(any("int_pin" in b for b in check_cell(s, i, c)))

    def test_plant_dropped_nvme_branch_reds_the_cell(self):
        s, i, c = self._boot("g-nobranch", 1, fault="PLANT_P3G0D_NO_NVME_BRANCH")
        self.assertTrue(any("rows for []" in b for b in check_cell(s, i, c)))
        self.assertEqual(summary_nvme_count(s), 0)

    def test_record_cell_with_an_nvme_rows_read_back_equal_to_the_serial(self):
        import test_o01b as o
        old_wd, old_q = o._WD, o._QEMU
        try:
            out = o._build("src")
            wd = o._WD
            o._ssh("[ -s %s/nv0.img ] || truncate -s 8M %s/nv0.img" % (wd, wd), timeout=30, check=True)
            o._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
            mon = "%s/mon-p3g0d-rec.sock" % wd
            o._QEMU = old_q + " -monitor unix:%s,server,nowait -drive if=none,id=nv0,format=raw,file=%s/nv0.img -device nvme,serial=p3g0d0,drive=nv0" % (mon, wd)
            img = o._mkdisk("p3g0d")
            b = o._boot(out, img, o._PAIR, "p3g0d-rec", o._FULL, 100)
            s = b["serial"]
            f = common_checks(self, s)
            self.assertIn("mode=record", summary_block(s)[0])
            self.assertEqual(summary_nvme_count(s), 1)
            rec = o._record(img)
            self.assertEqual(g0c.ondisk_rows(rec), [d for d, _ in f["rows"]])
            for k in NVME_KINDS:
                self.assertTrue(any(d["device"] == k for d, _ in f["rows"]))
        finally:
            o._WD, o._QEMU = old_wd, old_q
            o._ssh(o._bbg.remove_own(o._WD), timeout=120)


if __name__ == "__main__":
    unittest.main()
