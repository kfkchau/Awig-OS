# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider of the gate loop reads a new operation as a dot of the operation line and a new actor as a dot of the actor line by the act word of their birth rows, reads the class that a making act names
# as one kind link, and reads a later classify row as the actor's new class). HOST ONLY: crafted scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PVII-A - A NEW OPERATION AND A NEW ACTOR ARE THINGS OF THEIR LINES, BY THEIR BIRTH ROWS: tools/constitution/loop.py (BIRTH_LINES, Record.read_lines_and_classes, things, things_key, steps, band_of) and tools/constitution/sw6e_comparison.py
(actor_class_of, attach_classes, lay: the kind link of a making act's class, laid by birth_scaffold). (plan sha256 5876d0712325b282af1251366ad45c79a2fb11925a1dcbea7563140cfc8a15b8; archi :11905 (2), :11911 (c), :12045 [C1]; mtr's marked lines [S0] [B1] [T1] [C1].)
A thing that a CREATE-OP row bears is a dot of the OPERATION line; a thing that a CREATE-ACTOR or CREATE-ACCOUNT row bears is a dot of the ACTOR line, by that birth row alone (the act word of the row), nothing stored. A new actor is a member of the class that its
making act names by ONE kind link written with the birth row (never a member row); an actor made with no class named is in no actor class. An actor's class is the band of the LATEST classify row below the line (an operation that a definition row marks as classifying),
else the class its making act named. Each check is a function that asserts; each plant is a change that the same check must refuse.
The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py (the comparison tool's reader and lay are checked here too).
"""
import ast
import inspect
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop, scenarios as sc
from tools.constitution import sw6e_comparison as C

lf = loop.line_form
rs = loop.rs
NEWOP, NEWACT, LONER, NEWACCT, CLASSIFY = "new-op", "newbie", "loner", "newacct", "classify-it"
BASE_NAMES = ["CREATE-OP", "CREATE-ACTOR", "CREATE-ACCOUNT", "CREATE-RELATIONSHIP", "NS", "classifies", "val"]
T3 = [sc.TIME] * 3


def make(extra=(), stored_member=False, classify=True, link_class="workforce", define_classify=True):
    """-> (Record, {name: line of its row}): the scratch record (the classes workforce, executives, reviewers, interns on the actor line; the rules R1 to R3), the names of the births, the definition row of a classifying operation (its CREATE-OP row carries the detail <classifies id>-<val id>),
    then in order: the birth of the new operation (a CREATE-OP row); the birth of NEWACT by a CREATE-ACTOR row and ONE kind link of it into `link_class` (None: no link); the birth of LONER by a CREATE-ACTOR row with no link; the birth of NEWACCT by a CREATE-ACCOUNT row and its link into
    interns; a classify row that names NEWACT as the object and executives as the band (`classify`); `stored_member` adds a member row (a holds row on the actor line) for NEWACT; `extra` = more name-form rows"""
    rows = sc.scratch_rows()
    rows += [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in BASE_NAMES + [CLASSIFY]]
    t0 = lf.names_to_ids(rows)
    if define_classify:
        rows.append({"actor": sc.CREATOR, "action": "CREATE-OP", "object": lf.Detailed(CLASSIFY, "%s-%s" % (t0.id_of("classifies"), t0.id_of("val")))})
    table0, lines0 = rs.encode(rows)
    n = len(lines0)
    seq = [{"actor": "ann", "action": "CREATE-OP", "object": NEWOP},
           {"actor": "ann", "action": "CREATE-ACTOR", "object": NEWACT}]
    if link_class:
        seq.append({"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": NEWACT, "target": lf.Detailed(link_class, "NS")})
    seq += [{"actor": "ann", "action": "CREATE-ACTOR", "object": LONER},
            {"actor": "ann", "action": "CREATE-ACCOUNT", "object": NEWACCT},
            {"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": NEWACCT, "target": lf.Detailed("interns", "NS")}]
    if classify:
        seq.append({"actor": "ann", "action": CLASSIFY, "object": NEWACT, "target": "executives"})
    if stored_member:
        seq.append({"actor": sc.CREATOR, "action": lf.Detailed(rs.HOLDS, "actor"), "object": NEWACT, "target": rs.region_name("actor", "interns")})
    seq += list(extra)
    born = dict((r["object"], n + 1 + i) for i, r in enumerate(seq) if r["action"] in ("CREATE-OP", "CREATE-ACTOR", "CREATE-ACCOUNT"))          # a name is born by the row that bears it first: the line of that row
    table = table0.supplemented(born)
    lines = lines0 + [lf.encode_row(r, table, T3) for r in seq]
    rec = loop.Record(lines, table)
    return rec, born


def act(actor, op, obj="policy-document"):
    return {"actor": actor, "operation": op, "object": obj, "target": obj}


# ---------------------------------------------------------------- the checks
def check_a_new_operation_is_a_dot_of_the_operation_line(rec, at):
    b = rec.table.births[NEWOP]
    assert rec.is_thing("operation", NEWOP, at=at.get(NEWOP) + 1), "the thing that a CREATE-OP row bears is a dot of the operation line below the line after its birth"
    assert not rec.is_thing("operation", NEWOP, at=b), "not a dot at the line of its own birth row (the line counts the rows below it)"
    f = loop.read_form(dict(act("ann", NEWOP), at=len(rec.lines) + 1), rec, len(rec.lines) + 1)
    assert f is None, "the later act of the new operation passes the form: %s" % (f,)
    v = loop.decide(act("ann", NEWOP), rec)
    assert v["by"] == "membership" and v["cite"] == loop.LAW_DEFAULT, "read past the form, to a rule's answer (no rule holds the new operation): %s" % (loop.verdict_line(v),)


def check_a_new_actor_is_a_dot_of_the_actor_line_and_a_member_of_its_class(rec, at):
    at_end = len(rec.lines) + 1
    b = at[NEWACT] + 2          # its birth row, its kind link
    assert rec.is_thing("actor", NEWACT, at=at[NEWACT] + 1), "a dot of the actor line by its CREATE-ACTOR row"
    assert not rec.is_thing("actor", NEWACT, at=at[NEWACT]), "not at the line of its own birth row"
    assert rec.is_thing("actor", NEWACCT, at=at[NEWACCT] + 1), "a CREATE-ACCOUNT row bears an actor as well"
    assert loop.read_form(dict(act(NEWACT, "read"), at=b), rec, b) is None, "the later act of the new actor passes the form"
    assert rec.member("workforce", NEWACT, "actor", at=b), "a member of the class that its making act named, by the one kind link"
    assert not rec.member("executives", NEWACT, "actor", at=b), "not a member of a class its making act did not name"
    assert not rec.member("interns", NEWACT, "actor", at=b)
    v = loop.decide(dict(act(NEWACT, "read"), at=b), rec)
    assert v["verdict"] == loop.ALLOW and v["cite"] == "R1", "the rule of the named class allows the act of the new actor: %s" % (loop.verdict_line(v),)
    assert rec.member("interns", NEWACCT, "actor", at=at_end), "an account made by CREATE-ACCOUNT: a member of the class its link names"


def check_an_actor_made_with_no_class_named_is_in_no_actor_class(rec, at):
    at_end = len(rec.lines) + 1
    assert rec.is_thing("actor", LONER, at=at_end), "a dot of the actor line"
    assert loop.read_form(dict(act(LONER, "read"), at=at_end), rec, at_end) is None, "its act passes the form"
    for cls in ("workforce", "executives", "reviewers", "interns"):
        assert not rec.member(cls, LONER, "actor", at=at_end), "in no actor class: %s" % cls
    v = loop.decide(act(LONER, "read"), rec)
    assert v["verdict"] == loop.REFUSE and v["by"] == "membership", "refused by a rule's answer, not by form: %s" % (loop.verdict_line(v),)


def check_the_link_is_the_writes_own_no_member_row_is_stored(rec, at):
    t = rec.table
    stored = [p for p, ln in enumerate(rec.lines, 1) for r in (lf.decode_line(ln, t)[0],)
              if isinstance(r.get("action"), lf.Detailed) and r["action"].value == rs.HOLDS and r.get("object") in (NEWACT, LONER, NEWACCT)]
    assert not stored, "a member row is stored for a new actor at lines %s" % stored
    assert not any(rec._lists.get("actor", {}).get(a) for a in (NEWACT, LONER, NEWACCT)), "the actor line's lists name no new actor"
    links = [p for p, ln in enumerate(rec.lines, 1) for r in (lf.decode_line(ln, t)[0],) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == NEWACT]
    assert len(links) == 1, "ONE kind link of the new actor: %s" % links


def check_the_latest_classify_row_is_the_class_else_the_making_act(rec, at):
    cl = next(p for p, ln in enumerate(rec.lines, 1) if lf.decode_line(ln, rec.table)[0].get("action") == CLASSIFY)
    assert rec.member("workforce", NEWACT, "actor", at=cl) and not rec.member("executives", NEWACT, "actor", at=cl), "its old class before the classify row (the row's own line included)"
    assert rec.member("executives", NEWACT, "actor", at=cl + 1), "its new class at a later line"
    assert not rec.member("workforce", NEWACT, "actor", at=cl + 1), "the making act's class is read only while no classify row stands below the line"
    v = loop.decide(dict(act(NEWACT, "read"), at=cl + 1), rec)
    assert v["verdict"] == loop.REFUSE, "workforce's rule no longer holds the actor once it is classed an executive (R1 names workforce): %s" % (loop.verdict_line(v),)
    w = loop.decide(dict(act(NEWACT, "edit"), at=cl + 1), rec)
    assert w["verdict"] == loop.ALLOW and w["cite"] == "R2", "the rule of the new class allows what the old one did not: %s" % (loop.verdict_line(w),)
    assert rec.band_of(NEWACT, cl) is None and rec.band_of(NEWACT, cl + 1) == "executives" and rec.band_of(LONER, cl + 1) is None


def check_nothing_else_is_read_as_a_birth(rec, at):
    assert rec.born_on and all(a in ("operation", "actor") for _p, a, _t in rec.born_on)
    assert sorted(t for _p, a, t in rec.born_on if a == "actor") == sorted([NEWACT, LONER, NEWACCT]), rec.born_on
    assert [t for _p, a, t in rec.born_on if a == "operation"] == [NEWOP], "the classifying operation's definition row is no birth row: its name was born before it (a row that re-bears a born name is no birth); %s" % (rec.born_on,)
    assert rec.classifying == set([CLASSIFY]), rec.classifying
    assert not rec.is_thing("operation", NEWACT) and not rec.is_thing("actor", NEWOP), "a thing is a dot of the line of its birth row's act word only"


def row_writers(src):
    """the functions of the comparison tool that hold a dict display of a birth row or the kind link (an 'action' and an 'actor' key, the action a CREATE- word or the table's birth word)"""
    out = {}
    for fn in [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef)]:
        for d in [n for n in ast.walk(fn) if isinstance(n, ast.Dict)]:
            keys = [k.value for k in d.keys if isinstance(k, ast.Constant)]
            if "action" in keys and "actor" in keys:
                v = d.values[keys.index("action")]
                w = v.value if isinstance(v, ast.Constant) else getattr(v, "id", "?")
                if w == "act0" or (isinstance(w, str) and w.startswith("CREATE-")):
                    out.setdefault(fn.name, []).append(w)
    return out


class TestANewOperationAndANewActorAreThingsOfTheirLines(unittest.TestCase):
    def setUp(self):
        C._load()
        self.rec, self.at = make()

    # ---- A1 (ii)
    def test_a_new_operation_is_a_dot_of_the_operation_line_by_its_create_op_row(self):
        check_a_new_operation_is_a_dot_of_the_operation_line(self.rec, self.at)

    def test_a_new_actor_is_a_dot_of_the_actor_line_and_a_member_of_the_class_its_act_named(self):
        check_a_new_actor_is_a_dot_of_the_actor_line_and_a_member_of_its_class(self.rec, self.at)

    def test_an_actor_made_with_no_class_named_is_in_no_actor_class(self):
        check_an_actor_made_with_no_class_named_is_in_no_actor_class(self.rec, self.at)

    def test_the_link_is_the_writes_own_and_no_member_row_is_stored(self):
        check_the_link_is_the_writes_own_no_member_row_is_stored(self.rec, self.at)

    def test_nothing_else_is_read_as_a_birth(self):
        check_nothing_else_is_read_as_a_birth(self.rec, self.at)

    # ---- A1 (v) [C1]
    def test_the_latest_classify_row_is_the_class_else_the_making_acts(self):
        check_the_latest_classify_row_is_the_class_else_the_making_act(self.rec, self.at)

    def test_a_classify_row_is_read_only_where_a_definition_row_marks_the_operation(self):
        rec, at = make(define_classify=False)
        self.assertEqual(rec.classifying, set(), "no row marks the operation: no classify")
        cl = next(p for p, ln in enumerate(rec.lines, 1) if lf.decode_line(ln, rec.table)[0].get("action") == CLASSIFY)
        self.assertTrue(rec.member("workforce", NEWACT, "actor", at=cl + 1), "the operation is no classify operation: the making act's class stands")
        self.assertFalse(rec.member("executives", NEWACT, "actor", at=cl + 1))

    def test_a_classify_row_that_names_no_other_thing_classes_nothing(self):
        rec, at = make(classify=False, extra=[{"actor": "ann", "action": CLASSIFY, "object": NEWACT}])
        self.assertIsNone(rec.band_of(NEWACT), "the target is the object by R14: no band")
        self.assertTrue(rec.member("workforce", NEWACT, "actor"))

    def test_a_later_classify_row_replaces_an_earlier_one(self):
        rec, at = make(extra=[{"actor": "ann", "action": CLASSIFY, "object": NEWACT, "target": "reviewers"}])
        self.assertEqual(rec.band_of(NEWACT), "reviewers")
        self.assertTrue(rec.member("reviewers", NEWACT, "actor") and not rec.member("executives", NEWACT, "actor") and not rec.member("workforce", NEWACT, "actor"))

    # ---- the world laid forward keeps and grows the readings (scenarios.Copy.lay reads them through found_from)
    def test_found_from_reads_the_lines_laid_after_a_record(self):
        rec, at = make(classify=False)
        first = len(rec.lines) + 1
        extra = {"actor": "ann", "action": "CREATE-ACTOR", "object": "laid-later"}
        table = rec.table.supplemented({"laid-later": first})
        laid = object.__new__(loop.Record)
        laid.__dict__.update(rec.__dict__)
        laid.lines, laid.table = rec.lines + [lf.encode_row(extra, table, T3)], table
        laid.found_from(first)
        self.assertIn("laid-later", laid.things("actor"))
        self.assertNotIn("laid-later", rec.things("actor"), "the record it was laid from is unchanged")
        self.assertEqual(len(rec.born_on) + 1, len(laid.born_on))

    # ---- the comparison tool
    def test_the_tool_reads_the_class_that_the_act_names_by_its_input(self):
        saved = C.ACTOR_CLASS_PREFIX
        C.ACTOR_CLASS_PREFIX = ""
        try:
            rec = self.rec
            self.assertEqual(C.actor_class_of(rec, "CREATE-ACCOUNT", {"actor_class": "interns"}), "interns")
            self.assertEqual(C.actor_class_of(rec, "CREATE-ACTOR", {"actor_class": "workforce"}), "workforce")
            self.assertIsNone(C.actor_class_of(rec, "CREATE-ACTOR", {"actor_id": "x"}), "an act that names no class: none")
            self.assertIsNone(C.actor_class_of(rec, "CREATE-ACTOR", {"actor_class": ""}))
            self.assertIsNone(C.actor_class_of(rec, "CREATE-ACTOR", {"actor_class": "no-such-class"}), "a class the record does not hold: none (LISTED, no link)")
            self.assertIsNone(C.actor_class_of(rec, "CREATE-OP", {"actor_class": "interns"}), "an operation-making act names no actor class")
            self.assertIsNone(C.actor_class_of(rec, "FILE-WRITE", {"actor_class": "interns"}))
        finally:
            C.ACTOR_CLASS_PREFIX = saved

    def test_the_tool_lays_the_class_as_one_kind_link_by_the_one_function_after_the_birth_row(self):
        rows = [{"actor": sc.CREATOR, "action": "CREATE-ACTOR", "object": "laidactor", C.CLASS_KEY: "workforce"}]
        _r, lines, table, new, row_first, _sk, _mp = C.lay(self.rec.lines, self.rec.table, sc.CREATOR, rows, build=False, record=self.rec)
        rec = loop.Record(lines, table)
        n = len(self.rec.lines)
        self.assertEqual(len(lines), n + 2, "the birth row and ONE kind link")
        r1, r2 = (lf.decode_line(lines[n + i], table)[0] for i in (0, 1))
        self.assertEqual((r1["action"], r1["object"]), ("CREATE-ACTOR", "laidactor"))
        self.assertEqual((r2["action"], r2["object"], r2["target"].value, r2["target"].extra), ("CREATE-RELATIONSHIP", "laidactor", "workforce", "NS"))
        self.assertTrue(rec.member("workforce", "laidactor", "actor") and rec.is_thing("actor", "laidactor"))
        rows = [{"actor": sc.CREATOR, "action": "CREATE-ACTOR", "object": "classless"}]
        _r, lines2, _t, _n, _f, _s, _m = C.lay(self.rec.lines, self.rec.table, sc.CREATOR, rows, build=False, record=self.rec)
        self.assertEqual(len(lines2), n + 1, "no class named: no link")

    def test_the_kind_links_laid_shift_no_birth_line(self):
        """each kind link laid after a birth row moves the rows after it by one line: the id of every name born by a later row is the line of that row"""
        rows = [{"actor": sc.CREATOR, "action": "CREATE-ACTOR", "object": "act-a", C.CLASS_KEY: "workforce"},
                {"actor": sc.CREATOR, "action": "CREATE-ACTOR", "object": "act-b", C.CLASS_KEY: "interns"},
                {"actor": sc.CREATOR, "action": "CREATE-ACTOR", "object": "act-c"},
                {"actor": sc.CREATOR, "action": "CREATE-OP", "object": "op-d"}]
        _r, lines, table, _n, _f, _s, _m = C.lay(self.rec.lines, self.rec.table, sc.CREATOR, rows, build=False, record=self.rec)
        for nm, word in (("act-a", "CREATE-ACTOR"), ("act-b", "CREATE-ACTOR"), ("act-c", "CREATE-ACTOR"), ("op-d", "CREATE-OP")):
            row = lf.decode_line(lines[table.births[nm] - 1], table)[0]
            self.assertEqual((row["action"], row["object"]), (word, nm), "the birth line of %s is the line of its row" % nm)
        rec = loop.Record(lines, table)
        self.assertTrue(rec.member("workforce", "act-a", "actor") and rec.member("interns", "act-b", "actor") and not rec.member("interns", "act-a", "actor"))
        self.assertTrue(rec.is_thing("actor", "act-c") and rec.is_thing("operation", "op-d"))

    def test_attach_classes_carries_the_class_only_on_an_allowed_actor_making_row(self):
        saved = C.ACTOR_CLASS_PREFIX
        C.ACTOR_CLASS_PREFIX = ""
        try:
            lrows = [{"actor": "SYSTEM", "action": "CREATE-ACCOUNT", "object": "a1"}, {"actor": "SYSTEM", "action": "CREATE-ACCOUNT", "object": "a2"}, {"actor": "SYSTEM", "action": "CREATE-OP", "object": "o1"}]
            out = C.attach_classes(lrows, [1, 2, 3], [([1], "CREATE-ACCOUNT", {"actor_class": "interns"}, True), ([2], "CREATE-ACCOUNT", {"actor_class": "interns"}, False), ([3], "CREATE-OP", {"actor_class": "interns"}, True)], self.rec)
            self.assertEqual([r.get(C.CLASS_KEY) for r in out], ["interns", None, None])
        finally:
            C.ACTOR_CLASS_PREFIX = saved

    def test_one_function_of_the_tool_writes_a_birth_row_still(self):
        w = row_writers(inspect.getsource(C))
        self.assertEqual(sorted(w), ["birth_scaffold"], w)

    # ---- A2: the plants (each turns its check red)
    def _red(self, check, *a):
        with self.assertRaises(AssertionError):
            check(*a)

    def test_plant_a_create_op_rows_thing_read_outside_the_operation_line(self):
        saved = dict(loop.BIRTH_LINES)
        loop.BIRTH_LINES.pop("CREATE-OP")
        try:
            rec, at = make()
            self._red(check_a_new_operation_is_a_dot_of_the_operation_line, rec, at)
        finally:
            loop.BIRTH_LINES.update(saved)
        check_a_new_operation_is_a_dot_of_the_operation_line(*make())

    def test_plant_a_new_actor_read_outside_the_actor_line(self):
        saved = dict(loop.BIRTH_LINES)
        loop.BIRTH_LINES["CREATE-ACTOR"], loop.BIRTH_LINES["CREATE-ACCOUNT"] = "operation", "operation"
        try:
            rec, at = make()
            self._red(check_a_new_actor_is_a_dot_of_the_actor_line_and_a_member_of_its_class, rec, at)
            self._red(check_nothing_else_is_read_as_a_birth, rec, at)
        finally:
            loop.BIRTH_LINES.update(saved)

    def test_plant_an_actor_a_member_of_a_class_its_making_act_did_not_name(self):
        rec, at = make(link_class="executives")
        self._red(check_a_new_actor_is_a_dot_of_the_actor_line_and_a_member_of_its_class, rec, at)
        saved = loop.Record.steps

        def adds_a_class(self, y, axis, ups, at_, kinds):
            k, n = saved(self, y, axis, ups, at_, kinds)
            return k, (n + ["executives"] if y == NEWACT and axis == "actor" else n)
        loop.Record.steps = adds_a_class
        try:
            rec, at = make()
            self._red(check_a_new_actor_is_a_dot_of_the_actor_line_and_a_member_of_its_class, rec, at)
        finally:
            loop.Record.steps = saved
        check_a_new_actor_is_a_dot_of_the_actor_line_and_a_member_of_its_class(*make())

    def test_plant_a_tool_that_reads_another_class_than_the_act_names(self):
        saved = C.actor_class_of
        C.actor_class_of = lambda record, op, params, at=None: "interns" if loop.BIRTH_LINES.get(C.bare(op)) == "actor" else None
        try:
            out = C.attach_classes([{"actor": "S", "action": "CREATE-ACCOUNT", "object": "a1"}], [1], [([1], "CREATE-ACCOUNT", {"actor_class": "workforce"}, True)], self.rec)
            with self.assertRaises(AssertionError):
                self.assertEqual(out[0].get(C.CLASS_KEY), "workforce")
        finally:
            C.actor_class_of = saved

    def test_plant_a_member_row_stored_for_an_actor(self):
        rec, at = make(stored_member=True)
        self._red(check_the_link_is_the_writes_own_no_member_row_is_stored, rec, at)
        check_the_link_is_the_writes_own_no_member_row_is_stored(*make())

    def test_plant_a_second_link_for_one_actor(self):
        rec, at = make(extra=[{"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": NEWACT, "target": lf.Detailed("reviewers", "NS")}])
        self._red(check_the_link_is_the_writes_own_no_member_row_is_stored, rec, at)

    def test_plant_a_second_function_of_the_tool_that_writes_a_birth_row(self):
        src = inspect.getsource(C) + '\n\ndef second_birth(maker, n):\n    return [{"actor": maker, "action": "CREATE-INFO", "object": n}]\n'
        self.assertEqual(sorted(row_writers(src)), ["birth_scaffold", "second_birth"])
        src = inspect.getsource(C) + '\n\ndef second_link(maker, n, k):\n    return [{"actor": maker, "action": "CREATE-RELATIONSHIP", "object": n}]\n'
        self.assertEqual(sorted(row_writers(src)), ["birth_scaffold", "second_link"])

    def test_plant_a_classify_row_that_the_member_reading_does_not_follow(self):
        saved = loop.Record.band_of
        loop.Record.band_of = lambda self, y, at=None: None
        try:
            rec, at = make()
            self._red(check_the_latest_classify_row_is_the_class_else_the_making_act, rec, at)
        finally:
            loop.Record.band_of = saved
        saved = loop.Record.steps

        def ignores(self, y, axis, ups, at_, kinds):
            k, n = saved(self, y, axis, ups, at_, kinds)
            return k, [t for t in n if t != "executives"] if y == NEWACT else n
        loop.Record.steps = ignores
        try:
            rec, at = make()
            self._red(check_the_latest_classify_row_is_the_class_else_the_making_act, rec, at)
        finally:
            loop.Record.steps = saved
        check_the_latest_classify_row_is_the_class_else_the_making_act(*make())

    def test_plant_the_making_acts_class_kept_after_a_classify_row(self):
        saved = loop.Record.band_of
        loop.Record.band_of = lambda self, y, at=None: None          # the band is not read: the old class stands, the new one is never reached
        try:
            rec, at = make()
            self.assertFalse(rec.member("executives", NEWACT, "actor"))
        finally:
            loop.Record.band_of = saved
        rec, at = make()
        self.assertTrue(rec.member("executives", NEWACT, "actor") and not rec.member("workforce", NEWACT, "actor"))

    def test_plant_an_actor_made_with_no_class_named_put_in_a_class(self):
        rec, at = make(extra=[{"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": LONER, "target": lf.Detailed("workforce", "NS")}])
        self._red(check_an_actor_made_with_no_class_named_is_in_no_actor_class, rec, at)
        check_an_actor_made_with_no_class_named_is_in_no_actor_class(*make())

    # ---- the readings of the copy's own rows are unchanged where no birth row of these words stands
    def test_a_record_with_no_such_birth_reads_the_things_of_its_lines_as_before(self):
        rec = loop.Record(*rs.encode(sc.scratch_rows())[::-1])
        self.assertEqual(rec.born_on, [])
        self.assertEqual(rec.things("actor"), tuple(t for t in rec.things("actor")))
        self.assertEqual(set(rec.things("actor")), set(["workforce", "executives", "reviewers", "interns", "ann", "eve", "bob", "cara", "dan"]))
        self.assertEqual(set(rec.things("operation")), set(["read", "edit", "publish"]))


if __name__ == "__main__":
    unittest.main()
