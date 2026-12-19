# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a freestanding
# body, at bring-up, reading PCI configuration space by port I/O and recording what it read as observation rows through the
# emitter that already records the USB, NVMe and storage controllers' rows; this unit adds, for each described function that lists a
# message-signalled-interrupt capability, that capability's own registers, and a line of the end-of-boot summary). The code is
# read-only toward the machine. Builds and boots the body in the pinned lab guest's nested emulator only, never on real hardware.
# NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3g0f acceptance — THE REAL MACHINE'S MSI AND MSI-X REGISTERS ARE READ AND PRINTED ON THE SCREEN
(planning/exec/C9-P3g0f-THE-REAL-MACHINES-MSI-AND-MSI-X-REGISTERS-ARE-READ-AND-PRINTED-ON-THE-SCREEN.md,
sha256 f82baf3a279632afb94678b3a1485ed27e593709ca6c3ca341eb9c57e280094d, RE-MINT 1 of 3a8f02fe).

The boot scan (C9-P3g0c, d, e) prints each described function's capability ids and offsets. It now also reads, from configuration
space only, the registers INSIDE the message-signalled-interrupt capabilities: for each described function (the xHCI, NVMe and
other storage functions) one `pci-msi` row per capability id 0x05 (MSI) or 0x11 (MSI-X): `bdf`, `capid` (the raw identifier byte; NOT a field called `kind`, which every row already carries as "device-discovery"), `ptr` (the capability's offset),
`control` (the 16-bit word at +2) and, for MSI-X, `tbl` and `pba` (the dwords at +4 and +8, raw). The end-of-boot summary shows at most
four `msi <bdf> msi=0x<control> msix=0x<control> tbl=<BIR>+0x<offset> pba=<BIR>+0x<offset>` lines, then `msi: <n> more not listed`.
Nothing is decoded in a row; nothing is read from a device's memory registers or BARs (no MSI-X table contents, no pending bits).

CLASSES
  TestSourceShape      host: the edit lives in the marked region; diskcheck.c beside the region, kmain.c and the files the plan forbids are
                       byte-equal to BASE_COMMIT (vmx.c to its P3m1 hash); the region still writes no device; the row kind and its fields;
                       the capability walks are bounded the same way; the summary is bounded by construction; both plants exist;
                       the ROW-KINDS.txt listing equals the source's kinds. Each check has a plant that reds it.
  TestFiledCells       host: the checker run on the cell serials FILED in the evidence folder: every `pci-msi` row and summary line equals the
                       emulator's own read of the function's configuration space (the cfg-* captures, taken through the emulated I/O ports);
                       the cells with no message-signalled function print no row and no line; the two plants red their cells; the
                       existing rows and lines are byte-equal to the C9-P3g0e cells of the same shape; every row within 256 bytes; the
                       summary block within 24 lines and 150 columns, last.
  TestTranscriptModulesNameTheNewKind  host: the p2b module's scan-kind tuple names `pci-msi` (its stick boots have an xHCI).
  TestGuestCells       guest: the same checkers on fresh boots.
This module starts no nested emulator of its own: its boots go through the P2a and O01B helpers, which hold the guest lock and
their own pidfile (tests/body_boot_guard.py).
Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_p3g0f_the_real_machines_msi_registers -v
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
import test_c9_p3g0e_the_real_machines_other_storage_answers as g0e  # noqa: E402

EVID = os.path.join(ROOT, "planning", "evidence",
                    "C9-P3g0f-THE-REAL-MACHINES-MSI-AND-MSI-X-REGISTERS-ARE-READ-AND-PRINTED-ON-THE-SCREEN")
CELLS = os.path.join(EVID, "cells")
OLD_CELLS = g0e.CELLS            # the C9-P3g0e cells: the before side of the byte-equality of the existing rows
DISKCHECK_C = g0c.DISKCHECK_C
KMAIN_C = g0c.KMAIN_C

# the tree before this unit's first edit (src/awigos/body is byte-equal to it outside diskcheck.c's marked region)
# AWIG-RENAME-BULK: BASE_COMMIT stays the unit's own (pre-rename) base and is read ONLY for the fixed object below (the old vmx.c and its P3m1 hash);
# every comparison with the head reads the rebase commit instead (the same tree but for the rename's words and paths, plus the marked units landed since).
BASE_COMMIT = "a33310b1cc15ea6b4297ee279e18e6e09321308e"
REBASE = rebase_pin.REBASE_COMMIT
VMX_P3M1_SHA256 = g0e.VMX_P3M1_SHA256

MSI_KIND = "pci-msi"
MSI_FIELDS = {"msi": ["source", "bdf", "capid", "ptr", "control"], "msix": ["source", "bdf", "capid", "ptr", "control", "tbl", "pba"]}
ID_MSI, ID_MSIX = 0x05, 0x11
KIND_OF_CAPID = {"0x05": "msi", "0x11": "msix"}
OWED_ITEM_OLD, OWED_ITEM_NEW = "message-signalled-interrupts-enabled", "msix-table-and-pending-bits"
SHOWN_MSI = 4
SUMMARY_PREFIX = g0c.SUMMARY_PREFIX
ROW_BOUND = g0c.ROW_BOUND
FAMILY_KINDS = g0d.XHCI_KINDS + g0d.NVME_KINDS + g0e.STOR_KINDS
FILES_THAT_MUST_NOT_MOVE = g0e.FILES_THAT_MUST_NOT_MOVE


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
# THE SERIAL AND THE EMULATOR'S OWN READ OF CONFIGURATION SPACE (the checkers; each is run on a filed cell and on a fresh boot)
# ============================================================================================
def row_kinds(rows):
    """['msi' | 'msix'] of rows, read from the raw capid byte"""
    return [KIND_OF_CAPID[d["capid"]] for d in rows]


def msi_rows(serial):
    """[payload dict] for the `pci-msi` rows, in print order."""
    return [d for d, _t in g0c.scan_rows(serial) if d["device"] == MSI_KIND]


def described_bdfs(serial):
    """the functions the body describes, in the order its controller lines print: the xHCIs, then the NVMe controllers, then the other storage
    controllers (every function that has rows, not only the two shown on the screen)."""
    rows = g0c.scan_rows(serial)
    out = []
    for kind in ("pci-xhci", "pci-nvme", "pci-stor"):
        out += [d["bdf"] for d, _ in rows if d["device"] == kind]
    return out


def described_in_info_pci(text):
    """{bdf: entry} for the functions the emulator lists that the body describes: an xHCI (USB controller, 1b36:000d), an NVM Express controller, or a
    mass-storage controller of any other subclass. These are the functions whose configuration space the cell tool dumps."""
    out = {}
    for b, f in g0d.info_pci_functions(text).items():
        if f["desc"] == "USB controller" or f["id"] == "1b36:000d":
            out[b] = f
    out.update(g0d.nvme_in_info_pci(text))
    out.update(g0e.stor_in_info_pci(text))
    return out


def summary_msi_lines(serial):
    return [ln for ln in g0c.summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "msi ")]


