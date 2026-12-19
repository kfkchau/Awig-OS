# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an append-only file of graded expectation rows about the Linux a freestanding body hosts; eleven regression tests that pinned
# its size are re-pointed to its unmoved first lines, and this module grows a scratch copy of the folder three ways and edits its first
# lines eight ways to show the same eleven stay green under the growth and go red under the edits). NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-13 — THE LAST ELEVEN STORE PINS FOLLOW THE SEED, NOT THE STORE'S SIZE
(planning/exec/C9-MAINT-13-THE-LAST-ELEVEN-STORE-PINS-FOLLOW-THE-SEED-NOT-THE-STORES-SIZE.md, sha256
5a134da763ee21addcd6dbf8551d2884c8dd0ae96086ddc4c826938e60cacccd; archi :6871, mtr :6874; the C9-IP4 builder's stop, finding 2, probe 2).

HOST ONLY. No boot, no src, no qemu. Every store this module touches is a SCRATCH COPY of the store folder; planning/contracts is
hashed at import and after the module's last test and is never written. The three growths and the eight edits are written BY HAND below
(rule 16: a check that reads its own answer cannot fail); each cell of the matrix was run once on the real tests before it was written down.

  A2  GREEN UNDER GROWTH: the eleven named tests, run through unittest's own runner against a scratch copy of the store folder that has
      GROWN, each from a clean copy: A a new family file (1 PIN, 3 ROW with no check, 3 GRADE, 1 HARVEST); B one HAND grade on a seed row
      (the review pass); C one successor row with a guarded check in the clock file; then A, B and C together. The grown copy still passes
      `store.py --check` (the growth is lawful) and is not the seed (the growth is real).
  A3  RED BESIDE GREEN: each of the eleven, its green control on the unedited copy beside a RED under each edit of the seed that touches what
      it asserts; a test with no red cell at all is inert (plan stop condition b). The matrix is printed.

The seam: the three re-pointed modules read the store through their module-level `STORE`; this module points all three at the scratch copy
(the IP1 seed-prefix helper reads the same name), runs one named test, and puts the real path back.
"""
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
sys.path.insert(0, HERE)

STORE = os.path.join(REPO, "planning/contracts")
STORE_PY = os.path.join(REPO, "tools", "contract", "store.py")
IP1, IP2, IP5 = "test_c9_ip1_the_contract_store", "test_c9_ip2_the_contract_join", "test_c9_ip5_the_player"
ELEVEN = (
    (IP1, "TestRealStore", "test_a1_the_store_folder_is_planning_contracts_and_the_seed_is_unmoved"),
    (IP1, "TestRealStore", "test_a2_stored_grades_by_family_by_hand"),
    (IP1, "TestRealStore", "test_a2_checks_are_written_only_in_the_closed_vocabulary_and_counted"),
    (IP1, "TestRealStore", "test_a2_the_pin_names_both_trees_and_every_row_cites_one_of_them"),
    (IP1, "TestRealStore", "test_a2_the_cost_lines_carry_both_meters_and_the_unverified_mapping"),
    (IP1, "TestRealStore", "test_a1_cost_view_and_check_run_and_write_nothing"),
    (IP2, "TestA1RealStoreRealSerials", "test_checked_clock_rows_are_the_twelve_the_census_listed"),
    (IP2, "TestA1RealStoreRealSerials", "test_corrected_build_serials_are_all_ok"),
    (IP2, "TestA1RealStoreRealSerials", "test_spin_pair_r14_is_not_applicable_and_r11_is_awaited_not_served"),
    (IP5, "TestA8ThePinsPointAtTheSeed", "test_control_the_unmoved_store_and_the_lawful_growths_are_green"),
    (IP5, "TestA9TheSevenAreRestrictedToTheSeed", "test_the_real_store_is_covered_by_the_two_size_independent_properties"),
)


def _store_files_sha(d):
    """The sha256 of every regular file in a store folder (a folder beside the store files is not one)."""
    out = {}
    for f in sorted(os.listdir(d)):
        if os.path.isfile(os.path.join(d, f)):
            with open(os.path.join(d, f), "rb") as fh:
                out[f] = hashlib.sha256(fh.read()).hexdigest()
    return out


REAL_BEFORE = _store_files_sha(STORE)


def scratch_store(*changes):
    """A scratch copy of the real store (the *.jsonl files and the README, under a folder named planning/contracts) with each change applied.
    Returns (root_tmp, store_dir)."""
    tmp = tempfile.mkdtemp(prefix="m13-")
    d = os.path.join(tmp, "planning", "contracts")
    os.makedirs(d)
    for f in os.listdir(STORE):
        if os.path.isfile(os.path.join(STORE, f)):
            shutil.copy2(os.path.join(STORE, f), os.path.join(d, f))
    for ch in changes:
        ch(d)
    return tmp, d


# ======================================================================================================================
# the three growths, each applied to a store folder (appended lines only; every one is a lawful, valid event)
CLK_FILE = "linux-6.8-clock.jsonl"


def _lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().split("\n")[:-1]


def _append(dest, fn, events):
    with open(os.path.join(dest, fn), "a", encoding="utf-8") as fh:
        for e in events:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")


def variant_a(dest):
    pin = {"ev": "PIN", "family": "LX68-USBROAD", "day": "2026-10-10", "read_tree": "linux-v6.8.12-upstream",
           "read_detail": "a fixture family read from the lab's own v6.8.12 tree", "run_tree": "ubuntu-6.8.0-134-lab",
           "run_detail": "the lab guest's own vmlinuz", "hole": "a fixture family: the backport hole is the same one the seed names"}
    evs = [pin]
    for n in (1, 2, 3):
        evs.append({"ev": "ROW", "id": "LX68-USBROAD-R%d" % n, "family": "LX68-USBROAD",
                    "source": {"kind": "KERNEL", "tree": "linux-v6.8.12-upstream", "file": "drivers/usb/host/pci-quirks.c", "lines": "%d-%d" % (n * 10, n * 10 + 5)},
                    "path": "a fixture path %d" % n, "act": "a fixture act %d" % n, "condition": "a fixture condition", "prediction": "a fixture prediction",
                    "check": None, "provenance": {"class": "MODEL-READ", "head": "sonnet-5-5", "harvest": "H-ROAD-S1"},
                    "nondeterministic": False, "note": ""})
    for n in (1, 2, 3):
        evs.append({"ev": "GRADE", "row": "LX68-USBROAD-R%d" % n, "against": "C9-IP4", "grade": "UNTESTED", "record": None, "also": [],
                    "day": "2026-10-10", "graded_by": "MODEL", "head": "sonnet-5-5", "unreviewed": True, "strength": None, "note": "a fixture grade"})
    evs.append({"ev": "HARVEST", "id": "H-ROAD-S1", "families": ["LX68-USBROAD"], "head": "sonnet-5-5", "effort": None, "day": "2026-10-10",
                "rows": 3, "rows_stored": 3, "self_counted_tokens": 4000, "meter_total": 9000,
                "meter_mapping": "a fixture harvest of the plan's own growth", "grades": {"CONFIRMED": 0, "REFUTED": 0, "UNTESTED": 3}, "note": "fixture"})
    _append(dest, "linux-6.8.12-usb-road.jsonl", evs)


def variant_b(dest):
    """A hand grade on a seed row (the review pass), against the same record set, with a strength the model's grade did not carry."""
    g = next(json.loads(ln) for ln in _lines(os.path.join(dest, CLK_FILE)) if json.loads(ln).get("ev") == "GRADE" and json.loads(ln)["row"] == "LX68-CLK-R1")
    g.update(graded_by="HAND", head=None, unreviewed=False, strength="INDIRECT", note="reviewed by hand (a fixture of the plan's growth B)", day="2026-10-10")
    _append(dest, CLK_FILE, [g])


def variant_c(dest):
    """One successor row with a guarded check in the clock file (R18's text, a when-guard, a hand provenance)."""
    r = next(json.loads(ln) for ln in _lines(os.path.join(dest, CLK_FILE)) if json.loads(ln).get("ev") == "ROW" and json.loads(ln)["id"] == "LX68-CLK-R18")
    r.update(id="LX68-CLK-R18B", check={"kind": "line_absent", "regex": "Refined TSC clocksource calibration", "when": {"serial_has": "tsc: Fast TSC calibration failed"}},
             provenance={"class": "HAND"}, note="a guarded successor of R18 (a fixture of the plan's growth C)")
    _append(dest, CLK_FILE, [r])


GROWTHS = (('A', variant_a), ('B', variant_b), ('C', variant_c))


# ======================================================================================================================
# the eight edits of the seed's first lines (what the pins exist to catch), each applied to a store folder


def _edit_lines(d, fn, change):
    path = os.path.join(d, fn)
    ls = _lines(path)
    ls = change(ls)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(ls) + "\n")


