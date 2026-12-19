# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads, by form and before any rule, the details of the rows of the asked act: an input its operation does not declare, an input on another field
# than its landing, a value outside its parameter's definition, a field the gate stamps, a required input missing). HOST ONLY: crafted scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PIN-2 - THE DECIDER's FORM READS THE DETAILS OF THE ASKED ACT: tools/constitution/loop.py (read_form, read_details, Record.read_inputs_row, inputs_at, definition_of, value_reason). (plan sha256 3ec514f8b1e09c6eefbfd25e0605d8deba74296b290bdc0313b9dcbbd8fc1136; design/87 [L6] (a) to (e), [L7], I3.)
`act["details"]` = [(field, detail text)], each the one detail of one row of the act (<the input's id>-<the typed value>). The key's presence is the ask; an act with no key is asked no input. Each arm refuses by its own name, before any rule (`read` stays empty):
(a) an input the operation's declare-input rows do not name at the act's line; (b) a detail on another field than its landing; (c) a value outside the parameter's definition, decided by word 10's dimension (words.dimension), called; (d) a field that the operation's stamp row names; (e) a required qualifying input
(no optional row, no default row) that lands in a content, a payload or a detail and that no detail names (AR-1: a coordinate input stands in its field). No rule reads an input ([L7]). The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py.
Each check is a function that asserts; each plant is a change to the reading that the same check must refuse. The agreement of (c) with the row checker's check 4, act for act, both ways, is read over rows written into a candidate folder and run through the row checker's own module (the decider never loads it).
"""
import ast
import inspect
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc, words
from tools.constitution import row_check as RC

lf = loop.line_form
rs = loop.rs
OP = "read"          # an operation of the scratch world: bob may read the policy document under R1
WORDS = ["KINDINJ", "SHAPEONE", "RANGENS", "CREATE-RELATIONSHIP", "CREATE-OP", "NS", "optional", "yes", "stamp_actor", "field-kind", "field-shape", "field-range", "field-default",
         "thing", "size", "tag", "dflt", "note", "who", "small", "large", "other", "late", "money"]
CREATE_REL = "CREATE-RELATIONSHIP"


SPACED = {"KINDINJ": "injective values", "SHAPEONE": "one dot", "RANGENS": "not stated"}          # names of word 10's kinds, of word 3's shapes and of the unstated range hold a space: the name form refuses them, the record's names table holds them (the way the master record does): written under a stand-in, renamed in the table


def world(late=False, size_range=None, extra=None):
    """-> (Record, table, at): the scratch record with the inputs of OP stated as rows: thing and size (land in the object, required), tag (lands in the target, optional), dflt (lands in the target, has a default), note (lands in the content), who (stamped);
    the parameter size has definition rows (injective values, one dot, the choices small and large nested in it). `late` states one more input, `late`, AFTER the rows of the others. `extra(id_of)` = rows laid after them."""
    rows = sc.scratch_rows()
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in WORDS]
    table0, lines = rs.encode(rows)
    table = None
    i = table0.id_of
    times = [sc.TIME] * 3
    decl = lambda n, landing: {"actor": sc.CREATOR, "action": CREATE_REL, "object": OP, "target": lf.Detailed(n, landing)}
    more = [decl("thing", "object"), decl("size", "payload"), decl("tag", "detail"), decl("dflt", "payload"), decl("note", "content")]          # NOTE[SW6E-AR1] re-cut by K1 (design/87 ADDENDUM 3; AR-1 [A2]): thing is the one COORDINATE input (it stands in the object); the others are QUALIFYING inputs
    more += [{"actor": sc.CREATOR, "action": CREATE_REL, "object": OP, "target": lf.Detailed("tag", "%s-%s" % (i("optional"), i("yes")))}]
    more += [{"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(OP, "%s-%s" % (i("dflt"), i("small"))), "target": "field-default"}]
    more += [{"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(OP, "%s-%s" % (i("stamp_actor"), i("who"))), "target": OP}]
    more += [{"actor": sc.CREATOR, "action": CREATE_REL, "object": "size", "target": lf.Detailed("KINDINJ", i("field-kind"))},
             {"actor": sc.CREATOR, "action": CREATE_REL, "object": "size", "target": lf.Detailed("SHAPEONE", i("field-shape"))}]
    more += [{"actor": sc.CREATOR, "action": CREATE_REL, "object": c, "target": lf.Detailed("size", i("NS"))} for c in ("small", "large")]
    if size_range:
        more += [{"actor": sc.CREATOR, "action": CREATE_REL, "object": "size", "target": lf.Detailed("RANGENS", i("field-range"))}]
    at = len(lines) + len(more) + 1          # the line after the rows of the others: the line of the late row when there is one
    if late:
        more += [decl("late", "payload")]
    if extra:
        more += extra(i)
    lines = list(lines) + [lf.encode_row(r, table0, times) for r in more]
    table = sc.copy_table([(lf.id_text(p), SPACED.get(n, n)) for n, p in table0.births.items()], ())          # the table the master record has: the stand-ins read as the kinds' own names
    return loop.Record(lines, table), table, at


def act(table, at, details, **kw):
    a = {"actor": "bob", "operation": OP, "object": "policy-document", "target": "policy-document", "at": at}
    if details is not None:
        a["details"] = details
    a.update(kw)
    return a


def sound(table):
    """AR-1 [A2]: the qualifying inputs that the operation requires, on their landing (size on the payload, note on the content); thing is a coordinate input: it stands in the object and is no detail"""
    return [("payload", "%s-%s" % (table.id_of("size"), table.id_of("large"))), ("content", "%s-%s" % (table.id_of("note"), table.id_of("small")))]


def cite(v):
    return v["cite"] if v else None


# ---------------------------------------------------------------- the checks
def check_a_sound_act_reads_sound(rec, table, at):
    assert loop.read_form(act(table, at, sound(table)), rec, at) is None, "an act whose details are declared, on their landing, inside their definition, and that names each required input is sound"
    v = loop.decide(act(table, at, sound(table)), rec)
    assert v["verdict"] == loop.ALLOW and v["cite"] == "R1", v


def check_no_key_asks_no_input(rec, table, at):
    assert loop.read_form(act(table, at, None), rec, at) is None, "an act that carries no `details` key is asked no input: a required input missing is not read"
    assert loop.read_form(act(table, at, []), rec, at)["cite"] == "form:" + loop.REQUIRED_MISSING, "the key with no detail is an act whose rows are asked and that carries no input"


def check_arm_a(rec, table, at):
    d = sound(table) + [("object", "%s-%s" % (table.id_of("other"), table.id_of("small")))]
    v = loop.read_form(act(table, at, d), rec, at)
    assert cite(v) == "form:" + loop.UNDECLARED_INPUT and "other" in v["detail"], v


def check_arm_b(rec, table, at):
    d = [("content", "%s-%s" % (table.id_of("size"), table.id_of("small"))), sound(table)[1]]
    v = loop.read_form(act(table, at, d), rec, at)
    assert cite(v) == "form:" + loop.WRONG_FIELD and v["axes"] == ["content"], v
    d = sound(table) + [("object", "%s-%s" % (table.id_of("thing"), table.id_of("small")))]          # AR-1 [A1]: a detail that names a coordinate input is refused under arm (b)'s name
    v = loop.read_form(act(table, at, d), rec, at)
    assert cite(v) == "form:" + loop.WRONG_FIELD and v["axes"] == ["object"] and "coordinate" in v["detail"], v


def check_arm_c(rec, table, at):
    d = [("payload", "%s-%s" % (table.id_of("size"), table.id_of("other"))), sound(table)[1]]
    v = loop.read_form(act(table, at, d), rec, at)
    assert cite(v) == "form:" + loop.VALUE_OUTSIDE and "size" in v["detail"], v


def check_arm_d(rec, table, at):
    v = loop.read_form(act(table, at, sound(table) + [("payload", "%s-%s" % (table.id_of("who"), table.id_of("small")))]), rec, at)
    assert cite(v) == "form:" + loop.STAMPED_SUPPLIED and "who" in v["detail"], v


def check_arm_e(rec, table, at):
    v = loop.read_form(act(table, at, [sound(table)[0]]), rec, at)
    assert cite(v) == "form:" + loop.REQUIRED_MISSING and "note" in v["detail"] and "size" not in v["detail"] and "thing" not in v["detail"], v          # AR-1 [A5]: a required qualifying input (a content) that no detail names
    for name in ("tag", "dflt", "thing"):
        assert name not in v["detail"], "an optional input, an input with a default and a coordinate input are not named missing: " + name


def check_a_form_refusal_reads_no_rule(rec, table, at):
    v = loop.decide(act(table, at, [sound(table)[0], ("object", sound(table)[1][1])]), rec)
    assert v["verdict"] == loop.REFUSE and v["cite"].startswith("form:") and v["by"] == "form" and v["read"] == [] and rec.asked == 0, v


def check_the_details_move_no_point(rec, table, at):
    a = loop.verdict_line(loop.decide(act(table, at, sound(table)), rec))
    b = loop.verdict_line(loop.decide(act(table, at, [("payload", "%s-%s" % (table.id_of("size"), table.id_of("small"))), sound(table)[1]]), rec))
    c = loop.verdict_line(loop.decide(act(table, at, None), rec))
    assert a == b == c, (a, b, c)


def check_a_default_makes_an_input_not_missing(rec, table, at):
    v = loop.read_form(act(table, at, sound(table)), rec, at)
    assert v is None, "dflt has a default and lands in the target: an act that names no detail for it is sound"


def check_the_definition_is_read_at_the_acts_line(rec, table, at):
    one = lambda n, f="payload": (f, "%s-%s" % (table.id_of(n), table.id_of("small")))
    d = [one("size"), one("late"), one("note", "content")]
    assert cite(loop.read_form(act(table, at - 1, d), rec, at - 1)) == "form:" + loop.UNDECLARED_INPUT, "an input stated at line %d is not declared at line %d" % (at, at - 1)
    assert cite(loop.read_form(act(table, at, d), rec, at)) == "form:" + loop.UNDECLARED_INPUT, "its own row is not below its line"
    assert loop.read_form(act(table, at + 1, d), rec, at + 1) is None, "declared one line later"


def check_the_value_is_word_10s(rec, table, at):
    """the decision is the dimension's alone: where word 10 accepts everything the reading accepts"""
    saved = words.dimension
    words.dimension = lambda ref, name, kind, setup=None, kinds=None: dict(saved(ref, name, kind, setup, kinds), value=lambda x: x)
    try:
        assert rec.value_reason("size", table.id_of("other"), at) is None, "a reading that refuses beside word 10's own is a second reading"
    finally:
        words.dimension = saved
        rec.__dict__.pop("_inputs_cache", None)          # the dimension that the stub built is not kept
    assert rec.value_reason("size", table.id_of("other"), at) is not None


def check_one_reading_of_a_value_beside_the_dimension(source):
    """no comparison of the value to the choices decides in value_reason: the only refusals are the shape, the dimension's own refusal at the build and at the value"""
    tree = ast.parse(textwrap.dedent(source))
    fn = tree.body[0]
    for node in ast.walk(fn):
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Constant) and node.value.value is None:
            continue
    returns = [n for n in ast.walk(fn) if isinstance(n, ast.Return) and not (isinstance(n.value, ast.Constant) and n.value.value is None)]
    assert len(returns) == 3, "the reasons returned are the shape's, the dimension's own refusal at the build (cached) and at the value: %d" % len(returns)


