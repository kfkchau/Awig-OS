# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads, at the line of an act that founds a thing, which class that lists a world holds the thing: the place that the act names, the root where it names none). HOST ONLY: crafted scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PART-V-G - FOR ITS OWN DECISION, THE THING THAT AN ACT FOUNDS LIES IN THE PLACE THAT THE ACT NAMES, THE ROOT WHERE IT NAMES NONE: tools/constitution/loop.py (Record.own_links, own_born, source_world, member, steps; Placed) and
tools/constitution/rules_as_regions.py (things_in_world: what a view holds of the root). (plan sha256 95455a955c6985f62426d18615221c6fc34e7ee1e18ea4c74a3c66996c9d4fd4; archi :12174 (A) (B), :12212; mtr [M1].)
A class that LISTS A WORLD (its definition row names the world: its nesting source) holds a thing that its list could not hold when the thing's chain reaches the world; the thing is the asked act's own birth, or a thing that a laid act birthed. ONE computed step; nothing stored.
A thing that the record's own founding holds, and that the list does not, stays out. Each check is a function that asserts; each plant changes the reading and the same check must refuse it.
The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import rules_as_regions as rar

lf = loop.line_form
rs = loop.rs
FOUND_OP, NEW, W1, W2, EX = "found-it", "newthing", "w1", "w2", "existing"
ROOTCLS, W1CLS, W2CLS = "ROOTCLS", "W1CLS", "W2CLS"          # three classes: each lists one world (its definition row names the world), each holds the typed thing EX or nothing


def make():
    """-> the scratch Record: the founding operation, the worlds w1 and w2 (each nested in the root by a link row), one existing thing placed in the root, and three classes that list a world (a definition row of the word field-range names it); the lists hold the existing thing only."""
    rows = sc.scratch_rows()
    names = ["root", "mints", "val", "CREATE-OP", FOUND_OP, ROOTCLS, W1CLS, W2CLS, W1, W2, EX, "CREATE-RELATIONSHIP", "NS", "field-range", "orphan", "kind-k", "in-w1", "in-w2", "class:kind"]
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    t0 = lf.names_to_ids(rows)
    rows.append({"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(FOUND_OP, "%s-%s" % (t0.id_of("mints"), t0.id_of("val")))})
    for child, parent in ((W1, "root"), (W2, "root"), (EX, "root"), ("orphan", "root"), ("in-w1", W1), ("in-w2", W2), ("kind-k", "class:kind")):          # a world is a thing that other things lie in; orphan lies in the root and no list holds it
        rows.append({"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": child, "target": lf.Detailed(parent, "NS")})
    for cls, world in ((ROOTCLS, "root"), (W1CLS, W1), (W2CLS, W2)):
        rows.append({"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": cls, "target": lf.Detailed(world, "field-range")})
        region = rs.region_name("object", cls)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "object"), "object": region, "target": cls})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": m, "target": region} for m in (cls, EX)]
    table, lines = rs.encode(rows)
    return loop.Record(lines, table)


def asked(rec, name, place=None, found=True):
    """-> (the act's own rows, at): the founding row of `name` (its object carries the one detail <lies_in id>-<place id> where `place` is given) or, with found=False, a plain birth row with a kind link only."""
    at = len(rec.lines) + 1
    if found:
        return [{"actor": "ann", "action": FOUND_OP, "object": name, "target": name}], at
    return [{"actor": "ann", "action": "CREATE-INFO", "object": name}], at


def read(rec, rows, at):
    return loop.Placed(rec, rec.own_links(rows, at), rec.own_founded(rows), rec.own_born(rows, at))


def table_with(rec, name):
    return rec.table.supplemented({name: len(rec.lines) + 1})


# ---------------------------------------------------------------- the checks
def check_the_class_that_lists_the_root_holds_the_founded_thing(rec):
    rows, at = asked(rec, NEW)
    p = read(rec, rows, at)
    assert p.member(ROOTCLS, NEW, "object", at=at), "the thing lies in the root (the place the act names none of); the class that lists the root holds it"
    assert not p.member(W1CLS, NEW, "object", at=at) and not p.member(W2CLS, NEW, "object", at=at), "a class that lists another world does not hold it"
    assert rec.own_links(rows, at) == [(NEW, "root")], rec.own_links(rows, at)


