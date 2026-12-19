# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the case world of the generator's tests places each thing it births in its root, as the one writer does). HOST ONLY: crafted scratch records; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-SP2 - THE GENERATOR's CASE WORLD PLACES ITS BIRTHS AS THE ONE WRITER DOES: tools/constitution/rules_as_regions.py (build_record). (mtr's plan of 7 Dec 2026, second sitting [M1] board :13102, test tooling; the twin of SP-1.)
build_record lays ONE place link into the world's root for each thing the generator's model puts there by default (things_in_world: no placing row, not declared outside); never an outside thing, a class or the root; a thing the side file places keeps its place. Each plant is a change the same check must refuse.
The binding read for tests/suite_classes.py is tools/constitution/rules_as_regions.py."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import rules_as_regions as rg
from tools.constitution import loop as GL

_C = {}


def world():
    if not _C:
        text = open(rg.SIDE_PATH, encoding="utf-8").read()
        rec, rows, lines, side = rg.build_record(text)
        base = rg.store_rows(side)
        _C.update(rows=rows, lines=lines, side=side, base=base, laid=rows[len(base):], model=rg.build_record._model, table=rec.table)
    return _C


def reaches(w, name, lines=None):
    key = "plain" if lines is None else "bare"
    if key not in w:
        w[key] = GL.Record(lines if lines is not None else w["lines"], w["table"])
    lrec = w[key]
    return lrec.root in lrec.chain(name, "object")


def check_laid(w, laid):
    """The one check: no outside thing, no class, no root is placed, and every one placed is a thing the model puts in the root by default."""
    objs = set(r["object"] for r in laid)
    classes = set(t[1] for t in w["side"] if t[0] == "class")
    by_default = set(x for x in rg.things_in_world(w["model"], rg.ROOT_WORLD) if x not in w["model"].nest)
    assert not (objs & w["model"].outside), "an outside thing is given a place link"
    assert not (objs & classes), "a class is given a place link"
    assert "root" not in objs, "the root is given a place link"
    assert objs <= by_default, "a thing the model does not put in the root by default is placed"


class TestCaseBirthPlaces(unittest.TestCase):
    def test_a_thing_the_model_puts_in_the_root_by_default_reads_in_the_root_by_the_chain(self):
        w = world()
        self.assertTrue(w["laid"])
        for n in ("s1", "alice"):
            if n in set(r["object"] for r in w["laid"]):
                self.assertTrue(reaches(w, n), n)
        for r in w["laid"]:
            self.assertTrue(reaches(w, r["object"]), r["object"])

    def test_an_outside_thing_stays_out_of_the_root(self):
        w = world()
        out = [n for n in ("f9", "secret-value-s1", "nowhere") if n in set(t[1] for t in w["side"] if t[0] == "thing")]
        self.assertTrue(out)
        for n in out:
            self.assertFalse(reaches(w, n), n)
            self.assertNotIn(n, set(r["object"] for r in w["laid"]))

    def test_the_laid_rows_pass_the_check(self):
        w = world()
        check_laid(w, w["laid"])
        self.assertTrue(all(r["action"] == rg.CREATE_REL and r["target"].extra == rg.NS_DETAIL for r in w["laid"]))
        self.assertEqual(len(set(r["object"] for r in w["laid"])), len(w["laid"]))

    def test_plant_no_place_link_reads_out_of_the_root(self):
        w = world()
        _t, lines = rg.rs.encode(w["base"])
        n = w["laid"][0]["object"]
        self.assertTrue(reaches(w, n))
        self.assertFalse(reaches(w, n, lines))

    def test_plant_an_outside_thing_a_class_or_the_root_given_a_place_link_reds(self):
        w = world()
        mk = lambda n: dict(w["laid"][0], object=n)
        for n in ("f9", "root"):
            with self.assertRaises(AssertionError):
                check_laid(w, w["laid"] + [mk(n)])
        cls = next(t[1] for t in w["side"] if t[0] == "class")
        with self.assertRaises(AssertionError):
            check_laid(w, w["laid"] + [mk(cls)])

    def test_the_rows_before_the_place_links_do_not_move(self):
        w = world()
        self.assertEqual(w["rows"][:len(w["base"])], w["base"])

    def test_a_thing_the_side_file_places_keeps_its_place(self):
        w = world()
        placed = set(t[2] for t in w["side"] if t[0] == "link" and t[1] == rg.NESTING_LINK)
        self.assertTrue(placed)
        self.assertFalse(placed & set(r["object"] for r in w["laid"]))


if __name__ == "__main__":
    unittest.main()
