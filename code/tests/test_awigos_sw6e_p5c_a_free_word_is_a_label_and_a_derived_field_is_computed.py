# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a word that an act's input carries and no birth row holds is born as a label before the act's row and laid as the input's one detail; a field that a row's operation derives is computed by the one reader from the row's inputs and the operation's own derivation rows at the read; the rules in force are the record's own reading of the rows of rule-making operations less the retired; a bound whose rows cannot be read leaves the ceiling UNREAD)
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P5C - A FREE WORD IS A LABEL (archi's R22, board :13579) AND A DERIVED FIELD IS COMPUTED AT THE READ (archi's mark [A4], board :13557, :13558): tools/refound/lift.py (free_words), tools/constitution/sw6e_comparison.py (lay, lay_inputs, inputs_entry, ask), tools/constitution/one_writer.py (input_details, write_system),
tools/constitution/loop.py (Placed names the act's own births, decide hands the readers that reading), tools/constitution/derivation_reader.py (rules_in_force, derived_field, the levels LPK and SEL). (plan text planning/exec/AWIG-SW6E-PART-5-A-PROGRAM-ACTS-THROUGH-THE-ONE-ENTRY-AN-ACTS-INPUTS-ARE-ROWS.md, sha256 12ae98ab..., its mark [A4]).
THE ACCEPTANCE, each one a check with its plant (a change that the same check must refuse; the unturned tool is green):
(R22) an input that qualifies the act and whose value is a word with no birth row is laid as a text born as a label before its first use, by ONE function (lift.free_words): a born word, a coordinate input, a hash, a name with a forbidden mark and the kind-prefixed spelling of a born thing are none; in the kept tool's own world a reference that names nothing is REFUSED at its use (the lost refusal of c560) and a reference to a born thing is ALLOWED (c557); the words of the asked act are read as the words they are (a holder 'web' finds the budget of 'web');
the live writer writes the label's birth row before the act's row.
([A4]) (1) a field that a row's operation derives is COMPUTED from the row's inputs and the operation's derivation rows (a copy of an input, a template with its placeholders filled), never laid a second time and never typed; (2) the rules in force are the record's own reading of the rows of the operations that make a rule, less the retired (the latest row of a rule_id stands); (3) THE CLOSED SIDE: a bound whose rows cannot be read leaves the ceiling UNREAD (a grant is refused by the unread check) and is never answered as 'no bound';
(4) THE PLANT OF [A4]: a holder whose budget row stands and whose grant goes over it ALLOWED reds, in the kept tool's own world (a budget by AMEND-BUDGET, whose derivation rows the chain's record holds as a blob and a held row, is UNREAD there) and in the reader's own world (the derivation rows readable: the bound is read and the grant over it is refused).
Also checked: the reading equals the old check's model over random budgets set by AMEND-BUDGET; a template that names an input the act lacks is unread; a template whose text the record does not hold is unread.
The binding read for tests/suite_classes.py is the reader's path: tools/constitution/derivation_reader.py."""
import os
import random
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
from tools.constitution import derivation_reader as dr, loop, one_writer as ow, sw6e_comparison as C   # noqa: E402
from tools.refound import lift as L, line_form as lf   # noqa: E402
from tools.probe import stick_copy   # noqa: E402
import test_awigos_sw6e_p5a_an_acts_inputs_are_rows as P5A   # noqa: E402

STATE = {}
AT = 100


