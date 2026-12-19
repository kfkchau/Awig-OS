# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an append-only file of graded expectation rows about the owner's laptop as a machine, each row measured from one line of a
# filed listing of the machine's own devices: its PCI functions, block devices, input devices, firmware and processor). NON-GOAL: no
# offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP8 — THE LAPTOP'S OWN HARDWARE IS RECORDED AS MEASURED ROWS
(planning/exec/C9-IP8-THE-LAPTOPS-OWN-HARDWARE-IS-RECORDED-AS-MEASURED-ROWS.md, sha256
51a0dcdd676dab2e740688780ffa9d4f9afbf012458a06621a93c1f2ecd9fb4e; archi :7025, mtr :7024 and :7026).

HOST ONLY. No boot, no src, no qemu, no ssh. The family LX68-LAPHW (planning/contracts/linux-6.8-laptop-hardware.jsonl: one PIN, ten MEASURED
rows R1-R10, ten grades CONFIRMED against the record set C9-IP8-listing) is read here AS FOUND; this module is SIZE-INDEPENDENT: it copies no
store total, no other family's row id and no other file's grade count. Every expectation is written by hand below (rule 16: a check that reads
its own answer cannot fail), and each plant was run once on the real tool (the evidence folder's plants.py) before it was written here.

  T1  the family file: a PIN, ten rows R1-R10, ten grades, every field the plan's F1 and F2 name (graded_by MODEL, unreviewed, strength null,
      the IP6b note, every check null, the PIN's wording: no kernel source read, every row MEASURED from a host listing, the machine as the
      running Linux lists it and not the box's or the stick's view); the listing itself is the plan's bytes.
  T2  every record and every `also` resolves to a listing line by the store's own record rule and is not a harness line; each row's record
      names the device the row claims (the hand table NAMES: R3 holds the model string, R5 the keyboard name, R1 the id 8086:9ded, ...).
  T3  the module's own parses of the listing, which share no code with the store: one USB controller (class 0c03), exactly two display-class
      functions, the NVMe controller and the disk, a built-in keyboard whose phys path is not USB, one I2C device behind the Mouse and the
      Touchpad, exactly one non-hub USB device, the firmware value, the processor and memory figures, the DMI identity.
  T4  the plants, each red beside a green control: a record moved to a line of another device (accepted by the store, refused by the device
      check); a quote not on its line (refused by the store); and the listing parses planted (a second USB controller, a third display adapter,
      a USB keyboard line, a second non-hub USB device, a keyboard whose phys names usb) each read false beside the true control.
  T5  the README names the file with its row count; the family file and the listing are unchanged by this module.
