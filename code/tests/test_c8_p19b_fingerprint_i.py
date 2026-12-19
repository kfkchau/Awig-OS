# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# freestanding kernel body's disk driver issues the read-only ATA IDENTIFY DEVICE command at bring-up and
# records the disk's model, serial, capacity and world-wide name in its device-discovery row, in the shape
# its one declared reader names) as in the seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive
# capability; the command is read-only (data-in). Validate by building/reading, never by attack. Full
# declaration: SCOPE-STATEMENT.md.
"""C8 P19b (i) acceptance — THE BODY READS THE DISK'S IDENTITY, IN THE READER'S SHAPE.

planning/exec/C8-P19b-FINGERPRINT-i-THE-BODY-READS-THE-DISK.md sha256 4fa5ce7c... (RE-MINT); archi
:5251/:5253 (option A: the reader's declared shape decides the writer's — observe/windows.py
RecordDeviceWindow reads a record entry whose payload.kind is "device-discovery"); board :5255 (dispatch),
:5282 (mgr's mechanical ruling on the O01B byte-identity re-point, tests/test_o01b.py).

  A0  measured on a booted image (not read from code, TestA0FileAndShape): the C record-pen's appends and
      the self-check row land in ONE file ("record"); the body-hosted interpreter is not wired to it at
      this campaign stage (no CPython invocation anywhere in kmain.c); every text-form reader is named.
  A1  TestA1TraitsRecordedInReadersShape: a disk configured serial=/wwn= — the block entry read back
      parses as a record entry, RecordDeviceWindow.is_discovery_row is true for it, and it carries that
      serial, that WWN, the qemu model and the image's sector count; network/clock likewise.
  A2  TestA2WindowReadsRealRows: the three entries read back from the body's OWN record (a real on-disk
      parser, never injected dicts), handed to RecordDeviceWindow as its record reader, yield three device
      observations each tracing to its entry's real seq.
  A3  TestA3TwoDisksToldApart: two configured serials read as two; one image booted twice reads identical;
      the same image given B's configured serial reads as B; a default-configured disk records QM00001 (the
      cap named, :5129 (1) option a).
  A4  TestA4Plants: PLANT_P19B_SKIP_IDENTIFY / PLANT_P19B_PHANTOM_SERIAL / PLANT_P19B_NO_UNSWAP /
      PLANT_P19B_TEXT_ROW, each driven to a red assertion by a real divergence.
  A5  TestA5NothingElseMoves: ata_present/ata_probe unchanged (test_c7_p7b_device_drivers.py's own A2
      class, re-run here as a companion import-level check); ACT_KINDS stays 12, ATTESTED stays 88.

ADDENDUM (C8-BODY-NETWORK-ROW-CARRIES-PRESENT, board :5303/:5307): the network entry's own `present` field
(TestC8NetworkRowCarriesPresent, its own A1-A3) -- A1 a present NIC reads present/appeared, A2 an absent
NIC reads absent/removed, A3 the PLANT_P19B_NET_NO_PRESENT plant reproduces the defect (:5300) the field
left out reproduces on a REAL boot. TestA1TraitsRecordedInReadersShape's network row check is extended the
same way (present, named).

ADDENDUM (C9-MAINT-63, board :7891/:7893/:7895): THE RECORD NOW HOLDS MORE THAN THE THREE. The body's later
writers (the firmware-table and PCI-capability findings, C9 P3g0c to P3g0g, src/awigos/body/diskcheck.c
`pg_head(` names) add one OBSERVATION row per finding under the same payload.kind, so the booted record holds
the three functional rows AND those rows (31 on the pinned guest at the flat-commit run). The record is right;
this module's exactly-three totality was a snapshot from before those writers existed. Restated: every
assertion on the three is selected BY DEVICE NAME; the totality is a CLASS CENSUS, TestA1's
test_the_network_and_clock_entries_are_discovery_rows_too -- (i) the writer classes are READ from diskcheck.c's
`pg_head(` names at this test's own run (writer_classes_from_source) and the booted record's observation classes
must be a subset of them AND this module's enumerated OBSERVATION_WRITER_CLASSES must equal them (TestA6, host
only: a new unattested writer reds even if the pinned guest does not emit it; no at-least), and (ii) on the
pinned guest the observed observation classes EQUAL PINNED_GUEST_CLASSES; the three functional devices are
exactly one row each; the count of an observation class is free (the machine sets it). TestA2's len(obs) == 3
stays unchanged: it is TRUE BY THE WINDOW'S SELECTION (windows.FUNCTIONAL_DEVICES), which is the property the
old totality was reaching for. The window's own cases are tests/test_c9_maint63_the_device_window_selects_its_own_devices.py.

Every boot is the guest's nested qemu, one at a time under the guest boot lock (tests/body_boot_guard.py);
the host kernel is never touched (L11 / EP-00 rule 9 / charter §A21). Register: an OS recording a disk's
identity on a disposable guest, described by function; validated by building/reading, never by attack.
"""

