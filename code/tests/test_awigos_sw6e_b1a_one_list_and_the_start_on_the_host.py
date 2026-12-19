# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SW6E BUILD 1A - ONE LIST AND THE START ON THE HOST (planning/exec/AWIG-SW6E-BUILD-1A-ONE-LIST-AND-THE-START-ON-THE-HOST.md).
The binding read for tests/suite_classes.py is the stick maker: tools/probe/stick_copy.py (its start tool is tools/probe/stick_start.py).
Plants (each must be seen to refuse): a step the flags file's MAKING-STEPS line names and the maker skips; a word of the line with no command; a flags file with no such line or with two;
the start tool's judge over a view refused, a program with a fault line, a repeat that is allowed, a 'may' with no count; the live case (B1A_MADE names the out folder of one `stick_copy.py make`, B1A_COMMIT its commit):
the start tool's tree over that copy shows no view when the view named is declared by no row."""
import glob
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(REPO, "tools", "probe"))
sys.path.insert(0, REPO)
import stick_copy as sc
import stick_start as ss

FLAGS = os.path.join(REPO, sc.FLAGS_PATH)
MADE = os.environ.get("B1A_MADE")
MADE_COMMIT = os.environ.get("B1A_COMMIT")


def flags_text():
    with open(FLAGS, encoding="utf-8") as fh:
        return fh.read()


def line_words():
    m = re.findall(r"^MAKING-STEPS ([0-9a-z]+(?: [0-9a-z]+)*)(?:\s+\(.*)?$", flags_text(), re.M)
    return m[0].split()


def recorder(skip=None):
    """a stand-in for run_step: it records each step the maker runs by its record name; `skip` names a word whose step it leaves out."""
    steps = []

    def run(word, names, env):
        if word != skip:
            steps.append((sc.BINDING[word][0], 0, 0))
    return steps, run


def fake_placeholders(words):
    return dict((w, (lambda: {})) for w in words)


