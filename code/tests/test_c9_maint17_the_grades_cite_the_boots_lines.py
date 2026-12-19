# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a read-only script and an append-only file of graded expectation rows about the hosted Linux, and the rule that a
# grade cites the boot's own line of a held serial). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-17 — A GRADE CITES THE BOOT'S OWN LINE, NEVER THE HARNESS'S
(planning/exec/C9-MAINT-17-THE-GRADES-CITE-THE-BOOTS-OWN-LINES.md).

HOST ONLY. No boot, no src, no qemu, no ssh. A held serial carries, between the boot's own lines, the harness's progress and
summary lines, each beginning with a hash and a space. The store's record check accepted a cite on such a line (the line exists and
holds the quote). This unit adds a rule for NEW events (RECORD-ON-HARNESS-LINE, era-bounded by HARNESS_RECORD_ERA), a reader
(tools/contract/recordcheck.py) and a hand re-grade of the rows whose grades cited the harness; this module is SIZE-INDEPENDENT:
it copies no total, no row id, no grade id and no harvest id from the real store. Every expectation below is written by hand on a
fixture of this module's own (a five-line serial and a three-line store), or computed from the real store AS FOUND by a reader of
this module's own that shares no code with the tool.

  T1  the predicate: the store uses join.py's `is_harness_line` (the same function), and the two cannot diverge.
  T2  the era table: its files exist, their first lines are the bytes the table's digest names (the era cannot move silently).
  T3  the rule, on fixtures: a new grade on a harness line is refused (record and also), the same grade on the boot's line is
      accepted, a `#tag` boot line is not refused, a held event is not reached, an event past the era is, the refusal leaves the
      bytes of the store unchanged at `--append` and `--append-batch`, and through the CLI.
  T4  the reader on fixtures: held history printed and exit 0; a newest grade still on a harness line exit 1; a new event
      written around the tool exit 1 naming it.
  T5  the standing assertion, over the REAL store as found: the current fold carries no record on a harness line and every event
      past the era passes the rule.
  T6  the check can fail: every scenario of T3 and T4 is red on a clone of the tool that carries a plant.