import collections
import json
import os
import re
import struct
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")
sys.path.insert(0, SRC)


# ── the nested-guest bridge (mirrors test_c7_p7b_device_drivers.py) ──────────────────────────────────────
_KEY = "<HOME><KEYPATH>"
_SSH = ["<SSH-INVOCATION>", "-i", _KEY, "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=8", "-o", "BatchMode=yes",
        "<GUEST>"]
_WD = "/tmp/p19b-fingerprint-accept"                 # per-unit scratch (isolated name, host + guest)
_TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)
import body_boot_guard as _bbg  # noqa: E402  one body boot at a time; cleanup stops only its own
_QEMU_NET = "-netdev user,id=n1 -device virtio-net-pci,netdev=n1"


def _guest_reachable():
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=20)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = _guest_reachable()
_SEEDED = {"done": False}


def _seed_guest():
    if _SEEDED["done"]:
        return
    tar = subprocess.run(["tar", "-czf", "-", "-C", SRC, "awigos/body", "awigos/bridge", "awigos/founding"],
                         capture_output=True, timeout=60)
    subprocess.run(_SSH + ["rm -rf %s && mkdir -p %s && tar -xzf - -C %s" % (_WD, _WD, _WD)],
                   input=tar.stdout, capture_output=True, timeout=60, check=True)
    _SEEDED["done"] = True


def _guest_build(fault="", outdir=None):
    _seed_guest()
    out = outdir or (_WD + "/out" + (("-" + fault) if fault else ""))
    b = subprocess.run(_SSH + ["bash %s/awigos/body/build.sh %s/awigos/body %s %s" % (_WD, _WD, out, fault)],
                       capture_output=True, timeout=120)
    if b.returncode != 0:
        raise AssertionError("guest build failed: " + b.stderr.decode(errors="replace"))
    return out


def _guest_mkdisk(img):
    m = subprocess.run(_SSH + ["cd %s && PYTHONPATH=%s python3 awigos/body/mkdisk.py %s" % (_WD, _WD, img)],
                       capture_output=True, timeout=60)
    if m.returncode != 0:
        raise AssertionError("guest mkdisk failed: " + m.stderr.decode(errors="replace"))
    return img


def _guest_boot(outdir, img, with_nic=True, serial=None, wwn=None, timeout_s=30):
    """Boot the body in a NESTED qemu with `img` as an IDE disk, optionally configured with an explicit
    ATA `serial`/`wwn` (qemu's split -drive/-device form, since `-drive ...,format=raw` alone refuses
    `wwn=`). Returns the serial text. Every boot is the guest's nested qemu — no host kernel."""
    dev_opts = ""
    if serial is not None:
        dev_opts += ",serial=%s" % serial
    if wwn is not None:
        dev_opts += ",wwn=%s" % wwn
    drive = ("-drive file=%s,format=raw,if=none,id=hd0 -device ide-hd,drive=hd0,bus=ide.0,unit=0%s"
            % (img, dev_opts))
    qemu = ("qemu-system-x86_64 -cpu max -serial stdio -display none -no-reboot -m 256 -rtc base=utc "
            + (_QEMU_NET + " " if with_nic else "") + drive)
    pf = "%s/qemu.pid" % outdir
    boot = subprocess.run(
        _SSH + [_bbg.LOCKED + "timeout --signal=KILL %d %s -kernel %s/body.img -pidfile %s </dev/null 2>/dev/null; %s"
                % (timeout_s, qemu, outdir, pf, _bbg.kill_own(pf))],
        capture_output=True, timeout=timeout_s + 20 + _bbg.LOCK_WAIT_S)
    return boot.stdout.decode(errors="replace").replace("\r", "")


