# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a boot-stick image
# made from one commit by the one command, carried to the host, and booted in the pinned lab guest's nested emulator under
# a set of emulated machine shapes: the real-machine summary block on the screen, then the declared 40-cell machine-shape
# matrix of C9-P2a). Builds nothing of its own: the image is an input. It opens no block device and runs no writer.
# NON-GOAL: no offensive capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P3n acceptance — THE STICK IS MADE FROM THIS TREE BY THE ONE COMMAND AND THE MACHINE-SHAPE MATRIX RUNS ON THAT VERY IMAGE
(planning/exec/C9-P3n-THE-STICK-IS-MADE-FROM-THIS-TREE-BY-THE-ONE-COMMAND-AND-THE-MACHINE-SHAPE-MATRIX-RUNS-ON-THAT-VERY-IMAGE.md,
sha256 2153ecf4e99483b867273f0d5257424dca00a61ab56f3e39766e0c4f2b770320).

The image under test is a FILE made by tools/probe/make-stick.sh at one pinned commit and kept OUTSIDE the repository; its sha256
is filed in the evidence folder (IMAGE-SHA256.txt). Nothing here rebuilds it: this module carries the host's copy into the lab guest
(checking the sha256 on both sides), boots THAT file, and checks what the boots print.

CLASSES
  TestSourceShape        host: this module opens no block device and runs no writer; the files the plan forbids are byte-equal
                         to the dispatch's base; the P2a space it walks is the 40-cell space P2a filed. Each check has a plant.
  TestFiledScreenCells   host: the five screen cells FILED in the evidence folder: the image booted is the image made (sha256 in
                         each cell's header); the xHCI, NVMe and storage rows and the summary lines equal the emulator's own
                         `info pci` and its own read of each function's configuration space; the summary block is the last thing
                         before BODY-HALT, within 24 lines and 150 columns. Plants red each family.
  TestFiledMatrix        host: the 40-cell table FILED here: complete (P2a's own count check), the same declared space as P2a's,
                         compared cell by cell with P2a's TABLE.tsv, no regression. P2a's own plants and a wrong expected state
                         red the checks.
  TestGuestScreenCells   guest (opt-in: P3N_IMAGE names the image): fresh boots of the five screen cells; writes the cells folder.
  TestGuestMatrix        guest (opt-in): fresh boots of every RUN cell of C9-P2a's CELLS on the image; writes CELLS.tsv, TABLE.tsv.
The guest classes skip unless AWIGOS_GUEST_BLOCKED is unset, the guest answers, and P3N_IMAGE names a file whose sha256 equals the
filed one, so a sweep that runs this module never starts a boot. Boots go through the P2a helpers (which hold the guest lock and
their own pidfile, tests/body_boot_guard.py); this module names no emulator binary of its own.

Usage (host checks): python3 tools/test/run.py tests/test_c9_p3n_the_stick_matrix.py
Usage (guest, both locks, sweep first):
  flock /tmp/awigos-sweep.lock flock /tmp/awigos-body-boot.lock env -u AWIGOS_GUEST_BLOCKED P3N_IMAGE=<image> PYTHONPATH=src:tests \\
      python3 -m unittest tests.test_c9_p3n_the_stick_matrix.TestGuestScreenCells tests.test_c9_p3n_the_stick_matrix.TestGuestMatrix -v
"""
import atexit
import contextlib
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
if HERE not in sys.path:
    sys.path.append(HERE)
import body_boot_guard as bbg  # noqa: E402
import evidence_out  # noqa: E402  -- C9-MAINT-66: where a run's own files go (tests/evidence_out.py)
import test_c9_p2a_machine_shapes as p2a  # noqa: E402  -- imported, never edited (plan s3 A0 (iii), s5)
import test_c9_p3g0c_the_real_machines_own_answers as g0c  # noqa: E402
import test_c9_p3g0d_the_real_machines_disk_answers as g0d  # noqa: E402
import test_c9_p3g0e_the_real_machines_other_storage_answers as g0e  # noqa: E402

UNIT_NAME = "C9-P3n-THE-STICK-IS-MADE-FROM-THIS-TREE-BY-THE-ONE-COMMAND-AND-THE-MACHINE-SHAPE-MATRIX-RUNS-ON-THAT-VERY-IMAGE"
EVID_NAME = UNIT_NAME
EVID = os.path.join(ROOT, "planning", "evidence", EVID_NAME)     # this unit's FILED evidence folder: a read-only input (the image receipt, the filed tables)
# Where the guest classes WRITE the cells and tables of a run (C9-MAINT-66). Default: a fresh scratch folder named for this unit
# (tests/evidence_out.py out_dir; $AWIGOS_EVIDENCE_OUT/<unit> when that variable is set), so a run never rewrites the filed evidence it is
# judged by. A reviewer who wants the files in a folder of their own sets P3N_OUT_DIR, which still wins. The host classes READ a file of
# this module's through _in(): this run's copy under OUT if the run wrote one, else the filed copy (a host-only run writes nothing).
OUT = os.environ.get("P3N_OUT_DIR") or evidence_out.out_dir(UNIT_NAME)
CELLS_DIR = os.path.join(OUT, "cells")
SERIALS_DIR = os.path.join(OUT, "serials")
CELLS_TSV = os.path.join(OUT, "CELLS.tsv")
TABLE_TSV = os.path.join(OUT, "TABLE.tsv")
IMAGE_FILE = os.path.join(EVID, "IMAGE-SHA256.txt")     # the filed image receipt; always the evidence folder's
P2A_EVID = p2a.EVID                       # read only: C9-P2a's closed evidence folder
P2A_TABLE = os.path.join(P2A_EVID, "TABLE.tsv")
P2A_CELLS = os.path.join(P2A_EVID, "CELLS.tsv")


def _rmdir_if_empty(path):
    try:
        os.rmdir(path)
    except OSError:
        pass            # not empty (a guest run's files are there; the guest proof reads them) or already gone


if not os.environ.get("P3N_OUT_DIR") and not os.environ.get(evidence_out.ENV):
    atexit.register(_rmdir_if_empty, OUT)       # out_dir made OUT fresh at import: a host run that wrote nothing leaves no empty folder behind


def _in(name):
    """the path of a file the guest classes of this module write, for READING: this run's copy under OUT if there is one, else the filed copy"""
    return evidence_out.resolve(OUT, EVID, name)


PLAN_SHA256 = "2153ecf4e99483b867273f0d5257424dca00a61ab56f3e39766e0c4f2b770320"
BASE_COMMIT = "72b6188f0603d7f9f0834978a963678f950627bc"   # `git rev-parse HEAD` printed before the first edit
# The commit where this unit landed: the first commit holding this module, taken with
# `git log --diff-filter=A --format=%H -- tests/test_c9_p3n_the_stick_matrix.py`. "The unit touched none of the pinned paths" is a fact
# about the pair (BASE_COMMIT, LANDING_COMMIT), both fixed; it is never a claim about the working tree or HEAD (C9-MAINT-38).
LANDING_COMMIT = "2d29628f45021aeb4afe7d8d45d326a83b2d7ba2"
PINNED_KERNEL = "6.8.0-134-generic"
FLOOR_MIB = 1536                         # the host's MemAvailable floor before every boot (1.5 GiB)
SCREEN_CELLS = ("d0", "q35i", "nq35", "nbr", "n3")   # default+IDE, q35+translation unit+AHCI, q35+NVMe, bridge+NVMe, three NVMe
EXPECTED_P2A_COUNTS = {"PASS": 34, "REFUSED": 4, "NAMED-EMULATOR": 1, "NAMED-LAB": 1}

_WD = "<HOME>/p3n-scratch"         # this unit's OWN guest scratch folder (never P2a's, never P1k's)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def filed_image():
    """{"image","commit","size","sha256","segment-sha256"} from IMAGE-SHA256.txt, or None when not filed."""
    if not os.path.exists(IMAGE_FILE):
        return None
    out = {}
    for ln in _read(IMAGE_FILE).splitlines():
        if ln and " " in ln and not ln.startswith("#"):
            k, v = ln.split(" ", 1)
            out[k] = v.strip()
    return out


# ============================================================================================
# THE TABLE COMPARISON (A4): this unit's TABLE.tsv against C9-P2a's, cell by cell
# ============================================================================================
def _rows(path):
    return p2a.read_cells_tsv(path)


def state_counts(rows):
    out = {}
    for r in rows:
        root = p2a._state_root(r["state"])
        out[root] = out.get(root, 0) + 1
    return out


def compare_tables(base_rows, new_rows, cells=None):
    """Every cell whose result differs from the baseline's: [(cell, kind, base state, new state, detail)] with kind
    REGRESSION (the baseline PASSED and the new state is not PASS, unless the cell itself declares a refusal and the new
    state is that refusal), MISSING (the cell has no row), or FINDING (any other difference of state, of the quoted verdict
    line of a PASS, or of where a refused boot stopped). An empty list means the tables agree cell for cell."""
    cells = cells if cells is not None else p2a.CELL_BY_ID
    new = {r["id"]: r for r in new_rows}
    out = []
    for b in base_rows:
        cid = b["id"]
        n = new.get(cid)
        if n is None:
            out.append((cid, "MISSING", b["state"], "(no row)", "the new table has no row for this cell"))
            continue
        bs, ns = p2a._state_root(b["state"]), p2a._state_root(n["state"])
        if bs != ns:
            declared = cells.get(cid, {}).get("expect") == "REFUSED" and ns == "REFUSED"
            kind = "REGRESSION" if (bs == "PASS" and not declared) else "FINDING"
            out.append((cid, kind, b["state"], n["state"], "last serial line: %r" % n.get("last_serial_line", "")[:120]))
        elif bs == "PASS" and b["verdict_line"] != n["verdict_line"]:
            out.append((cid, "FINDING", b["state"], n["state"], "verdict line %r vs %r" % (b["verdict_line"], n["verdict_line"])))
        elif bs == "REFUSED" and b["last_serial_line"] != n["last_serial_line"]:
            out.append((cid, "FINDING", b["state"], n["state"], "stopped at %r vs %r" % (n["last_serial_line"][:100], b["last_serial_line"][:100])))
    return out


# ============================================================================================
# THE xHCI FAMILY AGAINST THE EMULATOR (the P3g0d and P3g0e checkers cover NVMe and storage; this covers the third family)
# ============================================================================================
XHCI_KINDS = g0d.XHCI_KINDS
XHCI_FIELDS = {"pci-xhci": ["source", "bdf", "progif", "command", "status", "int_line", "int_pin"],
               "pci-xhci-bar": ["source", "bdf", "bar0", "bar1"],
               "pci-xhci-caps": ["source", "bdf", "caps", "dmar"]}
MAX_USB_ROWS = 8
SHOWN_XHCI = 2


def xhci_rows(serial):
    out = {k: [] for k in XHCI_KINDS}
    for d, _t in g0c.scan_rows(serial):
        if d["device"] in out:
            out[d["device"]].append(d)
    return out


def xhci_in_info_pci(text):
    """{bdf: entry} for the functions the emulator lists as a USB controller."""
    return {b: f for b, f in g0d.info_pci_functions(text).items() if f["desc"] == "USB controller"}


def summary_xhci_lines(serial):
    return [ln for ln in g0c.summary_block(serial) if ln.startswith(g0c.SUMMARY_PREFIX + "xhci ")]


def summary_xhci_count(serial):
    ln = g0d.summary_pci_functions_line(serial)
    m = re.search(r" xhci=(\d+) ", ln or "")
    return int(m.group(1)) if m else None


def parse_summary_xhci(line):
    m = re.match(re.escape(g0c.SUMMARY_PREFIX) + r"xhci ([0-9a-f]{2}:[0-9a-f]{2}\.\d) id=([0-9a-f]{4}:[0-9a-f]{4}) cmd=(0x[0-9a-f]+) "
                 r"line=(0x[0-9a-f]+) pin=(\d+) bar0=(0x[0-9a-f]+) caps=(.*?)dmar=(\S*)$", line)
    if not m:
        return None
    return {"bdf": m.group(1), "id": m.group(2), "command": int(m.group(3), 16), "line": int(m.group(4), 16), "pin": int(m.group(5)),
            "bar0": int(m.group(6), 16), "caps": m.group(7).strip(), "dmar": m.group(8)}


def _caps_pairs(text):
    """[(id, offset)] from a caps field in either spelling (`11@90 10@a0 ` or `1@60 `); [] for `none`."""
    return [(int(a, 16), int(b, 16)) for a, b in re.findall(r"([0-9a-f]+)@([0-9a-f]+)", text)]


def xhci_problems(serial, infopci, cfgs):
    """Every xHCI finding of one boot against the emulator's own listing and its own read of the function's configuration space.
    `cfgs` is {bdf: dump text}. Returns a list of problems; empty means the rows and the summary lines equal both. A plant (a
    changed pin, a changed line, a changed capability) must make the list non-empty -- the check can fail."""
    bad = []
    listed = xhci_in_info_pci(infopci)
    rows = xhci_rows(serial)
    walked = [d["bdf"] for d, _ in g0c.scan_rows(serial) if d["device"] == "pci-xhci"]
    if sorted(walked) != sorted(listed)[:MAX_USB_ROWS]:
        bad.append("pci-xhci rows for %s != the emulator's USB controllers %s" % (sorted(walked), sorted(listed)))
    for kind in XHCI_KINDS:
        got = [d["bdf"] for d in rows[kind]]
        if got != walked:
            bad.append("%s rows for %s, expected %s" % (kind, got, walked))
    n = summary_xhci_count(serial)
    if n != len(listed):
        bad.append("summary xhci=%r, the emulator lists %d" % (n, len(listed)))
    shown = [parse_summary_xhci(ln) for ln in summary_xhci_lines(serial)]
    if len(shown) != min(len(listed), SHOWN_XHCI) or any(s is None for s in shown):
        bad.append("summary shows %d xhci lines, expected %d (a line that did not parse counts)" % (len(shown), min(len(listed), SHOWN_XHCI)))
    more = [ln for ln in g0c.summary_block(serial) if ln.startswith(g0c.SUMMARY_PREFIX + "xhci: ")]
    want_more = max(len(listed) - SHOWN_XHCI, 0)
    if want_more and more != [g0c.SUMMARY_PREFIX + "xhci: %d more not listed" % want_more]:
        bad.append("summary 'more not listed' line is %r, expected %d more" % (more, want_more))
    if not want_more and more:
        bad.append("summary says more xHCI controllers are not listed, none are")
    for bdf in walked:
        e = listed.get(bdf)
        r0 = next((d for d in rows["pci-xhci"] if d["bdf"] == bdf), None)
        r1 = next((d for d in rows["pci-xhci-bar"] if d["bdf"] == bdf), None)
        r2 = next((d for d in rows["pci-xhci-caps"] if d["bdf"] == bdf), None)
        if not (r0 and r1 and r2) or e is None:
            continue
        for kind, row in (("pci-xhci", r0), ("pci-xhci-bar", r1), ("pci-xhci-caps", r2)):
            keys = [k for k in row if k not in ("kind", "device", "present")]
            if keys != XHCI_FIELDS[kind] and not (kind == "pci-xhci-bar" and keys == XHCI_FIELDS[kind] + ["bar0_64"]):
                bad.append("%s field order for %s: %s" % (kind, bdf, keys))
        if r0["progif"] != "0x30":
            bad.append("%s progif %s != 0x30" % (bdf, r0["progif"]))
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
        if r2["dmar"] != g0e.expected_dmar(serial, bdf):
            bad.append("%s dmar %r != %r (the serial's own translation-unit rows)" % (bdf, r2["dmar"], g0e.expected_dmar(serial, bdf)))
        if bdf in cfgs:
            cfg = g0d.parse_cfg(cfgs[bdf])
            if r0["int_line"] != "0x%02x" % cfg[0x3C]:
                bad.append("%s int_line %s != configuration byte 0x3C %#x" % (bdf, r0["int_line"], cfg[0x3C]))
            if r0["int_pin"] != "0x%02x" % cfg[0x3D]:
                bad.append("%s int_pin %s != configuration byte 0x3D %#x" % (bdf, r0["int_pin"], cfg[0x3D]))
            if r0["command"] != "0x%04x" % (cfg[4] | cfg[5] << 8):
                bad.append("%s command %s != configuration word 0x04" % (bdf, r0["command"]))
            if r0["status"] != "0x%04x" % (cfg[6] | cfg[7] << 8):
                bad.append("%s status %s != configuration word 0x06" % (bdf, r0["status"]))
            caps = g0d.cfg_caps(cfg)
            if r2["caps"] != g0d.caps_text(caps):
                bad.append("%s caps %r != the emulator's capability chain %r" % (bdf, r2["caps"], g0d.caps_text(caps)))
            bar0 = cfg[0x10] | cfg[0x11] << 8 | cfg[0x12] << 16 | cfg[0x13] << 24
            if int(r1["bar0"], 16) != bar0:
                bad.append("%s bar0 %s != configuration dword 0x10 %#x" % (bdf, r1["bar0"], bar0))
            s = next((x for x in shown if x and x["bdf"] == bdf), None)
            if s is not None:
                if s["line"] != cfg[0x3C] or s["pin"] != cfg[0x3D] or s["command"] != (cfg[4] | cfg[5] << 8):
                    bad.append("%s summary line/pin/command %r differs from the configuration bytes" % (bdf, s))
                if _caps_pairs(s["caps"]) != caps[:8]:
                    bad.append("%s summary caps %r != the emulator's chain %r" % (bdf, s["caps"], caps[:8]))
                if s["id"] != e["id"]:
                    bad.append("%s summary id %s != info pci %s" % (bdf, s["id"], e["id"]))
                want_bar = int(r1["bar0_64"], 16) if "bar0_64" in r1 else (int(r1["bar0"], 16) & ~0xF)
                if s["bar0"] != want_bar:
                    bad.append("%s summary bar0 %#x != the row's %#x" % (bdf, s["bar0"], want_bar))
    return bad


def all_problems(serial, infopci, cfgs):
    """the three families, by the C9-P3g0d and C9-P3g0e checkers (NVMe, other storage) and this module's (xHCI)."""
    return g0e.check_cell(serial, infopci, cfgs) + xhci_problems(serial, infopci, cfgs)


def body_halt_last(serial):
    """the last non-blank serial line is BODY-HALT."""
    lines = [ln for ln in serial.splitlines() if ln.strip()]
    return bool(lines) and lines[-1].strip() == "BODY-HALT"


def header_image_sha(serial):
    """the sha256 of the image booted, as the cell's header line records it (read in the guest right before the boot)."""
    m = re.match(r"# boot .*? image-sha256=([0-9a-f]{64}) ", serial.split("\n", 1)[0])
    return m.group(1) if m else None


def mutate_row(serial, device, bdf, field, new):
    """a copy of `serial` in which the named field of the named function's `device` row holds `new` (a plant)."""
    out, hit = [], 0
    for ln in serial.split("\n"):
        if ('"device":"%s"' % device) in ln and ('"bdf":"%s"' % bdf) in ln:
            ln, k = re.subn(r'("%s":")[^"]*(")' % re.escape(field), r"\g<1>%s\g<2>" % new, ln)
            hit += k
        out.append(ln)
    if not hit:
        raise ValueError("no %s row for %s with a %s field" % (device, bdf, field))
    return "\n".join(out)


def mutate_summary(serial, prefix, old, new):
    """a copy of `serial` in which the first summary line that starts with PREFIX has OLD replaced by NEW (a plant)."""
    out, hit = [], 0
    for ln in serial.split("\n"):
        if not hit and ln.startswith(g0c.SUMMARY_PREFIX + prefix) and old in ln:
            ln, hit = ln.replace(old, new, 1), 1
        out.append(ln)
    if not hit:
        raise ValueError("no summary line %r holding %r" % (prefix, old))
    return "\n".join(out)


# ============================================================================================
# HOST: THE SOURCE
# ============================================================================================
BLOCK_DEVICE_RE = re.compile(r"/dev/(?:sd|nvme|vd|hd|mmcblk|loop|sr)\w*")
WRITER_RUN_RE = re.compile(r"""(?:bash|sh|\./|["'])\s*\S*tools/probe/write-stick\.sh""")


def block_device_or_writer_uses(text):
    """lines of CODE (comment lines and the module docstring aside) that name a block device or run the stick writer."""
    body = text.split('"""', 2)[-1] if text.lstrip().startswith(("#", '"""')) else text
    return [ln for ln in body.splitlines() if not ln.lstrip().startswith("#")
            and (BLOCK_DEVICE_RE.search(ln) or WRITER_RUN_RE.search(ln))]


def _git_diff_quiet(base, *paths, to=None):
    # to=None compares base to the working tree; to=<commit> compares two fixed commits
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", base] + ([to] if to else []) + ["--"] + list(paths),
                       capture_output=True, timeout=120)
    return r.returncode == 0


def _git_ok(rev):
    r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", rev + "^{commit}"], capture_output=True, timeout=60)
    return r.returncode == 0


class TestSourceShape(unittest.TestCase):
    def test_the_plan_file_is_the_plan_this_module_answers(self):
        plan = os.path.join(ROOT, "planning", "exec", EVID_NAME + ".md")
        self.assertTrue(os.path.exists(plan))
        self.assertEqual(_sha256_file(plan), PLAN_SHA256)

    def test_this_module_opens_no_block_device_and_runs_no_writer(self):
        self.assertEqual(block_device_or_writer_uses(_read(__file__)), [])

    def test_control_the_scan_reds_a_planted_device_open_and_a_planted_writer_run(self):
        # PLANT: each form the plan's stop (e) forbids, written whole, must be found; near-misses are spared
        dev, writer = "/dev" + "/", "tools/probe/write-" + "stick.sh"      # assembled here so this module's own scan does not find its plants
        for planted in ('open("' + dev + 'sdb", "wb")', 'subprocess.run(["dd", "of=' + dev + 'nvme0n1"])',
                        'subprocess.run(["bash", "' + writer + '", img, d])', "os.system('./" + writer + " x y')"):
            self.assertEqual(len(block_device_or_writer_uses('"""d"""\n' + planted + "\n")), 1, planted)
        for spared in ("# " + writer + " is never run", "x = '" + dev + "null'", "x = '/devices'"):
            self.assertEqual(block_device_or_writer_uses('"""d"""\n' + spared + "\n"), [], spared)

    def test_the_files_the_plan_forbids_are_the_dispatch_base(self):
        if not (_git_ok(BASE_COMMIT) and _git_ok(LANDING_COMMIT)):
            self.skipTest("SKIP NO-GIT: base commit %s or landing commit %s not present" % (BASE_COMMIT, LANDING_COMMIT))
        for rel in ("src", "tools", "planning/contracts", "tests/test_c9_p2a_machine_shapes.py", "tests/body_boot_guard.py",
                    "tests/test_c9_p3g0c_the_real_machines_own_answers.py", "tests/test_c9_p3g0d_the_real_machines_disk_answers.py",
                    "tests/test_c9_p3g0e_the_real_machines_other_storage_answers.py", "tests/test_c7_maint_body_boot_guard.py",
                    "planning/evidence/C9-P2a-THE-MACHINE-SHAPE-MATRIX"):
            self.assertTrue(_git_diff_quiet(BASE_COMMIT, rel, to=LANDING_COMMIT),
                            rel + " moved between the dispatch base " + BASE_COMMIT + " and the landing commit " + LANDING_COMMIT)

    def test_control_the_base_check_reds_a_path_that_did_move(self):
        if not (_git_ok(BASE_COMMIT) and _git_ok("c6749272a927318a748bfcc190012fb5eb45901e")):
            self.skipTest("SKIP NO-GIT")
        # PLANT: src/awigos/body/diskcheck.c was edited between the P3g0e base and the dispatch base, so the same check reds it there
        self.assertFalse(_git_diff_quiet("c6749272a927318a748bfcc190012fb5eb45901e", "src/awigos/body/diskcheck.c"))

    def test_the_space_walked_is_p2as_declared_40_cells_and_expected_result_is_p2as(self):
        self.assertEqual(len(p2a.CELLS), 40)
        self.assertEqual(state_counts(_rows(P2A_TABLE)), EXPECTED_P2A_COUNTS)
        self.assertEqual(len(p2a.FRESH_BOOT_CELLS), 26)
        self.assertEqual(sorted(r["id"] for r in _rows(P2A_CELLS)), sorted(p2a.CELL_BY_ID))

    def test_the_module_boots_only_through_the_p2a_helpers_and_names_no_emulator_binary(self):
        src = _read(__file__)
        self.assertNotIn("qemu" + "-system", src)
        self.assertIn("import body_boot_guard", src)


# ============================================================================================
# HOST: THE FILED SCREEN CELLS (A3) AND THE CONTROLS THAT CAN FAIL
# ============================================================================================
def _cell(name):
    p = _in(os.path.join("cells", name))
    return _read(p) if os.path.exists(p) else None


def _cells_dir(stem):
    """the cells folder to READ for one cell: this run's if the run wrote that cell's serial there, else the filed one"""
    return CELLS_DIR if os.path.exists(os.path.join(CELLS_DIR, "serial-%s.txt" % stem)) else os.path.join(EVID, "cells")


def _cfgs(stem):
    return g0e._cfgs(stem, _cells_dir(stem))


def _cellset(tc, shape):
    stem = "pen-" + shape
    s, i = _cell("serial-%s.txt" % stem), _cell("infopci-%s.txt" % stem)
    if s is None or i is None:
        tc.skipTest("SKIP NO-CELLS: %s not filed in %s" % (stem, os.path.join(EVID, "cells")))
    return s, i, _cfgs(stem)


class TestFiledScreenCells(unittest.TestCase):
    def test_the_five_cells_are_filed_and_each_booted_the_image_that_was_made(self):
        img = filed_image()
        if img is None:
            self.skipTest("SKIP NO-IMAGE-FILE: IMAGE-SHA256.txt not filed")
        for shape in SCREEN_CELLS:
            s, _i, _c = _cellset(self, shape)
            self.assertEqual(header_image_sha(s), img["sha256"], shape)

    def test_every_cell_equals_the_emulators_own_listing_for_all_three_families(self):
        for shape in SCREEN_CELLS:
            s, i, cfg = _cellset(self, shape)
            self.assertGreaterEqual(len(cfg), 2, shape + ": the emulator's own configuration read is filed (xHCI and storage)")
            self.assertEqual(all_problems(s, i, cfg), [], shape)
            self.assertTrue(body_halt_last(s), shape + ": BODY-HALT is the last line")
            g0e.common_checks(self, s)               # no row past the buffer, rows <= 256, summary last, <= 24 lines, <= 150 columns
            self.assertEqual(g0c.summary_block(s)[-1], g0c.SUMMARY_PREFIX + "end lines=%d dropped=0" % len(g0c.summary_block(s)))
            self.assertIn("mode=print", g0c.summary_block(s)[0])

    def test_the_shapes_are_the_shapes_the_plan_names(self):
        s, i, _ = _cellset(self, "d0")
        self.assertEqual([f["desc"] for f in g0e.stor_in_info_pci(i).values()], ["IDE controller"])
        self.assertEqual((g0d.summary_nvme_count(s), g0e.summary_stor_count(s), summary_xhci_count(s)), (0, 1, 1))
        self.assertEqual(g0e.stor_rows(s)["pci-stor"][0]["class"], "0x010180")
        s, i, _ = _cellset(self, "q35i")
        self.assertEqual([f["desc"] for f in g0e.stor_in_info_pci(i).values()], ["SATA controller"])
        self.assertEqual(g0e.stor_rows(s)["pci-stor"][0]["class"], "0x010601")
        self.assertEqual(g0e.stor_rows(s)["pci-stor-caps"][0]["dmar"], "drhd0 ", "the translation unit's scope names the AHCI function")
        self.assertIn("dmar=PRESENT", " ".join(g0c.summary_block(s)))
        s, i, _ = _cellset(self, "nq35")
        self.assertEqual((g0d.summary_nvme_count(s), g0e.summary_stor_count(s)), (1, 1))
        s, i, _ = _cellset(self, "nbr")
        self.assertEqual([b for b in g0d.nvme_in_info_pci(i)], ["01:02.0"], "the NVMe is behind the bridge")
        self.assertEqual(summary_xhci_count(s), 2)
        s, i, _ = _cellset(self, "n3")
        self.assertEqual((len(g0d.nvme_in_info_pci(i)), g0d.summary_nvme_count(s)), (3, 3))

    def test_control_a_changed_interrupt_pin_in_each_family_reds_its_cell(self):
        # PLANT: one printed value in one row changed. The emulator's listing and its configuration read stay as filed.
        s, i, cfg = _cellset(self, "nq35")
        self.assertEqual(all_problems(s, i, cfg), [])
        x = next(iter(xhci_in_info_pci(i)))
        n = next(iter(g0d.nvme_in_info_pci(i)))
        st = next(iter(g0e.stor_in_info_pci(i)))
        for device, bdf, field, new in (("pci-xhci", x, "int_pin", "0x03"), ("pci-xhci", x, "int_line", "0x05"),
                                        ("pci-nvme", n, "int_pin", "0x00"), ("pci-stor", st, "int_pin", "0x02"),
                                        ("pci-xhci-caps", x, "caps", "none"), ("pci-stor-caps", st, "caps", "none")):
            bad = all_problems(mutate_row(s, device, bdf, field, new), i, cfg)
            self.assertTrue(bad, "%s %s=%s was not found" % (device, field, new))
        # the summary lines too
        for prefix, old, new in (("xhci ", "pin=1", "pin=3"), ("nvme ", "pin=1", "pin=2"), ("stor ", "pin=1", "pin=4")):
            bad = all_problems(mutate_summary(s, prefix, old, new), i, cfg)
            self.assertTrue(bad, "summary %s %s -> %s was not found" % (prefix, old, new))

    def test_control_a_serial_that_drops_a_family_or_overruns_the_screen_reds(self):
        s, i, cfg = _cellset(self, "nq35")
        # PLANT 1: the xHCI rows dropped (the body printed none) -- the emulator still lists one
        dropped = "\n".join(ln for ln in s.split("\n") if '"device":"pci-xhci' not in ln)
        self.assertTrue(xhci_problems(dropped, i, cfg))
        # PLANT 2: the storage branch dropped
        dropped = "\n".join(ln for ln in s.split("\n") if '"device":"pci-stor' not in ln)
        self.assertTrue(g0e.check_stor_cell(dropped, i, cfg))
        # PLANT 3: a summary line past 150 columns, and a block past 24 lines, and a line after the block
        wide = mutate_summary(s, "xhci ", "caps=", "caps=" + "x" * 150)
        self.assertFalse(g0c.summary_is_last(wide)[0])
        extra = s.replace("P3G0C-SUMMARY: end", "".join("P3G0C-SUMMARY: pad\n" for _ in range(12)) + "P3G0C-SUMMARY: end", 1)
        self.assertFalse(g0c.summary_is_last(extra)[0])
        late = s.replace("\nBODY-HALT", "\nafter-the-block\nBODY-HALT")
        self.assertFalse(g0c.summary_is_last(late)[0])
        self.assertFalse(body_halt_last(s + "\nafter\n"))

    def test_control_a_cell_booted_from_another_image_is_not_the_image_that_was_made(self):
        s, _i, _c = _cellset(self, "d0")
        img = filed_image()
        if img is None:
            self.skipTest("SKIP NO-IMAGE-FILE")
        other = s.replace("image-sha256=" + img["sha256"], "image-sha256=" + "0" * 64, 1)
        self.assertNotEqual(header_image_sha(other), img["sha256"])
        self.assertIsNone(header_image_sha("# boot with no sha recorded\n"))


# ============================================================================================
# HOST: THE FILED MATRIX (A4) AND THE CONTROLS THAT CAN FAIL
# ============================================================================================
def _need_table(tc):
    if not (os.path.exists(_in("CELLS.tsv")) and os.path.exists(_in("TABLE.tsv"))):
        tc.skipTest("SKIP NO-TABLE: CELLS.tsv/TABLE.tsv not filed in %s" % EVID)


def _write_table(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["id", "state", "verdict_line", "last_serial_line", "note", "serial_log"])
        for r in rows:
            w.writerow([r["id"], r["state"], r["verdict_line"], r["last_serial_line"], r["note"], r["serial_log"]])


class TestFiledMatrix(unittest.TestCase):
    def test_the_declared_space_is_byte_equal_to_p2as(self):
        _need_table(self)
        self.assertEqual(_read(_in("CELLS.tsv")), _read(P2A_CELLS))

    def test_every_cell_ends_in_a_state_and_the_count_check_holds(self):
        _need_table(self)
        ok, errors, discharged, lab, total = p2a._count_check(cells_path=_in("CELLS.tsv"), table_path=_in("TABLE.tsv"))
        self.assertTrue(ok, "\n".join(errors))
        self.assertEqual((total, discharged + lab), (40, 40))

    def test_no_cell_that_passed_in_p2a_regressed_and_every_difference_is_listed(self):
        _need_table(self)
        diffs = compare_tables(_rows(P2A_TABLE), _rows(_in("TABLE.tsv")))
        self.assertEqual([d for d in diffs if d[1] in ("REGRESSION", "MISSING")], [], "a cell that passed in P2a does not pass here")
        filed = _in("A4-DIFF-VS-P2A.txt")
        self.assertTrue(os.path.exists(filed), "the cell-by-cell comparison is filed beside the table")
        self.assertEqual(_read(filed).count("\nFINDING\t"), len([d for d in diffs if d[1] == "FINDING"]),
                         "every differing cell is named in the filed comparison")

    def test_the_counts_are_p2as_or_every_difference_is_a_named_finding(self):
        _need_table(self)
        now = state_counts(_rows(_in("TABLE.tsv")))
        diffs = compare_tables(_rows(P2A_TABLE), _rows(_in("TABLE.tsv")))
        if now != EXPECTED_P2A_COUNTS:
            self.assertTrue(diffs, "the counts differ from P2a's with no differing cell named: %r" % now)
        else:
            self.assertEqual([d for d in diffs if d[1] != "FINDING"], [])

    def test_control_p2as_plants_red_this_tables_count_check(self):
        _need_table(self)
        rows = _rows(_in("TABLE.tsv"))
        with tempfile.TemporaryDirectory() as d:
            for name, mutated in (("blank", [dict(r, state="") if k == 0 else r for k, r in enumerate(rows)]),
                                  ("extra", rows + [dict(rows[0], id="PLANT-EXTRA-CELL")]),
                                  ("removed", rows[1:])):
                path = os.path.join(d, name + ".tsv")
                _write_table(mutated, path)
                ok, errors, *_ = p2a._count_check(cells_path=_in("CELLS.tsv"), table_path=path)
                self.assertFalse(ok, name)
                self.assertTrue(errors, name)

    def test_control_a_cell_given_a_wrong_expected_state_reds(self):
        _need_table(self)
        base = _rows(P2A_TABLE)
        self.assertEqual([d for d in compare_tables(base, _rows(_in("TABLE.tsv"))) if d[0] == "R1-CHIP-Q35"], [])
        wrong = [dict(r, state="REFUSED") if r["id"] == "R1-CHIP-Q35" else r for r in base]
        bad = [d for d in compare_tables(wrong, _rows(_in("TABLE.tsv"))) if d[0] == "R1-CHIP-Q35"]
        self.assertEqual(len(bad), 1)

    def test_control_a_planted_regression_is_a_regression_and_a_declared_refusal_is_not(self):
        base = _rows(P2A_TABLE)
        # PLANT 1: a cell that PASSED in P2a ends REFUSED here
        planted = [dict(r, state="REFUSED", last_serial_line="BODY-REFUSED-HALT") if r["id"] == "R1-DISK-NVME" else r for r in base]
        got = [d for d in compare_tables(base, planted) if d[0] == "R1-DISK-NVME"]
        self.assertEqual([d[1] for d in got], ["REGRESSION"])
        # PLANT 2: a cell that PASSED in P2a has no row at all
        self.assertEqual([d[1] for d in compare_tables(base, [r for r in base if r["id"] != "D0"])], ["MISSING"])
        # PLANT 3: the cell that is declared to be refused (Secure Boot) ends PASS here: a finding, not a regression
        passed = [dict(r, state="PASS") if r["id"] == "R1-FW-OVMF-SB" else r for r in base]
        self.assertEqual([d[1] for d in compare_tables(base, passed)], ["FINDING"])
        # PLANT 4: a refused boot that stops somewhere else is a finding
        moved = [dict(r, last_serial_line="somewhere else") if r["id"] == "R2-2020-SBON" else r for r in base]
        self.assertEqual([d[1] for d in compare_tables(base, moved)], ["FINDING"])
        # the table against itself is empty
        self.assertEqual(compare_tables(base, base), [])


# ============================================================================================
# GUEST: THE BOOTS (opt-in; every boot is a P2a helper's boot: the guest lock, its own pidfile)
# ============================================================================================
@contextlib.contextmanager
def p2a_bound(serial_dir=None):
    """C9-P2a's boot helpers read three module globals (its scratch folder, its evidence folder, its keep-serial switch). Rebind
    them to THIS unit's for the span, restore after: P2a is read, never edited (A0 (iii))."""
    saved = (p2a._WD, p2a.EVID, p2a._KEEP_SERIAL)
    p2a._WD, p2a.EVID, p2a._KEEP_SERIAL = _WD, serial_dir or SERIALS_DIR, serial_dir is not None
    try:
        yield
    finally:
        p2a._WD, p2a.EVID, p2a._KEEP_SERIAL = saved


def host_mem_mib():
    with open("/proc/meminfo") as f:
        for ln in f:
            if ln.startswith("MemAvailable"):
                return int(ln.split()[1]) // 1024
    return 0


def wait_floor(label, budget_s=3600):
    """WAIT until the host's MemAvailable is at or above the floor; return the reading. Never lowers the floor."""
    t0 = time.time()
    while host_mem_mib() < FLOOR_MIB:
        if time.time() - t0 > budget_s:
            raise AssertionError("STOP: host MemAvailable stayed below %d MiB for %ds before %s" % (FLOOR_MIB, budget_s, label))
        time.sleep(10)
    return host_mem_mib()


def locks_held():
    """True when this process runs under both host locks (a non-blocking take of each fails: we hold them)."""
    import fcntl
    held = []
    for path in ("/tmp/awigos-sweep.lock", "/tmp/awigos-body-boot.lock"):
        try:
            fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o664)
        except OSError:
            return False
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fd, fcntl.LOCK_UN)
            held.append(False)
        except BlockingIOError:
            held.append(True)
        finally:
            os.close(fd)
    return all(held)


