# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop refuses, by form, an act whose own birth row names a thing that the record already holds: a thing is born once). HOST ONLY: crafted scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PBN-1 - AN ACT THAT BIRTHS A NAME THAT ALREADY STANDS IS REFUSED BY FORM: tools/constitution/loop.py (NAME_STANDS, Record.own_births, own_born, own_stands, name_stands, and the arm in decide).
(plan sha256 53e38aac7e5cfedd4e76658dba3746a729c2d954f3c4b1e2da5aee5c003dd898; archi :12341 [A1] (i) to (iii), :12361 way (A): the arm reads own_born's reading, at the act's line, and an act asked at a line INSIDE the record is the record's own write read again, never a second birth.)
A thing is born once (word 24; the old gate's ROOT-NEG-6). A birth row of the act's OWN rows (a CREATE- row, a rule's draft row, a founding operation's row) that bears a name that EXISTS at the act's line (born below it and not ended below it) is refused by form,
cite form:name-stands, before any rule. A name that ENDED below the line is a re-creation (words 15 and 24): not refused here. The arm reads the births through the ONE reading own_births (own_born is its complement), and it asks only an act asked past the record's last line:
the rows that the row checker and the write-acts tool give for a row INSIDE the record (a repeat row of one write, a link row of a birth write, the write read again at the last line) are the record's own write and bring no second birth.
Each check is a function that asserts; each plant is a change that the same check must refuse.
The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py.
"""
import inspect
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc

lf = loop.line_form
rs = loop.rs
STANDING, ENDED, FRESH = "standing-op", "ended-op", "fresh-op"
ACT = {"actor": "ann", "operation": "read", "object": "policy-document", "target": "policy-document"}          # R1 allows it


def birth(name, act="CREATE-OP"):
    return {"action": act, "object": name}


def world():
    """-> Record: the scratch rows, then the births of STANDING (never ended) and ENDED (ended by a decision row with the existence detail 0, the one form of an end), and one CREATE-INFO birth."""
    rows = sc.scratch_rows()
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in ("CREATE-OP", "CREATE-INFO")]
    rows += [{"actor": sc.CREATOR, "action": "CREATE-OP", "object": STANDING}, {"actor": sc.CREATOR, "action": "CREATE-OP", "object": ENDED}, {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "blob-s"}]
    rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": lf.Detailed(ENDED, loop.end_detail(rows)), "target": ENDED})
    table, lines = rs.encode(rows)
    return loop.Record(lines, table)


def ask(rec, rows, at=None, act=ACT):
    a = dict(act)
    if at is not None:
        a["at"] = at
    return loop.decide(a, rec, rows=rows)


def answer(v):
    return v["verdict"], v["cite"], v["by"]


# ---------------------------------------------------------------- the checks
def check_a_standing_name_is_refused_by_form(rec):
    base = answer(ask(rec, None))
    assert base == ("ALLOW", "R1", "membership"), "the control: the act with no own rows is decided by the rules: %s" % (base,)
    for rows in ([birth(STANDING)], [birth("blob-s", "CREATE-INFO")], [birth(FRESH), birth(STANDING)], [birth(STANDING), birth(STANDING)]):
        v = ask(rec, rows)
        assert answer(v) == ("REFUSE", "form:" + loop.NAME_STANDS, "form"), "a birth row of a standing name is refused by form (rows %r): %s" % (rows, answer(v))
        assert v["read"] == [], "refused before any rule: no region read"
    v = ask(rec, [{"action": loop.DRAFT, "object": "R1"}])
    assert answer(v) == ("REFUSE", "form:" + loop.NAME_STANDS, "form"), "a rule's draft row on a rule that stands is a birth row of a standing name: %s" % (answer(v),)
    assert loop.NAME_STANDS in v["detail"] or "R1" in v["detail"], "the refusal names what stands"
    assert answer(ask(rec, [birth(STANDING)], act=dict(ACT, actor="dan"))) == ("REFUSE", "form:" + loop.NAME_STANDS, "form"), "before the rules: for any actor"


def check_a_new_name_and_no_rows_are_as_before(rec):
    base = answer(ask(rec, None))
    for rows in ([birth(FRESH)], [birth(FRESH), birth("fresh-info", "CREATE-INFO")], [], None):
        assert answer(ask(rec, rows)) == base, "a name that stands nowhere is no refusal (rows %r)" % (rows,)
    lines = list(rec.lines)
    ask(rec, [birth(STANDING)])
    ask(rec, [birth(FRESH)])
    assert list(rec.lines) == lines and answer(ask(rec, None)) == base, "the arm reads and writes nothing: the record and the next act are as they were"
    assert FRESH not in rec.table.births, "no birth is kept"


def check_an_ended_name_is_a_recreation_and_not_refused(rec):
    base = answer(ask(rec, None))
    assert answer(ask(rec, [birth(ENDED)])) == base, "a name that ended below the line is a re-creation (words 15 and 24): this arm does not refuse it"
    assert answer(ask(rec, [{"action": loop.DRAFT, "object": "R3"}])) == base, "a rule that ended is a re-creation as well"


def check_the_name_stands_at_the_acts_line(rec):
    b, e = rec.table.births[STANDING], rec.life[ENDED][0][0]
    eb = rec.table.births[ENDED]
    r1, r2 = [birth(STANDING)], [birth(ENDED)]
    assert rec.own_stands(r1, b) == () and rec.own_stands(r1, b + 1) == (STANDING,), "born AT the line: not yet; born BELOW it: stands"
    assert rec.own_stands(r1, 1) == (), "the line before the birth: the name does not stand"
    assert rec.own_stands(r2, eb + 1) == (ENDED,) and rec.own_stands(r2, e) == (ENDED,), "born below the line and not ended below it: stands (the ending row AT the line is not below it)"
    assert rec.own_stands(r2, e + 1) == (), "ended below the line: no longer stands"
    assert rec.own_stands(r2, eb) == (), "not born below"
    for at in (1, b, b + 1, eb + 1, e, e + 1, len(rec.lines) + 1):          # ONE reading: own_born is the complement of the names that stand, in the rows' order
        rows = [birth(FRESH), birth(STANDING), birth(ENDED)]
        stands = set(n for n in (STANDING, ENDED) if rec.table.births[n] < at)
        assert set(rec.own_born(rows, at)) == set(n for n in (FRESH, STANDING, ENDED) if n not in stands), "own_born is the complement of the names that stand at the line %d" % at


def check_an_act_inside_the_record_is_the_records_own_write_read_again(rec):
    last = len(rec.lines)
    base = answer(ask(rec, None, at=last))
    for at in (last, last - 1, rec.table.births[STANDING] + 1):
        assert answer(ask(rec, [birth(STANDING)], at=at)) == answer(ask(rec, None, at=at)), "an act asked at the line %d INSIDE the record, with the rows of a write the record holds, brings no second birth" % at
    assert rec.name_stands([birth(STANDING)], last) == (), "inside the record: nothing"
    assert rec.name_stands([birth(STANDING)], last + 1) == (STANDING,), "past the last line: the name stands"
    assert answer(ask(rec, [birth(STANDING)], at=last + 1)) == ("REFUSE", "form:" + loop.NAME_STANDS, "form"), "asked past the last line it is refused"
    assert base[0] == "ALLOW"


def check_a_repeat_row_of_one_write_is_not_refused(t):
    """t = the repeat-rows fixture of the gate loop's own tests (b8 born at 130, its repeat creating row at 131, its kind link at 132, 160 lines): the repeat row's decision with the write's rows."""
    rec = t.fixture()
    w = t.told(rec, 131)
    got = t.c.b.answer(rec, "b8", 131, rows=w["rows"])
    assert got == ("ALLOW", "RM", "membership"), "the repeat row of one write, decided with the write's rows at its line, stays as the base told it: %s" % (got,)
    got = t.c.b.answer(rec, "b8", 160, rows=w["rows"])
    assert got[0] == "ALLOW", "the write read again at the last line stays as it was: %s" % (got,)
    got = t.c.b.answer(rec, "b8", len(rec.lines) + 1, rows=w["rows"])
    assert got[:2] == ("REFUSE", "form:" + loop.NAME_STANDS), "the same rows asked as a NEW act past the last line are a second birth: %s" % (got,)


class TestPBN1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tests.test_awigos_gl1_gate_loop as g1
        cls.g1 = g1
        g1.TestWD2TheRepeatRowsOfOneBirthWrite.setUpClass()
        cls.t = g1.TestWD2TheRepeatRowsOfOneBirthWrite("fixture")
        cls.rec = world()

    def test_the_form_name_is_one_of_the_forms_and_the_arm_reads_the_one_birth_reading(self):
        self.assertEqual(loop.FORM_NAMES.count(loop.NAME_STANDS), 1)
        self.assertEqual(loop.NAME_STANDS, "name-stands")
        for fn in (loop.Record.own_born, loop.Record.own_stands):
            self.assertIn("self.own_births(", inspect.getsource(fn), fn.__name__)
        for fn in (loop.Record.own_stands, loop.Record.name_stands):
            src = inspect.getsource(fn)
            self.assertNotIn("BIRTH_PREFIX", src, fn.__name__)          # no second map of what a birth row is
            self.assertNotIn("is_founding_word", src, fn.__name__)
        self.assertIn("name_stands(", inspect.getsource(loop.decide))

    def test_a_standing_name_is_refused_by_form(self):
        check_a_standing_name_is_refused_by_form(self.rec)

    def test_a_new_name_and_no_rows_are_as_before_and_nothing_is_kept(self):
        check_a_new_name_and_no_rows_are_as_before(self.rec)

    def test_an_ended_name_is_a_recreation_and_not_refused(self):
        check_an_ended_name_is_a_recreation_and_not_refused(self.rec)

    def test_the_name_stands_at_the_acts_line_and_own_born_is_its_complement(self):
        check_the_name_stands_at_the_acts_line(self.rec)

    def test_an_act_inside_the_record_is_the_records_own_write_read_again(self):
        check_an_act_inside_the_record_is_the_records_own_write_read_again(self.rec)

    def test_a_repeat_row_of_one_write_is_not_refused(self):
        check_a_repeat_row_of_one_write_is_not_refused(self.t)

    # ------------------------------------------------------------------------------------------ the plants: each change must turn a check red
    def red(self, check, arg, **patches):
        with mock.patch.multiple(loop.Record, **patches):
            with self.assertRaises(AssertionError):
                check(arg)
        check(arg)          # the control: the check is green again once the change is taken back

    def test_plant_1_a_birth_row_of_a_standing_name_passed_over_in_silence_turns_red(self):
        self.red(check_a_standing_name_is_refused_by_form, self.rec, name_stands=lambda self, rows, at: ())
        self.red(check_an_act_inside_the_record_is_the_records_own_write_read_again, self.rec, name_stands=lambda self, rows, at: ())

    def test_plant_2_a_repeat_row_of_one_write_refused_turns_red(self):
        every = lambda self, rows, at: self.own_stands(rows, at)          # the arm at every line, inside the record too
        self.red(check_an_act_inside_the_record_is_the_records_own_write_read_again, self.rec, name_stands=every)
        self.red(check_a_repeat_row_of_one_write_is_not_refused, self.t, name_stands=every)

    def test_plant_3_the_name_read_as_standing_at_a_line_other_than_the_acts_turns_red(self):
        real = loop.Record.own_stands
        self.red(check_the_name_stands_at_the_acts_line, self.rec, own_stands=lambda self, rows, at=None: real(self, rows, None))          # read at no line: every birth of the record counts
        last = lambda self, rows, at=None: real(self, rows, len(self.lines) + 1)          # read at the record's end, not at the act's line
        self.red(check_the_name_stands_at_the_acts_line, self.rec, own_stands=last)

    def test_plant_4_an_ended_name_read_as_standing_turns_red(self):
        births_only = lambda self, rows, at=None: tuple(o for o in self.own_births(rows) if self.table.births.get(o) is not None and (at is None or self.table.births[o] < at))
        self.red(check_an_ended_name_is_a_recreation_and_not_refused, self.rec, own_stands=births_only)


if __name__ == "__main__":
    unittest.main()