def _find(ls, rid):
    return next(i for i, ln in enumerate(ls) if json.loads(ln).get("ev") == "ROW" and json.loads(ln)["id"] == rid)


def _without(ls, rid):
    return [ln for ln in ls if not (json.loads(ln).get("ev") == "ROW" and json.loads(ln)["id"] == rid)
            and not (json.loads(ln).get("ev") == "GRADE" and json.loads(ln)["row"] == rid)]


def edit_text(d):             # a seed row's quoted text edited (R14's act)
    def ch(ls):
        i = _find(ls, "LX68-CLK-R14"); e = json.loads(ls[i]); e["act"] += " (EDITED)"; ls[i] = json.dumps(e, ensure_ascii=False); return ls
    _edit_lines(d, CLK_FILE, ch)


def edit_drop_row(d):         # a seed row dropped with its grades (R16, an UNTESTED clock row, no check)
    _edit_lines(d, CLK_FILE, lambda ls: _without(ls, "LX68-CLK-R16"))


def edit_extra_row(d):        # an extra valid row inserted among the seed rows
    def ch(ls):
        i = _find(ls, "LX68-CLK-R1"); e = json.loads(ls[i]); e["id"] = "LX68-CLK-X9"; e["act"] = "an extra row among the seed rows"
        ls.insert(i + 1, json.dumps(e, ensure_ascii=False)); return ls
    _edit_lines(d, CLK_FILE, ch)


