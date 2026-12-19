# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the generator of the law table's side text lays a table class 'lists:root' with the world's things and the kind classes, as a view's listing is laid). HOST ONLY: the generator, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-RK-1 - THE ROOT's CLASS LISTS THE KIND CLASSES: tools/constitution/rules_as_regions.py (the table form 'lists:<world>', the one site). ROOT.every-thing, its twin and their meets hold the kind classes beside the things, one list on both axes; a class of another world keeps its things alone.
Each check asserts over a side text; each plant is a change the same check must refuse. The kept side file's freshness is its own test (red until the file is written again by the generator's --write-side)."""
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import rules_as_regions as rar

SIDE = os.path.join(REPO, rar.SIDE_PATH) if not os.path.isabs(rar.SIDE_PATH) else rar.SIDE_PATH
ROOT_CLASSES = ["ROOT.every-thing" + s for s in ("", "@ai", "@human", "@program", "@system")]
GUARD = '        if kind == "lists" and world_of(arg) == ROOT_WORLD:'
_cache = {}


def members(text, name, axis):
    return [f[3] for f in (l.split("\t") for l in text.split("\n")) if len(f) > 3 and f[0] == "member" and f[1] == name and f[2] == axis]


def kinds(m):
    return [kc for kcs in m.founding_sets.values() for kc in kcs] + list(m.own_kind_classes.values())


def gen(src_edit=None, table=None):
    """-> (text, kind classes): the generator as laid, or its source with one edit"""
    src = open(rar.__file__, encoding="utf-8").read()
    if src_edit:
        assert src.count(src_edit[0]) == 1
        src = src.replace(*src_edit)
    mod = types.ModuleType("tools.constitution.rules_as_regions_rk1")
    mod.__file__ = rar.__file__
    mod.__package__ = "tools.constitution"
    sys.modules[mod.__name__] = mod
    exec(compile(src, rar.__file__, "exec"), mod.__dict__)
    seen = {}
    real = mod.Model.__init__

    def init(self, *a, **k):
        real(self, *a, **k)
        seen["m"] = self
    mod.Model.__init__ = init
    text, m = mod.generate(law_table=table)
    return text, kinds(seen["m"])


def the_text():
    if "t" not in _cache:
        _cache["t"] = gen()
    return _cache["t"]


def check_root_lists_the_kind_classes(text, ks):
    assert len(ks) > 0
    for c in ROOT_CLASSES:
        for tw in (c, c.replace("every-thing", "every-thing.target", 1)):
            ax = "object" if tw == c else "target"
            got = set(members(text, tw, ax))
            miss = [k for k in ks if k not in got]
            assert not miss, "%s lacks kind classes %s" % (tw, miss[:3])
        assert set(members(text, c, "object")) == set(members(text, c.replace("every-thing", "every-thing.target", 1), "target")), "twin differs: " + c
    return True


def check_the_three_views_stand_in_the_views_class(text, ks):
    return "class:view" in members(text, "ROOT.every-thing@human", "object") and "class:view" in members(text, "ROOT.every-thing.target@human", "target")


def check_another_world_keeps_its_things_alone(text, ks):
    got = members(text, "RK1.w1-things", "object")
    assert got, "the scratch class lists nothing"
    leak = [k for k in ks if k in got]
    assert not leak, "a kind class in a class of another world: %s" % leak[:3]
    return True


def check_the_kept_side_holds_every_laid_line(text, kept_text):
    kept = set(kept_text.split("\n"))
    miss = [l for l in text.split("\n") if l not in kept]
    assert not miss, "kept side lacks %d lines" % len(miss)
    return True


def red(fn, *a):
    try:
        return not fn(*a)
    except AssertionError:
        return True


def w1_table():
    base = open(os.path.join(REPO, "planning/method/AWIG-LAW-TABLE-v0.1-2026-11-26.tsv"), encoding="utf-8").read().split("\n")
    row = next(l for l in base if l.startswith("CLASS\tROOT.every-thing\t")).split("\t")
    row[1] = "RK1.w1-things"
    row[13] = "lists:w1"
    fd, p = tempfile.mkstemp(suffix=".tsv")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write("\n".join(base[:-1] if base[-1] == "" else base) + "\n" + "\t".join(row) + "\n")
    return p


def world_class_member_rows(text):
    """the member rows the side text holds for a class told by a world (its nesting-source link names one; PACKS and DRAFTS keep their listing)"""
    rows = [l.split("\t") for l in text.split("\n") if l and not l.startswith("#")]
    worlds = set(f[2] for f in rows if f[0] == "link" and f[1] == "nesting-source" and not f[2].startswith(("PACKS.", "DRAFTS.")))
    return [f for f in rows if f[0] == "member" and f[1] in worlds]


class RK1(unittest.TestCase):
    """RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b) (archi :13146 Q2: 'PART RK-1's listing of the kind classes leaves with the 6,740'): a kind class lies in no place and is no member of a world's class, so no class told by a world lists one: the root's class, its twin and its meets list NO member row.
    The checks below are the old ones turned: they pass on the text as the generator writes it now and red on a text that lists a kind class in a world class."""

    def test_no_class_told_by_a_world_lists_a_member_row_and_none_lists_a_kind_class(self):
        text, ks = the_text()
        self.assertEqual(world_class_member_rows(text), [])
        self.assertTrue(ks)          # the kind classes stand in the text (their kind links, the OBJ.<kind> classes that list them): only the world classes' listing left

    def test_plant_a_kind_class_listed_in_the_root_class_turns_the_check_red(self):
        text, ks = the_text()
        kc = sorted(ks)[0] if not isinstance(ks, dict) else sorted(ks)[0]
        planted = text + "\n" + "\t".join(("member", "ROOT.every-thing", "object", kc, "-"))
        self.assertTrue(world_class_member_rows(planted), "the check can fail")

    def test_the_kept_side_file_equals_the_generators_text(self):
        text, ks = the_text()
        self.assertEqual(open(SIDE, encoding="utf-8").read(), text)          # red until --write-side writes the file again


if __name__ == "__main__":
    unittest.main()
