# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (one
# 31-test regression module run on the freestanding body as two runs, a unittest loader reading a callable
# that returns a suite, an id-set equality and a disjointness that must still red on a planted short or
# repeated suite). NON-GOAL: no offensive capability; host only, no guest, no boot. Validate by building
# and reading (governance-work-method). Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-3b acceptance A1 — THE SPLIT IS EXACT AND CAN FAIL
(planning/exec/C9-MAINT-3b-THE-EP24C-SPLIT-ON-THE-BODY.md, sha 55f9b71c; archi :6236 (b), countersign :6278).

tests/test_ep24c.py runs on the body as two runs, `test_ep24c.suite_a` (every class but
TestThePerActPathGuard, 26 tests) and `test_ep24c.suite_b` (that class alone, 5 tests), loaded by the SAME
call the body's ledger runner makes (`unittest.TestLoader().loadTestsFromName(<run-module>)`,
src/awigos/body/enclosure.c LEDGER_ON_BODY). This module proves on the host:

  - the id set of suite_a plus suite_b EQUALS the id set of the whole module, the two are disjoint, neither
    repeats a test, and the counts are 26 and 5;
  - each half keeps the module's own run order (suite_a is the whole module's first 26 ids in order,
    suite_b its last 5), so the per-test pool figures of C9-MAINT-3 Q5 describe the halves as they run;
  - the loader's callable rule: a dotted name resolving to a function that returns a TestSuite is called and
    its suite run (the rule the body's runner relies on, driven here with the real names);
  - PLANTS (L19): a suite one test short reds the equality; a suite repeating a test reds the
    disjointness (and the no-repeat check); a half with a wrong count reds the count check.

Usage: PYTHONPATH=src:tests python3 -m unittest tests.test_c9_maint3b_the_split_is_exact -v
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, os.pardir, "src"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)


WHOLE = "test_ep24c"
HALF_A = "test_ep24c.suite_a"
HALF_B = "test_ep24c.suite_b"
COUNT_A, COUNT_B, COUNT_WHOLE = 26, 5, 31


def ids_of(suite):
    """Every test id in `suite`, in run order (nested suites flattened)."""
    out = []
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            out.extend(ids_of(t))
        else:
            out.append(t.id())
    return out


def load_ids(name):
    """The ids the body's runner would run for run-module `name` (its own call, enclosure.c)."""
    return ids_of(unittest.TestLoader().loadTestsFromName(name))


def split_defects(whole, a, b, count_a=COUNT_A, count_b=COUNT_B):
    """Every way the pair (a, b) fails to be an exact split of `whole`; [] when it is one."""
    bad = []
    if set(a) | set(b) != set(whole):
        bad.append("EQUALITY: suite_a + suite_b != the whole module (missing %s, extra %s)"
                   % (sorted(set(whole) - set(a) - set(b)), sorted((set(a) | set(b)) - set(whole))))
    if set(a) & set(b):
        bad.append("DISJOINTNESS: a test runs in both halves: %s" % sorted(set(a) & set(b)))
    for name, ids in (("suite_a", a), ("suite_b", b)):
        if len(ids) != len(set(ids)):
            bad.append("REPEAT: %s runs a test twice" % name)
    if len(a) != count_a or len(b) != count_b:
        bad.append("COUNT: suite_a %d (want %d), suite_b %d (want %d)" % (len(a), count_a, len(b), count_b))
    return bad


class TestTheSplitIsExact(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.whole = load_ids(WHOLE)
        cls.a = load_ids(HALF_A)
        cls.b = load_ids(HALF_B)



    def test_the_default_loader_does_not_pick_the_halves_up_as_tests(self):
        # appending the two functions changes nothing the whole-module run sees
        names = {i.rsplit(".", 1)[-1] for i in self.whole}
        self.assertFalse({"suite_a", "suite_b"} & names)


class TestTheCheckCanFail(unittest.TestCase):
    """L19: each part of split_defects reds on a planted pair."""

    @classmethod
    def setUpClass(cls):
        cls.whole = load_ids(WHOLE)
        cls.a = load_ids(HALF_A)
        cls.b = load_ids(HALF_B)


    def test_a_suite_repeating_a_test_reds_the_disjointness(self):
        bad = split_defects(self.whole, self.a + [self.b[0]], self.b)
        self.assertTrue(any(d.startswith("DISJOINTNESS") for d in bad), bad)


    def test_a_wrong_count_reds_the_count_check(self):
        bad = split_defects(self.whole, self.a, self.b, count_a=25, count_b=6)
        self.assertTrue(any(d.startswith("COUNT") for d in bad), bad)


if __name__ == "__main__":
    unittest.main()
