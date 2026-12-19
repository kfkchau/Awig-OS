# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the scratch world of the gate's tests places each thing it births in its root, as the one writer does). HOST ONLY: crafted scratch records; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-SP1 - THE SCRATCH WORLD PLACES ITS BIRTHS AS THE ONE WRITER DOES: tools/constitution/scenarios.py (build_record, birth_places). (mtr's plan of 7 Dec 2026, test tooling.)
build_record lays ONE place link into the record's root for each thing and rule the side file births (never a class, a region or the root); a thing the side file places keeps its place. Each check asserts; each plant is a change the same check must refuse.
The binding read for tests/suite_classes.py is tools/constitution/scenarios.py."""
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import scenarios as sc

SIDE = "\n".join("\t".join(r) for r in (
    ("kind", "name", "axis", "value", "note"),
    ("thing", "alpha", "object", "-", "-"), ("thing", "beta", "object", "-", "-"), ("thing", "gamma", "object", "-", "-"), ("thing", "root", "object", "-", "-"),
    ("class", "OBJ.set", "object", "-", "-"), ("member", "OBJ.set", "object", "alpha", "-"),
    ("rule", "R1", "-", "-", "-"),
    ("link", "nesting-link", "beta", "alpha", "-"),
)) + "\n"


def world(patch=None):
    c1 = sc.c1_for_tests()
    side = c1.parse_side(SIDE)
    if patch is None:
        return c1, side, sc.build_record(c1, side)
    with mock.patch.object(sc, "birth_places", patch):
        return c1, side, sc.build_record(c1, side)


def reaches(rec, name):
    return rec.root in rec.chain(name, "object")


class TestBirthPlaces(unittest.TestCase):
    def test_a_born_thing_reads_in_the_root_by_the_chain(self):
        _c1, _side, rec = world()
        for n in ("gamma", "R1"):
            self.assertTrue(reaches(rec, n), n)

    def test_plant_no_place_link_reads_out_of_the_root(self):
        _c1, _side, rec = world(lambda c1, side, rows: [])
        self.assertFalse(reaches(rec, "gamma"))
        self.assertFalse(reaches(rec, "R1"))

    def test_a_place_the_side_file_states_is_kept(self):
        c1, side, _rec = world()
        rows = sc.store_rows(c1, side)
        objs = [r["object"] for r in sc.birth_places(c1, side, rows)]
        self.assertNotIn("beta", objs)
        self.assertEqual(sorted(objs), ["R1", "alpha", "gamma"])

    def test_no_class_and_no_root_is_given_a_place_link(self):
        c1, side, _rec = world()
        rows = sc.store_rows(c1, side)
        objs = set(r["object"] for r in sc.birth_places(c1, side, rows))
        self.assertFalse(objs & {"OBJ.set", "root"})

    def test_plant_a_class_given_a_place_link_reds(self):
        c1, side, _rec = world()
        rows = sc.store_rows(c1, side)
        real = set(r["object"] for r in sc.birth_places(c1, side, rows))
        check = lambda objs: self.assertFalse(objs & {"OBJ.set", "root"}, "a class or the root is given a place link")
        check(real)
        with self.assertRaises(AssertionError):
            check(real | {"OBJ.set"})          # the plant: the same list with a class placed
        with self.assertRaises(AssertionError):
            check(real | {"root"})

    def test_the_decider_answers_over_the_scratch_world_do_not_move(self):
        c1, side, rec = world()
        _c1, _s, bare = world(lambda c, s, r: [])
        self.assertEqual(rec.root, bare.root)


if __name__ == "__main__":
    unittest.main()
