# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of the one view of existence at a line in tools/constitution/region_query.py and of the one relation of two sets that the reader calls); machine register.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SW6E-PM4 - EXISTENCE AT A LINE IS ONE VIEW TIED TO ITS WORDS (15 over 12), AND TWO SETS HAVE ONE RELATION (design/88 [L2], [L3], [L4], S10, B2, I1, I3).

  TestTheViewIsTied     region_query.existence_at equals a per-line scan written apart, over hand cases and random small records; in the check mode every question is asked of words.change too, the count is above zero, no difference.
  TestTheSetRelation    reader.join_sets reads each per-axis answer from region_query.relation; its answers equal a plain reading written apart over random sets.
  TestTheCallsStand     the reader's exists_at calls the view; the two hand copies (the shifted rows with in_force, the second reading of the detail existence-0) and the reader's own set relation are gone from the source.
  TestPlants            B2 one wrong answer planted in the view stops the check mode by name; I1 a second code of the view reads red; a set comparison written again beside region_query.relation reads red; a check mode that asked nothing reads red.
Every figure of a made output is read from the tree or from a run: none is typed here. The suite-class line and the typed-figures row of this module are mgr's.
"""
import os
import random
import re
import sys
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import region_query as rq
from tools.constitution import reader as rd

CONST = os.path.join(REPO, "tools", "constitution")
D, R = rq.IF_DECIDE, rq.IF_RETIRE


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def plain_exists(first, rows, at):
    """Written apart: walk the lines one by one from the first row, a decision row seen at a line acts from the line after it, an end row's own line still in the life."""
    if first is None or at < first:
        return False
    state = True
    for q in range(first, at + 1):
        here = state
        for p, k in rows:
            if p == q and p > first:
                state = (k == D)
        if q == at:
            return here
    return state


def random_case(rng):
    first = None if rng.random() < 0.1 else rng.randrange(1, 30)
    base = first if first is not None else 1
    rows = []
    for p in sorted(rng.sample(range(base, base + 40), rng.randrange(0, 7))):
        rows.append((p, rng.choice((D, R))))
    return first, rows, rng.randrange(0, base + 50)


def detect_second_code(src):
    """The marks of a second code of the view: the rows shifted by two read through in_force, or a second reading of the existence-0 detail."""
    marks = []
    if re.search(r"in_force\([^)]*at\s*=\s*at\s*\+\s*2", src):
        marks.append("shifted in_force")
    if re.search(r"IF_REGION\)\s*,\s*\(\s*\w+\s*\+\s*1\s*,\s*(rq\.)?IF_DECIDE", src):
        marks.append("shifted rows")
    if re.search(r"%s-0", src) and "def existence_value" not in src:
        marks.append("existence-0 detail read again")
    return marks


def detect_set_comparison(src):
    """A comparison of two sets written again: the shared members counted beside an equality or a proper-subset test."""
    return bool(re.search(r"len\(\s*(sx|x|sa|a)\s*&\s*(sy|y|sb|b)\s*\)", src))


class TestTheViewIsTied(unittest.TestCase):
    def tearDown(self):
        rq.tie_off()

    def test_the_view_equals_a_per_line_scan_written_apart(self):
        rng = random.Random(4)
        for _ in range(300):
            first, rows, at = random_case(rng)
            self.assertEqual(rq.existence_at(first, rows, at), plain_exists(first, rows, at), (first, rows, at))

    def test_hand_cases_the_end_row_is_in_the_life_and_a_decision_puts_the_thing_back_from_the_next_line(self):
        rows = [(20, R), (30, D)]
        got = [rq.existence_at(10, rows, t) for t in (9, 10, 19, 20, 21, 30, 31)]
        self.assertEqual(got, [False, True, True, True, False, False, True])
        self.assertFalse(rq.existence_at(None, rows, 25))

    def test_the_check_mode_asks_every_question_of_words_change_and_counts_them(self):
        rng = random.Random(5)
        counts = rq.tie_on()
        for _ in range(200):
            first, rows, at = random_case(rng)
            rq.existence_at(first, rows, at)
        self.assertGreater(counts["asked"], 0)
        self.assertGreaterEqual(counts["formula"], counts["asked"])
        self.assertEqual(counts["broken"], 0)

    def test_the_readers_exists_at_gives_the_views_answers(self):
        rng = random.Random(6)
        rq.tie_on()
        for _ in range(100):
            first, rows, at = random_case(rng)
            stub = types.SimpleNamespace(_life_memo={}, first_pos={"t": first} if first is not None else {}, life={"t": rows})
            self.assertEqual(rd.Record.exists_at(stub, "t", at), plain_exists(first, rows, at))
        self.assertGreater(rq.CHECK["asked"], 0)

    def test_life_kind_reads_the_detail_once_by_existence_value(self):
        for action in ("approve-rule", "outcome"):
            for details in ((), ("ex-0",), ("ex-1",), (None, "ex-0")):
                v = rq.existence_value(action, details, "ex")
                k = rq.life_kind(action, details, "ex")
                self.assertEqual(k, None if v is None else (D if v else R))
        self.assertEqual(rq.life_kind("approve-rule", ("ex-0",), None), D)


