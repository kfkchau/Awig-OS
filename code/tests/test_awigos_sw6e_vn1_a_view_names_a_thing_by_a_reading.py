# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SW6E-PART-VN-1 - A VIEW NAMES A THING BY A READING (planning/exec/AWIG-SW6E-PART-VN-1-A-VIEW-NAMES-A-THING-BY-A-READING.md).
The binding read for tests/suite_classes.py is the finder of the made copy that this module reads: stick_copy (or the folder VN1_COPY names).
The reader gives a thing its name by one reading of the record's own table at the line (tools/constitution/reader.py things_named) and reads no alias row for a name.
Plants (each must be seen to red): a reader that reads the alias rows for a name (a thing born after them has none); a computed name changed by one character against the one reading's names. NOTE[SW6E-B4A2] the stored alias rows left the copy (part 4a-2): the second class reads no stored text."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import declared_in_record as dr
from tools.constitution import reader as rd

from tools.probe import stick_copy          # (BUILD 1B-2) the tree keeps no copy: the finder gives the made copy of the tree's seed
COPY = os.environ.get("VN1_COPY") or stick_copy.copy_path()
NEW = "newthing"


def after_a_write():
    """the scratch record with ONE thing born by a later row (the person's act), and one event row of it."""
    extra = [{"actor": rd.CREATOR, "action": rd.CREATE, "object": NEW},
             {"actor": rd.CREATOR, "action": "define", "object": NEW}]
    return rd.scratch_record(extra=extra)


def moved_names(rec):
    """-> [(viewer, thing)] whose name in a viewer class's map is not the one computed name of the thing (NOTE[SW6E-B4A2] the stored alias rows left the copy with part 4a-2, so the oracle of a stored text is gone: the one reading's own names are the oracle that every viewer class's map must equal)."""
    names = rec.names()
    return [(v, t) for v, m in rec.aliases.items() for t, n in m.items() if names.get(t) != n]


class ANewThingIsNamedAtTheLine(unittest.TestCase):
    def test_the_thing_born_after_every_alias_row_has_a_name_for_every_viewer_class(self):
        rec = after_a_write()
        self.assertTrue(rec.aliases)
        for viewer, names in rec.aliases.items():
            self.assertIn(NEW, names, viewer)
            self.assertEqual(rec.thing_text(rec.declaration("V-WORKFORCE"), NEW), names[NEW])

    def test_the_name_is_the_same_for_every_viewer_class(self):
        rec = after_a_write()
        maps = list(rec.aliases.values())
        self.assertTrue(all(m == maps[0] for m in maps))

    def test_no_alias_row_is_read_for_a_name(self):
        rec = rd.scratch_record()
        self.assertEqual(rec.names()["ann"], "ann")
        self.assertNotEqual(rec.names()["ann"], rd.alias_of("workforce", "ann"))

    def test_a_text_two_things_share_takes_a_number(self):
        self.assertEqual(rd.alias_texts({"a": 1, "b": 2, "c": 3}, {1: "same", 2: "same", 3: "other"}, ["a", "b", "c"]), {"a": "same", "b": "same (2)", "c": "other"})

    def test_a_blob_is_named_by_its_carrier_and_parameter(self):
        self.assertEqual(rd.carrier_texts({"blob:a": ("ROOT-NEG-5", "enforced_by", 3797)}, lambda t: t), {"blob:a": "the enforced_by of ROOT-NEG-5"})

    def test_the_views_step_imports_the_one_function_from_the_reader(self):
        self.assertIs(dr.alias_texts, rd.alias_texts)
        self.assertIs(dr.carrier_texts, rd.carrier_texts)
        self.assertIs(dr.blob_carriers, rd.blob_carriers)

    def test_plant_a_reader_that_reads_the_alias_rows_for_a_name_refuses_the_new_thing(self):
        """PLANT 1: names held to the things a stored alias row names (what the old reader knew): the thing born after them has no alias and the view is refused whole."""
        control = after_a_write()
        decl = control.declaration("V-WORKFORCE")
        self.assertEqual(control.thing_text(decl, NEW), NEW)
        known = set(rd.scratch_record().names())                       # what a record read up to the alias rows names
        real = rd.things_named
        rd.things_named = lambda *a, **k: dict((t, n) for t, n in real(*a, **k).items() if t in known)
        try:
            planted = after_a_write()
            with self.assertRaises(rd.ViewRefused) as cm:
                planted.thing_text(planted.declaration("V-WORKFORCE"), NEW)
        finally:
            rd.things_named = real
        self.assertEqual(cm.exception.name, rd.NO_ALIAS)


class TheComputedNameIsTheNameOfEveryViewerClass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lines, names, table = dr.read_copy(COPY)
        cls.rec = dr.make_record(lines, table, os.path.join(COPY, "blobs"))

    def test_the_copy_keeps_no_alias_row_and_every_viewer_class_has_the_computed_names(self):
        self.assertFalse(hasattr(self.rec, "pending_aliases"))          # NOTE[SW6E-B4A2] the alias rows left the copy and the reader keeps none
        self.assertTrue(self.rec.aliases)
        self.assertEqual(moved_names(self.rec), [])

    def test_every_viewer_class_a_view_names_has_the_names(self):
        for viewer in self.rec._viewers():
            self.assertIn(viewer, self.rec.aliases)
            self.assertEqual(self.rec.aliases[viewer], self.rec.names())

    def test_plant_a_computed_name_changed_by_one_character_reds_the_check(self):
        """PLANT 2: one computed name changed by one character, in memory: the check names it."""
        viewer = sorted(self.rec.aliases)[0]
        thing = sorted(self.rec.aliases[viewer])[0]
        saved = self.rec.aliases[viewer][thing]
        self.rec.aliases[viewer][thing] = saved + "x"
        try:
            got = moved_names(self.rec)
        finally:
            self.rec.aliases[viewer][thing] = saved
        self.assertEqual(got, [(viewer, thing)])
        self.assertEqual(moved_names(self.rec), [])


if __name__ == "__main__":
    unittest.main()