"""
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
from contract import join as J  # noqa: E402
from contract import store as S  # noqa: E402

STORE = os.path.join(REPO, "planning/contracts")
FAM = "LX68-LAPHW"
FAM_FILE = "linux-6.8-laptop-hardware.jsonl"
FAM_PATH = os.path.join(STORE, FAM_FILE)
LISTING = "planning/evidence/C9-IP8-THE-LAPTOPS-OWN-HARDWARE-IS-RECORDED-AS-MEASURED-ROWS/host-listing-2026-10-11.txt"
LISTING_PATH = os.path.join(REPO, LISTING)
LISTING_SHA256 = "28133736e9377dccbc6b8fcec73ece29502dad3001da81eea6edab64ec6d6ea9"
RUN = "owner-laptop-huawei-wrt-wx9-installed-linux"
AGAINST = "C9-IP8-listing"
IDS = ["%s-R%d" % (FAM, n) for n in range(1, 11)]
GNOTE = ("graded against the row's own record at the append and nothing more (C9-IP6b F1): the quote resolves at the line named, by the "
         "store's record rule; the listing was not re-taken")

# the plan's section 1, written by hand: the listing line each row's `source` names, the identity token its record's quote must hold, and the
# substrings its source line must hold (the device the row claims by name)
SOURCE_LINE = {1: 9, 2: 24, 3: 29, 4: 56, 5: 35, 6: 36, 7: 65, 8: 5, 9: 59, 10: 48}
IDENT = {1: "8086:9ded", 2: "15b7:5002", 3: "WDC PC SN720 SDAPNTW-512G-1027", 4: "64", 5: 'Name="AT Translated Set 2 keyboard"',
         6: "ELAN962C:00 04F3:30D0", 7: "8087:0aaa", 8: "8086:3ea0", 9: "i7-8565U", 10: "product_name=WRT-WX9"}
NAMES = {1: ["8086:9ded", "USB controller [0c03]", "xHCI"], 2: ["15b7:5002", "Non-Volatile memory controller [0108]"],
         3: ["nvme0n1", "nvme", "WDC PC SN720 SDAPNTW-512G-1027", "476.9G disk"], 4: [], 5: ["AT Translated Set 2 keyboard", "isa0060/serio0"],
         6: ["ELAN962C:00 04F3:30D0 Mouse", "i2c-ELAN962C:00"], 7: ["8087:0aaa", "Bluetooth"], 8: ["8086:3ea0", "UHD Graphics 620"],
         9: ["Core(TM) i7-8565U"], 10: ["WRT-WX9"]}


def _sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


_REAL_BEFORE = _sha256(FAM_PATH) if os.path.isfile(FAM_PATH) else None
_LISTING_BEFORE = _sha256(LISTING_PATH)


def _lines(rel=LISTING):
    with open(os.path.join(REPO, rel), "rb") as fh:
        ls = fh.read().decode("utf-8", errors="replace").split("\n")
    if ls and ls[-1] == "":
        ls.pop()
    return ls


def _events():
    with open(FAM_PATH, encoding="utf-8") as fh:
        return [json.loads(ln) for ln in fh.read().split("\n") if ln.strip()]


def _rows():
    return {e["id"]: e for e in _events() if e["ev"] == "ROW"}


def _grades():
    return {e["row"]: e for e in _events() if e["ev"] == "GRADE"}


def _row(n):
    return _rows()["%s-R%d" % (FAM, n)]


# ---- the module's own parses of the listing (they share no code with the store or the join) -----------------------------------------------
PCI = re.compile(r"^([0-9a-f]{2}:[0-9a-f]{2}\.\d) (.+?) \[([0-9a-f]{4})\]: (.+) \[([0-9a-f]{4}:[0-9a-f]{4})\]")


def block(lines, title_prefix):
    """The lines of one listing block: those after the `## <n> <title>` header whose text starts with title_prefix, up to the next blank line."""
    for i, ln in enumerate(lines):
        if ln.startswith("## ") and ln[3:].split(" ", 1)[1].startswith(title_prefix):
            out = []
            for x in lines[i + 1:]:
                if x == "":
                    break
                out.append(x)
            return out
    return []


def pci_functions(lines):
    """[(address, class code, id)] of the PCI block."""
    out = []
    for ln in block(lines, "lspci"):
        m = PCI.match(ln)
        if m:
            out.append((m.group(1), m.group(3), m.group(5)))
    return out


def one_usb_controller_holds(lines):
    """R1's claim: exactly one function of class 0c03, at 00:14.0, id 8086:9ded."""
    f = [x for x in pci_functions(lines) if x[1] == "0c03"]
    return f == [("00:14.0", "0c03", "8086:9ded")]


def two_display_adapters_hold(lines):
    """R8's claim: exactly two display-class (03xx) functions: the Intel at 00:02.0 and the NVIDIA at 01:00.0."""
    f = [x for x in pci_functions(lines) if x[1].startswith("03")]
    return f == [("00:02.0", "0300", "8086:3ea0"), ("01:00.0", "0302", "10de:1d10")]


def nvme_controller_holds(lines):
    """R2's claim: one class 0108 function, 02:00.0, id 15b7:5002."""
    return [x for x in pci_functions(lines) if x[1] == "0108"] == [("02:00.0", "0108", "15b7:5002")]


