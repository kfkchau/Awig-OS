# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that proves that the decider's form reads the operation's own checks, each by the one reader of its kind of condition, and that no rule names a check's axis; it reads a copy and the generator, edits nothing).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""SW6E BUILD 5C - THE CHECKS LEAVE THE GRANTS: THE FORM READS THEM (tools/constitution/loop.py read_checks, decide; the plan planning/exec/AWIG-SW6E-BUILD-5C-THE-CHECKS-LEAVE-THE-GRANTS-THE-OPENNESS-LAW-IS-ONE-RULE-AN-ACTOR-CLASS.md; archi ADDENDUM 36, 37 and [A7]).

  TestTheFormReadsTheChecks   an act whose check FAILS is refused by 'check' citing the check's own law; an act whose check no reading values is refused by the form's name 'check-unread', the check named; both before any region
  TestNoRuleNamesACheck       no rule of the generator names a check's axis (the side file and the copy); the typed lists and the seven typed sites left; the two names are no born names
  TestTheLivePresentMeaning   the one meaning that [A7] gives the one reader: some member of side b equals side a on every field that side a names
  TestAnInputNamedAsACheckKindBirthsNoCheck   [A9]: AMEND-BUDGET's input ceiling is no check; the copy holds 72; the plant gives the check back by hiding the input rows
  TestPlants                  (A2) each reading taken out reds its test: the check reading off lets a failing check and an unread check through; a rule that names a check's axis is found
