# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a read-only script that takes one boot's serial output and a folder of graded expectation rows about the
# hosted Linux, and prints where the two disagree). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP2 — THE JOIN READS ONE BOOT AGAINST THE ROWS, AND ITS FOUNDING SELFTEST RE-DETECTS THE KNOWN TIMER FAULT FROM THE
HELD BROKEN-BUILD SERIAL (planning/exec/C9-IP2-THE-JOIN-READS-ONE-BOOT-AGAINST-THE-ROWS-AND-RE-DETECTS-THE-TIMER-FAULT.md;
design/74 part P3).

HOST ONLY. No boot, no src, no qemu. Every expected value below is written BY HAND from the held serials and the plan
(rule 16: a check that reads its own answer cannot fail); a second, test-local reader of the held lines stands beside the tool.

  A1  the join: the closed vocabulary kind by kind on a hand-written serial, the three mismatch kinds, the WEAKER label,
      the coverage list, UNJOINED, the exit codes, the JSON-lines file, and the real store over the real broken-build serial.
  A2  it reads and never writes: an AST test over tools/contract/join.py (not a grep), red on a clone with a write added.
  A3  the founding selftest MUST BE ABLE TO FAIL: green on the real store; four plants on scratch copies of the store, each
      red with the failing item named (the blinded row, the removed row, the guard removed, the bound moved).
"""
import ast
import hashlib
import json
import os
import re
import shutil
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
J0 = "planning/evidence/C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK/"
BASE, UNIT = J0 + "raw-basefl-serial.txt", J0 + "raw-unitfl-serial.txt"
RBASE, RUNIT = J0 + "raw-redrive-basefl-serial.txt", J0 + "raw-redrive-unitfl-serial.txt"
SPIN_B, SPIN_U = J0 + "raw-redrive-basep3e-spin-serial.txt", J0 + "raw-redrive-unitp3e-spin-serial.txt"

# BY HAND, from the A0 census of the held serials (sha256, then what each prints at the timer line and in BOX-IRQ)
HELD = {
    BASE: ("a03d865244be30ab8010cf21734b07819eb9477391e1c17efa95d25f029fa1c6", 187, "0.000000", 435, 8739),
    UNIT: ("8d185df7d59780b663afe21e1cfe7afa433922451e9f102da509470769128c45", 187, "0.354000", 434, 7727),
    RBASE: ("a274bf2f8cf5b9c6e8bb914c38fc2986f29bfd3abdfdb5ebe6ba914d410b963e", 187, "0.000000", 434, 6179),
    RUNIT: ("0099430735dec68cad3d68cbe1a0957af40665d170c104d31d3ed7d46ab4b9fb", 187, "0.334000", 434, 7678),
    SPIN_B: ("bda5287abcdb43577564eb1396c0fb793505300f77335fb54dc25b9fa5af5976", 186, "0.000000", 228, 0),
    SPIN_U: ("76868d4083752d7c9df6587ff2344be4dde0e9f8bf1a805f41e1fbc250e0bcf5", 186, "0.000000", 228, 0),
}
TSC_LINE = "tsc: Unable to calibrate against PIT"
STANDING = "A QUESTION, NOT A VERDICT: the row may be the wrong side"
CLK_CHECKED = ["LX68-CLK-R%d" % i for i in (1, 3, 4, 6, 7, 8, 9, 10, 11, 13, 14, 18)]


def _p(rel):
    return os.path.join(REPO, rel)


def _sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _tree_sha(*dirs):
    out = {}
    for d in dirs:
        for root, _dn, fns in os.walk(d):
            if "__pycache__" in root:
                continue
            for fn in sorted(fns):
                p = os.path.join(root, fn)
                out[p] = _sha_file(p)
    return out


def _run(*args, cwd=None):
    return subprocess.run([sys.executable, JOIN_PY] + list(args), capture_output=True, text=True, cwd=cwd or REPO)


def _status_by_row(text):
    """{row id: (status, kind or None)} from the row lines of the text report."""
    out = {}
    for ln in text.splitlines():
        parts = ln.split()
        if len(parts) >= 2 and parts[0] in J.STATUSES and parts[1].startswith("LX68-"):
            kind = None
            for k in (J.KIND_OUT, J.KIND_AWAITED):
                if " %s" % k in ln:
                    kind = k
            out[parts[1]] = (parts[0], kind)
    return out


def _raw_lines(rel):
    """The held serial's lines, read here with no help from the tool (split on newline only, as grep -n numbers them)."""
    with open(_p(rel), "rb") as fh:
        t = fh.read().decode("utf-8", errors="replace").split("\n")
    if t and t[-1] == "":
        t.pop()
    return t


# a hand-written serial: every line below is typed here, none is read from a file
SYN = [
    "GCON: [    0.000000] first thing",                                   # 1
    "GCON: [    0.001000] boundary line",                                # 2
    "GCON: [    0.500000] middle line",                                  # 3
    "GCON: [    1.250000] late line",                                    # 4
    "plain unstamped tsc: only here",                                    # 5
    "BOX-CLASS: AAA kind=device exits=10 first=100",                     # 6
    "BOX-CLASS: BBB kind=device exits=3 first=101",                      # 7
    "BOX-CLASS: CCC kind=device exits=0 first=0",                        # 8
    "BOX-CLASS: DDD kind=device exits=7 first=300",                      # 9
    "BOX-IRQ: vector-base=0x00000030 raised-line0=5 delivered=2 window-asks=1 injected-while-not-takeable=0",   # 10
    "BOX-END: exits=20 served=19 refused=1",                             # 11
]


def _syn():
    return J.Serial("syn.txt", list(SYN))


def _ev(check):
    return J.evaluate({"check": check}, _syn())