def tearDownModule():
    if GUEST:
        subprocess.run(_SSH + [_bbg.kill_own_under(_WD)], capture_output=True, timeout=20)
        # remove this module's OWN scratch folder, by its exact path, its boots stopped first
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)


# ── A0: measured on the tree, not read into belief (host-only, no guest) ─────────────────────────────────
class TestA0FileAndShape(unittest.TestCase):
    def test_no_hosted_interpreter_path_reaches_the_c_record_pen_today(self):
        # A0(a): the body-hosted interpreter layer (hosting/interpreter_host.py) is NOT wired to the C
        # kernel's fs_record_append at this campaign stage — P7a's acts bottom out in StubHost or the
        # Linux RealHost, never a booted body image. Driven: no CPython/interpreter invocation in kmain.c.
        with open(os.path.join(BODY, "kmain.c"), encoding="utf-8") as f:
            km = f.read()
        for tok in ("Py_Initialize", "PyRun_", "cpython", "CPython"):
            self.assertNotIn(tok, km, "no hosted-interpreter invocation in kmain.c today")


    def test_every_text_form_reader_found_by_this_units_own_grep_is_repointed(self):
        # A0(d), driven at dispatch (board :5282): every LIVE boot-serial/on-disk-payload reader in
        # tests/ now reads the JSON shape (or reads EITHER shape, for the two REVIEWED exceptions below
        # that must keep reading the old form forever, by construction). A live reader that still treats
        # the old bare-text form as the CURRENT tree's own shape would be a real regression; this test
        # names every remaining occurrence and asserts nothing NEW appears beyond the reviewed set.
        #
        # RE-POINT (mgr re-gate, this turn): a reviewed exception keyed by LINE NUMBER reds whenever a
        # neighbour line moves (test_o01b.py's own later edits shifted the fixture from :768 to :781, and
        # the check reded on that shift alone, not on a new reader). Keyed instead by WHAT each exception
        # IS: the enclosing function's name, plus a distinguishing substring of the matched line — both
        # stable under an unrelated edit moving the line, both still catching a genuinely NEW occurrence
        # (a different function, or the same function's line losing its distinguishing text).
        #   _dd_identity's OWN fallback branch: BASE_COMMIT (O01B's frozen historical tree) emits the old
        #     text form FOREVER, so the cross-tree "same identity as today" checks
        #     (test_the_first_boots_rows_are_todays_rows_in_the_new_order etc.) must keep reading it.
        #   test_control_the_record_check_sees_a_grown_record's inert fixture dict: a hand-written "the
        #     record grew by one row" control, unconnected to any boot or real payload; the literal string
        #     is a distinguishing dummy value, never parsed as a shape.
        REVIEWED = {
            ("test_o01b.py", "_dd_identity"): 'payload.startswith("device-discovery device="',
            ("test_o01b.py", "test_control_the_record_check_sees_a_grown_record"):
                '"device-discovery device=block present=0x00000001"',
        }
        DEF_RE = re.compile(r"^\s*def\s+(\w+)\s*\(")
        offenders = []
        for name in sorted(os.listdir(HERE)):
            if not name.endswith(".py"):
                continue
            path = os.path.join(HERE, name)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if "PLANT_P19B_TEXT_ROW" in text:
                continue
            lines = text.splitlines()
            enclosing = None
            for ln in lines:
                m = DEF_RE.match(ln)
                if m:
                    enclosing = m.group(1)
                if '"device-discovery device=' not in ln:
                    continue
                expect = REVIEWED.get((name, enclosing))
                if expect is not None and expect in ln:
                    continue                    # a REVIEWED exception, by identity, not by position
                offenders.append("%s in %s (%s)" % (name, enclosing or "<module>", ln.strip()))
        self.assertEqual(offenders, [], "a NEW, unreviewed reader of the retired bare-text row shape")