The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py."""
import os
import re
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import derivation_reader as dr  # noqa: E402
from tools.constitution import loop  # noqa: E402
from tools.constitution import key_state_reader as par  # noqa: E402          # PART 6 sitting 1: the state of a key (declared_roots)
from tools.constitution import old_prior_act_readings as old  # noqa: E402          # PART 6 sitting 1: the two older readings (the oracle of the reader's own value, below)
from tools.constitution import rules_as_regions as rar  # noqa: E402
from tools.constitution import scenarios as sc  # noqa: E402
from tools.probe import stick_copy  # noqa: E402

STATE = {}          # the keyed copy is found on first use (copy_): the tests that need none run before the chain, the others report "no made copy ... keyed" until it is made
CHECK_AXIS = re.compile(r"^sit\.[A-Za-z0-9-]+\.\d+-[a-z-]+$")
GONE = ("sit.conflict-check", "sit.arrival-bound", "sit.judged-world", "sit.judged-path")
UNREAD_OPS = (("ANSWER-RETURNED", "answer-a", "fingerprint"), ("INSTALL-WRITE", "write-a", "fold_threshold"))          # the unread instances (named by archi's count and class D); RE-CUT BY PART 5 SITTING 1b (mtr :13543): the four kinds that the rows now wire (the ceiling by sitting 1, definition_ref and space_tree by the rows of 12 Dec, contains by the state of a key's third reading) leave this list for READ_OPS; the list names what stays unread, fingerprint and fold_threshold (archi's NOTE: fingerprint after FINISHED; fold_threshold: sitting 2); RE-CUT BY PART 5N (mtr :13717 (b)): INSTALL-PRESS's fold_threshold leaves this list for READ_OPS, because the removing act's slot is empty where an instance carries no sub_action (a bare act of it is read now); INSTALL-WRITE's stays unread, it needs its press_seq. The guard of the property that left: tests/test_awigos_sw6e_p5n_the_shells_acts_carry_their_values.py (TestTheReading and test_the_three_instances_read_and_comms_recvs_reads_as_before)
READ_OPS = (("INSTALL-PRESS", "press-a", "fold_threshold"), ("MEM-GRANT", "region-a", "ceiling"), ("CREATE-SPACE", "space-a", "space_tree"), ("USE-TERM", "term-a", "definition_ref"), ("FILE-RENAME", "/a", "contains"), ("FILE-RMDIR", "/a", "contains"))          # the instances that a reading values: no cause of theirs is 'no wiring detail is laid' or 'no link of the derivations'


def copy_():
    if "copy" not in STATE:
        STATE["copy"] = sc.Copy(stick_copy.copy_path())
    return STATE["copy"]


def rec():
    return copy_().base


def act(op, obj, tgt=None, actor="owner"):
    return {"actor": actor, "operation": op, "object": obj, "target": tgt or obj}


class TestTheFormReadsTheChecks(unittest.TestCase):
    def test_a_failing_check_refuses_by_check_and_cites_the_checks_own_law(self):
        r = rec()
        root = sorted(par.declared_roots(r))[0]          # a key that is bound: FILE-CREATE's binding asks it unbound
        v = loop.read_checks(act("FILE-CREATE", root), r, r.next_position())
        self.assertIsNotNone(v)
        self.assertEqual((v["verdict"], v["by"], v["cite"]), (loop.REFUSE, loop.CHECK_BY, "FS-LAW-NAMESPACE"))
        self.assertEqual(v["axes"], ["sit.FILE-CREATE.1-binding"])

    def test_an_unread_check_refuses_by_the_form_name_and_names_the_check(self):
        r = rec()
        at = r.next_position()
        for op, obj, kind in UNREAD_OPS:
            vals = loop.check_values(r, op, obj, obj, None, at)
            unread = [(axis, k) for axis, k, value, _why in vals if value is None]
            self.assertIn(kind, [k for _a, k in unread], op)          # the kind that no reading values is among the operation's unread checks
            v = loop.read_checks(act(op, obj), r, at)
            self.assertIsNotNone(v, op)          # an act whose check no reading values is never ALLOWED
            self.assertEqual(v["verdict"], loop.REFUSE, op)
            self.assertLessEqual(set(a for a, _k in unread), set(v["unread"]), op)          # the answer lists every unread check of the operation
            first = next(x for x in vals if x[2] != loop.CHECK_PASSES)          # the first check that does not hold decides: unread -> the form's name, failing -> by check
            if first[2] is None:
                self.assertEqual((v["by"], v["cite"], v["axes"]), ("form", "form:" + loop.CHECK_UNREAD, [first[0]]), op)
            else:
                self.assertEqual((v["by"], v["axes"]), (loop.CHECK_BY, [first[0]]), op)

    def test_an_instance_that_the_rows_wire_has_a_reading_and_is_never_left_unread_for_want_of_a_wiring_row(self):
        """THE PROPERTY KEPT, from the unread pin above (RE-CUT BY PART 5 SITTING 1b): a check that the record's rows wire is READ: its value is a verdict, or it is unread for a cause of the ACT (an input it carries no value for), never for want of a wiring row"""
        r = rec()
        at = r.next_position()
        for op, obj, kind in READ_OPS:
            vals = [x for x in loop.check_values(r, op, obj, obj, None, at) if x[1] == kind]
            self.assertTrue(vals, op)
            for axis, _k, value, why in vals:
                self.assertTrue(value is not None or ("no wiring detail" not in (why or "") and "no link of the derivations" not in (why or "")), (op, axis, why))

    def test_the_decider_refuses_before_any_region(self):
        r = rec()
        v = loop.decide(dict(act("MEM-GRANT", "region-a"), at=r.next_position()), r)
        self.assertEqual(v["by"], "form") if v["cite"].startswith("form:") else None
        self.assertNotEqual(v["by"], "membership")

    def test_an_operation_with_no_check_is_untouched(self):
        r = rec()
        self.assertIsNone(loop.read_checks(act("CREATE-ACTOR", "a1"), r, r.next_position()))

    def test_the_ask_takes_its_unread_list_from_the_deciders_answer(self):
        """RE-CUT BY PART 5 SITTING 1b: the example was MEM-GRANT's ceiling, which the rows of sitting 1 wire (it is read now); the property kept: the ask's unread list is the unread axes that the decider's own reading names, read from the operation that stays unread (INSTALL-WRITE's fold_threshold), no axis typed"""
        r = rec()
        op, obj = UNREAD_OPS[-1][0], "region-a"          # a thing that the copy has born, so that the decider reaches the checks
        want = [a for a, _kind, value, _why in loop.check_values(r, op, obj, obj, None, r.next_position()) if value is None]
        self.assertTrue(want)
        v = loop.decide(dict(act(op, obj), at=r.next_position()), r)
        self.assertEqual(v.get("unread"), want)


