# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider's reading of a class by the recorded chain of membership, on scratch records of the gate's own world). HOST ONLY: the decider, no guest, no chain run.
# NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E BUILD 4 PART 4a-1 (nesting cut :13087; world step of 7 Dec) - THE EVALUATOR ANSWERS FOR THE WORLD AND THE NESTING CLASSES: tools/constitution/loop.py (Record.member, computed_by, computed_member).

A class told by a WORLD holds a thing when the recorded nesting chain of the thing reaches the world; a NESTING class of the stamp depth holds a thing when the class is a recorded nesting step of its chain; no list is read for either. KEPT ON THEIR LISTING, NAMED:
the classes of packs that a world tells (PACKS.*), the KIND classes (OBJ.<k>, TGT.<k>), and every class that no world and no nesting step tells. Each plant is a change the same check must refuse (the checks can fail): the same records read with `computed = False` (today's list reading) are the control.
  TestTheWorldIsTheChainAlone           a thing placed in the world by a link and in no list reads IN; a thing in the list and placed nowhere reads OUT; a list row taken out moves no answer; the chain equals the definition over random records, with the plant
  TestANestingClass                     the class is a recorded nesting step of the chain; a step at or after the line is no step; the answer equals the chain reach over random records, with the plant
  TestTheKeptClasses                    a class of packs, the kind classes, the classes that no world and no nesting step tells keep their list
"""
import os
import random
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import scenarios as sc

loop = sc.loop
rs = sc.rs
D = sc.line_form.Detailed
LOOP_PATH = os.path.join(REPO, "tools", "constitution", "loop.py")

BASE_NAMES = ("class:kind", "EM", "NS", loop.SOURCE_WORD, "CREATE-OP", "CREATE-RELATIONSHIP", "CREATE-INFO")
SEEN_WORDS = (loop.SCOPE, loop.DECIDE, loop.RETIRE)


def birth(n):
    return {"actor": sc.CREATOR, "action": sc.CREATE, "object": n}


def link(child, parent, word="EM"):
    return {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": child, "target": D(parent, word)}


def region(ax, t):
    return {"actor": sc.CREATOR, "action": D(rs.REGION, ax), "object": rs.region_name(ax, t), "target": t}


def holding(ax, m, t):
    return {"actor": sc.CREATOR, "action": D(rs.HOLDS, ax), "object": m, "target": rs.region_name(ax, t)}


def make(names, rows, axis="object", listed=()):
    """-> (Record, the line after the last): the births of `names`, the rows, the lists `listed` [(class, member)] on `axis` as regions with holds rows."""
    every = [birth(n) for n in rs.vw.SEEDS] + [birth(a) for a in rs.ACTS + SEEN_WORDS] + [birth(n) for n in BASE_NAMES + tuple(names)]
    classes = sorted(set(c for c, _m in listed))
    for c in classes:
        every += [region(axis, c), holding(axis, c, c)]
    every += list(rows) + [holding(axis, m, c) for c, m in listed]
    table, lines = rs.encode(every)
    return loop.Record(lines, table), len(lines) + 1


def ask(rec, cls, thing, at, axis="object"):
    return bool(rec.member(cls, thing, axis, at=at))


def today(rec):
    rec.computed = False
    return rec


def definition_world(links, kinds, x):
    """THE DEFINITION, from the chain of membership alone: x's own kind step first, then nesting steps only; a link into a kind class is a kind step, a link into another thing is a nesting step."""
    ups = {}
    for child, parent in links:
        ups.setdefault(child, []).append(parent)
    start = set([x]) | set(t for t in ups.get(x, ()) if t in kinds)
    seen, todo = set(start), list(start)
    while todo:
        y = todo.pop()
        for t in ups.get(y, ()):
            if t not in kinds and t not in seen:
                seen.add(t)
                todo.append(t)
    return seen


class TestTheWorldIsTheChainAlone(unittest.TestCase):
    NAMES = ("W", "CW", "x", "y", "z", "u", "listed-only", "bare")
    THINGS = ["t%d" % i for i in range(12)]
    KINDS = ["class:a", "class:b", "class:c"]

    def record(self, with_list_row=True):
        rows = [link("x", "W"), link("u", "W"), link("z", "u"), link("CW", "W", loop.SOURCE_WORD)]          # listed-only is placed nowhere
        listed = [("CW", "listed-only")] + ([("CW", "y")] if with_list_row else [])
        return make(self.NAMES, rows, listed=listed)

    def test_a_thing_placed_in_the_world_by_a_link_and_in_no_list_reads_in(self):
        rec, at = self.record()
        self.assertEqual(rec.source_world("CW", at), "W")
        self.assertEqual(rec.computed_by("CW", "object", at), ("world", "W"))
        self.assertTrue(ask(rec, "CW", "x", at))
        self.assertTrue(ask(rec, "CW", "z", at))          # two steps: z in u, u in W
        self.assertFalse(ask(today(self.record()[0]), "CW", "x", at))          # CONTROL: today's reading, from the list, says no for x

    def test_a_thing_in_the_list_and_placed_nowhere_reads_out_kept_e_has_left(self):
        # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b): kept (e) (mtr :13129) read 'a coordinate whose recorded chain reaches no world keeps the listing'; it LEFT (archi :13145): a class told by a world is the chain alone
        rec, at = self.record()
        self.assertFalse(ask(rec, "CW", "listed-only", at))
        self.assertFalse(ask(rec, "CW", "y", at))
        self.assertFalse(ask(rec, "CW", "bare", at))          # unplaced and unlisted: out
        self.assertTrue(ask(today(self.record()[0]), "CW", "listed-only", at))          # CONTROL: today's reading, from the list, says yes: the check can fail
        self.assertFalse(hasattr(type(rec), "reaches_no_world"))

    def test_a_member_row_of_a_computed_class_taken_out_of_the_record_moves_no_answer(self):
        full, at = self.record(True)
        less, at2 = self.record(False)
        for t in self.NAMES:
            self.assertEqual(ask(full, "CW", t, at), ask(less, "CW", t, at2), t)          # RE-CUT ON PURPOSE (4A-3 (b)): kept (e) left, so no thing's list row moves an answer, y's included
        self.assertNotEqual(ask(today(self.record(True)[0]), "CW", "y", at), ask(today(self.record(False)[0]), "CW", "y", at2))          # CONTROL: the list's own row moves today's answer

    def test_the_world_itself_is_a_thing_of_its_class(self):
        rec, at = self.record()
        self.assertTrue(ask(rec, "CW", "W", at))

    def test_a_thing_that_the_acts_own_row_places_in_the_world_is_a_member(self):
        rec, at = self.record()
        self.assertFalse(rec.member("CW", "newthing", "object", at=at))
        self.assertTrue(rec.member("CW", "newthing", "object", own=[("newthing", "W")], at=at, new=("newthing",)))
        self.assertFalse(rec.member("CW", "newthing", "object", own=[("newthing", "elsewhere")], at=at))

    def generate(self, seed):
        rng = random.Random(seed)
        links = []
        for t in self.THINGS:
            if rng.random() < 0.5:
                links.append((t, rng.choice(self.KINDS)))
            for _ in range(rng.choice((0, 1, 1, 2))):
                links.append((t, rng.choice(self.THINGS + ["W"])))
        for k in self.KINDS:
            if rng.random() < 0.3:
                links.append((k, rng.choice(self.THINGS + ["W"])))
        links = [(c, p) for c, p in links if c != p]
        listed = [("CW", rng.choice(self.THINGS + self.KINDS)) for _ in range(rng.choice((0, 2, 5)))]          # random list rows that must move nothing
        links.append((self.THINGS[0], "W"))
        rows = [link(k, "class:kind", "NS") for k in self.KINDS] + [link("CW", "W", loop.SOURCE_WORD)] + [link(c, p) for c, p in links]
        rec, at = make(tuple(self.THINGS + self.KINDS + ["W", "CW"]), rows, listed=listed)
        return rec, at, links

    def mismatch(self, off=False):
        for seed in range(3, 90, 4):
            rec, at, links = self.generate(seed)
            if off:
                rec.computed = False
            for t in self.THINGS + ["W"] + self.KINDS:
                if "W" in definition_world(links, set(self.KINDS), t):          # a placed coordinate is answered by the chain alone
                    want = True
                else:          # RE-CUT ON PURPOSE (AWIG-SW6E BUILD 4A-3 (b), kept (e) left): a coordinate that reaches no world is out, whatever the list holds
                    want = False
                if want != ask(rec, "CW", t, at):
                    return seed, t
        return None

    def test_the_evaluator_equals_the_definition_over_random_records(self):
        self.assertIsNone(self.mismatch())

    def test_plant_the_reading_from_the_lists_is_refused_by_the_same_check(self):
        self.assertIsNotNone(self.mismatch(off=True))          # the check can fail: today's reading differs from the definition on records of the draw


class TestANestingClass(unittest.TestCase):
    AXIS = loop.NESTING_AXIS

    def record(self, listed):
        names = ("DEPTH.up", "step-a", "step-b", "other")
        return make(names, [link("step-b", "step-a")], axis=self.AXIS, listed=listed)

    def test_the_class_is_a_recorded_nesting_step_of_the_chain(self):
        rec, at = self.record([("DEPTH.up", "step-a")])
        self.assertEqual(rec.computed_by("DEPTH.up", self.AXIS, at), ("nest", "DEPTH.up"))
        self.assertTrue(ask(rec, "DEPTH.up", "DEPTH.up", at, self.AXIS))          # the class holds itself by the chain
        self.assertTrue(ask(rec, "DEPTH.up", "step-a", at, self.AXIS))          # a holds row on the axis is a recorded nesting step of step-a
        self.assertFalse(ask(rec, "DEPTH.up", "other", at, self.AXIS))          # no step reaches the class

    def test_a_thing_that_lies_in_the_class_by_a_link_is_a_member_with_no_list_row(self):
        names = ("DEPTH.up", "step-a", "step-b", "other")
        rec, at = make(names, [link("step-a", "DEPTH.up"), link("step-b", "step-a")], axis=self.AXIS, listed=[("DEPTH.up", "DEPTH.up")])
        self.assertTrue(ask(rec, "DEPTH.up", "step-a", at, self.AXIS))
        self.assertTrue(ask(rec, "DEPTH.up", "step-b", at, self.AXIS))          # step-b lies in step-a, which lies in the class
        self.assertFalse(ask(rec, "DEPTH.up", "other", at, self.AXIS))

    def test_a_step_that_stands_at_or_after_the_line_is_no_step(self):
        names = ("DEPTH.up", "step-a")
        rec, at = make(names, [link("step-a", "DEPTH.up")], axis=self.AXIS, listed=[("DEPTH.up", "DEPTH.up")])
        first = [p for p, (a, b, w) in zip(rec.link_lines, rec.links) if a == "step-a" and b == "DEPTH.up"][0]
        self.assertFalse(ask(rec, "DEPTH.up", "step-a", first, self.AXIS))          # asked at the line of the row itself: the row stands below no line
        self.assertTrue(ask(rec, "DEPTH.up", "step-a", at, self.AXIS))

    def mismatch(self):
        """the first (seed, thing) where the evaluator's answer differs from the definition (the class is reached by steps over the links), None when none"""
        names = ["DEPTH.n"] + ["s%d" % i for i in range(8)]
        for seed in range(5, 80, 5):
            rng = random.Random(seed)
            links = [(c, p) for c in names[1:] for p in rng.sample(names, rng.choice((0, 1, 2))) if c != p]
            rec, at = make(tuple(names), [link(c, p) for c, p in links], axis=self.AXIS, listed=[("DEPTH.n", "DEPTH.n")])
            ups = {}
            for c, p in links:
                ups.setdefault(c, []).append(p)
            for t in names:
                seen, todo = set([t]), [t]
                while todo:
                    for q in ups.get(todo.pop(), ()):
                        if q not in seen:
                            seen.add(q)
                            todo.append(q)
                if ask(rec, "DEPTH.n", t, at, self.AXIS) != ("DEPTH.n" in seen):
                    return seed, t
        return None

    def test_the_nesting_answer_is_the_chain_reach_over_random_records(self):
        self.assertIsNone(self.mismatch())

    def test_plant_an_evaluator_that_reads_the_thing_itself_only_is_refused_by_the_same_check(self):
        was = loop.Record.computed_member
        loop.Record.computed_member = lambda self, told, coord, axis, own, at: coord == told[1]          # no step of the chain
        try:
            self.assertIsNotNone(self.mismatch())          # the check can fail
        finally:
            loop.Record.computed_member = was
        self.assertIsNone(self.mismatch())

    def test_a_list_row_taken_out_of_the_record_moves_no_answer_where_a_link_places_the_thing(self):
        names = ("DEPTH.n", "s0", "s1")
        rows = [link("s0", "DEPTH.n"), link("s1", "s0")]
        full, at = make(names, rows, axis=self.AXIS, listed=[("DEPTH.n", "DEPTH.n"), ("DEPTH.n", "s0")])
        less, at2 = make(names, rows, axis=self.AXIS, listed=[("DEPTH.n", "DEPTH.n")])
        for t in names:
            self.assertEqual(ask(full, "DEPTH.n", t, at, self.AXIS), ask(less, "DEPTH.n", t, at2, self.AXIS), t)


class TestTheKeptClasses(unittest.TestCase):
    def test_a_class_of_packs_told_by_a_world_keeps_its_list(self):
        names = ("W", "x", "y", "PACKS.root")
        rec, at = make(names, [link("x", "W"), link("PACKS.root", "W", loop.SOURCE_WORD), link("W", "W")], listed=[("PACKS.root", "y")])
        self.assertIsNone(rec.computed_by("PACKS.root", "object", at))
        self.assertTrue(ask(rec, "PACKS.root", "y", at))
        self.assertFalse(ask(rec, "PACKS.root", "x", at))

    def test_a_delegation_class_of_drafts_told_by_a_world_keeps_its_list(self):
        # a class told by a world AND an operation (DRAFTS.pack-in-w1, DRAFTS.depth-in-w1) is no class of a world alone: it keeps its list, as the classes of packs do
        names = ("W", "x", "y", "DRAFTS.pack-in-w1")
        rec, at = make(names, [link("x", "W"), link("DRAFTS.pack-in-w1", "W", loop.SOURCE_WORD), link("W", "W")], listed=[("DRAFTS.pack-in-w1", "y")])
        self.assertIsNone(rec.computed_by("DRAFTS.pack-in-w1", "object", at))
        self.assertTrue(ask(rec, "DRAFTS.pack-in-w1", "y", at))
        self.assertFalse(ask(rec, "DRAFTS.pack-in-w1", "x", at))
        with mock.patch.object(loop, "WORLD_LISTED", ("PACKS.",)):          # the plant: the class off the kept list is computed, and x reads in, y out
            self.assertEqual(rec.computed_by("DRAFTS.pack-in-w1", "object", at)[0], "world")

    def test_a_kind_class_as_the_coordinate_of_a_world_told_class_reads_out_it_lies_in_no_place(self):
        # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b) (archi :13146 Q2): a kind class lies in no place and is no member of a world's class; the listing of the kind classes left with the member rows
        names = ("W", "x", "class:foo", "ROOT.t")
        rows = [link("class:foo", "class:kind", "NS"), link("x", "W"), link("ROOT.t", "W", loop.SOURCE_WORD), link("W", "W")]
        rec, at = make(names, rows, listed=[("ROOT.t", "class:foo")])
        self.assertEqual(rec.computed_by("ROOT.t", "object", at)[0], "world")
        self.assertFalse(ask(rec, "ROOT.t", "class:foo", at))          # no row places it: the chain does not reach the world
        self.assertTrue(ask(rec, "ROOT.t", "x", at))          # a thing placed in the world is read by the chain
        self.assertTrue(ask(today(rec), "ROOT.t", "class:foo", at))          # CONTROL: today's reading, from the list, says yes: the check can fail

    def test_a_kind_class_keeps_its_list_and_its_kind_link_reading(self):
        names = ("class:foo", "OBJ.foo", "TGT.foo", "x", "y")
        rows = [link("class:foo", "class:kind", "NS"), link("x", "class:foo", "NS")]
        rec, at = make(names, rows, listed=[("OBJ.foo", "y")])
        self.assertIsNone(rec.computed_by("OBJ.foo", "object", at))
        self.assertTrue(ask(rec, "OBJ.foo", "y", at))          # the list holds y
        self.assertFalse(ask(rec, "OBJ.foo", "x", at))         # the kind link alone does not: the present reading, named
        self.assertIsNone(rec.computed_by("TGT.foo", "target", at))

    def test_a_class_that_no_nesting_step_tells_keeps_its_list(self):
        for cls in ("ACTIVITIES", "PACKS.hand", "VIEW.system", "ACTIVITIES@system"):
            rec, at = make(("x", cls), [], listed=[(cls, "x")])
            self.assertIsNone(rec.computed_by(cls, "object", at), cls)
            self.assertTrue(ask(rec, cls, "x", at), cls)

    def test_a_depth_class_off_the_stamp_depth_axis_keeps_its_list(self):
        rec, at = make(("DEPTH.up", "x"), [], listed=[("DEPTH.up", "x")])
        self.assertIsNone(rec.computed_by("DEPTH.up", "object", at))
        self.assertTrue(ask(rec, "DEPTH.up", "x", at))


class TestTheFence(unittest.TestCase):
    def test_no_tool_source_names_the_plans_folder(self):
        with open(LOOP_PATH, encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn("planning" + "/", src)


if __name__ == "__main__":
    unittest.main()
