# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-test · OS-architecture vocabulary (the tests of the form existence: the value of a prior-act axis told from the act rows of a record below the act's line; each plant is a reader made wrong and read red).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART III - THE FORM EXISTENCE, READ FROM THE ACT ROWS (tools/constitution/old_prior_act_readings.py, moved out of prior_act_reader.py by PART 6 sitting 1; scenarios.read_prior_axes and situation_axes(obj=); the comparison's ask and waits_of).

  TestStatic       the header and the standard library; no path loader; the reader names no operation of the record (the terms come from the definition rows)
  TestReading      the dry run of pre-flight ADD2 as a test, on the kept copy of PART I: SHM-GRANT on a region that MEM-GRANT made PASSES; on a region that COMMS-OPEN made FAILS; granted then evicted PASSES on the require_prior axis and
                   FAILS on the live_present axis; evicted and granted again PASSES on both; a row AT the line or after it moves no verdict; the other operations of the 14 axes read (socket, device, file, account)
  TestPlants       each plant turns red: a reader that reads a row at or after the line; a reader that takes the value the act carries; a reader that reads 'living' for a require_prior
  TestCensus       the 31 checks of pre-flight ADD3 against the pack: no axis is READ whose check pins the actor, keys on another input or holds a key beyond the object; every READ axis agrees with the pack's own check; the listed axes carry their reason
  TestReplay       [M2], [M3] the scenario world lays an ALLOWED act's own row, by its own actor, in every place a world's rows are made (the copy's world, the side file's world, run_mapped); a refused act lays none; each plant turns red:
                   a replay that does not record an allowed act's own row, a replay that records a refused act's row, an act row laid as the maker's row and not as the act's own actor's
  TestCallers      scenarios.situation_axes carries the inside value without the object and the READ value with it; the comparison's waits_of counts only the axes the act did not carry
"""
import os
import re
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
import json  # noqa: E402

COPY = os.path.join(REPO, "planning", "evidence", "AWIG-SW6E-PART-I-THE-BODYS-OWN-OPERATIONS-DECLARED-2026-11-26", "after-copy")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
READER_PATH = os.path.join(REPO, "tools", "constitution", "old_prior_act_readings.py")
SHM1, SHM2 = "sit.SHM-GRANT.1-require-prior", "sit.SHM-GRANT.2-live-present"

from tools.constitution import old_prior_act_readings as par  # noqa: E402          # PART 6 sitting 1: the two older readings' own module (this module tests exactly them)
from tools.constitution import scenarios as sc  # noqa: E402
from tools.constitution import sw6e_comparison as cmpr  # noqa: E402

line_form = sc.line_form


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


STEPS = (          # (action word, object): the act rows laid after the copy, each by the copy's own maker
    ("MEM-GRANT", "p3-region-a"),          # a: granted
    ("COMMS-OPEN", "p3-region-b"),          # b: a row of ANOTHER operation on the name
    ("MEM-GRANT", "p3-region-c"), ("MEM-EVICT", "p3-region-c"),          # c: granted then evicted
    ("MEM-GRANT", "p3-region-d"), ("MEM-EVICT", "p3-region-d"), ("MEM-GRANT", "p3-region-d"),          # d: granted, evicted, granted again
    ("SOCKET-OPEN", "p3-sock"), ("BIND-DEVICE", "p3-dev"), ("FILE-OPEN", "p3-handle"), ("CREATE-ACCOUNT", "p3-acct"),
)


def world(copy):
    """-> (record, {(action, object, k): line}) the record over the copy and, after its last row, one CREATE-INFO birth row for each name the table lacks and then the act rows of STEPS; k counts the rows of one (action, object)"""
    names = list(dict.fromkeys(o for _a, o in STEPS if o not in copy.table.births))
    first = len(copy.lines) + 1
    table = copy.table.supplemented(dict((n, first + k) for k, n in enumerate(names)))
    times = [sc.TIME] * 3
    out = list(copy.lines) + [line_form.encode_row({"actor": copy.maker, "action": "CREATE-INFO", "object": n}, table, times) for n in names]
    at, seen = {}, {}
    for a, o in STEPS:
        out.append(line_form.encode_row({"actor": copy.maker, "action": a, "object": o, "target": o}, table, times))
        k = seen[(a, o)] = seen.get((a, o), 0) + 1
        at[(a, o, k)] = len(out)
    return sc.loop.Record(out, table, axis_ids=True), at


class Frame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copy = sc.Copy(COPY)
        cls.rec, cls.at = world(cls.copy)
        cls.end = cls.rec.next_position()

    def axes(self, op, obj, at=None):
        return par.read_axes(self.rec, op, obj, self.end if at is None else at)


class TestStatic(Frame):
    def test_header_and_standard_library(self):
        src = read(READER_PATH)
        self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance"))
        self.assertIn("NON-GOAL: no offensive capability.", src.split('"""')[0])
        self.assertIn("sys.dont_write_bytecode = True", src)
        self.assertIsNone(re.search(r"^\s*(import|from)\s+(numpy|requests|yaml|pandas)", src, re.M))
        for loader in ("spec_from_file_location", "SourceFileLoader", "run_path", "load_source", "subprocess", "open("):
            self.assertNotIn(loader, src)

    def test_the_reader_names_no_operation_of_the_record(self):
        src = read(READER_PATH)
        ops = [o for o in par.definitions(self.rec) if "-" in o and o.upper() == o]
        self.assertGreater(len(ops), 90)
        found = [o for o in ops if re.search(r"(?<![A-Za-z0-9-])%s(?![A-Za-z0-9-])" % re.escape(o), src)]
        self.assertEqual(found, [])
        self.assertTrue([o for o in ("SHM-GRANT", "MEM-GRANT") if o in ops])          # the check is able to fail: the names it looks for are the record's own


