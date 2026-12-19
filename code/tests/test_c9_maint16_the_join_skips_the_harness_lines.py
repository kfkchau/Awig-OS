# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a read-only script that takes one boot's serial output and a folder of graded expectation rows about the
# hosted Linux, and prints where the two disagree). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-16 — THE JOIN MATCHES THE BOOT'S LINES AND NOT THE HARNESS'S OWN `# ` LINES
(planning/exec/C9-MAINT-16-THE-JOIN-READS-THE-BOOTS-SERIAL-NOT-THE-HARNESSS-OWN-COMMENT-LINES.md).

HOST ONLY. No boot, no src, no qemu, no ssh. A held serial carries, between the boot's own lines, the harness's progress
and summary lines, each beginning with a hash and a space; one of them (`# T+242 ... last=  GCON: ... sda: ... Attached
SCSI disk`) quotes two boot lines on ONE line and made LX6812-SD-R17 read MISMATCH over a serial whose boot lines are in
the row's order. Every expected value below is written BY HAND from the held serials and the A0 / A2 census of the plan
(rule 16: a check that reads its own answer cannot fail), and every check is run against clones of the tool that carry a
plant, which it must be red on.

  T1  the predicate: a line whose first two characters are `# ` is the harness's; `#x`, `#`, an indented `# ` and the
      boot's own forms are not.
  T2  the matching, on hand-typed serials: a harness line cannot satisfy a line_present, cannot defeat a line_absent,
      cannot stand in for either side of an order; a boot line that begins `#` without the space is still matched; the
      numbering is the file's (a harness line is counted, never matched); the count skips harness lines.
  T3  the held serials: the q6 serial reads LX6812-SD-R17 OK at the boot's lines 544 and 545 (the harness's line 53 is
      not the match); the five other rows the census flipped; every change the new reader makes against the old one over
      EVERY held serial has a harness line behind it; the late timer is still re-detected at line 187; the selftest is green.
  T4  the check can fail: the same scenario functions are red on a clone with the predicate removed and red on a clone whose
      predicate is too wide (any line that begins `#`).
"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
from contract import join as J  # noqa: E402
from contract import store as S  # noqa: E402

JOIN_PY = os.path.join(REPO, "tools", "contract", "join.py")
STORE = os.path.join(REPO, "planning/contracts")
EV = "planning/evidence/"
PJ = EV + "C9-P3j-THE-BOX-SERVES-AN-IDLE-WAIT-AS-GUEST-TIME/"
Q6 = PJ + "raw-c-a5-q6-serial.txt"
Q6_SHA = "7d44685ff0a4e520aa6a86a035bb0687da8521e034eeaa47e427c51d1d5e5d3a"
BASEFL = EV + "C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK/raw-basefl-serial.txt"

# BY HAND, from A2 of the plan: the (serial, row) pairs that read MISMATCH under the old reader and OK under the new one,
# each with the serial line of the first side of the row's order and the line of the other side.
FLIPS = (
    (PJ + "raw-c-a5-q6-serial.txt", "LX6812-SD-R17", 544, 545),
    (PJ + "raw-b-ii-q5-serial.txt", "LX6812-HID-R2", 467, 468),
    (PJ + "raw-c-a5-q5-serial.txt", "LX6812-HID-R2", 497, 498),
    (PJ + "raw-ii-q5-serial.txt", "LX6812-HID-R2", 462, 463),
    (PJ + "raw-dp-serial.txt", "LX6812-MEM-R17", 167, 169),
    (PJ + "raw-ii-final-serial.txt", "LX68-CLK-R1", 142, 201),
)


def _p(rel):
    return os.path.join(REPO, rel)


def _raw_lines(rel):
    """The held serial's lines, read here with no help from the tool (split on newline only, as grep -n numbers them)."""
    with open(_p(rel), "rb") as fh:
        t = fh.read().decode("utf-8", errors="replace").split("\n")
    if t and t[-1] == "":
        t.pop()
    return t