def edit_drop_grade(d):       # a seed grade dropped (R14's: the known-fault row falls back to UNTESTED)
    _edit_lines(d, CLK_FILE, lambda ls: [ln for ln in ls if not (json.loads(ln).get("ev") == "GRADE" and json.loads(ln)["row"] == "LX68-CLK-R14")])


def edit_moved(d):            # a seed line moved: the PIN and the first row swap places
    def ch(ls):
        ls[0], ls[1] = ls[1], ls[0]; return ls
    _edit_lines(d, CLK_FILE, ch)


def edit_drop_checked_row(d):  # a seed row that carries a check dropped with its grades (R13)
    _edit_lines(d, CLK_FILE, lambda ls: _without(ls, "LX68-CLK-R13"))


def edit_pin_tree(d):         # the PIN's read tree renamed
    def ch(ls):
        e = json.loads(ls[0]); assert e["ev"] == "PIN"; e["read_tree"] = "linux-v6.8.1-upstream"; ls[0] = json.dumps(e, ensure_ascii=False); return ls
    _edit_lines(d, CLK_FILE, ch)


def edit_harvest_meter(d):    # a cost line's platform meter total changed by one
    def ch(ls):
        i = next(k for k, ln in enumerate(ls) if json.loads(ln).get("ev") == "HARVEST")
        e = json.loads(ls[i]); e["meter_total"] += 1; ls[i] = json.dumps(e, ensure_ascii=False); return ls
    _edit_lines(d, CLK_FILE, ch)


EDITS = (("text", edit_text), ("drop-row", edit_drop_row), ("extra-row", edit_extra_row), ("drop-grade", edit_drop_grade),
         ("moved", edit_moved), ("drop-checked", edit_drop_checked_row), ("pin-tree", edit_pin_tree), ("harvest-meter", edit_harvest_meter))
