# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the generator of the rules as regions reads the target of a handover as the definition's own object, as the law table's row states it). HOST ONLY: the founding pack, the generator and scratch records; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART SA-2 - HANDOVER's TARGET IS ITS OBJECT, AS THE TABLE's ROW RULES: tools/constitution/rules_as_regions.py (SUCCESSOR_TARGET_OPS, Pack.constant_target_ops, Model.target_class, generated_cases) read beside tools/constitution/scenarios.py (constant_targets, act_from_map).
(plan sha256 64fea7ed4258aad3577d227eaedea29c6d9c61136505b5897303cf408c360404; archi's row L21/HANDOVER, target '-', EDIT 1a draft 5.)
The typed list SUCCESSOR_TARGET_OPS names the operations whose rule names a target class of the successor. HANDOVER is out of it: its row names no target class, the definition names no target input, so the target IS the object (R14) and the one
reading (Pack.constant_target_ops) gives it, in the measure and in the generator alike. DESIGNATE-SUCCESSOR stays: its rule names the successor's class. Each check is a function that asserts; each plant is a change that the same check must refuse.
The binding read for tests/suite_classes.py is the generator's path: tools/constitution/rules_as_regions.py (the scenario tool is read here too); its suite line and typed-figures row are the manager's.
"""
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import rules_as_regions as rar, scenarios as sc

HANDOVER, DESIGNATE = "HANDOVER", "DESIGNATE-SUCCESSOR"
MAP = ("row_kind\tscenario\tcell\tmaps_to\tclass_or_status\tborn\tnote\n"
       "act\tL99\t1\tactor=owner;op=HANDOVER;object=L99.the-owner-s-regions-actor-set;target=L99.human-h2;situation=inside\tMAPPED\t-\tc\n"
       "act\tL99\t2\tactor=owner;op=REVOKE-SUCCESSION;object=L99.the-designation;target=L99.office;situation=inside\tMAPPED\t-\tc\n")


def op_of(pack, name):
    return [o for o in pack.ops if o.name == name][0]


def fresh_targets(**patches):
    """sc.constant_targets() computed again under the patches (the caches of the measure are cleared for the call, then given back)"""
    with mock.patch.dict(sc.CONSTANT_OBJECTS, clear=True), mock.patch.dict(sc.CONSTANT_TARGETS, clear=True):
        return dict(sc.constant_targets()), dict(sc.CONSTANT_OBJECTS)


def check_the_one_reading():
    """HANDOVER reads constant_target_ops like every operation of its kind; the measure follows the same list; the typed list holds the operation whose rule names the successor's class only"""
    pack = rar.Pack()
    assert tuple(rar.SUCCESSOR_TARGET_OPS) == (DESIGNATE,), rar.SUCCESSOR_TARGET_OPS
    assert HANDOVER in pack.constant_target_ops(), pack.constant_target_ops()
    targets, objects = fresh_targets()
    assert sorted(targets) == sorted(pack.constant_target_ops()), (sorted(targets), pack.constant_target_ops())
    assert targets[HANDOVER] == objects[HANDOVER], (targets[HANDOVER], objects[HANDOVER])


def check_the_measures_act():
    """an act of HANDOVER named with the map's successor as its target gets its object as the target (the measure's one reading)"""
    record = sc.scratch_record()
    m = sc.overlay(MAP)
    targets, objects = fresh_targets()
    status, act = sc.act_from_map(m, "L99", "1", record, "OPEN", (), objects, targets)
    assert status == "MAPPED" and act["operation"] == HANDOVER, (status, act)
    assert act["target"] == act["object"] == objects[HANDOVER], act
    status, act2 = sc.act_from_map(m, "L99", "2", record, "OPEN", (), objects, targets)
    assert act2["target"] == act2["object"], act2          # REVOKE-SUCCESSION: the same reading, as before


def check_the_generator(model, cases):
    """the generator's target class of HANDOVER is the kind of its object, that of DESIGNATE-SUCCESSOR the human class; no successor-as-target case of HANDOVER stands, the cases of DESIGNATE-SUCCESSOR do; the owner's case asks the point with target = object, in the world of an accepted successor"""
    pack = model.pack
    ho, ds = op_of(pack, HANDOVER), op_of(pack, DESIGNATE)
    assert model.target_class(ho)[0] == "TGT." + ho.obj_kind != rar.HANDOVER_TARGET_CLASS, model.target_class(ho)[0]
    assert model.target_class(ds)[0] == rar.HANDOVER_TARGET_CLASS, model.target_class(ds)[0]
    ids = dict((c.id, c) for c in cases)
    assert not [i for i in ids if i.startswith("G10.%s." % HANDOVER)], [i for i in ids if i.startswith("G10.%s." % HANDOVER)][:3]
    ds_ids = [c for i, c in ids.items() if i.startswith("G10.%s.successor." % DESIGNATE)]
    assert ds_ids and {c.expect for c in ds_ids} == {"ALLOWED", "REFUSED"}, len(ds_ids)
    pt = ids["G1.%s.owner" % HANDOVER].point
    assert pt["target"] == pt["object"] and pt.get("_world"), pt


class TestTheListAndTheMeasure(unittest.TestCase):
    def test_handover_reads_the_one_reading_and_the_list_holds_the_designation_alone(self):
        check_the_one_reading()

    def test_an_act_of_handover_in_the_measure_has_its_object_as_its_target(self):
        check_the_measures_act()

    def test_plant_handover_put_back_in_the_list_turns_the_check_red_and_the_measure_follows_the_maps_successor(self):
        with mock.patch.object(rar, "SUCCESSOR_TARGET_OPS", (HANDOVER, DESIGNATE)):
            with self.assertRaises(AssertionError):
                check_the_one_reading()
            with self.assertRaises(AssertionError):
                check_the_measures_act()
            targets, objects = fresh_targets()
            record = sc.scratch_record()
            _, act = sc.act_from_map(sc.overlay(MAP), "L99", "1", record, "OPEN", (), objects, targets)
            self.assertEqual(act["target"], "L99.human-h2", "the draft 4 reading: the map's successor stays: L15:7 is out on target")
        check_the_one_reading()          # given back

    def test_plant_the_maps_target_read_for_a_constant_operation_whose_row_names_no_target_class_turns_red(self):
        record = sc.scratch_record()
        m = sc.overlay(MAP)
        targets, objects = fresh_targets()
        _, act = sc.act_from_map(m, "L99", "2", record, "OPEN", (), objects, {})          # the plant: no targets followed
        self.assertNotEqual(act["target"], act["object"])
        _, act = sc.act_from_map(m, "L99", "2", record, "OPEN", (), objects, targets)
        self.assertEqual(act["target"], act["object"])


class TestTheGeneratorAndTheDecider(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = rar.Pack()
        cls.text, cls.model = rar.generate(cls.pack)
        cls.cases = rar.generated_cases(cls.model)

    def test_the_generators_target_class_and_cases(self):
        check_the_generator(self.model, self.cases)

    def test_plant_designate_successor_taken_out_of_the_list_turns_its_successor_class_case_red(self):
        with mock.patch.object(rar, "SUCCESSOR_TARGET_OPS", ()):
            model = rar.generate(rar.Pack())[1]
            with self.assertRaises(AssertionError):
                check_the_generator(model, rar.generated_cases(model))

    def test_plant_handover_put_back_in_the_list_turns_the_generators_check_red(self):
        with mock.patch.object(rar, "SUCCESSOR_TARGET_OPS", (HANDOVER, DESIGNATE)):
            model = rar.generate(rar.Pack())[1]
            with self.assertRaises(AssertionError):
                check_the_generator(model, rar.generated_cases(model))

    def test_the_one_decider_answers_the_handover_cases_by_the_row(self):
        hcases, _ = rar.hand_cases(self.pack, rar.evidence_dir())
        by = dict((c.id, c) for c in hcases + self.cases)
        want = ["G1.%s.owner" % HANDOVER, "G6.%s.alice" % HANDOVER, "C40c", "C16b", "C40d"]
        draft4 = rar.Case("PLANT.draft4", "generated", dict(by["G1.%s.owner" % HANDOVER].point, target="h1"), "", "REFUSED", "draft 4's point: the successor as the target, no world")
        draft4.point.pop("_world", None)
        with open(rar.SIDE_PATH, encoding="utf-8") as fh:
            side = fh.read()
        key = rar.read_key_rules(os.path.join(rar.evidence_dir(), "KEY-RULES.tsv"))
        res = rar.run_all(side, self.pack, self.model, [by[i] for i in want] + [draft4], key)
        self.assertIsNone(res["refused"])
        rows = dict((r[0], r) for r in res["case_rows"])
        self.assertEqual(rows["G1.%s.owner" % HANDOVER][2:4], (rar.ALLOW, "L21/HANDOVER"))
        self.assertEqual(rows["C40c"][2:4], (rar.ALLOW, "L21/HANDOVER"))
        for i in ("G6.%s.alice" % HANDOVER, "C16b", "C40d"):
            self.assertEqual(rows[i][2], rar.REFUSE, i)
        self.assertEqual(rows["PLANT.draft4"][2:4], (rar.REFUSE, rar.LAW_DEFAULT), "the draft 4 point (target a human, no accepted successor) lies outside the row")
        self.assertEqual(res["red"], [], res["red"])


if __name__ == "__main__":
    unittest.main()