"""
import contextlib
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
from contract import join as J  # noqa: E402
from contract import recordcheck as RC  # noqa: E402
from contract import store as S  # noqa: E402

STORE = os.path.join(REPO, "planning/contracts")
STORE_PY = os.path.join(REPO, "tools", "contract", "store.py")
RECORDCHECK_PY = os.path.join(REPO, "tools", "contract", "recordcheck.py")
FAM_FILE = "m17fix.jsonl"
FAM = "M17FIX"

# the fixture serial, typed by hand; the numbers below are counted by hand
SERIAL = [
    "# boot m17: ended=marker elapsed=1.0 s",                                          # 1  harness
    "GCON: [    0.100000] boot line one",                                              # 2  the boot's
    "# T+10 lines=2 bytes=40 last=  GCON: [    0.100000] boot line one",              # 3  harness, quotes the boot's line 2
    "#tag a boot line that begins a hash with no space after it",                      # 4  the boot's
    "GCON: [    0.200000] boot line two",                                              # 5  the boot's
]
EVDIR = "ev"
SPATH = EVDIR + "/serial.txt"
HARN = {"path": SPATH, "line": 3, "quote": "boot line one"}          # the harness's snapshot
HARN1 = {"path": SPATH, "line": 1, "quote": "ended=marker"}           # the harness's first line
BOOT = {"path": SPATH, "line": 2, "quote": "boot line one"}          # the boot's own line
TAG = {"path": SPATH, "line": 4, "quote": "#tag a boot line"}        # the boot's, begins `#` without the space
DAY = "2026-10-10"


def _pin():
    return {"ev": "PIN", "family": FAM, "day": DAY, "read_tree": "fix-read", "read_detail": "a fixture", "run_tree": "fix-run",
            "run_detail": "a fixture", "hole": "none, a fixture"}


def _row(n=1):
    return {"ev": "ROW", "id": "%s-R%d" % (FAM, n), "family": FAM, "source": {"kind": "KERNEL", "tree": "fix-read", "file": "x.c",
            "lines": "1"}, "path": "x", "act": "an act", "condition": "a condition", "prediction": "a prediction", "check": None,
            "provenance": {"class": "HAND"}, "nondeterministic": False, "note": ""}


def _grade(rec, also=(), grade="CONFIRMED", against="a1", n=1):
    return {"ev": "GRADE", "row": "%s-R%d" % (FAM, n), "against": against, "grade": grade, "record": dict(rec) if rec else None,
            "also": [dict(a) for a in also], "day": DAY, "graded_by": "HAND", "head": None, "unreviewed": False, "strength": None,
            "note": "a fixture grade"}


def _write_store(tmp, events):
    """A fixture: root/ev/serial.txt and store/m17fix.jsonl. Returns (store dir, root dir, store file path)."""
    root, store = os.path.join(tmp, "root"), os.path.join(tmp, "store")
    os.makedirs(os.path.join(root, EVDIR))
    os.makedirs(store)
    with open(os.path.join(root, SPATH), "w", encoding="utf-8") as fh:
        fh.write("\n".join(SERIAL) + "\n")
    path = os.path.join(store, FAM_FILE)
    with open(path, "wb") as fh:
        fh.write(b"".join((json.dumps(e, ensure_ascii=False) + "\n").encode("utf-8") for e in events))
    return store, root, path


@contextlib.contextmanager
def _era(mod, table):
    old = mod.HARNESS_RECORD_ERA
    mod.HARNESS_RECORD_ERA = dict(table)
    try:
        yield
    finally:
        mod.HARNESS_RECORD_ERA = old


def _rules(problems):
    return [p.rule for p in problems]


def _bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


# ------------------------------------------------------------------------------------------ the scenarios, one function each
# Each takes a store module M (the real tool, or a clone that carries a plant) and RAISES AssertionError when M does not behave as
# the plan says. The tests run them on the real tool; T6 runs them on the plants and demands the AssertionError.


def sc_new_harness_cite_refused(M):
    """The fixture's first two lines are held (era 2); the grade at line 3 is NEW and cites the harness's line: refused, naming the
    event and the cite. The same grade on the boot's line is accepted (the green control)."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN)])
        with _era(M, {FAM_FILE: 2}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert _rules(pr) == ["RECORD-ON-HARNESS-LINE"], [str(p) for p in pr]
        msg = str(pr[0])
        assert FAM_FILE + ":3" in msg and SPATH in msg and "line 3" in msg, msg
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(BOOT)])
        with _era(M, {FAM_FILE: 2}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert pr == [], [str(p) for p in pr]


def sc_also_refused(M):
    """A harness line in `also` is refused, named by its label; the record on the boot's line beside it is not the offender."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(BOOT, also=[BOOT, HARN1])])
        with _era(M, {FAM_FILE: 2}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert _rules(pr) == ["RECORD-ON-HARNESS-LINE"] and "also[1]" in str(pr[0]) and "line 1" in str(pr[0]), [str(p) for p in pr]


def sc_tag_line_is_not_refused(M):
    """A boot line that begins `#` with no space after it is the boot's: a new grade citing it is accepted."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(TAG)])
        with _era(M, {FAM_FILE: 2}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert pr == [], [str(p) for p in pr]


def sc_held_event_is_not_reached(M):
    """The same file with the era at 3: the harness-line grade at line 3 is held history and is not reached; with the era table
    emptied the same file is red (the era is load-bearing)."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN)])
        with _era(M, {FAM_FILE: 3}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert pr == [], [str(p) for p in pr]
        with _era(M, {}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert _rules(pr) == ["RECORD-ON-HARNESS-LINE"], [str(p) for p in pr]


def sc_the_era_line_splits_held_from_new(M):
    """Two harness-line grades, at lines 3 and 4, era 3: only the one at line 4 is named."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN), _grade(HARN, against="a2")])
        with _era(M, {FAM_FILE: 3}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert _rules(pr) == ["RECORD-ON-HARNESS-LINE"] and FAM_FILE + ":4" in str(pr[0]) and FAM_FILE + ":3" not in str(pr[0]), \
            [str(p) for p in pr]


def sc_an_untested_grade_cites_nothing(M):
    """An UNTESTED grade carries no record: nothing for the rule to read, and no violation."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(None, grade="UNTESTED")])
        with _era(M, {FAM_FILE: 2}):
            pr = M.validate(M.Store(store, root).load(), git=False)
        assert pr == [], [str(p) for p in pr]


def sc_the_append_refuses_and_leaves_the_bytes(M):
    """`append_events` (the one writer behind --append and --append-batch): a harness-line grade is refused and the file is byte
    for byte as it was; a batch of one good and one bad grade is refused whole; a good grade alone is written."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, path = _write_store(tmp, [_pin(), _row()])
        before = _bytes(path)
        with _era(M, {FAM_FILE: 2}):
            pr = M.append_events([(path, _grade(HARN))], store, root)
            assert _rules(pr) == ["RECORD-ON-HARNESS-LINE"], [str(p) for p in pr]
            assert _bytes(path) == before
            pr = M.append_events([(path, _grade(BOOT, against="a2")), (path, _grade(HARN, against="a3"))], store, root)
            assert _rules(pr) == ["RECORD-ON-HARNESS-LINE"], [str(p) for p in pr]
            assert _bytes(path) == before, "a batch with one bad grade must write nothing"
            pr = M.append_events([(path, _grade(BOOT, against="a2"))], store, root)
            assert pr == [], [str(p) for p in pr]
            after = _bytes(path)
            assert after.startswith(before) and after.count(b"\n") == before.count(b"\n") + 1


SCENARIOS = (sc_new_harness_cite_refused, sc_also_refused, sc_tag_line_is_not_refused, sc_held_event_is_not_reached,
             sc_the_era_line_splits_held_from_new, sc_an_untested_grade_cites_nothing, sc_the_append_refuses_and_leaves_the_bytes)


def sc_reader_held_history_is_not_a_failure(R):
    """R is the recordcheck module. A harness-line grade at line 3 (held, era 3) then a boot-line grade of the same record set at
    line 4: held=1, new=0, current fold 0 rows, exit 0. The same without the later grade: the current fold carries it, exit 1."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN), _grade(BOOT)])
        with _era(R.S, {FAM_FILE: 3}):
            res = R.scan(store, root)
            lines, rc = R.report(res)
        assert (len(res["held"]), len(res["new"]), len(res["current"]), res["rows"], rc) == (1, 0, 0, [], 0), (res, lines)
        assert any(ln.startswith("RECORDCHECK GREEN") for ln in lines), lines
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN)])
        with _era(R.S, {FAM_FILE: 3}):
            res = R.scan(store, root)
            lines, rc = R.report(res)
        assert (len(res["held"]), len(res["new"]), len(res["current"]), res["rows"], rc) == (1, 0, 1, [FAM + "-R1"], 1), (res, lines)


def sc_reader_a_new_event_written_around_the_tool_is_red(R):
    """A harness-line grade past the era (the file was written without the tool): listed under NEW, exit 1, the event named; the
    same grade on the boot's line: exit 0."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN)])
        with _era(R.S, {FAM_FILE: 2}):
            res = R.scan(store, root)
            lines, rc = R.report(res)
        assert (len(res["held"]), len(res["new"]), rc) == (0, 1, 1), (res, lines)
        assert any(FAM_FILE + ":3" in ln for ln in lines), lines
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(BOOT)])
        with _era(R.S, {FAM_FILE: 2}):
            res = R.scan(store, root)
            _lines, rc = R.report(res)
        assert (len(res["held"]), len(res["new"]), len(res["current"]), rc) == (0, 0, 0, 0), res


def sc_reader_judges_each_record_set_by_its_newest_grade(R):
    """Two record sets of one row: `a1` on a harness line (held) and `a2` on a boot line. The newest grade of a1 is the harness's,
    so the row is carried; a later a1 grade on the boot's line clears it."""
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN), _grade(BOOT, against="a2")])
        with _era(R.S, {FAM_FILE: 4}):
            res = R.scan(store, root)
        assert res["rows"] == [FAM + "-R1"] and len(res["current"]) == 1 and res["current"][0]["against"] == "a1", res
    with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
        store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN), _grade(BOOT, against="a2"), _grade(BOOT)])
        with _era(R.S, {FAM_FILE: 4}):
            res = R.scan(store, root)
        _l, rc = R.report(res)
        assert res["rows"] == [] and len(res["held"]) == 1 and rc == 0, (res, rc)


