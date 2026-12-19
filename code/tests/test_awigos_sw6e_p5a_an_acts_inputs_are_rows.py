# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (an act's inputs are rows: a qualifying input is the one detail of the action, laid by one function for the measure and the writer, read by the derivations' reader where its act carries it; the ceiling check read by the reader's levels over the architect's wiring rows). HOST ONLY: generated scratch rows, no guest, no boot.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P5A - AN ACT's INPUTS ARE ROWS, AND THE CEILING IS READ: tools/refound/lift.py (input_field, input_detail_text), tools/constitution/sw6e_comparison.py (lay_inputs, attach_inputs, lay), tools/constitution/one_writer.py (input_details), tools/constitution/derivation_reader.py (LPK, LIVE, ORD, joined, RawText),
tools/constitution/loop.py (check_values hands the actor), tools/refound/table_gen.py (b5e_read, the band). (plan text planning/exec/AWIG-SW6E-PART-5-A-PROGRAM-ACTS-THROUGH-THE-ONE-ENTRY-AN-ACTS-INPUTS-ARE-ROWS.md, section 3, sitting 1; archi's rows of the ceiling, draft 2; design/87 ADDENDUM 3 K1 and K2.)
THE MATH, NOT HAND CASES: (1) the plan of the kind ceiling is COMPILED FROM THE GENERATOR'S OWN MERGED ROWS (table_gen.b5b1_plan over the pack: the kept wiring form, archi's two check files and his ceiling file), so a row that the file changes is read here; the plan is run over generated rows (a fixed list of seeds, never the clock) and compared, act by act, with the old ceiling check written below from src/awigos/kernel/opdefs.py
(`_ceiling_check`, read, never run) and archi's mark [A3]: THE SIX FACTS (the holder is the acting actor where its parameter says so; a setting row counts only for its holder; a removing row removes the key whoever holds it; the request counts less the same key's prior value; a negative request is refused; no policy value means no bound).
(2) a qualifying input is the ONE DETAIL of the ACTION, a coordinate input the detail of its field, any other landing no detail: one function (lift.input_field), one fold (lift.input_detail_text) that the measure and the writer both call; a laid act reads back equal.
THE PLANTS (each is a change to a copy of the reading that the same check must refuse; the unturned copy is green): a re-grant of a region counted on top; an eviction that frees only the closer's own holder; another holder's grant that replaces this holder's size; the ordering turned (a request over the ceiling allowed); a holder with no budget row refused; a negative size allowed; the bound read from a retired rule; the acting actor not handed.
The binding read for tests/suite_classes.py is the reader's path: tools/constitution/derivation_reader.py."""
import inspect
import json
import os
import random
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import derivation_reader as dr, loop, one_writer as ow, sw6e_comparison as C   # noqa: E402
from tools.refound import lift as L, line_form as lf, table_gen as tg   # noqa: E402

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HOLDERS, REGIONS = ("web", "db"), ("r1", "r2", "r3")
B62 = lf.ALPHABET


def b62(n):
    neg, n = n < 0, abs(n)
    s = ""
    while True:
        s = B62[n % lf.BASE] + s
        n //= lf.BASE
        if n == 0:
            break
    return ("-" if neg else "") + s


def num(n):
    return dr.RawText(b62(n))


# ---------------------------------------------------------------- the plans, compiled from the generator's own rows
_PLANS = []


def plans():
    """{kind: plan} compiled by the reader from the merged rows of the band (the kept wiring form, archi's check files and the ceiling file) for the kinds ceiling and input_bound"""
    if _PLANS:
        return _PLANS[0]
    doc = json.load(open(PACK, encoding="utf-8"))
    data = tg.b5b1_plan(doc)["kept"]
    slots = {}
    for lv, w, ar, forms, closed, _m in data["SLOT"]:
        slots[(lv, w)] = {"linked": True, "arity": ["arity-" + ar], "forms": forms.split(), "values": [t for t in closed.split() if t != "-"]}
    kinds = {}
    for kind, _w, level, order, _c in data["LINK"]:
        if kind not in ("ceiling", "input_bound"):
            continue
        det = [(slot, value[len("check-key:"):] if form == "P" else value) for dk, dl, slot, form, value, _c in data["DETAIL"] if (dk, dl) == (kind, level)]          # the copy spells a check parameter without its interim prefix
        kinds.setdefault(kind, {"levels": [], "compose": False})["levels"].append((int(order), level, det))
    out = dr.compile_plans({"kinds": kinds, "slots": slots})
    _PLANS.append(out)
    return out