def disks(lines):
    """[(name, tran, rota)] of the lsblk block's disk rows; columns taken from the header's offsets."""
    b = block(lines, "lsblk")
    if len(b) < 2:
        return []
    head = b[0]
    c_tran, c_model, c_size = head.index("TRAN"), head.index("MODEL"), head.index("SIZE")
    out = []
    for ln in b[1:]:
        toks = ln.split()
        out.append((toks[0], ln[c_tran:c_model].strip() or None, ln[c_model:c_size + 4].strip(), toks[-3], toks[-2], toks[-1]))
    return out


def disk_holds(lines):
    """R3's claim: nvme0n1 with transport nvme and the model, type disk, rotational 0, removable 0; the only other row (zram0) has no transport."""
    d = disks(lines)
    if len(d) != 2:
        return False
    nv = [x for x in d if x[0] == "nvme0n1"]
    other = [x for x in d if x[0] != "nvme0n1"]
    return (len(nv) == 1 and nv[0][1] == "nvme" and nv[0][2].startswith("WDC PC SN720 SDAPNTW-512G-1027") and nv[0][3] == "disk"
            and nv[0][4] == "0" and nv[0][5] == "0" and other[0][0] == "zram0" and other[0][1] is None)


def firmware_holds(lines):
    """R4's claim: the block under the fw_platform_size header holds exactly the value 64."""
    b = block(lines, "firmware")
    return b == ["64"] and any("/sys/firmware/efi/fw_platform_size" in x for x in lines if x.startswith("## "))


def input_devices(lines):
    """[(name, phys)] of the input block."""
    out = []
    for ln in block(lines, "input devices"):
        m = re.match(r'^N: Name="(.*)"\tP: Phys=(.*)$', ln)
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def builtin_keyboard_holds(lines):
    """R5's claim: the keyboard is AT Translated Set 2 on isa0060/serio0 and NO input device's phys names usb."""
    d = input_devices(lines)
    kb = [x for x in d if x[0] == "AT Translated Set 2 keyboard"]
    return kb == [("AT Translated Set 2 keyboard", "isa0060/serio0/input0")] and not any("usb" in p.lower() for _n, p in d)


def one_i2c_device_holds(lines):
    """R6's claim: the Mouse and the Touchpad are two nodes of one device name, both on phys i2c-ELAN962C:00."""
    d = input_devices(lines)
    pt = [x for x in d if x[0].startswith("ELAN962C:00 04F3:30D0 ")]
    return sorted(pt) == [("ELAN962C:00 04F3:30D0 Mouse", "i2c-ELAN962C:00"), ("ELAN962C:00 04F3:30D0 Touchpad", "i2c-ELAN962C:00")]


def usb_devices(lines):
    """[(bus, device, id, text)] of the lsusb block."""
    out = []
    for ln in block(lines, "lsusb"):
        m = re.match(r"^Bus (\d+) Device (\d+): ID ([0-9a-f]{4}:[0-9a-f]{4}) (.*)$", ln)
        if m:
            out.append(m.groups())
    return out


def usb_attached_holds(lines):
    """R7's claim: three devices, two of them root hubs (Linux Foundation 1d6b), the one other the Intel Bluetooth 8087:0aaa on bus 001."""
    u = usb_devices(lines)
    non_hub = [x for x in u if "root hub" not in x[3]]
    return len(u) == 3 and len(non_hub) == 1 and non_hub[0][0] == "001" and non_hub[0][2] == "8087:0aaa" and "Bluetooth" in non_hub[0][3]


def cpu_mem_holds(lines):
    """R9's claim: the model is the Core i7-8565U, VT-x, and MemTotal 7865524 kB (7.50 GiB to two places)."""
    b = block(lines, "cpu and memory")
    txt = "\n".join(b)
    m = re.search(r"^MemTotal:\s+(\d+) kB$", txt, re.M)
    return ("i7-8565U" in txt and re.search(r"^Virtualization:\s+VT-x$", txt, re.M) is not None and m is not None
            and int(m.group(1)) == 7865524 and "%.2f" % (int(m.group(1)) / 1048576.0) == "7.50")