READER_SCENARIOS = (sc_reader_held_history_is_not_a_failure, sc_reader_a_new_event_written_around_the_tool_is_red,
                    sc_reader_judges_each_record_set_by_its_newest_grade)


# ------------------------------------------------------------------------------------------ plants: clones of the tools


def _load_clone(path, name, replacements):
    """A clone of a tool with textual changes, loaded as a module of the `contract` package from a scratch file (removed once
    loaded). Each anchor is asserted to occur exactly once, so a plant cannot silently be a no-op."""
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    for old, new in replacements:
        assert src.count(old) == 1, "the plant's anchor must occur exactly once in %s: %r" % (os.path.basename(path), old)
        src = src.replace(old, new)
    with tempfile.TemporaryDirectory(prefix="m17-plant-") as d:
        p = os.path.join(d, name + ".py")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(src)
        spec = importlib.util.spec_from_file_location("contract." + name, p)    # a module of the package: `from . import join` works
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    return mod


RULE_ANCHOR = "                if event_is_new(fn, ln):\n                    for lab, rec, _text in harness_cites("
PRED_ANCHOR = "    return _join_module().is_harness_line(ln)"
ERA_ANCHOR = "    return lineno > HARNESS_RECORD_ERA.get(fn, 0)"
RED_ANCHOR = '    red = bool(res["new"] or res["current"])'


