# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a worked case of the generator that reads a class which follows the succession acts is asked in a world whose acts the fold reads; the constant object of a definition is read by command).
# HOST ONLY: the generator's own rule book over a scratch table, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PG3 - THE HANDOVER CASE STANDS IN A WORLD WITH AN ACCEPTED SUCCESSOR: tools/constitution/rules_as_regions.py (SUCCESSION_WORLDS, Record.succession_world, chain_classes, succession_list, decide's reading of a chain class on a situation axis, point_of's '=constant' cell)
and the points of C40c (its world) and C16e (the constant object and target) in the CC11A evidence folder's CASE-POINTS.tsv. (plan sha256 0c7edc153beb38ad007e6932a9cd3fd1c04a2dfdee8e81f28d680a37c640f853, with its marked line [M1].)
Over the kept table every worked case reads as written; over a scratch table with EDIT 1a, draft 5 the hand case C40c reads ALLOWED citing L21/HANDOVER only in its world, C40d stays REFUSED in the world and without it, C16e reads ALLOWED. Each plant is a change that the same check must refuse.
"""
import glob
import os
import re
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import rules_as_regions as rar

DRAFT = glob.glob(os.path.join(REPO, "planning", "method", "AWIG-LAW-TABLE-THE-ARCHITECTS-ROWS-EDIT-1A-DRAFT-5-*.tsv"))[0]
WORLD = "succession-accepted"
ASKED = {"actor": "owner", "operation": "HANDOVER", "object": "root-authority", "target": "root-authority"}          # the written case: the owner's handover of root authority (CASES.tsv C40c; the draft's rule holds no target class: the target is the object, R14)


def kept_less_draft_text():
    """The kept law table without the draft's rows (taken out by their whole lines): the table as it stood before the draft was laid on 30 Nov."""
    with open(DRAFT, encoding="utf-8") as fh:
        rows = [ln for ln in fh.read().split("\n") if ln.strip() and not ln.startswith("#")][1:]
    with open(rar.LAW_TABLE_PATH, encoding="utf-8") as fh:
        return "\n".join(ln for ln in fh.read().rstrip("\n").split("\n") if ln not in rows) + "\n"


def scratch_table_text():
    with open(DRAFT, encoding="utf-8") as fh:
        rows = [ln for ln in fh.read().split("\n") if ln.strip() and not ln.startswith("#")][1:]          # less the header line
    with open(rar.LAW_TABLE_PATH, encoding="utf-8") as fh:
        # the kept table now holds the draft's rows (laid 30 Nov): take them out by their whole lines, then append them, so the scratch table is the kept law less the draft plus the draft and names no row twice
        kept = "\n".join(ln for ln in fh.read().rstrip("\n").split("\n") if ln not in rows)
    return kept + "\n" + "\n".join(rows) + "\n"


def case_by_id(hand, cid):
    return [c for c in hand if c.id == cid][0]


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = rar.Pack()
        cls.hand, _ = rar.hand_cases(cls.pack)
        with open(rar.SIDE_PATH, encoding="utf-8") as fh:
            cls.kept = rar.build_record(fh.read())[0]
        fd, path = tempfile.mkstemp(suffix=".tsv")
        os.close(fd)
        try:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(scratch_table_text())
            text, _ = rar.generate(law_table=path)
        finally:
            os.unlink(path)
        cls.rec = rar.build_record(text)[0]


class TestTheKeptTable(Base):
    def test_every_worked_case_reads_as_written_over_the_kept_table(self):
        rows, red, holes = rar.run_cases(self.kept, self.hand)
        self.assertEqual(red, [], "no worked case is red over the kept table")

    def test_c40c_asks_its_world_and_c16e_asks_the_constant_read_from_the_definition(self):
        c40c, c16e = case_by_id(self.hand, "C40c"), case_by_id(self.hand, "C16e")
        self.assertEqual(c40c.point["_world"], WORLD)
        const = self.pack.constant_objects()["ACCEPT-SUCCESSION"][1]
        self.assertEqual((c16e.point["object"], c16e.point["target"]), (const, const))
        self.assertNotEqual(const, "system-a", "the constant is not the fixture of the kind")

    def test_the_kept_table_holds_no_chain_class(self):
        # the kept table now holds the draft's two chain classes (laid 30 Nov): the property is stated over the kept table less the draft's rows
        fd, path = tempfile.mkstemp(suffix=".tsv")
        os.close(fd)
        try:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(kept_less_draft_text())
            text, _ = rar.generate(law_table=path)
        finally:
            os.unlink(path)
        self.assertEqual(rar.build_record(text)[0].chain_classes(), {})
        self.assertEqual(sorted(self.kept.chain_classes()), ["OWNERS", "SUCCESSOR.accepted"])          # and the kept table holds exactly the draft's two