# ---------------------------------------------------------------- the old check, written from the paper (opdefs.py `_ceiling_check`, the six facts)
def model(rules, events, asked, actor):
    """-> True when the old check ALLOWS the asked grant (rules = [(key, value, retired)] in order; events = [("grant", holder, region, size) | ("evict", region)]; asked = (holder or None, region, size); no budget: unlimited; a negative request refused by the second row)."""
    holder = asked[0] if asked[0] is not None else actor          # R9: the default of the holder is the acting actor
    ceiling = None
    for key, value, retired in reversed(rules):
        if not retired and key == "budget:" + holder:
            ceiling = value
            break
    if asked[2] < 0:
        return False          # the CHECK row of the kind input_bound (archi's fact (5)): refused whether or not a budget is set
    if ceiling is None:
        return True
    agg = {}
    for e in events:
        if e[0] == "grant" and e[1] == holder:
            agg[e[2]] = e[3]
        elif e[0] == "evict":
            agg.pop(e[1], None)
    used = sum(agg.values())
    prior = agg.get(asked[1], 0)
    return not (used - prior + asked[2] > ceiling)


def run(rules, events, asked, actor):
    """-> True when the reader's plans (ceiling, input_bound) let the asked grant pass, by the rows below laid as ListSource rows, one detail a row; raises dr.Unread when a check is left unread"""
    rows, pos, retired = [], 0, []
    for i, (key, value, ret) in enumerate(rules):
        pos += 1
        rows.append((pos, "SYSTEM", "CREATE-RULE", "rule%d" % i, None, None))
        for nm, v in (("policy_key", key), ("value", num(value))):
            pos += 1
            rows.append((pos, "SYSTEM", "CREATE-RULE", "rule%d" % i, None, (nm, v)))
        if ret:
            retired.append("rule%d" % i)
    for rid in retired:          # [SW6E-P5C] [A4] (2): a rule is retired by the retiring act, a row of the record (it was a set held beside the source)
        pos += 1
        rows.append((pos, "SYSTEM", "RETIRE-RULE", rid, None, None))
    for e in events:
        pos += 1
        if e[0] == "grant":
            rows.append((pos, e[1], "MEM-GRANT", e[2], None, None))
            for nm, v in (("holder", e[1]), ("size", num(e[3]))):
                pos += 1
                rows.append((pos, e[1], "MEM-GRANT", e[2], None, (nm, v)))
        else:
            rows.append((pos, actor, "MEM-EVICT", e[1], None, None))
    src = dr.ListSource(rows, roles={"MEM-GRANT": {"region": {"object"}}, "MEM-EVICT": {"region": {"object"}}, "CREATE-RULE": {"rule_id": {"object"}}, "RETIRE-RULE": {"rule_id": {"object"}}}, rules=(),
                        declared={"CREATE-RULE": {"rule_id", "policy_key", "value"}, "RETIRE-RULE": {"rule_id"}, "MEM-GRANT": {"region", "holder", "size"}, "MEM-EVICT": {"region"}})
    at = pos + 10
    given = {"region": asked[1], "size": num(asked[2])}
    if asked[0] is not None:
        given["holder"] = asked[0]
    else:
        given["holder"] = actor          # R9: the operation's own default stands before any slot is filled
    getin = lambda n: given.get(n, dr.ABSENT)
    insts = {"ceiling": {"check": "ceiling", "rows": {"policy_key_prefix": ["budget:"], "holder_param": ["holder"], "aggregate_action": ["MEM-GRANT"], "holder_field": ["holder"], "key_param": ["region"], "aggregate_field": ["size"], "removal_action": ["MEM-EVICT"], "amount_param": ["size"], "cite": ["MEM-LAW-BUDGET"]}},
             "input_bound": {"check": "input_bound", "rows": {"param": ["size"], "operator": ["at-least"], "threshold": ["0"]}}}          # the row as the band lays it: archi's size >= 0, the operator spelled as its word (table_gen.B5E_OPERATOR_WORDS): the band births no name with an angle bracket
    for kind in ("ceiling", "input_bound"):
        plan = plans()[kind]
        assert isinstance(plan, list), "the kind %s is unread: %s" % (kind, plan)
        c = dr._Ctx(src, at, "MEM-GRANT", insts[kind], getin, actor, None)
        verdict = None
        for level, d in plan:
            dr._level(level, d, c)
            if c.verdict is not None:
                verdict = c.verdict
                break
        if verdict is None:
            raise dr.Unread("no level of the composition ends in a verdict")
        if verdict == dr.FAILS:
            return False
    return True


