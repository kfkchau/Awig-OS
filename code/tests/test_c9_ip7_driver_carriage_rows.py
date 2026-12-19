# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an append-only file of graded expectation rows about what a stock Linux kernel does to carry a USB device once the
# controller's driver binds, each row measured from a line of a kept boot serial of the finished box, and a read-only join that checks
# the rows against those serials). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP7 — THE DRIVER CARRIAGE IS RECORDED AS MEASURED ROWS FROM THE P3l BOOTS
(planning/exec/C9-IP7-THE-DRIVER-CARRIAGE-IS-RECORDED-AS-MEASURED-ROWS-FROM-THE-P3L-BOOTS.md, sha256
da748970cea71d2addb9cb74f790670f774c9321db8d986f62f4d166ced531d4; archi :7010, mtr :7008 and :7011).

HOST ONLY. No boot, no src, no qemu, no ssh. The family LX68-DRV (planning/contracts/linux-6.8-driver-carriage.jsonl: one PIN, ten MEASURED
rows R1-R10, ten grades CONFIRMED against the record set C9-P3l) is read here AS FOUND; this module is SIZE-INDEPENDENT: it copies no store
total, no other family's row id and no other file's grade count. Every expectation is written by hand below (rule 16: a check that reads its
own answer cannot fail), and each plant was run once on the real tool (the evidence folder's plants.py) before it was written here.

  T1  the family file: a PIN, ten rows R1-R10, ten grades, every field the plan's F2 names (graded_by MODEL, unreviewed, strength null, the
      IP6b note), the shape of the checks the plan's F1 rules (line_present R1 R2 R3 R5 R7, order R4 R8, null R6 R9 R10).
  T2  every record and every `also` resolves to a boot line (never a line beginning with a hash and a space) of one of the five kept serials,
      by the store's own record rule; the whole family file passes the store's validator on a copy of its own.
  T3  the join's table over each of the four kept C9-P3l serials: each checked row reads OK on its own boot and AWAITED-NOT-SERVED on a boot that
      never exercised it; the three null rows read UNJOINED. Each checked row, with its matched line(s) removed, reads MISMATCH, and the two
      `order` rows also read MISMATCH with the two lines swapped.
  T4  the module's own parses: R6 (the sector line: 512 bytes, the first ten bytes the text GOVOS-P3H3, the sha256 the scratch box also read),
      R9 (the kernel's last count of line 11 equals the box's received, injected and handled counts, at both positive boots, and the key press
      and release cost exactly 2), R10 (both controls read 0 0 0 and the stick control's init reports its node NOT found).
  T5  three plants, each red beside a green control: a record moved to a harness line is refused by the store; a serial with the key-up event
      removed reads MISMATCH on R8; a serial whose report line is 25/25/24 fails the equality R9 states.
  T6  the README names the file with its row count; the family file is unchanged by this module.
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
FAM = "LX68-DRV"
FAM_FILE = "linux-6.8-driver-carriage.jsonl"
FAM_PATH = os.path.join(STORE, FAM_FILE)
P3L = ("planning/evidence/C9-P3l-THE-STOCK-KERNEL-BINDS-THE-CONTROLLERS-DRIVER-ON-THE-FINISHED-BOX-AND-THE-INTERRUPT-CARRIES-A-KEY-AND-THE-"
       "STICKS-FIRST-SECTOR/")
SERIALS = {"kbd": P3L + "S-kbd.txt", "stick": P3L + "S-stick.txt", "kbdc": P3L + "S-kbd-control.txt", "stickc": P3L + "S-stick-control.txt"}
SCRATCH_BOX = "planning/evidence/C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME/raw-c-a5-q6-serial.txt"
ALLOWED_PATHS = set(SERIALS.values()) | {SCRATCH_BOX}
IDS = ["%s-R%d" % (FAM, n) for n in range(1, 11)]

# the plan's F1, written by hand: the kind of check each row carries (None = null)
CHECK_KIND = {1: "line_present", 2: "line_present", 3: "line_present", 4: "order", 5: "line_present", 6: None, 7: "line_present", 8: "order",
              9: None, 10: None}
# the boot each row is read from, and the line the row's `source` names
SOURCE = {1: ("stick", 419), 2: ("stick", 439), 3: ("stick", 445), 4: ("stick", 449), 5: ("stick", 458), 6: ("stick", 459), 7: ("kbd", 444),
          8: ("kbd", 464), 9: ("kbd", 474), 10: ("kbdc", 511)}
# the line(s) a checked row matches in its own boot (hand-listed from the A0 census): a plant removes exactly these
MATCHED = {1: [419], 2: [439], 3: [445], 4: [449, 450], 5: [458], 7: [444], 8: [464, 467]}
GNOTE = ("graded against the row's own record at the append and nothing more (C9-IP6b F1): the quote resolves at the line named, by the "
         "store's record rule; no re-boot was made")

_REAL_BEFORE = hashlib.sha256(open(FAM_PATH, "rb").read()).hexdigest() if os.path.isfile(FAM_PATH) else None


def _lines(rel):
    with open(os.path.join(REPO, rel), "rb") as fh:
        ls = fh.read().decode("utf-8", errors="replace").split("\n")
    if ls and ls[-1] == "":
        ls.pop()
    return ls


def _serial(key):
    return J.read_serial(os.path.join(REPO, SERIALS[key]))


def _planted(key, remove=(), swap=None, replace=None):
    """A Serial built from the kept one with lines removed, swapped or replaced (1-based, as held); nothing is written to disk."""
    ls = list(_lines(SERIALS[key]))
    if replace:
        for n, text in replace.items():
            ls[n - 1] = text
    if swap:
        a, b = swap
        ls[a - 1], ls[b - 1] = ls[b - 1], ls[a - 1]
    for n in sorted(remove, reverse=True):
        del ls[n - 1]
    return J.Serial("planted:" + key, ls, "")


def _events():
    with open(FAM_PATH, encoding="utf-8") as fh:
        return [json.loads(ln) for ln in fh.read().split("\n") if ln.strip()]


def _rows():
    return {e["id"]: e for e in _events() if e["ev"] == "ROW"}


def _grades():
    return {e["row"]: e for e in _events() if e["ev"] == "GRADE"}


def _row(n):
    return _rows()["%s-R%d" % (FAM, n)]


def _status(row, serial):
    return J.evaluate(row, serial)


# ---- the module's own parses (they share no code with the join) ---------------------------------------------------------------------------
SECTOR = re.compile(r"^GCON: 3-SECTOR /dev/sda read=(\d+) first32=([0-9a-f]{64}) sha256=([0-9a-f]{64})$")
KERNEL_IRQ11 = re.compile(r"^GCON: H3-IRQ\| 11: +(\d+) +XT-PIC +xhci-hcd:usb1$")
BOX_IRQ_DEV = re.compile(r"^BOX-IRQ-DEV: line=11 host-received=(\d+) injected=(\d+) handled=(\d+)$")


def sector_line(lines):
    for ln in lines:
        m = SECTOR.match(ln)
        if m:
            return int(m.group(1)), m.group(2), m.group(3)
    return None


def sector_holds(lines):
    """R6's claim: 512 bytes read, the first ten bytes the text GOVOS-P3H3."""
    s = sector_line(lines)
    return bool(s) and s[0] == 512 and bytes.fromhex(s[1])[:10] == b"GOVOS-P3H3"


def kernel_counts(lines):
    return [int(m.group(1)) for m in (KERNEL_IRQ11.match(ln) for ln in lines) if m]


def box_counts(lines):
    for ln in lines:
        m = BOX_IRQ_DEV.match(ln)
        if m:
            return tuple(int(x) for x in m.groups())
    return None


def equality_holds(lines):
    """R9's claim: the kernel's last count of line 11 equals the box's received, injected and handled counts."""
    k, b = kernel_counts(lines), box_counts(lines)
    return bool(k) and b is not None and b[0] == b[1] == b[2] == k[-1]


def idle_holds(lines, absent_node):
    """R10's claim: the box's counts read 0 0 0 and the init reports its device node NOT found within 8000 ms."""
    return box_counts(lines) == (0, 0, 0) and any(ln == "GCON: H3-WAIT %s NOT found within 8000 ms" % absent_node for ln in lines)


class T1TheFamilyFile(unittest.TestCase):
    def test_the_file_is_a_pin_ten_rows_ten_grades_in_that_order(self):
        evs = _events()
        self.assertEqual([e["ev"] for e in evs], ["PIN"] + ["ROW"] * 10 + ["GRADE"] * 10)
        self.assertEqual(evs[0]["family"], FAM)
        self.assertEqual([e["id"] for e in evs if e["ev"] == "ROW"], IDS)
        self.assertEqual([e["row"] for e in evs if e["ev"] == "GRADE"], IDS)

    def test_the_pin_says_what_the_plan_rules(self):
        pin = _events()[0]
        self.assertEqual(pin["run_tree"], "ubuntu-6.8.0-134-lab")
        self.assertIn("NOT READ for this family: no kernel source was read for it", pin["read_detail"])
        self.assertIn("Every row is MEASURED", pin["read_detail"])
        self.assertIn("any cause named in a row is INFERRED", pin["read_detail"])
        self.assertIn("evidence about the lab's machine only", pin["hole"])
        self.assertIn("WHOLE-BOOT totals", pin["hole"])
        self.assertIn("cause named in a row is INFERRED", pin["hole"])

    def test_every_row_is_measured_from_the_boot_it_is_read_from(self):
        rows = _rows()
        for n in range(1, 11):
            r = rows["%s-R%d" % (FAM, n)]
            key, line = SOURCE[n]
            self.assertEqual(r["source"], {"kind": "MEASURED", "tree": "ubuntu-6.8.0-134-lab", "serial": SERIALS[key], "line": line}, n)
            self.assertEqual(r["provenance"], {"class": "HAND"}, n)
            self.assertIs(r["nondeterministic"], False, n)

    def test_the_checks_have_the_shape_the_plan_rules(self):
        for n, kind in CHECK_KIND.items():
            chk = _row(n)["check"]
            if kind is None:
                self.assertIsNone(chk, n)
            else:
                self.assertEqual(chk["kind"], kind, n)
                self.assertNotIn("when", chk, "no guard: F1 invents nothing beyond the closed vocabulary (row %d)" % n)

    def test_every_grade_is_the_builders_own_and_says_so(self):
        for n in range(1, 11):
            g = _grades()["%s-R%d" % (FAM, n)]
            self.assertEqual((g["grade"], g["against"], g["graded_by"], g["unreviewed"], g["strength"]),
                             ("CONFIRMED", "C9-P3l", "MODEL", True, None), n)
            self.assertEqual(g["head"], "sonnet-5-5", n)
            self.assertEqual(g["note"], GNOTE, n)

    def test_the_two_figures_are_stated_as_whole_boot_totals(self):
        p = _row(9)["prediction"]
        for needle in ("25", "56", "WHOLE-BOOT totals"):
            self.assertIn(needle, p)


class T2TheRecordsResolveToBootLines(unittest.TestCase):
    def test_every_record_and_also_resolves_to_a_boot_line(self):
        seen = 0
        for rid, g in _grades().items():
            cites = [("record", g["record"])] + [("also[%d]" % k, a) for k, a in enumerate(g["also"])]
            for lab, c in cites:
                ok, msg = S.resolve_record(REPO, c)
                self.assertTrue(ok, "%s %s: %s" % (rid, lab, msg))
                self.assertIn(c["path"], ALLOWED_PATHS, "%s %s" % (rid, lab))
                text = _lines(c["path"])[c["line"] - 1]
                self.assertFalse(J.is_harness_line(text), "%s %s cites a harness line: %r" % (rid, lab, text[:60]))
                self.assertIn(c["quote"], text)
                seen += 1
        self.assertGreaterEqual(seen, 10 + 10, "at least one record per grade")

    def test_each_grades_first_record_is_the_rows_own_source_line(self):
        for n in range(1, 11):
            key, line = SOURCE[n]
            rec = _grades()["%s-R%d" % (FAM, n)]["record"]
            self.assertEqual((rec["path"], rec["line"]), (SERIALS[key], line), n)

    def test_the_family_file_passes_the_stores_validator_on_a_copy_of_its_own(self):
        d = tempfile.mkdtemp(prefix="ip7-")
        try:
            shutil.copy2(FAM_PATH, os.path.join(d, FAM_FILE))
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([str(p) for p in problems], [])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_whole_real_store_validates(self):
        problems = S.validate(S.load(STORE, REPO), git=True)
        self.assertEqual([str(p) for p in problems], [])


class T3TheJoinTable(unittest.TestCase):
    def _table(self, key):
        folds = [f for f in S.fold(S.load(STORE, REPO)) if f["family"] == FAM]
        joined = J.join(_serial(key), folds, [FAM])
        return {f["id"]: r for f, r in joined}

    def test_each_checked_row_is_ok_on_its_own_boot(self):
        for n, kind in CHECK_KIND.items():
            if kind is None:
                continue
            key, _line = SOURCE[n]
            r = _status(_row(n), _serial(key))
            self.assertEqual(r["status"], "OK", "row %d on %s: %s" % (n, key, r["detail"]))
            self.assertEqual(r["serial_line"], MATCHED[n][0], n)

    def test_the_table_over_the_stick_boot(self):
        t = self._table("stick")
        got = {i: t[i]["status"] if t[i]["status"] != "MISMATCH" else t[i]["kind"] for i in IDS}
        want = dict.fromkeys(IDS, "UNJOINED")
        for n in (1, 2, 3, 4, 5):
            want["%s-R%d" % (FAM, n)] = "OK"
        for n in (7, 8):
            want["%s-R%d" % (FAM, n)] = "AWAITED-NOT-SERVED"
        self.assertEqual(got, want)

    def test_the_table_over_the_keyboard_boot(self):
        t = self._table("kbd")
        got = {i: t[i]["status"] if t[i]["status"] != "MISMATCH" else t[i]["kind"] for i in IDS}
        want = dict.fromkeys(IDS, "UNJOINED")
        for n in (1, 7, 8):
            want["%s-R%d" % (FAM, n)] = "OK"
        for n in (2, 3, 4, 5):
            want["%s-R%d" % (FAM, n)] = "AWAITED-NOT-SERVED"
        self.assertEqual(got, want)

    def test_the_two_control_boots_read_the_controller_row_ok_and_every_device_row_awaited(self):
        for key in ("kbdc", "stickc"):
            t = self._table(key)
            got = {i: t[i]["status"] if t[i]["status"] != "MISMATCH" else t[i]["kind"] for i in IDS}
            want = dict.fromkeys(IDS, "UNJOINED")
            want["%s-R1" % FAM] = "OK"
            for n in (2, 3, 4, 5, 7, 8):
                want["%s-R%d" % (FAM, n)] = "AWAITED-NOT-SERVED"
            self.assertEqual(got, want, key)

    def test_each_checked_row_with_its_matched_line_removed_is_a_mismatch(self):
        for n, lines in MATCHED.items():
            key, _line = SOURCE[n]
            green = _status(_row(n), _planted(key))
            self.assertEqual(green["status"], "OK", "control %d" % n)
            red = _status(_row(n), _planted(key, remove=lines))
            self.assertEqual((red["status"], red["kind"]), ("MISMATCH", "AWAITED-NOT-SERVED"), "plant %d" % n)
            if len(lines) == 2:     # an order row also fails with only one of its two lines gone
                for one in lines:
                    r1 = _status(_row(n), _planted(key, remove=[one]))
                    self.assertEqual(r1["status"], "MISMATCH", "plant %d without line %d" % (n, one))

    def test_the_two_order_rows_are_a_mismatch_with_their_two_lines_swapped(self):
        for n in (4, 8):
            key, _line = SOURCE[n]
            a, b = MATCHED[n]
            red = _status(_row(n), _planted(key, swap=(a, b)))
            self.assertEqual((red["status"], red["kind"]), ("MISMATCH", "OUT-OF-BOUND"), n)

    def test_the_regexes_do_not_match_a_neighbouring_event(self):
        # R8's key-up regex must not match the key-down line, nor the scancode or sync events
        r = _row(8)["check"]
        rb = re.compile(r["regex_b"])
        lines = _lines(SERIALS["kbd"])
        self.assertIsNone(rb.search(lines[464 - 1]))
        for n in (463, 465, 466, 468):
            self.assertIsNone(rb.search(lines[n - 1]), n)
        self.assertIsNotNone(rb.search(lines[467 - 1]))


class T4TheModulesOwnParses(unittest.TestCase):
    def test_r6_the_first_sector(self):
        stick = _lines(SERIALS["stick"])
        self.assertTrue(sector_holds(stick))
        n, first32, sha = sector_line(stick)
        self.assertEqual(bytes.fromhex(first32), b"GOVOS-P3H3-STICK-SECTOR0" + b"\x00" * 8)
        self.assertIn(sha, _row(6)["prediction"])
        self.assertIn(first32, _row(6)["prediction"])
        scratch = sector_line(_lines(SCRATCH_BOX))
        self.assertEqual(scratch, (512, first32, sha), "the scratch box read the same bytes")
        # plants: 511 bytes read, other leading text
        self.assertFalse(sector_holds([stick[458].replace("read=512", "read=511")]))
        self.assertFalse(sector_holds([stick[458].replace("474f564f532d50334833", "474f564f532d50334834")]))

    def test_r9_the_kernels_count_equals_the_boxs_at_both_positive_boots(self):
        kbd, stick = _lines(SERIALS["kbd"]), _lines(SERIALS["stick"])
        self.assertEqual(kernel_counts(kbd), [23, 25])
        self.assertEqual(box_counts(kbd), (25, 25, 25))
        self.assertEqual(kernel_counts(kbd)[1] - kernel_counts(kbd)[0], 2, "the press and the release cost exactly 2")
        self.assertEqual(kernel_counts(stick), [56])
        self.assertEqual(box_counts(stick), (56, 56, 56))
        self.assertTrue(equality_holds(kbd))
        self.assertTrue(equality_holds(stick))
        p = _row(9)["prediction"]
        for needle in ("25 at line 474", "23 at line 459", "host-received=25 injected=25 handled=25", "56 at line 464", "56 56 56"):
            self.assertIn(needle, p)

    def test_r10_both_controls_are_idle(self):
        kc, sc = _lines(SERIALS["kbdc"]), _lines(SERIALS["stickc"])
        self.assertEqual(box_counts(kc), (0, 0, 0))
        self.assertEqual(box_counts(sc), (0, 0, 0))
        self.assertTrue(idle_holds(kc, "/dev/input/event0"))
        self.assertTrue(idle_holds(sc, "/dev/sda"))
        # the check discriminates: the two positive boots are not idle
        self.assertFalse(idle_holds(_lines(SERIALS["kbd"]), "/dev/input/event0"))
        self.assertFalse(idle_holds(_lines(SERIALS["stick"]), "/dev/sda"))
        # plants: a control whose box saw one interrupt, a control whose init found its node
        self.assertFalse(idle_holds([ln.replace("host-received=0", "host-received=1") for ln in sc], "/dev/sda"))
        self.assertFalse(idle_holds([ln for ln in sc if "NOT found" not in ln], "/dev/sda"))

    def test_the_controller_is_bound_in_both_controls(self):
        for key in ("kbdc", "stickc"):
            n = sum(1 for ln in _lines(SERIALS[key]) if "xhci_hcd 0000:00:04.0: new USB bus registered, assigned bus number" in ln)
            self.assertEqual(n, 2, key)


class T5ThreePlants(unittest.TestCase):
    def test_a_record_moved_to_a_harness_line_is_refused_by_the_store(self):
        evs = _events()
        harness = _lines(SERIALS["stick"])[0]
        self.assertTrue(J.is_harness_line(harness))
        d = tempfile.mkdtemp(prefix="ip7-plant-")
        try:
            def write(events):
                with open(os.path.join(d, FAM_FILE), "w", encoding="utf-8") as fh:
                    for e in events:
                        fh.write(json.dumps(e, ensure_ascii=False) + "\n")

            write(evs)       # the green control
            self.assertEqual([str(p) for p in S.validate(S.Store(d, REPO).load(), git=False)], [])
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R1" % FAM)
            g["record"] = {"path": SERIALS["stick"], "line": 1, "quote": "boot stick"}
            write(planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-ON-HARNESS-LINE"], [str(p) for p in problems])
            # and the same cite moved onto an `also`
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R2" % FAM)
            g["also"][0] = {"path": SERIALS["stick"], "line": 1, "quote": "boot stick"}
            write(planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-ON-HARNESS-LINE"], [str(p) for p in problems])
            # a quote the line does not contain is refused too
            planted = copy.deepcopy(evs)
            g = next(e for e in planted if e["ev"] == "GRADE" and e["row"] == "%s-R3" % FAM)
            g["record"]["quote"] = "a quote the line does not hold"
            write(planted)
            problems = S.validate(S.Store(d, REPO).load(), git=False)
            self.assertEqual([p.rule for p in problems], ["RECORD-RESOLVES"], [str(p) for p in problems])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a_serial_with_the_key_up_event_removed_reads_mismatch_on_r8(self):
        green = _status(_row(8), _planted("kbd"))
        self.assertEqual(green["status"], "OK")
        red = _status(_row(8), _planted("kbd", remove=[467]))
        self.assertEqual((red["status"], red["kind"]), ("MISMATCH", "AWAITED-NOT-SERVED"))
        self.assertIn("value=0", red["detail"])

    def test_a_report_line_of_25_25_24_fails_the_equality_r9_states(self):
        kbd = _lines(SERIALS["kbd"])
        self.assertTrue(equality_holds(kbd))
        i = next(k for k, ln in enumerate(kbd) if BOX_IRQ_DEV.match(ln))
        self.assertEqual(kbd[i], "BOX-IRQ-DEV: line=11 host-received=25 injected=25 handled=25")
        planted = list(kbd)
        planted[i] = "BOX-IRQ-DEV: line=11 host-received=25 injected=25 handled=24"
        self.assertEqual(box_counts(planted), (25, 25, 24))
        self.assertFalse(equality_holds(planted))
        # the kernel's side planted instead: the last count 26
        j = max(k for k, ln in enumerate(kbd) if KERNEL_IRQ11.match(ln))
        planted2 = list(kbd)
        planted2[j] = planted2[j].replace("25", "26")
        self.assertFalse(equality_holds(planted2))


class T6TheReadmeAndTheFileAreIntact(unittest.TestCase):
    def test_the_readme_names_the_file_with_its_row_count(self):
        with open(os.path.join(STORE, "README.md"), encoding="utf-8") as fh:
            text = fh.read()
        rows = [ln for ln in text.split("\n") if ln.startswith("| " + FAM_FILE + " |")]
        self.assertEqual(len(rows), 1)
        cells = [c.strip() for c in rows[0].strip("|").split("|")]
        self.assertEqual(cells[1], FAM)
        self.assertEqual(cells[2], "%d (MEASURED %d)" % (len(_rows()), len(_rows())))
        self.assertEqual(cells[4], "C9-P3l")

    def test_zz_this_module_wrote_nothing_to_the_family_file(self):
        self.assertEqual(hashlib.sha256(open(FAM_PATH, "rb").read()).hexdigest(), _REAL_BEFORE)


if __name__ == "__main__":
    unittest.main()