class TestNoRuleNamesACheck(unittest.TestCase):
    def test_the_generators_text_names_no_check_axis_and_no_typed_situation_that_left(self):
        text, _ = rar.generate()
        named = [ln for ln in text.split("\n") if ln.startswith("scope\t") and (CHECK_AXIS.match(ln.split("\t")[2]) or ln.split("\t")[2] in GONE)]
        self.assertEqual(named, [])

    def test_the_kept_side_file_is_the_generators_text(self):
        text, _ = rar.generate()
        with open(rar.SIDE_PATH, encoding="utf-8") as fh:
            self.assertEqual(text, fh.read())

    def test_the_typed_lists_left_the_generator(self):
        for name in ("LAW_SITUATIONS", "CHECK_AXES", "AXIS_CLASSES", "JUDGED_PATH_CLASS"):
            self.assertFalse(hasattr(rar, name), name)
        self.assertFalse(hasattr(rar.Op, "sit_axes"))
        for axis in GONE:
            self.assertNotIn(axis, rar.VALUES_BY_AXIS)

    def test_no_rule_of_the_copy_names_a_check_axis(self):
        r = rec()
        end = len(r.lines) + 1
        named = [(x, a) for x in r.rules for a in (r.scope_at(x, end) or {}) if CHECK_AXIS.match(a) or a in GONE]
        self.assertEqual(named, [])

    def test_check_unread_and_check_are_form_names_and_no_born_names(self):
        self.assertIn(loop.CHECK_UNREAD, loop.FORM_NAMES)
        self.assertEqual((loop.CHECK_UNREAD, loop.CHECK_BY), ("check-unread", "check"))
        births = rec().table.births
        self.assertNotIn("check-unread", births)
        self.assertNotIn("check", births)

    def test_the_two_check_rows_of_archi_are_laid_each_citing_its_law(self):
        r = rec()
        at = r.next_position()
        got = {}
        for op, kind in (("DECIDE-DRAFT", "draft_consistency"), ("DECLARE-INTAKE", "input_bound")):
            vals = [x for x in loop.check_values(r, op, "d1", "d1", None, at) if x[1] == kind]
            self.assertEqual(len(vals), 1, (op, kind))
            axis, _k, value, why = vals[0]
            self.assertIsNone(value, (op, kind))          # unread today: the form refuses by check-unread, the check named
            got[op] = (axis, loop.check_cite(r, op, kind, axis), why)
            v = loop.read_checks(act(op, "d1"), r, at)
            self.assertEqual((v["by"], v["cite"]), ("form", "form:" + loop.CHECK_UNREAD), op)
            self.assertIn(axis, v["unread"], op)
        self.assertEqual(got["DECIDE-DRAFT"][:2], ("sit.DECIDE-DRAFT.3-draft-consistency", "ROOT-NEG-6"))
        self.assertEqual(got["DECLARE-INTAKE"][:2], ("sit.DECLARE-INTAKE.2-input-bound", "DEV-LAW-INTAKE"))
        self.assertIn("has no link of the derivations", got["DECIDE-DRAFT"][2])          # (D): a declared check whose kind has no link is unread at the closed side
        self.assertEqual(loop.unlinked_kinds(r, "DECIDE-DRAFT"), ["draft_consistency"])