# ---------------------------------------------------------------- a plant is a change to the tool that the same check must refuse
class Plant(object):
    def __init__(self):
        self.saved = {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        for (obj, name), v in self.saved.items():
            setattr(obj, name, v)

    def turn(self, obj, name, fn):
        self.saved[(obj, name)] = getattr(obj, name)
        setattr(obj, name, fn)


def red(check, plant):
    """-> True when the check refuses (raises) with the plant turned"""
    with Plant() as p:
        plant(p)
        try:
            check()
        except (AssertionError, dr.Unread, Exception):
            return True
    return False


# ---------------------------------------------------------------- R22: the one function
def table():
    C._load()
    return lf.NameTable(dict((n, i + 1) for i, n in enumerate(["CREATE-INFO", "OP-A", "owner", "a", "c", "thing1", "CREATE-X", "yes", "no"])), {}, [], [])


def check_free_words():
    t = table()
    got = L.free_words(t, [("a", "object", "ghost"), ("c", "action", "ghost2"), ("c", "action", "ghost2"), ("c", "action", "thing1"), ("c", "action", "op:CREATE-X"), ("c", "action", "sha256:" + "0" * 64), ("c", "action", "two words"), ("c", "action", 7), ("c", "action", "z")])
    assert got == ["ghost2", "z"], got          # a coordinate input (the object), a born word, the prefixed spelling of a born thing, a hash, a name with a forbidden mark and a number need no label; each word is one label


def check_lay_names_the_label():
    """lay_inputs over a made-up table: the input of a word with no birth row is laid, its detail names the label by the id it has at the line after the act's scaffold births, the read-back holds"""
    C._load()
    defs, land = {"OP-A": {"params": {"c": "optional", "a": "required"}}}, {"OP-A": {"a": ["object"], "c": ["content", "payload"]}}
    copy = types.SimpleNamespace(dir="p5c-test", lines=[], table=table())
    C.S["defs"], C.S["landings:p5c-test"] = defs, land
    try:
        r = C.lay_inputs("OP-A", {"a": "thing1", "c": "ghost"}, "owner", "thing1", "thing1", table(), AT, copy=copy, label_from=AT + 2)
    finally:
        C.S.pop("defs", None)
        C.S.pop("landings:p5c-test", None)
    assert r["labels"] == ["ghost"], r["labels"]
    assert sorted(k for k, *_ in r["laid"]) == ["a", "c"], r["laid"]
    assert r["listed"] == [], r["listed"]
    assert r["readback"]["ok"], r["readback"]["defects"]
    want = table().supplemented({"ghost": AT + 2}).id_of("ghost")
    assert any(x["action"].extra.endswith("-" + want) for x in r["rows"] if isinstance(x["action"], lf.Detailed)), (r["rows"], want)


# ---------------------------------------------------------------- the kept tool's own world
def kept():
    if "k" not in STATE:
        d = tempfile.mkdtemp(prefix="p5c")
        C.configure({"out": d, "copy": stick_copy.copy_path(), "recorded": d, "combined": d, "work": d})
        C._load()
        C.S.pop("copy", None)
        C.copy_state(boot=False)
        STATE["k"] = C.S["BASE"]["I"]
    return STATE["k"]


def row(op, actor, obj, params, payload=None):
    r = {"actor": actor, "action": op, "object": obj, "target": obj}
    ins = C.input_list(op, params, payload)
    if ins:
        r[C.INPUTS_KEY] = ins
    return r


def world(earlier):
    base = kept()
    rec, lines, table_, _births, _first, _skipped, _mp = C.lay(base["lines"], base["table"], C.S["copy"].maker, [row(*e) for e in earlier], record=base["record"])
    return {"record": rec, "lines": lines, "table": table_, "at": len(lines) + 1}


def ask(bd, op, actor, obj, params, payload=None):
    """the act asked as the measure asks it: its inputs laid (labels born as its own rows), the decider asked at the next line"""
    act = {"actor": actor, "operation": op, "object": obj, "target": obj}
    r = C.lay_inputs(op, params, actor, obj, obj, bd["table"], bd["at"], label_from=bd["at"], payload=payload)
    return C.ask(bd, act, [], [], details=[(f, t) for _k, f, t, _v in r["laid"]], labels=r["labels"])


def grant(bd, size, holder="web", region="r1"):
    return ask(bd, "MEM-GRANT", "SYSTEM", region, {"region": region, "holder": holder, "size": size})


def rule(key, value, rid="rule-b1"):
    return ("CREATE-RULE", "SYSTEM", rid, {"rule_id": rid, "policy_key": key, "value": value})


def check_dangling_reference_is_refused_and_a_born_one_allowed():
    v = ask(world([("DICT-ENTRY", "owner", "frob", {"term": "frob", "entity_kind": "action"}, {"definition_ref": "op:NO-SUCH-OP"})]), "USE-TERM", "alice", "frob", {"term": "frob", "entity_kind": "action"})
    assert (v["verdict"], v["cite"], v["by"]) == ("REFUSE", "CAP-IS-LAW", "check"), v          # c560: the reference that names nothing is refused at its use
    v = ask(world([("DICT-ENTRY", "owner", "mkinfo", {"term": "mkinfo", "entity_kind": "action"}, {"definition_ref": "op:CREATE-INFO"})]), "USE-TERM", "alice", "mkinfo", {"term": "mkinfo", "entity_kind": "action"})
    assert v["verdict"] == "ALLOW", v          # c557: the reference to a born thing stands


def check_a_budget_rule_is_read_over_the_asked_words():
    """the budget by a rule that bears the key (CREATE-RULE: its key and value are words and numbers that the lay births and lays): the asked grant's holder is a free word, a label of the act's own rows, read as the word it is"""
    assert grant(world([]), 150)["verdict"] == "ALLOW", "no rule bears the key: no bound, the reading of the rules stands"
    bd = world([rule("budget:web", 100)])
    over, under = grant(bd, 150), grant(bd, 50)
    assert (over["verdict"], over["cite"]) == ("REFUSE", "MEM-LAW-BUDGET"), over
    assert under["verdict"] == "ALLOW", under
    assert grant(bd, 150, holder="db")["verdict"] == "ALLOW", "the rule bounds its own holder only"
    bd = world([rule("budget:web", 100), ("RETIRE-RULE", "owner", "rule-b1", {"rule_id": "rule-b1", "scope": "x"})])
    assert grant(bd, 150)["verdict"] == "ALLOW", "a retired rule bounds nothing"
    bd = world([rule("budget:web", 100), rule("budget:web", 200)])
    assert grant(bd, 150)["verdict"] == "ALLOW", "the latest row of a rule_id stands"


def check_a_budget_by_amend_budget_is_unread_in_the_chains_record():
    """AMEND-BUDGET derives policy_key and rule_id by templates that the chain's record holds as blobs (their text is no row of the record) and value as a copy that the lay holds: the bound's rows cannot be read: the ceiling is UNREAD and no grant is ALLOWED, over the budget or under it"""
    bd = world([("AMEND-BUDGET", "SYSTEM", "web", {"holder": "web", "ceiling": 100})])
    v = grant(bd, 150)
    # NOTE[SW6E-P5E] RE-CUT: this pin held the state of the chain's record before the templates were laid as labels (every grant refused by form:check-unread, over the budget or under it). The property it guarded is the closed side:
    # a grant over a standing budget is NEVER allowed. It stands for both records: a record that holds the templates as blobs reads the bound UNREAD (the form's refusal), a record that lays them as labels reads it (the check's own law).
    # The readable case (the grant under the budget allowed, the copy of the ceiling, the two named acts, the random budgets) is guarded by tests/test_awigos_sw6e_p5e_a_label_named_template_is_read.py in the chain's own record.
    assert v["verdict"] == "REFUSE" and v["cite"] in ("form:check-unread", "MEM-LAW-BUDGET"), v
    assert grant(world([]), 150)["verdict"] == "ALLOW", "with no budget row anywhere the reading of the rules stands and finds no rule of the key"


# ---------------------------------------------------------------- the reader's own world: the derivation rows readable
def amend_world(budgets, events, texts=None, copy_row=True, tpl=("budget:{holder}", "law:mem-budget:{holder}")):
    rows, pos = [], 0

    def add(*r):
        nonlocal pos
        pos += 1
        rows.append((pos,) + r)
    add("PC", "CREATE-OP", "AMEND-BUDGET", None, ("definition.payload_derive.policy_key.tpl", tpl[0]))
    add("PC", "CREATE-OP", "AMEND-BUDGET", None, ("definition.payload_derive.rule_id.tpl", tpl[1]))
    if copy_row:
        add("PC", "CREATE-RELATIONSHIP", "AMEND-BUDGET", "ceiling", ("copied_to", "value"))
    for holder, ceiling in budgets:
        add("SYSTEM", "AMEND-BUDGET", holder, None, None)
        add("SYSTEM", "AMEND-BUDGET", holder, None, ("ceiling", P5A.num(ceiling)))
    for e in events:
        if e[0] == "grant":
            add(e[1], "MEM-GRANT", e[2], None, None)
            add(e[1], "MEM-GRANT", e[2], None, ("holder", e[1]))
            add(e[1], "MEM-GRANT", e[2], None, ("size", P5A.num(e[3])))
        else:
            add("SYSTEM", "MEM-EVICT", e[1], None, None)
    roles = {"MEM-GRANT": {"region": {"object"}}, "MEM-EVICT": {"region": {"object"}}, "AMEND-BUDGET": {"holder": {"object"}}}
    declared = {"AMEND-BUDGET": {"holder", "ceiling"}, "MEM-GRANT": {"region", "holder", "size"}, "MEM-EVICT": {"region"}}
    return dr.ListSource(rows, roles=roles, rules=(), declared=declared, texts=texts), pos


def run_amend(budgets, events, asked, actor, **kw):
    """-> True when the reader's ceiling lets the asked grant pass over a world whose budgets are rows of AMEND-BUDGET (the bound read from its derived fields); raises dr.Unread where the reading does not stand"""
    src, pos = amend_world(budgets, events, **kw)
    given = {"region": asked[1], "size": P5A.num(asked[2]), "holder": asked[0] if asked[0] is not None else actor}
    c = dr._Ctx(src, pos + 10, "MEM-GRANT", {"check": "ceiling", "rows": {"policy_key_prefix": ["budget:"], "holder_param": ["holder"], "aggregate_action": ["MEM-GRANT"], "holder_field": ["holder"], "key_param": ["region"], "aggregate_field": ["size"], "removal_action": ["MEM-EVICT"], "amount_param": ["size"], "cite": ["MEM-LAW-BUDGET"]}},
                lambda n: given.get(n, dr.ABSENT), actor, None)
    for level, d in P5A.plans()["ceiling"]:
        dr._level(level, d, c)
        if c.verdict is not None:
            return c.verdict == dr.PASSES
    raise dr.Unread("no level of the composition ends in a verdict")


def check_reading_equals_the_old_check_over_random_budgets():
    rng = random.Random(5)
    n = 0
    for _ in range(300):
        holders = ("web", "db")
        budgets = [(rng.choice(holders), rng.randint(1, 30)) for _ in range(rng.randint(0, 3))]
        events = []
        for _ in range(rng.randint(0, 4)):
            events.append(("grant", rng.choice(holders), rng.choice(("r1", "r2", "r3")), rng.randint(0, 12)) if rng.random() < 0.7 else ("evict", rng.choice(("r1", "r2", "r3"))))
        asked = (rng.choice(holders), rng.choice(("r1", "r2", "r3")), rng.randint(0, 14))
        want = P5A.model([("budget:" + h, v, False) for h, v in budgets], events, asked, "web")
        got = run_amend(budgets, events, asked, "web")
        assert got == want, (budgets, events, asked, got, want)
        n += 1
    return n


def check_a_bound_that_cannot_be_read_is_unread():
    """(3) the closed side: no text for a template, a template that names an input the act lacks, and a copy that is absent each leave the ceiling unread, never 'no bound'"""
    for kw in ({"texts": {}, "tpl": ("blob:aa", "blob:bb")}, {"tpl": ("budget:{nobody}", "law:{holder}")}):
        try:
            run_amend([("web", 10)], [], ("web", "r1", 50), "web", **kw)
        except dr.Unread:
            continue
        raise AssertionError("an unreadable bound was answered: %r" % (kw,))
    try:
        got = run_amend([("web", 10)], [], ("web", "r1", 50), "web", copy_row=False)
    except dr.Unread:
        return
    assert got is False, "a bound with no copy row read as 'no bound': the grant over the budget passed"


def check_the_bound_by_amend_budget_is_read_and_a_grant_over_it_is_refused():
    assert run_amend([("web", 100)], [], ("web", "r1", 150), "web") is False
    assert run_amend([("web", 100)], [], ("web", "r1", 50), "web") is True
    assert run_amend([("web", 100), ("web", 200)], [], ("web", "r1", 150), "web") is True, "a later AMEND-BUDGET of the holder replaces the bound (its rule_id is the same)"
    assert run_amend([("web", 100)], [], ("db", "r1", 150), "db") is True, "the budget of web bounds web only"


# ---------------------------------------------------------------- the live writer
def check_the_writer_births_the_label_before_the_act():
    base = stick_copy.copy_path()
    from tools.constitution import scenarios as scn
    lines, names = scn.read_copy(base)
    rec = scn.Copy(base).base
    w = ow.Writer(rec)
    seen = []

    def ask_(rec_, told, at):
        seen.append((list(told.get("rows") or ()), list(told.get("details") or ())))
        return {"verdict": "ALLOW", "cite": "GRANT/MEM-GRANT/system", "by": "membership", "at": at, "axes": [], "read": [], "detail": ""}
    told = {"actor": "SYSTEM", "operation": "MEM-GRANT", "object": "owner", "target": "owner", "rows": [], "line": len(rec.lines) + 1, "form": None}
    out = w.write_system(told, ask_, inputs={"region": "owner", "size": 4096, "holder": "a-free-word"}, chain=L)
    assert out.verdict["verdict"] == "ALLOW" and out.refusal is None, out.refusal
    assert seen and [r["action"] for r in seen[0][0]] == [ow.CREATE_INFO] and seen[0][0][0]["object"] == "a-free-word", seen
    first = lf.decode_line(out.made[0], w.rec.table)[0]
    assert (first["action"], first["object"]) == (ow.CREATE_INFO, "a-free-word"), first          # the label's birth row is the first row written
    at = out.at
    assert w.rec.table.births["a-free-word"] == at, (w.rec.table.births["a-free-word"], at)
    ids = [r[1] for r in seen[0][1]]
    assert any(t.endswith("-" + w.rec.table.id_of("a-free-word")) for t in ids), (ids, w.rec.table.id_of("a-free-word"))          # a detail names the label by its id
    from tools.constitution import write_acts as wa
    w2 = ow.Writer(rec)
    out2 = w2.write_system(dict(told, rows=[], line=len(rec.lines) + 1), wa.ask, inputs={"region": "owner", "size": 4096, "holder": "a-free-word"}, chain=L)          # the ask is the decider's own (write_acts.ask hands the act's own rows and details to loop.decide)
    assert out2.verdict["verdict"] == "ALLOW" and out2.refusal is None and len(out2.made) == len(out.made), (out2.verdict, out2.refusal)


# ---------------------------------------------------------------- the plants
def plant_word_held(p):
    C._load()
    for mod in (L, C.L):          # the lift as this module and the comparison tool hold it
        p.turn(mod, "free_words", lambda tab, inputs: [])          # the lay holds the word again: no label, no detail


def plant_derivation_absent(p):
    p.turn(dr, "derived_field", lambda source, act, field, at: act.get(field, at))          # a derived field is read as absent where the row does not carry it


def plant_names_not_resolved(p):
    p.turn(loop.Placed, "id_name", lambda self, text: self.record.id_name(text))          # an id of the act's own births names nothing


def plant_retirement_read_as_a_rule(p):
    real = dr.Source.rule_ops
    p.turn(dr.Source, "rule_ops", lambda self, at: [op for op in real(self, at) if op != dr.RETIRE_ACT])


def plant_template_text_guessed(p):
    typed = {"policy_key": ("tpl", "budget:{holder}"), "value": ("copy", "ceiling")}
    p.turn(dr.Source, "derivation", lambda self, op, field, at: typed.get(field))          # the template and the copy are typed in the reader, not read from the rows


def plant_label_for_a_born_word(p):
    p.turn(L, "free_words", lambda tab, inputs: [v for _n, f, v in inputs if f == L.K2_FIELD and isinstance(v, str) and v])          # a label for every word, born or not


class TestR22(unittest.TestCase):
    def test_one_function_names_the_words_that_need_a_label(self):
        check_free_words()
        self.assertTrue(red(check_free_words, plant_label_for_a_born_word), "a label for every word is refused")

    def test_the_lay_names_the_label_by_its_id(self):
        check_lay_names_the_label()

    def test_a_dangling_reference_is_refused_and_a_born_one_allowed(self):
        check_dangling_reference_is_refused_and_a_born_one_allowed()
        self.assertTrue(red(check_dangling_reference_is_refused_and_a_born_one_allowed, plant_word_held), "the word held again (c560 passes) is refused")

    def test_the_asked_acts_label_is_read_as_the_word_it_is(self):
        check_a_budget_rule_is_read_over_the_asked_words()
        self.assertTrue(red(check_a_budget_rule_is_read_over_the_asked_words, plant_names_not_resolved), "an id of the act's own births that names nothing is refused")
        self.assertTrue(red(check_a_budget_rule_is_read_over_the_asked_words, plant_retirement_read_as_a_rule), "a retired rule read as in force is refused")

    def test_the_writer_births_the_label_before_the_act(self):
        check_the_writer_births_the_label_before_the_act()
        self.assertTrue(red(check_the_writer_births_the_label_before_the_act, plant_word_held), "no label born (the word refused or dropped) is refused")


class TestDerivedField(unittest.TestCase):
    def test_the_bound_by_amend_budget_is_read_when_the_derivation_rows_are_readable(self):
        check_the_bound_by_amend_budget_is_read_and_a_grant_over_it_is_refused()
        self.assertGreaterEqual(check_reading_equals_the_old_check_over_random_budgets(), 300)

    def test_a_bound_that_cannot_be_read_is_unread(self):
        check_a_bound_that_cannot_be_read_is_unread()
        self.assertTrue(red(check_a_bound_that_cannot_be_read_is_unread, plant_derivation_absent), "a derived field read as absent is refused")

    def test_the_plant_of_the_mark_a_grant_over_a_standing_budget_is_never_allowed(self):
        check_a_budget_by_amend_budget_is_unread_in_the_chains_record()
        self.assertTrue(red(check_a_budget_by_amend_budget_is_unread_in_the_chains_record, plant_derivation_absent), "the budget passing as 'no bound' (the grant over it ALLOWED) is refused, in the kept tool's own world")
        self.assertTrue(red(check_the_bound_by_amend_budget_is_read_and_a_grant_over_it_is_refused, plant_derivation_absent), "the same in the reader's own world")

    def test_a_typed_template_is_refused(self):
        check_the_bound_by_amend_budget_is_read_and_a_grant_over_it_is_refused()
        self.assertTrue(red(check_a_bound_that_cannot_be_read_is_unread, plant_template_text_guessed), "a template typed in the reader, read for a row that holds no text, is refused")


if __name__ == "__main__":
    unittest.main()