def guest_uname():
    for _ in range(2):
        try:
            r = p2a._ssh("uname -r", timeout=120)
            if r.returncode == 0:
                return r.stdout.decode().strip()
        except subprocess.TimeoutExpired:
            pass
    return "UNREACHABLE"


BOOT_LOG = []


def logged_boot(label, ceiling_s, fn):
    """One boot, with the law around it: the host floor waited for and read, the guest kernel read before and after (it must be
    the pinned one), the seconds taken; one line appended to BOOT_LOG and printed. Returns fn()'s result."""
    mem = wait_floor(label)
    u0 = guest_uname()
    mem2 = host_mem_mib()
    if u0 != PINNED_KERNEL:
        raise AssertionError("STOP: guest kernel %s before %s, pinned %s" % (u0, label, PINNED_KERNEL))
    t0 = time.time()
    out = fn()
    el = time.time() - t0
    u1 = guest_uname()
    row = (label, mem, mem2, u0, u1, "%.1f" % el, ceiling_s)
    BOOT_LOG.append(row)
    print("BOOT %s | host MemAvailable MiB before=%d inside-lock-reread=%d (floor %d) | uname before=%s after=%s | %.1fs | ceiling %s s"
          % (row[0], row[1], row[2], FLOOR_MIB, row[3], row[4], el, ceiling_s), flush=True)
    if u1 != PINNED_KERNEL:
        raise AssertionError("STOP: guest kernel %s after %s, pinned %s" % (u1, label, PINNED_KERNEL))
    return out


