# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the generator of the rules as regions writes its own cases from the table it lays: a rule that names no successor is read by no successor bound,
# a grant the table leaves out has no openness case, a draft over a class told by its ceilings is read by those ceilings). HOST ONLY: the founding pack, the generator and the kept side file; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PGC-1 - THE GENERATOR'S OWN CASES FOLLOW THE LAID TABLE: tools/constitution/rules_as_regions.py (SUCCESSOR_OPS, bounds_of, generated_cases, the model's left_out, inside_classes and standing).
(plan sha256 2687f826e00b570a8f515df183a1fa755296f98e15eb938180e8cc1d757a2adf; archi board :12522 (2); mtr's pre-flight ADDENDUM GC-1.)
Three mends of the generator's own checks, each read from the kept table and never typed:
(a) HANDOVER names no successor on any axis since PART SA-2, so it leaves SUCCESSOR_OPS and the bound L07 has nothing to read for it;
(b) a grant the table's NARROW rows leave out has no openness case; the rule that stands in its place gets its own cases (VIEWS-ARE-THE-SYSTEMS/CREATE-VIEW: allowed for the thing SYSTEM, refused for every other class's first actor, the owner among them);
(c) a draft whose object is a class told by its ceilings (an 'inside' class: no member, read by the decider by its boxes) is read by those ceilings: its sight bound is the ceilings', and a DECIDE-DRAFT draft over it has no class to contain.
Every plant here is an edit of the generator's own input made at run time on a copy in memory, and the check that it breaks must read red; a check that cannot go red is no check. The binding read for tests/suite_classes.py is the generator's path: tools/constitution/rules_as_regions.py.
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import rules_as_regions as rar

_CACHE = {}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def world():
    """The kept table laid once: (side text, model, record built from the KEPT side file, every generated case)."""
    if not _CACHE:
        pack = rar.Pack()
        text, model = rar.generate(pack)
        record, _rows, _lines, _side = rar.build_record(read(rar.SIDE_PATH))
        _CACHE.update(pack=pack, text=text, model=model, record=record, gen=rar.generated_cases(model))
    return _CACHE


def red_of(cases, record=None):
    _rows, red, holes = rar.run_cases(record or world()["record"], cases)
    return red, holes


def bounds_read(model, text, draft):
    """AWIG-SW6E PART 4 SITTING 2d: -> (the generator's four bounds of DRAFT, the decider's reading of the same four, each True when it passes). The decide-rule region holds every draft of the kind record and the four bounds are CHECK rows read at the form (p4b), so a generated case no longer reads a bound red by its class: THE ORACLE (the model's flags) AND THE READER OF A DRAFT'S SCOPE must agree, and a plant of the generator's reading turns THAT red."""
    from tests import test_awigos_sw6e_p4b_the_classes_of_drafts_and_the_rules_that_rule_making_names as p4b
    rec0 = rar.build_record(text)[0]
    rec, _at = rar.loop_world_of(rec0.lines, rec0.table)
    got = p4b.bound_values(rec, model, rec.next_position())[draft]
    return tuple(bool(f) for f in model.flags[draft][:4]), tuple(x == "passes" for x in got)


def check_a_draft_over_a_class_told_by_its_ceilings_is_the_owners_alone(model):
    """the generator's reading of the owner's own drafts over a setting (a function that asserts; the plant calls it): the inside class is declared, each of the three reads the four bounds true, each is owner-only, held by the owner's setting class and by no delegate's class"""
    assert set(["DRAFTS.setting-in-bounds"]) <= set(model.inside_classes), "the inside class is declared"
    for rid in ("SETTINGS/CREATE-RULE", "SETTINGS/RETIRE-RULE"):
        assert model.flags[rid][:4] == (True, True, True, True), rid
    for rid in SETTINGS_RULES:
        assert model.flags[rid][4] is True, "owner-only (archi :12568): " + rid
        assert rid in model.sets[rar.DRAFTS_DUTY], "held by the owner's setting class: " + rid
        assert rid not in model.sets[rar.DRAFTS_ATTENUATED], "no delegate's class holds it: " + rid
        assert rid not in model.sets[rar.DRAFTS_NOT_OWNER_ONLY], rid