class TheOneList(unittest.TestCase):
    def test_the_flags_file_holds_one_line_and_the_maker_reads_it(self):
        words = line_words()
        self.assertTrue(words and all(w in sc.BINDING for w in words), words)
        tree = tempfile.mkdtemp(prefix="b1a-tree-")
        try:
            rel = os.path.relpath(glob.glob(os.path.join(REPO, "planning/evidence/AWIG-NF1B1-*/run-flag-on/blobs"))[0], REPO)
            os.makedirs(os.path.join(tree, rel))
            self.assertEqual(sc.read_flags(flags_text(), tree)["making"], words)
        finally:
            shutil.rmtree(tree, ignore_errors=True)

    def test_the_run_is_the_lines_in_the_lines_order(self):
        words = line_words()
        steps, run = recorder()
        sc.run_making(words, fake_placeholders(words), run, steps)
        self.assertEqual([s[0] for s in steps], [sc.BINDING[w][0] for w in words])
        shuffled = list(reversed(words))                     # a line in another order is run in that order: the maker has no order of its own
        steps2, run2 = recorder()
        sc.run_making(shuffled, fake_placeholders(shuffled), run2, steps2)
        self.assertEqual([s[0] for s in steps2], [sc.BINDING[w][0] for w in shuffled])

    def test_PLANT_a_step_the_line_names_and_the_maker_skips_is_refused(self):
        words = line_words()
        for skipped in words:
            steps, run = recorder(skip=skipped)
            with self.assertRaises(sc.CopyRefused) as cm:
                sc.run_making(words, fake_placeholders(words), run, steps)
            self.assertIn("flags file's line names", str(cm.exception), skipped)

    def test_PLANT_a_step_the_maker_runs_and_the_line_does_not_name_is_refused(self):
        words = line_words()
        steps, run = recorder()
        steps.append(("step2b", 0, 0))                        # a step beside the line's: the record would name a step that the line does not
        with self.assertRaises(sc.CopyRefused):
            sc.run_making(words, fake_placeholders(words), run, steps)

    def test_PLANT_a_word_with_no_command_is_refused_before_any_step_runs(self):
        steps, run = recorder()
        with self.assertRaises(sc.CopyRefused) as cm:
            sc.run_making(line_words() + ["2b"], fake_placeholders(line_words() + ["2b"]), run, steps)
        self.assertIn("cannot run", str(cm.exception))
        self.assertEqual(steps, [])

    def test_PLANT_a_flags_file_with_no_line_or_two_is_refused(self):
        text = flags_text()
        one = re.search(r"^MAKING-STEPS .*$", text, re.M).group(0)
        for bad in (text.replace(one + "\n", ""), text.replace(one + "\n", one + "\n" + one + "\n")):
            with self.assertRaises(sc.CopyRefused) as cm:
                sc.read_flags(bad, tempfile.gettempdir())
            self.assertIn("MAKING-STEPS", str(cm.exception))

    def test_by_command_no_list_of_the_making_steps_stands_outside_the_flags_file(self):
        with open(os.path.join(REPO, "tools/probe/stick_copy.py"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertFalse(re.search(r'run_step\("step', src), "a step run by a typed name")
        self.assertFalse(re.search(r'\["1", ?"2a"|"1", ?"2a", ?"3"|\("1", ?"2a"', src), "a typed order of the steps")
        self.assertEqual(len(re.findall(r"^BINDING = ", src, re.M)), 1)

    def test_the_kept_copys_command_is_marked_retired(self):
        with open(os.path.join(REPO, "experiment/shell/COMMAND.txt"), encoding="utf-8") as fh:
            self.assertTrue(fh.readline().startswith("RETIRED "))


GOOD_VIEW = ["ALLOWED", "  cite:   GRANT/VIEW-SERVICE/human", "  reader: the rows of view:v at the line after the last row (9)", "  2026-01-01\towner\tCREATE-OP\t_\tx"]
GOOD_FIRST = ["ALLOWED", "  wrote:   3 rows at lines 5 to 7"]
GOOD_AGAIN = ["REFUSED", "  cite:   form:name-stands", "  by:     form"]
GOOD_MAY = ["These are the operations that a rule in force allows you now.", "  GRANT  e.g.  GRANT grant-a grant-a"]
GOOD_ERR = "asking the gate for the operations:  5\n"
GOOD_PROGS = [("calc", ["3 + 4 = 7"])]


def held(res):
    return [h for _, h, _ in res]


class TheFiveAsks(unittest.TestCase):
    def test_five_good_answers_hold(self):
        self.assertEqual(held(ss.judge(GOOD_VIEW, GOOD_FIRST, GOOD_AGAIN, GOOD_MAY, GOOD_ERR, GOOD_PROGS)), [True] * len(ss.ASKS))

    def test_PLANT_no_view_shown_reds_the_first_ask(self):
        refused = ["REFUSED", "  cite:   view-not-declared", "  detail: the view cannot be shown: no row declares it"]
        self.assertEqual(held(ss.judge(refused, GOOD_FIRST, GOOD_AGAIN, GOOD_MAY, GOOD_ERR, GOOD_PROGS))[0], False)
        self.assertEqual(held(ss.judge([], GOOD_FIRST, GOOD_AGAIN, GOOD_MAY, GOOD_ERR, GOOD_PROGS))[0], False)

    def test_PLANT_a_program_with_a_fault_line_reds_the_second_ask(self):
        bad = GOOD_PROGS + [("tower", ["Traceback (most recent call last):"])]
        self.assertEqual(held(ss.judge(GOOD_VIEW, GOOD_FIRST, GOOD_AGAIN, GOOD_MAY, GOOD_ERR, bad))[1], False)
        self.assertEqual(held(ss.judge(GOOD_VIEW, GOOD_FIRST, GOOD_AGAIN, GOOD_MAY, GOOD_ERR, GOOD_PROGS + [("tower", [])]))[1], False)

    def test_PLANT_a_write_of_two_rows_and_a_repeat_that_is_allowed_red_the_third_and_fourth_asks(self):
        res = held(ss.judge(GOOD_VIEW, ["ALLOWED", "  wrote:   2 rows at lines 5 to 6"], ["ALLOWED", "  wrote:   3 rows at lines 8 to 10"], GOOD_MAY, GOOD_ERR, GOOD_PROGS))
        self.assertEqual(res[2:4], [False, False])

    def test_PLANT_a_may_with_no_count_or_no_operation_reds_the_fifth_ask(self):
        self.assertEqual(held(ss.judge(GOOD_VIEW, GOOD_FIRST, GOOD_AGAIN, GOOD_MAY, "", GOOD_PROGS))[4], False)
        self.assertEqual(held(ss.judge(GOOD_VIEW, GOOD_FIRST, GOOD_AGAIN, ["These are the operations"], GOOD_ERR, GOOD_PROGS))[4], False)

    def test_blocks_splits_one_sitting_by_its_typed_lines(self):
        b = ss.blocks("banner\n> view v\nALLOWED\n> CREATE-OP A A\nALLOWED\n> CREATE-OP A A\nREFUSED\n")
        self.assertEqual((b["view v"], b["CREATE-OP A A"], b["CREATE-OP A A#2"]), (["ALLOWED"], ["ALLOWED"], ["REFUSED"]))

    def test_the_tree_list_is_read_from_the_commits_make_stick(self):
        entries, not_carried, store = ss.list_of("HEAD")
        self.assertTrue("experiment/shell/shell.py" in entries and "src/" in not_carried and store.endswith("store-folder.txt"))

    def test_arguments_are_refused(self):
        self.assertEqual(ss.main(["--nope"]), 2)
        self.assertEqual(ss.main(["--made", "x"]), 2)
        self.assertEqual(ss.main(["--made", "x", "--commit", "HEAD", "--work", os.path.join(REPO, "inside")]), 2)


@unittest.skipUnless(MADE and MADE_COMMIT, "B1A_MADE and B1A_COMMIT name one made copy and its commit")
class TheLiveCase(unittest.TestCase):
    def test_PLANT_over_a_copy_where_the_view_is_declared_by_no_row_no_view_is_shown(self):
        work = tempfile.mkdtemp(prefix="b1a-live-")
        try:
            tree = os.path.join(work, "tree")
            ss.lay(MADE, ss.commit_of(MADE_COMMIT), tree, os.path.join(work, "store"))
            rc, out, err = ss.shell(tree, ["view no-such-view-declared", "end"])
            self.assertEqual(rc, 0)
            view = ss.blocks(out)["view no-such-view-declared"]
            res = ss.judge(view, GOOD_FIRST, GOOD_AGAIN, GOOD_MAY, GOOD_ERR, GOOD_PROGS)
            self.assertEqual(res[0][1], False, view[:3])
        finally:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
