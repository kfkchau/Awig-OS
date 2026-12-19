# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a template that the chain lays as a label is read by the one reader as the label's own name; the budget that an AMEND-BUDGET row sets is then a bound that the ceiling reads).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P5E - A LABEL-NAMED TEMPLATE IS READ (part 5, sitting 1e; archi's marks [A4] and R22): tools/constitution/derivation_reader.py (label_text, RecordSource.text_of),
tools/refound/table_gen.py (part five-e lays the three interpolated templates as labels named by their text and part five lays the word of each copy landing as a label; their own tests carry their pins).
(plan text planning/exec/AWIG-SW6E-PART-5-A-PROGRAM-ACTS-THROUGH-THE-ONE-ENTRY-AN-ACTS-INPUTS-ARE-ROWS.md, its marked lines [A4]; the sitting's order, mtr board :13601).
THE ACCEPTANCE, each one a check with its plant (a change that the same check must refuse; the unturned tool is green):
(1) a template that the record holds as a LABEL (a detail whose value names a thing that is no blob) is read as the label's own name: the template 'budget:{holder}' computes 'budget:web' for the holder web, and 'law:mem-budget:{holder}' computes 'law:mem-budget:web'; a blob's name, a hash, a number
and an empty name are no text, so the template then reads UNREAD, never a guessed text.
(2) with the template readable, the ceiling over a budget that AMEND-BUDGET sets equals the old check's model over random budgets, grants and evictions (300 cases), in the reader's own world (the rows of the chain's record as the reader holds them) with the source's text reader of the chain's record.
(3) in the chain's own record (the kept copy, or the copy that AWIG_SHELL_COPY names): a grant over a standing budget is NEVER allowed, read or unread (the closed side of [A4]); where the copy lays the templates as labels (the chain of this sitting) the budget IS read: a grant over it is refused by the check's own law MEM-LAW-BUDGET,
a grant under it is allowed, the copy of the ceiling into the field value is read from the landing row, the two named acts of the recording (c366, a grant that the budget cannot hold; c363, a negative request) are refused, and the reading equals the old model over random budgets.
(4) THE ORDER's (c), kept as a probe of an OPEN side: CREATE-RULE declares rule_id, yet the founding's rules are rows of the word draft-rule and bear no policy key or value, so the rules in force hold none of them (raised to mtr; re-cut when the reading of them stands).
THE BINDING READ FOR tests/suite_classes.py is the reader's path: tools/constitution/derivation_reader.py."""
import os
import random
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
from tools.constitution import derivation_reader as dr   # noqa: E402
import test_awigos_sw6e_p5a_an_acts_inputs_are_rows as P5A   # noqa: E402
import test_awigos_sw6e_p5c_a_free_word_is_a_label_and_a_derived_field_is_computed as P5C   # noqa: E402

Plant, red = P5C.Plant, P5C.red
ORIG_LIST_SOURCE = dr.ListSource


class LabelWorld(ORIG_LIST_SOURCE):
    """the reader's own world with the TEXT READER of the chain's record: the rows are given as a list, the template's text is read as RecordSource.text_of reads it (a label's own name; a blob or a hash is no text)"""
    text_of = dr.RecordSource.text_of

    def __init__(self, *a, **k):
        ORIG_LIST_SOURCE.__init__(self, *a, **k)
        self.record = types.SimpleNamespace()


class swap(object):
    def __enter__(self):
        dr.ListSource = LabelWorld
        return self

    def __exit__(self, *a):
        dr.ListSource = ORIG_LIST_SOURCE


# ---------------------------------------------------------------- (1) the text of a label-named template
def check_label_text():
    for v in ("budget:{holder}", "law:mem-budget:{holder}"):
        assert dr.label_text(v) == v, v
    assert dr.label_text("budget:{holder}#z.3Pv") == "budget:{holder}", "a name that the table holds twice is written name#id for its second birth: the text is the name without it"
    assert dr.landing_field("lands-in:value") == "value" and dr.landing_field("lands-in:value#z.3Pv") == "value" and dr.landing_field("lands-in:value") == "value" and dr.landing_field("value") == "value"
    for v in ("blob:636abb7884db", dr.RawText("1c"), dr.RawText("sha256:" + "0" * 64), 7, None, ""):
        assert dr.label_text(v) is None, v
    src = object.__new__(dr.RecordSource)
    src.record = types.SimpleNamespace()
    assert src.text_of("budget:{holder}") == "budget:{holder}", "the record has no reader of a blob: a label's name is its text"
    assert src.text_of("blob:636abb7884db") is None, "a blob's name is no text"
    src.record = types.SimpleNamespace(text_of=lambda v: "READ:" + v)
    assert src.text_of("blob:636abb7884db") == "READ:blob:636abb7884db", "a record that hands a reader of its blobs keeps it"


def check_a_label_named_template_computes_the_rules_identity_and_key():
    with swap():
        src, pos = P5C.amend_world([("web", 100), ("db", 7)], [])
    acts = src.acts("AMEND-BUDGET")
    assert [a.object for a in acts] == ["web", "db"], [a.object for a in acts]
    at = pos + 5
    assert dr.derived_field(src, acts[0], "policy_key", at) == "budget:web"
    assert dr.derived_field(src, acts[0], "rule_id", at) == "law:mem-budget:web"
    assert dr.derived_field(src, acts[1], "policy_key", at) == "budget:db"
    assert dr.derived_field(src, acts[0], "value", at) == P5A.num(100), "the copy of the ceiling"


def check_a_blob_named_template_is_unread():
    with swap():
        src, pos = P5C.amend_world([("web", 10)], [], tpl=("blob:636abb7884db", "blob:d6eb4b700f86"))
    try:
        dr.derived_field(src, src.acts("AMEND-BUDGET")[0], "policy_key", pos + 5)
    except dr.Unread:
        return
    raise AssertionError("a blob-named template was read as a text")


def check_the_ceiling_over_label_named_templates_equals_the_old_check():
    with swap():
        n = P5C.check_reading_equals_the_old_check_over_random_budgets()
        assert P5C.run_amend([("web", 100)], [], ("web", "r1", 150), "web") is False
        assert P5C.run_amend([("web", 100)], [], ("web", "r1", 50), "web") is True
    return n


# ---------------------------------------------------------------- (3) the chain's own record
STATE = {}


def readable():
    """whether the copy lays the AMEND-BUDGET templates as labels: the template's detail on the operation's definition row names a thing that is no blob"""
    if "r" not in STATE:
        bd = P5C.kept()
        d = dr.RecordSource(bd["record"]).derivation("AMEND-BUDGET", "policy_key", len(bd["lines"]) + 1)
        STATE["r"] = d is not None and d[0] == "tpl" and d[1] is not None
    return STATE["r"]


BUDGET = ("AMEND-BUDGET", "SYSTEM", "web", {"holder": "web", "ceiling": 100})


def check_the_chains_budget_is_read_or_closed():
    bd = P5C.world([BUDGET])
    over, under = P5C.grant(bd, 150), P5C.grant(bd, 50)
    assert over["verdict"] == "REFUSE", ("a grant over a standing budget is never allowed", over)
    if readable():
        assert (over["cite"], under["verdict"]) == ("MEM-LAW-BUDGET", "ALLOW"), (over, under)
        src = dr.RecordSource(bd["record"])
        assert src.derivation("AMEND-BUDGET", "policy_key", bd["at"]) == ("tpl", "budget:{holder}")
        assert src.derivation("AMEND-BUDGET", "rule_id", bd["at"]) == ("tpl", "law:mem-budget:{holder}")
        assert src.derivation("AMEND-BUDGET", "value", bd["at"]) == ("copy", "ceiling"), "the landing row of the copy reads as the field value, the input ceiling"
        assert P5C.grant(P5C.world([BUDGET, ("AMEND-BUDGET", "SYSTEM", "web", {"holder": "web", "ceiling": 200})]), 150)["verdict"] == "ALLOW", "a later budget of the holder replaces the bound"
        assert P5C.grant(bd, 150, holder="db")["verdict"] == "ALLOW", "the budget of web bounds web only"
    else:
        assert under["verdict"] == "REFUSE" and under["cite"] == "form:check-unread", under


def check_the_two_acts_of_the_recording_named_at_a0():
    """c366: web holds 100 of 100 and asks 1 more; c363: a request of -5 after the budget row"""
    # the regions are things of the world (born by an earlier act's row): an asked act on a region that no row bears is refused by form, which would hide the ceiling
    full = P5C.world([BUDGET, ("MEM-GRANT", "SYSTEM", "r1", {"region": "r1", "holder": "web", "size": 100}), ("MEM-GRANT", "SYSTEM", "r2", {"region": "r2", "holder": "web", "size": 0})])
    c366 = P5C.ask(full, "MEM-GRANT", "SYSTEM", "r2", {"region": "r2", "holder": "web", "size": 1})
    c363 = P5C.grant(P5C.world([BUDGET, ("MEM-GRANT", "SYSTEM", "r0", {"region": "r0", "holder": "web", "size": 0})]), -5, region="r0")
    assert c366["cite"] != "form:not-a-thing-of-the-axis" and c363["cite"] != "form:not-a-thing-of-the-axis", (c366, c363)
    assert c366["verdict"] == "REFUSE" and c363["verdict"] == "REFUSE", (c366, c363)
    if readable():
        assert c366["cite"] == "MEM-LAW-BUDGET", c366
        assert c363["cite"] == "MEM-LAW-BUDGET", c363
    else:
        assert c366["cite"] == "form:check-unread", c366


def check_the_chains_reading_equals_the_old_model_over_random_budgets():
    if not readable():
        return 0
    rng = random.Random(7)
    n = 0
    for _ in range(25):
        holders = ("web", "db")
        budgets = [(rng.choice(holders), rng.randint(1, 30)) for _ in range(rng.randint(1, 2))]
        events = []
        for _ in range(rng.randint(0, 3)):
            events.append(("grant", rng.choice(holders), rng.choice(("r1", "r2", "r3")), rng.randint(0, 12)) if rng.random() < 0.7 else ("evict", rng.choice(("r1", "r2", "r3"))))
        asked = (rng.choice(holders), rng.choice(("r1", "r2", "r3")), rng.randint(0, 14))
        earlier = [("AMEND-BUDGET", "SYSTEM", h, {"holder": h, "ceiling": v}) for h, v in budgets]
        for e in events:
            if e[0] == "grant":
                earlier.append(("MEM-GRANT", "SYSTEM", e[2], {"region": e[2], "holder": e[1], "size": e[3]}))
            else:
                earlier.append(("MEM-EVICT", "SYSTEM", e[1], {"region": e[1]}))
        bd = P5C.world(earlier)
        got = P5C.grant(bd, asked[2], holder=asked[0], region=asked[1])["verdict"] == "ALLOW"
        want = P5A.model([("budget:" + h, v, False) for h, v in budgets], events, asked, "web")          # the world lays every earlier act as a row, as the model counts every event
        assert got == want, (budgets, events, asked, got, want)
        n += 1
    return n


def check_the_founding_rules_do_not_reach_the_rules_in_force():
    """THE ORDER's (c), the first check and its answer, kept as a probe: CREATE-RULE declares rule_id, yet the founding's 95 rules are rows of the word draft-rule (the generator re-actions them), so no row of an operation that makes a rule stands for them
    and the rules in force hold none of them; the policy key and the value of the founding's eight policy rules are parameter rows that the lay holds ('a word with no birth row'), so no draft-rule row bears either field. AN OPEN SIDE, raised to mtr
    (the consistency check cannot see a founding rule; no recorded act names a founding policy key): when the reading of the founding's rules stands this probe is re-cut, with the reading's own checks."""
    bd = P5C.kept()
    src = dr.RecordSource(bd["record"])
    at = len(bd["lines"]) + 1
    assert src.declares("CREATE-RULE", "rule_id") is True
    assert "CREATE-RULE" in src.rule_ops(at) and "draft-rule" not in src.rule_ops(at), src.rule_ops(at)
    assert src.acts("CREATE-RULE") == [], "no row of the operation CREATE-RULE stands in the founding"
    drafts = src.acts("draft-rule")
    assert len(drafts) > 0 and all("policy_key" not in a.fields for a in drafts), "the founding's rule rows bear no policy key: the lay holds the parameter rows that carry it"


# ---------------------------------------------------------------- the plants
def plant_draft_rows_are_rule_rows(p):
    real = dr.Source.rule_ops
    p.turn(dr.Source, "rule_ops", lambda self, at: real(self, at) + ["draft-rule"])


def plant_landing_label_unread(p):
    p.turn(dr, "landing_field", lambda v: dr.plain(v))          # the label of a copy's landing row is read as its whole name: the copy is lost


def plant_label_text_none(p):
    p.turn(dr, "label_text", lambda value: None)          # the one reader reads no label as a text: the template reads UNREAD


def plant_blob_named_as_text(p):
    p.turn(dr, "label_text", lambda value: value if isinstance(value, str) else None)          # a blob's name read as its text


def plant_derivation_absent(p):
    P5C.plant_derivation_absent(p)


class TestLabelText(unittest.TestCase):
    def test_a_label_names_its_text_and_a_blob_or_a_hash_names_none(self):
        check_label_text()
        self.assertTrue(red(check_label_text, plant_label_text_none), "a label read as no text is refused")
        self.assertTrue(red(check_label_text, plant_blob_named_as_text), "a blob's name read as its text is refused")

    def test_a_label_named_template_computes_the_rules_identity_and_key(self):
        check_a_label_named_template_computes_the_rules_identity_and_key()
        self.assertTrue(red(check_a_label_named_template_computes_the_rules_identity_and_key, plant_label_text_none), "the one reader changed back (a label is no text) is refused")
        self.assertTrue(red(check_a_label_named_template_computes_the_rules_identity_and_key, plant_derivation_absent), "a derived field read as absent is refused")

    def test_a_blob_named_template_stays_unread(self):
        check_a_blob_named_template_is_unread()
        self.assertTrue(red(check_a_blob_named_template_is_unread, plant_blob_named_as_text), "a blob read as a text is refused")

    def test_the_ceiling_over_label_named_templates_equals_the_old_check(self):
        self.assertGreaterEqual(check_the_ceiling_over_label_named_templates_equals_the_old_check(), 300)
        self.assertTrue(red(check_the_ceiling_over_label_named_templates_equals_the_old_check, plant_label_text_none), "the budget unread (every grant refused) is refused by the equality with the old check")


class TestChainsOwnRecord(unittest.TestCase):
    def test_the_open_side_the_founding_rules_are_not_in_the_rules_in_force(self):
        check_the_founding_rules_do_not_reach_the_rules_in_force()
        self.assertTrue(red(check_the_founding_rules_do_not_reach_the_rules_in_force, plant_draft_rows_are_rule_rows), "the draft rows read as rule rows (the open side closed by a typed word) is refused here, to be re-cut with its own checks")

    def test_a_grant_over_a_standing_budget_is_never_allowed_and_a_readable_budget_is_read(self):
        check_the_chains_budget_is_read_or_closed()
        self.assertTrue(red(check_the_chains_budget_is_read_or_closed, plant_derivation_absent), "the budget passing as 'no bound' is refused, read or unread")
        if readable():
            self.assertTrue(red(check_the_chains_budget_is_read_or_closed, plant_label_text_none), "the one reader changed back is refused in the chain's own record")
            self.assertTrue(red(check_the_chains_budget_is_read_or_closed, plant_landing_label_unread), "the landing label read as its whole name (the copy lost) is refused in the chain's own record")

    def test_the_two_acts_of_the_recording_that_the_reading_moves(self):
        check_the_two_acts_of_the_recording_named_at_a0()
        self.assertTrue(red(check_the_two_acts_of_the_recording_named_at_a0, plant_derivation_absent), "a grant over the budget allowed (c366) is refused")

    def test_the_chains_reading_equals_the_old_model(self):
        n = check_the_chains_reading_equals_the_old_model_over_random_budgets()
        if readable():
            self.assertGreaterEqual(n, 25)
            self.assertTrue(red(check_the_chains_reading_equals_the_old_model_over_random_budgets, plant_derivation_absent), "the budget passing as 'no bound' is refused by the equality")


if __name__ == "__main__":
    unittest.main()