def cases(seed, n):
    rng = random.Random(seed)
    for _ in range(n):
        rules = []
        for _r in range(rng.randrange(0, 4)):
            rules.append(("budget:" + rng.choice(HOLDERS), rng.randrange(0, 12), rng.random() < 0.25))
        events = []
        for _e in range(rng.randrange(0, 6)):
            if rng.random() < 0.7:
                events.append(("grant", rng.choice(HOLDERS), rng.choice(REGIONS), rng.randrange(0, 8)))
            else:
                events.append(("evict", rng.choice(REGIONS)))
        asked = (rng.choice(HOLDERS + (None,)), rng.choice(REGIONS), rng.randrange(-2, 9))
        yield rules, events, asked, rng.choice(HOLDERS)


def check_reader_equals_old_check(seeds=range(1, 9), n=60):
    bad = []
    total = 0
    for seed in seeds:
        for rules, events, asked, actor in cases(seed, n):
            total += 1
            got = run(rules, events, asked, actor)
            want = model(rules, events, asked, actor)
            if got != want:
                bad.append((rules, events, asked, actor, got, want))
    assert not bad, "the reading differs from the old check on %d of %d acts, first: %r" % (len(bad), total, bad[0])
    return total


# the cases the old check's own recorded worlds hold (test_ceiling_check w1 to w8), named
NAMED = [
    ([("budget:web", 100, False)], [("grant", "web", "r1", 100)], ("db", "r2", 100), "web", True),          # another holder with no budget is unlimited
    ([("budget:web", 100, False)], [("grant", "web", "r1", 100), ("evict", "r1")], ("web", "r2", 100), "web", True),          # an eviction frees the region
    ([("budget:web", 100, False)], [("grant", "web", "r1", 100)], ("web", "r2", 1), "web", False),          # over the ceiling
    ([("budget:web", 100, False)], [("grant", "web", "r1", 60), ("grant", "web", "r1", 40)], ("web", "r2", 60), "web", True),          # a re-grant replaces
    ([("budget:web", 100, False)], [("grant", "web", "r1", 100)], (None, "r2", 1), "web", False),          # the holder defaults to the acting actor
    ([], [], ("web", "r1", 10 ** 6), "web", True),          # no policy value: no bound
    ([("budget:web", 100, False)], [], ("web", "r1", -1), "web", False),          # a negative request
]


def check_named_cases():
    for rules, events, asked, actor, want in NAMED:
        assert model(rules, events, asked, actor) == want
        assert run(rules, events, asked, actor) == want, (rules, events, asked, actor, want)


