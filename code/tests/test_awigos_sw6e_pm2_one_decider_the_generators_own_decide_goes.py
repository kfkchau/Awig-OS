# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (one deciding code: the generator's worked cases are asked of the decider; the decider's loop is a view of the closed reading of the formulas, tied in check mode). Machine register.
# HOST ONLY: the generator's own scratch record and the decider's scratch records, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART M2 - ONE DECIDER: THE GENERATOR'S OWN DECIDE GOES; THE DECIDER'S LOOP IS THE TIED VIEW OF C08's CLOSED READING (plan planning/exec/AWIG-SW6E-PART-M2-ONE-DECIDER-THE-GENERATORS-OWN-DECIDE-GOES.md, design/88 [L2] [L3] [L7], B2, B4).
(1) tools/constitution/rules_as_regions.py holds no code that gives an ALLOW or a REFUSE: Record.decide builds the case world as rows and calls loop.decide; every worked case is asked of loop.decide. (2) The four AMEND-PACK cases of the kind name carry a far thing that a declared other world holds
(a world of the case, rows laid at the record's end) and read REFUSED from the decider as written. (3) loop.decide's loop is the view of words.not_tag(closed=True) (C08): in check mode each verdict is asked of the formula too, and one difference stops the run by name.
PLANTS: a decide written again in the generator reads red; a wrong answer planted in the loop stops the check mode by name (C08); a worked case answered by any code but loop.decide reads red; a check mode that asked no question reads red."""
import ast
import os
import subprocess
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import loop
from tools.constitution import rules_as_regions as rar
from tools.constitution import scenarios

RAR_PATH = os.path.join(REPO, "tools", "constitution", "rules_as_regions.py")
AMEND = ("G4b.AMEND-PACK.human", "G4b.AMEND-PACK.ai", "G4b.AMEND-PACK.program", "G5.AMEND-PACK.system")


def verdict_sites(source):
    """[line] the places in a module's source that BUILD a verdict: a dictionary written with the key 'verdict'. A tool that holds none gives no answer of its own."""
    return [n.lineno for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == "verdict" for k in n.keys)]