def write_boot_log(path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["boot", "host_mem_mib_before", "host_mem_mib_in_lock", "uname_before", "uname_after", "seconds", "ceiling_s"])
        w.writerows(BOOT_LOG)


def _scp_to_guest(host_path, guest_path):
    cmd = ["scp", "-P", "2222", "-i", p2a.p1k._KEY, "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
           "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=60", "-o", "BatchMode=yes", host_path, "<GUEST>:" + guest_path]
    for attempt in range(2):
        r = subprocess.run(cmd, capture_output=True, timeout=900)
        if r.returncode == 0:
            return
    raise AssertionError("scp of the image failed: " + r.stderr.decode(errors="replace"))


class _GuestBase(unittest.TestCase):
    """Binds P2a's helpers to this unit's scratch, carries the image into the guest and checks its sha256 on both sides."""
    image_host = None
    image_guest = None
    image_sha = None

    @classmethod
    def setUpClass(cls):
        if os.environ.get("AWIGOS_GUEST_BLOCKED") or not p2a._guest_reachable():
            raise unittest.SkipTest("SKIP BODY-BOOT: needs the pinned guest (6.8.0-134) + nested emulator over SSH -p 2222")
        host = os.environ.get("P3N_IMAGE", "")
        filed = filed_image()
        if not host or not os.path.isfile(host) or filed is None:
            raise unittest.SkipTest("SKIP P3N: P3N_IMAGE must name the image and IMAGE-SHA256.txt must be filed")
        cls.image_sha = _sha256_file(host)
        if cls.image_sha != filed["sha256"]:
            raise unittest.SkipTest("SKIP P3N: %s is not the filed image (sha256 %s)" % (host, cls.image_sha))
        if not locks_held():
            raise unittest.SkipTest("SKIP P3N: not run under both host locks (flock /tmp/awigos-sweep.lock flock /tmp/awigos-body-boot.lock ...)")
        cls.image_host = host
        cls._cm = p2a_bound(SERIALS_DIR)
        cls._cm.__enter__()
        try:
            cls.image_guest = "%s/stick.img" % _WD
            p2a._ssh("rm -rf %s && mkdir -p %s" % (_WD, _WD), timeout=60, check=True)
            _scp_to_guest(host, cls.image_guest)
            gsha = p2a._sha256(cls.image_guest)
            if gsha != cls.image_sha:
                raise AssertionError("carried image sha256 %s != host %s" % (gsha, cls.image_sha))
            print("IMAGE carried: host sha256 %s == guest sha256 %s  %s" % (cls.image_sha, gsha, host), flush=True)
        except BaseException:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        cm = getattr(cls, "_cm", None)
        if cm is None:
            return
        try:
            p2a._ssh("%s; rm -rf -- %s; true" % (bbg.kill_own_under(_WD), _WD), timeout=180)
        except Exception as e:   # the scratch is removed or named in the close
            print("cleanup:", e)
        cm.__exit__(None, None, None)
        cls._cm = None

    def guest_image_sha_now(self):
        return p2a._sha256(self.image_guest)