def check_the_decider_never_loads_the_row_checker(source):
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            assert "row_check" not in (node.module or "") and all("row_check" not in a.name for a in node.names), "the decider imports the row checker"
        if isinstance(node, ast.Import):
            assert all("row_check" not in a.name for a in node.names)


def check_no_rule_reads_an_input(source):
    assert "details" not in source and "input_rows" not in source and "inputs_at" not in source, "the rule loop of decide reads the act's point only"


# ---------------------------------------------------------------- the tests
class TestPartIn2(unittest.TestCase):
    def setUp(self):
        self.rec, self.table, self.at = world()

    def _red(self, check, *args):
        with self.assertRaises(AssertionError):
            check(*args)

    def test_a_sound_act(self):
        check_a_sound_act_reads_sound(self.rec, self.table, self.at)

    def test_no_key_asks_no_input(self):
        check_no_key_asks_no_input(self.rec, self.table, self.at)

    def test_each_arm_refuses_by_its_own_name(self):
        for chk in (check_arm_a, check_arm_b, check_arm_c, check_arm_d, check_arm_e):
            chk(self.rec, self.table, self.at)

    def test_the_five_names_are_in_the_list_of_form_names(self):
        for n in (loop.UNDECLARED_INPUT, loop.WRONG_FIELD, loop.VALUE_OUTSIDE, loop.STAMPED_SUPPLIED, loop.REQUIRED_MISSING):
            self.assertIn(n, loop.FORM_NAMES)
        self.assertEqual(len(set(loop.FORM_NAMES)), len(loop.FORM_NAMES))

    def test_a_form_refusal_reads_no_rule(self):
        check_a_form_refusal_reads_no_rule(*world())

    def test_the_details_move_no_point(self):
        check_the_details_move_no_point(self.rec, self.table, self.at)

    def test_the_record_read_the_rows(self):
        inputs, stamped = self.rec.inputs_at(OP, self.at)
        self.assertEqual(sorted(inputs), ["dflt", "note", "size", "tag", "thing"])
        self.assertTrue(inputs["tag"]["optional"] and inputs["dflt"]["default"] and not inputs["thing"]["optional"])
        self.assertEqual(inputs["note"]["landings"], ["content"])
        self.assertEqual(stamped, frozenset(["who"]))
        d = self.rec.definition_of("size", self.at)
        self.assertEqual((d["kind"], d["shape"], d["choices"]), ("injective values", "one dot", ["small", "large"]))

    def test_a_default_makes_an_input_not_missing(self):
        check_a_default_makes_an_input_not_missing(self.rec, self.table, self.at)

    def test_the_definition_is_read_at_the_acts_line(self):
        check_the_definition_is_read_at_the_acts_line(*world(late=True))

    def test_the_grown_record_reads_what_a_whole_build_reads(self):
        rec, table, at = world(late=True)
        whole = loop.Record(rec.lines, table)
        base = loop.Record(rec.lines[:at - 1], table)
        grown = base.grown(rec.lines[at - 1:], table)
        for name in ("input_rows", "param_rows"):
            self.assertEqual(dict(getattr(grown, name)), dict(getattr(whole, name)), name)
        self.assertEqual(dict(base.input_rows), dict(world()[0].input_rows), "the record it grew from stays as it was")

    # --- the plants of the plan's A2
    def test_plant_a_second_reading_of_a_value_beside_word_10s(self):
        check_the_value_is_word_10s(self.rec, self.table, self.at)
        src = textwrap.dedent(inspect.getsource(loop.Record.value_reason))
        check_one_reading_of_a_value_beside_the_dimension(src)
        planted = src.replace("    cache = self.__dict__", "    if v not in names:\n        return 'own reading'\n    cache = self.__dict__", 1)
        self.assertNotEqual(planted, src)
        ns = dict(vars(loop))
        exec(planted, ns)
        saved = loop.Record.value_reason
        loop.Record.value_reason = ns["value_reason"]
        try:
            self._red(check_the_value_is_word_10s, self.rec, self.table, self.at)
        finally:
            loop.Record.value_reason = saved
        self._red(check_one_reading_of_a_value_beside_the_dimension, planted)

    def test_plant_the_decider_loading_the_row_checker(self):
        src = open(loop.__file__).read()
        check_the_decider_never_loads_the_row_checker(src)
        self._red(check_the_decider_never_loads_the_row_checker, src + "\nfrom . import row_check\n")
        out = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, %r); import tools.constitution.loop; print('tools.constitution.row_check' in sys.modules)" % REPO], capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.strip(), "False", "importing the decider loads the row checker")

    def test_plant_a_rule_that_reads_an_input_inside_the_rule_loop(self):
        src = inspect.getsource(loop.decide)
        check_no_rule_reads_an_input(src)
        planted = src.replace("    for rule in record.rules:\n", "    for rule in record.rules:\n        _x = act.get(\"details\")\n", 1)
        self.assertNotEqual(planted, src)
        self._red(check_no_rule_reads_an_input, planted)

    def test_plant_a_required_input_with_a_default_refused(self):
        saved = loop.Record.inputs_at

        def no_default(self, op, at):
            inputs, stamped = saved(self, op, at)
            return dict((n, dict(i, default=False)) for n, i in inputs.items()), stamped
        loop.Record.inputs_at = no_default
        try:
            self._red(check_a_default_makes_an_input_not_missing, self.rec, self.table, self.at)
        finally:
            loop.Record.inputs_at = saved
        check_a_default_makes_an_input_not_missing(self.rec, self.table, self.at)

    def test_plant_a_detail_checked_against_a_definition_at_another_line(self):
        saved = loop.Record.inputs_at
        loop.Record.inputs_at = lambda self, op, at: saved(self, op, 10 ** 9)
        try:
            self._red(check_the_definition_is_read_at_the_acts_line, *world(late=True))
        finally:
            loop.Record.inputs_at = saved
        check_the_definition_is_read_at_the_acts_line(*world(late=True))

    def test_plant_an_optional_input_read_as_required(self):
        saved = loop.Record.inputs_at
        loop.Record.inputs_at = lambda self, op, at: (lambda r: (dict((n, dict(i, optional=False)) for n, i in r[0].items()), r[1]))(saved(self, op, at))
        try:
            self._red(check_arm_e, self.rec, self.table, self.at)
        finally:
            loop.Record.inputs_at = saved

    # --- (c) agrees with check 4 of the row checker, act for act, both ways
    def test_arm_c_agrees_with_check_4_on_the_same_rows(self):
        values = ["small", "large", "other", "money"]
        for rng in (None, "not stated"):
            def rows_of(i, values=values):
                one = [{"actor": "bob", "action": OP, "object": lf.Detailed("policy-document", "%s-%s" % (i("size"), i(v))), "target": "policy-document"} for v in values]
                return one + [{"actor": "bob", "action": OP, "object": lf.Detailed("policy-document", "%s-%s-%s" % (i("size"), i("small"), i("large"))), "target": "policy-document"}]
            base, _t, first = world(size_range=rng)
            full, table, _ = world(size_range=rng, extra=rows_of)
            rep = RC.run_checks(self._candidate(full.lines, table))
            seen = set()
            for k in range(len(values) + 1):
                n = first + k
                text = lf.decode_line(full.lines[n - 1], table)[0]["object"].extra
                mine = full.value_reason("size", text.split("-", 1)[1], n)
                state = rep.cells[n]["c4"]
                seen.add((mine is not None, state))
                self.assertEqual(mine is not None, state == RC.REFUSE, (rng, n, text, mine, state, rep.why.get((n, "c4"))))
            self.assertTrue(any(m for m, _s in seen) and any(not m for m, _s in seen), "the rows must hold both an accepted and a refused value: " + str(seen))

    @staticmethod
    def _candidate(lines, table):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8").write("".join(lines))
        open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8").write("".join("%s\t%s\n" % (lf.id_text(p), nm) for nm, p in sorted(table.births.items(), key=lambda kv: kv[1])))
        os.makedirs(os.path.join(d, "blobs"), exist_ok=True)
        return RC.read_candidate(d)


if __name__ == "__main__":
    unittest.main()
