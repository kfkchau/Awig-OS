# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (written answers of generated cases, the decider's one membership reading, a view as a region by its declared condition).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART PV-1 (mtr's plan text, archi :12292 (1), (3), (4), countersigned :12297): the tests read the OS's view as archi's PART V rows say.

Host only; reads the tree and the committed side file; boots nothing.
  TestG5               each generated case G5 is written REFUSED with archi's reason, and the decider gives that answer (none typed to match)
  TestViewPair         the owner's VIEW-SERVICE on a declared view in the root is ALLOWED citing the human grant; a view thing of a declared other world is REFUSED
  TestPlants           a G5 case written ALLOWED turns red; view-z asserted ALLOWED turns red; the sight class typed as a list of members turns red
"""
import os
import unittest

import tests.test_awigos_cc11a_rules_as_regions as c11

rar = c11.rar
REASON = "a thing of a declared other world lies outside the openness grant for every actor class; the OS's view holds every thing, sight alone gives no act (archi :12292)"
# HELD, named, until archi rules: the cases the decider ALLOWS over archi's rows (AMEND-PACK's far object name-z lies in the root: a row of the law missing or a case far point to re-cut: raised to archi, never an answer typed to match).
HELD = ("G5.AMEND-PACK.system",)
SIGHT_CLASS_PREFIX = "OBJ.view@"


def g5(w):
    return [c for c in w["gen"] if c.id.startswith("G5.")]


def sight_classes_typed(side):
    """the rows of the side file that name a sight class OBJ.view@<class> (archi's rows replace it)."""
    return [r for r in side if SIGHT_CLASS_PREFIX in " ".join(str(x) for x in r[1:4])]


class TestG5(unittest.TestCase):
    def test_every_g5_case_is_written_refused_with_the_reason(self):
        cs = g5(c11.world())
        self.assertTrue(cs)
        self.assertEqual(sorted(set((c.expect, c.ground) for c in cs)), [("REFUSED", REASON)])

    def test_the_decider_gives_each_written_answer_but_the_held(self):
        w = c11.world()
        rows, red, _holes = rar.run_cases(w["record"], g5(w))
        self.assertEqual([r for r in red if r not in HELD], [])

    def test_no_system_g5_case_is_typed_allowed(self):
        w = c11.world()
        self.assertEqual([c.id for c in g5(w) if c.expect == "ALLOWED"], [])


class TestViewPair(unittest.TestCase):
    T = c11.TestSH1P2TheViewPairListsItsKindClass

    def test_a_declared_view_in_the_root_is_allowed_citing_the_human_grant(self):
        t = self.T()
        rec = t.laid(c11.world()["side"])
        self.assertEqual(t.answer(rec, "view-a"), ("ALLOW", t.RULE, "membership"))

    def test_a_view_thing_of_a_declared_other_world_is_refused(self):
        t = self.T()
        rec = t.laid(c11.world()["side"])
        self.assertEqual(t.answer(rec, "view-z")[0], "REFUSE")

    def test_the_sight_class_is_not_pinned_in_the_side_file(self):
        self.assertEqual(sight_classes_typed(c11.world()["side"]), [])


class TestPlants(unittest.TestCase):
    def test_plant_a_g5_case_written_allowed_turns_red(self):
        w = c11.world()
        one = [c for c in g5(w) if c.id not in HELD][0]
        bad = rar.Case(one.id, one.group, one.point, one.at, "ALLOWED", one.ground, one.role)
        _rows, red, _h = rar.run_cases(w["record"], [one, bad])
        self.assertEqual(red, [one.id], "the control stays green; the planted one is red")

    def test_plant_a_view_thing_of_another_world_asserted_allowed_turns_red(self):
        """the plant: view-z made a member of the human grant's object set (object and target sets, read from the scope rows) turns the answer ALLOW, so the refusal this part pins turns red; the control stays REFUSE."""
        w = c11.world()
        t = TestViewPair.T()
        self.assertEqual(t.answer(t.laid(w["side"]), "view-z")[0], "REFUSE")
        sets = dict((r[2], r[3]) for r in w["side"] if r[0] == "scope" and r[1] == t.RULE)
        side = list(w["side"]) + [("member", sets[ax], ax, "view-z", "-", 0) for ax in ("object", "target")]
        self.assertEqual(t.answer(t.laid(side), "view-z")[0], "ALLOW")

    def test_plant_the_sight_class_typed_as_a_list_of_members_turns_red(self):
        side = list(c11.world()["side"])
        self.assertEqual(sight_classes_typed(side), [])
        side.append(("member", "OBJ.view@human", "object", "view-a", "-", 0))
        self.assertTrue(sight_classes_typed(side))


if __name__ == "__main__":
    unittest.main()
