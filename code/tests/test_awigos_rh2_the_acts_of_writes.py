# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library reader that lists every row after the cut of a copy of the record with the act of the write the row belongs to, the one decider's answer for it at the row's line and at the last line, and a class; over constructed copies written to a scratch folder).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RH2 version 2 part 1 - THE READER OF THE ACTS OF THE WRITES (tools/constitution/write_acts.py), over constructed copies.

Host only; the reader and the loop are tree files; the copies are written to a scratch folder. It boots no guest and owes no boot-guard line.

  TestStatic        headers; standard library only; nothing runs at import; no module is loaded by its file path; no other file of the package calls the reader (it is run once over a copy, never in the chain, never by the checker)
  TestTheList       a constructed copy: every row after the cut in exactly one class, each class shown (ALLOWED, ORDER, HOLE, FORM, NO BIRTH, LISTED), the sum of the classes equals the rows after the cut, the counts by form
  TestTheRun        two runs byte-equal; the copy's files unchanged; a row the write cannot be told for is UNCLASSED and the run ends non-zero
  TestSuiteEntry    tests/suite_classes.py names this module once, tree-bound, with the reader's path as its binding read.
"""
import glob
import hashlib
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
READER_PATH = os.path.join(REPO, "tools", "constitution", "write_acts.py")

import test_awigos_gl1_gate_loop as gl1
from tools.constitution import write_acts as wa

sc, loop = gl1.sc, gl1.loop


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class TestStatic(unittest.TestCase):
    def test_the_headers_and_the_standard_library(self):
        for p in (READER_PATH, os.path.join(HERE, "test_awigos_rh2_the_acts_of_writes.py")):
            src = read(p)
            self.assertIn("NON-GOAL: no offensive capability", src.split('"""')[0], p)
            self.assertIn("Awig OS provenance", "\n".join(src.split("\n")[:3]), p)
        src = read(READER_PATH)
        self.assertIn("sys.dont_write_bytecode = True", src)
        self.assertIsNone(re.search(r"^\s*(import|from)\s+(numpy|requests|yaml|pandas)", src, re.M))

    def test_no_module_is_loaded_by_its_file_path_and_nothing_runs_at_import(self):
        src = read(READER_PATH)
        for loader in ("spec_from_file_location", "SourceFileLoader", "run_path", "load_source", "subprocess"):
            self.assertNotIn(loader, src)
        cp = subprocess.run([sys.executable, "-I", "-B", "-c", "import sys; sys.path.insert(0, %r); import tools.constitution.write_acts" % REPO], capture_output=True, text=True, cwd=tempfile.gettempdir())
        self.assertEqual((cp.returncode, cp.stdout, cp.stderr), (0, "", ""))

    def test_no_other_file_of_the_package_calls_the_reader(self):
        for p in glob.glob(os.path.join(REPO, "tools", "constitution", "*.py")) + glob.glob(os.path.join(REPO, "tools", "refound", "*.py")):
            if os.path.basename(p) != "write_acts.py":
                self.assertNotIn("write_acts", read(p), p)


class Frame(unittest.TestCase):
    """A constructed copy: part A's world (the rule RM: actor ann, operation read, object C, target doc), the things x, y, z each with a region of its own that holds itself, x listed by C before the cut; the cut (the birth of the
    recording office); then, in this order, the rows of LABELS."""

    D = sc.line_form.Detailed
    LABELS = ("draft", "rx-region", "rx-holds", "rx-decide", "grant-draft", "b11", "b11-place", "b11-region", "b11-holds", "member-holds", "made-by", "any-action", "allowed", "order", "y-in-c", "hole", "form")

    @classmethod
    def entries(cls, grant=True):
        h = gl1.TestMB1MembershipReadAtTheActsLine
        rule = lambda name: {"actor": sc.CREATOR, "action": loop.DRAFT, "object": name, "target": name}
        act = lambda obj: {"actor": "ann", "action": "read", "object": obj, "target": "doc"}
        before = [h.birth(w) for w in ("CREATE-RULE", loop.DRAFT, "any-action", "made-by", "sp", "m1", "z")] + ([h.birth("GRANT")] if grant else [])
        for t in ("x", "y", "z"):
            before += [h.region("object", t), h.holding("object", t, t)]
        before += [h.holding("object", "x", "C"), h.birth("recording-office")]
        after = [rule("RX"), h.region("object", "RX"), h.holding("object", "RX", "RX"), {"actor": sc.CREATOR, "action": loop.DECIDE, "object": "RX", "target": "RX"}, rule("GRANT/read/C"),
                 {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "b11"}, h.link("b11", "sp", "EM"), h.region("object", "b11"), h.holding("object", "b11", "b11"),
                 h.holding("object", "m1", "C"), {"actor": sc.CREATOR, "action": "made-by", "object": "m1", "target": "C"}, {"actor": "ann", "action": "any-action", "object": "m1", "target": "C"},
                 act("x"), act("y"), h.holding("object", "y", "C"), act("z"), act("q")]
        return before, after

    def copy(self, workdir, grant=True, extra_after=()):
        before, after = self.entries(grant)
        h = gl1.TestMB1MembershipReadAtTheActsLine()
        pre = before + after + list(extra_after)
        end = len(sc.rs.vw.SEEDS) + len(sc.rs.ACTS) + 3 + len(h.NAMES) + 8 + 5 + len(pre) + 1
        rows = h.rows({end: h.birth("end-pad")}, end, pre=pre)
        rows = rows[:-1]          # the padding birth is not a row of the copy
        gl1.write_candidate(workdir, rows)
        return workdir