class TestReading(Frame):
    def test_a_region_that_mem_grant_made_passes_on_both_axes(self):
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-a"), {SHM1: "passes", SHM2: "passes"})

    def test_the_plant_a_region_that_comms_open_made_fails_on_both_axes(self):
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-b"), {SHM1: "fails", SHM2: "fails"})

    def test_a_name_no_row_holds_fails(self):
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-none"), {SHM1: "fails", SHM2: "fails"})
        self.assertEqual(self.axes("SHM-GRANT", None), {})

    def test_granted_then_evicted_passes_the_prior_act_and_fails_the_live_one(self):
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-c"), {SHM1: "passes", SHM2: "fails"})

    def test_granted_evicted_and_granted_again_passes_both(self):
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-d"), {SHM1: "passes", SHM2: "passes"})

    def test_the_reading_is_made_at_the_acts_line(self):
        g, e = self.at[("MEM-GRANT", "p3-region-c", 1)], self.at[("MEM-EVICT", "p3-region-c", 1)]
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-c", g), {SHM1: "fails", SHM2: "fails"})          # the row AT the line is not below it
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-c", g + 1), {SHM1: "passes", SHM2: "passes"})
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-c", e), {SHM1: "passes", SHM2: "passes"})          # the evict at the line moves nothing
        self.assertEqual(self.axes("SHM-GRANT", "p3-region-c", e + 1), {SHM1: "passes", SHM2: "fails"})
        d = [self.at[("MEM-GRANT", "p3-region-d", 1)], self.at[("MEM-EVICT", "p3-region-d", 1)], self.at[("MEM-GRANT", "p3-region-d", 2)]]
        self.assertEqual([self.axes("SHM-GRANT", "p3-region-d", p + 1)[SHM2] for p in d], ["passes", "fails", "passes"])          # a later row moves no earlier verdict

    def test_the_other_check_kinds_and_operations_that_the_rows_say_whole(self):
        self.assertEqual(self.axes("SOCKET-BIND", "p3-sock"), {"sit.SOCKET-BIND.1-require-prior": "passes"})
        self.assertEqual(self.axes("SOCKET-BIND", "p3-region-a"), {"sit.SOCKET-BIND.1-require-prior": "fails"})
        self.assertEqual(self.axes("UNBIND", "p3-dev"), {"sit.UNBIND.1-require-prior": "passes"})
        self.assertEqual(self.axes("VERIFY-ACCOUNT", "p3-acct"), {"sit.VERIFY-ACCOUNT.1-require-prior": "passes"})
        self.assertEqual(self.axes("VERIFY-ACCOUNT", "p3-dev"), {"sit.VERIFY-ACCOUNT.1-require-prior": "fails"})
        rds = dict((a, r) for a, r in par.readings(self.rec)["FILE-CUSTODY-TRANSFER"].items() if not r["why"])          # AWIG-SW6E BUILD 5A: a check keyed on another input is READ too: the act carries no details here, so it FAILS; the check on the object reads the rows
        want = dict((a, "fails" if r.get("key_input") else "passes") for a, r in rds.items())
        self.assertEqual(self.axes("FILE-CUSTODY-TRANSFER", "p3-handle"), want)
        self.assertEqual(sorted(a for a, r in rds.items() if not r.get("key_input")), ["sit.FILE-CUSTODY-TRANSFER.3-require-prior"])
        self.assertTrue(any(r.get("key_input") for r in rds.values()))

    def test_an_operation_with_no_definition_rows_reads_nothing(self):
        self.assertEqual(self.axes("NO-SUCH-OPERATION", "p3-region-a"), {})
        self.assertEqual(par.listed_axes(self.rec, "NO-SUCH-OPERATION"), {})