def check_a_thing_born_with_no_placing_row_lies_in_the_root(rec):
    rows, at = asked(rec, "viewlike", found=False)
    rows = rows + [{"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": "viewlike", "target": lf.Detailed("kind-k", "NS")}]
    p = read(rec, rows, at)
    assert ("viewlike", "root") in rec.own_links(rows, at), "a kind link places nothing: the root, core by default"
    assert p.member(ROOTCLS, "viewlike", "object", at=at)


def check_nothing_is_stored(rec):
    """the record is the same after the decision: no row, no link, no kept chain names the thing; read without the act's rows the thing is held nowhere"""
    rows, at = asked(rec, NEW)
    before = (len(rec.lines), len(rec.edges), dict(rec.founded), len(rec.links))
    read(rec, rows, at).member(ROOTCLS, NEW, "object", at=at)
    assert before == (len(rec.lines), len(rec.edges), dict(rec.founded), len(rec.links)), "the record is unchanged by the decision"
    assert not rec.member(ROOTCLS, NEW, "object", at=at), "read without the act's own rows the thing is held nowhere: nothing was kept"
    assert rec.chain(NEW, "object", (), at) == frozenset([NEW]), "no chain of the thing reaches anything but itself: the step was the act's own, never kept"


def check_the_record_own_thing_that_the_list_lacks_stays_out(rec):
    """RE-CUT by AWIG-SW6E BUILD 4 PART 4a-1 (archi :13054 (a)): a class told by a world holds a thing when its recorded chain reaches the world and reads no list: the orphan lies in the root by a recorded link and no list holds it, so it IS a member (it was kept out by the list before)"""
    assert rec.laid_from is None
    assert rec.member(ROOTCLS, "orphan", "object", at=len(rec.lines) + 1)
    assert rec.member(ROOTCLS, EX, "object", at=len(rec.lines) + 1), "the typed member is a member, as before"


def check_a_laid_thing_with_no_row_that_places_it_lies_in_the_root(rec):
    """a thing that a laid act birthed (from laid_from on) and that no row places lies in the root by one step; the same thing before laid_from does not"""
    t2 = rec.table
    n = len(rec.lines)
    rows = [{"actor": "ann", "action": sc.CREATE, "object": "laidthing"}]
    table = t2.supplemented({"laidthing": n + 1})
    lines = list(rec.lines) + [lf.encode_row(r, table, [sc.TIME] * 3) for r in rows]
    plain, laid = loop.Record(lines, table), loop.Record(lines, table)
    laid.laid_from = n + 1          # set at once after the build, as the lay does, before any reading
    at = len(lines) + 1
    assert not plain.member(ROOTCLS, "laidthing", "object", at=at), "a record with no laid_from: the founding places what it places"
    assert laid.member(ROOTCLS, "laidthing", "object", at=at), "from laid_from on: no row places it, so it lies in the root, and the class that lists the root holds it"
    assert not laid.member(W1CLS, "laidthing", "object", at=at), "and in no other world"
    assert loop.Record(lines, table).member(ROOTCLS, "orphan", "object", at=at), "RE-CUT (BUILD 4 PART 4a-1): a thing born before laid_from is held by the recorded chain that places it in the root, no list read"


def check_a_place_named_is_the_place(rec):
    """the thing lies in the world that the act's own link row names (a placement), not in the other"""
    rows, at = asked(rec, "placed1", found=False)
    rows = rows + [{"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": "placed1", "target": lf.Detailed(W1, "NS")}]
    p = read(rec, rows, at)
    assert p.member(W1CLS, "placed1", "object", at=at) and p.member(ROOTCLS, "placed1", "object", at=at), "in w1, which lies in the root"
    assert not p.member(W2CLS, "placed1", "object", at=at), "not in w2"
    assert ("placed1", "root") not in rec.own_links(rows, at), "a placed thing is given no second place"


def check_a_view_holds_what_the_world_gives(m):
    """what a view holds of the root is computed from the world: the things that lie in it and the things that no row places (not those declared outside); no typed name"""
    got = set(rar.things_in_world(m, "root"))
    below = rar.Links(m.nest).under("root")
    want = set(x for x in m.object_things if x in below or (x not in m.nest and x not in m.outside))
    assert got == want, sorted(got ^ want)[:5]
    assert not (got & (set(m.outside) - set(below))), "a thing declared outside, that no row places, stays out"
    assert "q1" in got, "a case thing that no row places lies in the root"


