# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-test · OS-architecture vocabulary (the tests of BUILD 5A: a check keyed on an input other than the object is read over the value that the act carries for that input; each plant is a reader made wrong and read red).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E BUILD 5A - THE ACT's OWN INPUTS REACH THE READING (tools/constitution/old_prior_act_readings.py, moved out of prior_act_reader.py by PART 6 sitting 1: _reading's key, read_axes' value; tools/constitution/scenarios.py: read_prior_axes, situation_axes; tools/constitution/write_acts.py: ask).
(plan: planning/exec/AWIG-SW6E-BUILD-5A-THE-ACTS-OWN-INPUTS-REACH-THE-READING.md, sha256 1adc2a8a.)

  TestListed    over the kept copy of PART I: no axis is LISTED 'the key is the input X, not the operation's object input' (the 9 axes of the plan's section 2 stand READ)
  TestReading   SOCKET-OPEN keyed on its input `entity` (the prior operation CREATE-ACCOUNT, its field account_id): the value the act carries PASSES where a CREATE-ACCOUNT row of that name stands below the line, FAILS where none does,
                FAILS where the act carries no details, FAILS where its details name another input; the value comes from the act's own detail, never from its object; an input with the role target is read from the act's target
  TestRandom    the reading equals the check's own rows' meaning over random records (an input's value placed at random among names, the prior rows at random)
  TestAsk       write_acts.ask hands the readers the details of the act's rows (a row that restates the act holds one input): the axis is carried, not unread, and the act carries no `details` key into the decider
  TestPlants    a reader handed the object alone reads the axes unread again; a key read from the object where the rows name another input; an act with no details read as anything but FAILS: each red
The binding read for tests/suite_classes.py is the reader's path: tools/constitution/old_prior_act_readings.py."""
import os
import random
import re
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import old_prior_act_readings as par  # noqa: E402          # PART 6 sitting 1: the two older readings' own module
from tools.constitution import scenarios as sc  # noqa: E402
from tools.constitution import write_acts as wa  # noqa: E402

lf = sc.line_form
COPY = os.path.join(REPO, "planning", "evidence", "AWIG-SW6E-PART-I-THE-BODYS-OWN-OPERATIONS-DECLARED-2026-11-26", "after-copy")
OP = "SOCKET-OPEN"
AXIS = "sit.SOCKET-OPEN.1-require-prior"
ACCTS = tuple("b5a-acct%d" % i for i in range(10))
SOCK = "b5a-sock"
OTHER_INPUT = "family"          # another input of SOCKET-OPEN (it lands in the content/payload too)


def source(name):
    with open(os.path.join(REPO, "tools", "constitution", name), encoding="utf-8") as fh:
        return fh.read()


def world(copy, accounts, extra=()):
    """-> (record, {name: id text}, {'input': id of the input name}): the record over the copy and, after its last row, one CREATE-INFO birth for each name the table lacks, then a CREATE-ACCOUNT row for each of `accounts` (in the order given), then `extra` ({'actor','action','object','target'} dicts of names)"""
    names = list(dict.fromkeys(list(ACCTS) + [SOCK] + [r[k] if isinstance(r[k], str) else r[k].value for r in extra for k in ("object", "target") if r.get(k)]))
    names = [n for n in names if n not in copy.table.births]
    first = len(copy.lines) + 1
    table = copy.table.supplemented(dict((n, first + k) for k, n in enumerate(names)))
    times = [sc.TIME] * 3
    out = list(copy.lines) + [lf.encode_row({"actor": copy.maker, "action": "CREATE-INFO", "object": n}, table, times) for n in names]
    out += [lf.encode_row({"actor": copy.maker, "action": "CREATE-ACCOUNT", "object": a, "target": a}, table, times) for a in accounts]
    out += [lf.encode_row(r, table, times) for r in extra]
    return sc.loop.Record(out, table, axis_ids=True), table


def input_id(rec, table, op, axis_index, kind="param"):
    """the id text of the input that check number axis_index of op names as its key (read from the definition rows, never typed)"""
    c = [c for c in par.definitions(rec)[op]["checks"] if c["index"] == axis_index][0]
    return table.id_of(c["rows"][kind])


def detail(rec, table, op, axis_index, value_name):
    return [("payload", "%s-%s" % (input_id(rec, table, op, axis_index), table.id_of(value_name)))]


class Frame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copy = sc.Copy(COPY)


class TestListed(Frame):
    def test_no_axis_is_listed_as_keyed_on_an_input_other_than_the_object(self):
        rec, _t = world(self.copy, ())
        why = {}
        for op in par.definitions(rec):
            if isinstance(op, str):
                why.update(par.listed_axes(rec, op))
        self.assertEqual([a for a, w in why.items() if "the key is the input" in w], [])
        for ax in (AXIS, "sit.BIND-DEVICE.1-require-prior", "sit.FILE-CUSTODY-TRANSFER.1-require-prior", "sit.FILTER-DECISION.3-require-prior"):
            self.assertNotIn(ax, why, ax)
            self.assertIn(ax, par.read_axes(rec, ax.split(".")[1], "x", rec.next_position(), "y", None), ax)

    def test_the_key_input_and_the_prior_field_are_what_the_rows_name(self):
        rec, _t = world(self.copy, ())
        rd = par.readings(rec)[OP][AXIS]
        self.assertEqual((rd["key_input"], rd["prior"], rd["field"], rd["why"]), ("entity", "CREATE-ACCOUNT", "account_id", ""))


class TestReading(Frame):
    def test_the_value_the_act_carries_is_read_against_the_prior_rows(self):
        rec, t = world(self.copy, (ACCTS[0], ACCTS[1]))
        at = rec.next_position()
        d = lambda name: detail(rec, t, OP, 0, name)
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, d(ACCTS[0]))[AXIS], par.PASSES)
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, d(ACCTS[1]))[AXIS], par.PASSES)
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, d(ACCTS[2]))[AXIS], par.FAILS)          # born, no CREATE-ACCOUNT row

    def test_an_act_that_carries_no_value_for_the_input_fails(self):
        rec, t = world(self.copy, (ACCTS[0],))
        at = rec.next_position()
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, None)[AXIS], par.FAILS)          # no details at all
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, [])[AXIS], par.FAILS)
        other = "%s-%s" % (t.id_of(OTHER_INPUT), t.id_of(ACCTS[0]))
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, [("payload", other)])[AXIS], par.FAILS)          # a detail of another input
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, [("payload", "not a detail")])[AXIS], par.FAILS)

    def test_the_value_is_not_the_object(self):
        rec, t = world(self.copy, (ACCTS[0],))
        at = rec.next_position()
        self.assertEqual(par.read_axes(rec, OP, ACCTS[0], at, SOCK, None)[AXIS], par.FAILS)          # the object names an account; the input `entity` is not carried
        self.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, detail(rec, t, OP, 0, ACCTS[0]))[AXIS], par.PASSES)

    def test_the_reading_is_made_at_the_acts_line(self):
        rec, t = world(self.copy, (ACCTS[0],))
        row = [p for p in par.rows_of(rec, "CREATE-ACCOUNT")[0] if par.rows_of(rec, "CREATE-ACCOUNT")[1][p] == ACCTS[0]][0]
        d = detail(rec, t, OP, 0, ACCTS[0])
        self.assertEqual(par.read_axes(rec, OP, SOCK, row, SOCK, d)[AXIS], par.FAILS)          # the row AT the line is not below it
        self.assertEqual(par.read_axes(rec, OP, SOCK, row + 1, SOCK, d)[AXIS], par.PASSES)

    def test_a_prior_field_that_is_no_object_is_read_from_the_details_of_the_prior_rows(self):
        copy = self.copy
        probe, t = world(copy, ())
        cls_id = t.id_of("actor_class")
        rows = [{"actor": copy.maker, "action": "CREATE-ACCOUNT", "object": lf.Detailed(ACCTS[1], "%s-%s" % (cls_id, t.id_of(SOCK))), "target": ACCTS[1]}]
        rec, t = world(copy, (ACCTS[0],), extra=rows)
        got = par.field_values(rec, "CREATE-ACCOUNT", "actor_class")          # actor_class is no object or target input of CREATE-ACCOUNT: its rows hold it as a detail
        self.assertEqual(got, {SOCK: rec.next_position() - 1})
        self.assertEqual(par.field_values(rec, "CREATE-ACCOUNT", "account_id"), {ACCTS[0]: rec.next_position() - 2, ACCTS[1]: rec.next_position() - 1})          # the object input: the rows' objects

    def test_a_key_with_no_field_that_the_rows_name_stays_listed_with_its_own_reason(self):
        rec, _t = world(self.copy, ())
        rd = par.readings(rec)["DEVICE-INTAKE-COVER"]["sit.DEVICE-INTAKE-COVER.3-require-prior"]          # in this copy the prior operation DECLARE-INTAKE holds no object input and the check's rows state no field
        self.assertIn("name no key field of the prior operation DECLARE-INTAKE", rd["why"])