def calls_the_one_decider(source, cls, name):
    """True when the method `name` of the class `cls` calls GL.decide (the decider's own function) and holds no loop over rules or regions."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ClassDef) and node.name == cls:
            for fn in node.body:
                if isinstance(fn, ast.FunctionDef) and fn.name == name:
                    calls = [c for c in ast.walk(fn) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "decide" and isinstance(c.func.value, ast.Name) and c.func.value.id == "GL"]
                    loops = [x for x in ast.walk(fn) if isinstance(x, (ast.For, ast.While))]
                    return bool(calls) and not loops
    return False


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = rar.Pack()
        cls.text, cls.model = rar.generate(cls.pack)
        cls.hand, _ = rar.hand_cases(cls.pack)
        cls.gen = rar.generated_cases(cls.model)
        cls.rec = rar.build_record(cls.text)[0]


class TestNoSecondDecider(Base):
    def test_the_generators_source_builds_no_verdict(self):
        with open(RAR_PATH, encoding="utf-8") as fh:
            src = fh.read()
        self.assertEqual(verdict_sites(src), [], "no dictionary with the key 'verdict' is written in the generator: no answer is made there")
        self.assertTrue(calls_the_one_decider(src, "Record", "decide"), "Record.decide is a call of loop.decide and holds no loop over the rules")

    def test_plant_a_decide_written_again_in_the_generator_reads_red(self):
        with open(RAR_PATH, encoding="utf-8") as fh:
            src = fh.read()
        planted = src + "\n\nclass Again(object):\n    def decide(self, point, at=None):\n        for rule in self.book.order:\n            return {\"verdict\": ALLOW, \"cite\": rule}\n        return {\"verdict\": REFUSE, \"cite\": LAW_DEFAULT}\n"
        self.assertTrue(verdict_sites(planted), "the planted decide is found by the source check")
        self.assertFalse(calls_the_one_decider(planted, "Again", "decide"), "the planted decide is no call of the one decider")

    def test_every_worked_case_is_asked_of_loop_decide_and_answered_by_it(self):
        cases = self.hand[:30] + [c for c in self.gen if c.id in AMEND]
        asked, real = [], loop.decide

        def spy(act, record, rows=None, form=None):
            v = real(act, record, rows, form)
            asked.append(v)
            return v
        with mock.patch.object(rar.GL, "decide", spy):
            rows, red, holes = rar.run_cases(self.rec, cases)
        self.assertEqual(len(asked), len(cases), "each case made one call of loop.decide")
        self.assertEqual([r[2] for r in rows], [v["verdict"] for v in asked], "the answer of each case IS the answer loop.decide gave")
        self.assertEqual([r[3] for r in rows], [v["cite"] for v in asked])

    def test_plant_a_case_answered_by_any_code_but_loop_decide_reads_red(self):
        cases = [c for c in self.hand if c.expect in ("ALLOWED", "REFUSED")][:20]
        flip = {loop.ALLOW: loop.REFUSE, loop.REFUSE: loop.ALLOW}
        real = loop.decide
        with mock.patch.object(rar.GL, "decide", lambda act, record, rows=None, form=None: dict(real(act, record, rows, form), verdict=flip[real(act, record, rows, form)["verdict"]])):
            _rows, red, _holes = rar.run_cases(self.rec, cases)
        self.assertEqual(len(red), len([c for c in cases if c.role != "info"]), "an answer that is not the decider's turns every case red")


class TestTheCaseWorldIsRows(Base):
    def test_a_position_of_the_rule_book_is_the_line_of_its_event_in_the_rows_the_decider_reads(self):
        lrec, lines_ = self.rec.loop_world()
        self.assertEqual(len(lines_), self.rec.book.length, "one line for each event of the rule book")
        for rule in ("RULE-MAKING/DECIDE-DRAFT", "L21/CREATE-OP"):
            first = self.rec.book.versions[rule][0][0]
            self.assertEqual(min(p for p, k in lrec.life[rule] if k == loop.DECIDE), lines_[first - 1], rule)

    def test_a_draft_is_no_asserted_rule(self):
        lrec, _ = self.rec.loop_world()
        for rule in self.rec.book.undecided:
            self.assertIsNone(lrec.in_force_row(rule, lrec.next_position()), "%s is a draft: in force by a decision row alone" % rule)

    def test_a_world_lays_its_rows_after_the_records_own(self):
        w = self.rec.world("delegate")
        lrec, lines_ = w.loop_world()
        self.assertEqual(len(lines_), self.rec.book.length + 1)
        self.assertEqual(lines_[-1], len(lrec.lines), "the world's one decision row is the last line")


class TestTheFarThingOfTheKindName(Base):
    def test_the_four_amend_pack_cases_stand_as_written_and_read_refused_from_the_decider(self):
        far = [c for c in self.gen if c.id in AMEND]
        self.assertEqual(sorted(c.id for c in far), sorted(AMEND))
        for c in far:
            self.assertEqual(c.expect, "REFUSED")
            self.assertEqual(c.point["_world"], rar.FAR_PACK_WORLD)
        rows, red, _ = rar.run_cases(self.rec, far)
        self.assertEqual(red, [], "no case is red: the decider refuses a pack of a declared other world")
        for r in rows:
            self.assertEqual((r[2], r[3]), (rar.REFUSE, loop.LAW_DEFAULT), r[0])

    def test_the_old_far_point_was_no_far_point_the_decider_holds_it_in_the_root(self):
        c = [c for c in self.gen if c.id == "G4b.AMEND-PACK.human"][0]
        old = dict(c.point, object="name-z", target="name-z")
        old.pop("_world")
        self.assertEqual(self.rec.decide(old)["verdict"], rar.ALLOW, "name-z is placed in the root by a nesting link: the grant holds it (archi :12342)")

    def test_the_far_thing_is_born_by_the_world_alone_and_its_chain_never_reaches_the_root(self):
        self.assertNotIn(rar.FAR_PACK, self.rec.table.births, "the record itself holds no far thing: the world's rows birth it")
        w = self.rec.world(rar.FAR_PACK_WORLD)
        self.assertIn(rar.FAR_PACK, w.table.births)
        lrec, _ = w.loop_world()
        chain = lrec.chain(rar.FAR_PACK, "object", (), lrec.next_position())
        self.assertIn(rar.FAR_WORLD, chain)
        self.assertNotIn(rar.ROOT_WORLD, chain, "a declared other world: no row nests it in the root")
        base_lrec, _ = self.rec.loop_world()
        self.assertIn(rar.ROOT_WORLD, base_lrec.chain("name-z", "object", (), base_lrec.next_position()), "name-z, the old far point, lies in the root by a row")


class TestTheTieToC08(unittest.TestCase):
    def setUp(self):
        self.rec = scenarios.scratch_record()
        self.cases = scenarios.scratch_cases(self.rec)
        self.was = loop.tie_off()

    def tearDown(self):
        loop.tie_off()
        if self.was is not None:
            loop.CHECK = self.was

    def asked(self):
        out = []
        for _cid, act, _v, _c, _why in self.cases:
            out.append(loop.decide(act, self.rec))
        return out

    def test_check_mode_off_asks_no_question(self):
        self.assertIsNone(loop.CHECK)
        self.asked()
        self.assertIsNone(loop.CHECK)

    def test_check_mode_on_ties_every_verdict_by_membership_and_counts_its_questions(self):
        counts = loop.tie_on()
        got = self.asked()
        by_membership = [v for v in got if v["by"] == "membership"]
        self.assertTrue(by_membership)
        self.assertEqual(counts["acts"], len(by_membership), "every verdict by membership was tied")
        self.assertEqual(counts["questions"], len(by_membership) + 2 * len([v for v in by_membership if v["verdict"] == loop.ALLOW]), "one question for each, and two more for each ALLOW (the regions before it refuse, it allows)")
        self.assertGreater(counts["questions"], 0, "a check mode that asked no question is red (I3)")

    def test_the_verdicts_are_the_same_with_the_check_mode_on_and_off(self):
        off = [(v["verdict"], v["cite"], v["by"], v["read"]) for v in self.asked()]
        loop.tie_on()
        on = [(v["verdict"], v["cite"], v["by"], v["read"]) for v in self.asked()]
        self.assertEqual(off, on)

    def test_plant_a_region_that_wrongly_holds_stops_the_check_mode_by_name(self):
        loop.tie_on()
        with mock.patch.object(loop, "region_holds", lambda answers: True):
            with self.assertRaises(loop.TieBroken) as cm:
                self.asked()
        self.assertEqual(cm.exception.name, "C08")

    def test_plant_a_region_that_wrongly_does_not_hold_stops_the_check_mode_by_name(self):
        loop.tie_on()
        with mock.patch.object(loop, "region_holds", lambda answers: False):
            with self.assertRaises(loop.TieBroken) as cm:
                self.asked()
        self.assertEqual(cm.exception.name, "C08")

    def test_plant_the_wrong_region_cited_stops_the_check_mode_by_name(self):
        """a view that skips the first region that holds cites a later one: the verdict is the same and the formula finds the first region at another place"""
        loop.tie_on()
        seen = []

        def skip_first(answers):
            ok = all(answers.values())
            if ok and not seen:
                seen.append(1)
                return False
            return ok
        with mock.patch.object(loop, "region_holds", skip_first):
            with self.assertRaises(loop.TieBroken):
                self.asked()

    def test_the_environment_word_turns_the_check_mode_on_and_prints_the_count(self):
        code = ("import sys; sys.path.insert(0, %r); sys.dont_write_bytecode = True\n"
                "from tools.constitution import loop, scenarios\n"
                "rec = scenarios.scratch_record()\n"
                "for _c, act, _v, _k, _w in scenarios.scratch_cases(rec): loop.decide(act, rec)\n") % REPO
        env = dict(os.environ, **{loop.TIE_ENV: "1"})
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        line = [ln for ln in r.stderr.splitlines() if ln.startswith("TIE C08")]
        self.assertEqual(len(line), 1, r.stderr)
        n = int(line[0].split(":")[1].split()[0])
        self.assertGreater(n, 0, "the count of decisions tied is printed and is not zero")


if __name__ == "__main__":
    unittest.main()
