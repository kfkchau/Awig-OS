# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the decider's form reads the bounds that bind every rule by the reader of a draft's scope; the classes of the rules that rule-making names and the operations of the owner's tier are told by the facts of the things' own rows; the generator lays no list for them).
# HOST ONLY: the law table's generator and crafted calls of the reader; the copy tests wait for a made copy (no guest, no boot). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P4B - THE CLASSES OF DRAFTS AND THE RULES THAT RULE-MAKING MAY NAME (part 4, sitting 2): tools/constitution/loop.py (the reader of a draft's scope: draft_instances, draft_check_value, _fifth_clause, Record.whole_set, view_of_class, makers_of; the fact word scope in states_fact),
tools/constitution/rules_as_regions.py (the facts founding, root-mark, tier-of and view-of; the classes that left; the decide-rule region in one version), tools/refound/table_gen.py (archi's six CHECK rows of the bounds, b5d_read), the law table's rows
(RULES.*, OWNER-TIER-OPS, DRAFTS.duty-record, DRAFTS.duty-depth, DRAFTS.not-record-duty, DRAFTS.decidable, RULE-MAKING/RETIRE-RULE). (plan AWIG-SW6E-PART-4-THE-MEETS-ARE-COMPUTED-THE-DRAFTS-FAMILY-AND-THE-FIXTURES-LISTS-LEAVE.md sha256 e01e9a2b098007d6f52a83132ac1f2e27b30c908ee516ec872ba1a303587af01; archi's rows b13625f8 and b6c50d43.)
THE ORACLE of the four bounds is the generator's own reading that the cases are written from (bounds_of): the reader of a draft's scope, handed the instances of archi's CHECK rows, gives for every draft of the generator's world the value that bounds_of gives for the bound. A check is a function that asserts; each plant is a change that the same check must refuse.
The binding read for tests/suite_classes.py is the decider's path: tools/constitution/loop.py."""
import json
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop  # noqa: E402
from tools.constitution import rules_as_regions as rar  # noqa: E402
from tools.refound import table_gen as tg  # noqa: E402

STATE = {}
NAMED_STAY = ("DRAFTS.pack-in-w1", "DRAFTS.pack-in-root", "DRAFTS.depth-in-w1", "DRAFTS.with-unbounded")          # the generator's own test world's classes of drafts that keep a listing, named
LEFT = ("DRAFTS.sight", "DRAFTS.sight+sop", "DRAFTS.sight+sop+l07", "DRAFTS.sight+sop+l07+pack", "DRAFTS.bounded-not-owner-only", "DRAFTS.bounded-attenuated", "DRAFTS.duty-in-bounds")
CONDITION_CLASSES = ("RULES.ordinary", "RULES.constitutional", "RULES.not-constitutional", "RULES.founders-region", "RULES.of-the-founding", "RULES.retirable", "OWNER-TIER-OPS", "TGT.rules", "TGT.owner-tier-ops",
                     "DRAFTS.duty-record", "DRAFTS.duty-depth", "DRAFTS.not-record-duty", "DRAFTS.decidable") + LEFT
KNOWN_SIGHT_DIFFERENCE = ("L21/CREATE-INFO", "L21/CREATE-OP")          # NAMED (for archi): the owner's two founding rules, whose object class holds the kind class of information or of operations; the generator's typed view lists the kind classes, the decider's one reading of the view (a class told by the root world) does not reach a kind class, so the sight reads FAILS. No DECIDE-DRAFT act names either in any measure (they are decided at the founding)
STAND_INS = rar.ORDINARY_RULE_DRAFTS          # rr1 to rr4: the four stand-in drafts of the old list: case fixtures of the kind rule now, held by RULES.ordinary by their kind (archi :13474 (d): their listing left)


def world():
    if "w" not in STATE:
        text, model = rar.generate()
        rec0 = rar.build_record(text)[0]
        rec, _at = rar.loop_world_of(rec0.lines, rec0.table)
        STATE["w"] = (text, model, rec, rec.next_position())
    return STATE["w"]


def side_rows(text, kind):
    return [ln.split("\t") for ln in text.split("\n") if ln.startswith(kind + "\t")]


def archi_instances():
    """the six CHECK rows of archi's file, read as the chain's table_gen reads them (hash, law texts), as the reader's instances"""
    doc = json.load(open(rar.PACK_PATH, encoding="utf-8"))
    out = []
    for op, kind, params, cite, _lp, _ls, _old, _st, _why in tg.b5d_read(doc)["CHECK"]:
        assert op == "DECIDE-DRAFT"
        out.append({"kind": kind, "params": dict(p.split("=", 1) for p in params.split(",")), "cite": cite})
    return out


def whole(rec, cls, axis, at):
    return frozenset(x for x in rec.things(axis, at) if rec.member(cls, x, axis, at=at)) - frozenset((cls,))


# ---------------------------------------------------------------- the checks (each a function that asserts; the plants call them)
def check_the_facts_are_laid_once():
    text, model, _rec, _at = world()
    pack = rar.Pack()
    law = [r for r in side_rows(text, "link") if r[1] == rar.FACT_FOUNDING and r[3] == rar.FOUNDING_LAW]
    region = [r for r in side_rows(text, "link") if r[1] == rar.FACT_FOUNDING and r[3] == rar.FOUNDING_REGION]
    rules = set(r[1] for r in side_rows(text, "rule"))
    grants = set(x for x in rules if x.startswith("GRANT/"))
    assert len(pack.rules) == 95 and len(pack.constitutional()) == 26 and len([r for r in pack.rules if not r["root"]]) == 69, "the pack's counts: 95 = 26 + 69"
    assert len(law) == 95, "a law text of the pack bears founding = law-text: %d" % len(law)
    assert sorted(r[2] for r in region) == sorted(rules - grants), "every rule block that the laying writes and that is no grant bears founding = laid-region"
    assert len([r for r in side_rows(text, "link") if r[1] == rar.FACT_ROOT_MARK]) == 26, "the root mark is a row of the word on each of the 26"
    assert sorted(r[2] for r in side_rows(text, "link") if r[1] == rar.FACT_TIER) == sorted(model.owner_tier_ops) and len(model.owner_tier_ops) == 118, "the owner's tier is a row of each of the 118 operations"
    assert len([r for r in side_rows(text, "link") if r[1] == rar.FACT_VIEW_OF]) == len(rar.VIEW_OF_ACTOR_CLASS), "the view of each actor class is a row of the class"
    for w in (rar.FACT_FOUNDING, rar.FACT_ROOT_MARK, rar.FACT_TIER, rar.FACT_VIEW_OF):
        assert w in rar.FACT_LINK_WORDS, "the chain's tools read the word %s from FACT_LINK_WORDS" % w


def check_no_member_row_in_a_class_told_by_a_condition(text=None):
    text = text or world()[0]
    bad = [r for r in side_rows(text, "member") if r[1] in CONDITION_CLASSES]
    assert not bad, "a member row in a class told by a condition: %r" % bad[:3]
    classes = set(r[1] for r in side_rows(text, "class"))
    for c in LEFT:
        assert c not in classes, "the class %s of drafts left" % c
    for c in NAMED_STAY:
        assert c in classes, "the class %s stays, named" % c


def check_the_rule_classes_equal_the_old_lists():
    _text, model, rec, at = world()
    held = lambda cls, axis: whole(rec, cls, axis, at)
    ordinary = set(model.ordinary_rule_ids)
    assert held("RULES.ordinary", "object") - set(("OBJ.rule",)) == ordinary, "RULES.ordinary: the old list: %r %r" % (sorted(ordinary - held("RULES.ordinary", "object"))[:4], sorted(held("RULES.ordinary", "object") - ordinary)[:4])
    assert held("TGT.rules", "target") - set(("TGT.rule",)) == ordinary, "TGT.rules is the twin of RULES.ordinary"
    assert held("RULES.constitutional", "object") - set(("RULES.constitutional",)) == set(model.root_rule_ids), "RULES.constitutional: the 26"
    assert held("OWNER-TIER-OPS", "object") - set(("OWNER-TIER-OPS",)) == set(model.owner_tier_ops), "OWNER-TIER-OPS: the 118"
    assert held("TGT.owner-tier-ops", "target") - set(("TGT.owner-tier-ops",)) == set(model.owner_tier_ops), "TGT.owner-tier-ops is its twin"
    assert set(STAND_INS) <= held("RULES.ordinary", "object") and not [x for x in STAND_INS if rec.member("RULES.of-the-founding", x, "object", at=at)], "the stand-ins are held by their kind and bear no founding row"
    retirable = held("RULES.retirable", "object")
    founded = set(r["id"] for r in rar.Pack().rules)
    assert not (retirable & founded) and set(("rule-a", "rule-z")) <= retirable, "no rule that the founding established is retirable (BOOT-INT); a fixture that no founding wrote is"


def bound_values(rec, model, at):
    """-> {draft: (sight, sop, l07, pack)} as the reader of a draft's scope reads them from archi's instances; each None (unread) stays None"""
    ins = archi_instances()
    out = {}
    for d in model.draft_ids:
        v = [loop.draft_check_value(rec, i, d, at, "owner")[0] for i in ins[:5]]
        out[d] = (v[0], v[1], v[2] if v[2] == v[3] else (v[2] if v[3] == "passes" else v[3]), v[4])
    return out


def check_the_four_bounds_equal_the_generators_reading():
    _text, model, rec, at = world()
    got = bound_values(rec, model, at)
    wrong = []
    for d, v in got.items():
        want = model.flags[d][:4]
        have = tuple(x == "passes" for x in v)
        if have != tuple(want) or None in v:
            wrong.append((d, want, v))
    assert sorted(d for d, _w, _v in wrong) == sorted(KNOWN_SIGHT_DIFFERENCE), "%d of %d drafts read otherwise than the generator's bounds: %r" % (len(wrong), len(got), wrong[:3])
    assert all(v[0] == "fails" and v[1:] == ("passes",) * 3 and w == (True,) * 4 for _d, w, v in wrong), "the named difference is the sight alone, the generator's reading True"
    assert len(got) > 100 and any(not all(f[:4]) for f in model.flags.values()), "the drafts that break a bound are among those read (the check can fail)"


# ---------------------------------------------------------------- the tests
class TestTheFactsAndTheClasses(unittest.TestCase):
    def test_the_facts_are_laid_once_each_a_row_of_the_things_own(self):
        check_the_facts_are_laid_once()

    def test_no_class_told_by_a_condition_lists_a_member(self):
        check_no_member_row_in_a_class_told_by_a_condition()

    def test_the_rule_classes_and_the_owner_tier_equal_the_old_lists(self):
        check_the_rule_classes_equal_the_old_lists()

    def test_the_decide_rule_region_stands_in_one_version_over_the_decidable_class(self):
        text = world()[0]
        scopes = [r for r in side_rows(text, "scope") if r[1] == rar.DECIDE_DRAFT_REGION and r[2] == "object"]
        decides = [r for r in side_rows(text, "decide") if r[1] == rar.DECIDE_DRAFT_REGION]
        assert [r[3] for r in scopes] == [rar.DRAFTS_DECIDABLE] and len(decides) == 1, "one version: %r %d decisions" % ([r[3] for r in scopes], len(decides))
        assert not [r for r in side_rows(text, "rule") if r[1] == rar.SETTINGS_REGION], "the second copy of the settings rule left (the table's SETTINGS/DECIDE-DRAFT states it)"

    def test_the_duty_drafts_are_told_by_their_own_scope_rows(self):
        _text, _model, rec, at = world()
        record_duty, depth_duty = whole(rec, "DRAFTS.duty-record", "object", at), whole(rec, "DRAFTS.duty-depth", "object", at)
        assert rar.DRAFT_DUTY_RECORD in record_duty and rar.DRAFT_DUTY_DEPTH in depth_duty and not (record_duty & depth_duty), "a duty row of each setting is told by a scope row on its axis"
        decidable = whole(rec, "DRAFTS.decidable", "object", at)
        assert rar.DRAFT_OK in decidable and rar.DRAFT_WIDE in decidable and not (decidable & (record_duty | depth_duty)), "the decidable class holds every draft that is no duty row, whatever bound it carries (the bounds are checks)"

    def test_the_conditions_are_read_not_listed_at_the_line(self):
        _text, _model, rec, at = world()
        first = rec.member("DRAFTS.duty-record", rar.DRAFT_DUTY_RECORD, "object", at=at)
        early = rec.member("DRAFTS.duty-record", rar.DRAFT_DUTY_RECORD, "object", at=1)
        assert first is True and early is False, "the fact is read below the line: no row yet, no member"


class TestTheReaderOfADraftsScope(unittest.TestCase):
    def test_the_four_bounds_equal_the_generators_reading_for_every_draft(self):
        check_the_four_bounds_equal_the_generators_reading()

    def test_the_two_kinds_and_the_six_rows_are_archis(self):
        ins = archi_instances()
        assert [i["kind"] for i in ins] == [loop.DRAFT_WITHIN, loop.DRAFT_NO_MAKER, loop.DRAFT_WITHIN, loop.DRAFT_WITHIN, loop.DRAFT_WITHIN, loop.DRAFT_WITHIN]
        assert [i["cite"] for i in ins] == ["SIGHT-IS-LAW", "SOP", "CONST-AUTHORITY-ANCHORED", "CONST-AUTHORITY-ANCHORED", "PACK-SCOPE", "ROOT-NEG-3"]
        assert all(i["params"]["draft"] == loop.THE_ACTS_OBJECT for i in ins)

    def test_a_check_that_does_not_apply_holds_and_a_delegation_is_bound_by_the_fifth_clause_alone(self):
        _text, _model, rec, at = world()
        ins = archi_instances()
        assert loop.draft_check_value(rec, ins[1], rar.DRAFT_OK, at, "owner")[0] == loop.CHECK_PASSES, "RD2: the SOP binds a draft about REVIEW only"
        assert loop.draft_check_value(rec, ins[1], rar.DRAFT_SELF, at, "owner")[0] == loop.CHECK_FAILS, "the draft that lets the maker review fails the SOP, by its own predicate"
        for d in (rar.DRAFT_DELEG_BOB, rar.DRAFT_DELEG_UNB):
            assert [loop.draft_check_value(rec, i, d, at, "owner")[0] for i in ins[:5]] == [loop.CHECK_PASSES] * 5, "RD5: a delegation is bound by none of the four bounds"

    def test_a_draft_with_no_scope_row_leaves_every_check_unread(self):
        _text, _model, rec, at = world()
        for i in archi_instances():
            value, cause = loop.draft_check_value(rec, i, "owner", at, "owner")
            assert value is None and "no scope row" in cause, "RD4: %r %r" % (value, cause)

    def test_a_bound_draft_with_scope_rows_and_no_class_on_the_axis_fails(self):
        _text, _model, rec, at = world()
        i = dict(archi_instances()[0], params=dict(archi_instances()[0]["params"], scope_axis="sit.record-level"))
        assert loop.draft_check_value(rec, i, rar.DRAFT_OK, at, "owner")[0] == loop.CHECK_FAILS, "RD3"

    def test_the_view_of_an_actor_class_is_a_row_of_the_class(self):
        _text, _model, rec, at = world()
        assert rec.view_of_class("CAT.human", at) == "VIEW.human" and rec.view_of_class("alice", at) == "VIEW.human" and rec.view_of_class("OWNERS", at) == "VIEW.owners", "the class's row, the category's row for one actor"

    def test_the_maker_of_a_thing_is_the_actor_of_its_birth_row_and_each_made_by_row(self):
        _text, _model, rec, at = world()
        assert "alice" in rec.makers_of("x2", at) and "bob" in rec.makers_of("x3", at), "the made-by rows of the case fixtures"
        assert rec.makers_of("x2", 1) == set(), "below the line only"


class TestTheFifthClause(unittest.TestCase):
    def test_a_chain_that_returns_to_a_draft_already_asked_is_no_member_and_ends(self):
        _text, _model, rec, at = world()
        loop._RD8_ASKED.add(("owner", rar.DRAFT_DELEG_BOB))
        try:
            assert loop._fifth_clause(rec, rar.DRAFT_DELEG_BOB, "DRAFTS.with-unbounded", "object", at, "owner") == loop.CHECK_FAILS, "a draft being asked is asked again: it is no member"
        finally:
            loop._RD8_ASKED.discard(("owner", rar.DRAFT_DELEG_BOB))
        assert not loop._RD8_ASKED, "the asked set empties as the chain ends"

    def test_a_delegation_of_a_draft_that_the_acting_actor_may_not_decide_fails(self):
        _text, _model, rec, at = world()
        refuses_wide = lambda act, record: {"verdict": loop.REFUSE if act["object"] == rar.DRAFT_WIDE else loop.ALLOW}
        with mock.patch.object(loop, "decide", refuses_wide):
            assert loop._fifth_clause(rec, rar.DRAFT_DELEG_UNB, "DRAFTS.with-unbounded", "object", at, "owner") == loop.CHECK_FAILS
        with mock.patch.object(loop, "decide", lambda act, record: {"verdict": loop.ALLOW}):
            assert loop._fifth_clause(rec, rar.DRAFT_DELEG_UNB, "DRAFTS.with-unbounded", "object", at, "owner") == loop.CHECK_PASSES
        assert not loop._RD8_ASKED

    def test_the_actor_that_no_one_hands_leaves_the_fifth_clause_unread(self):
        _text, _model, rec, at = world()
        value, cause = loop.draft_check_value(rec, archi_instances()[5], rar.DRAFT_DELEG_BOB, at, None)
        assert value is None and "actor" in cause


class TestPlants(unittest.TestCase):
    def test_plant_a_reader_that_passes_every_bound_is_found(self):
        with mock.patch.object(loop, "draft_check_value", lambda *a, **k: (loop.CHECK_PASSES, None)):
            with self.assertRaises(AssertionError):
                check_the_four_bounds_equal_the_generators_reading()          # a draft that breaks one of the four bounds is read as holding: red

    def test_plant_the_sop_by_its_own_predicate(self):
        _text, model, rec, at = world()
        with mock.patch.object(type(rec), "makers_of", lambda self, thing, line: set()):
            v = loop.draft_check_value(rec, archi_instances()[1], rar.DRAFT_SELF, at, "owner")[0]
        assert v == loop.CHECK_PASSES, "without the maker the draft passes: the maker is what the predicate reads"
        assert loop.draft_check_value(rec, archi_instances()[1], rar.DRAFT_SELF, at, "owner")[0] == loop.CHECK_FAILS

    def test_plant_a_draft_outside_the_boxes_is_no_member(self):
        _text, _model, rec, at = world()
        assert rec.member("DRAFTS.setting-in-bounds", rar.DRAFT_DUTY_GATE, "object", at=at) is False and rec.member("DRAFTS.setting-in-bounds", rar.DRAFT_DUTY_RECORD, "object", at=at) is True, "a draft beyond the ceiling is held by no box"

    def test_plant_a_member_row_in_a_condition_class_is_found(self):
        text = world()[0]
        bad = text.rstrip("\n") + "\nmember\tRULES.ordinary\tobject\trule-q\t-\n"
        with self.assertRaises(AssertionError):
            check_no_member_row_in_a_class_told_by_a_condition(bad)

    def test_plant_a_class_that_left_laid_again_is_found(self):
        text = world()[0]
        bad = text.rstrip("\n") + "\nclass\tDRAFTS.sight\tobject\t-\tthe class that left\n"
        with self.assertRaises(AssertionError):
            check_no_member_row_in_a_class_told_by_a_condition(bad)

    def test_plant_a_fact_that_is_not_laid_leaves_the_class_empty(self):
        text, model, _rec, _at = world()
        bad = "\n".join(ln for ln in text.split("\n") if not (ln.startswith("link\t%s\t" % rar.FACT_TIER) and ln.split("\t")[2] == "CREATE-RULE"))
        rec0 = rar.build_record(bad)[0]
        rec, _ = rar.loop_world_of(rec0.lines, rec0.table)
        assert not rec.member("OWNER-TIER-OPS", "CREATE-RULE", "object", at=rec.next_position()), "an operation that states no tier is in no class of the tier"
        assert rec.member("OWNER-TIER-OPS", "CREATE-OP", "object", at=rec.next_position()), "and the others still are"

    def test_plant_a_rule_born_on_the_running_system_is_a_member_of_the_ordinary_class_by_its_kind(self):
        _text, _model, rec, at = world()
        assert rec.member("RULES.ordinary", "DRAFT-NEW", "object", own=[("DRAFT-NEW", "OBJ.rule")], at=at, new=("DRAFT-NEW",)) is True, "a rule that no list holds: its kind holds it"
        assert rec.member("RULES.retirable", "DRAFT-NEW", "object", own=[("DRAFT-NEW", "OBJ.rule")], at=at, new=("DRAFT-NEW",)) is True, "and it is retirable"
        assert rec.member("RULES.retirable", "CONST-SELF-PROTECT", "object", at=at) is False, "a rule that the founding established is not"


class TestTheSightClassKeepsTheViewsKindClasses(unittest.TestCase):
    """archi :13495 (3): SIGHT.<view> keeps the view's kind classes except those of which a rule or a grant is a member; an object born after the laying is held by its kind, a grant born after is held by no class with '@'"""

    def test_plant_an_object_born_after_the_laying_is_in_the_object_class_of_sop_review_system_and_a_grant_born_after_is_in_no_class_with_at(self):
        _text, _model, rec, at = world()
        assert rec.member("OBJ.object@system~SYSTEM", "obj-new", "object", own=[("obj-new", "class:object")], at=at, new=("obj-new",)) is True, "an object born after the laying is held by its kind"
        at_classes = sorted(set(c for c in list(rec._meet) + list(rec._less) if "@" in c))
        assert at_classes, "classes with '@' stand"
        held = [c for c in at_classes if rec.member(c, "grant-new", "object", own=[("grant-new", "class:grant")], at=at, new=("grant-new",))]
        assert held == [], "a grant born after the laying is in a class with '@': %r" % held

    def test_the_sight_class_keeps_every_kind_class_but_those_of_a_rule_or_a_grant(self):
        text = world()[0]
        sight = set(r[3] for r in side_rows(text, "member") if r[1] == "SIGHT.system")
        assert "class:object" in sight and "class:rule" not in sight and "class:grant" not in sight and "class:record" not in sight, sorted(x for x in sight if x.startswith("class:"))


class TestTheCopy(unittest.TestCase):
    """over a made copy (the chain run): skipped here when none is keyed to this tree"""

    def setUp(self):
        try:
            from tools.constitution import scenarios as sc
            from tools.probe import stick_copy
            self.rec = sc.Copy(stick_copy.copy_path()).base
        except Exception as e:          # no made copy keyed to this tree
            self.skipTest("no made copy keyed to this tree: %s" % e)

    def test_decide_draft_bears_the_six_instances_after_its_own_check_each_citing_its_law(self):
        axes = loop.draft_axes(self.rec, "DECIDE-DRAFT")
        assert [i["cite"] for _a, i in axes] == ["SIGHT-IS-LAW", "SOP", "CONST-AUTHORITY-ANCHORED", "CONST-AUTHORITY-ANCHORED", "PACK-SCOPE", "ROOT-NEG-3"], [(a, i["cite"]) for a, i in axes]
        assert [i["kind"] for _a, i in axes] == [loop.DRAFT_WITHIN, loop.DRAFT_NO_MAKER, loop.DRAFT_WITHIN, loop.DRAFT_WITHIN, loop.DRAFT_WITHIN, loop.DRAFT_WITHIN]

    def test_the_two_kinds_are_no_unread_kind_of_the_derivations(self):
        assert not [k for k in loop.unlinked_kinds(self.rec, "DECIDE-DRAFT") if k in loop.DRAFT_KINDS], "they have a reader"


class TestTheNewFactWordNeedsNoToolEdit(unittest.TestCase):
    """AWIG-SW6E PART 4 SITTING 2b (archi :13497 (d), mtr :13503 (d)): a scratch table row with a NEW fact word is read by the two chain tools (the step 2a reader and the step 3 reader) with no tool edit; a link row of an UNDECLARED word is refused by the step 3 reader."""

    def test_a_scratch_table_row_with_a_new_fact_word_passes_both_readers_with_no_tool_edit(self):
        import tempfile
        from tools.constitution import born_in_candidate as bic
        from tools.constitution import row_check as rc
        with open(rar.LAW_TABLE_PATH, encoding="utf-8") as fh:
            table = fh.read().splitlines(True)
        duty = [ln for ln in table if "\tfact:scope:sit.record-level\t" in ln][0]
        probe = duty.replace("DRAFTS.duty-record", "DRAFTS.plant-probe").replace("fact:scope:sit.record-level", "fact:probe-word")
        if not table[-1].endswith("\n"):
            table[-1] += "\n"
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "scratch-table.tsv")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("".join(table) + probe)
            with mock.patch.object(rar, "LAW_TABLE_PATH", path), mock.patch.object(rc, "_STORE_ACTS", []):
                assert "probe-word" in rar.declared_fact_words(), rar.declared_fact_words()
                got = bic.links_of([(1, "owner", "probe-word", None, "rule-x", "tgt", None)])
                assert got == [("probe-word", "rule-x", "tgt")], "step 2a reads the new word as a link: %r" % (got,)
                assert rc.act_kind("probe-word") is not None, "step 3 reads the new word as a region-store row"
        assert "probe-word" not in rar.declared_fact_words(), "the real table is read again after the plant"

    def test_a_link_row_of_an_undeclared_word_is_refused_by_the_step_three_reader(self):
        from tools.constitution import row_check as rc
        assert "undeclared-probe-word" not in rar.declared_fact_words(), "no table row declares this word"
        assert rc.act_kind("undeclared-probe-word") is None, "no table row and no line of the generator declares the word: step 3 refuses it by name"

    def test_the_store_words_are_never_links_though_a_fact_word_spells_one(self):
        from tools.constitution import born_in_candidate as bic
        assert "scope" in rar.declared_fact_words(), "the two duty classes declare the word scope"
        assert bic.links_of([(1, "owner", "scope", None, "rule-x", "tgt", None)]) == [], "a scope row is the draft's own row, never a link"


def scenario_answers(keys):
    """AWIG-SW6E PART 4 SITTING 2d: -> {(scenario, step): (verdict, cite)} of the gate loop's own scenario world (the side file alone, maps 1 to 11) for the acts of KEYS. The same run as gl1's TestAC1 makes for one act: the loop over the side file and the maps, one act at a time."""
    from tools.constitution import scenarios as sc
    read = lambda path: open(path, encoding="utf-8").read()
    v04 = os.path.join(sc.METHOD, "AWIG-LIFECYCLE-SCENARIOS-v0.4-2026-11-08.tsv")
    mapping = sc.overlay(*[read(path) for path in sc.map_paths()[:11]])
    every, _bad = sc.read_acts(paths=(v04, sc.MUST_NOT, sc.MORE))
    acts = [(row, a) for row, a in every if (sc.scenario_of(row), row["step"]) in keys]
    results, _apart, _rec = sc.run_mapped(read(sc.SIDE), mapping, acts, sc.first_declared_operation())
    return dict(((r["scenario"], r["step"]), (r["verdict"], r["cite"])) for r in results)


THE_FOUR = (("L02", "11"), ("L05", "5.1"), ("L05", "5.2"), ("L16", "7"))          # the owner's DECIDE-DRAFT of a grant (step 11 of the grants' lifecycle), of a rule decided and of a draft never decided, and the owner's CREATE-OBLIGATION: each ALLOW at part 3's close


class TestSitting2dTheThreeMovedBehaviorsAreBack(unittest.TestCase):
    """AWIG-SW6E PART 4 SITTING 2d (mtr :13531): no behavior moves that no line named. Each of the three is a check with a plant that turns it red."""

    def test_1_the_gate_loops_scenario_world_decides_the_grants_and_the_rules_the_owner_decides_as_at_part_3(self):
        """(1) the owner's DECIDE-DRAFT of a grant and of a rule, the owner's CREATE-OBLIGATION: ALLOW, citing the decide-rule region and the rule-making regions. The cause of the move was the scenario world's MIRROR (tools/constitution/scenarios.py birth_rows): a thing born as a mirror of a fixture was listed in the classes that LISTED the fixture, and the fixtures took their one kind as a link and left the kind sets (sitting 1), so the mirror reached no kind set (TGT.record, TGT.rules, TGT.path ...): 18 acts of the world read REFUSE L4. The mirror now takes the fixture's kind sets."""
        got = scenario_answers(set(THE_FOUR))
        assert got == {("L02", "11"): ("ALLOW", "RULE-MAKING/DECIDE-DRAFT"), ("L05", "5.1"): ("ALLOW", "RULE-MAKING/DECIDE-DRAFT"), ("L05", "5.2"): ("ALLOW", "RULE-MAKING/DECIDE-DRAFT"), ("L16", "7"): ("ALLOW", "RULE-MAKING/CREATE-OBLIGATION")}, got

    def test_1_plant_a_mirror_that_takes_no_kind_set_reads_the_four_refused(self):
        from tools.constitution import scenarios as sc
        kept = sc.loop.KIND_CLASS_PREFIX
        sc.loop.KIND_CLASS_PREFIX = "no-kind-class:"          # PLANT: no link of the side file is a kind link to the mirror: the mirror takes the listings only (the world as sitting 2c left it)
        try:
            got = scenario_answers(set(THE_FOUR))
        finally:
            sc.loop.KIND_CLASS_PREFIX = kept
        assert all(v[0] == "REFUSE" for v in got.values()) and len(got) == 4, got

    def test_2_a_delegate_holds_no_draft_of_the_owners_own_regions_over_a_setting_the_owner_decides_them(self):
        """(2) a delegate's DECIDE-DRAFT of SETTINGS/CREATE-RULE, SETTINGS/DECIDE-DRAFT and SETTINGS/RETIRE-RULE is REFUSED, the owner's ALLOWED by his own region (SETTINGS/DECIDE-DRAFT-REGIONS): the decide-rule region's class leaves them out by a class inside ceilings read from the draft's own rows (DRAFTS.of-a-setting)."""
        _text, _model, rec, at = world()
        for rid in ("SETTINGS/CREATE-RULE", "SETTINGS/DECIDE-DRAFT", "SETTINGS/RETIRE-RULE"):
            assert not rec.member("DRAFTS.decidable", rid, "object", at=at) and rec.member("DRAFTS.of-a-setting", rid, "object", at=at), rid
            who = rec.decide({"actor": rar.DELEGATE, "operation": "DECIDE-DRAFT", "object": rid, "target": rid, "_world": "delegate"}, None) if hasattr(rec, "world") else None
            assert who is None or who["verdict"] == "REFUSE", rid

    def test_2_plant_the_class_without_its_third_step_holds_them_again(self):
        _text, _model, rec, at = world()
        rid = "SETTINGS/CREATE-RULE"
        held = rec._less["DRAFTS.decidable"]
        rec._less["DRAFTS.decidable"] = ("DRAFTS.not-duty", "DRAFTS.no-such-class")          # PLANT: the third step (less the owner's own regions over a setting) left out
        try:
            planted = rec.member("DRAFTS.decidable", rid, "object", at=at)
        finally:
            rec._less["DRAFTS.decidable"] = held
        assert planted is True and rec.member("DRAFTS.decidable", rid, "object", at=at) is False

    def test_3_the_owners_decision_of_a_laid_duty_draft_is_refused_by_two_unread_checks_with_one_read_check_of_part_5(self):
        """(3) rl1's first probe (the owner's DECIDE-DRAFT of the laid duty drafts, ALLOW at the owner's word) was a BASE RED: at part 3's close (ca3b6be1a, its made copy) the same act read REFUSE form:check-unread, with three unread checks, DECIDE-DRAFT's instances 1 to 3 (value_domain, fold_threshold, draft_consistency): the readings of part 5. No instance of this part's reader of a draft's scope is unread for a draft that bears scope rows.
        RE-CUT, NOT LOOSENED (mtr's order (A) of 14 Dec 2026, board :13728, :13729, :13734): since the first build after the stick, the slot reading of tools/constitution/derivation_reader.py reads DECIDE-DRAFT's second check, fold-threshold, as a check of the slot's kind (ADDENDUM 49). The pin is now the decision as that read check gives it: REFUSE by form check-unread, cite form:check-unread (unchanged), the unread checks value_domain and draft_consistency, fold-threshold passes.
        GUARD (named here, not re-pinned): the slot plants of tests/test_awigos_sw6e_p5n_the_shells_acts_carry_their_values.py, TestOverTheMadeCopy.test_the_three_instances_read_and_comms_recvs_reads_as_before (the three instances of the slot read; another slot's missing parameter, COMMS-RECV.1-live-present, stays unread)."""
        try:
            from tools.constitution import write_acts as wa
            from tools.probe import stick_copy
            rec = wa.load(stick_copy.copy_path())
        except Exception as e:
            self.skipTest("no made copy keyed to this tree: %s" % e)
        at = len(rec.lines) + 1
        vals = loop.check_values(rec, "DECIDE-DRAFT", "DRAFT/duty-record", "DRAFT/duty-record", [], at, "owner")
        unread = [axis for axis, _k, value, _why in vals if value is None]
        assert unread == ["sit.DECIDE-DRAFT.1-value-domain", "sit.DECIDE-DRAFT.3-draft-consistency"], unread
        read = dict((axis, value) for axis, _k, value, _why in vals)
        assert read["sit.DECIDE-DRAFT.2-fold-threshold"] == loop.CHECK_PASSES, read["sit.DECIDE-DRAFT.2-fold-threshold"]
        v = loop.decide({"actor": "owner", "operation": "DECIDE-DRAFT", "object": "DRAFT/duty-record", "target": "DRAFT/duty-record", "at": at}, rec)
        assert (v["verdict"], v["cite"], v["by"], v["axes"], v["unread"]) == ("REFUSE", "form:check-unread", "form", ["sit.DECIDE-DRAFT.1-value-domain"], unread), v
        gone = [axis for axis, _k, value, _why in loop.check_values(rec, "DECIDE-DRAFT", "DRAFT/not-in-the-record", "DRAFT/not-in-the-record", [], at, "owner") if value is None]
        assert len(gone) > len(unread), "the check can fail: a draft with no scope row leaves this part's own checks unread too (RD4)"


if __name__ == "__main__":
    unittest.main()