# the monitor client the C9-P3g0d driver put on the guest (imported, one source)
MON_PY = g0d.MON_PY


def _dump_cmds(bdf):
    b, d, f = [int(x, 16) for x in re.match(r"([0-9a-f]+):([0-9a-f]+)\.(\d)", bdf).groups()]
    cmds = []
    for off in range(0, 256, 4):
        cmds += ["o /w 0xcf8 0x%08x" % (0x80000000 | (b << 16) | (d << 11) | (f << 8) | off), "i /w 0xcfc"]
    return cmds


def _nvme_args(wd, n):
    return " ".join("-drive if=none,id=nv%d,format=raw,file=%s/nv%d.img -device nvme,serial=p3n%d,drive=nv%d" % (i, wd, i, i, i)
                    for i in range(n))


def screen_tail(shape, image, second):
    """The qemu tail of one screen cell. MARK: the shapes are the C9-P3g0e driver's (planning/evidence/C9-P3g0e-.../cells.py, main_pen,
    sha256 b8e76a651cf72101...), COPIED with these changes: the stick is the host-carried image; the NVMe serial reads p3n."""
    base = ("-cpu qemu64 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on -device qemu-xhci "
            "-device usb-storage,drive=stick,bootindex=0 -drive file=%s,format=raw,if=ide,index=2 "
            "-bios /usr/share/ovmf/OVMF.fd" % (image, second))
    mach, extra = "", ""
    if shape in ("q35i", "nq35"):
        mach = "-machine q35"
    if shape == "q35i":
        extra = "-device intel-iommu"
    if shape == "nbr":
        extra = ("-device pci-bridge,id=br1,chassis_nr=1 -drive if=none,id=nv0,format=raw,file=%s/nv0.img "
                 "-device nvme,serial=p3n0,drive=nv0,bus=br1,addr=2 -device qemu-xhci,id=xhci2,bus=br1,addr=1" % _WD)
    k = {"n1": 1, "n3": 3, "nq35": 1}.get(shape, 0)
    if k:
        extra = _nvme_args(_WD, k)
    return "%s -m 256 %s %s" % (mach, base, extra)