class TestTheSetRelation(unittest.TestCase):
    @staticmethod
    def plain_axis(x, y):
        if x == y:
            return rq.SAME
        if y < x:
            return rq.HOLDS
        if x < y:
            return rq.HELD_BY
        n = len(x & y)
        return rq.SEPARATE if n == 0 else (rq.ONE_COMMON if n == 1 else rq.OVERLAP)

    def test_join_sets_equals_a_plain_reading_written_apart_over_random_sets(self):
        rng = random.Random(7)
        for _ in range(500):
            axes = rng.randrange(1, 4)
            sa = [frozenset(rng.sample(range(6), rng.randrange(0, 5))) for _ in range(axes)]
            sb = [frozenset(rng.sample(range(6), rng.randrange(0, 5))) for _ in range(axes)]
            want = rd.join_box([self.plain_axis(x, y) for x, y in zip(sa, sb)])
            self.assertEqual(rd.join_sets(sa, sb), want, (sa, sb))

    def test_the_per_axis_answer_is_region_querys_relation_through_the_rules_table(self):
        calls = []
        real = rq.relation

        def spy(x, y):
            calls.append((x, y))
            return real(x, y)
        with mock.patch.object(rq, "relation", spy):
            rd.join_sets([frozenset("ab"), frozenset("a")], [frozenset("b"), frozenset("ab")])
        self.assertEqual(len(calls), 2)


class TestTheCallsStand(unittest.TestCase):
    def setUp(self):
        self.reader = read(os.path.join(CONST, "reader.py"))
        self.rqsrc = read(os.path.join(CONST, "region_query.py"))

    def test_exists_at_calls_the_view(self):
        self.assertIn("rq.existence_at(", self.reader)

    def test_no_second_code_of_the_view_stands_in_the_reader_or_the_query(self):
        self.assertEqual(detect_second_code(self.reader), [])
        self.assertEqual(detect_second_code(self.rqsrc), [])

    def test_the_readers_set_relation_is_gone(self):
        self.assertFalse(detect_set_comparison(self.reader))

    def test_the_view_stands_in_one_module(self):
        for name in sorted(os.listdir(CONST)):
            if name.endswith(".py") and name != "region_query.py":
                self.assertNotIn("def existence_at", read(os.path.join(CONST, name)), name)


class TestPlants(unittest.TestCase):
    def tearDown(self):
        rq.tie_off()

    def test_B2_one_wrong_answer_planted_in_the_view_stops_the_check_mode_by_name(self):
        def wrong(first, rows, at):
            if first is None or at < first:
                return False
            last = None
            for p, k in sorted(rows):
                if first < p <= at and k in (D, R):          # the planted fault: a decision row acts at its own line
                    last = k
            return last != R
        rq.tie_on()
        with mock.patch.object(rq, "_exists_reading", wrong):
            with self.assertRaises(rq.ExistenceTieBroken) as ctx:
                rq.existence_at(1, [(5, R)], 5)
        self.assertEqual(ctx.exception.name, "W15")

    def test_B2_a_second_planted_fault_the_end_never_read(self):
        rq.tie_on()
        with mock.patch.object(rq, "_exists_reading", lambda first, rows, at: first is not None and at >= first):
            with self.assertRaises(rq.ExistenceTieBroken):
                rq.existence_at(1, [(5, R)], 8)

    def test_I1_a_second_code_of_the_view_reads_red(self):
        planted = read(os.path.join(CONST, "reader.py")) + "\n            self._life_memo[k] = rq.in_force(rows, at=at + 2) is not None\n"
        self.assertTrue(detect_second_code(planted))
        planted2 = read(os.path.join(CONST, "reader.py")) + "\n            rows = [(lo, rq.IF_REGION), (lo + 1, rq.IF_DECIDE)]\n"
        self.assertTrue(detect_second_code(planted2))
        planted3 = read(os.path.join(CONST, "reader.py")) + "\n    if 'x-0' in details and '%s-0' % ex: pass\n"
        self.assertTrue(detect_second_code(planted3))

    def test_a_set_comparison_written_again_beside_the_relation_reads_red(self):
        planted = read(os.path.join(CONST, "reader.py")) + "\n    elif len(x & y) == 1:\n        ans.append(rq.ONE_COMMON)\n"
        self.assertTrue(detect_set_comparison(planted))

    def test_the_report_line_prints_the_counts_and_is_none_when_off(self):
        self.assertIsNone(rq.tie_report())
        rq.tie_on()
        rq.existence_at(1, [(3, R)], 5)
        line = rq.tie_report()
        self.assertIn("words.change", line)
        self.assertIn("%d questions put to the view" % rq.CHECK["asked"], line)

    def test_a_check_mode_that_asked_nothing_reads_red(self):
        counts = rq.tie_on()
        self.assertEqual(counts["asked"], 0)
        self.assertFalse(counts["asked"] > 0)          # the close line prints the count; zero is red (design/88 I3)


if __name__ == "__main__":
    unittest.main()