class TestTheWorldOverDraft5(Base):
    def test_the_chain_next_class_is_read_from_the_records_own_small_classes(self):
        self.assertEqual(self.rec.chain_classes()["SUCCESSOR.accepted"][0], rar.CHAIN_NEXT)

    def test_c40c_reads_allowed_citing_the_handover_rule_in_its_world(self):
        v = self.rec.world(WORLD).decide(ASKED)
        self.assertEqual((v["verdict"], v["cite"]), (rar.ALLOW, "L21/HANDOVER"))

    def test_the_same_handover_with_no_world_reads_refused(self):
        self.assertEqual(self.rec.decide(ASKED)["verdict"], rar.REFUSE)

    def test_c40d_alice_stays_refused_in_the_world_and_without_it(self):
        pt = dict(ASKED, actor="alice")
        self.assertEqual(self.rec.decide(pt)["verdict"], rar.REFUSE)
        self.assertEqual(self.rec.world(WORLD).decide(pt)["verdict"], rar.REFUSE)

    def test_the_worked_cases_over_the_scratch_table_are_red_only_where_the_point_asks_the_old_target(self):
        c40c = case_by_id(self.hand, "C40c")
        fixed = rar.Case(c40c.id, c40c.group, dict(c40c.point, target=c40c.point["object"]), c40c.at, c40c.expect, c40c.ground, c40c.role)          # the written target of C40c is the object
        cases = [fixed if c.id == "C40c" else c for c in self.hand]
        rows, red, holes = rar.run_cases(self.rec, cases)
        self.assertEqual(red, [], "no worked case is red over the scratch table with the point's target the object")
        got = dict((r[0], r) for r in rows)
        self.assertEqual((got["C40c"][2], got["C40c"][3]), (rar.ALLOW, "L21/HANDOVER"))
        self.assertEqual(got["C16e"][2], rar.ALLOW)


class TestThePlants(Base):
    def setUp(self):
        self.rec._worlds.pop("plant", None)          # a world is kept by its name: each plant reads its own

    def read(self, rows):
        with mock.patch.dict(rar.SUCCESSION_WORLDS, {"plant": rows}):
            return self.rec.world("plant").decide(ASKED)["verdict"]

    def test_plant_a_designate_with_no_accept_turns_red(self):
        self.assertEqual(self.read((("designate", "successor"),)), rar.REFUSE)

    def test_plant_an_accept_before_the_designate_turns_red(self):
        self.assertEqual(self.read((("accept", "successor"), ("designate", "successor"))), rar.REFUSE)

    def test_plant_a_clear_after_the_accept_turns_red(self):
        self.assertEqual(self.read((("designate", "successor"), ("accept", "successor"), ("clear", "successor"))), rar.REFUSE)

    def test_plant_a_world_row_typed_as_a_member_of_the_class_is_refused_by_name(self):
        with mock.patch.dict(rar.SUCCESSION_WORLDS, {"plant": (("member", "successor"),)}):
            with self.assertRaises(rar.RulesRefused) as cm:
                self.rec.world("plant")
        self.assertEqual(cm.exception.name, rar.TYPED_MEMBER)

    def test_plant_an_accept_by_another_actor_is_refused_by_name(self):
        with mock.patch.dict(rar.SUCCESSION_WORLDS, {"plant": (("designate", "successor"), ("accept", "someone-else"))}):
            with self.assertRaises(rar.RulesRefused):
                self.rec.world("plant")

    def test_plant_the_point_cell_of_a_definition_with_no_constant_is_refused_by_name(self):
        with self.assertRaises(rar.RulesRefused):
            rar.point_of({"case": "X", "actor": "owner", "operation": "NO-SUCH-OP", "object": rar.CONSTANT_CELL, "target": rar.CONSTANT_CELL}, None, {})

    def test_the_code_of_the_world_names_no_operation_and_no_actor(self):
        import inspect
        import textwrap
        names = ("DESIGNATE-SUCCESSOR", "ACCEPT-SUCCESSION", "REVOKE-SUCCESSION", "HANDOVER", "owner", "alice", "h1")
        for f in (rar.Record.chain_classes, rar.Record.succession_world):
            bare = re.sub(r"#[^\n]*", "", textwrap.dedent(inspect.getsource(f)))
            bare = re.sub(r'""".*?"""', "", bare, flags=re.S)
            for n in names:
                self.assertIsNone(re.search(r'["\'](op:)?%s["\']' % re.escape(n), bare), "%s writes the name %r" % (f.__name__, n))


if __name__ == "__main__":
    unittest.main()