def summary_msi_more(serial):
    return [ln for ln in g0c.summary_block(serial) if ln.startswith(SUMMARY_PREFIX + "msi: ")]


_SUM_RE = re.compile(re.escape(SUMMARY_PREFIX) + r"msi ([0-9a-f]{2}:[0-9a-f]{2}\.\d)(?: msi=0x([0-9a-f]{4}))?"
                     r"(?: msix=0x([0-9a-f]{4})(?: tbl=(\d)\+0x([0-9a-f]+) pba=(\d)\+0x([0-9a-f]+))?)?$")


def parse_summary_msi(line):
    """{"bdf","msi","msix","tbl":(bir,off),"pba":(bir,off)} from `P3G0C-SUMMARY: msi 00:04.0 msix=0x8003 tbl=0+0x3000 pba=0+0x3800` (None for a field absent)."""
    m = _SUM_RE.match(line)
    if not m:
        return None
    return {"bdf": m.group(1), "msi": int(m.group(2), 16) if m.group(2) else None, "msix": int(m.group(3), 16) if m.group(3) else None,
            "tbl": (int(m.group(4)), int(m.group(5), 16)) if m.group(4) else None, "pba": (int(m.group(6)), int(m.group(7), 16)) if m.group(6) else None}


def _le16(cfg, off):
    return cfg[off] | cfg[off + 1] << 8


def _le32(cfg, off):
    return int.from_bytes(cfg[off:off + 4], "little")


def expected_msi(cfg):
    """the capabilities of one function the way the body must read them, from the emulator's own 256 configuration bytes: [(kind, ptr, control, tbl, pba)] in
    list order (the walk of g0d.cfg_caps, bound 12); tbl and pba are None for MSI, and for an MSI-X capability whose locators would pass offset 0xFF."""
    out = []
    for cid, ptr in g0d.cfg_caps(cfg):
        if cid == ID_MSI:
            out.append(("msi", ptr, _le16(cfg, ptr + 2), None, None))
        elif cid == ID_MSIX:
            inside = ptr + 12 <= 0x100
            out.append(("msix", ptr, _le16(cfg, ptr + 2), _le32(cfg, ptr + 4) if inside else None, _le32(cfg, ptr + 8) if inside else None))
    return out


def check_msi_cell(serial, cfgs):
    """Every `pci-msi` row and every `msi` summary line of one boot against the emulator's own read of each described function's configuration space.
    `cfgs` is {bdf: dump text}. Returns a list of problems; an empty list means the rows and the summary equal that read, for every described function.
    A plant (the control word read from the wrong offset, the MSI-X branch dropped) must make this list non-empty: the check can fail."""
    bad = []
    fns = described_bdfs(serial)
    rows = msi_rows(serial)
    exp_rows, exp_sum = [], []
    for bdf in fns:
        if bdf not in cfgs:
            bad.append("%s is described by the body but the emulator's own configuration read of it is not filed" % bdf)
            continue
        want = expected_msi(g0d.parse_cfg(cfgs[bdf]))
        for kind, ptr, ctl, tbl, pba in want:
            exp_rows.append((bdf, kind, ptr, ctl, tbl, pba))
        if want:
            exp_sum.append((bdf, want))
    got_rows = []
    for d in rows:
        keys = [k for k in d if k not in ("kind", "device", "present")]
        kind = KIND_OF_CAPID.get(d.get("capid"), "?")
        got_rows.append((d["bdf"], kind, int(d["ptr"], 16), int(d["control"], 16),
                         int(d["tbl"], 16) if "tbl" in d else None, int(d["pba"], 16) if "pba" in d else None))
        if keys != MSI_FIELDS.get(kind, []):
            bad.append("%s capid %s row field order %s != %s" % (d["bdf"], d.get("capid"), keys, MSI_FIELDS.get(kind)))
    if exp_rows != got_rows and all(b in cfgs for b in fns):
        bad.append("pci-msi rows %s != the emulator's own read %s" % (got_rows, exp_rows))
    # the summary: the functions that list a capability, in order, first four, then the count
    shown = [parse_summary_msi(ln) for ln in summary_msi_lines(serial)]
    if any(s is None for s in shown):
        bad.append("a summary msi line did not parse: %r" % summary_msi_lines(serial))
        shown = [s for s in shown if s]
    if all(b in cfgs for b in fns):
        if [s["bdf"] for s in shown] != [b for b, _ in exp_sum][:SHOWN_MSI]:
            bad.append("summary msi lines are for %s, expected %s" % ([s["bdf"] for s in shown], [b for b, _ in exp_sum][:SHOWN_MSI]))
        for s in shown:
            want = dict((k, (p, c, t, q)) for k, p, c, t, q in next((w for b, w in exp_sum if b == s["bdf"]), []))
            if s["msi"] != (want["msi"][1] if "msi" in want else None):
                bad.append("%s summary msi=%r != the configuration word %r" % (s["bdf"], s["msi"], want.get("msi")))
            if s["msix"] != (want["msix"][1] if "msix" in want else None):
                bad.append("%s summary msix=%r != the configuration word %r" % (s["bdf"], s["msix"], want.get("msix")))
            if "msix" in want and want["msix"][2] is not None:
                if s["tbl"] != (want["msix"][2] & 7, want["msix"][2] & ~7) or s["pba"] != (want["msix"][3] & 7, want["msix"][3] & ~7):
                    bad.append("%s summary tbl/pba %r/%r != the configuration dwords %#x/%#x" % (s["bdf"], s["tbl"], s["pba"], want["msix"][2], want["msix"][3]))
        more = summary_msi_more(serial)
        n_more = max(len(exp_sum) - SHOWN_MSI, 0)
        if n_more:
            if more != [SUMMARY_PREFIX + "msi: %d more not listed" % n_more]:
                bad.append("summary 'more not listed' line is %r, expected %d more" % (more, n_more))
        elif more:
            bad.append("summary says more msi functions are not listed, none are: %r" % more)
    return bad