def pick(cases, ids):
    mine = [c for c in cases if c.id in ids]
    assert sorted(c.id for c in mine) == sorted(ids), "the cases %s are not all written" % ids
    return mine


SETTINGS_RULES = ["SETTINGS/CREATE-RULE", "SETTINGS/DECIDE-DRAFT", "SETTINGS/RETIRE-RULE"]
SETTINGS_CASES = ["G17.SETTINGS/CREATE-RULE", "G17.SETTINGS/DECIDE-DRAFT", "G17.SETTINGS/RETIRE-RULE"]
OPENNESS_OF_THE_LEFT_OUT_GRANT = ["G1.CREATE-VIEW.human", "G1.CREATE-VIEW.ai", "G1.CREATE-VIEW.program", "G1.CREATE-VIEW.system"]


class TestTheCasesReadGreenOnTheKeptTable(unittest.TestCase):
    def test_the_side_file_is_what_the_generator_writes_and_no_generated_case_reads_red(self):
        w = world()
        self.assertEqual(w["text"], read(rar.SIDE_PATH), "the kept side file is the generator's own output of the kept table (written by its command, never by hand)")
        red, holes = red_of(w["gen"])
        self.assertEqual((red, holes), ([], []))

    def test_handover_names_no_successor_and_the_bound_has_nothing_to_read(self):
        self.assertNotIn("HANDOVER", rar.SUCCESSOR_OPS)
        self.assertEqual(sorted(rar.SUCCESSOR_OPS), ["ACCEPT-SUCCESSION", "DESIGNATE-SUCCESSOR"])
        w = world()
        self.assertTrue(w["model"].flags["L21/HANDOVER"][2], "L07 holds for a rule that names no successor")
        red, _ = red_of(pick(w["gen"], ["G17.L21/HANDOVER"]))
        self.assertEqual(red, [])

    def test_the_left_out_grants_are_read_from_the_table_and_have_no_openness_case(self):
        w = world()
        left = set(w["model"].left_out)
        self.assertTrue(set("GRANT/CREATE-VIEW/%s" % c for c in rar.CATS) <= left)
        ids = set(c.id for c in w["gen"])
        for cid in OPENNESS_OF_THE_LEFT_OUT_GRANT:
            self.assertNotIn(cid, ids)
        self.assertIn("G1.FILE-WRITE.human", ids, "a grant that stands keeps its openness case")

    def test_the_rule_that_stands_in_the_place_is_asked_and_the_owner_is_refused(self):
        w = world()
        self.assertEqual(w["model"].standing, {"CREATE-VIEW": ["SYSTEM"]})
        mine = pick(w["gen"], ["G22.CREATE-VIEW.SYSTEM", "G22.CREATE-VIEW.SYSTEM.not.owner"])
        by = dict((c.id, c) for c in mine)
        self.assertEqual(by["G22.CREATE-VIEW.SYSTEM"].expect, "ALLOWED")
        self.assertEqual(by["G22.CREATE-VIEW.SYSTEM.not.owner"].expect, "REFUSED")
        rows, red, _ = rar.run_cases(w["record"], mine)
        self.assertEqual(red, [])
        self.assertEqual([(r[0], r[2]) for r in rows], [("G22.CREATE-VIEW.SYSTEM", rar.ALLOW), ("G22.CREATE-VIEW.SYSTEM.not.owner", rar.REFUSE)])
        self.assertEqual(rows[0][3], "VIEWS-ARE-THE-SYSTEMS/CREATE-VIEW")

    def test_a_draft_over_a_class_told_by_its_ceilings_is_read_by_the_ceilings(self):
        w = world()
        model = w["model"]
        check_a_draft_over_a_class_told_by_its_ceilings_is_the_owners_alone(model)
        self.assertTrue(set(model.sets[rar.DRAFTS_DUTY]) >= set(SETTINGS_RULES))
        red, _ = red_of(pick(w["gen"], SETTINGS_CASES))
        self.assertEqual(red, [])