def expectations(case):
    """the readings every reader must give over the world: [] when all hold, else the list of the ones that do not (case: a function (op, obj, at) -> {axis: value})"""
    bad = []
    for label, got, want in (
            ("MEM-GRANT made it", case("SHM-GRANT", "p3-region-a", None), {SHM1: "passes", SHM2: "passes"}),
            ("COMMS-OPEN made it", case("SHM-GRANT", "p3-region-b", None), {SHM1: "fails", SHM2: "fails"}),
            ("evicted", case("SHM-GRANT", "p3-region-c", None), {SHM1: "passes", SHM2: "fails"}),
            ("no row, the act carries passes", case("SHM-GRANT", "p3-region-none", None), {SHM1: "fails", SHM2: "fails"}),
            ("row at the line", case("SHM-GRANT", "p3-region-a", "AT"), {SHM1: "fails", SHM2: "fails"}),
            ("row after the line", case("SHM-GRANT", "p3-region-a", "BEFORE"), {SHM1: "fails", SHM2: "fails"})):
        if got != want:
            bad.append((label, got, want))
    return bad


class TestPlants(Frame):
    def case_over(self):
        g = self.at[("MEM-GRANT", "p3-region-a", 1)]

        def case(op, obj, line):
            at = self.end if line is None else (g if line == "AT" else g - 1)
            return par.read_axes(self.rec, op, obj, at)
        return case

    def test_the_true_reader_meets_every_expectation(self):
        self.assertEqual(expectations(self.case_over()), [])

    def test_plant_a_reader_that_reads_a_row_at_the_line_is_red(self):
        def standing(record, name, obj, at):
            pos_, o = par.rows_of(record, name)
            return [p for p in pos_ if p <= at and o[p] == obj]
        with mock.patch.object(par, "standing", standing):
            bad = [b[0] for b in expectations(self.case_over())]
        self.assertIn("row at the line", bad)

    def test_plant_a_reader_that_reads_a_row_after_the_line_is_red(self):
        def standing(record, name, obj, at):
            pos_, o = par.rows_of(record, name)
            return [p for p in pos_ if o[p] == obj]
        with mock.patch.object(par, "standing", standing):
            bad = [b[0] for b in expectations(self.case_over())]
        self.assertIn("row after the line", bad)

    def test_plant_a_reader_that_takes_the_value_the_act_carries_is_red(self):
        def carried(record, op, obj, at):
            return dict((a, "passes") for a in par.readings(record).get(op, {}) if not par.readings(record)[op][a]["why"])
        with mock.patch.object(par, "read_axes", carried):
            bad = [b[0] for b in expectations(self.case_over())]
        self.assertIn("no row, the act carries passes", bad)
        self.assertIn("COMMS-OPEN made it", bad)

    def test_plant_a_reader_that_reads_living_for_a_require_prior_is_red(self):
        real = par.value_of

        def living(record, rd, obj, at, *more):
            return real(record, dict(rd, kind=par.LIVE, close=rd["close"] or "MEM-EVICT"), obj, at, *more) if rd["kind"] == par.REQUIRE else real(record, rd, obj, at, *more)
        with mock.patch.object(par, "value_of", living):
            bad = [b[0] for b in expectations(self.case_over())]
        self.assertIn("evicted", bad)