def common_checks(tc, serial):
    f = g0c.facts(serial)
    tc.assertEqual(f["too_long"], 0, "a row passed the emitter's buffer")
    tc.assertLessEqual(f["max_row"], ROW_BOUND)
    ok, why = g0c.summary_is_last(serial)
    tc.assertTrue(ok, why)
    tc.assertEqual(sorted(set(f["kinds"]) - set(g0c.ROW_KINDS)), [])
    return f


def rows_text(serial, kinds):
    return g0d.rows_text(serial, kinds)


def _neutral_owed(ln):
    """the owed row and the owed summary line of the msi item, old text or new, become one token at the same place: F3 changes their texts, not their counts."""
    if '"device":"owed"' in ln and ('"item":"%s"' % OWED_ITEM_OLD in ln or '"item":"%s"' % OWED_ITEM_NEW in ln):
        return "<OWED-MSI-ROW>"
    if ln.startswith(SUMMARY_PREFIX + "owed msi-enabled:") or ln.startswith(SUMMARY_PREFIX + "owed msix-table-and-pending-bits:"):
        return "<OWED-MSI-LINE>"
    return ln


def beside_msi(serial):
    """the scan's printed lines (its rows and its summary block) with the unit's own additions taken out: every `pci-msi` row, every `msi` summary line, and the two lines that
    count them (`begin ... rows=<n> ok=<n>` and `end lines=<n>`). What is left must equal the C9-P3g0e cell of the same shape, line for line."""
    out = []
    for ln in serial.splitlines():
        if ln.startswith("# "):
            continue
        m = g0c._ROW_RE.match(ln)
        if not (ln.startswith(SUMMARY_PREFIX) or (m and json.loads(m.group(1))["payload"].get("device") in g0c.ROW_KINDS)):
            continue   # the boot's other lines (loader, memory figures that vary from boot to boot) are not the scan's
        if '"device":"pci-msi"' in ln or ln.startswith(SUMMARY_PREFIX + "msi ") or ln.startswith(SUMMARY_PREFIX + "msi: "):
            continue
        if ln.startswith(SUMMARY_PREFIX + "begin ") or ln.startswith(SUMMARY_PREFIX + "end "):
            continue
        out.append(_neutral_owed(ln))
    return out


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

    def _fn(self, name):
        region = self._region()
        i = re.search(r"^static (?:void|int|unsigned) %s\(" % re.escape(name), region, flags=re.M).start()
        return region[i:region.index("\n}\n", i)] if "\n}\n" in region[i:i + 2500] else region[i:region.index("\n", i)]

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

    def test_the_msi_row_kind_is_written_with_its_fields_and_no_bar_is_read(self):
        region = self._region()
        kinds = g0c.row_kinds_in(region)
        self.assertIn(MSI_KIND, kinds)
        self.assertEqual(kinds, tuple(sorted(g0c.ROW_KINDS)))
        self.assertEqual(len(g0c.ROW_KINDS), 30)   # C9-P3g0g RE-POINT: 27 + fw-dmar-status + fw-dmar-gsts + pci-xhci-legsup
        body = self._fn("pg_msi")
        for key in ("capid", "ptr", "control", "tbl", "pba"):
            self.assertIn('"%s"' % key, body)
        self.assertEqual(body.count("pg_emit(&r, 1);"), 1, "one row per capability found")
        self.assertNotRegex(body, r'pg_k[a-z]*\(&r, "kind"', "no row field is named kind: the payload already starts with the device-discovery marker under that key")
        self.assertIn('pg_kxw(&r, "capid", id, 2);', body, "the raw identifier byte, printed as control is")
        # the registers are read from configuration space only: no BAR (0x10..0x24), no mapping, no memory read in the new functions
        for name in ("pg_msi", "pg_capfind", "pg_msi_fn"):
            fn = self._fn(name)
            self.assertNotIn("0x10)", fn)
            self.assertNotIn("0x24)", fn)
            self.assertNotIn("phys_to_virt", fn)
            self.assertNotIn("pg_map(", fn)

    def test_the_msix_locators_are_read_only_inside_the_configuration_space(self):
        region = self._region()
        self.assertIn("static int pg_msix_locators_inside(unsigned ptr) { return ptr + 12u <= 0x100u; }", region)
        self.assertEqual(len(re.findall(r"pg_msix_locators_inside\(", region)), 3, "the definition, the row's guard and the summary's guard")

    def test_the_capability_walks_are_bounded_the_same_way(self):
        region = self._region()
        self.assertEqual(region.count("guard++ < 12u"), 3, "pg_caps_field, pg_capfind and pg_msi: the rows' bound (12 entries), written three times")
        self.assertEqual(region.count("guard++ < 8u"), 2, "the summary's own bound is untouched: the xHCI line's and sl_capids")
        self.assertEqual(len(re.findall(r"^static void pg_caps_field\(", region, flags=re.M)), 1)
        self.assertEqual(len(re.findall(r"pg_caps_field\(&r, b, d, f\);", region)), 3)
        self.assertEqual(len(re.findall(r"^static unsigned pg_capfind\(", region, flags=re.M)), 1)

    def test_the_control_word_is_read_from_plus_2_and_the_plant_from_plus_4(self):
        region = self._region()
        self.assertRegex(region, r"#ifdef PLANT_P3G0F_CONTROL_FROM_PLUS4\n#define PG_MSI_CTL_OFF   4u[^\n]*\n#else\n#define PG_MSI_CTL_OFF   2u\n#endif")
        self.assertEqual(len(re.findall(r"pg_cfg16\(b, d, f, ptr \+ PG_MSI_CTL_OFF\)", region)), 1, "the row")
        self.assertEqual(len(re.findall(r"pg_cfg16\(mb, md, mf, pm \+ PG_MSI_CTL_OFF\)", region)), 1, "the summary's MSI word")
        self.assertEqual(len(re.findall(r"pg_cfg16\(mb, md, mf, px \+ PG_MSI_CTL_OFF\)", region)), 1, "the summary's MSI-X word")
        for name in ("pg_msi",):
            self.assertNotIn("ptr + 2u", self._fn(name), "no literal control offset in the row builder")

    def test_the_msix_branch_is_one_macro_for_the_rows_and_the_summary(self):
        region = self._region()
        self.assertRegex(region, r"#ifdef PLANT_P3G0F_NO_MSIX_BRANCH\n#define PG_ID_MSIX       0xFFu[^\n]*\n#else\n#define PG_ID_MSIX       0x11u\n#endif")
        self.assertIn("#define PG_ID_MSI        0x05u", region)
        self.assertEqual(len(re.findall(r"PG_ID_MSIX\)", region)), 2, "the row's test and the summary's lookup")

    def test_the_rows_and_the_summary_walk_the_same_described_functions(self):
        region = self._region()
        self.assertEqual(len(re.findall(r"^static int pg_msi_fn\(", region, flags=re.M)), 1)
        self.assertEqual(len(re.findall(r"pg_msi_fn\(k, i, &mb, &md, &mf\)", region)), 2, "the scan's row loop and the summary's loop")
        self.assertIn("pg_msi(mb, md, mf);", region)
        for fam in ("i < pg_nusb && i < PG_MAXUSB", "i < pg_nnvme && i < PG_MAXNVME", "i < pg_nstor && i < PG_MAXSTOR"):
            self.assertIn(fam, self._region()[self._region().index("static int pg_msi_fn("):][:700])

    def test_the_summary_additions_stay_inside_the_bounds_by_construction(self):
        region = self._region()
        self.assertIn("#define PG_SUMLINES 24", region)
        self.assertIn("#define PG_SUMCOLS  150", region)
        self.assertIn("#define PG_MSI_SHOWN     4u", region)
        self.assertIn("if (shown >= PG_MSI_SHOWN) { continue; }", region, "at most four function lines")
        self.assertIn('if (total > PG_MSI_SHOWN) { sl_open(); sl_s("msi: ")', region, "then one count line")
        self.assertIn('sl_s(" xhci="); sl_d(pg_nusb); sl_s(" nvme="); sl_d(pg_nnvme); sl_s(" stor="); sl_d(pg_nstor); sl_close(0);', region, "the pci functions= line is untouched")

    def test_the_existing_row_builders_are_untouched(self):
        region = self._region()
        for k in g0d.XHCI_KINDS + g0d.NVME_KINDS + g0e.STOR_KINDS:
            self.assertEqual(region.count('pg_head(&r, "%s")' % k), 1)
        self.assertEqual(region.count("sl_capids(b, d, f);"), 2, "the NVMe line and the storage line still share the summary's walker")

    def test_the_owed_item_is_renamed_in_both_places_and_the_old_texts_are_gone(self):
        region = self._region()
        self.assertIn('pg_owed("msix-table-and-pending-bits", ', region)
        self.assertIn('sl_s("owed msix-table-and-pending-bits: not read (they live in the controller\'s BAR)");', region)
        for old in ("message-signalled-interrupts-enabled", "owed msi-enabled", "needs the controller's capability control word and vector table in its BAR", "needs the controller's capability words and vector table"):
            self.assertNotIn(old, region)
        self.assertEqual(len(re.findall(r"pg_owed\(", region)), 3, "the definition and two owed rows: C9-P3g0g reads the other two items, so two rows are gone (RE-POINT)")
        self.assertEqual(len(re.findall(r'sl_s\("owed ', region)), 2, "two owed summary lines: C9-P3g0g replaces the other two with the dmar and legsup lines (RE-POINT)")

    def test_the_old_owed_texts_have_no_reader_in_tests_tools_or_src(self):
        for root in ("tests", "tools", "src"):
            r = subprocess.run(["grep", "-rIl", "--exclude=test_c9_p3g0f_the_real_machines_msi_registers.py", "--exclude=diskcheck.c", "-e", "owed msi-enabled", "-e",
                                "message-signalled-interrupts-enabled", os.path.join(ROOT, root)], capture_output=True, timeout=120)
            self.assertEqual(r.stdout.decode().split(), [], root)

    def test_the_two_p3g0f_plants_exist_in_the_source(self):
        region = self._region()
        self.assertIn("#ifdef PLANT_P3G0F_CONTROL_FROM_PLUS4", region)
        self.assertIn("#ifdef PLANT_P3G0F_NO_MSIX_BRANCH", region)

    def test_the_row_kinds_listing_equals_the_source(self):
        p = os.path.join(EVID, "ROW-KINDS.txt")
        if not os.path.exists(p):
            self.skipTest("SKIP NO-CELLS: ROW-KINDS.txt is not filed in %s" % EVID)
        listed = tuple(sorted(re.findall(r"^([a-z0-9-]+)\s+fields:", _read(p), flags=re.M)))
        seen_not = re.search(r"KINDS NOT SEEN IN ANY FILED CELL: (\[.*\])", _read(p))
        absent = eval(seen_not.group(1)) if seen_not else []   # a literal list the listing wrote itself
        self.assertEqual(tuple(sorted(set(listed) | set(absent))), tuple(sorted(set(g0c.ROW_KINDS) - {"fw-dmar-status", "fw-dmar-gsts", "pci-xhci-legsup"})))   # C9-P3g0g RE-POINT: the listing is what C9-P3g0f wrote (27 kinds)
        self.assertIn(MSI_KIND, listed)
        line = re.search(r"^%s\s+fields: (.*)$" % MSI_KIND, _read(p), flags=re.M).group(1).split(", ")
        self.assertEqual(line, MSI_FIELDS["msix"], "the listing shows the MSI-X shape (the longest); the MSI row stops after `control`")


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
    return g0e._cfgs(stem, folder or CELLS)