class TestTheList(Frame):
    def run_copy(self, **kw):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = self.copy(tmp.name, **kw)
        out = os.path.join(tmp.name, "out")
        total, by_class, unclassed = wa.run(d, out)
        rows = [ln.rstrip("\n").split("\t") for ln in read(os.path.join(out, "WRITE-ACTS.tsv")).split("\n")[2:] if ln]
        return total, by_class, unclassed, rows, out

    def test_every_row_after_the_cut_is_in_exactly_one_class_and_the_sum_is_the_rows_after_the_cut(self):
        total, by_class, unclassed, rows, out = self.run_copy()
        self.assertEqual((total, len(rows), unclassed), (len(self.LABELS), len(self.LABELS), []))
        self.assertEqual(sum(by_class.values()), total)
        self.assertEqual(sorted(set(r[-1] for r in rows)), sorted(by_class))
        self.assertEqual(len(set(r[0] for r in rows)), total)          # one line for each row, none twice
        counts = read(os.path.join(out, "WRITE-ACTS-COUNTS.txt"))
        self.assertIn("rows after the cut\t%d\n" % total, counts)
        self.assertIn("sum of the classes\t%d\n" % total, counts)

    def test_each_class_is_shown_by_the_row_that_means_it(self):
        _t, _b, _u, rows, _o = self.run_copy()
        by = dict(zip(self.LABELS, rows))
        self.assertEqual(by["allowed"][-1], wa.ALLOWED)          # x is listed by C before the line
        self.assertEqual(by["order"][-1], wa.ORDER)          # y is listed by C only at the next row: refused at its line, allowed at the last
        self.assertEqual(by["hole"][-1], wa.HOLE)          # z is never listed: refused at its line and at the last
        self.assertEqual(by["form"][-1], wa.FORM)          # q is born by the act's own row, no region: refused by form
        self.assertEqual(by["any-action"][-1], wa.LISTED)
        self.assertEqual(by["order"][11:14] + by["order"][14:17], ["REFUSE", "L4", "membership", "ALLOW", "RM", "membership"])
        self.assertEqual(by["hole"][11:17], ["REFUSE", "L4", "membership", "REFUSE", "L4", "membership"])
        self.assertEqual(by["form"][13], "form")

    def test_the_forms_the_writes_were_told_by(self):
        _t, _b, _u, rows, _o = self.run_copy()
        by = dict(zip(self.LABELS, rows))
        form = lambda label: by[label][5]
        self.assertEqual([form(l) for l in ("draft", "rx-region", "rx-holds", "rx-decide", "grant-draft")], [loop.FORM_RULE] * 5)
        self.assertEqual(by["grant-draft"][8], "GRANT")
        self.assertEqual(by["draft"][8], "CREATE-RULE")
        self.assertEqual([form(l) for l in ("b11", "b11-place", "b11-region", "b11-holds")], [loop.FORM_ACT, loop.FORM_LINK, loop.FORM_BIRTH, loop.FORM_BIRTH])
        self.assertEqual(by["b11-region"][6], by["b11"][0])          # the birth write is told from the birth row's line
        self.assertEqual([form(l) for l in ("member-holds", "made-by")], [loop.FORM_OWN] * 2)
        self.assertEqual(form("any-action"), loop.FORM_LISTED)

    def test_a_rule_of_the_openness_grant_with_no_grant_in_the_table_is_no_birth(self):
        _t, by_class, _u, rows, _o = self.run_copy(grant=False)
        by = dict(zip(self.LABELS, rows))
        self.assertEqual((by["grant-draft"][-1], by["grant-draft"][8]), (wa.NO_BIRTH, "-"))
        self.assertEqual(by_class[wa.NO_BIRTH], 1)

    def test_the_counts_by_form_name_every_form_once(self):
        _t, _b, _u, rows, out = self.run_copy()
        text = read(os.path.join(out, "WRITE-ACTS-COUNTS.txt"))
        block = text.split("# by form")[1].split("# form by class")[0].strip().split("\n")[1:]
        self.assertEqual(sum(int(ln.split("\t")[1]) for ln in block), len(rows))