def pack_ops():
    out = {}

    def walk(o):
        if isinstance(o, dict):
            if o.get("action") == "CREATE-OP" and isinstance(o.get("payload"), dict):
                out[o["payload"]["name"]] = o["payload"]["definition"]
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    with open(PACK, encoding="utf-8") as fh:
        walk(json.load(fh))
    return out


def object_input(d):
    return d.get("object_param") or (re.findall(r"\{(\w+)\}", d["object_derive"]["tpl"]) or ["?"])[0] if d.get("object_param") or d.get("object_derive") else None


class TestCensus(Frame):
    @classmethod
    def setUpClass(cls):
        Frame.setUpClass()
        cls.copy = Frame.copy
        cls.rec, cls.at = Frame.rec, Frame.at
        cls.end = Frame.end
        cls.pack = pack_ops()
        cls.rd = par.readings(cls.rec)

    def check_of(self, op, axis):
        n = int(re.match(r"sit\.%s\.(\d+)-" % re.escape(op), axis).group(1))
        return self.pack[op]["checks"][n - 1]

    def test_every_axis_is_a_check_of_the_pack_of_the_kind_the_axis_names(self):
        n = 0
        for op, axes in self.rd.items():
            if op not in self.pack:
                continue
            for ax, r in axes.items():
                n += 1
                self.assertEqual(self.check_of(op, ax)["check"], r["kind"], ax)
        self.assertGreaterEqual(n, 29)

    def test_every_read_axis_agrees_with_the_packs_own_check(self):
        read, by_input = 0, 0
        for op, axes in self.rd.items():
            for ax, r in axes.items():
                if r["why"]:
                    continue
                c, d = self.check_of(op, ax), self.pack[op]
                mine = object_input(d)
                if r["kind"] == par.REQUIRE and c["param"] != mine:          # AWIG-SW6E BUILD 5A: the key is ANOTHER input than the object: read over the value the act carries for it
                    by_input += 1
                    self.assertEqual((c["action"], r["key_input"]), (r["prior"], c["param"]), ax)
                    self.assertEqual(r["field"], c.get("field") or object_input(self.pack[c["action"]]), ax)          # the field the check's rows name, else the prior operation's object input
                    continue
                read += 1
                if r["kind"] == par.REQUIRE:
                    self.assertEqual((c["action"], c["param"]), (r["prior"], mine), ax)          # the key is the operation's own object input
                    self.assertEqual(c["field"], object_input(self.pack[c["action"]]), ax)          # F is the prior operation's object input (the field row, where the copy has none, is read as that)
                else:
                    self.assertEqual((c["open_action"], c["close_action"]), (r["prior"], r["close"]), ax)
                    self.assertNotEqual(c["close_action"], op, ax)
                    self.assertEqual(set(c["present"]), set(c["key_params"]), ax)          # the check pins every key: no wildcard, no pin beyond the object
                    self.assertEqual(set(c["present"].values()), {mine}, ax)          # no $actor, no other input
                    self.assertEqual(set(c["key_params"]), {object_input(self.pack[c["open_action"]])}, ax)
        self.assertEqual(read, 14)          # the checks ON THE OBJECT, as before
        self.assertGreater(by_input, 0)          # and the checks keyed on another input that the rows say whole

    def test_no_check_that_pins_the_actor_or_keys_another_input_is_read(self):
        listed = read_by_input = 0
        for op, axes in self.rd.items():
            for ax, r in axes.items():
                c = self.check_of(op, ax)
                pins_actor = r["kind"] == par.LIVE and "$actor" in (c.get("present") or {}).values()
                other_input = r["kind"] == par.REQUIRE and c["param"] != object_input(self.pack[op])
                if pins_actor:
                    listed += 1
                    self.assertTrue(r["why"], ax)
                elif other_input:          # AWIG-SW6E BUILD 5A: a key on another input is READ over the act's own value for that input, or listed with its reason: never a reading of the object
                    if r["why"]:
                        listed += 1
                    else:
                        read_by_input += 1
                        self.assertEqual(r["key_input"], c["param"], ax)
        self.assertGreater(listed, 0)          # the checks that pin the actor, and the keys with no field of the prior operation, stay listed
        self.assertGreater(read_by_input, 0)

    def test_the_comms_axes_are_listed_each_with_the_reason_the_rows_give(self):
        got = dict((ax, r["why"]) for op in ("COMMS-SEND", "COMMS-RECV", "COMMS-CLOSE") for ax, r in self.rd[op].items())
        self.assertEqual(sorted(got), ["sit.COMMS-CLOSE.1-live-present", "sit.COMMS-RECV.1-live-present", "sit.COMMS-SEND.1-live-present", "sit.COMMS-SEND.2-live-present"])
        self.assertTrue(all(got.values()))
        self.assertIn("no close operation", got["sit.COMMS-SEND.2-live-present"])
        self.assertIn("closer's key", got["sit.COMMS-CLOSE.1-live-present"])
        self.assertEqual(par.read_axes(self.rec, "COMMS-SEND", "p3-region-b", self.end), {})          # the act keeps its present reading on them: no value is given

    def test_the_census_of_the_31_checks_is_the_one_of_the_preflight(self):
        ev = read(os.path.join(REPO, "planning", "exec", "preflight", "AWIG-CONSTITUTIONAL-CHANGE-PREFLIGHT-ADD3-THE-PRIOR-ACT-OF-EACH-CHECK.tsv")).splitlines()
        rows = [r.split("\t") for r in ev[1:]]
        self.assertEqual(len(rows), 31)
        on_object = [r for r in rows if r[6] == "YES" and r[8] == "YES"]
        self.assertEqual(len(on_object), 18)          # the 18 checks ON THE OBJECT (COMMS-SEND's liveness check twice: one row of the table is its second check's own pair)
        self.assertEqual(len(rows) - len(on_object), 13)