def _cellset(tc, stem):
    s, i = _need(tc, "serial-%s.txt" % stem, "infopci-%s.txt" % stem)
    return s, i, _cfgs(stem)


PEN_CELLS = ("pen-d0", "pen-q35", "pen-nq35", "pen-n3", "pen-n5", "pen-br", "pen-nbr", "pen-raid", "pen-nofn")
REC_CELLS = ("rec-d0", "rec-n1")
SAME_SHAPE = {"pen-d0": "pen-d0", "pen-q35": "pen-q35", "pen-nq35": "pen-nq35", "pen-n3": "pen-n3", "pen-n5": "pen-n5", "pen-br": "pen-br",
              "pen-nbr": "pen-nbr", "pen-raid": "pen-raid", "rec-d0": "rec-d0", "rec-n1": "rec-n1"}   # the C9-P3g0e cell of the same shape (the nofn cell has none)


class TestFiledCells(unittest.TestCase):
    def test_every_cell_equals_the_emulators_own_read_of_configuration_space(self):
        for stem in PEN_CELLS + REC_CELLS:
            s, i, cfg = _cellset(self, stem)
            self.assertEqual(check_msi_cell(s, cfg), [], stem)
            self.assertGreaterEqual(len(cfg), 1 if stem in ("pen-nofn", "rec-d0") else 2, stem + ": the emulator's own configuration read is filed")
            common_checks(self, s)
            self.assertIn("mode=%s" % ("record" if stem.startswith("rec-") else "print"), g0c.summary_block(s)[0])

    def test_the_default_pen_cell_prints_the_xhcis_msix_and_nothing_else(self):
        # the plan's section 1 says the default cell prints NO line; the stick boots through qemu-xhci, which lists capability 11 at 0x90 (C9-P3g0f A0, FINDING 1)
        s, i, cfg = _cellset(self, "pen-d0")
        rows = msi_rows(s)
        self.assertEqual([(d["bdf"], d["capid"], d["ptr"]) for d in rows], [("00:04.0", "0x11", "0x90")])
        self.assertEqual(len(summary_msi_lines(s)), 1)
        ide = [d["bdf"] for d, _ in g0c.scan_rows(s) if d["device"] == "pci-stor"]
        self.assertEqual(ide, ["00:01.1"])
        self.assertNotIn("00:01.1", [d["bdf"] for d in rows], "the IDE function lists no message-signalled capability: no row for it")

    def test_control_the_no_function_cells_print_no_row_and_no_line(self):
        for stem in ("rec-d0", "pen-nofn"):
            s, i, cfg = _cellset(self, stem)
            self.assertEqual(msi_rows(s), [], stem)
            self.assertEqual(summary_msi_lines(s) + summary_msi_more(s), [], stem)
            self.assertEqual(rows_text(s, (MSI_KIND,)), [], stem)
            self.assertEqual(check_msi_cell(s, cfg), [], stem)
            for bdf, text in cfg.items():
                self.assertEqual(expected_msi(g0d.parse_cfg(text)), [], "%s %s lists no MSI or MSI-X capability in the emulator's own read" % (stem, bdf))
        s, i, cfg = _cellset(self, "pen-nofn")
        self.assertIn("msi=off", (_cell("serial-pen-nofn.txt").splitlines() or [""])[0], "the cell's own header shows the xHCI with both switched off")

    def test_control_the_check_can_fail_on_a_cell_that_has_a_function(self):
        s, i, cfg = _cellset(self, "pen-nq35")
        self.assertEqual(check_msi_cell(s, cfg), [])
        # the same boot with no row printed, against the emulator's read: a problem
        dropped = "\n".join(ln for ln in s.split("\n") if '"device":"pci-msi"' not in ln)
        self.assertNotEqual(check_msi_cell(dropped, cfg), [])
        # one control word changed in one row
        first = msi_rows(s)[0]["control"]
        planted = s.replace('"control":"%s"' % first, '"control":"0x0000"' if first != "0x0000" else '"control":"0x0001"', 1)
        self.assertNotEqual(planted, s)
        self.assertNotEqual(check_msi_cell(planted, cfg), [])
        # one summary line's table locator changed
        sline = next(ln for ln in summary_msi_lines(s) if "tbl=" in ln)
        planted2 = s.replace(sline, re.sub(r"tbl=\d\+0x[0-9a-f]+", "tbl=5+0x99", sline), 1)
        self.assertNotEqual(check_msi_cell(planted2, cfg), [])

    def test_plant_the_control_word_read_from_plus_4_reds_the_cell_by_a_differing_value(self):
        s, i, cfg = _cellset(self, "plant-ctl4")
        bad = check_msi_cell(s, cfg)
        self.assertTrue(any("pci-msi rows" in b for b in bad), bad)
        self.assertTrue(any("summary msi" in b for b in bad), bad)
        honest, hi, hc = _cellset(self, "pen-nq35")
        self.assertEqual(check_msi_cell(honest, hc), [], "the same shape without the plant is clean")
        # every row, not one: the plant's control words differ from the honest cell's on EVERY row
        a, b = msi_rows(s), msi_rows(honest)
        self.assertEqual(len(a), len(b))
        self.assertTrue(all(x["control"] != y["control"] for x, y in zip(a, b)), "every row's control word differs")

    def test_plant_the_dropped_msix_branch_reds_the_cell_by_missing_rows(self):
        s, i, cfg = _cellset(self, "plant-nomsix")
        bad = check_msi_cell(s, cfg)
        self.assertTrue(any("pci-msi rows" in b for b in bad), bad)
        self.assertEqual(row_kinds(msi_rows(s)), ["msi"], "only the AHCI's MSI row survives: the xHCI's and the NVMe's MSI-X rows are missing")
        self.assertEqual([l for l in summary_msi_lines(s) if "msix=" in l], [])
        honest, hi, hc = _cellset(self, "pen-nq35")
        self.assertEqual(sorted(row_kinds(msi_rows(honest))), ["msi", "msix", "msix"])

    def test_both_capabilities_on_one_function_print_two_rows_and_one_line(self):
        s, i, cfg = _cellset(self, "pen-raid")
        raid = [d for d in msi_rows(s) if d["bdf"] == "00:05.0"]
        self.assertEqual(sorted(row_kinds(raid)), ["msi", "msix"])
        ln = [l for l in summary_msi_lines(s) if " 00:05.0 " in l]
        self.assertEqual(len(ln), 1)
        p = parse_summary_msi(ln[0])
        self.assertIsNotNone(p["msi"])
        self.assertIsNotNone(p["msix"])

    def test_every_row_reads_to_the_same_fields_by_the_estates_reader_and_by_a_last_key_wins_parser(self):
        n = 0
        for stem in PEN_CELLS + REC_CELLS:
            s, = _need(self, "serial-%s.txt" % stem)
            for ln in s.splitlines():
                m = g0c._ROW_RE.match(ln)
                if m and '"device":"pci-msi"' in m.group(1):
                    strict = json.loads(m.group(1), object_pairs_hook=g0c._no_dup_keys)
                    loose = json.loads(m.group(1))
                    self.assertEqual(strict, loose, stem)
                    self.assertEqual(loose["payload"]["kind"], "device-discovery", stem)
                    n += 1
        self.assertGreaterEqual(n, 20)

    def test_control_the_draft_row_with_a_second_kind_key_is_refused_by_the_estates_reader(self):
        draft = os.path.join(EVID, "DRAFT-diskcheck-kind-collision.diff")
        if not os.path.exists(draft):
            self.skipTest("SKIP NO-CELLS: the draft that carried the second kind key is not filed")
        self.assertIn('+            pg_ks(&r, "kind", id == PG_ID_MSI ? "msi" : "msix");', _read(draft))
        row = ('{"payload":{"kind":"device-discovery","device":"pci-msi","present":true,"source":"pci-config","bdf":"00:04.0","kind":"msix",'
               '"ptr":"0x90","control":"0x8003"}}')
        with self.assertRaises(ValueError):
            json.loads(row, object_pairs_hook=g0c._no_dup_keys)
        self.assertEqual(json.loads(row)["payload"]["kind"], "msix", "a last-key-wins parser reads the row as no longer a device-discovery row")

    def test_the_owed_row_and_the_owed_summary_line_carry_the_new_item_and_the_counts_did_not_move(self):
        for after_stem, before_stem in SAME_SHAPE.items():
            after = _cell("serial-%s.txt" % after_stem)
            before = _cell("serial-%s.txt" % before_stem, OLD_CELLS)
            if after is None or before is None:
                self.skipTest("SKIP NO-CELLS: %s is not filed beside both units" % after_stem)
            self.assertEqual(after.count('"item":"%s"' % OWED_ITEM_NEW), 1, after_stem)
            self.assertEqual(after.count('"item":"%s"' % OWED_ITEM_OLD), 0, after_stem)
            self.assertEqual(before.count('"item":"%s"' % OWED_ITEM_OLD), 1, after_stem)
            self.assertEqual(len([l for l in after.splitlines() if l.startswith(SUMMARY_PREFIX + "owed ")]), 4, after_stem)
            self.assertEqual(len([l for l in before.splitlines() if l.startswith(SUMMARY_PREFIX + "owed ")]), 4, after_stem)
            self.assertEqual(sum(1 for l in after.splitlines() if '"device":"owed"' in l), sum(1 for l in before.splitlines() if '"device":"owed"' in l), after_stem)

    def test_the_summary_lists_four_functions_and_counts_the_rest(self):
        s, i, cfg = _cellset(self, "pen-n5")
        self.assertEqual(len(summary_msi_lines(s)), SHOWN_MSI)
        self.assertEqual(summary_msi_more(s), [SUMMARY_PREFIX + "msi: 1 more not listed"], "xHCI + four NVMe: five functions list MSI-X, four are shown")
        self.assertEqual(len(msi_rows(s)), 5)
        self.assertLessEqual(len(g0c.summary_block(s)), 24)
        self.assertEqual(check_msi_cell(s, cfg), [])

    def test_a_function_behind_a_bridge_is_read_the_same_way(self):
        s, i, cfg = _cellset(self, "pen-nbr")
        self.assertIn("01:02.0", [d["bdf"] for d in msi_rows(s)], "the NVMe behind the bridge")
        self.assertEqual(check_msi_cell(s, cfg), [])

    def test_the_existing_rows_and_lines_are_byte_equal_to_the_c9_p3g0e_cells_of_the_same_shape(self):
        nrows = 0
        for after_stem, before_stem in SAME_SHAPE.items():
            after = _cell("serial-%s.txt" % after_stem)
            before = _cell("serial-%s.txt" % before_stem, OLD_CELLS)
            if after is None or before is None:
                self.skipTest("SKIP NO-CELLS: %s is not filed beside both units" % after_stem)
            self.assertEqual(beside_msi(after), beside_msi(before), "%s: every line but the unit's own additions is the C9-P3g0e cell's" % after_stem)
            for kinds in (g0d.XHCI_KINDS, g0d.NVME_KINDS, g0e.STOR_KINDS):
                self.assertEqual(rows_text(after, kinds), rows_text(before, kinds), "%s %s" % (after_stem, kinds[0]))
                nrows += len(rows_text(before, kinds))
        self.assertGreaterEqual(nrows, 60)

    def test_control_the_byte_equality_can_fail(self):
        after = _cell("serial-pen-nq35.txt")
        before = _cell("serial-pen-nq35.txt", OLD_CELLS)
        if after is None or before is None:
            self.skipTest("SKIP NO-CELLS: pen-nq35 is not filed beside both units")
        planted = after.replace('"int_pin":"0x01"', '"int_pin":"0x00"', 1)
        self.assertNotEqual(planted, after)
        self.assertNotEqual(beside_msi(planted), beside_msi(before))
        planted2 = after.replace("P3G0C-SUMMARY: stor 00:1f.2", "P3G0C-SUMMARY: stor 00:1f.3", 1)
        self.assertNotEqual(beside_msi(planted2), beside_msi(before))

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
                self.assertEqual(block[-1], SUMMARY_PREFIX + "end lines=%d dropped=0" % len(block), fn)
                seen += 1
        if not seen:
            self.skipTest("SKIP NO-CELLS: no serial is filed in %s" % CELLS)

    def test_control_the_summary_position_check_reds_a_line_after_it(self):
        s, = _need(self, "serial-pen-d0.txt")
        self.assertTrue(g0c.summary_is_last(s)[0])
        self.assertFalse(g0c.summary_is_last(s.replace("BODY-HALT", "XX\nBODY-HALT"))[0])

    def test_the_record_cells_read_back_the_rows_they_print(self):
        for stem in REC_CELLS:
            s, i, cfg = _cellset(self, stem)
            rec, = _need(self, "record-%s.json" % stem)
            ondisk = g0c.ondisk_rows(json.loads(rec))
            printed = [d for d, _ in g0c.facts(s)["rows"]]
            self.assertEqual(ondisk, printed, "the on-disk rows are the printed rows (%s)" % stem)
        s, i, cfg = _cellset(self, "rec-n1")
        self.assertEqual(row_kinds(msi_rows(s)), ["msix"], "the NVMe's MSI-X row rides the record")
        self.assertTrue(any(d["device"] == MSI_KIND for d in g0c.ondisk_rows(json.loads(_cell("record-rec-n1.json")))))