def functions_to_dump(infopci):
    """every function whose configuration the emulator is asked to read back: the USB, NVMe and other mass-storage controllers"""
    return sorted(set(xhci_in_info_pci(infopci)) | set(g0d.nvme_in_info_pci(infopci)) | set(g0e.stor_in_info_pci(infopci)))


class TestGuestScreenCells(_GuestBase):
    """A3. The five screen cells, ONE boot at a time, each ending in the files of the cells folder."""

    def test_boot_the_five_screen_cells_on_the_image_and_check_each(self):
        os.makedirs(CELLS_DIR, exist_ok=True)
        os.makedirs(OUT, exist_ok=True)
        wd = _WD
        p2a._ssh("cat > %s/mon.py" % wd, data=MON_PY.encode(), timeout=30, check=True)
        p2a._ssh("for i in 0 1 2 3 4; do [ -s %s/nv$i.img ] || truncate -s 8M %s/nv$i.img; done" % (wd, wd), timeout=30, check=True)
        second = p2a._second_disk()
        ceiling = 100            # PROVISIONAL, for the first boot: the C9-P3g0e default cell booted in 34.1 s (x3, rounded); derived below
        results = {}
        for n, shape in enumerate(SCREEN_CELLS):
            tail = screen_tail(shape, self.image_guest, second)
            tag = "pn-" + shape
            mon = "%s/mon-%s.sock" % (wd, tag)
            box = {}

            def one():
                box["img"] = self.guest_image_sha_now()      # the image about to be booted, hashed in the guest, right before
                t_launch = time.time()
                pidfile, ser = p2a._run_boot_background(tail, tag, mon, wait_s=ceiling)
                try:
                    box["hit"] = p2a._wait_for_marker(ser, "BODY-HALT", budget_s=ceiling, step_s=2)
                    box["boot_s"] = time.time() - t_launch      # launch to BODY-HALT; the monitor reads that follow are not the boot
                    info, cfgs = "", {}
                    if box["hit"]:
                        time.sleep(1)
                        info = p2a._ssh("python3 %s/mon.py %s 1.5 'info pci'" % (wd, mon), timeout=60).stdout.decode(errors="replace")
                        for bdf in functions_to_dump(info):
                            cfgs[bdf] = p2a._ssh("python3 %s/mon.py %s 2.0 %s" % (wd, mon, " ".join("'%s'" % c for c in _dump_cmds(bdf))),
                                                 timeout=300).stdout.decode(errors="replace")
                    box["text"] = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=60).stdout.decode(errors="replace").replace("\r", "")
                    box["info"], box["cfgs"] = info, cfgs
                finally:
                    p2a._kill_pidfile(pidfile)

            logged_boot("screen-" + shape, "%d%s" % (ceiling, " provisional (watched first boot)" if n == 0 else ""), one)
            el = box.get("boot_s", float(ceiling))
            self.assertEqual(box["img"], self.image_sha, "the image booted is the image that was made")
            stem = "pen-" + shape
            head = ("# boot %s image-sha256=%s ceiling=%ds marker=%s elapsed=%.1f image=%s qemu-tail: %s\n"
                    % (shape, box["img"], ceiling, "BODY-HALT" if box["hit"] else "NOT-REACHED", el, os.path.basename(self.image_host), tail))
            with open(os.path.join(CELLS_DIR, "serial-%s.txt" % stem), "w") as f:
                f.write(head + box["text"])
            with open(os.path.join(CELLS_DIR, "infopci-%s.txt" % stem), "w") as f:
                f.write(box["info"])
            for bdf, t in box["cfgs"].items():
                with open(os.path.join(CELLS_DIR, "cfg-%s-%s.txt" % (stem, bdf.replace(":", "_"))), "w") as f:
                    f.write(t)
            self.assertTrue(box["hit"], "STOP: %s did not reach BODY-HALT inside its ceiling of %ds" % (shape, ceiling))
            if n == 0:
                ceiling = max(60, int(3 * el + 0.999))   # THE REPEAT RULE: three times the watched first boot, never under 60 s
                print("CEILING derived from the first boot (%.1fs): %ds for the rest" % (el, ceiling), flush=True)
            results[shape] = (head + box["text"], box["info"], box["cfgs"])
        write_boot_log(os.path.join(OUT, "A3-boot-log.tsv"))
        for shape, (text, info, cfgs) in results.items():
            self.assertEqual(all_problems(text, info, cfgs), [], shape)
            self.assertTrue(g0c.summary_is_last(text)[0], shape)
            self.assertTrue(body_halt_last(text), shape)