EVERY_EDIT = {l for l, _ in EDITS}
# BY HAND (rule 16), written from what each test asserts, before the matrix was run: the edits that MUST turn each test red. The other
# cells are printed, not asserted. A test whose set were empty could not fail (plan stop condition b).
MUST_RED = {
    ELEVEN[0][2]: EVERY_EDIT,                                 # the seed's own lines are unmoved: every edit is an edit of a seed line
    ELEVEN[1][2]: {"drop-row", "drop-grade", "drop-checked"},  # the tallies of grades by family: a dropped row or grade moves them
    ELEVEN[2][2]: {"drop-checked"},                           # 20 checked rows (12 clock, 8 hand-over): a checked row dropped
    ELEVEN[3][2]: {"pin-tree"},                               # the PIN names both trees and every row cites one of them
    ELEVEN[4][2]: {"harvest-meter"},                          # the cost lines' meters, by hand
    ELEVEN[5][2]: {"harvest-meter", "moved"},                 # the head sums over the seed prefix; the real store passes its own check
    ELEVEN[6][2]: {"drop-checked"},                           # the twelve checked clock rows
    ELEVEN[7][2]: {"drop-checked"},                           # the corrected build's OK set is the twelve
    ELEVEN[8][2]: {"drop-checked"},                           # the spin pair's OK set is the twelve less R14 and R11
    ELEVEN[9][2]: EVERY_EDIT,                                 # the real store's seed prefix is the seed's
    ELEVEN[10][2]: {"moved"},                                 # the real store passes `store.py --check` (a PIN moved after its row is red)
}


def run_one(mod, cls, name, store_dir):
    """Run ONE named test through unittest's own runner with the three modules' `STORE` pointed at store_dir; returns (ok, why)."""
    mods = [__import__(m) for m in (IP1, IP2, IP5)]
    saved = [m.STORE for m in mods]
    for m in mods:
        m.STORE = store_dir
    try:
        res = unittest.TestResult()
        unittest.TestLoader().loadTestsFromName("%s.%s.%s" % (mod, cls, name)).run(res)
    finally:
        for m, s in zip(mods, saved):
            m.STORE = s
    ok = res.wasSuccessful() and res.testsRun == 1 and not res.skipped
    why = "" if ok else (" | ".join((t[1].strip().splitlines() or ["?"])[-1][:200] for t in res.failures + res.errors)
                         or "not run: %d run, %d skipped" % (res.testsRun, len(res.skipped)))
    return ok, why


def check_green(d):
    r = subprocess.run([sys.executable, STORE_PY, "--check", "--store", d, "--root", REPO], capture_output=True, text=True, cwd=REPO)
    return r.returncode == 0, r.stdout.strip()


_MATRIX = {}


def matrix():
    """{test name: {'control': (ok, why), edit label: (ok, why)}}, run once per process."""
    if not _MATRIX:
        for mod, cls, name in ELEVEN:
            cells = {}
            tmp, d = scratch_store()
            try:
                cells["control"] = run_one(mod, cls, name, d)
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            for label, edit in EDITS:
                tmp, d = scratch_store(edit)
                try:
                    cells[label] = run_one(mod, cls, name, d)
                finally:
                    shutil.rmtree(tmp, ignore_errors=True)
            _MATRIX[name] = cells
    return _MATRIX


# ======================================================================================================================
# A2 — green under growth


def store_counts(out):
    """(files, events, rows, grades) out of `store.py --check`'s own CHECK GREEN line, or None."""
    m = re.match(r"CHECK GREEN: (\d+) file\(s\), (\d+) event\(s\), (\d+) row\(s\), (\d+) grade\(s\)", out)
    return tuple(int(x) for x in m.groups()) if m else None


# C9-MAINT-14: what each growth ADDS to the store it grows, written by hand from what the variant appends (files, events, rows, grades).
# The totals the tests assert are the store AS FOUND (read from the unedited copy by `store.py --check` before the variant) plus these, so
# the real store can gain a file, a grade or a row and the five tests stay green; a variant that adds one more or one less than this is red.
ADDS = {"": (0, 0, 0, 0), "A": (1, 8, 3, 3), "B": (0, 1, 0, 1), "C": (0, 1, 1, 0), "ABC": (1, 10, 4, 4)}