def _plant(old, new):
    """A clone of tools/contract/join.py with ONE textual change, loaded as a module of its own from a scratch file outside
    the repo (removed once loaded). The anchor is asserted to occur once, so a plant cannot silently be a no-op."""
    with open(JOIN_PY, encoding="utf-8") as fh:
        src = fh.read()
    assert src.count(old) == 1, "the plant's anchor must occur exactly once in join.py: %r" % old
    with tempfile.TemporaryDirectory(prefix="maint16-plant-") as d:
        path = os.path.join(d, "join_plant.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src.replace(old, new))
        # the clone does `from . import store` and falls back to `import store`: tools/contract is put on the path for it
        spec = importlib.util.spec_from_file_location("join_plant_%d" % len(new), path)
        mod = importlib.util.module_from_spec(spec)
        sys.path.insert(0, os.path.join(REPO, "tools", "contract"))
        try:
            spec.loader.exec_module(mod)
        finally:
            sys.path.pop(0)
    return mod


PRED = 'return ln[:2] == "# "'
OLD_READER = None   # the predicate removed: the tool as it was before this unit
WIDE_READER = None  # the predicate too wide: any line that begins `#`


def old_reader():
    global OLD_READER
    if OLD_READER is None:
        OLD_READER = _plant(PRED, "return False")
    return OLD_READER


def wide_reader():
    global WIDE_READER
    if WIDE_READER is None:
        WIDE_READER = _plant(PRED, 'return ln[:1] == "#"')
    return WIDE_READER


# ------------------------------------------------------------------------------------------ hand-typed serials

# the boot's lines are typed here with the harness's between them; every number below is counted by hand
BOOT_WITH_HARNESS = [
    "# boot syn: ended=marker elapsed=1.0 s",                                       # 1  harness
    "GCON: [    0.000100] first boot line",                                         # 2
    "# T+10 lines=2 bytes=40 last=  GCON: [    1.000000]  disk0:  GCON: H[    1.000100] disk0 attached",  # 3  harness, both sides on ONE line
    "GCON: [    1.000000]  disk0:",                                                  # 4  the boot's first side
    "GCON: H[    1.000100] disk0 attached",                                         # 5  the boot's second side
    "#tag a boot line that begins a hash with no space after it",                   # 6  the boot's
    "# FREE-BEFORE: total=1 used=1 free=0 avail=0",                                 # 7  harness
    "# ENDED=marker ELAPSED=1.0",                                                   # 8  harness
]


def _serial(lines=None):
    return J.Serial("syn.txt", list(BOOT_WITH_HARNESS if lines is None else lines))


def _chk(mod, check, lines=None):
    return mod.evaluate({"check": check}, mod.Serial("syn.txt", list(BOOT_WITH_HARNESS if lines is None else lines)))


# ------------------------------------------------------------------------------------------ the scenarios, one function each
# Each takes a join module and RAISES AssertionError when the module does not read as the plan says. The tests run them on the
# real tool; T4 runs them on the plants and demands the AssertionError.


def scen_present_not_satisfied_by_harness(mod):
    """A regex only a harness line carries is NOT present (the old reader said OK at line 10-style harness lines)."""
    r = _chk(mod, {"kind": "line_present", "regex": r"last=  GCON"})
    assert r["status"] == "MISMATCH" and r["kind"] == mod.KIND_AWAITED, r
    assert r["serial_line"] is None, r


def scen_absent_not_defeated_by_harness(mod):
    """A line_absent over a text only a harness line carries stays OK, with the allowed count of zero."""
    r = _chk(mod, {"kind": "line_absent", "regex": r"free=0 avail=0"})
    assert r["status"] == "OK", r


def scen_order_reads_the_boots_two_lines(mod):
    """The SD-R17 shape: both sides sit on a harness line (line 3) AND on the boot's own two lines (4, 5): the order is read
    from the boot's lines, 4 before 5, and the harness's line 3 is not either side."""
    r = _chk(mod, {"kind": "order", "regex_a": r"\]\s+disk0:", "regex_b": r"disk0 attached"})
    assert r["status"] == "OK", r
    assert r["serial_line"] == 4 and r["also"][0][0] == 5, r


def scen_hash_without_space_is_the_boots(mod):
    """A boot line that begins `#` with no space after it is matched, at its line 6."""
    r = _chk(mod, {"kind": "line_present", "regex": r"a boot line that begins a hash"})
    assert r["status"] == "OK" and r["serial_line"] == 6, r


def scen_numbering_is_the_files(mod):
    """The harness's lines are counted: the boot's first line is line 2, and the serial holds all 8 lines."""
    s = _serial_of(mod)
    assert len(s.lines) == 8, len(s.lines)
    r = mod.evaluate({"check": {"kind": "line_present", "regex": r"first boot line"}}, s)
    assert r["status"] == "OK" and r["serial_line"] == 2, r


def scen_count_skips_harness(mod):
    """`disk0` is on two boot lines (4, 5) and on the harness's line 3: the count is the boot's two."""
    s = _serial_of(mod)
    n = s.count_lines(re.compile(r"disk0"))
    assert n == 2, n
    r = mod.evaluate({"check": {"kind": "line_absent", "regex": r"disk0"}}, s)
    assert r["status"] == "MISMATCH" and "2 line(s) match, the first at line 4" in r["detail"], r


def scen_console_parse_is_the_boots(mod):
    """The stamped console list holds the boot's stamped GCON lines only, at their file lines 2 and 4 (line 5 carries an `H[`
    marker the stamp pattern does not take; line 3 is the harness's)."""
    s = _serial_of(mod)
    assert [c[0] for c in s.console] == [2, 4], s.console
    hit = s.first_stamped(re.compile(r"disk0"))
    assert hit is not None and hit[0] == 4, hit


def _serial_of(mod):
    return mod.Serial("syn.txt", list(BOOT_WITH_HARNESS))


# the ones a too-wide predicate must be red on are the ones that need a hash-no-space line
SCENARIOS = (scen_present_not_satisfied_by_harness, scen_absent_not_defeated_by_harness, scen_order_reads_the_boots_two_lines,
             scen_hash_without_space_is_the_boots, scen_numbering_is_the_files, scen_count_skips_harness,
             scen_console_parse_is_the_boots)
NEED_THE_PREDICATE = (scen_present_not_satisfied_by_harness, scen_absent_not_defeated_by_harness,
                      scen_order_reads_the_boots_two_lines, scen_count_skips_harness)
NEED_IT_NOT_TOO_WIDE = (scen_hash_without_space_is_the_boots,)


def real_scenario_q6(mod, store_folds):
    """SD-R17 over the held q6 serial reads OK at 544 before 545 (raises AssertionError when it does not)."""
    row = next(f for f in store_folds if f["id"] == "LX6812-SD-R17")
    r = mod.evaluate(row["row"], mod.read_serial(_p(Q6)))
    assert r["status"] == "OK", r
    assert r["serial_line"] == 544 and r["also"][0][0] == 545, r


# ------------------------------------------------------------------------------------------ the tests


class TestT1Predicate(unittest.TestCase):
    def test_what_a_harness_line_is(self):
        for ln in ("# T+242 lines=484", "# boot x", "# FREE-BEFORE: a", "# ENDED=marker", "#   Bus  0, device   0", "# "):
            self.assertTrue(J.is_harness_line(ln), ln)

    def test_what_it_is_not(self):
        for ln in ("", "#", "#x", "#tag", "#\tx", " # T+1", "GCON: [    0.000000] x", "BOX-CLASS: A kind=device exits=1 first=1",
                   "BOX-END: exits=1 served=1 refused=0", "GUEST-MODULE: x", "SPK-1: y", "x # y"):
            self.assertFalse(J.is_harness_line(ln), repr(ln))

    def test_the_docstring_says_what_a_harness_line_is(self):
        self.assertIn("harness", (J.is_harness_line.__doc__ or "").lower())
        self.assertIn("`# `", J.is_harness_line.__doc__)
        self.assertIn("harness", (J.__doc__ or "").lower())


class TestT2Matching(unittest.TestCase):
    def test_each_scenario_holds_on_the_real_reader(self):
        for fn in SCENARIOS:
            with self.subTest(fn.__name__):
                fn(J)

    def test_the_old_reader_read_these_the_other_way(self):
        """Not a check of the tool: the HAND-WRITTEN expectations against the clone that has no predicate (what the join
        did before), so the scenarios are shown to be about the harness's lines and nothing else."""
        o = old_reader()
        r = _chk(o, {"kind": "line_present", "regex": r"last=  GCON"})
        self.assertEqual((r["status"], r["serial_line"]), ("OK", 3))
        r = _chk(o, {"kind": "line_absent", "regex": r"free=0 avail=0"})
        self.assertEqual((r["status"], r["kind"], r["serial_line"]), ("MISMATCH", o.KIND_OUT, 7))
        r = _chk(o, {"kind": "order", "regex_a": r"\]\s+disk0:", "regex_b": r"disk0 attached"})
        self.assertEqual((r["status"], r["serial_line"], r["also"][0][0]), ("MISMATCH", 3, 3))

    def test_the_cli_cites_the_files_line_for_a_boot_line(self):
        """The CLI over a scratch file in the SD-R17 shape: the cite is the file's line 3 and 4, the harness's line 2 (which
        holds both sides) is counted in the 4 lines and is not the match; the JSON record carries the same lines."""
        lines = ["# boot syn: ended=marker elapsed=1.0 s",
                 "# T+10 lines=3 bytes=90 last=  GCON: [    1.000000]  sda:  GCON: H[    1.000100] sd 0:0:0:0: [sda] Attached SCSI disk",
                 "GCON: [    1.000000]  sda:",
                 "GCON: H[    1.000100] sd 0:0:0:0: [sda] Attached SCSI disk"]
        with tempfile.TemporaryDirectory(prefix="maint16-cli-") as d:
            p = os.path.join(d, "syn-serial.txt")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            js = os.path.join(d, "o.jsonl")
            out = subprocess.run([sys.executable, JOIN_PY, p, "--no-git", "--family", "LX6812-SD-R17", "--json", js],
                                 capture_output=True, text=True, cwd=REPO)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("(4 lines,", out.stdout)
            self.assertRegex(out.stdout, r"OK +LX6812-SD-R17 .*at line 3 before .*at line 4")
            with open(js, encoding="utf-8") as fh:
                rec = [json.loads(x) for x in fh if x.strip()]
            row = next(r for r in rec if r["type"] == "row" and r["row"] == "LX6812-SD-R17")
            self.assertEqual((row["status"], row["serial_cite"]["line"]), ("OK", 3))


class TestT3HeldSerials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = S.load(STORE, REPO)
        cls.folds = S.fold(cls.store)
        cls.by_id = {f["id"]: f for f in cls.folds}

    def test_the_q6_serial_is_the_one_the_plan_drove(self):
        with open(_p(Q6), "rb") as fh:
            self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), Q6_SHA)
        t = _raw_lines(Q6)
        self.assertTrue(t[52].startswith("# T+242 lines=484 bytes=40378 last=  GCON: [   35.906025]  sda:  GCON: H[   35.921023]"))
        self.assertEqual(t[543], "GCON: [   35.906025]  sda:")
        self.assertTrue(t[544].startswith("GCON: H[   35.921023] sd 0:0:0:0: [sda] Attached SCSI disk"))

    def test_sd_r17_reads_ok_at_the_boots_two_lines(self):
        real_scenario_q6(J, self.folds)

    def test_the_cli_prints_the_files_lines(self):
        out = subprocess.run([sys.executable, JOIN_PY, _p(Q6), "--no-git", "--family", "LX6812-SD-R17"],
                             capture_output=True, text=True, cwd=REPO)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertRegex(out.stdout, r"OK +LX6812-SD-R17 .*at line 544 before .*at line 545")
        self.assertIn("(1026 lines,", out.stdout)

    def test_the_six_flips_the_census_listed(self):
        for rel, rid, la, lb in FLIPS:
            with self.subTest(rid=rid, serial=rel.split("/")[-1]):
                r = J.evaluate(self.by_id[rid]["row"], J.read_serial(_p(rel)))
                self.assertEqual(r["status"], "OK", r)
                self.assertEqual((r["serial_line"], r["also"][0][0]), (la, lb))
                o = old_reader().evaluate(self.by_id[rid]["row"], old_reader().read_serial(_p(rel)))
                self.assertEqual((o["status"], o["kind"]), ("MISMATCH", "OUT-OF-BOUND"))
                lines = _raw_lines(rel)
                self.assertTrue(lines[la - 1][:2] != "# " and lines[lb - 1][:2] != "# ")
                self.assertTrue(any(t[:2] == "# " for t in (o["serial_text"], o["also"][0][1])))

    def test_every_change_over_every_held_serial_has_a_harness_line_behind_it(self):
        """The unit's own stop (a), as a standing check: over every held serial and every row, the new reader differs from the
        old one only where the old reading cited a harness line. Counts are not pinned (new serials may be filed)."""
        old = old_reader()
        n_pairs = n_changed = 0
        names = sorted(os.path.join(root, fn) for root, _d, fns in os.walk(_p("planning/evidence")) for fn in fns
                       if re.match(r"raw-.*serial.*\.txt$", fn))
        self.assertGreater(len(names), 100)
        for path in names:
            sn, so = J.read_serial(path), old.read_serial(path)
            for f in self.folds:
                n_pairs += 1
                a, b = J.evaluate(f["row"], sn), old.evaluate(f["row"], so)
                if (a["status"], a["kind"], a["serial_line"]) == (b["status"], b["kind"], b["serial_line"]):
                    self.assertEqual(a["detail"], b["detail"], (f["id"], path))
                    continue
                n_changed += 1
                cites = [b["serial_text"]] + [t for _l, t in b["also"]]
                self.assertTrue(any(t is not None and t[:2] == "# " for t in cites), (f["id"], path, b))
        self.assertGreater(n_pairs, 50000)
        self.assertGreater(n_changed, 0)

    def test_the_late_timer_is_still_re_detected_at_line_187(self):
        r = J.evaluate(self.by_id["LX68-CLK-R14"]["row"], J.read_serial(_p(BASEFL)))
        self.assertEqual((r["status"], r["kind"], r["serial_line"]), ("MISMATCH", "OUT-OF-BOUND", 187))
        self.assertIn("tsc: Unable to calibrate against PIT", r["serial_text"])

    def test_the_selftest_is_green(self):
        out = subprocess.run([sys.executable, JOIN_PY, "--selftest"], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("SELFTEST GREEN", out.stdout)
        self.assertEqual(out.stdout.count("line 187 GCON"), 4)   # (i) twice and (ii) twice, each citing the timer line
        self.assertEqual(out.stdout.count("PASS"), 6)


class TestT4TheCheckCanFail(unittest.TestCase):
    """Rule 16: each scenario is run on the real tool in T2 and here on clones with a plant; the plant must be RED."""

    def test_the_predicate_removed_reds_the_scenarios(self):
        o = old_reader()
        for fn in NEED_THE_PREDICATE:
            with self.subTest(fn.__name__):
                with self.assertRaises(AssertionError):
                    fn(o)
        with self.assertRaises(AssertionError):
            real_scenario_q6(o, S.fold(S.load(STORE, REPO)))

    def test_the_predicate_too_wide_reds_the_hash_without_space_scenario(self):
        w = wide_reader()
        for fn in NEED_IT_NOT_TOO_WIDE:
            with self.subTest(fn.__name__):
                with self.assertRaises(AssertionError):
                    fn(w)

    def test_a_wide_predicate_still_passes_the_scenarios_it_should(self):
        """The too-wide clone is NOT red on the scenarios that need only the harness's `# ` lines skipped, so the wide plant's
        red above is about the hash-without-space line and nothing else (the plants are not blunt)."""
        w = wide_reader()
        scen_present_not_satisfied_by_harness(w)
        scen_order_reads_the_boots_two_lines(w)

    def test_the_plant_anchor_is_one_line_of_the_tool(self):
        with open(JOIN_PY, encoding="utf-8") as fh:
            self.assertEqual(fh.read().count(PRED), 1)


if __name__ == "__main__":
    unittest.main()