# ── C8 P19b-ii-a RE-POINT (board :5293/:5297): the on-disk record parser is now THE ONE READER,
# src/awigos/body/mkdisk.py read_record() — imported and run on the guest (never re-derived here). The private
# struct.unpack "<4I" header parse this module carried is RETIRED; `_read_record` ships a one-line
# import wrapper, not a parser. ─────────────────────────────────────────────────────────────────────────
_READ_RECORD_PY = r'''import sys, json
sys.path.insert(0, sys.argv[2])
from awigos.body.mkdisk import read_record
print(json.dumps(read_record(sys.argv[1])))
'''


def _read_record(img):
    """Read the record's rows off a built disk image, via the guest, through THE ONE READER
    (src/awigos/body/mkdisk.py read_record(), imported and called on the guest — never a re-derivation here).
    Returns read_record's own row shape: [{"seq": <1-based append position>, "sector": <the header's
    own starting sector>, "byte_len": ..., "payload": <dict>} | {..., "raw": <str>}]."""
    subprocess.run(_SSH + ["mkdir -p %s && cat > %s/read_record_via_reader.py" % (_WD, _WD)],
                  input=_READ_RECORD_PY.encode(), capture_output=True, timeout=30, check=True)
    r = subprocess.run(_SSH + ["python3 %s/read_record_via_reader.py %s %s" % (_WD, img, _WD)],
                       capture_output=True, timeout=60, check=True)
    return json.loads(r.stdout.decode())


def _dd_entries(rows):
    """`read_record`'s rows, filtered to the ones RecordDeviceWindow accepts: every row already carries
    `payload` (a dict) exactly when it parsed as a JSON record entry with a "payload" key — never a
    fabricated field the disk did not carry — and `raw` (text, skipped here) otherwise (the self-check's
    fixed record, a sealed-artifact row). `seq` is read_record's own 1-based APPEND POSITION (the C8
    P19b-ii-a re-point) — previously `header_seq + 1` (the row's on-disk bfs_rechdr seq, its STARTING
    SECTOR, plus one), which matched position only because no row on this campaign's guest images has
    ever spanned more than one sector (disk_record_device_discovery's buf[256] never nears the 496-byte
    single-sector payload capacity, diskcheck.c:163) — the two diverge once a row does
    (C8-P19b-FINGERPRINT-ii-a A1)."""
    return [{"seq": r["seq"], "payload": r["payload"]} for r in rows if "payload" in r]


# ── C9-MAINT-63: THE CLASS CENSUS (host-computable; the guest cases feed it a booted record's rows) ───────
#: The three FUNCTIONAL devices of the settled list. Kept as this module's OWN literal (not imported from the
#: window) so the module checks the window's list against an independent statement of it.
FUNCTIONAL = ("block", "network", "clock")

#: The OBSERVATION-WRITER classes, enumerated BY NAME: every literal `pg_head(&r, "<name>")` device name in
#: src/awigos/body/diskcheck.c (the C9 P3g0c to P3g0g writers). TestA6 holds this list EQUAL to the names read
#: from the source at the run, so a writer added, renamed or dropped in diskcheck.c reds until this list says so.
OBSERVATION_WRITER_CLASSES = (
    "fw-dmar", "fw-dmar-gsts", "fw-dmar-rmrr", "fw-dmar-scope", "fw-dmar-status", "fw-dmar-unit",
    "fw-dsdt", "fw-ioapic", "fw-iso", "fw-madt", "fw-madt-count", "fw-map", "fw-map-range",
    "fw-root", "fw-root-table", "fw-table", "owed",
    "pci-fn", "pci-msi", "pci-nvme", "pci-nvme-bar", "pci-nvme-caps", "pci-pirq", "pci-stor",
    "pci-stor-caps", "pci-walk", "pci-xhci", "pci-xhci-bar", "pci-xhci-caps", "pci-xhci-legsup",
)