def _failures(scenarios, mod):
    out = []
    for sc in scenarios:
        try:
            sc(mod)
        except AssertionError:
            out.append(sc.__name__)
    return out


# ------------------------------------------------------------------------------------------ the real store, read raw


def _store_files():
    return sorted(f for f in os.listdir(STORE) if f.endswith(".jsonl"))


def _raw_events():
    """[(file, lineno, event)] in the store's own order, parsed here with no help from the tool."""
    out = []
    for fn in _store_files():
        with open(os.path.join(STORE, fn), "rb") as fh:
            ls = fh.read().decode("utf-8").split("\n")
        if ls and ls[-1] == "":
            ls.pop()
        for i, ln in enumerate(ls, 1):
            out.append((fn, i, json.loads(ln)))
    return out


def _raw_cites(ev):
    return ([ev["record"]] if ev.get("record") else []) + list(ev.get("also") or [])


def _raw_line(rec):
    with open(os.path.join(REPO, rec["path"]), "rb") as fh:
        ls = fh.read().decode("utf-8", errors="replace").split("\n")
    return ls[rec["line"] - 1]


def _on_harness_line(rec):
    return _raw_line(rec)[:2] == "# "


class TestT1ThePredicate(unittest.TestCase):
    def test_the_store_uses_the_joins_function(self):
        self.assertIs(S._join_module().is_harness_line, J.is_harness_line)
        self.assertIs(S._join_module(), J)

    def test_the_two_agree_on_every_shape_of_line(self):
        for ln in ("# T+10 lines=2", "# ", "#", "#x", "#tag a boot line", " # x", "", "GCON: [    0.1] # x", "\t# x", "## x", "# \n"):
            self.assertEqual(S.is_harness_line(ln), J.is_harness_line(ln), ln)
        self.assertTrue(S.is_harness_line("# FREE-BEFORE: total=1"))
        self.assertFalse(S.is_harness_line("#tag a boot line"))
        self.assertFalse(S.is_harness_line("GCON: [    0.1] boot"))

    def test_the_store_carries_no_definition_of_its_own(self):
        with open(STORE_PY, encoding="utf-8") as fh:
            src = fh.read()
        self.assertEqual(src.count('"# "'), 0, "the store must not restate the join's predicate")
        self.assertEqual(src.count("[:2]"), 0)


