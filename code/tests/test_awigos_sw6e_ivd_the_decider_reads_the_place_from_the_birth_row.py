# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads where a founded thing lies from the one detail on the object of its birth row: the place that the row names, one computed nesting
# step from the thing to that place, the root where the row names none). HOST ONLY: crafted scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PIV-D - THE DECIDER READS WHERE A FOUNDED THING LIES FROM ITS BIRTH ROW's OBJECT DETAIL: tools/constitution/loop.py (Record.place_named, read_founding, steps, own_links, own_founded, Placed) and tools/constitution/sw6e_comparison.py (ask: the row the decider
is asked for a founding act carries the same one detail, laid by lay_place). (plan sha256 e069cb5b5de22eb600f4c187c663f104953b60c132b80d434740170b4c316a4a; archi :12047 (b); mtr :12094 (1).)
A founded thing lies in the place that the ONE detail on the object of its birth row names (<the place word's id>-<the place's id>), by ONE computed nesting step that is_placed and member read; nothing stored. Where the row names none: the root, as before.
The place is read from the object's detail, never from the row's target and never from an act's input. Each check is a function that asserts; each plant is a change to the reading that the same check must refuse.
The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py (the comparison tool's `ask` is checked here too).
"""
import ast
import inspect
import os
import sys
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import sw6e_comparison as C

lf = loop.line_form
rs = loop.rs
FOUND_OP, NEW, PLACE, OTHER = "found-it", "newthing", "space-p", "space-o"          # the founding operation, the new thing, the place its row names, another place
ROOTCLS, PLACECLS, OTHERCLS = "ROOTCLS", "PLACECLS", "OTHERCLS"          # a class that lists the root, one that lists the place, one that lists the other place


def make(detail=True, target=None, stored=False, word=True):
    """-> (Record, the founding row of NEW as name-form row): the scratch record, the founding operation's definition row, the two places founded by plain founding rows (so they lie in the root), three classes, then the birth row of NEW whose object carries the place detail
    <lies_in id>-<PLACE id> (`detail`), whose target is `target` (the object by R14 where None); `stored` writes a link row NEW -> PLACE besides (a placement kept as a row)"""
    rows = sc.scratch_rows()
    names = ["root", "mints", "mints_from", "val", "CREATE-OP", FOUND_OP, ROOTCLS, PLACECLS, OTHERCLS] + (["lies_in"] if word else []) + (["CREATE-RELATIONSHIP", "NS"] if stored else [])
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]
    t0 = lf.names_to_ids(rows)
    rows.append({"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(FOUND_OP, "%s-%s" % (t0.id_of("mints"), t0.id_of("val")))})
    rows += [{"actor": "ann", "action": FOUND_OP, "object": p, "target": p} for p in (PLACE, OTHER)]
    for cls, members in ((ROOTCLS, ("root",)), (PLACECLS, (PLACE,)), (OTHERCLS, (OTHER,))):
        region = rs.region_name("object", cls)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "object"), "object": region, "target": cls})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": m, "target": region} for m in (cls,) + members]
    table0, lines0 = rs.encode(rows)
    n = len(lines0)
    table = table0.supplemented({NEW: n + 1})          # the thing is born by its own row (a name born by a detailed object is given its birth line as the lay does: supplemented)
    obj = lf.Detailed(NEW, "%s-%s" % (table.id_of("lies_in"), table.id_of(PLACE))) if detail and word else NEW
    birth = {"actor": "ann", "action": FOUND_OP, "object": obj, "target": target or NEW}
    lines = lines0 + [lf.encode_row(birth, table, [sc.TIME] * 3)]
    if stored:
        link = {"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": NEW, "target": lf.Detailed(PLACE, table.id_of("NS"))}
        lines.append(lf.encode_row(link, table, [sc.TIME] * 3))
    return loop.Record(lines, table), birth


# ---------------------------------------------------------------- the checks
def check_it_lies_in_its_place(rec):
    b = rec.table.births[NEW]
    assert rec.member(PLACECLS, NEW, "object", at=b + 1), "a class that lists the place reaches the thing founded in it"
    assert rec.member(ROOTCLS, NEW, "object", at=b + 1), "a class that lists the root reaches it through the place (the place lies in the root)"
    assert not rec.member(OTHERCLS, NEW, "object", at=b + 1), "a class that lists another place does not reach it"
    assert rec.placed_in(NEW, at=b + 1) == frozenset([PLACE, "root"]), rec.placed_in(NEW, at=b + 1)
    assert rec.is_placed("object", NEW, at=b + 1) and rec.is_placed("target", NEW, at=b + 1), "a dot of the object line and of the target line, as before"


def check_where_the_row_names_no_place_it_lies_in_the_root(rec):
    b = rec.table.births[NEW]
    assert rec.member(ROOTCLS, NEW, "object", at=b + 1), "the root, as before"
    assert not rec.member(PLACECLS, NEW, "object", at=b + 1) and not rec.member(OTHERCLS, NEW, "object", at=b + 1)
    assert rec.placed_in(NEW, at=b + 1) == frozenset(["root"]), rec.placed_in(NEW, at=b + 1)


def check_the_place_is_the_detail_not_the_target(rec):
    """the row's target names ANOTHER place: the thing still lies in the place of the object's detail"""
    b = rec.table.births[NEW]
    assert rec.member(PLACECLS, NEW, "object", at=b + 1) and not rec.member(OTHERCLS, NEW, "object", at=b + 1), "the place is the object's detail, never the target"


def check_nothing_is_stored(rec):
    """the record holds ONE row that bears the thing (its birth row): the place is read from it, no member row or link row is written for the thing"""
    t = rec.table
    n = sum(1 for ln in rec.lines for r in (lf.decode_line(ln, t)[0],) if (r.get("object").value if isinstance(r.get("object"), lf.Detailed) else r.get("object")) == NEW)
    assert n == 1, "rows that name the thing: %d" % n
    assert not any(a == NEW for a, _b in rec.edges), "no nesting link row of the thing: %s" % rec.edges


def check_the_asked_row_carries_the_same_detail(rec, birth):
    """the row the decider is asked for the founding act IS the act's birth row: the same one detail; the decider reads the place from it for this act only"""
    at = len(rec.lines) + 1
    obj = birth["object"]
    plain = dict(birth, object=NEW)
    asked = dict(birth, object=NEW)
    asked["object"] = obj
    fresh = "fresh-" + NEW
    row = dict(asked, object=lf.Detailed(fresh, obj.extra))
    assert rec.own_founded([row]) == (fresh,), "an asked founding row whose object carries the detail still bears its thing"
    assert rec.own_links([row], at) == [(fresh, PLACE)], rec.own_links([row], at)
    assert rec.own_links([dict(plain, object=fresh)], at) == [(fresh, "root")], "no detail: the root"
    placed = loop.Placed(rec, rec.own_links([row], at), rec.own_founded([row]))
    assert placed.member(PLACECLS, fresh, "object", at=at) and placed.member(ROOTCLS, fresh, "object", at=at) and not placed.member(OTHERCLS, fresh, "object", at=at)
    assert placed.is_placed("object", fresh, at=at)


class TestTheDeciderReadsThePlaceFromTheBirthRow(unittest.TestCase):
    def setUp(self):
        self.rec, self.birth = make()

    # ---- A1 (i), (ii): the thing lies in its place
    def test_a_founded_thing_lies_in_the_place_that_its_birth_row_names(self):
        check_it_lies_in_its_place(self.rec)
        self.assertEqual(self.rec.founded_in, {NEW: PLACE}, "read from the one birth row that names a place; the two places named none")

    def test_the_place_is_read_through_the_places_own_step(self):
        b = self.rec.table.births[NEW]
        self.assertEqual(self.rec.placed_in(PLACE, at=b + 1), frozenset(["root"]))
        self.assertEqual(self.rec.placed_in(NEW, at=b + 1), frozenset([PLACE, "root"]), "the thing, then the place, then the root: nesting is transitive")

    def test_a_row_that_names_no_place_lies_in_the_root(self):
        rec, _b = make(detail=False)
        check_where_the_row_names_no_place_it_lies_in_the_root(rec)
        self.assertEqual(rec.founded_in, {})

    def test_a_record_with_no_place_word_reads_the_root_whatever_the_row_holds(self):
        rec, _b = make(word=False)
        check_where_the_row_names_no_place_it_lies_in_the_root(rec)

    def test_the_place_is_the_object_detail_not_the_target(self):
        rec, _b = make(target=OTHER)
        check_the_place_is_the_detail_not_the_target(rec)

    def test_nothing_is_stored(self):
        check_nothing_is_stored(self.rec)

    def test_place_named_reads_only_the_place_word(self):
        rec = self.rec
        word = rec.table.id_of("lies_in")
        good = lf.Detailed(NEW, "%s-%s" % (word, rec.table.id_of(PLACE)))
        self.assertEqual(rec.place_named(good), PLACE)
        self.assertEqual(rec.place_named(lf.Detailed(NEW, "%s-%s" % (rec.table.id_of("val"), rec.table.id_of(PLACE)))), None, "another word's detail names no place")
        self.assertEqual(rec.place_named(NEW), None)
        self.assertEqual(rec.place_named(lf.Detailed(NEW, "%s-zzzzzz" % word)), None, "an id that no name has: no place")

    def test_a_world_laid_forward_keeps_its_own_places(self):
        rec = self.rec
        n = len(rec.lines)
        t2 = rec.table.supplemented({"later": n + 1})
        laid = object.__new__(loop.Record)
        laid.__dict__.update(rec.__dict__)
        det = lf.Detailed("later", "%s-%s" % (t2.id_of("lies_in"), t2.id_of(OTHER)))
        laid.lines, laid.table = rec.lines + [lf.encode_row({"actor": "ann", "action": FOUND_OP, "object": det, "target": "later"}, t2, [sc.TIME] * 3)], t2
        laid.found_from(n + 1)
        self.assertEqual(laid.founded_in, {NEW: PLACE, "later": OTHER})
        self.assertEqual(rec.founded_in, {NEW: PLACE}, "the record the world was laid from is not changed")

    def test_the_chain_of_a_world_that_founded_a_thing_in_another_place_is_not_kept_across_places(self):
        a, _ = make()
        b = a.table.births[NEW]
        a.member(PLACECLS, NEW, "object", at=b + 1)          # fills the chain cache of the record
        self.assertEqual(a._found_sig[-1] != make(detail=False)[0]._found_sig[-1], True, "the key of a reading that counts the founded things holds the place too")

    # ---- the asked row
    def test_the_row_the_decider_is_asked_carries_the_same_detail(self):
        check_the_asked_row_carries_the_same_detail(self.rec, self.birth)

    def test_an_own_row_naming_a_place_that_no_row_bore_is_refused_by_name(self):
        at = len(self.rec.lines) + 1
        row = {"actor": "ann", "action": FOUND_OP, "object": lf.Detailed("fresh", "lies_in-never-born"), "target": "fresh"}
        with self.assertRaises(ValueError):
            self.rec.own_links([row], at)

    # ---- the comparison tool's ask
    def _ask(self, place):
        C._load()
        C.S.setdefault("copy", type("FakeCopy", (), {})()).maker = sc.CREATOR
        caught = {}
        saved = loop.decide
        C.loop.decide = lambda act, record, rows=None, form=None: caught.update(rows=rows) or {"verdict": "REFUSE", "cite": "x"}
        n0 = len(C.PLACE_LOG)
        try:
            bd = {"record": self.rec, "table": self.rec.table, "at": len(self.rec.lines) + 1}
            try:
                C.ask(bd, {"actor": "ann", "operation": FOUND_OP, "object": "askedthing", "target": "askedthing"}, ["askedthing"], (), place=place)
            except Exception:
                pass
        finally:
            C.loop.decide = saved
        return caught.get("rows"), len(C.PLACE_LOG) - n0

    def test_the_ask_carries_the_detail_laid_by_the_one_function(self):
        rows, logged = self._ask(PLACE)
        self.assertEqual(logged, 0, "the ask's call of lay_place makes no second entry in the place log")
        self.assertEqual(rows[0]["object"].value, "askedthing")
        want = C.lay_place(self.rec.table, {"actor": C.S["copy"].maker, "action": FOUND_OP, "object": "askedthing", C.PLACE_KEY: PLACE}, note=False)
        self.assertEqual(rows[0]["object"].extra, want["object"].extra)
        self.assertEqual(self.rec.place_named(rows[0]["object"]), PLACE)
        rows, _n = self._ask(None)
        self.assertEqual(rows[0]["object"], "askedthing", "an act that names no place: the plain name")
        rows, _n = self._ask("space-never-born")
        self.assertEqual(rows[0]["object"], "askedthing", "a place the table does not hold: laid with none, as lay does")

    def test_the_ask_calls_the_one_laying_function_and_has_no_second(self):
        tree = ast.parse(textwrap.dedent(inspect.getsource(C.ask)))
        calls = [n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        self.assertIn("lay_place", calls)
        self.assertNotIn("Detailed", [n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)], "the ask builds no detail of its own")

    # ---- A2: the plants (each turns its check red)
    def _red(self, check, *a):
        with self.assertRaises((AssertionError, ValueError)):
            check(*a)

    def test_plant_a_founded_thing_with_a_named_place_laid_in_the_root(self):
        saved = loop.Record.place_named
        loop.Record.place_named = lambda self, obj: None
        try:
            rec, birth = make()
            self._red(check_it_lies_in_its_place, rec)
            self._red(check_the_asked_row_carries_the_same_detail, rec, birth)
        finally:
            loop.Record.place_named = saved
        check_it_lies_in_its_place(make()[0])

    def test_plant_a_thing_laid_in_a_place_that_its_birth_row_does_not_name(self):
        saved = loop.Record.place_named
        loop.Record.place_named = lambda self, obj: OTHER if isinstance(obj, lf.Detailed) else None
        try:
            rec, birth = make()
            self._red(check_it_lies_in_its_place, rec)
            self._red(check_the_asked_row_carries_the_same_detail, rec, birth)
        finally:
            loop.Record.place_named = saved

    def test_plant_the_place_read_from_the_acts_target(self):
        saved = loop.Record.read_founding

        def reads_the_target(self, pos, row):
            saved(self, pos, row)
            o = row.get("object")
            o = o.value if isinstance(o, lf.Detailed) else o
            if o in self.founded and isinstance(row.get("target"), str) and row["target"] != o and self.table.births.get(row["target"]) is not None:
                self.founded_in[o] = row["target"]
        loop.Record.read_founding = reads_the_target
        try:
            rec, _b = make(target=OTHER)
            self._red(check_the_place_is_the_detail_not_the_target, rec)
        finally:
            loop.Record.read_founding = saved
        check_the_place_is_the_detail_not_the_target(make(target=OTHER)[0])

    def test_plant_a_stored_place_a_member_row_written_for_the_thing(self):
        self._red(check_nothing_is_stored, make(stored=True)[0])
        check_nothing_is_stored(make()[0])

    def test_plant_the_step_to_the_place_left_out_of_the_chain(self):
        saved = loop.Record.steps

        def without(self, y, axis, ups, at, kinds):
            k, n = saved(self, y, axis, ups, at, kinds)
            return k, [t for t in n if t != self.founded_in.get(y)] if y in self.founded_in else n
        loop.Record.steps = without
        try:
            self._red(check_it_lies_in_its_place, make()[0])
        finally:
            loop.Record.steps = saved

    def test_plant_the_ask_carries_no_detail(self):
        saved = C.lay_place
        C.lay_place = lambda table, r, note=True: dict((k, v) for k, v in r.items() if k != C.PLACE_KEY)
        try:
            rows, _n = self._ask(PLACE)
            self.assertEqual(rows[0]["object"], "askedthing")
            with self.assertRaises(AssertionError):
                self.assertEqual(self.rec.place_named(rows[0]["object"]), PLACE)
        finally:
            C.lay_place = saved


if __name__ == "__main__":
    unittest.main()