def dmi(lines):
    out = {}
    for ln in block(lines, "DMI"):
        k, _s, v = ln.partition("=")
        out[k] = v
    return out


def dmi_holds(lines):
    """R10's claim: vendor HUAWEI, product WRT-WX9, firmware 1.15 of 04/30/2019."""
    d = dmi(lines)
    return (d.get("sys_vendor"), d.get("product_name"), d.get("bios_version"), d.get("bios_date")) == ("HUAWEI", "WRT-WX9", "1.15", "04/30/2019")


def _planted(replace=None, add_after=None, remove=()):
    """A copy of the listing's lines with lines replaced, inserted after a line or removed (1-based, as held); nothing is written to disk."""
    ls = list(_lines())
    for n, text in (replace or {}).items():
        ls[n - 1] = text
    for n, text in sorted((add_after or {}).items(), reverse=True):
        ls.insert(n, text)
    for n in sorted(remove, reverse=True):
        del ls[n - 1]
    return ls


def record_names_its_device(n, rec):
    """The device check the plan's A3 names: the record's quote holds the row's identity token, and the listing line it cites (as held, not as
    quoted) holds every name the hand table lists for the row. A record moved to a line of another device fails the second half."""
    try:
        line = _lines()[rec["line"] - 1]
    except IndexError:
        return False
    return IDENT[n] in rec["quote"] and rec["quote"] in line and all(x in line for x in NAMES[n])


class T1TheFamilyFile(unittest.TestCase):
    def test_the_listing_is_the_plans_bytes(self):
        self.assertEqual(_LISTING_BEFORE, LISTING_SHA256)
        self.assertEqual(len(_lines()), 66)
        self.assertEqual(sum(1 for ln in _lines() if ln.startswith("# ")), 0, "no line of the listing is a harness line")

    def test_the_file_is_a_pin_ten_rows_ten_grades_in_that_order(self):
        evs = _events()
        self.assertEqual([e["ev"] for e in evs], ["PIN"] + ["ROW"] * 10 + ["GRADE"] * 10)
        self.assertEqual(evs[0]["family"], FAM)
        self.assertEqual([e["id"] for e in evs if e["ev"] == "ROW"], IDS)
        self.assertEqual([e["row"] for e in evs if e["ev"] == "GRADE"], IDS)

    def test_the_pin_says_what_the_plan_rules(self):
        pin = _events()[0]
        self.assertEqual(pin["run_tree"], RUN)
        self.assertIn("NOT READ for this family: no kernel source was read for it", pin["read_detail"])
        self.assertIn("Every row is MEASURED from one filed host listing", pin["read_detail"])
        self.assertIn(LISTING, pin["read_detail"])
        self.assertIn(LISTING_SHA256, pin["read_detail"])
        self.assertIn("any cause named in a row is INFERRED", pin["read_detail"])
        self.assertIn("as its own installed Linux lists its hardware", pin["run_detail"])
        self.assertIn("not recorded and is not stated", pin["run_detail"])
        self.assertIn("as the running Linux lists it", pin["hole"])
        self.assertIn("NOT what the stick's boot sees", pin["hole"])
        self.assertIn("NOT what the finished box serves", pin["hole"])
        self.assertIn("a cause named in a row is INFERRED", pin["hole"])

    def test_every_row_is_measured_from_the_listing_line_the_plan_names(self):
        rows = _rows()
        for n in range(1, 11):
            r = rows["%s-R%d" % (FAM, n)]
            self.assertEqual(r["source"], {"kind": "MEASURED", "tree": RUN, "serial": LISTING, "line": SOURCE_LINE[n]}, n)
            self.assertEqual(r["provenance"], {"class": "HAND"}, n)
            self.assertIs(r["nondeterministic"], False, n)
            self.assertIsNone(r["check"], "the listing is not a boot serial; the join does not read it (row %d)" % n)

    def test_every_grade_is_the_builders_own_and_says_so(self):
        for n in range(1, 11):
            g = _grades()["%s-R%d" % (FAM, n)]
            self.assertEqual((g["grade"], g["against"], g["graded_by"], g["unreviewed"], g["strength"]),
                             ("CONFIRMED", AGAINST, "MODEL", True, None), n)
            self.assertEqual(g["head"], "sonnet-5-5", n)
            self.assertEqual(g["note"], GNOTE, n)

    def test_the_rows_state_the_figures_the_listing_holds(self):
        want = {1: ["8086:9ded", "00:14.0"], 2: ["15b7:5002", "02:00.0"], 3: ["nvme0n1", "WDC PC SN720 SDAPNTW-512G-1027", "476.9G", "non-rotating"],
                4: ["64"], 5: ["AT Translated Set 2 keyboard", "isa0060/serio0/input0", "not a USB device"],
                6: ["ELAN962C:00 04F3:30D0", "i2c-ELAN962C:00"], 7: ["8087:0aaa", "no stick and no USB keyboard"],
                8: ["8086:3ea0", "10de:1d10", "00:02.0", "01:00.0"], 9: ["i7-8565U", "VT-x", "7865524 kB"],
                10: ["HUAWEI", "WRT-WX9", "1.15", "04/30/2019"]}
        for n, needles in want.items():
            for needle in needles:
                self.assertIn(needle, _row(n)["prediction"], (n, needle))