# ============================================================================================
# GUEST: A4, THE MATRIX ON THIS IMAGE
# MARK: the loop below is C9-P2a's TestA1EveryCellEnds.test_a1_run_the_whole_matrix (tests/test_c9_p2a_machine_shapes.py lines 755-861,
# sha256 of the file be6d8f5c61a77e8aab9e12009e3f0d462c2874d759a24bf8659c016e39f0c24d) COPIED, with these changes only: the stick is the
# host-carried image (P2a's _probe_img() build is not called); every boot is wrapped in logged_boot (floor, uname, seconds); the table and
# the serials are written to THIS unit's folder; a D0 that does not PASS writes what exists and stops; the ceilings follow the repeat rule.
# ============================================================================================
class TestGuestMatrix(_GuestBase):
    def test_boot_every_run_cell_of_p2a_on_the_image(self):
        os.makedirs(SERIALS_DIR, exist_ok=True)
        p2a.write_cells_tsv(CELLS_TSV)
        probe = self.image_guest
        second = p2a._second_disk()
        results = {}
        state = {"d0_seconds": None}

        def record(cid, st, verdict=None, last=None, note=None):
            results[cid] = dict(state=st, verdict=verdict or "", last=last or "", note=note or "")

        def ceiling_for(cell):
            """THE REPEAT RULE. D0 is the WATCHED first boot under P2a's own ceiling of 180 s (provisional); every other cell
            that is expected to boot gets three times D0's seconds, kept between 150 s (FF4-SLOW-DISK is slow by design) and 180 s;
            a cell declared REFUSED runs to P2a's full 180 s (its firmware stops and waits, so it ends by the ceiling)."""
            if cell["id"] == "D0" or cell["expect"] == "REFUSED" or state["d0_seconds"] is None:
                return 180
            return max(150, min(180, int(3 * state["d0_seconds"] + 0.999)))

        def write_outputs():
            with open(TABLE_TSV, "w", newline="") as f:
                w = csv.writer(f, delimiter="\t")
                w.writerow(["id", "state", "verdict_line", "last_serial_line", "note", "serial_log"])
                for c in p2a.CELLS:
                    res = results.get(c["id"])
                    if res is None:
                        continue
                    serlog = "" if c["piggyback"] or c["kind"] != "RUN" else "serials/serial-%s.txt" % c["id"].lower()
                    w.writerow([c["id"], res["state"], res["verdict"], res["last"][:300], res["note"][:500], serlog])
            write_boot_log(os.path.join(OUT, "A4-boot-log.tsv"))

        ordered = ["D0"] + [c for c in p2a.FRESH_BOOT_CELLS if c != "D0"]
        for cid in ordered:
            cell = p2a.CELL_BY_ID[cid]
            tail = p2a._cell_qemu_tail(cid, probe, second)
            wait_s = ceiling_for(cell)
            box = {}
            t0 = time.time()
            logged_boot("matrix-" + cid, "%d%s" % (wait_s, " provisional (watched first boot)" if cid == "D0" else ""),
                        lambda: box.update(r=p2a._run_boot(tail, cid.lower(), wait_s=wait_s)))
            el = time.time() - t0
            serial, skipped = box["r"]
            if cid == "D0":
                state["d0_seconds"] = el
                print("D0 (the control boot) took %.1fs; the repeat rule gives the other RUN cells %ds" % (
                    el, max(150, min(180, int(3 * el + 0.999)))), flush=True)
            if skipped:
                record(cid, "REFUSED", last=skipped, note="boot could not be attempted safely")
                if cid == "D0":
                    write_outputs()
                    self.fail("STOP (d): the DEFAULT cell could not even be attempted: " + skipped)
                continue
            passed, verdict, last = p2a._verdict(serial)
            if cid == "D0" and not passed:
                record(cid, "REFUSED", last=last, note="did not reach P1k's verdict; stopped: " + p2a._where_stopped(serial))
                write_outputs()
                self.fail("STOP (d): the DEFAULT cell does not PASS on the made image. last serial line: %r\nverdict search: %r" % (last, verdict))
            if cell["expect"] == "REFUSED":
                if passed:
                    record(cid, "PASS (UNEXPECTED -- expected REFUSED)", verdict, last)
                else:
                    record(cid, "REFUSED", last=last, note="expected refusal (Secure Boot vs unsigned image); stopped: " + p2a._where_stopped(serial))
            elif passed:
                record(cid, "PASS", verdict, last)
            else:
                record(cid, "REFUSED", last=last, note="did not reach P1k's verdict; stopped: " + p2a._where_stopped(serial))

        # -- FF3: the mid-act drills (each needs two boots: the interrupted one, then a clean reboot of the SAME image) --
        for cid, kind in (("FF3-DETACH-MIDLOAD", "detach"), ("FF3-POWERCUT", "powercut")):
            sha_before = p2a._sha256(probe)
            mon = "%s/mon-%s.sock" % (_WD, cid.lower())
            tail = ("-cpu qemu64 -m 256 -rtc base=utc -drive if=none,id=stick,format=raw,file=%s,readonly=on "
                    "-device qemu-xhci -device usb-storage,id=stickdev,drive=stick,bootindex=0 "
                    "-drive file=%s,format=raw,if=ide,index=2 %s" % (probe, second, p2a.OVMF_BIOS))
            box = {}

            def interrupted():
                pidfile, ser = p2a._run_boot_background(tail, cid.lower(), mon, wait_s=120)
                box["seen"] = p2a._wait_for_marker(ser, "GRUB-STARTED", budget_s=40)
                if kind == "detach":
                    p2a._monitor_send(mon, "device_del stickdev")
                    time.sleep(2)
                p2a._kill_pidfile(pidfile)
                box["text"] = p2a._ssh("cat %s 2>/dev/null; true" % ser, timeout=30).stdout.decode(errors="replace").replace("\r", "")

            try:
                logged_boot("matrix-" + cid + "-interrupted", "120 (+40 marker wait)", interrupted)
            except AssertionError as e:
                if str(e).startswith("STOP"):
                    write_outputs()
                    raise
                record(cid, "REFUSED", last=str(e), note="could not launch the interrupted boot safely")
                continue
            p2a._keep_serial(cid.lower(), box.get("text", ""))
            bytes_ok = (sha_before == p2a._sha256(probe))
            box2 = {}
            reboot_tail = p2a._cell_qemu_tail("D0", probe, second)
            logged_boot("matrix-" + cid + "-reboot", "180", lambda: box2.update(r=p2a._run_boot(reboot_tail, cid.lower() + "-reboot", wait_s=180)))
            serial2, skipped2 = box2["r"]
            passed2, verdict2, last2 = (False, None, skipped2) if skipped2 else p2a._verdict(serial2)
            note = "mid-load GRUB-STARTED seen=%s; bytes unchanged=%s (sha %s); reboot verdict=%s" % (
                box["seen"], bytes_ok, sha_before[:12], verdict2 or last2)
            if bytes_ok and passed2:
                record(cid, "PASS", verdict2, last2, note=note)
            else:
                record(cid, "REFUSED", last=last2, note=note)

        # -- piggyback cells: copy state from the reference, never re-run -------------------------------------------
        for c in p2a.CELLS:
            if c["piggyback"]:
                ref = results.get(c["piggyback"])
                if ref is None:
                    record(c["id"], "REFUSED", note="piggyback reference %s has no result" % c["piggyback"])
                else:
                    record(c["id"], ref["state"], ref["verdict"], ref["last"], note="piggyback of %s: %s" % (c["piggyback"], ref.get("note", "")))
        # -- NAMED-EMULATOR / NAMED-LAB cells: no boot, the state is the cell's own kind --------------------------------
        for c in p2a.CELLS:
            if c["kind"] in ("NAMED-EMULATOR", "NAMED-LAB"):
                record(c["id"], c["kind"], note=c["changed"])
        write_outputs()
        self.assertEqual(sorted(results), sorted(p2a.CELL_BY_ID), "every declared cell must have a result")

        # -- the count check (P2a's own) and the cell-by-cell comparison with P2a's table -----------------------------
        ok, errors, discharged, lab, total = p2a._count_check(cells_path=CELLS_TSV, table_path=TABLE_TSV)
        with open(os.path.join(OUT, "A4-count.txt"), "w") as f:
            f.write("COUNT CHECK ok=%s\nDISCHARGED: %d\nLAB: %d\nTOTAL: %d\nerrors: %s\n" % (ok, discharged, lab, total, errors))
        self.assertTrue(ok, "\n".join(errors))
        base, new = _rows(P2A_TABLE), _rows(TABLE_TSV)
        diffs = compare_tables(base, new)
        with open(os.path.join(OUT, "A4-DIFF-VS-P2A.txt"), "w") as f:
            f.write("A4 against C9-P2a TABLE.tsv, cell by cell\nP2a counts: %r\nthis image : %r\nexpected   : %r\n"
                    % (state_counts(base), state_counts(new), EXPECTED_P2A_COUNTS))
            f.write("differing cells: %d\n" % len(diffs))
            for d in diffs:
                f.write("\n%s\t%s\tP2a=%s\tnow=%s\t%s\n" % (d[1], d[0], d[2], d[3], d[4]))
        regress = [d for d in diffs if d[1] in ("REGRESSION", "MISSING")]
        self.assertEqual(regress, [], "STOP (d): a cell that PASSED in P2a regressed: %r" % regress)


if __name__ == "__main__":
    unittest.main()