class TestA2GreenUnderGrowth(unittest.TestCase):
    def _grow(self, labels):
        """A scratch copy of the real store as found, counted by `store.py --check`, then grown by the named variants and counted again.
        Returns (dir, base counts, grown counts)."""
        tmp, d = scratch_store()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        ok, out0 = check_green(d)
        self.assertTrue(ok, "the store as found must pass its own check: " + out0)
        base = store_counts(out0)
        for l, f in GROWTHS:
            if l in labels:
                f(d)
        ok, out = check_green(d)
        self.assertTrue(ok, "the growth must be a lawful one: " + out)
        return d, base, store_counts(out)

    def _eleven_green(self, d):
        bad = []
        for mod, cls, name in ELEVEN:
            ok, why = run_one(mod, cls, name, d)
            if not ok:
                bad.append("%s: %s" % (name, why))
        self.assertEqual(bad, [])

    def _grown_by(self, labels):
        d, base, grown = self._grow(labels)
        self.assertEqual(grown, tuple(b + a for b, a in zip(base, ADDS[labels])), "the variant must add exactly %s to %s" % (ADDS[labels], base))
        return d

    def test_the_unedited_copy_is_the_control(self):
        d, base, grown = self._grow("")
        ok, real = check_green(STORE)                                       # the copy reads as the real store does, whatever its size
        self.assertTrue(ok, real)
        self.assertEqual((store_counts(real), grown), (base, base))
        self._eleven_green(d)

    def test_growth_a_a_new_family_file(self):
        d = self._grown_by("A")                                             # the growth is real: a new file, 8 events more
        self.assertTrue(os.path.isfile(os.path.join(d, "linux-6.8.12-usb-road.jsonl")))
        self._eleven_green(d)

    def test_growth_b_a_hand_grade_on_a_seed_row(self):
        d = self._grown_by("B")                                             # one hand grade more
        self.assertEqual(len(_lines(os.path.join(d, CLK_FILE))), len(_lines(os.path.join(STORE, CLK_FILE))) + 1)
        self._eleven_green(d)

    def test_growth_c_a_guarded_successor_row_in_the_clock_file(self):
        d = self._grown_by("C")                                             # one row more, with its check
        self._eleven_green(d)

    def test_growth_a_b_and_c_together(self):
        d = self._grown_by("ABC")
        self._eleven_green(d)


# ======================================================================================================================
# A3 — red beside green on the eleven


class TestA3RedBesideGreenOnTheEleven(unittest.TestCase):
    def test_each_of_the_eleven_is_green_on_the_unedited_copy(self):
        m = matrix()
        for _mod, _cls, name in ELEVEN:
            self.assertTrue(m[name]["control"][0], (name, m[name]["control"][1]))

    def test_each_of_the_eleven_is_red_under_the_edits_that_touch_what_it_asserts(self):
        m = matrix()
        for _mod, _cls, name in ELEVEN:
            for label in sorted(MUST_RED[name]):
                self.assertFalse(m[name][label][0], "%s must be RED under the edit %r" % (name, label))

    def test_no_one_of_the_eleven_is_inert(self):
        m = matrix()
        for _mod, _cls, name in ELEVEN:
            self.assertTrue(MUST_RED[name], name)
            self.assertTrue(any(not m[name][l][0] for l, _ in EDITS), "%s shows no red cell at all (it cannot fail)" % name)

    def test_the_matrix_is_printed_for_the_record(self):
        m = matrix()
        rows = []
        for _mod, _cls, name in ELEVEN:
            rows.append("%-92s %s" % (name, "  ".join("%-6s" % ("green" if m[name][l][0] else "RED") for l in ["control"] + [l for l, _ in EDITS])))
        sys.stderr.write("\nA3 MATRIX  %-83s %s\n%s\n" % ("test", "  ".join("%-6s" % x for x in ["control"] + [l[:6] for l, _ in EDITS]), "\n".join(rows)))


class TestZTheRealStoreIsNotWritten(unittest.TestCase):
    def test_every_file_of_planning_contracts_is_the_one_this_module_started_with(self):
        self.assertEqual(_store_files_sha(STORE), REAL_BEFORE)


if __name__ == "__main__":
    unittest.main()