class TestCallers(Frame):
    def test_the_inside_value_is_carried_without_the_object_and_the_read_value_with_it(self):
        at = self.end
        carried = sc.situation_axes(self.rec, "SHM-GRANT", at)
        self.assertEqual((carried.get(SHM1), carried.get(SHM2)), (None, None))          # BUILD 5C: no check is carried by the situation, with or without the object: the decider's form reads it
        named = {SHM1: "passes", SHM2: "passes"}          # the two axes named, the readers' value for each is asked as before
        got = sc.read_prior_axes(self.rec, "SHM-GRANT", "p3-region-b", at, named=named)
        self.assertEqual((got[SHM1], got[SHM2]), ("fails", "fails"))          # the rows say 'fails' there
        got = sc.read_prior_axes(self.rec, "SHM-GRANT", "p3-region-a", at, named=named)
        self.assertEqual((got[SHM1], got[SHM2]), ("passes", "passes"))
        self.assertEqual(sorted(set(carried) - set(got)), [])          # no other axis is dropped
        self.assertEqual(sc.read_prior_axes(self.rec, "SHM-GRANT", "p3-region-c", at, named=named), {SHM1: "passes", SHM2: "fails"})

    def test_waits_counts_only_the_axes_the_act_did_not_carry(self):
        cmpr._load()          # the tool imports the decider on its first use
        four = {"actor": True, "operation": True, "object": True, "target": True}
        base = {"verdict": "REFUSE", "cite": "L4", "read": [("R", dict(four, **{"sit.X": False}))]}
        self.assertEqual(cmpr.waits_of(dict(base, axes=["actor", "operation", "object", "target"])), ["R"])          # the axis the act cannot state: waits
        self.assertEqual(cmpr.waits_of(dict(base, axes=["actor", "operation", "object", "target", "sit.X"])), [])          # an axis it carries, read 'fails': a refusal
        self.assertEqual(cmpr.waits_of(dict(base)), ["R"])