class TestT2TheEra(unittest.TestCase):
    def test_every_file_of_the_era_exists_and_its_first_lines_are_the_digested_bytes(self):
        self.assertEqual(set(S.HARNESS_RECORD_ERA), set(S.HARNESS_RECORD_ERA_SHA256))
        self.assertTrue(S.HARNESS_RECORD_ERA, "an empty era table is the rule applied to the whole history")
        for fn, n in sorted(S.HARNESS_RECORD_ERA.items()):
            path = os.path.join(STORE, fn)
            self.assertTrue(os.path.isfile(path), fn)
            data = _bytes(path)
            head = b"\n".join(data.split(b"\n")[:n]) + b"\n"
            self.assertGreaterEqual(data.count(b"\n"), n, "%s has fewer lines than its era: the history shrank" % fn)
            self.assertEqual(hashlib.sha256(head).hexdigest(), S.HARNESS_RECORD_ERA_SHA256[fn],
                             "%s: the first %d lines are not the bytes the era was measured on" % (fn, n))

    def test_the_digest_can_fail(self):
        fn = sorted(S.HARNESS_RECORD_ERA)[0]
        n = S.HARNESS_RECORD_ERA[fn]
        data = _bytes(os.path.join(STORE, fn))
        flipped = data.replace(b"{", b"[", 1)
        head = b"\n".join(flipped.split(b"\n")[:n]) + b"\n"
        self.assertNotEqual(hashlib.sha256(head).hexdigest(), S.HARNESS_RECORD_ERA_SHA256[fn])

    def test_event_is_new_splits_at_the_count(self):
        fn = sorted(S.HARNESS_RECORD_ERA)[0]
        n = S.HARNESS_RECORD_ERA[fn]
        self.assertFalse(S.event_is_new(fn, n))
        self.assertFalse(S.event_is_new(fn, 1))
        self.assertTrue(S.event_is_new(fn, n + 1))
        self.assertTrue(S.event_is_new("a-family-not-in-the-table.jsonl", 1))


class TestT3TheRule(unittest.TestCase):
    def test_each_scenario_holds_on_the_real_tool(self):
        for sc in SCENARIOS:
            with self.subTest(sc.__name__):
                sc(S)

    def _cli(self, args, tmp_store=None):
        return subprocess.run([sys.executable, STORE_PY] + args, capture_output=True, text=True, timeout=120)

    def test_the_cli_refuses_a_new_harness_grade_at_append_and_at_append_batch_and_check(self):
        # the fixture file is not in the era table, so every line of it is new
        with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
            store, root, path = _write_store(tmp, [_pin(), _row()])
            base = _bytes(path)
            r = self._cli(["--store", store, "--root", root, "--no-git", "--append", FAM_FILE, json.dumps(_grade(HARN))])
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("RECORD-ON-HARNESS-LINE", r.stdout)
            self.assertIn(FAM_FILE + ":3", r.stdout)
            self.assertIn("NOT APPENDED", r.stdout)
            self.assertEqual(_bytes(path), base)
            batch = os.path.join(tmp, "batch.jsonl")
            with open(batch, "w", encoding="utf-8") as fh:
                for g in (_grade(BOOT, against="a2"), _grade(HARN, against="a3")):
                    fh.write(json.dumps({"file": FAM_FILE, "event": g}) + "\n")
            r = self._cli(["--store", store, "--root", root, "--no-git", "--append-batch", batch])
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("RECORD-ON-HARNESS-LINE", r.stdout)
            self.assertEqual(_bytes(path), base, "the batch is refused whole")
            # the green controls: the same grades on the boot's lines, and the `#tag` boot line
            with open(batch, "w", encoding="utf-8") as fh:
                for g in (_grade(BOOT, against="a2"), _grade(TAG, against="a3")):
                    fh.write(json.dumps({"file": FAM_FILE, "event": g}) + "\n")
            r = self._cli(["--store", store, "--root", root, "--no-git", "--append-batch", batch])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(_bytes(path).count(b"\n"), base.count(b"\n") + 2)
            r = self._cli(["--store", store, "--root", root, "--no-git", "--check"])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("CHECK GREEN", r.stdout)

    def test_the_cli_check_names_a_harness_grade_written_around_the_tool(self):
        with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
            store, root, _path = _write_store(tmp, [_pin(), _row(), _grade(HARN)])
            r = self._cli(["--store", store, "--root", root, "--no-git", "--check"])
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("RECORD-ON-HARNESS-LINE", r.stdout)
            self.assertIn(FAM_FILE + ":3", r.stdout)

    def test_a_refused_grade_on_the_real_store_copy_leaves_every_file_as_it_was(self):
        """The rule on the real store AS FOUND, copied: a new grade on a harness line the store itself holds is refused; the same
        grade on the boot's first line carrying the same quote is accepted. The copy has no git, so --no-git."""
        held = None
        for fn, ln, ev in _raw_events():
            if ev["ev"] == "GRADE":
                for rec in _raw_cites(ev):
                    if _on_harness_line(rec):
                        held = (fn, ev, rec)
                        break
            if held:
                break
        self.assertIsNotNone(held, "the store as found holds no harness-line cite: this plant has nothing to copy (it is a control)")
        fn, ev, rec = held
        with open(os.path.join(REPO, rec["path"]), "rb") as fh:
            ls = fh.read().decode("utf-8", errors="replace").split("\n")
        boot_line = next(i for i, t in enumerate(ls, 1) if t[:2] != "# " and rec["quote"] in t)
        with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
            dest = os.path.join(tmp, "store")
            os.makedirs(dest)
            for f in _store_files():
                with open(os.path.join(dest, f), "wb") as out:
                    out.write(_bytes(os.path.join(STORE, f)))
            before = {f: _bytes(os.path.join(dest, f)) for f in _store_files()}
            row = ev["row"]
            bad = dict(_grade(None), row=row, record=dict(rec), against="m17-plant")
            good = dict(bad, record=dict(rec, line=boot_line))
            r = self._cli(["--store", dest, "--root", REPO, "--no-git", "--append", fn, json.dumps(bad)])
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("RECORD-ON-HARNESS-LINE", r.stdout)
            self.assertEqual({f: _bytes(os.path.join(dest, f)) for f in _store_files()}, before)
            r = self._cli(["--store", dest, "--root", REPO, "--no-git", "--append", fn, json.dumps(good)])
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = self._cli(["--store", dest, "--root", REPO, "--no-git", "--check"])
            self.assertEqual(r.returncode, 0, "the held history must not be reached: " + r.stdout)
            # and with the era emptied, the same copy is red on the held events: the era is load-bearing
            with _era(S, {}):
                pr = S.validate(S.Store(dest, REPO).load(), git=False)
            self.assertIn("RECORD-ON-HARNESS-LINE", _rules(pr))


