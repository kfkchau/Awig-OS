# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that proves, over random records, that the one reader of the derivations gives the value that the meaning of each derivation and of each laid composition gives, and that the plants of the part each red).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""SW6E BUILD 5B-2 - THE EVALUATOR READS THE DERIVATIONS (tools/constitution/derivation_reader.py, called once by scenarios.read_prior_axes).
The plan: planning/exec/AWIG-SW6E-BUILD-5B-2-THE-EVALUATOR-READS-THE-NINE-DERIVATIONS.md with archi's marks [A1] to [A4] and mtr's mark [M1]; mgr's rulings Q1 (the three fold checks with no sub_action stay unread) and Q2 (the acting actor reaches no reader: sop stays unread).

  TestMath      each derivation (locate, select, live members, count, ordering, the relations) over random records, against a model written here from the derivations' definition (planning/evidence/C8-P9a-DERIVATIONS-CENSUS-SPIKE/FINDINGS.md lines 47 to 63), not from the reader;
                the acts built from rows equal the acts the generator placed; CNT's index equals a scan at every line of a random record, on a record that grows
  TestKinds     each laid composition, over random worlds laid on the copy, against a model of the check's own meaning written from the founding pack's old definition (the check's parameters), not from the reader
  TestBand      the band is read from the record's rows: the pin of the slot spelling (count with none: 0 for the ten laid kinds), the read and the unread kinds each with its cause
  TestCensus    the named axes of the copy: which are read and which are left unread, each with its cause
  TestPlants    (A2) an order row swapped, a wiring detail taken out, CNT's index one act short, a reader branch on a kind's name, a detail with a value outside the list, a slot thing taken out: each reds; the control does not
The binding read for tests/suite_classes.py is the reader's path: tools/constitution/derivation_reader.py."""
import ast
import copy as copymod
import json
import operator
import os
import random
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import derivation_reader as dr  # noqa: E402
from tools.constitution import old_prior_act_readings as par  # noqa: E402          # PART 6 sitting 1: the two older readings (moved out of prior_act_reader.py), the oracle of the equality test below
from tools.constitution import scenarios as sc  # noqa: E402
from tools.probe import stick_copy  # noqa: E402

lf = sc.line_form
COPY = stick_copy.copy_path()          # the made copy of the tree's seed (AWIG_SHELL_COPY wins where set)
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
SRC = os.path.join(REPO, "tools", "constitution", "derivation_reader.py")
P, F, U = dr.PASSES, dr.FAILS, None
STATE = {}


def copy_():
    if "copy" not in STATE:
        STATE["copy"] = sc.Copy(COPY)
    return STATE["copy"]


def old_defs():
    """the old definitions of the founding pack: {operation: definition}; the models read the checks' parameters from here"""
    if "old" not in STATE:
        with open(PACK, encoding="utf-8") as fh:
            pack = json.load(fh)
        out = {}
        for st in pack["steps"]:
            for r in st.get("records", []):
                pl = r.get("payload") or {}
                if r.get("action") in ("CREATE-OP", "AMEND-OP") and isinstance(pl.get("definition"), dict):
                    out[pl.get("name")] = pl["definition"]
        STATE["old"] = out
    return STATE["old"]


def kind_axes(check):
    """[(operation, the old check's parameters, the axis the generator names)] for the checks of one kind that a rule of the copy names"""
    out = []
    for op, d in sorted(old_defs().items()):
        for i, c in enumerate(d.get("checks") or []):
            ax = "sit.%s.%d-%s" % (op, i + 1, check.replace("_", "-"))
            if c["check"] == check and ax in sc.loop.check_axes(copy_().base, op):          # BUILD 5C: the checks are the operation's own, no dimension of the record
                out.append((op, c, ax))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- worlds on the copy

def spell(op, name):
    """the name the record gives an input of the operation: a word that is two things carries a tail (role#...): the one the operation's own rows name"""
    key = ("spell", op)
    if key not in STATE:
        out = {}
        for a, b, w in copy_().base.links:
            if a == op and isinstance(b, str):
                out.setdefault(dr.base(b), set()).add(b)
        STATE[key] = out
    got = STATE[key].get(name, ())
    return sorted(got, key=lambda x: ("#" not in x, x))[0] if got else name


class World(object):
    """rows laid after a record's last row: each name the table lacks is born by a CREATE-INFO row first; an act is a head row and one detail row for each input that is no object or target; the rows' lines are returned"""

    def __init__(self):
        self.items, self.fields = [], {}

    def row(self, action, obj, tgt=None, detail=None, actor=None):
        self.items.append((action, obj, tgt, detail, actor))
        return len(self.items) - 1

    def act(self, rnd, op, inputs, actor=None, noise=0.0):
        roles = dr.roles_of(copy_().base).get(op, {})
        obj = next((v for n, v in inputs.items() if "object" in roles.get(n, ())), None) or "act-%d" % len(self.items)
        tgt = next((v for n, v in inputs.items() if "target" in roles.get(n, ())), None)
        head = self.row(op, obj, tgt, None, actor)
        self.fields[head] = dict((n, head) for n in inputs if {"object", "target"} & roles.get(n, set()))
        for n, v in inputs.items():
            if not ({"object", "target"} & roles.get(n, set())):
                if rnd is not None and rnd.random() < noise:
                    self.row("CREATE-INFO", "noise-%d" % len(self.items))
                self.fields[head][n] = self.row(op, obj, tgt, (spell(op, n), v), actor)
        return head

    def build(self, base=None, table=None):
        copy = copy_()
        base, table0 = base or copy.base, table or copy.table
        names = []
        for action, obj, tgt, detail, actor in self.items:
            for n in (obj, tgt, actor) + tuple(detail or ()):
                if isinstance(n, str) and not n.startswith("#") and n not in table0.births and n not in names:
                    names.append(n)
        first = len(base.lines) + 1
        table = table0.supplemented(dict((n, first + k) for k, n in enumerate(names)))
        times = [sc.TIME] * 3
        new = [lf.encode_row({"actor": copy.maker, "action": "CREATE-INFO", "object": n}, table, times) for n in names]
        lines = []
        for action, obj, tgt, detail, actor in self.items:
            row = {"actor": actor or copy.maker, "action": action}
            if detail is not None:
                row["object"] = lf.Detailed(obj, "%s-%s" % (table.id_of(detail[0]), detail[1][1:] if detail[1].startswith("#") else table.id_of(detail[1])))
            elif obj is not None:
                row["object"] = obj
            if tgt is not None:
                row["target"] = tgt
            new.append(lf.encode_row(row, table, times))
            lines.append(first + len(new) - 1)
        return base.grown(new, table), table, lines


def details_of(table, op, inputs):
    return [("payload", "%s-%s" % (table.id_of(spell(op, n)), table.id_of(v) if v in table.births else v)) for n, v in inputs.items()]


def read(rec, table, op, axis, obj, tgt=None, inputs=None, at=None, actor=None):
    """-> (value or None, the cause where unread) of one axis, for an act with the given inputs (the object and the target by their roles, the rest as details)"""
    roles = dr.roles_of(rec).get(op, {})
    rest = dict((n, v) for n, v in (inputs or {}).items() if v is not None and not ({"object", "target"} & roles.get(n, set())))
    why = {}
    got = dr.read_axes(rec, op, obj, at or rec.next_position(), tgt, details_of(table, op, rest) or None, actor, only={axis}, why=why)
    return got.get(axis), why.get(axis)


def obj_of(op, inputs, default="act-x"):
    roles = dr.roles_of(copy_().base).get(op, {})
    return next((v for n, v in (inputs or {}).items() if "object" in roles.get(n, ()) and v is not None), default)


# ---------------------------------------------------------------------------------------------------------------------------------- TestMath: the derivations against the definition

FIELDS, VALUES, ACTIONS, ACTORS, OBJECTS = ("f", "g", "h"), ("x0", "x1", "x2", "x3"), ("A", "B", "C"), ("u", "v"), ("o0", "o1", "o2")
ROLES = {"A": {"po": {"object"}}, "B": {"pt": {"target"}}, "C": {}}


def gen(rnd, n_acts=14):
    """-> (rows for a ListSource, the acts as the generator placed them, every row): an act is a head row then a detail row for each of its fields, noise rows between; acts follow one another"""
    rows, acts, pos = [], [], 0
    for _ in range(n_acts):
        action, actor, obj = rnd.choice(ACTIONS), rnd.choice(ACTORS), rnd.choice(OBJECTS) + str(rnd.randrange(3))
        tgt = rnd.choice((None, "t0", "t1")) if action != "A" else None
        pos += 1
        a = {"seq": pos, "actor": actor, "action": action, "object": obj, "target": tgt, "fields": {}}
        rows.append((pos, actor, action, obj, tgt, None))
        for role, who in (("object", obj), ("target", tgt)):
            for name, roles in ROLES[action].items():
                if role in roles and who is not None:
                    a["fields"][name] = (who, pos)
        for f in rnd.sample(FIELDS, rnd.randrange(0, 4)):
            while rnd.random() < 0.3:
                pos += 1
                rows.append((pos, "u", "N", "n%d" % pos, None, None))
            pos += 1
            v = rnd.choice(VALUES)
            rows.append((pos, actor, action, obj, tgt, (f, v)))
            a["fields"].setdefault(f, (v, pos))
        acts.append(a)
    return rows, acts, pos


def visible(a, f, at):
    got = a["fields"].get(f)
    return got[0] if got is not None and got[1] < at else None


class TestMath(unittest.TestCase):
    def test_the_acts_built_from_rows_are_the_acts_the_generator_placed(self):
        rnd = random.Random(5201)
        for _ in range(40):
            rows, acts, last = gen(rnd)
            src = dr.ListSource(rows, ROLES)
            for action in ACTIONS:
                want = [a for a in acts if a["action"] == action]
                got = src.acts(action)
                self.assertEqual([a.seq for a in got], [a["seq"] for a in want])
                for g, w in zip(got, want):
                    self.assertEqual(dict((k, v) for k, v in g.fields.items()), w["fields"])
                    self.assertEqual((g.actor, g.object, g.target), (w["actor"], w["object"], w["target"]))

    def test_locate_equals_the_definition(self):
        """LOC: the rows that meet a predicate, then one picked (any, earliest, latest, by seq); found or not found, and the picked row's field"""
        rnd = random.Random(5202)
        for _ in range(60):
            rows, acts, last = gen(rnd)
            src = dr.ListSource(rows, ROLES)
            at = rnd.randrange(1, last + 3)
            action, f, v, pick = rnd.choice(ACTIONS), rnd.choice(FIELDS), rnd.choice(VALUES), rnd.choice(("any", "earliest", "latest"))
            hit = [a for a in acts if a["action"] == action and a["seq"] < at and visible(a, f, at) == v]
            found, got = dr.locate(src, at, action, "payload-" + f, v, pick)
            self.assertEqual(found, bool(hit))
            if hit:
                self.assertEqual(got.seq, (hit[-1] if pick == "latest" else hit[0])["seq"])
            obj = rnd.choice(OBJECTS) + str(rnd.randrange(3))
            every = [r for r in rows if r[3] == obj and r[0] < at]          # every row of the record: the first row that names the object
            found, got = dr.locate(src, at, None, "envelope-object", obj, "earliest")
            self.assertEqual((found, got.seq if found else None, got.actor if found else None), (bool(every), every[0][0] if every else None, every[0][1] if every else None))
            line = rnd.randrange(1, last + 2)
            found, got = dr.locate(src, at, None, "envelope-seq", str(line), "by-seq")
            self.assertEqual(found, line < at and line <= last)
            self.assertEqual(dr.locate(src, at, action, "payload-" + f, dr.ABSENT, pick), (False, None))          # R3: no value matches no row

    def test_select_equals_the_definition(self):
        rnd = random.Random(5203)
        for _ in range(60):
            rows, acts, last = gen(rnd)
            src = dr.ListSource(rows, ROLES)
            at = last + 1
            action, f, v, t = rnd.choice(ACTIONS), rnd.choice(FIELDS), rnd.choice(VALUES), rnd.choice(FIELDS)
            got = dr.select([a for a in src.acts(action)], at, "payload-" + f, v, ["payload-" + t])
            want = [a["seq"] for a in acts if a["action"] == action and visible(a, f, at) == v and visible(a, t, at) is not None]
            self.assertEqual([a.seq for a in got], want)
        self.assertEqual([r for r in dr.select([], 5, "payload-f", "x")], [])

    def test_live_members_equal_the_definition(self):
        """LIVE: opens minus closes in record order, keyed; a close keyed by part of the key; a close keyed by the closer's actor"""
        rnd = random.Random(5204)
        for _ in range(80):
            rows, acts, last = gen(rnd, 18)
            src = dr.ListSource(rows, ROLES)
            at = rnd.randrange(1, last + 3)
            keys = rnd.sample(FIELDS, 2)
            part = rnd.choice((None, [keys[0]], [keys[1]]))
            by_actor = rnd.choice((None, keys[0]))
            live = {}
            for a in sorted((a for a in acts if a["action"] in ("A", "B") and a["seq"] < at), key=lambda a: a["seq"]):
                vals = dict((k, visible(a, k, at)) for k in keys)
                if a["action"] == "A":
                    live[tuple(vals[k] for k in keys)] = a
                    continue
                ck = part or keys
                want = dict((k, (a["actor"] if k == by_actor else vals[k])) for k in ck)
                for key in [k for k in live if all(k[keys.index(c)] == want[c] and want[c] is not None for c in ck)]:
                    del live[key]
            got = dr.live_members(src, at, "A", "B", keys, part, by_actor)
            norm = lambda k: tuple(None if x is dr.ABSENT else x for x in k)          # noqa: E731
            self.assertEqual(sorted((norm(k) for k, _m in got), key=repr), sorted((norm(k) for k in live), key=repr), (keys, part, by_actor, at))

    def test_the_count_index_equals_a_scan_at_every_line_of_a_growing_record(self):
        """CNT: the index (acts per action, field and value) equals a scan of the acts at every line, and equals it again after the record grows by rows laid at its end"""
        rnd = random.Random(5205)
        for _ in range(25):
            rows, acts, last = gen(rnd, 16)
            src = dr.ListSource(rows, ROLES)
            for at in range(1, last + 3):
                for action in ACTIONS:
                    for f in FIELDS:
                        for v in VALUES:
                            scan = sum(1 for a in acts if a["action"] == action and visible(a, f, at) == v)
                            self.assertEqual(src.count(action, f, v, at), scan, (action, f, v, at))
            adds, subs = rnd.choice(ACTIONS), rnd.choice(ACTIONS)
            for at in range(1, last + 3):
                want = sum(1 for a in acts if a["action"] == adds and visible(a, "f", at) == "x1") - (sum(1 for a in acts if a["action"] == subs and visible(a, "f", at) == "x1") if subs != adds else 0)
                self.assertEqual(dr.count_rows(src, at, adds, None if subs == adds else subs, "f", "x1"), want)
            self.assertEqual(dr.count_rows(src, last + 1, adds, None, "f", dr.ABSENT), 0)          # R3: no scope counts nothing

    def test_ordering_and_the_relations_equal_the_definition(self):
        rnd = random.Random(5206)
        for _ in range(200):
            a, b = rnd.randrange(-2, 4), rnd.randrange(-2, 4)
            for op, f in ((">", lambda x, y: x > y), (">=", lambda x, y: x >= y), ("<", lambda x, y: x < y), ("<=", lambda x, y: x <= y), ("==", lambda x, y: x == y), ("!=", lambda x, y: x != y)):
                self.assertEqual(dr.ordering(a, op, b), f(a, b))
        pool = ("p", "q", "r", dr.ABSENT)
        for _ in range(300):
            a = tuple(rnd.choice(pool) for _ in range(rnd.randrange(1, 3)))
            b = tuple(rnd.choice(pool) for _ in range(len(a)))
            miss = any(x is dr.ABSENT for x in a)
            eq = len(a) == len(b) and not miss and not any(y is dr.ABSENT for y in b) and a == b
            self.assertEqual(dr.holds("equal", a, b), eq)
            self.assertEqual(dr.holds("not-equal", a, b), not eq)
            self.assertEqual(dr.holds("present", a, ()), not miss)
            members = [tuple(rnd.choice(pool) for _ in range(len(a))) for _ in range(rnd.randrange(0, 4))]
            self.assertEqual(dr.holds("member", a, members), (not miss) and any(m == a for m in members))
        self.assertTrue(dr.holds("is-true", True, ()) and not dr.holds("is-true", False, ()))

    def test_the_record_layer_gives_the_acts_the_rows_hold_and_the_index_grows_with_the_record(self):
        """a record with acts laid, then GROWN by more rows laid at its end: the acts and the counts equal the generator's at every line, and the shorter record keeps its own acts"""
        rnd = random.Random(5207)
        w1, w2, placed = World(), World(), []
        for k in range(6):
            placed.append(("b5c%d" % rnd.randrange(2), w1.act(rnd, "COMMS-SEND", {"channel": "b5c%d" % k if False else "b5c%d" % rnd.randrange(2), "to": "b5t", "message": "b5v0"}, noise=0.4)))
        rec1, t1, lines1 = w1.build()
        src1 = dr.RecordSource(rec1)
        before = [(a.seq, dict(a.fields)) for a in src1.acts("COMMS-SEND")]
        self.assertEqual([seq for seq, _f in before], [lines1[h] for _c, h in placed])
        for k in range(4):
            w2.act(rnd, "COMMS-SEND", {"channel": "b5c%d" % rnd.randrange(2), "to": "b5t", "message": "b5v2"}, noise=0.4)
        rec2, t2, lines2 = w2.build(rec1, t1)          # rec2 is rec1 grown
        src2 = dr.RecordSource(rec2)
        self.assertEqual(src2.index.n, len(rec2.lines))
        self.assertEqual(sorted(a.seq for a in src2.acts("COMMS-SEND"))[:6], [lines1[h] for _c, h in placed])          # the first six acts are the shorter record's
        self.assertEqual([(a.seq, dict(a.fields)) for a in src1.acts("COMMS-SEND")], before)          # the shorter record keeps its own acts
        for at in range(len(copy_().lines), rec2.next_position() + 1):
            for ch in ("b5c0", "b5c1"):
                scan = sum(1 for a in src2.acts("COMMS-SEND") if a.seq < at and a.get("channel", at) == ch)
                self.assertEqual(src2.count("COMMS-SEND", "channel", ch, at), scan)


# ---------------------------------------------------------------------------------------------------------------------------------- TestKinds: the compositions against the check's own meaning


class TestKinds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rnd = random.Random(5208)

    def test_a_value_domain_passes_when_the_value_is_in_its_domain(self):
        w = World()
        extra = ["b5-other0", "b5-other1"]
        for n in extra:
            w.row("CREATE-INFO", n)
        rec, t, _ = w.build()
        seen = 0
        for op, c, ax in kind_axes("value_domain"):
            for v in list(c["domain"]) + extra + [None]:
                got, why = read(rec, t, op, ax, obj_of(op, {c["param"].split("#")[0]: v}), None, {c["param"].split("#")[0]: v})
                if v is None and "object" not in dr.roles_of(rec).get(op, {}).get(c["param"].split("#")[0], ()):
                    self.assertEqual((got, "carries no value" in (why or "")), (None, True), (ax, why))          # an act that carries no value for the input: the instance is unread, never read as FAILS
                else:
                    self.assertEqual(got, P if v in c["domain"] else F, (ax, v, why))
                seen += 1
        self.assertGreater(seen, 20)

    def test_a_consistency_with_no_rule_that_holds_the_fields_passes_and_an_absent_key_passes(self):
        rec, t, _ = World().build()
        for op, c, ax in kind_axes("consistency"):
            for k in ("b5-key", None):
                for v in ("b5-val", None):
                    self.assertEqual(read(rec, t, op, ax, "act-x", None, {c["policy_key_param"]: k, c["value_param"]: v})[0], P)

    def test_a_prior_value_reads_the_latest_row_and_its_field(self):
        rnd = random.Random(5209)
        for op, c, ax in kind_axes("prior_value"):
            action, field, value_field, param = c["action"], c["field"], c["value_field"], c["param"]
            for _ in range(12):
                w, acts = World(), []
                for _ in range(rnd.randrange(0, 6)):
                    inputs = {field: rnd.choice(("b5d0", "b5d1", "b5d2"))}
                    if rnd.random() < 0.7:
                        inputs[value_field] = rnd.choice(("b5x0", "b5x1"))
                    acts.append((w.act(rnd, action, inputs, noise=0.4), inputs))
                rec, t, lines = w.build()
                for want in ("b5d0", "b5d1", "b5d2", "b5d9", None):
                    at = rec.next_position() if rnd.random() < 0.5 else rnd.choice(lines + [rec.next_position()])
                    hit = [(h, inp) for h, inp in acts if want is not None and lines[h] < at and inp.get(field) == want and lines[w.fields[h][field]] < at]
                    expect = P if hit and value_field in hit[-1][1] and lines[w.fields[hit[-1][0]][value_field]] < at and c["require"] == "established" else F
                    got, why = read(rec, t, op, ax, obj_of(op, {param: want}), None, {param: want}, at)
                    if want is None and "object" not in dr.roles_of(rec).get(op, {}).get(param, ()):
                        self.assertEqual((got, "carries no value" in (why or "")), (None, True), (ax, why))
                    else:
                        self.assertEqual(got, expect, (ax, want, at, why))

    def test_a_bound_field_compares_the_latest_row_with_the_supplied_value(self):
        rnd = random.Random(5210)
        for op, c, ax in kind_axes("bound_field"):
            w, acts = World(), []
            for _ in range(rnd.randrange(0, 6)):
                inputs = {c["key_param"]: rnd.choice(("b5h0", "b5h1")), c["value_field"]: rnd.choice(("b5e0", "b5e1"))}
                acts.append(inputs)
                w.act(rnd, op, inputs, noise=0.3)
            rec, t, lines = w.build()
            for key in ("b5h0", "b5h1", "b5h2"):
                for supplied in ("b5e0", "b5e1", None):
                    hit = [a for a in acts if a[c["key_param"]] == key]
                    expect = P if not hit else (None if supplied is None else (P if hit[-1][c["value_field"]] == supplied else F))          # not found: permit; found: equal, or unread where the act carries no value to compare
                    got, why = read(rec, t, op, ax, key, None, {c["key_param"]: key, c["param"]: supplied})
                    self.assertEqual(got, expect, (key, supplied, why))

    def test_a_fold_threshold_counts_the_rows_that_add_minus_the_rows_that_remove(self):
        rnd = random.Random(5211)
        ran = False
        ops = {">": operator.gt, ">=": operator.ge, "<": operator.lt, "<=": operator.le, "==": operator.eq, "!=": operator.ne}
        for op, c, ax in kind_axes("fold_threshold"):
            if "sub_action" not in c:
                continue
            ran = True
            for _ in range(15):
                w, chan = World(), "b5k0"
                for _ in range(rnd.randrange(0, 6)):
                    if rnd.random() < 0.6:
                        w.act(rnd, c["add_action"], {c["key_field"]: rnd.choice((chan, "b5k1")), "to": "b5t"}, noise=0.3)
                    else:
                        w.act(rnd, c["sub_action"], {c["key_field"]: rnd.choice((chan, "b5k1"))}, noise=0.3)
                rec, t, lines = w.build()
                heads = [(it[0], it[1]) for it in w.items if it[3] is None and it[0] in (c["add_action"], c["sub_action"])]
                n = sum(1 for a, o in heads if a == c["add_action"] and o == chan) - sum(1 for a, o in heads if a == c["sub_action"] and o == chan)
                got, why = read(rec, t, op, ax, chan, None, {c["key_param"]: chan})
                self.assertEqual(got, P if ops[c["operator"]](n, c["threshold"]) else F, (n, why))
        self.assertTrue(ran)

    def test_a_live_slot_refuses_a_slot_a_live_member_holds(self):
        rnd = random.Random(5212)
        for op, c, ax in kind_axes("live_slot"):
            slot_params, inst = list(c["slot_params"]), c["instance_param"]
            for _ in range(15):
                w, live = World(), {}
                for _ in range(rnd.randrange(0, 7)):
                    ch = rnd.choice(("b5m0", "b5m1", "b5m2"))
                    if rnd.random() < 0.65:
                        slot = dict((p, rnd.choice(("b5s0", "b5s1"))) for p in slot_params)
                        w.act(rnd, c["open_action"], dict(slot, **{inst: ch}), noise=0.3)
                        live[(tuple(slot[p] for p in slot_params), ch)] = 1
                    else:
                        w.act(rnd, c["close_action"], {inst: ch}, noise=0.3)
                        for k in [k for k in live if k[1] == ch]:
                            del live[k]
                rec, t, lines = w.build()
                for s0 in ("b5s0", "b5s1", "b5s2"):
                    for s1 in ("b5s0", "b5s1", None):
                        want = dict(zip(slot_params, (s0, s1)))
                        held = tuple(want[p] for p in slot_params) in [k[0] for k in live]
                        got, why = read(rec, t, op, ax, "b5m9", None, dict(want, **{inst: "b5m9"}))
                        self.assertEqual(got, None if None in want.values() else (F if held else P), (want, why))          # an absent slot input: unread

    def test_an_entry_ref_reads_the_kind_field_of_the_row_at_the_line(self):
        """the derivation: the row at the line, its field `kind`, equal to the literal. A value that is no line is unread; a line past the record is no row (FAILS); a row whose operation declares no field `kind` and holds none is unread: in the copy NO operation declares it (D12)"""
        rnd = random.Random(5213)
        w, heads = World(), []
        for k in range(8):
            kind = rnd.choice(("dictionary_entry", "b5-not-an-entry"))
            heads.append((w.act(rnd, "DICT-ENTRY", {"term": "b5term%d" % k, "kind": kind}, noise=0.3), kind))
        rec, t, lines = w.build()
        by_head = dict((lines[h], (h, kind)) for h, kind in heads)
        for op, c, ax in kind_axes("entry_ref"):
            for at in (rec.next_position(), lines[heads[3][0]] + 1):
                for line in list(range(len(copy_().lines) - 2, rec.next_position() + 3)) + [None]:
                    ref = None if line is None else str(line)
                    got, why = read(rec, t, op, ax, ref or "act-x", None, {c["seq_param"]: ref}, at)
                    if line is None:
                        self.assertEqual((got, "no line" in (why or "")), (None, True), (line, at, why))
                    elif line >= at or line > rec.next_position() - 1:
                        self.assertEqual(got, F, (line, at, why))          # no row below the line: not found
                    elif line in by_head and lines[w.fields[by_head[line][0]]["kind"]] < at:
                        self.assertEqual(got, P if by_head[line][1] == "dictionary_entry" else F, (line, at, why))
                    else:
                        action = lf.decode_line(rec.lines[line - 1], rec.table)[0]["action"]
                        action = getattr(action, "value", action)
                        declared = any(k == "declare" and n.split("#")[0] == "kind" for _p, k, n, _e in rec.input_rows.get(action, ()))
                        if declared:
                            self.assertEqual(got, F, (line, at, why))          # the operation takes a field `kind` and this act carries none: the path does not resolve
                        else:
                            self.assertEqual((got, "no row of the record holds it" in (why or "")), (None, True), (line, at, why))
        inputs = set(n for (_p, k, n, _e) in copy_().base.input_rows.get("DICT-ENTRY", []) if k == "declare")
        self.assertNotIn("kind", inputs)          # D12: the kind of a dictionary entry is derived by the old definition, so no row of the copy holds it: an entry_ref axis over a row of the copy is unread, never read as FAILS

    def test_a_sop_refuses_the_maker_of_the_object_and_is_read_only_with_an_actor(self):
        w = World()
        w.row("CREATE-INFO", "b5-doc")          # the copy's maker bears the name first: the earliest row that names it
        rec, t, _ = w.build()
        (op, c, ax), = kind_axes("sop")
        maker = copy_().maker
        self.assertEqual(read(rec, t, op, ax, "b5-doc", None, None, None, maker)[0], F)          # the maker may not review its own object
        self.assertEqual(read(rec, t, op, ax, "b5-doc", None, None, None, "b5-other")[0], P)
        self.assertEqual(read(rec, t, op, ax, "b5-never-born", None, None, None, maker)[0], P)          # no row names it: nothing to refuse
        for obj in ("b5-doc", "b5-never-born"):
            got, why = read(rec, t, op, ax, obj, None, None, None, None)
            self.assertEqual((got, "acting actor" in (why or "")), (None, True))          # Q2: with no actor handed the axis is unread, row found or not: never a guessed value

    def test_an_absent_input_that_the_operations_own_rows_default_has_that_default_first(self):
        """R9: the default stands before any slot is filled; the actor's own default is the acting actor (unread where none is handed); R3 where no default stands"""
        rec, t, _ = World().build()
        (op, c, ax), = [x for x in kind_axes("value_domain") if x[0] == "SOCKET-OPEN"]
        param = c["param"]
        got, why = read(rec, t, op, ax, "act-x", None, {param: None})
        self.assertEqual((got, "carries no value" in (why or "")), (None, True))          # no value, no default: the instance is unread
        with mock.patch.object(dr, "defaults_of", lambda r: {op: {param: c["domain"][0]}}):
            self.assertEqual(read(rec, t, op, ax, "act-x", None, {param: None})[0], P)          # the default is a member of the domain
            self.assertEqual(read(rec, t, op, ax, "act-x", None, {param: "b5-not-a-member"})[0], F)          # a value the act carries stands before the default
        with mock.patch.object(dr, "defaults_of", lambda r: {op: {param: dr.ACTOR_DEFAULT}}):
            got, why = read(rec, t, op, ax, "act-x", None, {param: None})
            self.assertEqual((got, "acting actor" in (why or "")), (None, True))
        held = dr.defaults_of(copy_().base)
        self.assertEqual((held["CREATE-RULE"]["exclusive"], held["MEM-GRANT"]["holder"]), ("no", dr.ACTOR_DEFAULT))          # the copy holds the default's value as a row

    def test_the_instances_the_reader_tells_equal_the_old_checks_of_the_pack(self):
        """the definition rows of the copy, grouped and numbered as the reader does, give each named kind axis its instance, and the instance's parameters are the pack's check"""
        rec = copy_().base
        defs = dr.definitions(rec)
        n = 0
        for check in LAID + ("ceiling", "contains", "definition_ref", "space_tree"):
            for op, c, ax in kind_axes(check):
                n += 1
                hit = [i for i in defs[op]["instances"] if dr.axis_name(op, i["n"], i["check"]) == ax]
                self.assertEqual(len(hit), 1, ax)
                want = dict((k, [str(x) for x in (v if isinstance(v, list) else [v])]) for k, v in c.items() if k not in ("check", "message") and not k.startswith("cite"))
                got = dict((k, [dr.base(x) for x in v]) for k, v in hit[0]["rows"].items() if k != "message" and not k.startswith("cite"))
                self.assertEqual(got, dict((k, [dr.base(x) for x in v]) for k, v in want.items()), ax)
        self.assertGreater(n, 20)

    def test_the_reader_equals_prior_act_reader_on_every_axis_both_read(self):
        rec = copy_().base
        at = len(rec.lines) + 1
        both = 0
        for op in sorted(dr.definitions(rec)):
            mine = dr.read_axes(rec, op, "b5-thing", at, "b5-other", None)
            theirs = par.read_axes(rec, op, "b5-thing", at, "b5-other", None)
            for ax in set(mine) & set(theirs):
                both += 1
                self.assertEqual(mine[ax], theirs[ax], ax)
        self.assertGreater(both, 10)


# ---------------------------------------------------------------------------------------------------------------------------------- TestBand and TestCensus

LAID = ("require_prior", "sop", "consistency", "entry_ref", "prior_value", "bound_field", "value_domain", "live_slot", "fold_threshold")


class TestBand(unittest.TestCase):
    def test_the_pin_every_slot_attribute_a_detail_uses_has_its_thing_with_a_slot_of_link(self):
        b = dr.band(copy_().base)
        none = {}
        for kind, k in b["kinds"].items():
            for _order, level, details in k["levels"]:
                for slot, _v in details:
                    info = b["slots"].get((dr.deriv(level), slot))          # RE-CUT BY PART 5 SITTING 1b (R15): the second use of a level (MATCH.2) has the slots of its derivation (MATCH); the property kept: every slot that a detail uses has its thing with a slot-of link
                    if info is None or not info["linked"]:
                        none.setdefault(kind, []).append((level, slot))
        self.assertEqual(none, {})          # count with none: 0 over the kinds with a `uses` level (the compose level's five details stand in the compose kind: unread by its own rule)
        self.assertEqual(dr.slot_thing("slot-action"), "slot:slot-action")

    def test_the_laid_kinds_are_read_and_the_others_are_unread_with_their_cause(self):
        pl = dr.plans(copy_().base)
        for k in LAID:
            self.assertIsInstance(pl[k], list, k)
        causes = dict((k, v) for k, v in pl.items() if isinstance(v, str))
        self.assertIn("compose", causes["every_member"])
        self.assertIn("no wiring detail", causes["contains"])          # RE-CUT BY PART 5 SITTING 1b: the rows of the ceiling (sitting 1) and of definition_ref and space_tree (archi's rows of 12 Dec) wire those three: their plans compile; contains stays without a detail of the derivations (the state of a key's reading reads it); the property kept: a kind that no row wires is unread with the cause named
        for k in ("ceiling", "definition_ref", "space_tree"):
            self.assertIsInstance(pl[k], list, k)
        self.assertIsInstance(pl["live_present"], list)          # BUILD 5C [A7]: the one meaning of member-on-named-fields is the reader's now

    def test_each_laid_composition_runs_its_levels_in_the_order_the_rows_state(self):
        pl = dr.plans(copy_().base)
        self.assertEqual([lv for lv, _d in pl["prior_value"]], ["LOC", "MATCH"])
        self.assertEqual([lv for lv, _d in pl["consistency"]], ["LPK", "SEL", "MATCH"])
        self.assertEqual([lv for lv, _d in pl["fold_threshold"]], ["CNT", "ORD"])
        self.assertEqual([lv for lv, _d in pl["live_slot"]], ["LIVE", "MATCH"])
        self.assertEqual([lv for lv, _d in pl["value_domain"]], ["MATCH"])


class TestCensus(unittest.TestCase):
    def test_the_named_axes_of_the_copy_as_the_scenario_run_hands_them_are_read_or_unread_with_a_cause(self):
        """the call the scenario run makes: the act's object and target and NO details. What needs an input the act does not carry is UNREAD, named; what needs none is read"""
        import re
        rec = copy_().base
        at = len(rec.lines) + 1
        named = set(dr.axis_name(op, i["n"], i["check"]) for op, d in dr.definitions(rec).items() for i in d["instances"])          # BUILD 5C: the checks that the reader's own definitions list, not the axes that rules named
        got, why = {}, {}
        for op in sorted(dr.definitions(rec)):
            got.update(dr.read_axes(rec, op, "b5-never-born", at, "b5-other", None, None, only=named, why=why))
        kind_of = lambda axis: re.match(r"sit\.(.+)\.(\d+)-(.+)$", axis).group(3)          # noqa: E731
        by = lambda axes: dict((k, sum(1 for a in list(axes) if kind_of(a) == k)) for k in sorted(set(kind_of(a) for a in list(axes))))          # noqa: E731
        unread = dict((a, w) for a, w in why.items() if a in named)
        causes = lambda k: sorted(set(w.split(" for the input")[0].split(":")[0][:40] for a, w in unread.items() if kind_of(a) == k))          # noqa: E731
        self.assertEqual(by([a for a in got if a in named and kind_of(a) in ("value-domain", "entry-ref", "live-slot", "sop")]), {})          # each needs an input, a line or the actor the call does not hand
        for k, n in (("prior-value", 2), ("bound-field", 1), ("consistency", 1), ("fold-threshold", 3)):          # RE-CUT BY PART 5N (mtr :13717 (b)): was 1 (COMMS-RECV's, which carries sub_action); the removing act's slot is empty where an instance carries none, so DECIDE-DRAFT's and INSTALL-PRESS's read too (their key is the object); INSTALL-WRITE's key is an input that the call does not hand. Guard: tests/test_awigos_sw6e_p5n_the_shells_acts_carry_their_values.py TestTheReading
            self.assertEqual(by([a for a in got if a in named]).get(k), n, k)
        self.assertEqual(sorted(a for a in unread if kind_of(a) == "fold-threshold"), ["sit.INSTALL-WRITE.1-fold-threshold"])          # RE-CUT BY PART 5N: the other two left this list
        for a, w in unread.items():
            k = kind_of(a)
            if k == "fold-threshold":
                self.assertIn("carries no value for the input", w)          # RE-CUT BY PART 5N: was Q1 ('OPTIONAL': the record holds no OPTIONAL row, so an instance with no sub_action was unread); now INSTALL-WRITE's own cause: the key is an input that the call does not hand
            elif k == "contains":
                self.assertIn("no wiring detail", w)
            elif k in ("ceiling", "definition-ref", "space-tree"):          # RE-CUT BY PART 5 SITTING 1b: wired by the rows; unread only for an input that the call does not hand
                self.assertNotIn("no wiring detail", w)
            elif k == "sop":
                self.assertIn("acting actor", w)          # Q2
            elif k in ("value-domain", "live-slot", "prior-value"):
                self.assertIn("carries no value for the input", w)
            elif k == "entry-ref":
                self.assertIn("is no line of the record", w)
        kind_axes_ = [a for a in named if re.match(r"sit\..+\.\d+-", a)]
        self.assertEqual(sorted(a for a in kind_axes_ if a not in got and a not in unread), [])          # no named axis is left without a value and without a named cause
        extra = [a for a in got if a not in par.read_axes(rec, a.split(".")[1], "b5-never-born", at, "b5-other", None)]
        self.assertEqual(by(extra), {"bound-field": 1, "consistency": 1, "fold-threshold": 3, "prior-value": 2})          # RE-CUT BY PART 5N: the fold figure 1 to 3 (the three that read now, which the old reading did not give either). The test is red in the base too, before this line, for other causes (a definition-ref and an input-bound axis that it does not list); only the fold figure is moved here
        self.assertIn("carries no value for the input", unread["sit.COMMS-OPEN.1-require-prior"])          # the axis old_prior_act_readings lists: read where the act carries its input, unread where not

    def test_every_laid_instance_is_read_when_the_act_carries_what_it_needs(self):
        """the call the write path makes with the act's own rows: an act that carries each input its instance reads, a line past the record for an entry_ref, gets a value; the sop without an actor stays unread (RE-CUT BY PART 5N: the fold checks without sub_action are read)"""
        carry = {
            "value_domain": lambda c: {c["param"]: c["domain"][0]},
            "prior_value": lambda c: {c["param"]: "b5d0"},
            "entry_ref": lambda c: {c["seq_param"]: "99999999"},
            "bound_field": lambda c: {c["key_param"]: "b5h0", c["param"]: "b5e0"},
            "consistency": lambda c: {c["policy_key_param"]: "b5k", c["value_param"]: "b5v"},
            "live_slot": lambda c: dict([(p, "b5s0") for p in c["slot_params"]] + [(c["instance_param"], "b5m0")]),
            "fold_threshold": lambda c: {c["key_param"]: "b5k0"},
        }
        w = World()
        for n in ("b5d0", "b5h0", "b5e0", "b5k", "b5v", "b5s0", "b5m0", "b5k0"):
            w.row("CREATE-INFO", n)
        rec, t, _ = w.build()
        got, none = [], []
        for check, mk in carry.items():
            for op, c, ax in kind_axes(check):
                inputs = mk(c)
                value, why = read(rec, t, op, ax, obj_of(op, inputs, "b5k0"), None, inputs)
                (got if value is not None else none).append((ax, why))
        self.assertEqual(len(got), 18)          # RE-CUT BY PART 5N (mtr :13717 (b)): was 15 (6 + 3 + 2 + 1 + 1 + 1 + 1: every instance of these kinds but the three fold checks without sub_action); the removing act's slot is empty where an instance carries none, so the three are read too (sop needs an actor and stands apart)
        self.assertEqual(sorted(a for a, _w in none), [])          # was the three fold checks without sub_action. Guard: tests/test_awigos_sw6e_p5n_the_shells_acts_carry_their_values.py TestTheReading


# ---------------------------------------------------------------------------------------------------------------------------------- TestPlants (A2)

def kind_names_in(source, kinds):
    """the string constants of a source (docstrings apart) that equal the name of a check kind: a reader that branches on a kind's name holds one"""
    tree = ast.parse(source)
    docs = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant):
            docs.add(id(n.body[0].value))
    return sorted(n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs and n.value in kinds)