class TestRandom(Frame):
    def test_the_reading_equals_the_rows_own_meaning_over_random_records(self):
        rnd = random.Random(5150)
        for _ in range(5):
            standing = rnd.sample(ACCTS, rnd.randint(0, len(ACCTS)))
            rec, t = world(self.copy, standing)
            at = rec.next_position()
            for name in ACCTS:
                got = par.read_axes(rec, OP, SOCK, at, SOCK, detail(rec, t, OP, 0, name))[AXIS]
                self.assertEqual(got, par.PASSES if name in standing else par.FAILS, (name, standing))
                self.assertEqual(par.read_axes(rec, OP, name, at, SOCK, None)[AXIS], par.FAILS, name)          # the object is never the key


class TestAsk(Frame):
    def test_ask_hands_the_details_of_the_acts_rows_to_the_readers(self):
        copy = self.copy
        probe, t = world(copy, (ACCTS[0],))
        eid = input_id(probe, t, OP, 0)
        act = lambda obj, tgt=SOCK: {"actor": copy.maker, "action": OP, "object": obj, "target": tgt}
        d0, d1 = "%s-%s" % (eid, t.id_of(ACCTS[0])), "%s-%s" % (eid, t.id_of(ACCTS[1]))
        rows = [act(lf.Detailed(SOCK, d0)), act(SOCK), act(lf.Detailed(SOCK, d1)), act(ACCTS[3])]          # three rows of one act (one restates it with no detail, one holds another value), a fourth row of another object
        rec, t = world(copy, (ACCTS[0],), extra=rows)
        first = rec.next_position() - len(rows)
        told = lambda n: rec.act_of_write(n, *wa.words())
        seen = {}
        real_decide = wa.loop.decide

        def spy(act, record, rows=None, form=None, details=None):          # BUILD 5C: the ask hands the details to the decider, which reads the operation's own checks at its form
            seen[act["at"]] = details
            return real_decide(act, record, rows, form, details=details)
        with mock.patch.object(wa.loop, "decide", spy):
            for n in range(first, first + len(rows)):
                tl = told(n)
                self.assertEqual((tl["operation"], tl["form"]), (OP, wa.loop.FORM_ACT), n)
                got = wa.ask(rec, tl, n)
                self.assertNotIn(AXIS, got["unread"], n)          # the axis is read, not unread
        self.assertEqual(seen[first], [("object", d0), ("object", d1)])          # the rows of the same actor, action, object and target, next to the line
        self.assertEqual(seen[first + 1], seen[first])
        self.assertIsNone(seen[first + 3])          # an act that carries no detail is handed none
        real = sc.read_prior_axes          # BUILD 5C: it routes no check by itself; the axis is named, the readers' value for it is asked as before
        self.assertEqual(real(rec, OP, SOCK, first + 3, named={AXIS: par.PASSES}, tgt=SOCK, details=seen[first])[AXIS], par.PASSES)
        self.assertEqual(real(rec, OP, SOCK, first + 3, named={AXIS: par.PASSES}, tgt=SOCK, details=seen[first + 3])[AXIS], par.FAILS)

    def test_the_decider_is_handed_no_details_key(self):
        src = source("write_acts.py")
        ask = src[src.index("def ask("):src.index("def plain(")]
        self.assertNotIn('act["details"]', ask)
        self.assertNotIn("act.update(details", ask)
        self.assertIn("details=details)", ask)          # BUILD 5C: handed to the decider as its own keyword


