# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an append-only file of graded expectation rows about the owner's laptop as a machine, each row measured from one line of a
# filed listing of how the running Linux set the machine up: how each device's interrupt is delivered, which interrupt controller carries the
# legacy lines, and whether device memory access is translated by the chipset's translation units). NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-IP9 — THE LAPTOP'S INTERRUPT AND TRANSLATION FACTS ARE RECORDED AS MEASURED ROWS
(planning/exec/C9-IP9-THE-LAPTOPS-INTERRUPT-AND-TRANSLATION-FACTS-ARE-RECORDED-AS-MEASURED-ROWS.md, sha256
492b5a48ec3c7bedf8a904fc3fac0dc024cc0c5d85c7c4c08b94040845eb2a6a; archi :7029, mtr :7028 and :7030).

HOST ONLY. No boot, no src, no qemu, no ssh. The family LX68-LAPIRQ (planning/contracts/linux-6.8-laptop-interrupts.jsonl: one PIN, eight MEASURED
rows R1-R8, eight grades CONFIRMED against the record set C9-IP9-listing) is read here AS FOUND; this module is SIZE-INDEPENDENT: it copies no
store total, no other family's row id and no other file's grade count. Every expectation is written by hand below (rule 16: a check that reads
its own answer cannot fail), and each plant was run once on the real tool (the evidence folder's plants.py) before it was written here.

  T1  the family file: a PIN, eight rows R1-R8, eight grades, every field the plan's F1 and F2 name (graded_by MODEL, unreviewed, strength null,
      the IP6b note, every check null, the PIN's wording: no kernel source read, every row MEASURED from a host listing, how the running Linux
      set the machine up and not the firmware's state before Linux, not the box's and not the stick's view); the listing is the plan's bytes.
  T2  every record and every `also` resolves to a listing line by the store's own record rule and is not a harness line; each row's record
      names the device the row claims (the hand table NAMES: R1 holds xhci_hcd and 00:14.0, R3 holds nvme0q8, R7 holds dmar0, R8 holds DMA-FQ).
  T3  the module's own parses of the listing, which share no code with the store: the xHCI's one MSI line and its eight vectors, the NVMe's nine
      MSI-X lines and nine vectors, the keyboard controller's IO-APIC line, the touchpad's GPIO line, the eight IO-APIC lines and no 8259 name,
      the two translation units with their three interrupts and the version, the fifteen groups of one type and the two group numbers.
  T4  the plants, each red beside a green control: a record moved to a line of another device (accepted by the store, refused by the device
      check); a quote not on its line (refused by the store); and the listing parses planted (a second xHCI line, an 8259 name on a legacy
      line, a third translation unit, a changed group type, a group number changed) each read false beside the true control.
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
FAM = "LX68-LAPIRQ"
FAM_FILE = "linux-6.8-laptop-interrupts.jsonl"
FAM_PATH = os.path.join(STORE, FAM_FILE)
LISTING = "planning/evidence/C9-IP9-THE-LAPTOPS-INTERRUPT-AND-TRANSLATION-FACTS-ARE-RECORDED-AS-MEASURED-ROWS/host-listing-2026-10-11.txt"
LISTING_PATH = os.path.join(REPO, LISTING)
LISTING_SHA256 = "c41c900ce93a5d58fd262425d5b884bda15724dbe3abab28087f4a4d93fe31e0"
RUN = "owner-laptop-huawei-wrt-wx9-installed-linux"
AGAINST = "C9-IP9-listing"
N = 8
IDS = ["%s-R%d" % (FAM, n) for n in range(1, N + 1)]
GNOTE = ("graded against the row's own record at the append and nothing more (C9-IP6b F1): the quote resolves at the line named, by the "
         "store's record rule; the listing was not re-taken")

# the plan's section 1, written by hand: the listing line each row's `source` names, the identity token its record's quote must hold, and the
# substrings its source line must hold (the device the row claims by name)
SOURCE_LINE = {1: 17, 2: 54, 3: 27, 4: 4, 5: 18, 6: 4, 7: 58, 8: 63}
IDENT = {1: "xhci_hcd", 2: "0000:00:14.0 8", 3: "nvme0q8", 4: "i8042", 5: "ELAN962C:00", 6: "IR-IO-APIC", 7: "dmar0", 8: "DMA-FQ"}
NAMES = {1: ["xhci_hcd", "00:14.0"], 2: ["0000:00:14.0"], 3: ["nvme0q8", "02:00.0"], 4: ["i8042", "IR-IO-APIC"], 5: ["ELAN962C:00", "intel-gpio"],
         6: ["IR-IO-APIC"], 7: ["dmar0"], 8: ["DMA-FQ"]}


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


IRQ = re.compile(r"^(\d+): (\S+) (\S+) (.+)$")


def irq_lines(lines):
    """[(irq, controller, hwirq-and-trigger, handler names)] of the numbered lines of the /proc/interrupts block."""
    out = []
    for ln in block(lines, "/proc/interrupts"):
        m = IRQ.match(ln)
        if m:
            out.append((int(m.group(1)), m.group(2), m.group(3), m.group(4)))
    return out


def msi_counts(lines):
    """{function: number of msi_irqs entries} of the msi block."""
    out = {}
    for ln in block(lines, "MSI vectors"):
        m = re.match(r"^(\S+) (\d+)$", ln)
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


def xhci_msi_holds(lines):
    """R1 and R2's claim: exactly one interrupt line names 0000:00:14.0, IRQ 125, IR-PCI-MSI, 0-edge, handler xhci_hcd; eight vectors allocated."""
    f = [x for x in irq_lines(lines) if "0000:00:14.0" in x[1]]
    return f == [(125, "IR-PCI-MSI-0000:00:14.0", "0-edge", "xhci_hcd")] and msi_counts(lines).get("0000:00:14.0") == 8


def nvme_msix_holds(lines):
    """R3's claim: nine MSI-X lines of 0000:02:00.0, IRQ 134 to 142, vectors 0 to 8 in order, handlers nvme0q0 to nvme0q8; nine vectors allocated."""
    f = [x for x in irq_lines(lines) if "0000:02:00.0" in x[1]]
    want = [(134 + k, "IR-PCI-MSIX-0000:02:00.0", "%d-edge" % k, "nvme0q%d" % k) for k in range(9)]
    return f == want and msi_counts(lines).get("0000:02:00.0") == 9


def keyboard_irq_holds(lines):
    """R4's claim: IRQ 1 is IR-IO-APIC 1-edge with the handler i8042, and it is the only line with that handler."""
    f = [x for x in irq_lines(lines) if x[3] == "i8042"]
    return f == [(1, "IR-IO-APIC", "1-edge", "i8042")]


def touchpad_irq_holds(lines):
    """R5's claim: the ELAN962C:00 handler is on one line, IRQ 133, controller intel-gpio, input 35, with no IR- prefix."""
    f = [x for x in irq_lines(lines) if "ELAN962C:00" in x[3]]
    return f == [(133, "intel-gpio", "35", "ELAN962C:00")] and not f[0][1].startswith("IR-")


def legacy_lines_hold(lines):
    """R6's claim: the IR-IO-APIC lines are exactly IRQ 1, 8, 9, 14, 16, 17, 20, 23, and the string XT-PIC occurs on no line of the block."""
    ioapic = sorted(x[0] for x in irq_lines(lines) if x[1] == "IR-IO-APIC")
    return ioapic == [1, 8, 9, 14, 16, 17, 20, 23] and not any("XT-PIC" in ln for ln in block(lines, "/proc/interrupts"))


def translation_units_hold(lines):
    """R7's claim: /sys/class/iommu lists exactly dmar0 and dmar1; the DMAR-MSI lines are IRQ 120 dmar0-prq, 121 dmar0, 122 dmar1; dmar0's version 1:0."""
    units = block(lines, "/sys/class/iommu")
    dmar = [(x[0], x[3]) for x in irq_lines(lines) if x[1] == "DMAR-MSI"]
    ver = block(lines, "intel-iommu version")
    return units == ["dmar0", "dmar1"] and dmar == [(120, "dmar0-prq"), (121, "dmar0"), (122, "dmar1")] and ver == ["1:0"]


def iommu_groups_hold(lines):
    """R8's claim: fifteen groups, all of one type DMA-FQ; the function 0000:00:14.0 in group 5 and 0000:02:00.0 in group 14."""
    g = block(lines, "/sys/kernel/iommu_groups")
    f = dict(re.match(r"^(\S+) -> (\d+)$", x).groups() for x in block(lines, "the iommu group of each function"))
    return (len(g) == 2 and g[0].strip() == "15" and re.match(r"^\s*15 DMA-FQ$", g[1]) is not None
            and f == {"0000:00:14.0": "5", "0000:02:00.0": "14"})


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
        self.assertEqual(len(_lines()), 70)
        self.assertEqual(sum(1 for ln in _lines() if ln.startswith("# ")), 0, "no line of the listing is a harness line")

    def test_the_file_is_a_pin_eight_rows_eight_grades_in_that_order(self):
        evs = _events()
        self.assertEqual([e["ev"] for e in evs], ["PIN"] + ["ROW"] * N + ["GRADE"] * N)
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
        self.assertIn("as its own installed Linux set up its interrupt delivery", pin["run_detail"])
        self.assertIn("not recorded and is not stated", pin["run_detail"])
        self.assertIn("how the RUNNING Linux set the laptop up", pin["hole"])
        self.assertIn("NOT the firmware's state before Linux ran", pin["hole"])
        self.assertIn("NOT what the stick's boot sees", pin["hole"])
        self.assertIn("NOT what the finished box serves", pin["hole"])
        self.assertIn("a cause named in a row is INFERRED", pin["hole"])

    def test_every_row_is_measured_from_the_listing_line_the_plan_names(self):
        rows = _rows()
        for n in range(1, N + 1):
            r = rows["%s-R%d" % (FAM, n)]
            self.assertEqual(r["source"], {"kind": "MEASURED", "tree": RUN, "serial": LISTING, "line": SOURCE_LINE[n]}, n)
            self.assertEqual(r["provenance"], {"class": "HAND"}, n)
            self.assertIs(r["nondeterministic"], False, n)
            self.assertIsNone(r["check"], "the listing is not a boot serial; the join does not read it (row %d)" % n)

    def test_every_grade_is_the_builders_own_and_says_so(self):
        for n in range(1, N + 1):
            g = _grades()["%s-R%d" % (FAM, n)]
            self.assertEqual((g["grade"], g["against"], g["graded_by"], g["unreviewed"], g["strength"]),
                             ("CONFIRMED", AGAINST, "MODEL", True, None), n)
            self.assertEqual(g["head"], "sonnet-5-5", n)
            self.assertEqual(g["note"], GNOTE, n)

    def test_the_rows_state_the_figures_the_listing_holds(self):
        want = {1: ["IRQ 125", "IR-PCI-MSI-0000:00:14.0", "xhci_hcd", "neither an IO-APIC line nor a legacy line"],
                2: ["eight message-signalled vectors", "0000:00:14.0", "IRQ 125", "xhci_hcd"],
                3: ["0000:02:00.0", "MSI-X", "nine interrupts", "IRQ 134 to 142", "nvme0q0 to nvme0q8", "nine vectors"],
                4: ["IRQ 1", "IR-IO-APIC", "1-edge", "i8042"],
                5: ["IRQ 133", "intel-gpio", "input 35", "ELAN962C:00", "GPIO-pin interrupt"],
                6: ["eight lines", "IR-IO-APIC", "IRQ 1, 8, 9, 14, 16, 17, 20 and 23", "XT-PIC"],
                7: ["dmar0 and dmar1", "DMAR-MSI", "IRQ 120 dmar0-prq", "IRQ 121 dmar0", "IRQ 122 dmar1", "1:0"],
                8: ["fifteen IOMMU groups", "DMA-FQ", "0000:00:14.0 is in group 5", "0000:02:00.0 in group 14"]}
        for n, needles in want.items():
            for needle in needles:
                self.assertIn(needle, _row(n)["prediction"], (n, needle))

    def test_the_inferred_readings_are_labelled(self):
        # every row whose meaning rests on a name's form says INFERRED in its note
        for n in range(1, N + 1):
            self.assertIn("INFERRED", _row(n)["note"], n)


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
        self.assertGreaterEqual(seen, N + N, "at least one record per grade")

    def test_each_grades_first_record_is_the_rows_own_source_line(self):
        for n in range(1, N + 1):
            rec = _grades()["%s-R%d" % (FAM, n)]["record"]
            self.assertEqual((rec["path"], rec["line"]), (LISTING, SOURCE_LINE[n]), n)

    def test_each_record_names_the_device_its_row_claims(self):
        for n in range(1, N + 1):
            rec = _grades()["%s-R%d" % (FAM, n)]["record"]
            self.assertTrue(record_names_its_device(n, rec), (n, rec))

    def test_the_specific_names_the_plan_orders(self):
        g = _grades()
        self.assertIn("xhci_hcd", g["%s-R1" % FAM]["record"]["quote"])
        self.assertIn("0000:00:14.0", g["%s-R1" % FAM]["record"]["quote"])
        self.assertIn("nvme0q8", g["%s-R3" % FAM]["record"]["quote"])
        self.assertIn("dmar0", g["%s-R7" % FAM]["record"]["quote"])
        self.assertIn("DMA-FQ", g["%s-R8" % FAM]["record"]["quote"])

    def test_the_legacy_lines_row_cites_each_of_its_eight_lines(self):
        g = _grades()["%s-R6" % FAM]
        lines = sorted([g["record"]["line"]] + [a["line"] for a in g["also"]])
        self.assertEqual(lines, [4, 5, 6, 7, 8, 9, 10, 11])

    def test_the_family_file_passes_the_stores_validator_on_a_copy_of_its_own(self):
        d = tempfile.mkdtemp(prefix="ip9-")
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
    def test_the_interrupt_block(self):
        ls = _lines()
        self.assertEqual(len(irq_lines(ls)), 28)
        self.assertTrue(xhci_msi_holds(ls))
        self.assertTrue(nvme_msix_holds(ls))
        self.assertTrue(keyboard_irq_holds(ls))
        self.assertTrue(touchpad_irq_holds(ls))
        self.assertTrue(legacy_lines_hold(ls))

    def test_the_translation_units_and_the_groups(self):
        ls = _lines()
        self.assertTrue(translation_units_hold(ls))
        self.assertTrue(iommu_groups_hold(ls))

    def test_the_msi_counts(self):
        self.assertEqual(msi_counts(_lines()), {"0000:00:14.0": 8, "0000:02:00.0": 9})


class T4ThePlants(unittest.TestCase):
    def _write(self, d, events):
        with open(os.path.join(d, FAM_FILE), "w", encoding="utf-8") as fh:
            for e in events:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    def test_a_record_moved_to_a_line_of_another_device_is_refused_by_the_device_check(self):
        # the plant is built so that the STORE accepts it (the quote is on the line it names) and only the device check can refuse it
        evs = _events()
        d = tempfile.mkdtemp(prefix="ip9-plant-")
        try:
            self._write(d, evs)      # the green control
            self.assertEqual([str(p) for p in S.validate(S.Store(d, REPO).load(), git=False)], [])
            self.assertTrue(record_names_its_device(1, _grades()["%s-R1" % FAM]["record"]))
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R1" % FAM)
            g["record"] = {"path": LISTING, "line": 19, "quote": "nvme0q0"}      # the NVMe controller's first interrupt line
            self._write(d, planted)
            self.assertEqual([str(p) for p in S.validate(S.Store(d, REPO).load(), git=False)], [], "the store accepts it: it resolves")
            self.assertFalse(record_names_its_device(1, g["record"]), "the device check refuses it")
            # the same for R5 moved to the keyboard controller's line, R3 moved to the xHCI's line, R7 moved to the dmar1 line, R8 moved to a group-number line
            self.assertFalse(record_names_its_device(5, {"path": LISTING, "line": 4, "quote": "i8042"}))
            self.assertFalse(record_names_its_device(3, {"path": LISTING, "line": 17, "quote": "xhci_hcd"}))
            self.assertFalse(record_names_its_device(7, {"path": LISTING, "line": 59, "quote": "dmar1"}))
            self.assertFalse(record_names_its_device(8, {"path": LISTING, "line": 66, "quote": "0000:00:14.0 -> 5"}))
            # a record whose line is right but whose quote is another row's token is refused too
            self.assertFalse(record_names_its_device(1, {"path": LISTING, "line": 17, "quote": "125:"}))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_quote_not_on_its_line_is_refused_by_the_store(self):
        evs = _events()
        d = tempfile.mkdtemp(prefix="ip9-plant-")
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
            g["record"]["line"] = 26
            self._write(d, planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-RESOLVES"], [str(p) for p in problems])
            # a record on a line past the end of the listing
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R2" % FAM)
            g["record"]["line"] = 71
            self._write(d, planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-RESOLVES"], [str(p) for p in problems])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_listing_parses_read_false_when_the_listing_is_planted(self):
        ls = _lines()
        # a second interrupt line for the xHCI; the vector count changed
        self.assertTrue(xhci_msi_holds(ls))
        self.assertFalse(xhci_msi_holds(_planted(add_after={17: "126: IR-PCI-MSI-0000:00:14.0 1-edge xhci_hcd"})))
        self.assertFalse(xhci_msi_holds(_planted(replace={54: "0000:00:14.0 1"})))
        # the NVMe loses a queue line; the vector count changed
        self.assertTrue(nvme_msix_holds(ls))
        self.assertFalse(nvme_msix_holds(_planted(remove=[27])))
        self.assertFalse(nvme_msix_holds(_planted(replace={55: "0000:02:00.0 8"})))
        # the keyboard controller moved off the IO-APIC, and a second i8042 line
        self.assertTrue(keyboard_irq_holds(ls))
        self.assertFalse(keyboard_irq_holds(_planted(replace={4: "1: XT-PIC 1-edge i8042"})))
        self.assertFalse(keyboard_irq_holds(_planted(add_after={4: "12: IR-IO-APIC 12-edge i8042"})))
        # the touchpad behind a remapped controller
        self.assertTrue(touchpad_irq_holds(ls))
        self.assertFalse(touchpad_irq_holds(_planted(replace={18: "133: IR-intel-gpio 35 ELAN962C:00"})))
        self.assertFalse(touchpad_irq_holds(_planted(replace={18: "133: intel-gpio 36 ELAN962C:00"})))
        # a legacy line on the 8259, and a ninth IO-APIC line
        self.assertTrue(legacy_lines_hold(ls))
        self.assertFalse(legacy_lines_hold(_planted(replace={6: "9: XT-PIC 9-fasteoi acpi"})))
        self.assertFalse(legacy_lines_hold(_planted(add_after={11: "24: IR-IO-APIC 24-fasteoi planted"})))
        # a third translation unit, a changed version
        self.assertTrue(translation_units_hold(ls))
        self.assertFalse(translation_units_hold(_planted(add_after={59: "dmar2"})))
        self.assertFalse(translation_units_hold(_planted(replace={70: "1:1"})))
        self.assertFalse(translation_units_hold(_planted(replace={14: "122: DMAR-MSI 1-edge dmar2"})))
        # a changed group type, a changed count, a changed group number
        self.assertTrue(iommu_groups_hold(ls))
        self.assertFalse(iommu_groups_hold(_planted(replace={63: "     15 identity"})))
        self.assertFalse(iommu_groups_hold(_planted(replace={63: "     14 DMA-FQ"})))
        self.assertFalse(iommu_groups_hold(_planted(replace={66: "0000:00:14.0 -> 6"})))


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