def _fold_entry(rid, check, grade="CONFIRMED", strength=None):
    row = {"id": rid, "family": "SYN", "check": check, "prediction": "p",
           "source": {"kind": "KERNEL", "tree": "t", "file": "f.c", "lines": "1"}}
    return {"id": rid, "family": "SYN", "grade": grade, "strength": strength, "record": None, "row": row}


class TestA1CheckKinds(unittest.TestCase):
    """The closed vocabulary, kind by kind, on the hand-written serial."""

    def test_line_present(self):
        r = _ev({"kind": "line_present", "regex": "middle"})
        self.assertEqual((r["status"], r["serial_line"]), ("OK", 3))
        r = _ev({"kind": "line_present", "regex": "no such line"})
        self.assertEqual((r["status"], r["kind"]), ("MISMATCH", J.KIND_AWAITED))

    def test_line_absent(self):
        self.assertEqual(_ev({"kind": "line_absent", "regex": "no such line"})["status"], "OK")
        r = _ev({"kind": "line_absent", "regex": "tsc: only"})
        self.assertEqual((r["status"], r["kind"], r["serial_line"]), ("MISMATCH", J.KIND_OUT, 5))

    def test_order(self):
        self.assertEqual(_ev({"kind": "order", "regex_a": "first", "regex_b": "late"})["status"], "OK")
        r = _ev({"kind": "order", "regex_a": "late", "regex_b": "first"})
        self.assertEqual((r["status"], r["kind"]), ("MISMATCH", J.KIND_OUT))
        self.assertEqual((r["serial_line"], r["also"][0][0]), (4, 1))
        r = _ev({"kind": "order", "regex_a": "first", "regex_b": "no such"})
        self.assertEqual((r["status"], r["kind"]), ("MISMATCH", J.KIND_AWAITED))
        r = _ev({"kind": "order", "regex_a": "no such", "regex_b": "no such either"})
        self.assertEqual((r["status"], r["kind"], r["serial_line"]), ("MISMATCH", J.KIND_AWAITED, None))

    def test_order_is_by_first_occurrence_and_a_line_is_not_before_itself(self):
        r = _ev({"kind": "order", "regex_a": "line", "regex_b": "line"})
        self.assertEqual(r["status"], "MISMATCH")  # the same first line, line 2: not strictly before

    def test_count_between(self):
        for check, want in (({"class": "AAA", "lo": 10, "hi": 10}, "OK"), ({"class": "AAA", "lo": 0, "hi": None}, "OK"),
                            ({"class": "AAA", "lo": 11, "hi": None}, "MISMATCH"), ({"class": "AAA", "lo": 0, "hi": 9}, "MISMATCH")):
            r = _ev(dict(kind="count_between", **check))
            self.assertEqual(r["status"], want, check)
            if want == "MISMATCH":
                self.assertEqual((r["kind"], r["serial_line"]), (J.KIND_OUT, 6))
        r = _ev({"kind": "count_between", "class": "ZZZ", "lo": 0, "hi": None})
        self.assertEqual((r["status"], r["kind"]), ("MISMATCH", J.KIND_AWAITED))

    def test_first_adjacent(self):
        r = _ev({"kind": "first_adjacent", "class_a": "AAA", "class_b": "BBB"})
        self.assertEqual((r["status"], r["serial_line"], r["also"][0][0]), ("OK", 6, 7))
        for a, b in (("BBB", "AAA"), ("AAA", "DDD")):
            r = _ev({"kind": "first_adjacent", "class_a": a, "class_b": b})
            self.assertEqual((r["status"], r["kind"]), ("MISMATCH", J.KIND_OUT), (a, b))
        r = _ev({"kind": "first_adjacent", "class_a": "AAA", "class_b": "ZZZ"})
        self.assertEqual((r["status"], r["kind"]), ("MISMATCH", J.KIND_AWAITED))

    def test_stamp_min_and_max_are_exact_at_the_boundary(self):
        # line 2 is stamped 0.001000 exactly; seconds 0.001 must compare equal (no float drift)
        self.assertEqual(_ev({"kind": "stamp_min", "regex": "boundary", "seconds": 0.001})["status"], "OK")
        self.assertEqual(_ev({"kind": "stamp_max", "regex": "boundary", "seconds": 0.001})["status"], "OK")
        r = _ev({"kind": "stamp_min", "regex": "boundary", "seconds": 0.002})
        self.assertEqual((r["status"], r["kind"], r["serial_line"]), ("MISMATCH", J.KIND_OUT, 2))
        r = _ev({"kind": "stamp_max", "regex": "late", "seconds": 1.0})
        self.assertEqual((r["status"], r["kind"], r["serial_line"]), ("MISMATCH", J.KIND_OUT, 4))
        self.assertEqual(_ev({"kind": "stamp_min", "regex": "late", "seconds": 1.25})["status"], "OK")

    def test_stamp_bounds_are_decimal_not_float(self):
        # float(1.001) * 1e6 truncates to 1000999: a float bound would call a stamp of exactly 1.001000 above its own maximum
        s = J.Serial("f.txt", ["GCON: [    1.001000] a stamp the float arithmetic would misjudge"])
        for kind in ("stamp_min", "stamp_max"):
            r = J.evaluate({"check": {"kind": kind, "regex": "misjudge", "seconds": 1.001}}, s)
            self.assertEqual(r["status"], "OK", kind)
        r = J.evaluate({"check": {"kind": "stamp_max", "regex": "misjudge", "seconds": 1.000999}}, s)
        self.assertEqual(r["status"], "MISMATCH")

    def test_stamp_reads_only_stamped_console_lines(self):
        # line 5 matches /tsc: only/ but is not a stamped console line: no stamp to read
        r = _ev({"kind": "stamp_min", "regex": "tsc: only", "seconds": 0.0})
        self.assertEqual((r["status"], r["kind"]), ("MISMATCH", J.KIND_AWAITED))

    def test_when_guards(self):
        base = {"kind": "line_present", "regex": "no such line"}
        for when, status in (({"irq_delivered_min": 2}, "MISMATCH"),    # delivered=2: the guard holds, the check runs
                             ({"irq_delivered_min": 3}, "NOT-APPLICABLE"),
                             ({"serial_has": "middle"}, "MISMATCH"),
                             ({"serial_has": "no such text"}, "NOT-APPLICABLE"),
                             ({"serial_has": "middle", "irq_delivered_min": 3}, "NOT-APPLICABLE")):
            self.assertEqual(_ev(dict(base, when=when))["status"], status, when)
        bare = J.Serial("bare.txt", ["GCON: [    0.000000] x"])
        r = J.evaluate({"check": dict(base, when={"irq_delivered_min": 1})}, bare)
        self.assertEqual(r["status"], "NOT-APPLICABLE")
        self.assertIn("no BOX-IRQ line", r["detail"])

    def test_unjoined_is_counted_never_guessed(self):
        cases = [None, {"kind": "mystery"}, {"kind": "line_present"}, {"kind": "line_present", "regex": "("},
                 {"kind": "line_present", "regex": "x", "bonus": 1}, {"kind": "stamp_min", "regex": "x", "seconds": "soon"},
                 {"kind": "count_between", "class": "AAA", "lo": "a", "hi": None},
                 {"kind": "line_present", "regex": "x", "when": {"serial_has": "("}},
                 {"kind": "line_present", "regex": "x", "when": {"irq_delivered_min": "many"}}]
        for chk in cases:
            r = _ev(chk)
            self.assertEqual(r["status"], "UNJOINED", chk)
            self.assertIsNone(r["kind"])

    def test_weaker_label_follows_the_rows_grade_and_only_on_a_mismatch(self):
        bad = {"kind": "line_present", "regex": "no such line"}
        good = {"kind": "line_present", "regex": "middle"}
        folds = [_fold_entry("SYN-1", bad, "UNTESTED"), _fold_entry("SYN-2", bad, "CONFIRMED"),
                 _fold_entry("SYN-3", good, "UNTESTED"), _fold_entry("SYN-4", bad, "CONFIRMED", "WEAK")]
        joined = J.join(_syn(), folds)
        self.assertEqual([r["weaker"] for _f, r in joined], [True, False, False, False])
        text = J.render(_syn(), "store", 4, joined, J.coverage(_syn(), joined), [])
        self.assertEqual(text.count("WEAKER:"), 1)
        self.assertIn("[WEAKER]", text)

    def test_coverage_lists_served_classes_no_row_names(self):
        folds = [_fold_entry("SYN-1", {"kind": "count_between", "class": "AAA", "lo": 0, "hi": None}),
                 _fold_entry("SYN-2", {"kind": "first_adjacent", "class_a": "BBB", "class_b": "AAA"})]
        joined = J.join(_syn(), folds)
        # CCC has exits=0 so is never listed; AAA and BBB are named; only DDD is served and unnamed
        self.assertEqual(J.coverage(_syn(), joined), [("DDD", 7, 9)])

    def test_family_filter_matches_id_or_family_prefix(self):
        folds = [_fold_entry("SYN-1", None), _fold_entry("SYN-2", None)]
        self.assertEqual(len(J.join(_syn(), folds, ["SYN-1"])), 1)
        self.assertEqual(len(J.join(_syn(), folds, ["SYN"])), 2)
        self.assertEqual(len(J.join(_syn(), folds, ["OTHER"])), 0)