class T2TheRecordsResolveAndNameTheirDevices(unittest.TestCase):
    def test_every_record_and_also_resolves_to_a_listing_line(self):
        seen = 0
        for rid, g in _grades().items():
            cites = [("record", g["record"])] + [("also[%d]" % k, a) for k, a in enumerate(g["also"])]
            for lab, c in cites:
                ok, msg = S.resolve_record(REPO, c)
                self.assertTrue(ok, "%s %s: %s" % (rid, lab, msg))
                self.assertEqual(c["path"], LISTING, "%s %s" % (rid, lab))
                text = _lines()[c["line"] - 1]
                self.assertFalse(J.is_harness_line(text), "%s %s cites a harness line: %r" % (rid, lab, text[:60]))
                self.assertIn(c["quote"], text)
                seen += 1
        self.assertGreaterEqual(seen, 10 + 10, "at least one record per grade")

    def test_each_grades_first_record_is_the_rows_own_source_line(self):
        for n in range(1, 11):
            rec = _grades()["%s-R%d" % (FAM, n)]["record"]
            self.assertEqual((rec["path"], rec["line"]), (LISTING, SOURCE_LINE[n]), n)

    def test_each_record_names_the_device_its_row_claims(self):
        for n in range(1, 11):
            rec = _grades()["%s-R%d" % (FAM, n)]["record"]
            self.assertTrue(record_names_its_device(n, rec), (n, rec))

    def test_the_specific_names_the_plan_orders(self):
        g = _grades()
        self.assertIn("WDC PC SN720 SDAPNTW-512G-1027", g["%s-R3" % FAM]["record"]["quote"])
        self.assertIn("AT Translated Set 2 keyboard", g["%s-R5" % FAM]["record"]["quote"])
        self.assertIn("8086:9ded", g["%s-R1" % FAM]["record"]["quote"])

    def test_the_family_file_passes_the_stores_validator_on_a_copy_of_its_own(self):
        d = tempfile.mkdtemp(prefix="ip8-")
        try:
            shutil.copy2(FAM_PATH, os.path.join(d, FAM_FILE))
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([str(p) for p in problems], [])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_whole_real_store_validates(self):
        problems = S.validate(S.load(STORE, REPO), git=True)
        self.assertEqual([str(p) for p in problems], [])