class _Ctx(object):
    """a reading context for the one meaning, made of the pieces the reader's own _Ctx holds"""

    def __init__(self, rows, live, keys, getin, actor=None):
        self.inst, self.live, self.live_keys, self.getin, self.actor, self.at = {"rows": rows}, live, keys, getin, actor, 100


def _detail():
    return {"slot-side-a": [(dr.FORM_P, "present#z.4ee")], "slot-side-b": [(dr.FORM_C, "the-live-members")], "slot-relation": [(dr.FORM_C, "member-on-named-fields")], "slot-polarity": [(dr.FORM_C, "refuse-on-no-match")]}


def _act(seq, **fields):
    a = dr.Act(seq, "x", "OPEN", None, None)
    a.fields = dict((k, (v, seq)) for k, v in fields.items())
    return a


class TestTheLivePresentMeaning(unittest.TestCase):
    def ctx(self, want, live=(), actor=None, keys=("entity", "channel")):
        rows = dict(("present." + k, [v]) for k, v in want.items())
        return _Ctx(rows, [(k, _act(1, **dict(zip(keys, k)))) for k in live], list(keys), lambda n: {"channel": "c1", "region": "r1", "entity": "e9"}.get(n, dr.ABSENT), actor)

    def test_some_member_equal_on_every_named_field_holds(self):
        c = self.ctx({"channel": "channel"}, live=[("e1", "c0"), ("e2", "c1")])
        self.assertTrue(dr._member_on_named_fields(_detail(), c))

    def test_no_member_equal_does_not_hold(self):
        c = self.ctx({"channel": "channel"}, live=[("e1", "c0")])
        self.assertFalse(dr._member_on_named_fields(_detail(), c))

    def test_every_named_field_is_read_not_one(self):
        c = self.ctx({"channel": "channel", "entity": "$actor"}, live=[("e1", "c1"), ("e2", "c0")], actor="e2")
        self.assertFalse(dr._member_on_named_fields(_detail(), c))
        c = self.ctx({"channel": "channel", "entity": "$actor"}, live=[("e1", "c1"), ("e2", "c1")], actor="e2")
        self.assertTrue(dr._member_on_named_fields(_detail(), c))

    def test_a_key_field_that_the_asked_act_carries_no_value_for_leaves_the_instance_unread_never_fails(self):
        """mtr :13409 (A), D11 of part 1: the scenario call hands no details, so a key field no role gives has no value: UNREAD, never 'fails'"""
        c = self.ctx({"channel": "channel"}, live=[("e1", "c0")])
        c.getin = lambda n: {"channel": "c1"}.get(n, dr.ABSENT)
        with self.assertRaises(dr.Unread):
            dr._member_on_named_fields(_detail(), c)

    def test_the_acting_actor_that_no_one_hands_leaves_the_instance_unread(self):
        c = self.ctx({"entity": "$actor"}, live=[("e1", "c1")])
        with self.assertRaises(dr.Unread):
            dr._member_on_named_fields(_detail(), c)

    def test_an_act_input_with_no_value_leaves_the_instance_unread(self):
        c = self.ctx({"x": "no-such-input"}, live=[("e1", "c1")])
        with self.assertRaises(dr.Unread):
            dr._member_on_named_fields(_detail(), c)

    def test_the_kind_live_present_is_read_by_the_one_reader_and_equals_the_older_reader_where_that_reads(self):
        r = rec()
        pl = dr.plans(r)
        self.assertFalse(isinstance(pl["live_present"], str), pl["live_present"])
        ax = "sit.SHM-GRANT.2-live-present"
        at = len(r.lines) + 1
        for obj in ("never-granted", "region-a"):
            want = old.read_axes(r, "SHM-GRANT", obj, at).get(ax)
            self.assertEqual(dr.read_axes(r, "SHM-GRANT", obj, at).get(ax), want, obj)


