# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads which row of the record is the birth of its object: a row of an operation whose
# definition row carries a founding word is the birth of the thing it names, and that thing is a dot of the object line and of the target line, lying in the root). HOST ONLY: crafted scratch records, no guest, no boot. NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PIV - THE DECIDER ALSO TELLS A BIRTH BY THE LAW'S FOUNDING WORDS: tools/constitution/loop.py (Record.read_founding, things, steps, own_links, Placed), tools/constitution/scenarios.py (founded_by_row, Copy.record and Copy.lay) and
tools/constitution/sw6e_comparison.py (birth_scaffold). (plan sha256 c16e62f492a267e0cc8ccf0f315d6fa28095f1474262e631fa506f28d9d938dd, with [M1], [M2], [S0], [B1], [F4], [T1].)
The reading is ADDED: every reading of a birth that stands (the CREATE- spelling, a rule's draft row) stays. The founding operations are read from the record's own definition rows (an action CREATE-OP row whose object carries the detail
<mints or mints_from id>-<value id>), never from a list. A row of such an operation on a name that no row has born is the birth row of the thing; the thing is a dot of the object line and the target line by that row alone and lies in the root by ONE computed
nesting step ([M2]), nothing stored. A row on a name already born founds nothing. [F4] (a founded thing lies in the core of the parent its act names) is NOT built here: it is raised (the decider's act and the laid rows carry no payload, and no definition row names a place input).
Each check is a function that asserts; each plant is a change to the reading that the same check must refuse (the check is run against it and must raise).
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc

lf = loop.line_form
rs = loop.rs
NEW, FOUND_OP, FROM_OP, PLAIN_OP, OLD = "newthing", "found-it", "found-from", "plain-op", "policy-document"          # the new thing, the two founding operations (mints, mints_from), an operation with no founding word, a name the scratch record has born
ROOTCLS = "ROOTCLS"          # a class that lists the root: the form PART V gives (archi :11860 (2))


def make(act_rows=(), root=True, defs=True, class_of_root=True):
    """-> Record: the scratch record of the scenario module, then the births of the names this module needs, the definition rows of the two founding operations, a class that lists the root, then `act_rows` (name-form rows)."""
    rows = sc.scratch_rows()
    names = ["root", "mints", "mints_from", "val", "CREATE-OP", FOUND_OP, FROM_OP, PLAIN_OP, ROOTCLS]
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in names]

    def table_ids(rs_):
        return lf.names_to_ids(rs_)
    t0 = table_ids(rows)
    mark = "%s-%s"
    if defs:
        rows.append({"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(FOUND_OP, mark % (t0.id_of("mints"), t0.id_of("val")))})
        rows.append({"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(FROM_OP, mark % (t0.id_of("mints_from"), t0.id_of("val")))})
    if class_of_root:
        region = rs.region_name("object", ROOTCLS)
        rows.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.REGION, "object"), "object": region, "target": ROOTCLS})
        rows += [{"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "object"), "object": m, "target": region} for m in (ROOTCLS, "root")]
    rows += list(act_rows)
    table, lines = rs.encode(rows)
    rec = loop.Record(lines, table)
    if not root:
        rec.root = None
    return rec


def founding_row(op=FOUND_OP, obj=NEW):
    return {"actor": "ann", "action": op, "object": obj, "target": obj}


# ---------------------------------------------------------------- the checks (each asserts; the plants run the same check against a changed reading)
def check_the_founding_ops_are_read_from_the_rows(rec):
    assert rec.founding == set((FOUND_OP, FROM_OP)), rec.founding          # read again from the rows: the two operations whose definition row holds a founding word; PLAIN_OP holds none


def check_a_founding_row_is_a_birth(rec):
    b = rec.table.births[NEW]
    assert rec.founded == {NEW: b}, rec.founded
    assert rec.is_placed("object", NEW, at=b + 1) and rec.is_placed("target", NEW, at=b + 1), "the founded thing is a dot of the object line and of the target line below the row"
    assert not rec.is_placed("object", NEW, at=b), "the birth row's own line is not below the row"
    assert not rec.is_placed("actor", NEW, at=b + 1), "the actor line is not changed"
    assert not rec.is_placed("operation", NEW, at=b + 1), "the operation line is not changed"


def check_it_lies_in_the_root(rec):
    b = rec.table.births[NEW]
    assert rec.member(ROOTCLS, NEW, "object", at=b + 1), "a class that lists the root reaches the founded thing by the ONE step to the root"
    assert rec.member(ROOTCLS, "root", "object", at=b + 1)


def check_a_row_on_a_born_name_founds_nothing(rec):
    assert OLD not in rec.founded and not rec.founded, rec.founded


def check_the_reading_of_today_stays(rec):
    assert rec.own_links([{"action": "CREATE-X", "object": "fresh"}], None) == [("fresh", "root")], "a CREATE- row is a birth row still; after PART V-G a thing that the act's rows birth and no row places lies in the root"
    assert rec.own_links([{"action": loop.DRAFT, "object": "fresh"}], None) == [("fresh", "root")], "a rule's draft row is a birth row still; after PART V-G a thing that the act's rows birth and no row places lies in the root"


def check_the_act_row_of_the_old_gate_is_the_birth(rec):
    """the world O of the pre-flight: ONE row, then an act of an operation with no founding word and no CREATE- spelling on the thing"""
    b = rec.table.births[NEW]
    act = {"actor": "ann", "operation": "read", "object": NEW, "target": NEW, "at": b + 1}
    assert loop.read_form(act, rec, b + 1) is None, "the later act passes the form"
    nobody = dict(act, object="no-row-bore-this", target="no-row-bore-this")
    f = loop.read_form(nobody, rec, b + 1)
    assert f is not None and f["cite"] == "form:" + loop.NOT_A_THING, f          # the plant of A1 (iii): a name that no row bore is refused by form


def check_the_acts_own_row_is_the_birth_of_its_own_decision(rec):
    at = len(rec.lines) + 1
    act = {"actor": "ann", "operation": "read", "object": "brandnew", "target": "brandnew", "at": at}
    assert loop.decide(dict(act), rec)["by"] == "form", "no row bears the thing: refused by form"
    own = [{"action": FOUND_OP, "object": "brandnew"}]
    v = loop.decide(dict(act), rec, rows=own)
    assert v["by"] == "membership", v          # the act's own founding row bears the thing: the form passes and the rules decide


class TestTheFoundingWordsTellABirth(unittest.TestCase):
    def setUp(self):
        self.rec = make([founding_row()])

    def test_the_founding_operations_are_read_from_the_rows(self):
        check_the_founding_ops_are_read_from_the_rows(self.rec)
        self.assertFalse(make([founding_row()], defs=False).founding)          # no definition row, no founding operation
        self.assertFalse(make([founding_row()], defs=False).founded)

    def test_a_founding_row_is_a_birth_and_a_dot_of_the_object_and_target_lines(self):
        check_a_founding_row_is_a_birth(self.rec)

    def test_the_founded_thing_lies_in_the_root(self):
        check_it_lies_in_the_root(self.rec)
        b = self.rec.table.births[NEW]
        self.assertEqual(self.rec.placed_in(NEW, at=b + 1), frozenset(["root"]))

    def test_a_row_of_a_founding_operation_on_a_born_name_founds_nothing(self):
        for op in (FOUND_OP, FROM_OP):
            check_a_row_on_a_born_name_founds_nothing(make([founding_row(op, OLD)]))

    def test_a_mints_from_row_on_a_new_name_is_a_birth_where_no_row_bore_the_name(self):
        rec = make([founding_row(FROM_OP, "path-a")])
        self.assertEqual(sorted(rec.founded), ["path-a"])
        rec2 = make([founding_row(FROM_OP, "path-a"), founding_row(FROM_OP, "path-a")])          # the second row is on a name already born: no second thing
        self.assertEqual(list(rec2.founded), ["path-a"])
        self.assertEqual(rec2.founded["path-a"], rec2.table.births["path-a"])

    def test_the_readings_of_today_stay(self):
        check_the_reading_of_today_stays(self.rec)

    def test_an_operation_with_no_founding_word_bears_no_birth(self):
        rec = make([founding_row(PLAIN_OP, "other")])
        self.assertEqual(rec.founded, {})
        self.assertIsNotNone(loop.read_form({"actor": "ann", "operation": "read", "object": "other", "target": "other", "at": len(rec.lines) + 1}, rec, len(rec.lines) + 1)["cite"])

    def test_world_o_the_one_row_then_a_later_act(self):
        check_the_act_row_of_the_old_gate_is_the_birth(self.rec)

    def test_the_acts_own_founding_row_is_the_birth_of_its_own_decision(self):
        check_the_acts_own_row_is_the_birth_of_its_own_decision(make())

    def test_founded_by_row_names_the_births_of_a_batch(self):
        rec = make()
        rows = [{"actor": "ann", "action": FOUND_OP, "object": "a"}, {"actor": "ann", "action": PLAIN_OP, "object": "b"}, {"actor": "ann", "action": FOUND_OP, "object": "a"}, {"actor": "ann", "action": FOUND_OP, "object": "c", "target": "b"}, {"actor": "ann", "action": FOUND_OP, "object": "b"}]
        self.assertEqual(sc.founded_by_row(rec, rows, ["a", "b", "c"]), {"a": 0, "c": 3})          # b is named by an earlier row of the batch: no founding birth; a's second row founds nothing

    def test_a_world_laid_forward_keeps_its_own_founded_things(self):
        rec = make()
        n = len(rec.lines)
        t2 = rec.table.supplemented({NEW: n + 1})
        laid = object.__new__(loop.Record)
        laid.__dict__.update(rec.__dict__)
        laid.lines, laid.table = rec.lines + [lf.encode_row(founding_row(), t2, [sc.TIME] * 3)], t2
        laid.found_from(n + 1)
        self.assertEqual(laid.founded, {NEW: n + 1})
        self.assertEqual(rec.founded, {}, "the record the world was laid from is not changed")
        self.assertTrue(laid.is_placed("object", NEW, at=n + 2))
        self.assertFalse(rec.is_placed("object", NEW, at=n + 2))

    # ---- the plants: each turns its check red
    def _red(self, check, rec):
        with self.assertRaises((AssertionError, ValueError)):          # a plant is refused either by the check's own assertion or by the decider's loud refusal of a row it does not read
            check(rec)

    def test_plant_a_list_in_code_of_founding_operations(self):
        saved = loop.MINT_WORDS
        try:
            loop.MINT_WORDS = ("no-such-word",)          # the reading no longer finds the definition rows: a list typed in code would have to stand in
            self._red(check_the_founding_ops_are_read_from_the_rows, make([founding_row()]))
        finally:
            loop.MINT_WORDS = saved

    def test_plant_a_reading_of_today_removed(self):
        saved = loop.BIRTH_PREFIX
        try:
            loop.BIRTH_PREFIX = "ZZ-"          # a creating row of the frame (CREATE-) is no birth
            with self.assertRaises(ValueError):
                check_the_reading_of_today_stays(self.rec)
        finally:
            loop.BIRTH_PREFIX = saved
        saved = loop.DRAFT
        try:
            loop.DRAFT = "zz-draft"          # a rule's draft row is no birth
            with self.assertRaises(ValueError):
                self.rec.own_links([{"action": saved, "object": "fresh"}], None)
        finally:
            loop.DRAFT = saved

    def test_plant_a_founded_thing_read_outside_the_root(self):
        self._red(check_it_lies_in_the_root, make([founding_row()], root=False))

    def test_plant_the_step_to_the_root_left_out_of_the_chain(self):
        rec = make([founding_row()])
        saved = loop.Record.steps

        def steps_without_root(self, y, axis, ups, at, kinds):
            return saved(self, y, axis, ups, at, kinds) if y not in self.founded else ([], [])
        loop.Record.steps = steps_without_root
        try:
            self._red(check_it_lies_in_the_root, rec)
        finally:
            loop.Record.steps = saved

    def test_plant_a_mints_from_row_on_a_born_name_read_as_a_birth(self):
        saved = loop.Record.read_founding

        def reads_every_row_as_a_birth(self, pos, row):
            act, obj = row.get("action"), row.get("object")
            if isinstance(act, str) and act in self.founding and isinstance(obj, str) and obj not in self.founded:
                self.founded[obj] = pos
                self._found.append((pos, obj))
                self._found_lines.append(pos)
                self._found_sig.append(hash((self._found_sig[-1], obj, pos)))
            else:
                saved(self, pos, row)
        loop.Record.read_founding = reads_every_row_as_a_birth
        try:
            self._red(check_a_row_on_a_born_name_founds_nothing, make([founding_row(FROM_OP, OLD)]))
        finally:
            loop.Record.read_founding = saved

    def test_plant_an_act_row_of_the_old_gate_that_bears_no_birth(self):
        rec = make([founding_row()])
        saved = loop.Record.read_founding
        loop.Record.read_founding = lambda self, pos, row: None          # no founding word is read: the thing is no dot
        try:
            rec2 = make([founding_row()])
            self._red(check_a_founding_row_is_a_birth, rec2)
            self._red(check_the_act_row_of_the_old_gate_is_the_birth, rec2)
        finally:
            loop.Record.read_founding = saved
        check_a_founding_row_is_a_birth(rec)

    def test_plant_the_acts_own_row_is_no_birth(self):
        saved = loop.Record.is_founding_word
        loop.Record.is_founding_word = lambda self, word: False
        try:
            self._red(check_the_acts_own_row_is_the_birth_of_its_own_decision, make())
        finally:
            loop.Record.is_founding_word = saved


# ---------------------------------------------------------------- the remainder: the comparison tool's lay reads a founding row as the decider does (mtr :12040 (4))
def comparison_tool():
    from tools.constitution import sw6e_comparison as C
    C._load()
    return C


def lay_scratch(C, rec, rows):
    """the comparison tool's lay over a scratch record (its names are texts, so the record is laid with build=False and read again by the scratch form): -> (laid Record, lines, table, born, row_first)"""
    _r, lines, table, born, row_first, skipped, mp = C.lay(rec.lines, rec.table, sc.CREATOR, rows, record=rec, build=False)
    return loop.Record(lines, table), lines, table, born, row_first


def check_lay_bears_a_founding_row_as_a_birth(C, rec):
    """a founding row laid after the record is born by its own row: no scaffold row for the name, the name not among the names the scaffold bore, and the record laid reads the thing as founded at that row's line"""
    laid, lines, table, born, row_first = lay_scratch(C, rec, [founding_row(FOUND_OP, "lay-new")])
    assert "lay-new" not in born, born
    assert laid.founded.get("lay-new") == row_first == table.births["lay-new"], (laid.founded, row_first)
    assert len(lines) == len(rec.lines) + 1, "the founding row alone is laid, no scaffold row before it"


class TestTheComparisonLayReadsAFoundingRowAsABirth(unittest.TestCase):
    def setUp(self):
        self.C = comparison_tool()
        self.rec = make()

    def test_lay_bears_a_founding_row_as_its_own_birth(self):
        check_lay_bears_a_founding_row_as_a_birth(self.C, self.rec)

    def test_lay_for_the_mints_from_operation_too(self):
        laid, lines, table, born, row_first = lay_scratch(self.C, self.rec, [founding_row(FROM_OP, "path-lay")])
        self.assertEqual((born, sorted(laid.founded)), ([], ["path-lay"]))

    def test_is_birth_row_is_the_deciders_reading_not_a_second_one(self):
        C, rec = self.C, self.rec
        for op, expect in ((FOUND_OP, True), (FROM_OP, True), (PLAIN_OP, False), ("CREATE-INFO", True)):
            r = founding_row(op, "probe-name")
            self.assertEqual(C.is_birth_row(r, rec), expect, op)
            if op.startswith("CREATE-"):
                continue
            self.assertEqual(C.is_birth_row(r, rec), bool(rec.own_founded([r])), op)          # the very function of the decider answers
            self.assertFalse(C.is_birth_row(r), "with no record the CREATE- spelling alone is read, as before")
        self.assertFalse(C.is_birth_row(founding_row(FOUND_OP, OLD), rec), "a name already born is no birth")
        self.assertFalse(C.is_birth_row({"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": "x"}, rec))

    def test_the_reading_of_today_stays_in_lay(self):
        laid, lines, table, born, row_first = lay_scratch(self.C, self.rec, [{"actor": "ann", "action": "CREATE-OP", "object": "crt-old"}])
        self.assertEqual(born, [])
        self.assertEqual(table.births["crt-old"], row_first)

    def test_a_row_on_a_name_already_born_or_used_before_is_no_birth_in_lay(self):
        C, rec = self.C, self.rec
        _l, lines, table, born, _f = lay_scratch(C, rec, [founding_row(FOUND_OP, OLD)])
        self.assertEqual(born, [])          # already born in the record: nothing to bear
        self.assertEqual(len(lines), len(rec.lines) + 1)
        laid, lines, table, born, row_first = lay_scratch(C, rec, [{"actor": "ann", "action": PLAIN_OP, "object": "x2", "target": "used-first"}, founding_row(FOUND_OP, "used-first")])
        self.assertIn("used-first", born)          # an earlier row names it: the scaffold bears it, the founding row founds nothing
        self.assertNotIn("used-first", laid.founded)

    # ---- the plants
    def test_plant_a_lay_that_reads_create_only_turns_red(self):
        C = self.C
        saved_ibr, saved_fbr = C.is_birth_row, C.sc.founded_by_row
        C.is_birth_row = lambda r, record=None: saved_ibr(r)          # the reading of today alone: CREATE- spelling only
        C.sc.founded_by_row = lambda record, rows, new: {}
        try:
            with self.assertRaises(AssertionError):
                check_lay_bears_a_founding_row_as_a_birth(C, self.rec)
        finally:
            C.is_birth_row, C.sc.founded_by_row = saved_ibr, saved_fbr
        check_lay_bears_a_founding_row_as_a_birth(C, self.rec)

    def test_plant_a_list_in_the_tool_instead_of_the_deciders_reading_turns_red(self):
        C = self.C
        saved = loop.Record.own_founded
        loop.Record.own_founded = lambda self, rows: ()          # the decider's reading says no founding row: the tool, reading the decider's function, follows it
        saved_fbr = C.sc.founded_by_row
        C.sc.founded_by_row = lambda record, rows, new: {}
        try:
            self.assertFalse(C.is_birth_row(founding_row(FOUND_OP, "plant-x"), self.rec))
            with self.assertRaises(AssertionError):
                check_lay_bears_a_founding_row_as_a_birth(C, self.rec)
        finally:
            loop.Record.own_founded, C.sc.founded_by_row = saved, saved_fbr
        self.assertTrue(C.is_birth_row(founding_row(FOUND_OP, "plant-x"), self.rec))


if __name__ == "__main__":
    unittest.main()