class T3TheModulesOwnParses(unittest.TestCase):
    def test_the_pci_block(self):
        ls = _lines()
        self.assertEqual(len(pci_functions(ls)), 21)
        self.assertTrue(one_usb_controller_holds(ls))
        self.assertTrue(nvme_controller_holds(ls))
        self.assertTrue(two_display_adapters_hold(ls))

    def test_the_disk(self):
        self.assertTrue(disk_holds(_lines()))
        self.assertEqual([d[0] for d in disks(_lines())], ["zram0", "nvme0n1"])

    def test_the_firmware_value(self):
        self.assertTrue(firmware_holds(_lines()))
        self.assertEqual(_lines()[55], "64")

    def test_the_keyboard_and_the_pointing_device(self):
        ls = _lines()
        self.assertTrue(builtin_keyboard_holds(ls))
        self.assertTrue(one_i2c_device_holds(ls))
        self.assertEqual(len(input_devices(ls)), 13)

    def test_the_usb_devices(self):
        ls = _lines()
        self.assertTrue(usb_attached_holds(ls))
        self.assertEqual(len(usb_devices(ls)), 3)

    def test_the_processor_memory_and_identity(self):
        ls = _lines()
        self.assertTrue(cpu_mem_holds(ls))
        self.assertTrue(dmi_holds(ls))
        self.assertEqual(dmi(ls).get("board_name"), "WRT-WX9-PCB")