class TestA1RealStoreRealSerials(unittest.TestCase):
    """The landed store over the held serials; the expected figures are typed here from the A0 census."""

    @classmethod
    def setUpClass(cls):
        cls.store = S.load(STORE, REPO)
        cls.folds = S.fold(cls.store)

    def _join(self, rel, fam=("LX68-CLK",)):
        return {f["id"]: r for f, r in J.join(J.read_serial(_p(rel)), self.folds, list(fam))}

    @staticmethod
    def _seed_folds():
        """C9-MAINT-13: the fold of the SEED PREFIX of the real store (a temporary copy), not of the store as it has grown."""
        d = tempfile.mkdtemp(prefix="ip2-seed-")
        try:
            __import__("test_c9_ip1_the_contract_store").TestRealStore.seed_prefix(d)
            return S.fold(S.Store(d, REPO).load())
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def _seed_join(self, rel, fam=("LX68-CLK",)):
        """RE-MINT 2: join over the SEED PREFIX of the real store (a temporary copy), not over the store as it has grown."""
        return {f["id"]: r for f, r in J.join(J.read_serial(_p(rel)), self._seed_folds(), list(fam))}

    def _seed_verdicts_hold(self, rel, seed_res):
        """C9-MAINT-13, the size-independent half: over the real store at any size every SEED row keeps the status the seed gave it."""
        real = self._join(rel)
        for i, v in seed_res.items():
            self.assertEqual(real[i]["status"], v["status"], "%s on %s" % (i, rel))

    def test_the_held_serials_are_the_ones_the_census_hashed(self):
        for rel, (sha, line, stamp, irq_line, delivered) in HELD.items():
            self.assertEqual(_sha_file(_p(rel)), sha, rel)
            lines = _raw_lines(rel)
            self.assertIn(TSC_LINE, lines[line - 1])
            self.assertIn("[    %s]" % stamp, lines[line - 1])
            self.assertIn("delivered=%d " % delivered, lines[irq_line - 1])

    def test_the_tool_reads_the_same_lines_this_test_reads(self):
        for rel, (_sha, line, stamp, irq_line, delivered) in HELD.items():
            s = J.read_serial(_p(rel))
            self.assertEqual(s.lines, _raw_lines(rel))
            self.assertEqual(s.irq["lineno"], irq_line)
            self.assertEqual(s.irq["delivered"], delivered)
            hit = s.first_stamped(re.compile(TSC_LINE))
            self.assertEqual(hit[0], line)
            self.assertEqual(J._fmt_us(hit[1]), stamp)

    def test_checked_clock_rows_are_the_twelve_the_census_listed(self):
        # C9-MAINT-13: the twelve are the SEED's: asserted on the seed prefix; on the real store (any size) they are still checked
        got = sorted(f["id"] for f in self._seed_folds() if f["family"] == "LX68-CLK" and f["row"]["check"] is not None)
        self.assertEqual(got, sorted(CLK_CHECKED))
        real = {f["id"] for f in self.folds if f["family"] == "LX68-CLK" and f["row"]["check"] is not None}
        self.assertTrue(set(CLK_CHECKED) <= real)

    def test_broken_build_serials_flag_r14_and_nothing_else_in_the_clock_family(self):
        for rel in (BASE, RBASE):
            res = self._seed_join(rel)
            mism = {k: v["kind"] for k, v in res.items() if v["status"] == "MISMATCH"}
            self.assertEqual(mism, {"LX68-CLK-R14": J.KIND_OUT}, rel)
            r = res["LX68-CLK-R14"]
            self.assertEqual(r["serial_line"], 187)
            self.assertIn(TSC_LINE, r["serial_text"])
            self.assertEqual(sorted(k for k, v in res.items() if v["status"] == "OK"),
                             sorted(set(CLK_CHECKED) - {"LX68-CLK-R14"}), rel)
            self.assertEqual(sum(1 for v in res.values() if v["status"] == "UNJOINED"), 7, rel)

    def test_corrected_build_serials_are_all_ok(self):
        # C9-MAINT-13: all OK over the SEED PREFIX; over the real store (any size) every seed row keeps its status
        for rel in (UNIT, RUNIT):
            res = self._seed_join(rel)
            self.assertEqual(sorted(k for k, v in res.items() if v["status"] == "OK"), sorted(CLK_CHECKED), rel)
            self.assertEqual(sum(1 for v in res.values() if v["status"] == "MISMATCH"), 0, rel)
            self._seed_verdicts_hold(rel, res)

    def test_spin_pair_r14_is_not_applicable_and_r11_is_awaited_not_served(self):
        # C9-MAINT-13: over the SEED PREFIX; over the real store (any size) every seed row keeps its status
        for rel in (SPIN_B, SPIN_U):
            res = self._seed_join(rel)
            self._seed_verdicts_hold(rel, res)
            self.assertEqual(res["LX68-CLK-R14"]["status"], "NOT-APPLICABLE", rel)
            self.assertIn("delivered=0", res["LX68-CLK-R14"]["detail"])
            # by hand: the spin boots never print the delay-loop line (grep -c 'Calibrating delay loop' is 0 in both)
            self.assertFalse(any("Calibrating delay loop" in ln for ln in _raw_lines(rel)))
            self.assertEqual((res["LX68-CLK-R11"]["status"], res["LX68-CLK-R11"]["kind"]), ("MISMATCH", J.KIND_AWAITED), rel)
            self.assertEqual(sorted(k for k, v in res.items() if v["status"] == "OK"),
                             sorted(set(CLK_CHECKED) - {"LX68-CLK-R14", "LX68-CLK-R11"}), rel)

    def test_r14_alone_decides_the_known_fault_across_all_six_held_serials(self):
        want = {BASE: "MISMATCH", UNIT: "OK", RBASE: "MISMATCH", RUNIT: "OK", SPIN_B: "NOT-APPLICABLE", SPIN_U: "NOT-APPLICABLE"}
        for rel, status in want.items():
            self.assertEqual(self._join(rel)["LX68-CLK-R14"]["status"], status, rel)

    def test_default_scope_is_every_family_and_each_row_gets_one_status(self):
        res = self._seed_join(BASE, fam=())
        self.assertEqual(len(res), 79)
        self.assertTrue(all(v["status"] in J.STATUSES for v in res.values()))
        # the USB rows await SPK lines the clock boot never prints: the noise --family exists to cut
        self.assertEqual(res["LX68-USB-R6"]["kind"], J.KIND_AWAITED)

    def test_the_join_gives_exactly_one_status_to_every_row_the_real_store_holds_at_any_size(self):
        # RE-MINT 2: the property that holds however the store has grown (the seed's 79 rows or more): one status per ROW, none lost, none doubled
        res = self._join(BASE, fam=())
        rows = [e["id"] for _f, _l, e in self.store.events if e.get("ev") == "ROW"]
        self.assertEqual(len(rows), len(set(rows)))
        self.assertEqual(sorted(res), sorted(rows))
        self.assertTrue(all(v["status"] in J.STATUSES for v in res.values()))
        self.assertGreaterEqual(len(res), 79)

    def test_coverage_on_the_base_serial_matches_an_independent_read(self):
        classes = {}
        for ln in _raw_lines(BASE):
            m = re.match(r"^BOX-CLASS: (\S+) kind=\S+ exits=(\d+) first=\d+", ln)
            if m:
                classes[m.group(1)] = int(m.group(2))
        want = sorted(n for n, x in classes.items() if x > 0 and n not in ("PIT-IN", "PIT-OUT"))
        s = J.read_serial(_p(BASE))
        got = [n for n, _e, _l in J.coverage(s, J.join(s, self.folds, ["LX68-CLK"]))]
        self.assertEqual(got, want)
        self.assertNotIn("PIT-OUT", got)
        self.assertIn("IRQ0", got)

    def test_ghost_rows_do_not_exist_in_the_scope_report(self):
        res = self._join(BASE)
        self.assertEqual(sorted(res), sorted(f["id"] for f in self.folds if f["family"] == "LX68-CLK"))