class TestPlants(unittest.TestCase):
    @staticmethod
    def planted(mutate):
        b = copymod.deepcopy(dr.band(copy_().base))
        b.pop("plans", None)
        mutate(b)
        return dr.compile_plans(b)

    def _prior_value_mismatches(self, plans):
        """the prior_value reading against the check's own meaning over small random worlds, with `plans` the reader runs"""
        rnd, bad = random.Random(5214), 0
        with mock.patch.object(dr, "plans", lambda rec: plans):
            for op, c, ax in kind_axes("prior_value")[:1]:
                for _ in range(10):
                    w = World()
                    keys = rnd.sample(("b5d0", "b5d1", "b5d2"), 2)
                    for k in keys:
                        w.act(rnd, c["action"], {c["field"]: k, c["value_field"]: "b5x0"})
                    rec, t, lines = w.build()
                    for want in keys + ["b5d9"]:
                        got, _why = read(rec, t, op, ax, obj_of(op, {c["param"]: want}), None, {c["param"]: want})
                        if got != (P if want in keys else F):
                            bad += 1
        return bad

    def test_the_control_reads_equal_to_the_meaning(self):
        self.assertEqual(self._prior_value_mismatches(dr.plans(copy_().base)), 0)

    def test_an_order_row_swapped_reds_the_kinds_reading(self):
        def swap(b):
            lv = b["kinds"]["prior_value"]["levels"]
            lv[0], lv[1] = (lv[1][0], lv[0][1], lv[0][2]), (lv[0][0], lv[1][1], lv[1][2])          # the MATCH level now runs first, the LOC level second
        plans = self.planted(swap)
        self.assertGreater(self._prior_value_mismatches(plans), 0)

    def test_a_wiring_detail_taken_out_leaves_the_kind_unread_never_a_guessed_value(self):
        def drop(b):
            lv = b["kinds"]["prior_value"]["levels"]
            lv[0] = (lv[0][0], lv[0][1], [d for d in lv[0][2] if d[0] != "slot-pick"])
        plans = self.planted(drop)
        self.assertIn("slot-pick", plans["prior_value"])
        with mock.patch.object(dr, "plans", lambda rec: plans):
            (op, c, ax), = [x for x in kind_axes("prior_value") if x[0] == "DEVICE-IO-WINDOW-WRITE"]
            rec, t, _ = World().build()
            got, why = read(rec, t, op, ax, "act-x", None, {c["param"]: "b5d0"})
        self.assertEqual(got, None)
        self.assertIn("slot-pick", why)

    def test_a_detail_with_a_value_outside_the_list_leaves_its_kind_unread(self):
        def off(b):
            lv = b["kinds"]["value_domain"]["levels"]
            lv[0] = (lv[0][0], lv[0][1], [(s, "sideways") if s == "slot-polarity" else (s, v) for s, v in lv[0][2]])
        plans = self.planted(off)
        self.assertIn("sideways", plans["value_domain"])
        self.assertIn("R1", plans["value_domain"])

    def test_a_slot_attribute_whose_thing_is_taken_out_leaves_the_kind_unread_the_pin(self):
        def cut(b):
            del b["slots"][("MATCH", "slot-relation")]
        plans = self.planted(cut)
        self.assertIn("slot:slot-relation", plans["value_domain"])
        self.assertIn("the pin", plans["value_domain"])
        self.assertIsInstance(dr.plans(copy_().base)["value_domain"], list)          # the control

    def test_a_constant_the_code_has_no_meaning_for_leaves_the_kind_unread(self):
        def deaf(b):
            b["slots"][("MATCH", "slot-relation")]["values"].append("rhymes-with")
            lv = b["kinds"]["value_domain"]["levels"]
            lv[0] = (lv[0][0], lv[0][1], [(s, "rhymes-with") if s == "slot-relation" else (s, v) for s, v in lv[0][2]])
        self.assertIn("no meaning", self.planted(deaf)["value_domain"])

    def test_the_count_index_one_act_short_reds_against_the_scan(self):
        rnd = random.Random(5215)
        rows, acts, last = gen(rnd, 16)
        src = dr.ListSource(rows, ROLES)
        orig = dr.ActStore.count

        def short(self, field, value, at):
            return max(0, orig(self, field, value, at) - 1)
        bad = 0
        with mock.patch.object(dr.ActStore, "count", short):
            for at in range(1, last + 3):
                for f in FIELDS:
                    for v in VALUES:
                        scan = sum(1 for a in acts if a["action"] == "A" and visible(a, f, at) == v)
                        bad += 1 if src.count("A", f, v, at) != scan else 0
        self.assertGreater(bad, 0)
        for at in range(1, last + 3):          # the control: the unplanted index equals the scan at the same lines
            self.assertEqual(src.count("A", "f", "x1", at), sum(1 for a in acts if a["action"] == "A" and visible(a, "f", at) == "x1"))

    def test_an_absent_input_read_as_fails_reds_against_the_unread_rule(self):
        """the plant of mgr's ruling after the scenario run: a context that reads an absent input as no value (and so FAILS) gives a value where the act carries none; the control leaves the instance unread"""
        w = World()
        w.row("CREATE-INFO", "b5-x")
        rec, t, _ = w.build()
        (op, c, ax), = [x for x in kind_axes("value_domain") if x[0] == "DECIDE-DRAFT"]
        self.assertEqual(read(rec, t, op, ax, "act-x", None, {c["param"]: None})[0], None)          # the control
        orig = dr._Ctx.values

        def lenient(self, detail, lenient=False):
            return orig(self, detail, True)
        with mock.patch.object(dr._Ctx, "values", lenient):
            self.assertEqual(read(rec, t, op, ax, "act-x", None, {c["param"]: None})[0], F)

    def test_the_reader_names_no_kind_and_a_branch_on_a_kinds_name_reds(self):
        kinds = set(dr.band(copy_().base)["kinds"])
        self.assertTrue(len(kinds) > 15)
        with open(SRC, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(kind_names_in(text, kinds), [])
        planted = text + '\n\ndef branch(inst):\n    if inst["check"] == "value_domain":\n        return None\n'
        self.assertEqual(kind_names_in(planted, kinds), ["value_domain"])
        self.assertNotIn("planning" + "/", text)          # the standing guard: a tool source cites a file by its name only


if __name__ == "__main__":
    unittest.main()