class TestReplay(Frame):
    ACTOR = "p3-actor"

    def row_of(self, record, pos):
        return line_form.decode_line(record.lines[pos - 1], record.table)[0]

    def own_actor_bad(self):
        """[] when the copy's world lays the act row by the act's own actor and not as the maker's row; else the labels that fail"""
        rec = self.copy.record([("act", self.ACTOR, "MEM-GRANT", "p3-region-z", "p3-region-z", 0)])
        row = self.row_of(rec, len(rec.lines))
        bad = []
        if (row["actor"], row["action"], row["object"], row["target"]) != (self.ACTOR, "MEM-GRANT", "p3-region-z", "p3-region-z"):
            bad.append("the act row is the act's own actor's")
        if row["actor"] == self.copy.maker:
            bad.append("the act row is not the maker's row")
        return bad

    def test_the_copys_world_lays_the_act_row_by_the_acts_own_actor(self):
        self.assertEqual(self.own_actor_bad(), [])
        rec = self.copy.record([("act", self.ACTOR, "MEM-GRANT", "p3-region-z", "p3-region-z", 0)])
        self.assertEqual(par.read_axes(rec, "SHM-GRANT", "p3-region-z", rec.next_position()), {SHM1: "passes", SHM2: "passes"})          # the reader finds the prior act the world holds
        self.assertEqual(par.read_axes(self.copy.record([]), "SHM-GRANT", "p3-region-z", rec.next_position()), {SHM1: "fails", SHM2: "fails"})          # the world with no such row: FAILS

    def test_an_act_word_the_copy_holds_twice_is_spelled_by_the_tables_own_birth(self):
        self.assertNotIn("key-bind", [n for n in self.copy.table.births if n.startswith("op:")])          # the bare word is the thing's, the operation's birth keeps its kind prefix
        rec = self.copy.record([("act", self.ACTOR, "key-bind", "p3-region-z", "-", 0)])          # no target: the act names none
        row = self.row_of(rec, len(rec.lines))
        self.assertEqual((row["actor"], row["action"], row["object"]), (self.ACTOR, "op:key-bind", "p3-region-z"))
        self.assertIsNone(row.get("target"))

    def test_the_side_files_world_lays_the_act_row_by_the_acts_own_actor(self):
        c1 = sc.c1_for_tests()
        side = c1.parse_side(read(sc.SIDE))
        base = sc.build_record(c1, side)
        rec = sc.build_record(c1, side + [("act", self.ACTOR, "MEM-GRANT", "p3-region-z", "p3-region-z", 0), ("act", self.ACTOR, "MEM-EVICT", "p3-region-z", "p3-region-z", 0)])
        row = self.row_of(rec, len(rec.lines))
        self.assertEqual((row["actor"], row["action"], row["object"]), (self.ACTOR, "MEM-EVICT", "p3-region-z"))
        self.assertEqual(self.row_of(rec, len(rec.lines) - 1)["action"], "MEM-GRANT")          # the act rows keep their order
        self.assertEqual(rec.lines[:len(base.lines)], base.lines)          # nothing before them moves

    def test_a_refused_act_lays_no_row_and_an_allowed_one_lays_one_for_each_actor_that_was_allowed(self):
        act = {"actor": "a1", "operation": "MEM-GRANT", "object": "o", "target": "t"}
        self.assertEqual(sc.own_rows("REFUSE", [("-", act)]), [])
        self.assertEqual(sc.own_rows("BY-CLASS", [("-", act)]), [])
        self.assertEqual(sc.own_rows("ALLOW", [("human", dict(act, actor="a1@human")), ("ai", dict(act, actor="a1@ai"))]),
                         [("act", "a1@human", "MEM-GRANT", "o", "t", 0), ("act", "a1@ai", "MEM-GRANT", "o", "t", 0)])

    # the replay itself, over one scenario of the copy: lifecycle 4's steps 1 (MEM-GRANT region M, allowed), 5 (FILE-WRITE, refused) and 6 (SHM-GRANT on region M: allowed by the file, and by the loop once the world holds step 1's row)
    def replay(self):
        texts = [read(p) for p in sc.map_paths()]
        acts = [a for a in sc.read_acts()[0] if sc.scenario_of(a[0]) == "L04" and a[0]["step"] in ("1", "5", "6")]
        built, laid = [], []          # [PART III-B] the worlds built from their tuples (a count: never a clock) and the act rows laid at the end of a world that was kept
        real, real_lay = sc.Copy.record, sc.Copy.lay

        def record(copy, tuples):
            built.append([t for t in tuples if t[0] == sc.ACT_KIND])
            return real(copy, tuples)

        def lay(copy, rec, tuples):
            got = real_lay(copy, rec, tuples)
            if got is not None:
                laid.append([t for t in tuples if t[0] == sc.ACT_KIND])
            return got
        with mock.patch.object(sc.Copy, "record", record), mock.patch.object(sc.Copy, "lay", lay):
            results, apart, _b = sc.run_mapped("", sc.overlay(*texts), acts, sc.first_declared_operation(), copy=sc.Copy(COPY))
        self.builds = built
        return dict((r["step"], r) for r in results + apart), built + laid

    def replay_bad(self):
        """the labels of the expectations of the replay that do not hold: [] for a replay that records the allowed act's own row and a refused act's none"""
        by, built = self.replay()
        laid = [t for b in built for t in b]
        bad = []
        if not any(t[2] == "MEM-GRANT" and t[3] == by["1"]["act"]["object"] and t[1] == by["1"]["act"]["actor"] for t in laid):
            bad.append("the allowed act's own row is recorded")
        if any(t[2] == "FILE-WRITE" for t in laid):
            bad.append("a refused act lays no row")
        if (by["5"]["verdict"], by["6"]["verdict"]) != ("REFUSE", "ALLOW"):
            bad.append("the prior act the world holds is read (step 6 reads ALLOW)")
        return bad

    def test_the_replay_records_the_allowed_acts_row_and_a_refused_acts_none(self):
        self.assertEqual(self.replay_bad(), [])

    def test_plant_a_replay_that_does_not_record_an_allowed_acts_own_row_is_red(self):
        with mock.patch.object(sc, "own_rows", lambda verdict, runs: []):
            bad = self.replay_bad()
        self.assertIn("the allowed act's own row is recorded", bad)
        self.assertIn("the prior act the world holds is read (step 6 reads ALLOW)", bad)          # the reader then fails a prior act that the world holds

    def test_plant_a_replay_that_records_a_refused_acts_row_is_red(self):
        real = sc.own_rows
        with mock.patch.object(sc, "own_rows", lambda verdict, runs: real("ALLOW", runs)):
            bad = self.replay_bad()
        self.assertIn("a refused act lays no row", bad)

    def test_plant_an_act_row_laid_as_the_makers_row_and_not_the_acts_own_actors_is_red(self):
        real, maker = sc.act_row, self.copy.maker
        with mock.patch.object(sc, "act_row", lambda t: dict(real(t), actor=maker)):
            bad = self.own_actor_bad()
        self.assertIn("the act row is the act's own actor's", bad)
        self.assertIn("the act row is not the maker's row", bad)

    # [PART III-B] the replay lays the rows of an allowed act at the end of the world it has, and builds no world again after an act. A COUNT of the worlds built, never a clock (archi :12010).
    def test_the_replay_builds_the_scenarios_world_once_and_lays_each_allowed_acts_row_at_its_end(self):
        self.assertEqual(self.replay_bad(), [])
        self.assertEqual(len(self.builds), 1)          # the base world; step 6 reads step 1's row in a world that was laid, not built again

    def test_plant_a_world_built_again_from_its_genesis_after_an_allowed_act_is_red(self):
        with mock.patch.object(sc.Copy, "lay", lambda copy, rec, tuples: None):          # today's rebuild: the world built from its tuples after the act
            self.assertEqual(self.replay_bad(), [])          # the answers are the same
            self.assertGreater(len(self.builds), 1)          # but the count of builds shows it
        self.replay_bad()
        self.assertEqual(len(self.builds), 1)

    def test_plant_a_world_that_loses_a_laid_row_is_red(self):
        with mock.patch.object(sc.Copy, "lay", lambda copy, rec, tuples: rec):          # the kept world returned as it was: the act's row is lost
            bad = self.replay_bad()
        self.assertIn("the prior act the world holds is read (step 6 reads ALLOW)", bad)

    def lay_bad(self):
        """[] when a row laid at the end of a world is laid exactly once, after every line the world had, and reads as the world built from the same tuples reads; else the labels that fail"""
        base = self.copy.record([])
        act = ("act", self.ACTOR, "MEM-GRANT", "p3-region-z", "p3-region-z", 0)
        laid, built = self.copy.lay(base, [act]), self.copy.record([act])
        bad = []
        if laid is None or laid.lines[:len(base.lines)] != base.lines:
            return ["nothing before the laid rows moves"]
        if sum(1 for p in range(len(base.lines), len(laid.lines)) if self.row_of(laid, p + 1)["action"] == "MEM-GRANT") != 1:
            bad.append("a row is laid once")
        if laid.lines != built.lines:
            bad.append("the laid world is the built world")
        if par.read_axes(laid, "SHM-GRANT", "p3-region-z", laid.next_position()) != {SHM1: "passes", SHM2: "passes"}:
            bad.append("the laid row is read")
        return bad

    def test_a_row_laid_at_the_end_is_laid_once_and_reads_as_the_built_world_reads(self):
        self.assertEqual(self.lay_bad(), [])
        base = self.copy.record([])
        self.assertIsNone(self.copy.lay(base, [("decide", "r", "-", "-", "-", 0)]))          # a tuple that is no act: the world is built from its tuples, not laid (PART D-1 leaves it)
        row = [("act", self.ACTOR, "outcome", "p3-region-z", "-", 0)]          # PART D-1: an act row that the Record reads into its structure is GROWN into it (Record.grown): the laid world is the built world, no give-up
        laid = self.copy.lay(base, row)
        self.assertIsNotNone(laid)
        self.assertEqual(laid.lines, self.copy.record(row).lines)

    def test_plant_a_world_that_lays_a_row_twice_is_red(self):
        real = sc.extra_rows
        with mock.patch.object(sc, "extra_rows", lambda tuples, maker: real(tuples, maker) * 2):
            self.assertIn("a row is laid once", self.lay_bad())


if __name__ == "__main__":
    unittest.main()