class TestAFoundedThingLiesInThePlaceItsActNames(unittest.TestCase):
    def setUp(self):
        self.rec = make()

    def test_the_class_that_lists_the_root_holds_the_founded_thing(self):
        check_the_class_that_lists_the_root_holds_the_founded_thing(self.rec)

    def test_a_thing_born_with_no_placing_row_lies_in_the_root(self):
        check_a_thing_born_with_no_placing_row_lies_in_the_root(self.rec)

    def test_nothing_is_stored(self):
        check_nothing_is_stored(self.rec)

    def test_a_thing_of_the_records_own_founding_stays_as_its_list_holds_it(self):
        check_the_record_own_thing_that_the_list_lacks_stays_out(self.rec)

    def test_a_laid_thing_that_no_row_places_lies_in_the_root(self):
        check_a_laid_thing_with_no_row_that_places_it_lies_in_the_root(self.rec)

    def test_the_place_that_a_row_names_is_the_place(self):
        check_a_place_named_is_the_place(self.rec)

    def test_a_view_holds_what_the_world_gives(self):
        check_a_view_holds_what_the_world_gives(rar.Model(rar.Pack()))

    def test_the_sources_are_read_from_the_definition_rows(self):
        self.assertEqual(self.rec.source_world(ROOTCLS, len(self.rec.lines) + 1), "root")
        self.assertEqual(self.rec.source_world(W1CLS, len(self.rec.lines) + 1), W1)
        self.assertIsNone(self.rec.source_world(EX, len(self.rec.lines) + 1), "a thing that is no class lists no world")


class TestEachPlantTurnsRed(unittest.TestCase):
    """each plant changes the reading; the same check must refuse it"""

    def setUp(self):
        self.rec = make()
        self.saved = (loop.Record.own_links, loop.Record.member, rar.things_in_world)

    def tearDown(self):
        loop.Record.own_links, loop.Record.member, rar.things_in_world = self.saved

    def test_plant_a_founded_thing_given_no_place_is_held_nowhere(self):
        loop.Record.own_links = lambda self, rows, at=None: []
        with self.assertRaises(AssertionError):
            check_the_class_that_lists_the_root_holds_the_founded_thing(self.rec)

    def test_plant_a_founded_thing_placed_in_a_world_the_act_did_not_name(self):
        orig = loop.Record.own_links
        loop.Record.own_links = lambda self, rows, at=None: [(c, W1 if p == "root" else p) for c, p in orig(self, rows, at)]
        with self.assertRaises(AssertionError):
            check_the_class_that_lists_the_root_holds_the_founded_thing(self.rec)

    def test_plant_a_membership_kept_after_the_decision(self):
        orig = loop.Record.member

        def keeping(self, cls, coord, axis, own=(), at=None, new=()):
            got = orig(self, cls, coord, axis, own, at, new)
            if got:
                self.founded[coord] = at          # the membership is kept (stored) after the act's decision
            return got
        loop.Record.member = keeping
        with self.assertRaises(AssertionError):
            check_nothing_is_stored(self.rec)

    def test_plant_a_list_of_names_typed_for_a_view_class(self):
        orig = rar.things_in_world
        rar.things_in_world = lambda model, world: list(orig(model, world)) + ["typed-by-hand"]
        with self.assertRaises(AssertionError):
            check_a_view_holds_what_the_world_gives(rar.Model(rar.Pack()))

    def test_plant_a_thing_of_the_records_own_founding_read_from_the_list_not_the_chain(self):
        """RE-CUT (BUILD 4 PART 4a-1): the plant is the old reading, a class told by a world read from its list; the check (the chain places the orphan in the root) must refuse it"""
        was = loop.Record.computed
        loop.Record.computed = False
        try:
            with self.assertRaises(AssertionError):
                check_the_record_own_thing_that_the_list_lacks_stays_out(self.rec)
        finally:
            loop.Record.computed = was

    def test_plant_a_declared_outside_thing_taken_into_the_root(self):
        orig = rar.things_in_world
        rar.things_in_world = lambda model, world: list(orig(model, world)) + ["f9"]
        with self.assertRaises(AssertionError):
            check_a_view_holds_what_the_world_gives(rar.Model(rar.Pack()))


if __name__ == "__main__":
    unittest.main()