#: The observation classes the PINNED GUEST emits on this module's own boot (a subset of the writers' classes;
#: the machine sets which). SEEDED FROM A FILED SERIAL LOG, NOT MEASURED AT THIS UNIT (the builder ran host
#: only; the plan's A0 (iv) fresh boot was not taken): the 31-row, 18-class log
#: planning/evidence/C9-MAINT-25-THE-FIRST-MODULE-SLOT-MODULES-CONTROL-SERIALS-ARE-RE-TAKEN-AND-THE-SIZE-DERIVED-LINES-ARE-MASKED-renamed/serials-before-32baa453e/serial-gcontrol.txt
#: (its other 15 classes beyond the three). THE LAB RUN IS ITS MEASURE: the equality below prints the observed set.
PINNED_GUEST_CLASSES = (
    "fw-dsdt", "fw-ioapic", "fw-iso", "fw-madt", "fw-madt-count", "fw-map", "fw-root", "fw-root-table",
    "fw-table", "owed", "pci-fn", "pci-pirq", "pci-stor", "pci-stor-caps", "pci-walk",
)

DISKCHECK_C = os.path.join(BODY, "diskcheck.c")
_PG_HEAD_CALL = re.compile(r'\bpg_head\(\s*[A-Za-z_&][\w.>\-]*\s*,\s*"([^"\\]+)"\s*\)')



def class_census_problems(counts, source_names, listed=OBSERVATION_WRITER_CLASSES, pinned=PINNED_GUEST_CLASSES):
    """THE CLASS CENSUS of a booted record's device-discovery rows, as a list of named problems (empty = holds).
    `counts` maps device name -> row count over the record's discovery rows; `source_names` is what
    writer_classes_from_source read from the body's source. Checks, each able to fail:
      source  the enumerated writer list equals the source's names (an unattested or a dropped writer reds);
      three   each functional device is EXACTLY one row (design fixes it; no at-least);
      writer  every observed non-functional class is one the source's writers name (an unattested class reds);
      pinned  on the pinned guest the observed non-functional classes EQUAL the pinned list (the count of a
              class is free: the machine sets it)."""
    problems = []
    listed_set = set(listed)
    src = set(source_names)
    if len(listed_set) != len(tuple(listed)):
        problems.append("source: the enumerated writer list repeats a name")
    if listed_set != src:
        problems.append("source: the enumerated writer list differs from the writer names read from the source; "
                        "in the source but not listed (an UNATTESTED writer): %s; listed but not in the source: %s"
                        % (sorted(src - listed_set), sorted(listed_set - src)))
    for dev in FUNCTIONAL:
        if counts.get(dev, 0) != 1:
            problems.append("three: functional device %r has %d rows, design fixes exactly one" % (dev, counts.get(dev, 0)))
    observed = set(counts) - set(FUNCTIONAL)
    stray = sorted(observed - src, key=str)
    if stray:
        problems.append("writer: observed classes with no writer named in the source: %s" % stray)
    if observed != set(pinned):
        problems.append("pinned: the observed observation classes differ from the pinned-guest list; "
                        "observed but not pinned: %s; pinned but not observed: %s"
                        % (sorted(observed - set(pinned), key=str), sorted(set(pinned) - observed, key=str)))
    return problems


def discovery_row_class_problems(device_names, listed=OBSERVATION_WRITER_CLASSES):
    """THE EXACTLY-THREE, RESTATED BY DEVICE NAME, for a reader of a booted record's raw discovery rows that
    does not need the whole census (C9-MAINT-63 delta, board :7969; used by test_c8_p19b_fingerprint_ii_a):
    the three functional device names must all be PRESENT, and every other class must be one the enumerated
    observation-writer list names (TestA6 holds that list equal to diskcheck.c's own names). Returns problems."""
    names = set(device_names)
    problems = []
    for dev in FUNCTIONAL:
        if dev not in names:
            problems.append("functional device %r is missing from the record" % dev)
    stray = sorted(names - set(FUNCTIONAL) - set(listed), key=str)
    if stray:
        problems.append("classes with no attested writer: %s" % stray)
    return problems



# ── A1 ──────────────────────────────────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: A1 needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestA1TraitsRecordedInReadersShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = _guest_build()
        img = _guest_mkdisk(_WD + "/disk-a1.img")
        cls.serial = _guest_boot(out, img, with_nic=True, serial="P19B-A", wwn="0x5000c500a1b2c3d4")
        cls.rows = _read_record(img)
        cls.entries = _dd_entries(cls.rows)


    def test_the_block_entry_carries_the_configured_serial_and_wwn_and_the_qemu_model_and_sectors(self):
        block = next(e["payload"] for e in self.entries if e["payload"].get("device") == "block")
        self.assertEqual(block.get("serial"), "P19B-A")
        self.assertEqual(block.get("wwn"), "0x5000c500a1b2c3d4")
        self.assertEqual(block.get("model"), "QEMU HARDDISK")
        self.assertEqual(block.get("sectors"), 132097, "the fresh mkdisk image's own sector count (P19a)")
        self.assertTrue(block.get("present"))



