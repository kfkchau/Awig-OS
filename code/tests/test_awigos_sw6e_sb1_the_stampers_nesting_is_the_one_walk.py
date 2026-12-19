# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests that the stamper reads the declared view nesting by the one walk of the region store, equal to the walk it replaced, and that a second hand walk or a wrong link reads red).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART SB-1 - the declared nesting of the stamper's world is the ONE walk (region_store.chain_reach, downward), called; no second walk of links stands in tools/constitution/stamp.py.

  TestTheWalkIsCalled    World.__init__ calls the one walk and no function of stamp.py holds a hand walk (a while loop that pops a worklist); the detector reads a planted hand walk
  TestAnswersEqual       world.below equals the answers of the walk it replaced (region_query.scan_below, the witness of the plain scan) for the scratch nestings and for random small link sets
  TestPlants             a hand walk written again beside the one walk reads red; a wrong link planted in the one walk turns the stamper's nesting red against the witness
"""
import ast
import os
import random
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STAMP_PATH = os.path.join(REPO, "tools", "constitution", "stamp.py")

from tools.constitution import stamp as st
from tools.constitution import region_store as rst
from tools.constitution import region_query as rq


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def hand_walks(src):
    """[function name] of every function whose body holds a while loop that pops its worklist from the end (the closure of links written by hand; the climb and steps_from take from the front, they order and count steps and refuse a ring, which the one walk does not)."""
    out = []
    for fn in ast.walk(ast.parse(src)):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                if isinstance(n, ast.While) and any(isinstance(c, ast.Call) and getattr(c.func, "attr", None) == "pop" and not c.args for c in ast.walk(n)):
                    out.append(fn.name)
                    break
    return sorted(set(out))


def calls_the_walk_in_init(src):
    for cls in ast.walk(ast.parse(src)):
        if isinstance(cls, ast.ClassDef) and cls.name == "World":
            for fn in cls.body:
                if isinstance(fn, ast.FunctionDef) and fn.name == "__init__":
                    return any(isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "chain_reach" for n in ast.walk(fn))
    return False


def edges_of(world):
    return [(c, p) for c, ps in world.links.items() for p in ps]


def made(links):
    """A world read afresh (the process cache of scratch_world is not used, so a planted walk is read)."""
    return st._build_world(tuple(links), "ladder")


class TestTheWalkIsCalled(unittest.TestCase):
    def test_world_calls_the_one_walk(self):
        self.assertTrue(calls_the_walk_in_init(read(STAMP_PATH)))

    def test_no_hand_walk_stands_in_the_stamper(self):
        self.assertEqual(hand_walks(read(STAMP_PATH)), [])

    def test_the_detector_can_fail(self):
        planted = read(STAMP_PATH) + "\n\ndef below_again(kids, t):\n    seen, todo = {t}, [t]\n    while todo:\n        x = todo.pop()\n        for y in kids.get(x, ()):\n            if y not in seen:\n                seen.add(y)\n                todo.append(y)\n    return seen\n"
        self.assertEqual(hand_walks(planted), ["below_again"])
        self.assertFalse(calls_the_walk_in_init(read(STAMP_PATH).replace("rs.chain_reach(", "list(")))


class TestAnswersEqual(unittest.TestCase):
    def test_scratch_nestings_equal_the_witness(self):
        n = 0
        for links in (st.BASE_LINKS, st.DEEP):
            w = st.scratch_world(links)
            self.assertEqual(w.below, rq.scan_below(edges_of(w)), links)
            self.assertTrue(w.below)
            n += len(w.below)
        self.assertGreater(n, 3)

    def test_random_small_link_sets_equal_the_witness(self):
        rng = random.Random(20261203)
        names = ["a", "b", "c", "d", "e", "f"]
        for _ in range(300):
            edges = [(rng.choice(names), rng.choice(names)) for _ in range(rng.randint(0, 9))]
            kids, named = {}, set()
            for c, p in edges:
                kids.setdefault(p, []).append(c)
                named.update((c, p))
            got = dict((t, rst.chain_reach([t], lambda x: kids.get(x, ()), down=True)) for t in named)
            self.assertEqual(got, rq.scan_below(edges), edges)


class TestPlants(unittest.TestCase):
    def test_a_wrong_link_in_the_one_walk_turns_the_nesting_red(self):
        real = rst.chain_reach

        def wrong(starts, step, down=False, via=None):
            return set(x for x in real(starts, step, down=down, via=via) if x in starts)          # planted: the walk drops every link
        control = made(st.DEEP)
        self.assertEqual(control.below, rq.scan_below(edges_of(control)))
        rst.chain_reach = wrong
        try:
            planted = made(st.DEEP)
        finally:
            rst.chain_reach = real
        self.assertNotEqual(planted.below, rq.scan_below(edges_of(planted)))


if __name__ == "__main__":
    unittest.main()