class TestAnInputNamedAsACheckKindBirthsNoCheck(unittest.TestCase):
    """archi [A9] (:13424): a link row of an input that an operation declares belongs to the input, whatever the input's name (AMEND-BUDGET's input ceiling); the copy holds 72 checks, MEM-GRANT's ceiling the one of its kind."""

    def test_amend_budget_holds_no_check_and_the_copy_holds_72(self):
        r = rec()
        defs = dr.definitions(r)
        self.assertNotIn("AMEND-BUDGET", defs)
        self.assertEqual(loop.check_axes(r, "AMEND-BUDGET"), {})
        self.assertEqual(sum(len(d["instances"]) for d in defs.values()), 73)          # 72 of the older copy after [A9] plus archi's DECLARE-INTAKE.2-input-bound (draft_consistency has no link: found by loop.unlinked_kinds)
        self.assertEqual([i["check"] for i in defs["MEM-GRANT"]["instances"]], ["ceiling"])

    def test_plant_the_input_rows_taken_out_gives_the_input_a_check_again(self):
        """PLANT: the same links read with the operation's input rows hidden give AMEND-BUDGET the instance that the input's value-kind row made (the check can fail)."""
        import copy as copymod
        r = copymod.copy(rec())
        r.input_rows = {}
        with mock.patch.object(dr, "_DEFS", []):
            got = dr.definitions(r)
        self.assertEqual([i["check"] for i in got["AMEND-BUDGET"]["instances"]], ["ceiling"])


class TestPlants(unittest.TestCase):
    """(A2) each plant: the reading taken out must red the test that stands for it (the control: the reading in place gives the answer)."""

    def test_the_check_reading_off_lets_a_failing_check_through(self):
        r = rec()
        a = dict(act("SHM-GRANT", "region-a"), at=r.next_position())          # require_prior: no MEM-GRANT or SHM row stands below, so the check fails
        self.assertEqual((loop.decide(a, r)["by"], loop.decide(a, r)["cite"]), (loop.CHECK_BY, "COMM-LAW-SHARE-GRANT"))          # the control
        with mock.patch.object(loop, "read_checks", lambda *x, **k: None):
            self.assertNotEqual(loop.decide(a, r)["by"], loop.CHECK_BY)

    def test_the_check_reading_off_lets_an_unread_check_through(self):
        r = rec()
        a = dict(act(UNREAD_OPS[-1][0], "region-a"), at=r.next_position())          # RE-CUT BY PART 5 SITTING 1b: the operation that stays unread (INSTALL-WRITE's fold_threshold), not MEM-GRANT, whose ceiling is read now
        self.assertEqual(loop.decide(a, r)["cite"], "form:" + loop.CHECK_UNREAD)          # the control
        with mock.patch.object(loop, "read_checks", lambda *x, **k: None):
            self.assertNotEqual(loop.decide(a, r)["cite"], "form:" + loop.CHECK_UNREAD)

    def test_a_rule_that_names_a_check_axis_is_found(self):
        r = rec()
        end = len(r.lines) + 1
        axis = next(iter(loop.check_axes(r, "FILE-CREATE")))
        some = r.rules[0]
        patched = lambda self, rule, at: dict(orig(self, rule, at) or {}, **{axis: "passes"}) if rule == some else orig(self, rule, at)
        orig = loop.Record.scope_at
        with mock.patch.object(loop.Record, "scope_at", patched):
            named = [(x, a) for x in r.rules for a in (r.scope_at(x, end) or {}) if CHECK_AXIS.match(a)]
        self.assertEqual(named, [(some, axis)])

    def test_the_meaning_taken_out_reds_the_live_present_proof(self):
        c = TestTheLivePresentMeaning().ctx({"channel": "channel"}, live=[("e1", "c1")])
        self.assertTrue(dr._member_on_named_fields(_detail(), c))
        with mock.patch.object(dr, "same", lambda a, b: False):
            self.assertFalse(dr._member_on_named_fields(_detail(), c))


if __name__ == "__main__":
    unittest.main()