class TestT4TheReader(unittest.TestCase):
    def test_each_reader_scenario_holds_on_the_real_tool(self):
        for sc in READER_SCENARIOS:
            with self.subTest(sc.__name__):
                sc(RC)

    def test_the_cli_exits_one_on_a_new_event_and_zero_on_a_boot_line(self):
        with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
            store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(HARN)])
            r = subprocess.run([sys.executable, RECORDCHECK_PY, "--store", store, "--root", root], capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn(FAM_FILE + ":3", r.stdout)
            self.assertIn("RECORDCHECK RED", r.stdout)
        with tempfile.TemporaryDirectory(prefix="m17-") as tmp:
            store, root, _p = _write_store(tmp, [_pin(), _row(), _grade(BOOT)])
            r = subprocess.run([sys.executable, RECORDCHECK_PY, "--store", store, "--root", root], capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("RECORDCHECK GREEN", r.stdout)

    def test_the_reader_agrees_with_this_modules_own_raw_count_on_the_real_store(self):
        raw_held = 0
        for fn, ln, ev in _raw_events():
            if ev["ev"] == "GRADE":
                for rec in _raw_cites(ev):
                    if _on_harness_line(rec):
                        raw_held += 1 if not S.event_is_new(fn, ln) else 0
        res = RC.scan(STORE, REPO)
        self.assertEqual(len(res["held"]), raw_held)
        self.assertEqual(res["problems"], [])


class TestT5TheStandingAssertion(unittest.TestCase):
    def test_the_current_fold_carries_no_record_on_a_harness_line(self):
        newest = {}
        for fn, ln, ev in _raw_events():
            if ev["ev"] == "GRADE":
                newest[(ev["row"], ev["against"])] = (fn, ln, ev)
        offenders = ["%s:%d %s %s" % (fn, ln, row, against) for (row, against), (fn, ln, ev) in sorted(newest.items())
                     for rec in _raw_cites(ev) if _on_harness_line(rec)]
        self.assertEqual(offenders, [], "the newest grade of a record set still cites the harness's line")
        res = RC.scan(STORE, REPO)
        self.assertEqual(res["current"], [])
        self.assertEqual(res["rows"], [])

    def test_every_event_past_the_era_passes_the_rule(self):
        for fn, ln, ev in _raw_events():
            if ev["ev"] == "GRADE" and S.event_is_new(fn, ln):
                for rec in _raw_cites(ev):
                    self.assertFalse(_on_harness_line(rec), "%s:%d cites a harness line past the era" % (fn, ln))
        problems = S.validate(S.load(STORE, REPO), git=False)
        self.assertNotIn("RECORD-ON-HARNESS-LINE", _rules(problems), [str(p) for p in problems if p.rule == "RECORD-ON-HARNESS-LINE"])

    def test_the_reader_exits_zero_on_the_real_store(self):
        r = subprocess.run([sys.executable, RECORDCHECK_PY], capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout[-2000:] + r.stderr[-500:])
        self.assertIn("RECORDCHECK GREEN", r.stdout)

    def test_every_held_history_event_lies_inside_its_files_era(self):
        for fn, ln, ev in _raw_events():
            if ev["ev"] == "GRADE" and any(_on_harness_line(rec) for rec in _raw_cites(ev)):
                self.assertFalse(S.event_is_new(fn, ln), "%s:%d" % (fn, ln))


class TestT6TheChecksCanFail(unittest.TestCase):
    def test_the_rule_removed_is_red(self):
        mod = _load_clone(STORE_PY, "store_plant_norule", [(RULE_ANCHOR, "                if False:\n                    for lab, rec, _text in harness_cites(")])
        self.assertEqual(_failures(SCENARIOS, mod), ["sc_new_harness_cite_refused", "sc_also_refused", "sc_held_event_is_not_reached",
                                                      "sc_the_era_line_splits_held_from_new", "sc_the_append_refuses_and_leaves_the_bytes"])

    def test_the_era_that_calls_everything_new_is_red(self):
        mod = _load_clone(STORE_PY, "store_plant_allnew", [(ERA_ANCHOR, "    return True")])
        self.assertEqual(_failures(SCENARIOS, mod), ["sc_held_event_is_not_reached", "sc_the_era_line_splits_held_from_new"])

    def test_the_era_that_calls_everything_held_is_red(self):
        mod = _load_clone(STORE_PY, "store_plant_allheld", [(ERA_ANCHOR, "    return False")])
        self.assertEqual(_failures(SCENARIOS, mod), ["sc_new_harness_cite_refused", "sc_also_refused", "sc_held_event_is_not_reached",
                                                      "sc_the_era_line_splits_held_from_new", "sc_the_append_refuses_and_leaves_the_bytes"])

    def test_a_predicate_too_wide_is_red(self):
        mod = _load_clone(STORE_PY, "store_plant_wide", [(PRED_ANCHOR, '    return ln[:1] == "#"')])
        self.assertEqual(_failures(SCENARIOS, mod), ["sc_tag_line_is_not_refused"])

    def test_a_predicate_removed_is_red(self):
        mod = _load_clone(STORE_PY, "store_plant_nopred", [(PRED_ANCHOR, "    return False")])
        self.assertEqual(_failures(SCENARIOS, mod), ["sc_new_harness_cite_refused", "sc_also_refused", "sc_held_event_is_not_reached",
                                                      "sc_the_era_line_splits_held_from_new", "sc_the_append_refuses_and_leaves_the_bytes"])

    def test_a_reader_that_never_fails_is_red(self):
        mod = _load_clone(RECORDCHECK_PY, "recordcheck_plant_green", [(RED_ANCHOR, "    red = False")])
        self.assertEqual(_failures(READER_SCENARIOS, mod), ["sc_reader_held_history_is_not_a_failure",
                                                             "sc_reader_a_new_event_written_around_the_tool_is_red"])

    def test_a_reader_that_fails_on_history_is_red(self):
        mod = _load_clone(RECORDCHECK_PY, "recordcheck_plant_history", [(RED_ANCHOR, '    red = bool(res["new"] or res["current"] or res["held"])')])
        self.assertEqual(_failures(READER_SCENARIOS, mod), ["sc_reader_held_history_is_not_a_failure",
                                                             "sc_reader_judges_each_record_set_by_its_newest_grade"])


if __name__ == "__main__":
    unittest.main()