# ---------------------------------------------------------------- plants: each turns a copy of the reading; the same check must refuse it
class Plant(object):
    def __init__(self, what):
        self.what, self.saved = what, {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        for (obj, name), v in self.saved.items():
            setattr(obj, name, v)

    def turn(self, obj, name, fn):
        self.saved[(obj, name)] = getattr(obj, name)
        setattr(obj, name, fn)


def red(plant_fn):
    """-> True when the plant makes the check refuse (red): the check function raises"""
    with Plant("") as p:
        plant_fn(p)
        try:
            check_reader_equals_old_check(range(1, 4), 40)
            check_named_cases()
        except (AssertionError, dr.Unread, KeyError, TypeError):
            return True
    return False


def plant_on_top(p):
    real = dr.live_values
    p.turn(dr, "live_values", lambda *a, **k: _on_top(real, *a, **k))


def _on_top(real, *a, **k):
    asked = a[8] if len(a) > 8 else k.get("asked")
    base = real(*a[:8], asked=None)
    if asked is not None:
        base[("__top__",) + tuple(asked[0])] = asked[1]          # the asked value is added beside the key's own prior value, never replacing it
    return base


def plant_closer_only(p):
    real = dr.live_values

    def fn(source, at, open_action, close_action, key_fields, scope_field=None, scope_value=None, value_field=None, asked=None):
        out = real(source, at, open_action, None, key_fields, scope_field, scope_value, value_field, asked)          # no close row is read: an eviction frees nothing
        return out
    p.turn(dr, "live_values", fn)


def plant_no_scope(p):
    real = dr.live_values
    p.turn(dr, "live_values", lambda source, at, oa, ca, kf, scope_field=None, scope_value=None, value_field=None, asked=None: real(source, at, oa, ca, kf, None, None, value_field, asked))


def plant_ordering_turned(p):
    real = dr.ordering
    p.turn(dr, "ordering", lambda value, op, bound: real(value, "<=" if op == ">" else op, bound))


def plant_unbound_refused(p):
    real = dr._level

    def fn(level, d, c):
        real(level, d, c)
        if level == "LPK" and c.verdict == dr.PASSES:
            c.verdict = dr.FAILS
    p.turn(dr, "_level", fn)


def plant_negative_allowed(p):
    real = dr.ordering
    p.turn(dr, "ordering", lambda value, op, bound: True if op == ">=" else real(value, op, bound))          # the negative-request row (size at-least 0) never refuses


def plant_retired_read(p):
    real = dr.Source.rule_ops
    p.turn(dr.Source, "rule_ops", lambda self, at: [op for op in real(self, at) if op != dr.RETIRE_ACT])          # [SW6E-P5C] the retiring act's rows end no rule: the bound is read from a rule that was retired


def plant_actor_not_handed(p):
    real = dr._Ctx.__init__

    def fn(self, source, at, op, inst, getin, actor, rules_rows):
        real(self, source, at, op, inst, lambda n: dr.ABSENT if n == "holder" else getin(n), actor, rules_rows)
    p.turn(dr._Ctx, "__init__", fn)


PLANTS = (("a re-grant counted on top", plant_on_top), ("an eviction that frees nothing", plant_closer_only), ("another holder's grant replaces this holder's size", plant_no_scope), ("a request over the ceiling allowed", plant_ordering_turned),
          ("a holder with no budget refused", plant_unbound_refused), ("a negative size allowed", plant_negative_allowed), ("the bound read from a retired rule", plant_retired_read), ("the holder not found", plant_actor_not_handed))


# ---------------------------------------------------------------- the inputs are rows
DEFS = {"OP-K": {"params": {"obj": "required", "q": "required", "w": "optional", "t": "optional"}}}
LAND = {"OP-K": {"obj": ["object"], "q": ["content", "payload"], "w": ["detail"], "t": ["occurrence-time"], "h": ["content"]}}
NAMES = ["CREATE-INFO", "OP-K", "owner", "obj", "q", "w", "t", "h", "thing1", "thing2", "yes", "no"]


def table():
    C._load()
    return lf.NameTable(dict((n, i + 1) for i, n in enumerate(NAMES)), {}, [], [])


class Rows(unittest.TestCase):
    def setUp(self):
        C._load()
        self.saved = dict((k, C.S[k]) for k in ("defs", "landings:p5a-test") if k in C.S)
        C.S["defs"] = DEFS
        C.S["landings:p5a-test"] = LAND
        self.tab = table()
        self.copy = types.SimpleNamespace(dir="p5a-test", lines=[], table=self.tab)

    def tearDown(self):
        for k in ("defs", "landings:p5a-test"):
            C.S.pop(k, None)
        C.S.update(self.saved)

    def lay(self, params, **kw):
        return C.lay_inputs("OP-K", params, "owner", "thing1", "thing2", self.tab, 100, copy=self.copy, **kw)

    def test_one_function_says_where_an_input_stands(self):
        self.assertEqual(L.input_field(["content", "payload"]), "action")
        self.assertEqual(L.input_field(["detail"]), "action")
        self.assertEqual(L.input_field(["object", "payload"]), "object")
        self.assertEqual(L.input_field(["target"]), "target")
        self.assertIsNone(L.input_field(["occurrence-time"]))
        self.assertIsNone(L.input_field(["kind"]))
        self.assertIsNone(L.input_field([]))

    def test_a_qualifying_input_is_the_detail_of_the_action_and_none_is_listed_as_content(self):
        r = self.lay({"obj": "thing1", "q": 7, "w": "thing2", "t": 3})
        fields = dict((k, f) for k, f, _t, _v in r["laid"])
        self.assertEqual(fields, {"obj": "object", "q": "action", "w": "action"})
        self.assertTrue(r["readback"]["ok"], r["readback"]["defects"])
        self.assertEqual([k for k, w in r["listed"]], ["t"], "the occurrence time is no detail: it stays listed, with its cause")
        self.assertFalse([1 for _k, w in r["listed"] if "content" in w and "no act field" in w], "no input is listed as a content that stays")
        q = next(t for k, _f, t, _v in r["laid"] if k == "q")
        self.assertEqual(q, lf.id_text(self.tab.births["q"]) + "-" + L.base62_number(7), "the value is the chain's fold: the number in base62")
        details = [(f, x.extra) for row in r["rows"] for f in ("action", "object", "target") for x in [row.get(f)] if isinstance(x, lf.Detailed)]
        self.assertEqual(len(details), 3)
        self.assertTrue(all(sum(isinstance(row.get(f), lf.Detailed) for f in lf.COLUMNS) <= 1 for row in r["rows"]), "a row carries one detail")

    def test_a_defaulted_name_takes_the_old_rows_payload_and_a_name_with_no_row_is_not_laid(self):
        r = self.lay({"obj": "thing1", "q": 1}, payload={"h": 9})
        self.assertIn("h", [k for k, _f, _t, _v in r["laid"]])
        r2 = self.lay({"obj": "thing1", "q": 1})
        self.assertNotIn("h", [k for k, _f, _t, _v in r2["laid"]])

    def test_the_measure_and_the_writer_call_the_one_fold(self):
        src = inspect.getsource(C.lay_inputs) + inspect.getsource(C.lay_input_rows)
        self.assertIn("L.input_detail_text", src)
        self.assertIn("L.input_field", inspect.getsource(C.lay_inputs))
        w = inspect.getsource(ow.Writer.input_details)
        self.assertIn("chain.input_detail_text", w)          # the writer calls the fold that its entry hands in: the chain's lift (EN-1: the writer imports no chain tool)
        self.assertIn("chain.input_field", w)
        self.assertNotIn("import lift", inspect.getsource(ow))
        fold = inspect.getsource(L.input_detail_text)
        for must in ("value_pieces(", "DETAIL_JOIN", "Ref(", "ref_id("):
            self.assertIn(must, fold)
        for never in ("ALPHABET", "% BASE", "//"):
            self.assertNotIn(never, src + w)

    def test_the_writer_lays_the_told_inputs_by_the_records_own_declare_rows(self):
        tab = table()
        inputs = {"obj": {"landings": ["object"], "optional": False, "default": False}, "q": {"landings": ["content"], "optional": False, "default": False}, "t": {"landings": ["occurrence-time"], "optional": True, "default": False}, "m": {"landings": ["made"], "optional": False, "default": False}}
        rec = types.SimpleNamespace(lines=[], table=tab, inputs_at=lambda op, at: (inputs, frozenset()))
        w = ow.Writer(rec)
        got = w.input_details("OP-K", {"obj": "thing1", "q": 5, "t": 4}, 100, L)
        self.assertEqual([f for f, _t in got], ["object", "action"], "the occurrence time is no detail; the order is the declaration's")
        with self.assertRaises(ow.WriteRefused) as cm:
            w.input_details("OP-K", {"zzz": 1}, 100, L)
        self.assertEqual(cm.exception.check, "form:undeclared-input")
        with self.assertRaises(ow.WriteRefused) as cm:
            w.input_details("OP-K", {"m": 1}, 100, L)
        self.assertEqual(cm.exception.check, "form:made-told")
        with self.assertRaises(ow.WriterFault):
            w.input_details("OP-K", {"q": 5}, 100, None)

    def test_the_readers_read_a_detail_that_stands_on_the_action_and_the_number_it_holds(self):
        tab = table()
        row = lf.encode_row({"actor": "owner", "action": lf.Detailed("OP-K", lf.id_text(tab.births["q"]) + "-" + L.base62_number(70)), "object": "thing1", "target": "thing1", "rule_cited": "owner"}, tab, [C.sc.TIME] * 3)
        rec = types.SimpleNamespace(lines=[row], table=tab, id_name=lambda t: next((n for n, p in tab.births.items() if lf.id_text(p) == t), None))
        actor, act, o, t, d = dr._row_parts(rec, 1)
        self.assertEqual((actor, act, o, t), ("owner", "OP-K", "thing1", "thing1"))
        self.assertEqual(d[0], "q")
        self.assertEqual(dr.number_of(d[1]), 70)
        self.assertIsNone(dr.number_of("thing2"), "a thing's name is never a number")
        self.assertEqual(dr.number_of(dr.RawText("-1c")), -100)

    def test_check_values_hands_the_acting_actor_to_the_derivations_reader(self):
        src = inspect.getsource(loop.check_values)
        self.assertIn("dr.read_axes(record, op, obj, at, tgt, details, actor,", src)
        self.assertNotIn("details, None, None, why", src)


class LiveAct(unittest.TestCase):
    """THE WRITER'S LAY OF A LIVE ACT over the copy of the tree (the found copy, or the one that AWIG_SHELL_COPY names): the told inputs are rows, one detail a row, by the declare-input rows of the record and the fold that the entry hands in; the ask is handed them; the record reads them back as the act's fields"""

    def test_a_live_act_is_written_with_its_inputs_as_rows(self):
        from tools.probe import stick_copy
        from tools.constitution import scenarios as scn
        lines, names = scn.read_copy(stick_copy.copy_path())
        rec = loop.Record(lines, scn.copy_table(names, lines), axis_ids=True)
        w = ow.Writer(rec)
        seen = []

        def ask(r, t, at):
            seen.append(list(t.get("details") or []))
            return {"verdict": "ALLOW", "cite": "GRANT/MEM-GRANT/system", "by": "membership", "at": at, "axes": [], "read": [], "detail": ""}
        told = {"actor": "SYSTEM", "operation": "MEM-GRANT", "object": "owner", "target": "owner", "rows": [], "line": len(rec.lines) + 1, "form": None}
        out = w.write_system(told, ask, inputs={"region": "owner", "size": 4096}, chain=L)
        self.assertEqual(out.verdict["verdict"], "ALLOW")
        self.assertIsNone(out.refusal)
        self.assertEqual(len(seen), 1, "asked once")
        self.assertEqual([f for f, _t in seen[0]], ["object", "action", "action", "action"], "the details of the act as its rows will hold them: region (a coordinate), size, and the two defaulted names, holder and prot")
        rows = [lf.decode_line(x, w.rec.table)[0] for x in out.made]
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(sum(isinstance(r.get(f), lf.Detailed) for f in lf.COLUMNS) == 1 for r in rows), "a row carries one detail")
        pl = lambda v: v.value if isinstance(v, lf.Detailed) else v
        self.assertEqual(len(set((r["actor"], pl(r["action"]), pl(r["object"])) for r in rows)), 1, "one act: the rows restate it")
        parts = dr._row_parts(w.rec, len(w.rec.lines) - 2)
        self.assertEqual(parts[4][0], "size")
        self.assertEqual(dr.number_of(parts[4][1]), 4096, "the number reads back from the row the writer wrote")
        with self.assertRaises(ow.WriteRefused):
            ow.Writer(rec).write_system(dict(told, line=len(rec.lines) + 1), ask, inputs={"nothing": 1}, chain=L)