class T4ThePlants(unittest.TestCase):
    def _write(self, d, events):
        with open(os.path.join(d, FAM_FILE), "w", encoding="utf-8") as fh:
            for e in events:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    def test_a_record_moved_to_a_line_of_another_device_is_refused_by_the_device_check(self):
        # the plant is built so that the STORE accepts it (the quote is on the line it names) and only the device check can refuse it
        evs = _events()
        d = tempfile.mkdtemp(prefix="ip8-plant-")
        try:
            self._write(d, evs)      # the green control
            self.assertEqual([str(p) for p in S.validate(S.Store(d, REPO).load(), git=False)], [])
            self.assertTrue(record_names_its_device(3, _grades()["%s-R3" % FAM]["record"]))
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R3" % FAM)
            g["record"] = {"path": LISTING, "line": 28, "quote": "zram0"}      # the other disk-type line
            self._write(d, planted)
            self.assertEqual([str(p) for p in S.validate(S.Store(d, REPO).load(), git=False)], [], "the store accepts it: it resolves")
            self.assertFalse(record_names_its_device(3, g["record"]), "the device check refuses it")
            # and the same for R5 moved to the Power Button line, R1 moved to the NVMe line
            self.assertFalse(record_names_its_device(5, {"path": LISTING, "line": 33, "quote": 'Name="Power Button"'}))
            self.assertFalse(record_names_its_device(1, {"path": LISTING, "line": 24, "quote": "[15b7:5002]"}))
            # a record whose line is right but whose quote is another device's token is refused too
            self.assertFalse(record_names_its_device(3, {"path": LISTING, "line": 29, "quote": "476.9G"}))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_quote_not_on_its_line_is_refused_by_the_store(self):
        evs = _events()
        d = tempfile.mkdtemp(prefix="ip8-plant-")
        try:
            self._write(d, evs)
            self.assertEqual([str(p) for p in S.validate(S.Store(d, REPO).load(), git=False)], [])
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R3" % FAM)
            g["record"]["quote"] = "a quote the line does not hold"
            self._write(d, planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-RESOLVES"], [str(p) for p in problems])
            # the line moved while the quote stays: the store refuses that too
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R3" % FAM)
            g["record"]["line"] = 28
            self._write(d, planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-RESOLVES"], [str(p) for p in problems])
            # a record on a line past the end of the listing
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R2" % FAM)
            g["record"]["line"] = 67
            self._write(d, planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-RESOLVES"], [str(p) for p in problems])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_listing_parses_read_false_when_the_listing_is_planted(self):
        ls = _lines()
        usb_line = "00:14.1 USB controller [0c03]: Intel Corporation Planted xHCI [8086:9dee] (rev 30)"
        self.assertTrue(one_usb_controller_holds(ls))
        self.assertFalse(one_usb_controller_holds(_planted(add_after={9: usb_line})))
        gpu_line = "01:00.1 VGA compatible controller [0300]: Planted Corporation Planted GPU [1234:5678]"
        self.assertTrue(two_display_adapters_hold(ls))
        self.assertFalse(two_display_adapters_hold(_planted(add_after={23: gpu_line})))
        self.assertFalse(two_display_adapters_hold(_planted(remove=[23])))
        # a USB keyboard line among the lsusb devices, and a second non-hub device
        self.assertTrue(usb_attached_holds(ls))
        kb = "Bus 001 Device 003: ID 046d:c31c Logitech, Inc. Keyboard K120"
        self.assertFalse(usb_attached_holds(_planted(add_after={65: kb})))
        self.assertFalse(usb_attached_holds(_planted(replace={65: kb})))
        # the built-in keyboard on a usb phys path, and the keyboard name absent
        self.assertTrue(builtin_keyboard_holds(ls))
        self.assertFalse(builtin_keyboard_holds(_planted(replace={35: 'N: Name="AT Translated Set 2 keyboard"\tP: Phys=usb-0000:00:14.0-1/input0'})))
        self.assertFalse(builtin_keyboard_holds(_planted(replace={35: 'N: Name="Some other keyboard"\tP: Phys=isa0060/serio0/input0'})))
        # the touchpad on another device name
        self.assertTrue(one_i2c_device_holds(ls))
        self.assertFalse(one_i2c_device_holds(_planted(replace={37: 'N: Name="ELAN962C:00 04F3:30D0 Touchpad"\tP: Phys=usb-0000:00:14.0-2/input0'})))
        # the disk: a rotating disk, a SATA transport, a second disk with a transport
        self.assertTrue(disk_holds(ls))
        self.assertFalse(disk_holds(_planted(replace={29: ls[28][:-4] + "   1  0"})))
        self.assertFalse(disk_holds(_planted(replace={29: ls[28].replace("nvme   ", "sata   ")})))
        # the firmware value, the memory figure, the identity
        self.assertTrue(firmware_holds(ls))
        self.assertFalse(firmware_holds(_planted(replace={56: "32"})))
        self.assertTrue(cpu_mem_holds(ls))
        self.assertFalse(cpu_mem_holds(_planted(replace={61: "MemTotal:        7865523 kB"})))
        self.assertTrue(dmi_holds(ls))
        self.assertFalse(dmi_holds(_planted(replace={51: "bios_version=1.16"})))

    def test_the_nvme_controller_row_reads_false_when_its_function_is_removed(self):
        self.assertTrue(nvme_controller_holds(_lines()))
        self.assertFalse(nvme_controller_holds(_planted(remove=[24])))


class T5TheReadmeAndTheFilesAreIntact(unittest.TestCase):
    def test_the_readme_names_the_file_with_its_row_count(self):
        with open(os.path.join(STORE, "README.md"), encoding="utf-8") as fh:
            text = fh.read()
        rows = [ln for ln in text.split("\n") if ln.startswith("| " + FAM_FILE + " |")]
        self.assertEqual(len(rows), 1)
        cells = [c.strip() for c in rows[0].strip("|").split("|")]
        self.assertEqual(cells[1], FAM)
        self.assertEqual(cells[2], "%d (MEASURED %d)" % (len(_rows()), len(_rows())))
        self.assertEqual(cells[4], AGAINST)

    def test_zz_this_module_wrote_nothing(self):
        self.assertEqual(_sha256(FAM_PATH), _REAL_BEFORE)
        self.assertEqual(_sha256(LISTING_PATH), LISTING_SHA256)


if __name__ == "__main__":
    unittest.main()