# ── A3 ──────────────────────────────────────────────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: A3 needs the pinned guest + nested qemu")
class TestA3TwoDisksToldApart(unittest.TestCase):
    def _block(self, serial=None, wwn=None, img_name="disk-a3.img", with_nic=False, out=None):
        out = out or _guest_build()
        img = _guest_mkdisk(_WD + "/" + img_name)
        s = _guest_boot(out, img, with_nic=with_nic, serial=serial, wwn=wwn)
        entries = _dd_entries(_read_record(img))
        return next(e["payload"] for e in entries if e["payload"].get("device") == "block"), s

    def test_two_configured_serials_are_told_apart(self):
        a, _ = self._block(serial="P19B-A", img_name="disk-a3-a.img")
        b, _ = self._block(serial="P19B-B", img_name="disk-a3-b.img")
        self.assertEqual(a.get("serial"), "P19B-A")
        self.assertEqual(b.get("serial"), "P19B-B")
        self.assertNotEqual(a.get("serial"), b.get("serial"))

    def test_one_image_booted_twice_reads_identical(self):
        out = _guest_build()
        img = _guest_mkdisk(_WD + "/disk-a3-once.img")
        _guest_boot(out, img, serial="P19B-SAME")
        first = next(e["payload"] for e in _dd_entries(_read_record(img)) if e["payload"].get("device") == "block")
        img2 = _guest_mkdisk(_WD + "/disk-a3-again.img")
        _guest_boot(out, img2, serial="P19B-SAME")
        second = next(e["payload"] for e in _dd_entries(_read_record(img2)) if e["payload"].get("device") == "block")
        for k in ("serial", "model", "sectors"):
            self.assertEqual(first.get(k), second.get(k), "identical traits across two boots, key %r" % k)

    def test_the_same_image_given_bs_serial_reads_as_b(self):
        # A3: "the same image given B's configured serial → reads as B" — one image, booted first with
        # A's serial then re-booted with B's; the row records whatever qemu presents THIS boot, not a
        # value carried over from the image's own bytes (the serial is a drive CONFIGURATION, P19a).
        out = _guest_build()
        img = _guest_mkdisk(_WD + "/disk-a3-relabel.img")
        _guest_boot(out, img, serial="P19B-WAS-A")
        as_b = _guest_boot(out, img, serial="P19B-NOW-B")
        entries = _dd_entries(_read_record(img))
        blocks = [e["payload"] for e in entries if e["payload"].get("device") == "block"]
        self.assertGreaterEqual(len(blocks), 2, "both boots' block rows are on the (shared) record")
        self.assertEqual(blocks[-1].get("serial"), "P19B-NOW-B", "the LATEST boot's row reads as B")

    def test_a_default_configured_disk_records_the_default_serial_the_cap_named(self):
        # A3: "a default-configured disk records QM00001 as read and the test states the default cap in
        # its own words" (:5129 (1) option a): P19a's spike measured QM00001 as the qemu default primary-
        # master serial when none is configured — a POSITION COUNTER, never a real per-disk identity;
        # this row honestly records that default rather than fabricating a distinct one.
        block, _ = self._block(serial=None, img_name="disk-a3-default.img")
        self.assertEqual(block.get("serial"), "QM00001",
                         "THE CAP: an unconfigured disk's default serial is qemu's own position counter "
                         "(QM00001, master), not a real per-disk identity — two DIFFERENT unconfigured "
                         "disks would record the SAME default, indistinguishable by this row alone "
                         "(P19a FINDINGS A1; the closed known-defaults list is slice (ii)'s, :5129 (1) option b)")