class Ceiling(unittest.TestCase):
    def test_the_generators_rows_compile_the_two_kinds(self):
        p = plans()
        self.assertIsInstance(p["ceiling"], list, p["ceiling"])
        self.assertIsInstance(p["input_bound"], list, p["input_bound"])
        self.assertEqual([lv for lv, _d in p["ceiling"]], ["LPK", "LIVE", "ORD"], "the kind ceiling in three levels (archi :13480 (2))")

    def test_the_file_is_read_by_its_hash_and_a_changed_text_is_refused(self):
        doc = json.load(open(PACK, encoding="utf-8"))
        got = tg.b5e_read(doc)
        self.assertEqual(len(got["CHECK"]), 1)
        self.assertNotIn("<field>", " ".join(r[4] for r in got["SLOT"]), "no closed list holds an angle-bracket name")
        self.assertIn("payload-field", " ".join(r[4] for r in got["SLOT"]), "the kept form's own token stands in its place")
        with self.assertRaises(tg.Refusal):
            tg.b5c_read(doc, rows_file=tg.B5E_ROWS_FILE, rows_sha="0" * 64, tags=tg.B5E_TAGS)

    def test_the_link_to_the_count_is_dropped_and_the_token_that_is_no_name_is_named(self):
        plan = tg.b5b1_plan(json.load(open(PACK, encoding="utf-8")))
        self.assertNotIn(("ceiling", "uses", "CNT"), [(k, w, lv) for k, w, lv, _o, _c in plan["kept"]["LINK"]])
        self.assertEqual(tg.B5E_OPERATOR_WORDS, dict((k, w) for w, k in dr.OPERATOR_WORDS.items()), "the generator and the reader spell the six operators alike")
        self.assertEqual(tg.B5E_DROPPED_TOKENS, [], "no token of a closed list is dropped")
        self.assertEqual([n for n in (l["tmpl"].get("object") for l in plan["lines"] if l["kind"] == "B5B1-BIRTH") if isinstance(n, str) and any(c in n for c in "<>!=")], [], "the band births no name with an operator mark (rr1e cannot read one)")
        self.assertEqual(plan["counts"]["B5C-INSTANCE"], 9, "the MEM-GRANT negative-request row is one more instance of input_bound")

    def test_the_reading_equals_the_old_check_over_random_acts(self):
        self.assertGreaterEqual(check_reader_equals_old_check(), 400)

    def test_the_old_checks_own_cases(self):
        check_named_cases()

    def test_each_plant_is_refused(self):
        check_reader_equals_old_check(range(1, 4), 40)
        check_named_cases()          # the unturned reading is green
        for what, fn in PLANTS:
            self.assertTrue(red(fn), "the plant is not refused: " + what)

    def test_an_absent_holder_value_is_refused_by_the_kinds_own_answer(self):
        rules, events = [("budget:web", 10, False)], []
        src = dr.ListSource([(1, "SYSTEM", "CREATE-RULE", "rule0", None, None), (2, "SYSTEM", "CREATE-RULE", "rule0", None, ("policy_key", "budget:web")), (3, "SYSTEM", "CREATE-RULE", "rule0", None, ("value", num(10)))], declared=None)
        inst = {"check": "ceiling", "rows": {"policy_key_prefix": ["budget:"], "holder_param": ["holder"], "aggregate_action": ["MEM-GRANT"], "holder_field": ["holder"], "key_param": ["region"], "aggregate_field": ["size"], "removal_action": ["MEM-EVICT"], "amount_param": ["size"]}}
        c = dr._Ctx(src, 50, "MEM-GRANT", inst, lambda n: dr.ABSENT, None, None)
        plan = plans()["ceiling"]
        lv, d = plan[0]
        dr._level(lv, d, c)
        self.assertEqual(c.verdict, dr.FAILS, "an act with no value for its holder is refused here (the old code read the key budget:None and passed: archi's closed point)")


if __name__ == "__main__":
    unittest.main()