class TestTheRun(Frame):
    def test_two_runs_are_byte_equal_and_the_copy_is_unchanged(self):
        with tempfile.TemporaryDirectory() as w:
            self.copy(w)
            before = [sha(os.path.join(w, f)) for f in ("candidate-founding.lines", "candidate-names.tsv")]
            for name in ("one", "two"):
                wa.run(w, os.path.join(w, name))
            for f in ("WRITE-ACTS.tsv", "WRITE-ACTS-COUNTS.txt"):
                self.assertEqual(sha(os.path.join(w, "one", f)), sha(os.path.join(w, "two", f)), f)
            self.assertEqual(before, [sha(os.path.join(w, f)) for f in ("candidate-founding.lines", "candidate-names.tsv")])
            self.assertEqual(sorted(os.listdir(os.path.join(w, "one"))), ["WRITE-ACTS-COUNTS.txt", "WRITE-ACTS.tsv"])

    def test_a_row_the_write_cannot_be_told_for_is_unclassed_and_the_run_ends_non_zero(self):
        h = gl1.TestMB1MembershipReadAtTheActsLine
        stray = h.holding("object", "x", "nowhere-region-term")          # a holds row into a region no region row births
        with tempfile.TemporaryDirectory() as w:
            self.copy(w, extra_after=[h.birth(sc.rs.region_name("object", "nowhere-region-term")), h.birth("nowhere-region-term"), stray])
            total, by_class, unclassed = wa.run(w, os.path.join(w, "out"))
            self.assertEqual(len(unclassed), 1)
            self.assertEqual(by_class[wa.UNCLASSED], 1)
            self.assertEqual(sum(by_class.values()), total)
            self.assertEqual(wa.main(["write_acts.py", w, "--out", os.path.join(w, "out2")]), 1)

    def test_the_command_line_runs_the_reader_by_its_path(self):
        with tempfile.TemporaryDirectory() as w:
            self.copy(w)
            cp = subprocess.run([sys.executable, "-I", "-B", READER_PATH, w, "--out", os.path.join(w, "out")], capture_output=True, text=True, cwd=tempfile.gettempdir())
            self.assertEqual(cp.returncode, 0, cp.stderr[-400:])
            self.assertIn("rows after the cut %d" % len(self.LABELS), cp.stdout)


class TestFR1E3TheRowsOfAThingFollowItsWrite(Frame):
    """AWIG-FR1 part 1E, third text (T10, archi :10570): over the constructed copy of Frame, the hand ann has a creating act on x, a thing born before the cut; its link of another word (before the act), its value row (a relation row with a plain target) and its placement link
    (after it) are told as rows of that creating write, by the form 'link of a birth write' with the act's operation; a row of another hand (the creator), and a link of y (no creating act), stay acts of their own; no row of the table is unclassed (decide reads the write's rows)."""

    def rows_of(self):
        h, D = gl1.TestMB1MembershipReadAtTheActsLine, self.D
        rel = lambda actor, obj, target: {"actor": actor, "action": "CREATE-RELATIONSHIP", "object": obj, "target": target}
        extra = [rel("ann", "x", D("doc", "object")), rel("ann", "x", "K"), {"actor": "ann", "action": "CREATE-INFO", "object": "x"}, rel("ann", "x", D("K", "EM")), rel(sc.CREATOR, "x", D("K", "EM")), rel("ann", "y", D("K", "EM"))]
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = self.copy(tmp.name, extra_after=extra)
        out = os.path.join(tmp.name, "out")
        _total, _by_class, unclassed = wa.run(d, out)
        rows = [ln.rstrip("\n").split("\t") for ln in read(os.path.join(out, "WRITE-ACTS.tsv")).split("\n")[2:] if ln]
        return rows[-len(extra):], unclassed

    def test_a_thing_born_before_the_cut_has_the_creating_write_of_the_hand_that_created_it_after_the_cut(self):
        mine, unclassed = self.rows_of()
        self.assertEqual(unclassed, [])
        link_before, value, act, placed, alice, other_thing = mine
        write = act[0]
        self.assertEqual((act[5], act[6], act[8]), (loop.FORM_ACT, write, "CREATE-INFO"))
        for r in (link_before, value, placed):
            self.assertEqual((r[5], r[6], r[7], r[8]), (loop.FORM_LINK, write, "ann", "CREATE-INFO"), r)
        self.assertEqual((alice[5], alice[6]), (loop.FORM_OWN, "-"))          # another hand: no row of ann's write
        self.assertEqual((other_thing[5], other_thing[6]), (loop.FORM_OWN, "-"))          # y has no creating act after the cut

    def test_the_member_row_of_a_thing_into_a_set_with_no_value_and_the_existing_pins_stay_as_before(self):
        _t, _b, _u, rows, _o = TestTheList.run_copy(self)
        by = dict(zip(self.LABELS, rows))
        self.assertEqual(by["member-holds"][5], loop.FORM_OWN)          # m1 into C: C is a set with no value, so the row stays an act of its own, as the text before this one told it
        self.assertEqual(by["made-by"][5], loop.FORM_OWN)


class TestSuiteEntry(unittest.TestCase):
    def test_the_suite_classes_entry_names_this_module_once_tree_bound(self):
        spec = importlib.util.spec_from_file_location("awigos_suite_classes_rh2", os.path.join(HERE, "suite_classes.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.SUITE_CLASSES["test_awigos_rh2_the_acts_of_writes"], (mod.TREE_BOUND, "tools/constitution/write_acts.py"))
        self.assertEqual(read(os.path.join(HERE, "suite_classes.py")).count('"test_awigos_rh2_the_acts_of_writes"'), 1)


if __name__ == "__main__":
    unittest.main()