class TestPlants(unittest.TestCase):
    """Each plant puts the old reading back on a copy in memory and the check that guards it must read red; the kept state is restored after."""

    def test_plant_handover_put_back_into_successor_ops_turns_the_bound_reading_red(self):
        """RE-CUT, named old to new (AWIG-SW6E PART 4 SITTING 2d, mtr :13519 (1)): the property that the put-back guards is 'a rule that names no successor is read by no successor bound'. The old check read it from the CASE G17.L21/HANDOVER, which the generator wrote REFUSED when the bound was false and the class lists refused. The case now expects what the decider answers (ALLOWED: the bounds are CHECK rows, not lists), so it no longer turns red; the property is read where it can still go red: the generator's four bounds of the draft against the reader of a draft's scope."""
        w = world()
        kept, read = bounds_read(w["model"], w["text"], "L21/HANDOVER")
        self.assertEqual(kept, read, "kept: the oracle and the decider read the four bounds of the draft alike")
        rar.SUCCESSOR_OPS["HANDOVER"] = "target"
        try:
            text, model = rar.generate(w["pack"])
            record, _r, _l, _s = rar.build_record(text)
            red, _ = red_of(pick(rar.generated_cases(model), ["G17.L21/HANDOVER"]), record)
            planted, read_p = bounds_read(model, text, "L21/HANDOVER")
        finally:
            del rar.SUCCESSOR_OPS["HANDOVER"]
        self.assertEqual(red, [], "the case expects what the decider answers (ALLOWED), put-back or not (mtr :13519 (1))")
        self.assertNotEqual(planted, read_p, "the put-back turns the oracle and the reader apart: red")
        self.assertEqual((planted[2], read_p[2]), (False, True), "the L07 bound the put-back wrote for a rule that names no successor")
        self.assertNotIn("HANDOVER", rar.SUCCESSOR_OPS)

    def test_plant_an_openness_case_written_for_a_left_out_grant_turns_red(self):
        w = world()
        model = w["model"]
        kept = model.left_out
        model.left_out = frozenset()
        try:
            cases = rar.generated_cases(model)
        finally:
            model.left_out = kept
        mine = pick(cases, OPENNESS_OF_THE_LEFT_OUT_GRANT)
        red, _ = red_of(mine)
        self.assertEqual(sorted(red), sorted(OPENNESS_OF_THE_LEFT_OUT_GRANT))

    def test_plant_the_owner_asked_as_the_allowed_actor_of_the_view_write_turns_red(self):
        w = world()
        owner = pick(w["gen"], ["G22.CREATE-VIEW.SYSTEM.not.owner"])[0]
        planted = rar.Case("G22.PLANT.owner", "generated", dict(owner.point), "", "ALLOWED", "the owner's view write written ALLOWED")
        red, _ = red_of([planted])
        self.assertEqual(red, ["G22.PLANT.owner"])
        system = pick(w["gen"], ["G22.CREATE-VIEW.SYSTEM"])[0]
        planted = rar.Case("G22.PLANT.system", "generated", dict(system.point), "", "REFUSED", "the SYSTEM's view write written REFUSED")
        red, _ = red_of([planted])
        self.assertEqual(red, ["G22.PLANT.system"])

    def test_plant_the_inside_classes_unread_turn_the_settings_bounds_red(self):
        w = world()
        model = w["model"]
        kept = model.inside_classes
        # lay the table again with the inside class read as the generator read it before (a class of one member, itself): the generator's own attribute is the one thing set at lay time
        orig = rar.bounds_of

        def bounds_unread(scope, members, model_, links):
            model_.inside_classes = frozenset()
            return orig(scope, members, model_, links)
        rar.bounds_of = bounds_unread
        try:
            text, model_p = rar.generate(w["pack"])
        finally:
            rar.bounds_of = orig
        record, _r, _l, _s = rar.build_record(text)
        red, _ = red_of(pick(rar.generated_cases(model_p), SETTINGS_CASES), record)
        # RE-CUT, named old to new (AWIG-SW6E PART 4 SITTING 2d, mtr :13519 (1)): the cases expect what the decider answers (the owner is ALLOWED), so the unread inside class no longer turns THEM red; the property ('a draft over a class told by its ceilings is the owner's alone', archi :12568) is read where it still goes red: the check function of the kept test, over the planted model
        self.assertEqual(sorted(red), [], "the cases stay green: they expect what the decider answers")
        check_a_draft_over_a_class_told_by_its_ceilings_is_the_owners_alone(w["model"])          # the control: green over the kept model
        with self.assertRaises(AssertionError):
            check_a_draft_over_a_class_told_by_its_ceilings_is_the_owners_alone(model_p)          # PLANT: red over the model laid with the inside class unread
        self.assertEqual(model.inside_classes, kept)


    def delegate_decides(self, record, rid):
        pt = {"actor": rar.DELEGATE, "operation": "DECIDE-DRAFT", "object": rid, "target": rid, "_world": "delegate"}          # BUILD 5C: no check is stated by a coordinate (the decider reads the operation's own checks at its form)
        return record.world("delegate").decide(pt, None)["verdict"]

    def test_plant_a_delegates_decide_draft_of_a_settings_draft_reads_refuse_and_the_drafts_put_back_read_allow(self):
        """AWIG-SW6E PART 4 SITTING 2d (mtr :13531 (2)): in the kept world a delegate's decision of a draft of the owner's own regions over a setting is REFUSED, as at part 3: the decide-rule region's class leaves them out (the class DRAFTS.of-a-setting, a class inside ceilings, read from the draft's own rows) and the owner alone decides them. RE-CUT, named old to new: the plant put the three drafts back as member rows of the two classes that left (DRAFTS.bounded-not-owner-only, DRAFTS.bounded-attenuated); it puts them back by the table now: the class DRAFTS.decidable without its third step, laid again from a scratch table."""
        w = world()
        for rid in SETTINGS_RULES:
            self.assertEqual(self.delegate_decides(w["record"], rid), rar.REFUSE, rid)
            owner = w["record"].decide({"actor": "owner", "operation": "DECIDE-DRAFT", "object": rid, "target": rid}, None)
            self.assertEqual((owner["verdict"], owner["cite"]), (rar.ALLOW, rar.TABLE_SETTINGS_REGIONS), "the owner alone decides it, by the owner's region over his own regions: " + rid)
        table = read(rar.LAW_TABLE_PATH)
        old = "less:DRAFTS.not-duty:DRAFTS.of-a-setting"
        self.assertEqual(table.count(old), 1)
        scratch = os.path.join(tempfile.mkdtemp(prefix="gc1-law-table-"), "law-table.tsv")
        with open(scratch, "w", encoding="utf-8") as fh:
            fh.write(table.replace(old, "less:DRAFTS.not-record-duty:DRAFTS.duty-depth"))          # PLANT: the class of the decide-rule region without the third step: the three drafts stand in it again
        try:
            text, _model = rar.generate(w["pack"], law_table=scratch)
        finally:
            os.remove(scratch)
            os.rmdir(os.path.dirname(scratch))
        record, _r, _l, _s = rar.build_record(text)
        self.assertEqual([r for r in SETTINGS_RULES if self.delegate_decides(record, r) == rar.ALLOW], SETTINGS_RULES)


if __name__ == "__main__":
    unittest.main()