class TestStatic(unittest.TestCase):
    def test_no_word_planning_slash_in_the_tool_sources(self):
        for name in ("old_prior_act_readings.py", "key_state_reader.py", "scenarios.py", "write_acts.py"):
            self.assertNotIn("planning/", source(name), name)

    def test_the_reader_splits_a_detail_by_the_deciders_own_pattern(self):
        src = source("old_prior_act_readings.py")
        self.assertIn("loop.DETAIL_RE.fullmatch", src)
        self.assertIn("record.id_name(", src)


def reads_unread_again(rec, name):
    """a reader that is handed the object alone: the axes keyed on an input are given no value (they are unread again)"""
    return mock.patch.object(par, "input_value", side_effect=AssertionError("unread"))


def check_the_key_input_is_read(test, copy):
    rec, t = world(copy, (ACCTS[0],))
    at = rec.next_position()
    got = par.read_axes(rec, OP, SOCK, at, SOCK, detail(rec, t, OP, 0, ACCTS[0]))
    test.assertEqual(got.get(AXIS), par.PASSES)
    test.assertEqual(par.read_axes(rec, OP, SOCK, at, SOCK, None).get(AXIS), par.FAILS)
    test.assertEqual(par.read_axes(rec, OP, ACCTS[0], at, SOCK, None).get(AXIS), par.FAILS)


class TestPlants(Frame):
    def test_the_true_reader_meets_the_check(self):
        check_the_key_input_is_read(self, self.copy)

    def test_plant_a_reader_handed_the_object_alone_reads_the_axes_unread_again_is_red(self):
        real = par.read_axes

        def object_alone(record, op, obj, at, tgt=None, details=None):          # the old reader: the axes of another key's input are listed, no value
            return dict((a, v) for a, v in real(record, op, obj, at, tgt, details).items() if not par.readings(record).get(op, {}).get(a, {}).get("key_input"))
        with mock.patch.object(par, "read_axes", object_alone):
            with self.assertRaises(AssertionError):
                check_the_key_input_is_read(self, self.copy)

    def test_plant_a_key_read_from_the_object_where_the_rows_name_another_input_is_red(self):
        with mock.patch.object(par, "input_value", lambda record, op, name, obj, tgt, details: obj):
            with self.assertRaises(AssertionError):
                check_the_key_input_is_read(self, self.copy)

    def test_plant_an_act_with_no_details_that_reads_anything_but_fails_is_red(self):
        real = par.input_value

        def lenient(record, op, name, obj, tgt, details):          # an act that carries nothing is read as carrying the first account
            return real(record, op, name, obj, tgt, details) or ACCTS[0]
        with mock.patch.object(par, "input_value", lenient):
            with self.assertRaises(AssertionError):
                check_the_key_input_is_read(self, self.copy)


if __name__ == "__main__":
    unittest.main()