class TestA1CommandLine(unittest.TestCase):
    def test_the_report_cites_both_sides_and_exits_zero_on_a_mismatch(self):
        d = tempfile.mkdtemp(prefix="ip2-seed-")                       # RE-MINT 2: over the SEED PREFIX of the real store
        try:
            __import__("test_c9_ip1_the_contract_store").TestRealStore.seed_prefix(d)
            p = _run(BASE, "--family", "LX68-CLK", "--store", d, "--root", REPO)
        finally:
            shutil.rmtree(d, ignore_errors=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        out = p.stdout
        for needle in (BASE + ":187: GCON: [    0.000000] " + TSC_LINE, "LX68-CLK-R14", "arch/x86/kernel/tsc.c:858-1591",
                       "linux-v6.8-upstream", "grade CONFIRMED", "raw-unitfl-serial.txt:187", "OUT-OF-BOUND", STANDING,
                       "SUMMARY  OK=11  MISMATCH=1  NOT-APPLICABLE=0  UNJOINED=7", "COVERAGE (SERVED-NOT-AWAITED, informational"):
            self.assertIn(needle, out)
        self.assertEqual(out.count(STANDING), 1 + 1)  # the banner sentence and the one mismatch's
        st = _status_by_row(out)
        self.assertEqual(st["LX68-CLK-R14"], ("MISMATCH", J.KIND_OUT))
        self.assertEqual(st["LX68-CLK-R8"][0], "OK")

    def test_corrected_build_prints_no_mismatch_block(self):
        p = _run(UNIT, "--family", "LX68-CLK")
        self.assertEqual(p.returncode, 0)
        self.assertNotIn("serial:", p.stdout.replace("serial=", ""))
        self.assertIn("OK             LX68-CLK-R14", p.stdout)

    def test_every_family_banner_warns_and_a_family_run_does_not(self):
        self.assertIn("Narrow with --family", _run(BASE).stdout)
        self.assertNotIn("Narrow with --family", _run(BASE, "--family", "LX68-CLK").stdout)

    def test_exit_codes_are_zero_unless_the_join_cannot_run(self):
        self.assertEqual(_run(BASE).returncode, 0)                       # 40-odd mismatches, still 0
        p = _run(J0 + "no-such-serial.txt")
        self.assertEqual(p.returncode, 1)
        self.assertIn("CANNOT RUN", p.stdout)
        p = _run(BASE, "--family", "NOPE")
        self.assertEqual(p.returncode, 1)
        self.assertIn("CANNOT RUN", p.stdout)
        self.assertEqual(_run().returncode, 2)                           # no serial and no --selftest: usage
        p = _run(BASE, "--store", os.path.join(REPO, "planning", "no-such-folder"))
        self.assertEqual(p.returncode, 1)

    def test_a_store_that_fails_the_validator_stops_the_join(self):
        d = tempfile.mkdtemp(prefix="ip2-bad-store-")
        try:
            for fn in os.listdir(STORE):
                if fn.endswith(".jsonl"):
                    shutil.copy2(os.path.join(STORE, fn), os.path.join(d, fn))
            with open(os.path.join(d, "linux-6.8-clock.jsonl"), "ab") as fh:
                fh.write(b"{not json\n")
            p = _run(BASE, "--store", d, "--root", REPO)
            self.assertEqual(p.returncode, 1)
            self.assertIn("RED PARSE", p.stdout)
            self.assertIn("CANNOT RUN", p.stdout)
            p = _run("--selftest", "--store", d, "--root", REPO)
            self.assertEqual(p.returncode, 1)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_it_writes_nothing_without_json(self):
        trees = (STORE, os.path.join(REPO, "tools", "contract"), _p(J0))
        before = _tree_sha(*trees)
        for args in ([BASE], [UNIT, "--family", "LX68-CLK"], ["--selftest"]):
            self.assertEqual(_run(*args).returncode, 0)
        self.assertEqual(_tree_sha(*trees), before)

    def test_json_writes_exactly_the_one_file_it_was_given(self):
        d = tempfile.mkdtemp(prefix="ip2-json-")
        try:
            out = os.path.join(d, "result.jsonl")
            before = _tree_sha(STORE, _p(J0))
            sd = tempfile.mkdtemp(prefix="ip2-seed-")                   # RE-MINT 2: over the SEED PREFIX of the real store
            self.addCleanup(shutil.rmtree, sd, True)
            __import__("test_c9_ip1_the_contract_store").TestRealStore.seed_prefix(sd)
            p = _run(BASE, "--family", "LX68-CLK", "--json", out, "--store", sd, "--root", REPO)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(os.listdir(d), ["result.jsonl"])
            self.assertEqual(_tree_sha(STORE, _p(J0)), before)
            with open(out, encoding="utf-8") as fh:
                recs = [json.loads(ln) for ln in fh.read().split("\n") if ln]
            rows = [r for r in recs if r["type"] == "row"]
            self.assertEqual(len(rows), 19)
            r14 = next(r for r in rows if r["row"] == "LX68-CLK-R14")
            self.assertEqual((r14["status"], r14["mismatch_kind"], r14["weaker"]), ("MISMATCH", J.KIND_OUT, False))
            self.assertEqual(r14["serial_cite"]["line"], 187)
            self.assertIn(TSC_LINE, r14["serial_cite"]["text"])
            self.assertEqual(r14["row_cite"]["source"], "KERNEL linux-v6.8-upstream arch/x86/kernel/tsc.c:858-1591 (the three late lines)")
            self.assertEqual(r14["question_not_verdict"], STANDING)
            self.assertTrue(all(r["question_not_verdict"] is None for r in rows if r["status"] != "MISMATCH"))
            cov = [r for r in recs if r["type"] == "coverage"]
            self.assertTrue(cov and all(r["informational"] and r["kind"] == "SERVED-NOT-AWAITED" for r in cov))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_weaker_on_a_real_untested_row_in_a_scratch_store(self):
        d = tempfile.mkdtemp(prefix="ip2-weaker-")
        try:
            for fn in os.listdir(STORE):
                if fn.endswith(".jsonl"):
                    shutil.copy2(os.path.join(STORE, fn), os.path.join(d, fn))
            target = os.path.join(d, "linux-6.8-clock.jsonl")
            with open(target, encoding="utf-8") as fh:
                pin = json.loads(fh.readline())
            for rid, grade in (("LX68-CLK-X1", "UNTESTED"), ("LX68-CLK-X2", "CONFIRMED")):
                row = {"ev": "ROW", "id": rid, "family": "LX68-CLK",
                       "source": {"kind": "MEASURED", "tree": pin["run_tree"], "serial": BASE, "line": 187},
                       "path": "p", "act": "a", "condition": "c", "prediction": "a line the boot never prints",
                       "check": {"kind": "line_present", "regex": "ZZZ-NEVER-PRINTED"},
                       "provenance": {"class": "HAND"}, "nondeterministic": False, "note": ""}
                self.assertEqual(S.append_event(target, row, d, REPO), [])
                g = {"ev": "GRADE", "row": rid, "against": "ip2-test", "grade": grade, "record": None, "also": [],
                     "day": "2026-10-10", "graded_by": "HAND", "head": None, "unreviewed": False, "strength": None, "note": ""}
                if grade == "CONFIRMED":
                    g["record"] = {"path": BASE, "line": 187, "quote": TSC_LINE}
                self.assertEqual(S.append_event(target, g, d, REPO), [])
            p = _run(BASE, "--store", d, "--root", REPO, "--family", "LX68-CLK-X")
            self.assertEqual(p.returncode, 0, p.stdout)
            self.assertEqual(p.stdout.count("[WEAKER]"), 1)
            x1 = p.stdout[p.stdout.index("LX68-CLK-X1"):p.stdout.index("LX68-CLK-X2")]
            self.assertIn("[WEAKER]", x1)
            self.assertIn("AWAITED-NOT-SERVED", x1)
            self.assertIn("WEAKER: the row is UNTESTED", p.stdout)
            x2 = p.stdout[p.stdout.index("LX68-CLK-X2"):]
            self.assertNotIn("[WEAKER]", x2.split("SUMMARY")[0])
        finally:
            shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------------------------------------------- A2: the AST test

BAD_MODULES = {"subprocess", "socket", "shutil", "tempfile", "ctypes", "multiprocessing", "pty", "http", "urllib", "ftplib",
               "smtplib", "telnetlib", "asyncio", "signal"}
BAD_OS = {"system", "popen", "remove", "unlink", "rename", "renames", "replace", "mkdir", "makedirs", "rmdir", "removedirs",
          "symlink", "link", "chmod", "chown", "truncate", "ftruncate", "utime", "open", "fdopen", "write", "fork", "kill",
          "killpg", "mkfifo", "mknod", "setsid"}
BAD_METHODS = {"write_text", "write_bytes", "touch", "mkdir", "unlink", "rename", "replace", "rmdir", "symlink_to",
               "hardlink_to", "chmod", "truncate", "makedirs"}
BAD_NAMES = {"eval", "exec", "__import__", "compile"}
EXCEPTION_FUNCTION = "write_json_lines"


class _Walker(ast.NodeVisitor):
    def __init__(self):
        self.violations = []
        self.write_opens = []   # (function name, lineno)
        self.fn = [None]
        self.json_loads = []
        self.calls = []

    def _bad(self, node, msg):
        self.violations.append("line %d: %s" % (getattr(node, "lineno", 0), msg))

    def visit_FunctionDef(self, node):
        self.fn.append(node.name)
        self.generic_visit(node)
        self.fn.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Import(self, node):
        for a in node.names:
            if a.name.split(".")[0] in BAD_MODULES:
                self._bad(node, "imports %s" % a.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        root = (node.module or "").split(".")[0]
        if root in BAD_MODULES:
            self._bad(node, "imports from %s" % node.module)
        if root == "os":
            for a in node.names:
                if a.name in BAD_OS or a.name.startswith(("spawn", "exec", "popen")):
                    self._bad(node, "imports os.%s" % a.name)
        self.generic_visit(node)

    def _mode_of(self, call):
        if len(call.args) >= 2:
            return call.args[1]
        for kw in call.keywords:
            if kw.arg == "mode":
                return kw.value
        return None

    def visit_Call(self, node):
        f = node.func
        name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        owner = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else None
        self.calls.append((name, node))
        if isinstance(f, ast.Name) and name in BAD_NAMES:
            self._bad(node, "calls %s()" % name)
        if name == "open" and owner != "os":
            mode = self._mode_of(node)
            if mode is None:
                pass  # no mode: read text
            elif isinstance(mode, ast.Constant) and isinstance(mode.value, str):
                if set(mode.value) & set("wax+"):
                    self.write_opens.append((self.fn[-1], node.lineno))
            else:
                self._bad(node, "open() with a mode that is not a string constant")
        if owner == "os" and (name in BAD_OS or name.startswith(("spawn", "exec", "popen"))):
            self._bad(node, "calls os.%s" % name)
        if isinstance(f, ast.Attribute) and name in BAD_METHODS:
            self._bad(node, "calls .%s()" % name)
        if owner in BAD_MODULES:
            self._bad(node, "calls %s.%s" % (owner, name))
        if name == "print" and any(kw.arg == "file" for kw in node.keywords):
            self._bad(node, "print(file=...)")
        if owner == "json" and name in ("load", "loads"):
            self.json_loads.append(node.lineno)
        self.generic_visit(node)


def ast_audit(source):
    """(violations, number of lawful write opens). The one lawful write is a write-mode open inside write_json_lines."""
    w = _Walker()
    w.visit(ast.parse(source))
    v = list(w.violations)
    lawful = 0
    for fn, ln in w.write_opens:
        if fn == EXCEPTION_FUNCTION:
            lawful += 1
        else:
            v.append("line %d: a write-mode open() outside %s (in %s)" % (ln, EXCEPTION_FUNCTION, fn or "module level"))
    if lawful > 1:
        v.append("%d write-mode opens inside %s; the one named exception is one" % (lawful, EXCEPTION_FUNCTION))
    return v, lawful, w


class TestA2ReadsAndNeverWrites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(JOIN_PY, encoding="utf-8") as fh:
            cls.src = fh.read()

    def test_join_py_has_no_write_no_subprocess_no_socket_no_file_movement(self):
        v, lawful, _w = ast_audit(self.src)
        self.assertEqual(v, [])
        self.assertEqual(lawful, 1)

    def test_the_one_write_is_reached_only_through_the_json_path_the_caller_gives(self):
        tree = ast.parse(self.src)
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == EXCEPTION_FUNCTION]
        self.assertEqual(len(calls), 1)
        self.assertEqual(ast.unparse(calls[0].args[0]), "a.json")
        parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
        guard = parents[calls[0]]
        while not isinstance(guard, ast.If):
            guard = parents[guard]
        self.assertEqual(ast.unparse(guard.test), "a.json")

    def test_the_join_reuses_the_stores_fold_and_loader_and_parses_no_store_line_itself(self):
        _v, _l, w = ast_audit(self.src)
        self.assertEqual(w.json_loads, [])
        names = {n for n, _c in w.calls}
        self.assertTrue({"fold", "load", "validate"} <= names)
        self.assertNotIn("append_event", names)
        self.assertNotIn("append_event", self.src)

    def test_the_audit_is_red_on_a_clone_with_a_write_added(self):
        """Rule 15: each stub is the edit's own kind, a real line a careless edit would add."""
        plants = {
            "open w": "def _planted():\n    open('/tmp/x', 'w')\n",
            "open a": "def _planted(p):\n    with open(p, 'a') as fh:\n        fh.write('x')\n",
            "open r+": "def _planted(p):\n    return open(p, 'r+')\n",
            "open mode not constant": "def _planted(p, m):\n    return open(p, m)\n",
            "open mode keyword": "def _planted(p):\n    return open(p, mode='wb')\n",
            "io.open w": "import io\n\ndef _planted(p):\n    return io.open(p, 'w')\n",
            "os.remove": "import os\n\ndef _planted(p):\n    os.remove(p)\n",
            "os.rename": "def _planted(p):\n    os.rename(p, p + '.x')\n",
            "os.system": "def _planted(p):\n    os.system('true')\n",
            "Path.write_text": "def _planted(p):\n    from pathlib import Path\n    Path(p).write_text('x')\n",
            "Path.mkdir": "def _planted(p):\n    from pathlib import Path\n    Path(p).mkdir()\n",
            "import subprocess": "import subprocess\n",
            "from subprocess import run": "from subprocess import run\n",
            "import socket": "import socket\n",
            "import shutil": "import shutil\n",
            "from os import system": "from os import system\n",
            "shutil.copy": "def _planted(p):\n    shutil.copy(p, p + '.x')\n",
            "a second lawful-looking write": "def write_json_lines(path, records):\n    open(path, 'w')\n    open(path, 'w')\n",
            "eval": "def _planted(s):\n    return eval(s)\n",
        }
        v0, _l0, _w0 = ast_audit(self.src)
        self.assertEqual(v0, [])  # the control: the real file is clean
        for label, add in plants.items():
            with self.subTest(plant=label):
                v, _l, _w = ast_audit(self.src + "\n\n" + add)
                self.assertTrue(v, "the audit did not go red on: " + label)

    def test_the_audit_is_red_on_a_write_inside_main_of_a_cloned_file(self):
        # the plant lands INSIDE an existing function, in a clone file on disk, and is read back from that file
        d = tempfile.mkdtemp(prefix="ip2-ast-")
        try:
            marker = "    joined = join(serial, folds, a.family)\n"
            self.assertEqual(self.src.count(marker), 1)
            clone = self.src.replace(marker, marker + "    open('/tmp/ip2-planted-write', 'w')\n")
            path = os.path.join(d, "join_clone.py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(clone)
            with open(path, encoding="utf-8") as fh:
                v, _l, _w = ast_audit(fh.read())
            self.assertTrue(any("outside write_json_lines (in main)" in x for x in v), v)
            self.assertFalse(os.path.exists("/tmp/ip2-planted-write"))
        finally:
            shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------------------------------------------- A3: the selftest


class TestA3FoundingSelftest(unittest.TestCase):
    CLOCK = "linux-6.8-clock.jsonl"

    def _scratch(self):
        d = tempfile.mkdtemp(prefix="ip2-selftest-")
        self.addCleanup(shutil.rmtree, d, True)
        for fn in os.listdir(STORE):
            if fn.endswith(".jsonl"):
                shutil.copy2(os.path.join(STORE, fn), os.path.join(d, fn))
        return d

    def _edit_r14(self, d, edit):
        """Rewrite the scratch store's R14 ROW line through `edit(row)`, or drop it and its GRADE lines when edit is None
        (and take it off its harvest's rows_stored, so the plant is still a store the validator accepts)."""
        path = os.path.join(d, self.CLOCK)
        with open(path, encoding="utf-8") as fh:
            events = [json.loads(ln) for ln in fh.read().split("\n") if ln]
        out, seen, harvest = [], 0, None
        for ev in events:
            if ev.get("id") == "LX68-CLK-R14" or ev.get("row") == "LX68-CLK-R14":
                seen += 1
                if edit is None:
                    if ev["ev"] == "ROW":
                        harvest = ev["provenance"]["harvest"]
                    continue
                if ev["ev"] == "ROW":
                    edit(ev)
            out.append(ev)
        self.assertGreaterEqual(seen, 2)  # the ROW and its GRADE were found
        for ev in out:
            if harvest and ev.get("ev") == "HARVEST" and ev["id"] == harvest:
                ev["rows_stored"] -= 1
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("".join(json.dumps(ev, ensure_ascii=False) + "\n" for ev in out))

    def _selftest(self, d):
        return _run("--selftest", "--store", d, "--root", REPO)

    def test_control_green_on_the_real_store(self):
        p = _run("--selftest")
        self.assertEqual(p.returncode, 0, p.stdout)
        out = p.stdout
        self.assertEqual(out.count("PASS (i)"), 2)
        self.assertEqual(out.count("PASS (ii)"), 2)
        self.assertEqual(out.count("PASS (iii)"), 2)
        self.assertNotIn("FAIL", out)
        self.assertIn("SELFTEST GREEN", out)
        # the citations the plan asks for: serial line 187 and tsc.c
        self.assertIn("line 187 GCON: [    0.000000] " + TSC_LINE, out)
        self.assertIn("arch/x86/kernel/tsc.c", out)

    def test_control_green_on_an_unmodified_scratch_copy(self):
        d = self._scratch()
        p = self._selftest(d)
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_plant_1_the_blinded_row_reds_items_i_and_ii_and_leaves_iii(self):
        d = self._scratch()

        def invert(row):
            self.assertEqual(row["check"]["kind"], "stamp_min")
            row["check"]["kind"] = "stamp_max"   # the direction inverted, the bound and the guard untouched
        self._edit_r14(d, invert)
        self.assertEqual(S.validate(S.load(d, REPO), git=False), [])   # the plant is a VALID store: only the join can see it
        p = self._selftest(d)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("SELFTEST RED: failed (i), (ii)", p.stdout)
        self.assertIn("FAIL (i)", p.stdout)
        self.assertIn("the known fault was not re-detected", p.stdout)
        self.assertIn("FAIL (ii)", p.stdout)
        self.assertNotIn("FAIL (iii)", p.stdout)
        self.assertIn("PASS (iii)", p.stdout)

    def test_plant_2_the_row_removed_reds_with_the_known_fault_was_not_re_detected(self):
        d = self._scratch()
        self._edit_r14(d, None)
        self.assertEqual(S.validate(S.load(d, REPO), git=False), [])
        p = self._selftest(d)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("the known fault was not re-detected", p.stdout)
        self.assertIn("row LX68-CLK-R14 is absent from the store", p.stdout)
        self.assertIn("SELFTEST RED", p.stdout)
        self.assertNotIn("PASS", p.stdout)

    def test_plant_3_the_guard_removed_reds_item_iii_only(self):
        d = self._scratch()

        def drop_guard(row):
            del row["check"]["when"]
        self._edit_r14(d, drop_guard)
        p = self._selftest(d)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("SELFTEST RED: failed (iii)", p.stdout)
        self.assertIn("PASS (i)", p.stdout)
        self.assertIn("PASS (ii)", p.stdout)

    def test_plant_4_the_bound_raised_past_the_corrected_stamp_reds_item_ii_only(self):
        d = self._scratch()

        def raise_bound(row):
            row["check"]["seconds"] = 0.5     # the corrected builds print 0.354 and 0.334: now below the bound
        self._edit_r14(d, raise_bound)
        p = self._selftest(d)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("SELFTEST RED: failed (ii)", p.stdout)
        self.assertIn("PASS (i)", p.stdout)

    def test_plant_5_a_row_that_flags_at_the_wrong_line_is_not_the_known_fault(self):
        d = self._scratch()

        def other_line(row):
            row["check"]["regex"] = "tsc: No reference"     # a different late line: line 188 on the broken build
        self._edit_r14(d, other_line)
        p = self._selftest(d)
        self.assertNotEqual(p.returncode, 0, p.stdout)
        self.assertIn("FAIL (i)", p.stdout)

    def test_the_selftest_wants_the_flag_on_line_187_not_merely_on_the_tsc_text(self):
        root = tempfile.mkdtemp(prefix="ip2-moved-")
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, J0))
        for rel in HELD:
            shutil.copy2(_p(rel), os.path.join(root, rel))
        moved = os.path.join(root, BASE)
        with open(moved, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        lines[186], lines[187] = lines[187], lines[186]    # the late-timer line is now line 188
        with open(moved, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        store = S.load(STORE, REPO)
        rc, out = J.selftest(store, S.fold(store), root)
        self.assertEqual(rc, 1, out)
        self.assertTrue(any(ln.lstrip().startswith("FAIL (i)") and "raw-basefl" in ln for ln in out), out)

    def test_the_selftest_names_an_unreadable_held_serial(self):
        empty_root = tempfile.mkdtemp(prefix="ip2-noroot-")
        self.addCleanup(shutil.rmtree, empty_root, True)
        rc, lines = J.selftest(S.load(STORE, REPO), S.fold(S.load(STORE, REPO)), empty_root)
        self.assertEqual(rc, 1)
        self.assertTrue(any("unreadable" in ln for ln in lines))
        self.assertEqual(sum(1 for ln in lines if ln.lstrip().startswith("FAIL")), 6)


if __name__ == "__main__":
    unittest.main()