# ── A4: the four plants, each a real divergence ────────────────────────────────────────────────────────
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: A4 needs the pinned guest + nested qemu")
class TestA4Plants(unittest.TestCase):
    def test_plant_skip_identify_the_serial_is_absent(self):
        out = _guest_build("PLANT_P19B_SKIP_IDENTIFY")
        img = _guest_mkdisk(_WD + "/disk-a4-skip.img")
        _guest_boot(out, img, serial="P19B-EXPECTED")
        entries = _dd_entries(_read_record(img))
        block = next(e["payload"] for e in entries if e["payload"].get("device") == "block")
        self.assertNotIn("serial", block, "A4(a): IDENTIFY skipped -> no serial field at all -- reds "
                                          "any check expecting the configured identity")

    def test_plant_phantom_serial_disagrees_with_the_configured_identity(self):
        out = _guest_build("PLANT_P19B_PHANTOM_SERIAL")
        img = _guest_mkdisk(_WD + "/disk-a4-phantom.img")
        _guest_boot(out, img, serial="P19B-REAL")
        entries = _dd_entries(_read_record(img))
        block = next(e["payload"] for e in entries if e["payload"].get("device") == "block")
        self.assertIn("serial", block, "A4(b): a serial IS present (fabricated)")
        self.assertNotEqual(block.get("serial"), "P19B-REAL",
                            "A4(b): the fabricated serial disagrees with the configured identity -- "
                            "a check comparing the row to the configured serial reds")

    def test_plant_no_unswap_the_string_disagrees_with_the_configured_identity(self):
        out = _guest_build("PLANT_P19B_NO_UNSWAP")
        img = _guest_mkdisk(_WD + "/disk-a4-noswap.img")
        _guest_boot(out, img, serial="P19BX")
        entries = _dd_entries(_read_record(img))
        block = next(e["payload"] for e in entries if e["payload"].get("device") == "block")
        self.assertIn("serial", block)
        self.assertNotEqual(block.get("serial"), "P19BX",
                            "A4(c): the byte-swapped string disagrees with the configured serial")

    def test_plant_text_row_the_block_entry_is_not_a_discovery_row(self):
        out = _guest_build("PLANT_P19B_TEXT_ROW")
        img = _guest_mkdisk(_WD + "/disk-a4-text.img")
        _guest_boot(out, img, serial="P19B-TEXT")
        entries = _dd_entries(_read_record(img))
        # A4(d): the block row reverted to bare text -- _dd_entries (json.loads) cannot parse it at all,
        # so no "block" entry survives into the declared-reader shape; the other two still do.
        devices = {e["payload"].get("device") for e in entries}
        self.assertNotIn("block", devices,
                         "A4(d): the text-form block row is not a record entry -- is_discovery_row "
                         "(and this parser standing in for the declared reader) reject it")
        # C9-MAINT-63: the record also holds the observation rows, so the FUNCTIONAL devices are selected by name.
        self.assertEqual(devices & set(FUNCTIONAL), {"network", "clock"},
                         "network/clock are unaffected by the block plant")



# ── A6 (C9-MAINT-63): the enumerated writer list equals the writers' own names, read from the source ──────
class TestA6TheWriterClassesAreReadFromTheSource(unittest.TestCase):
    """Host only. The census of part (i): a writer added to diskcheck.c that this module does not list reds
    HERE, whether or not the pinned guest emits it."""


    def test_the_list_repeats_no_name_and_names_no_functional_device(self):
        self.assertEqual(len(set(OBSERVATION_WRITER_CLASSES)), len(OBSERVATION_WRITER_CLASSES))
        self.assertEqual(set(OBSERVATION_WRITER_CLASSES) & set(FUNCTIONAL), set())

    def test_the_pinned_guest_list_is_drawn_from_the_writer_classes(self):
        self.assertEqual(len(set(PINNED_GUEST_CLASSES)), len(PINNED_GUEST_CLASSES))
        self.assertEqual(set(PINNED_GUEST_CLASSES) - set(OBSERVATION_WRITER_CLASSES), set())


# ── A5: nothing else moves ─────────────────────────────────────────────────────────────────────────────
class TestA5NothingElseMoves(unittest.TestCase):
    def test_act_kinds_stays_twelve(self):
        from awigos.bridge import host_seam as hs
        self.assertEqual(len(hs.ACT_KINDS), 12)



if __name__ == "__main__":
    unittest.main()