# ============================================================================================
# HOST: THE RE-POINTED EXPECTATION OF THE ONE TRANSCRIPT MODULE THAT BOOTS AN XHCI (A4)
# ============================================================================================
class TestTranscriptModulesNameTheNewKind(unittest.TestCase):
    """C9-P3g0f A4 re-point: tests/test_c9_p2b_boot_on_the_screen.py carries a tuple of the scan's row kinds that SETS ASIDE the scan's rows from its
    pre/post comparison. Its stick boots (the D0 and R1-FW-SEABIOS cells of C9-P2a) carry `-device qemu-xhci`, whose function lists MSI-X, so each now
    writes a `pci-msi` row. The tuple must name it, or a body boot reds on an unmasked row. (tests/test_o01b.py and tests/test_c7_maint_lost_record_row_repair.py
    boot with an IDE disk and no xHCI or NVMe: no function of theirs lists a message-signalled capability, so their tuples are not moved by this unit; the
    filed cell rec-d0 is the same shape and prints no pci-msi row.)"""
    REL = "tests/test_c9_p2b_boot_on_the_screen.py"

    def _tuple(self, rel):
        src = _read(os.path.join(ROOT, rel))
        m = re.search(r"^_P3G0C_KINDS = \((.*?)\)\n", src, flags=re.M | re.S)
        self.assertIsNotNone(m, rel)
        return tuple(re.findall(r'"([a-z0-9-]+)"', m.group(1)))

    def test_the_tuple_names_the_msi_kind_and_every_other_scan_kind_it_knew(self):
        t = self._tuple(self.REL)
        self.assertIn(MSI_KIND, t)
        self.assertEqual(set(g0c.ROW_KINDS) - set(t), set(g0d.NVME_KINDS) | {"fw-dmar-status", "fw-dmar-gsts"}, "the p2b tuple never carried the NVMe kinds (no boot of its has one) nor the fw-dmar kinds of the unit (no boot of its has a translation unit)")   # C9-P3g0g RE-POINT

    def test_control_the_pre_repoint_tuple_leaves_an_msi_row_unmasked(self):
        row = ('DEVICE-DISCOVERY: {"payload":{"kind":"device-discovery","device":"pci-msi","present":true,"source":"pci-config",'
               '"bdf":"00:04.0","capid":"0x11","ptr":"0x90","control":"0x8003","tbl":"0x00000000","pba":"0x00000800"}} [record=none]')
        t = self._tuple(self.REL)
        old = tuple(k for k in t if k != MSI_KIND)
        pat = lambda kinds: re.compile(r'^(P3G0C-SUMMARY: |DEVICE-DISCOVERY: \{"payload":\{"kind":"device-discovery","device":"(' + "|".join(kinds) + r')")')
        self.assertIsNone(pat(old).match(row), "the old tuple does not set the msi row aside (the red the re-point removes)")
        self.assertIsNotNone(pat(t).match(row))

    def test_the_other_two_transcript_modules_boot_nothing_that_lists_a_capability(self):
        # the filed record cell of their shape (an IDE disk, no xHCI, no NVMe) lists no function with capability 05 or 11
        s, i, cfg = _cellset(self, "rec-d0")
        self.assertEqual(described_bdfs(s), ["00:01.1"])
        self.assertEqual(msi_rows(s), [])
        self.assertIn("-cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc", s.splitlines()[0], "the o01b emulator line: no -device at all")
        self.assertNotIn("-device", s.splitlines()[0])
        self.assertNotIn("xhci", s.splitlines()[0])
        self.assertNotIn("nvme", s.splitlines()[0])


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

    def _boot(self, tag, machine="", extra="", xhci="qemu-xhci", fault=""):
        """a pen boot of the stick; (serial, `info pci` text, {bdf: configuration dump}) for every described function the emulator lists."""
        key = (tag, machine, extra, xhci, fault)
        if key in self.cache:
            return self.cache[key]
        p2a = self.p2a
        probe = self._stick(tag, fault)
        wd = p2a._WD
        p2a._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
        tail = ("%s -m 256 -cpu qemu64 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on -device %s "
                "-device usb-storage,drive=stick,bootindex=0 -drive file=%s,format=raw,if=ide,index=2 -bios /usr/share/ovmf/OVMF.fd %s"
                % (machine, probe, xhci, p2a._second_disk(), extra))
        mon = "%s/mon-%s.sock" % (wd, tag)
        pidfile, ser = p2a._run_boot_background(tail, tag, mon, wait_s=100)
        try:
            hit = p2a._wait_for_marker(ser, "BODY-HALT", budget_s=100, step_s=2)
            info, cfgs = "", {}
            if hit:
                time.sleep(1)
                info = p2a._ssh("python3 %s/mon.py %s 1.5 'info pci'" % (wd, mon), timeout=60).stdout.decode(errors="replace")
                for bdf in list(described_in_info_pci(info)):
                    cfgs[bdf] = p2a._ssh("python3 %s/mon.py %s 2.0 %s" % (wd, mon, " ".join("'%s'" % c for c in _dump_cmds(bdf))),
                                         timeout=300).stdout.decode(errors="replace")
            text = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
        finally:
            p2a._kill_pidfile(pidfile)
        self.assertTrue(hit, "the boot reached BODY-HALT inside its ceiling")
        self.cache[key] = (text, info, cfgs)
        return self.cache[key]

    def _nvme_tail(self):
        p2a = self.p2a
        p2a._ssh("cat > %s/mon.py" % p2a._WD, data=MON_PY.encode(), timeout=30, check=True)
        p2a._ssh("[ -s %s/nv0.img ] || truncate -s 8M %s/nv0.img" % (p2a._WD, p2a._WD), timeout=30, check=True)
        return "-drive if=none,id=nv0,format=raw,file=%s/nv0.img -device nvme,serial=p3g0f0,drive=nv0" % p2a._WD

    def test_default_cell_prints_the_xhcis_msix_equal_to_the_emulators_own_read(self):
        s, i, c = self._boot("f-d0")
        self.assertEqual(check_msi_cell(s, c), [])
        self.assertEqual([(d["bdf"], d["capid"]) for d in msi_rows(s)], [("00:04.0", "0x11")])
        common_checks(self, s)

    def test_q35_cell_with_an_nvme_beside_it_prints_the_three_functions_equal_to_the_emulators_own_read(self):
        s, i, c = self._boot("f-nq35", machine="-machine q35", extra=self._nvme_tail())
        self.assertEqual(check_msi_cell(s, c), [])
        self.assertEqual(sorted(row_kinds(msi_rows(s))), ["msi", "msix", "msix"])
        common_checks(self, s)

    def test_control_the_cell_whose_xhci_lists_no_capability_prints_no_row_and_no_line(self):
        s, i, c = self._boot("f-nofn", xhci="nec-usb-xhci,msi=off,msix=off")
        self.assertEqual(msi_rows(s), [])
        self.assertEqual(summary_msi_lines(s) + summary_msi_more(s), [])
        self.assertEqual(check_msi_cell(s, c), [])
        common_checks(self, s)

    def test_plant_control_word_from_plus_4_reds_the_cell(self):
        s, i, c = self._boot("f-ctl4", machine="-machine q35", extra=self._nvme_tail(), fault="PLANT_P3G0F_CONTROL_FROM_PLUS4")
        self.assertTrue(any("pci-msi rows" in b for b in check_msi_cell(s, c)))

    def test_plant_dropped_msix_branch_reds_the_cell(self):
        s, i, c = self._boot("f-nomsix", machine="-machine q35", extra=self._nvme_tail(), fault="PLANT_P3G0F_NO_MSIX_BRANCH")
        self.assertTrue(any("pci-msi rows" in b for b in check_msi_cell(s, c)))
        self.assertEqual(row_kinds(msi_rows(s)), ["msi"])

    def test_record_cell_rows_read_back_equal_to_the_serial(self):
        import test_o01b as o
        old_wd, old_q = o._WD, o._QEMU
        try:
            out = o._build("src")
            wd = o._WD
            o._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
            mon = "%s/mon-p3g0f-rec.sock" % wd
            o._QEMU = old_q + " -monitor unix:%s,server,nowait" % mon
            img = o._mkdisk("p3g0f")
            b = o._boot(out, img, o._PAIR, "p3g0f-rec", o._FULL, 100)
            s = b["serial"]
            f = common_checks(self, s)
            self.assertIn("mode=record", g0c.summary_block(s)[0])
            self.assertEqual(msi_rows(s), [], "this shape (an IDE disk, no xHCI) has no function that lists a message-signalled capability")
            rec = o._record(img)
            self.assertEqual(g0c.ondisk_rows(rec), [d for d, _ in f["rows"]])
        finally:
            o._WD, o._QEMU = old_wd, old_q
            o._ssh(o._bbg.remove_own(o._WD), timeout=120)


if __name__ == "__main__":
    unittest.main()
