# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library decision loop that reads a proposed act's form first, then each rule in force at the act's line position by its region, and writes ALLOW citing the rule or REFUSE by name).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-GL1 - THE GATE AS ONE LOOP (tools/gate_loop/loop.py and tools/gate_loop/scenarios.py), FIRST RUN over the scratch region set.

Host only; the loop, the scratch set and the scenario files are tree files. The binding read of this module in tests/suite_classes.py is the loop's path: tools/gate_loop/loop.py.
It boots no guest and owes no boot-guard line.

  TestStatic        the headers; standard library only; the loop writes nothing and names no rule by its id (ONE PATH); it calls only the words module and the region store and query
  TestFirstRun      the policy document's cases (design/79 v0.35 section 5.0) each get the design's answer; a refusal by form reads no region; two outputs only; two runs byte-equal
  TestPlants        three plants, each made on a copy of the loop and each red: the form check skipped, one rule's region dropped, the retirement row ignored; the unmutated copy is green (the harness can pass)
  TestScenarioFiles every row of the two scenario files is read as an act or listed with why; the readers agree
  TestCopy          --copy: the regions in force are read from the rows of a candidate copy (the axis an id, a kind prefix, a rule with no decision row, the scenario world laid after the last row), never from the side file
  TestAC1TheActsForTheOldOperations   AWIG-AC1: the loop reads lifecycle v0.4 and map 8; every new act has a map row and is decided; the 21 old operations each have an act; the refuse and the three cases of the form; two plants
  TestSuiteEntry    tests/suite_classes.py names this module once, tree-bound, with the loop's path as its binding read.
"""
import glob
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LOOP_PATH = os.path.join(REPO, "tools", "constitution", "loop.py")        # tools/constitution/loop.py
SCEN_PATH = os.path.join(REPO, "tools", "constitution", "scenarios.py")

from tools.constitution import scenarios as sc
from tools.constitution import rules_as_regions as rar
loop = sc.loop


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def mutated_loop(old, new, workdir):
    """A copy of loop.py with ONE literal line replaced (exactly once), loaded as its own module. The copy reads the words and the store by the real repository path."""
    src = read(LOOP_PATH)
    assert src.count(old) == 1, "the plant site %r is found %d times" % (old, src.count(old))
    src = src.replace(old, new)
    anchor = "REPO = os.path.dirname(os.path.dirname(HERE))"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "REPO = %r" % REPO)
    path = os.path.join(workdir, "loop_planted.py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(src)
    spec = importlib.util.spec_from_file_location("tools.constitution.loop_planted_%d" % abs(hash(old)), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def differing(mod):
    """[case id] whose verdict or cite under `mod` differs from the answer written for it."""
    table, lines = sc.rs.encode(sc.scratch_rows())
    rec = mod.Record(lines, table)
    bad = []
    for cid, act, want, want_cite, _ in sc.scratch_cases(rec):
        v = mod.decide(act, rec)
        if v["verdict"] != want or v["cite"] != want_cite:
            bad.append(cid)
    return bad


def with_outcome(rows, rule):
    """NOTE[RT1-S2] rows with an outcome row for the rule laid after its last scope row: a RULE is an allowed region and has an outcome row (a view's box has scope rows and none)."""
    birth = len(sc.rs.vw.SEEDS) + len(sc.rs.ACTS) + 3
    rows = rows[:birth] + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": "outcome"}] + rows[birth:]          # the act word is born with the others
    last = max(k for k, r in enumerate(rows) if isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == loop.SCOPE and r["object"] == rule)
    return rows[:last + 1] + [{"actor": sc.CREATOR, "action": "outcome", "object": rule, "target": rule}] + rows[last + 1:]


class TestStatic(unittest.TestCase):
    def test_the_headers_and_the_standard_library(self):
        for p in (LOOP_PATH, SCEN_PATH, os.path.join(HERE, "test_awigos_gl1_gate_loop.py")):
            src = read(p)
            self.assertIn("NON-GOAL: no offensive capability", src.split('"""')[0], p)
            self.assertIn("Awig OS provenance", "\n".join(src.split("\n")[:3]), p)
        for p in (LOOP_PATH, SCEN_PATH):
            self.assertIn("sys.dont_write_bytecode = True", read(p), p)
            self.assertIsNone(re.search(r"^\s*(import|from)\s+(numpy|requests|yaml|pandas)", read(p), re.M), p)

    def test_one_path_no_branch_on_a_rules_id(self):
        """ONE PATH (plan A2 (ii)): the loop names no rule by its id. The scratch rule ids R1 to R3 and any comparison of a rule variable to a literal are absent from loop.py."""
        src = read(LOOP_PATH)
        code = [ln for ln in src.split("\n") if not ln.lstrip().startswith("#")]
        code = [ln.split("  # ")[0] for ln in code]
        body = "\n".join(code)
        # AWIG-SW6E-P5H (sitting 1h, re-cut): the NOTE docstrings of loop.py name a rule's id as a label, and a docstring is text, not code; the code is read with every docstring removed, and the two comparisons below guard any branch on a rule
        self.assertIsNone(re.search(r"\bR\d+\b", re.sub(r'"""[\s\S]*?"""', "", body)), "a rule id is named in the loop's code")
        self.assertIsNone(re.search(r"\brule\s*(==|!=|in\b)\s*[\"'(\[]", body), "the loop compares a rule to a literal")
        self.assertIsNone(re.search(r"[\"'](==|!=)", body))

    def test_the_loop_writes_nothing_and_calls_only_the_instruments(self):
        src = read(LOOP_PATH)
        self.assertNotIn("open(", src)
        self.assertNotIn(".write(", src)
        self.assertNotIn("subprocess", src)
        loads = re.findall(r"(?m)^from \. import (\w+)", src)
        self.assertEqual(sorted(loads), ["births", "region_query", "words"])


class TestFirstRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = sc.scratch_record()
        cls.cases = sc.scratch_cases(cls.rec)

    def test_each_case_gets_the_answer_the_design_text_gives(self):
        for cid, act, want, want_cite, why in self.cases:
            v = loop.decide(act, self.rec)
            self.assertEqual((v["verdict"], v["cite"]), (want, want_cite), "%s: %s" % (cid, why))

    def test_the_example_acts_by_name(self):
        by = dict((c[0], c) for c in self.cases)
        self.assertEqual(loop.decide(by["S1"][1], self.rec)["cite"], "R1")                       # the staff's read, the first rule
        for cid in ("S2", "S3"):                                                                  # the non-executive's edit; the third-class non-executive, the same answer
            v = loop.decide(by[cid][1], self.rec)
            self.assertEqual((v["verdict"], v["cite"], v["by"]), ("REFUSE", "L4", "membership"))
        a2, a3 = loop.decide(by["S2"][1], self.rec), loop.decide(by["S3"][1], self.rec)
        self.assertEqual((a2["verdict"], a2["cite"]), (a3["verdict"], a3["cite"]))                # the third-class non-executive gets the same answer
        self.assertEqual([r for r, _ in a3["read"]], ["R1", "R2"])                                # both rules in force were asked; the retired one was not
        v = loop.decide(by["S5"][1], self.rec)                                                    # an act under the retired rule
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))
        self.assertIn("R3", v["detail"])                                                          # R3 is named as not in force
        self.assertNotIn("R3", [r for r, _ in v["read"]])                                         # and was not asked

    def test_a_refusal_by_form_reads_no_region(self):
        for cid in ("F1", "F2", "F3"):
            act = dict(next(c[1] for c in self.cases if c[0] == cid))
            before = self.rec.asked
            v = loop.decide(act, self.rec)
            self.assertEqual((v["verdict"], v["by"], v["read"]), ("REFUSE", "form", []), cid)
            self.assertTrue(v["cite"].startswith("form:") and v["cite"][5:] in loop.FORM_NAMES, cid)
            self.assertEqual(self.rec.asked, before, "%s asked a region before refusing by form" % cid)
        before = self.rec.asked
        loop.decide(dict(self.cases[0][1]), self.rec)
        self.assertGreater(self.rec.asked, before)                                                # the counter can move: a membership act does ask

    def test_an_axis_with_no_thing_is_an_unattached_dimension(self):
        """Word 10: a dimension not set up holds no value. A record whose object axis has no thing refuses by name."""
        rows = [r for r in sc.scratch_rows() if not (isinstance(r["action"], sc.line_form.Detailed) and r["action"].extra == "object" and r["action"].value in (sc.rs.REGION, sc.rs.HOLDS))]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        v = loop.decide({"actor": "bob", "operation": "read", "object": "policy-document", "target": "policy-document"}, rec)
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "form:" + loop.UNATTACHED))

    def test_two_outputs_only(self):
        seen = set()
        for _, act, _, _, _ in self.cases:
            seen.add(loop.decide(act, self.rec)["verdict"])
        self.assertEqual(seen, {loop.ALLOW, loop.REFUSE})
        self.assertEqual((loop.ALLOW, loop.REFUSE), ("ALLOW", "REFUSE"))

    def test_a_rule_that_names_no_class_on_an_axis_holds_no_point_on_it(self):
        """An axis left out never reads 'any': drop R1's operation scope row; the staff's read is refused."""
        rows = [r for r in sc.scratch_rows() if not (isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == loop.SCOPE and r["object"] == "R1" and r["action"].extra == "operation")]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        v = loop.decide({"actor": "bob", "operation": "read", "object": "policy-document", "target": "policy-document"}, rec)
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))

    def test_a_rule_decided_again_after_its_retirement_is_in_force_again(self):
        rows = sc.scratch_rows() + [{"actor": sc.CREATOR, "action": loop.DECIDE, "object": "R3", "target": "R3"}]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        v = loop.decide({"actor": "dan", "operation": "read", "object": "handbook", "target": "handbook"}, rec)
        self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", "R3"))

    def test_a_later_scope_row_overrides_one_axis_from_its_decision_row_and_not_before(self):
        """Position-aware scope (second run): R1 narrowed by a later scope row and a later decision row. An act at the line before the new decision row reads the old scope; an act after reads the new one."""
        base = sc.scratch_rows()
        rows = base + [{"actor": sc.CREATOR, "action": sc.line_form.Detailed(loop.SCOPE, "actor"), "object": "R1", "target": "executives"},
                       {"actor": sc.CREATOR, "action": loop.DECIDE, "object": "R1", "target": "R1"}]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        second = len(base) + 2                                                                    # the line of R1's second decision row
        bob = {"actor": "bob", "operation": "read", "object": "policy-document", "target": "policy-document"}
        before = loop.decide(dict(bob, at=second), rec)                                           # the old scope still holds at the line of the new decision row
        after = loop.decide(dict(bob), rec)
        ann = loop.decide(dict(bob, actor="ann"), rec)
        self.assertEqual((before["verdict"], before["cite"]), ("ALLOW", "R1"))
        self.assertEqual((after["verdict"], after["cite"]), ("REFUSE", "L4"))
        self.assertEqual((ann["verdict"], ann["cite"]), ("ALLOW", "R1"))                          # one axis moved; the executives still read

    def test_a_situation_axis_the_rule_names_and_the_act_does_not_carry_holds_no_point(self):
        rows = sc.scratch_rows()
        extra = [{"actor": sc.CREATOR, "action": sc.line_form.Detailed(sc.rs.REGION, "sit.check"), "object": sc.rs.region_name("sit.check", "passes"), "target": "passes"},
                 {"actor": sc.CREATOR, "action": sc.line_form.Detailed(sc.rs.HOLDS, "sit.check"), "object": "passes", "target": sc.rs.region_name("sit.check", "passes")},
                 {"actor": sc.CREATOR, "action": sc.line_form.Detailed(loop.SCOPE, "sit.check"), "object": "R1", "target": "passes"},
                 {"actor": sc.CREATOR, "action": loop.DECIDE, "object": "R1", "target": "R1"}]
        rows = rows[:3] + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": "passes"}] + rows[3:] + extra
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        bob = {"actor": "bob", "operation": "read", "object": "policy-document", "target": "policy-document"}
        self.assertEqual(loop.decide(dict(bob), rec)["verdict"], "REFUSE")                         # the act carries no value on sit.check
        self.assertEqual(loop.decide(dict(bob, **{"sit.check": "passes"}), rec)["cite"], "R1")

    def test_two_runs_are_byte_equal(self):
        self.assertEqual(sc.decisions_text(), sc.decisions_text())
        outs = []
        for _ in range(2):
            r = subprocess.run([sys.executable, SCEN_PATH, "--scratch"], capture_output=True, text=True, timeout=300, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            self.assertEqual(r.returncode, 0, r.stderr)
            outs.append(r.stdout)
        self.assertEqual(outs[0], outs[1])
        self.assertEqual(outs[0], sc.decisions_text())
        self.assertTrue(outs[0].rstrip().endswith("0 differ"))


class TestPlants(unittest.TestCase):
    def test_the_unmutated_copy_is_green(self):
        with tempfile.TemporaryDirectory() as d:
            same = mutated_loop("    form = read_form(act, record, at)  # PLANT-1-SITE", "    form = read_form(act, record, at)  # PLANT-1-SITE", d)
            self.assertEqual(differing(same), [])

    def test_plant_1_the_form_check_skipped_the_missing_coordinate_act_turns_allow(self):
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop("    form = read_form(act, record, at)  # PLANT-1-SITE", "    form = None  # planted", d)
            table, lines = sc.rs.encode(sc.scratch_rows())
            rec = m.Record(lines, table)
            v = m.decide({"actor": "bob", "operation": "read", "object": "policy-document"}, rec)
            self.assertEqual(v["verdict"], "ALLOW")                                               # the axis left out read as 'any'
            self.assertIn("F1", differing(m))

    def test_plant_2_one_rules_region_dropped_its_allowed_act_turns_refuse(self):
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop("        scope = record.scope_at(rule, at) or {}  # PLANT-2-SITE", "        scope = {} if rule == 'R1' else record.scope_at(rule, at) or {}", d)
            bad = differing(m)
            self.assertIn("S1", bad)
            self.assertIn("S3b", bad)
            self.assertNotIn("S4", bad)                                                           # the other rule still allows its own act

    def test_plant_3_the_retirement_row_ignored_the_act_under_the_retired_rule_turns_allow(self):
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop("            self._ifr[key] = rq.in_force(self.rows.get(rule, ()), at, self.cut)  # PLANT-3-SITE",
                             "            self._ifr[key] = rq.in_force([(p, rq.IF_DECIDE if k == rq.IF_RETIRE else k) for p, k in self.rows.get(rule, ())], at, self.cut)", d)          # NOTE[RT1-S3] the end row read as another decision row: the rule stays in force
            bad = differing(m)
            self.assertEqual(bad, ["S5"])                                                         # only the act under the retired rule turns; S5b (before the retirement row) stays as it was


class TestScenarioFiles(unittest.TestCase):
    def test_every_row_of_the_two_files_is_an_act_or_listed(self):
        acts, bad = sc.read_acts()
        n = 0
        for p in (sc.LIFECYCLE, sc.MUST_NOT, sc.MORE):               # a second reading of the rows: tab-split lines that do not start with the hash mark, less each file's head line
            lines = [ln for ln in read(p).split("\n") if ln.strip() and not ln.startswith("#")]
            n += len(lines) - 1
        self.assertEqual(len(acts) + len(bad), n)
        self.assertGreater(len(acts), 0)
        for row, a in acts:
            self.assertEqual(sorted(a), sorted(loop.ACT_AXES))
        for row, why in bad:
            self.assertIn("empty", why)

    def test_the_files_are_read_in_file_order_and_not_changed_by_the_reader(self):
        before = read(sc.LIFECYCLE), read(sc.MUST_NOT), read(sc.MORE)
        acts, _ = sc.read_acts()
        steps = [(r["file"], r["lifecycle"], r["step"]) for r, _ in acts]
        self.assertEqual(steps[0][0], os.path.basename(sc.LIFECYCLE))
        self.assertEqual(steps[-1][0], os.path.basename(sc.MORE))
        self.assertEqual((read(sc.LIFECYCLE), read(sc.MUST_NOT), read(sc.MORE)), before)


T = "\t"


def tsv(*rows):
    return "\n".join(T.join(r) for r in rows) + "\n"


MINI_SIDE = tsv(
    ("kind", "name", "axis", "value", "note"),
    ("thing", "owner", "actor", "-", "-"), ("thing", "h1", "actor", "-", "-"), ("thing", "ag1", "actor", "-", "-"), ("thing", "peer1", "actor", "-", "-"),
    ("class", "CAT.human", "actor", "-", "-"), ("member", "CAT.human", "actor", "owner", "-"), ("member", "CAT.human", "actor", "h1", "-"),
    ("class", "CAT.ai", "actor", "-", "-"), ("member", "CAT.ai", "actor", "ag1", "-"), ("member", "CAT.ai", "actor", "peer1", "-"),
    ("thing", "prog1", "actor", "-", "-"), ("class", "CAT.program", "actor", "-", "-"), ("member", "CAT.program", "actor", "prog1", "-"),
    ("thing", "surv", "actor", "-", "-"), ("class", "CAT.system", "actor", "-", "-"), ("member", "CAT.system", "actor", "surv", "-"),
    ("class", "EXTERNAL-SENDERS", "actor", "-", "-"), ("member", "EXTERNAL-SENDERS", "actor", "peer1", "-"),
    ("thing", "OPEN", "operation", "-", "-"), ("thing", "WRITE", "operation", "-", "-"),
    ("thing", "path-a", "object", "-", "-"), ("thing", "path-z", "object", "-", "-"),
    ("class", "OBJ.path", "object", "-", "-"), ("member", "OBJ.path", "object", "path-a", "-"), ("member", "OBJ.path", "object", "path-z", "-"),
    ("class", "VIEW.human", "object", "-", "-"), ("member", "VIEW.human", "object", "path-a", "-"),
    ("thing", "path-a", "target", "-", "-"), ("class", "TGT.path", "target", "-", "-"), ("member", "TGT.path", "target", "path-a", "-"),
    ("thing", "passes", "sit.OPEN-check", "-", "-"), ("thing", "fails", "sit.OPEN-check", "-", "-"),
    ("rule", "R1", "-", "-", "-"),
    ("scope", "R1", "actor", "CAT.human", "-"), ("scope", "R1", "operation", "OPEN", "-"), ("scope", "R1", "object", "OBJ.path", "-"), ("scope", "R1", "target", "TGT.path", "-"),
    ("scope", "R1", "sit.OPEN-check", "passes", "-"), ("outcome", "R1", "-", "allowed", "-"), ("cite", "R1", "-", "L4", "-"), ("decide", "R1", "-", "-", "-"))

MINI_MAP = tsv(
    ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"),
    ("actor", "L01", "user U", "L01.u", "human", "member of CAT.human", "-"),
    ("actor", "L01", "the maker", "L01.mk", "human;made_by=L01.file-f", "member of CAT.human", "-"),
    ("actor", "L01", "a nobody", "L01.nobody", "no category", "region of itself alone", "-"),
    ("actor", "L01", "a sender", "L01.snd", "EXTERNAL-SENDERS only", "member of EXTERNAL-SENDERS", "-"),
    ("actor", "L01", "member of K", "L01.m1", "human;nested_in=L01.class-k", "member of CAT.human, nested in K", "-"),
    ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; mirror of c1's path-a, path-a", "-"),
    ("thing", "L01", "file Z outside", "L01.file-z", "OBJ.path", "before step 1; mirror of c1's path-z", "-"),
    ("thing", "L01", "path-a", "path-a", "OBJ.path", "existing thing of c1's record; no birth", "exact"),
    ("act", "L01", "1", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
    ("act", "L01", "2", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=sit.OPEN-check=fails", "MAPPED", "-", "c"),
    ("act", "L01", "3", "actor=L01.nobody;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
    ("act", "L01", "4", "actor=-;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "ASSERTED", "-", "c"),
    ("act", "L01", "5", "actor=L01.u;op=KEY;object=L01.file-f;target=L01.file-f;situation=inside", "KEY(operation)", "-", "c"),
    ("act", "L01", "6", "actor=L01.u;op=UNDECLARED:nothing;object=L01.file-f;target=L01.file-f;situation=inside", "UNDECLARED", "-", "c"),
    ("act", "L01", "7", "actor=L01.u;op=@FIRST-DECLARED;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
    ("act", "L01", "8", "actor=L01.snd;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
    ("act", "L01", "9", "actor=L01.u;op=OPEN;object=L01.file-z;target=L01.file-f;situation=inside", "MAPPED", "-", "c"))


def mini_row(step, verdict="ALLOW"):
    return {"file": os.path.basename(sc.LIFECYCLE), "lifecycle": "1", "step": step, "actor": "a", "operation": "o", "object": "b", "target": "c", "details": "d", "verdict": verdict, "cited": "x", "row": 0}


class TestMapApplier(unittest.TestCase):
    """The applier of the map (the second run): the scratch world is born from the map by the creator's rows, the situation rows are carried, the quarter counts the decided acts. Run on a made-up world; the real run is made once, by the one command."""

    def test_the_second_map_supersedes_the_first_where_they_differ_and_adds_the_rest(self):
        one = tsv(("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"), ("actor", "L01", "x", "A", "KEY", "-", "-"), ("actor", "L01", "y", "B", "human", "-", "-"))
        two = tsv(("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"), ("actor", "L01", "x", "A", "human", "-", "-"), ("actor", "L01", "z", "C", "human", "-", "-"))
        m = sc.overlay(one, two)
        self.assertEqual(m[("actor", "L01", "x")][4], "human")
        self.assertEqual(m[("actor", "L01", "y")][3], "B")
        self.assertIn(("actor", "L01", "z"), m)
        with self.assertRaises(ValueError):
            sc.parse_map("actor\tL01\tonly three")

    def test_births_mirror_the_sample_and_the_kind(self):
        side = sc.c1_for_tests().parse_side(MINI_SIDE)
        extra = sc.birth_rows(side, sc.overlay(MINI_MAP))
        members = {}
        for k, a, b, c, d, _ in extra:
            if k == "member":
                members.setdefault(c, []).append((a, b))
        self.assertEqual(members["L01.u"], [("CAT.human", "actor")])                              # a crafted human is a member of its category and of nothing else on the actor axis
        self.assertEqual(members["L01.snd"], [("EXTERNAL-SENDERS", "actor")])                     # a sender of the tunnel: that class only, not CAT.ai
        self.assertNotIn("L01.nobody", members)                                                   # an actor in no category: a region of itself alone
        self.assertIn(("thing", "L01.nobody", "actor", "-", "-", 0), extra)
        self.assertEqual(sorted(members["L01.file-f"]), [("OBJ.path", "object"), ("TGT.path", "target"), ("VIEW.human", "object")])          # the K-a mirror: every class that holds path-a
        self.assertEqual(sorted(members["L01.file-z"]), [("OBJ.path", "object")])                 # the K-z mirror: held by no view
        self.assertIn(("link", "made-by", "L01.file-f", "L01.mk", "-", 0), extra)
        self.assertIn(("class", "L01.class-k", "actor", "-", "-", 0), extra)
        self.assertIn(("member", "L01.class-k", "actor", "L01.m1", "-", 0), extra)
        self.assertFalse([e for e in extra if e[1] == "path-a" and e[0] == "thing"])               # an existing thing is not born again

    def run_mini(self):
        acts = [(mini_row(str(i)), None) for i in range(1, 10)]
        return sc.run_mapped(MINI_SIDE, sc.overlay(MINI_MAP), acts, "OPEN", c1=sc.c1_for_tests())

    def test_the_mapped_acts_are_decided_and_the_rest_listed_apart(self):
        results, apart, record = self.run_mini()
        got = dict((r["step"], (r["verdict"], r["cite"])) for r in results)
        self.assertEqual(got["1"], ("ALLOW", "R1"))                                               # a crafted human reads a mirrored file
        self.assertEqual(got["2"], ("REFUSE", "L4"))                                              # the situation axis carried OUTSIDE: no region holds the point
        self.assertEqual(got["3"], ("REFUSE", "L4"))                                              # an actor in no category
        self.assertEqual(got["7"], ("ALLOW", "R1"))                                               # @FIRST-DECLARED read as the first operation given
        self.assertEqual(got["8"], ("REFUSE", "L4"))                                              # a sender of the tunnel is in no category of the rule
        self.assertEqual(got["9"], ("ALLOW", "R1"))                                               # the outside file is held by the object class; the sight is a rule of the real set, not of this one
        apart_by = dict((r["step"], r["status"]) for r in apart)
        self.assertEqual(apart_by["4"], "ASSERTED")
        self.assertTrue(apart_by["5"].startswith("KEY"))
        self.assertEqual(apart_by["6"], "UNDECLARED")
        self.assertEqual(sorted(r["step"] for r in results), ["1", "2", "3", "7", "8", "9"])
        for r in apart:
            if r["status"] != "UNDECLARED":
                self.assertIsNone(r["same"])                                                      # a KEY or asserted act is not decided
        undecl = [r for r in apart if r["status"] == "UNDECLARED"][0]
        self.assertEqual((undecl["verdict"], undecl["cite"], undecl["by"]), ("REFUSE", "form:not-a-thing-of-the-axis", "form"))   # read, refused by form by name, and counted apart

    def test_the_situation_axes_of_the_operation_are_carried_inside_by_default(self):
        _, _, record = self.run_mini()
        status, act = sc.act_from_map(sc.overlay(MINI_MAP), "L01", "1", record, "OPEN")
        self.assertEqual(act["sit.OPEN-check"], "passes")
        status, act = sc.act_from_map(sc.overlay(MINI_MAP), "L01", "2", record, "OPEN")
        self.assertEqual(act["sit.OPEN-check"], "fails")
        self.assertEqual(sc.situation_axes(record, "WRITE", record.next_position()), {})          # no rule in force holds WRITE

    def test_stop_d_counts_only_the_decided_acts(self):
        ok = {"same": True}
        bad = {"same": False}
        self.assertEqual(sc.stop_d([ok, ok, ok, bad]), (4, 1, False))                            # exactly a quarter does not fire
        self.assertEqual(sc.stop_d([ok, ok, bad, bad]), (4, 2, True))
        self.assertEqual(sc.stop_d([]), (0, 0, False))
        results, apart, _ = self.run_mini()
        text = sc.second_text(results, apart)
        self.assertIn("# %d DECIDED acts" % len(results), text)
        self.assertIn("LISTED APART", text)

    def test_the_first_declared_operation_is_read_from_the_side_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ops.tsv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("id\tterm\tlayer\n# a comment\nT-S-001\tCREATE-OP\t3\nT-S-002\tCREATE-RULE\t3\n")
            self.assertEqual(sc.first_declared_operation(p), "CREATE-OP")

    def test_the_integrity_check_names_an_id_that_is_no_thing(self):
        _, _, record = self.run_mini()
        self.assertEqual(sc.map_integrity(sc.overlay(MINI_MAP), record), [])
        bad = sc.overlay(MINI_MAP, tsv(("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"),
                                       ("act", "L01", "1", "actor=L01.ghost;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c")))
        self.assertEqual(sc.map_integrity(bad, record), [("L01", "1", "actor", "L01.ghost")])    # the check can fail

    def test_a_rule_row_of_the_map_is_born_as_a_decided_rule_of_the_world(self):
        """The third map's rule row: scope (a class on the actor axis, the first declared operation, one thing), outcome, cite and a decision row; the nested member is allowed, another actor is not."""
        mp = tsv(("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"),
                 ("actor", "L01", "member of K", "L01.m1", "human;nested_in=L01.class-k", "member of CAT.human, nested in K", "-"),
                 ("actor", "L01", "user U", "L01.u", "human", "member of CAT.human", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; mirror of c1's path-a, path-a", "-"),
                 ("rule", "L01", "an allowance for class K", "L01.K-ALLOWS", "actor=L01.class-k;operation=@FIRST-DECLARED;object=L01.file-f;target=L01.file-f", "born before step 1", "cite=L4; no situation axis"),
                 ("act", "L01", "1", "actor=L01.m1;op=@FIRST-DECLARED;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
                 ("act", "L01", "2", "actor=L01.u;op=@FIRST-DECLARED;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"))
        side = MINI_SIDE + tsv(("thing", "WRITE2", "operation", "-", "-"))
        results, apart, record = sc.run_mapped(side, sc.overlay(mp), [(mini_row("1"), None), (mini_row("2"), None)], "WRITE2", c1=sc.c1_for_tests())
        got = dict((r["step"], (r["verdict"], r["cite"])) for r in results)
        self.assertEqual(got["1"], ("ALLOW", "L01.K-ALLOWS"))
        self.assertEqual(got["2"], ("REFUSE", "L4"))
        self.assertIn("L01.K-ALLOWS", record.rules)
        self.assertEqual(record.rules.count("L01.K-ALLOWS"), 1)

    def test_an_actor_whose_text_states_no_distinction_is_decided_once_per_inside_class(self):
        mp = tsv(("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"),
                 ("actor", "L01", "actor A", "L01.a", "UNCLASSED", "no class", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; mirror of c1's path-a, path-a", "-"),
                 ("act", "L01", "1", "actor=L01.a;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
                 ("act", "LM.M-01", "M-01", "actor=L01.a;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"))
        must_not = dict(mini_row("M-01", "REFUSE"), lifecycle="M")
        results, apart, record = sc.run_mapped(MINI_SIDE, sc.overlay(mp), [(mini_row("1", "ALLOW"), None), (must_not, None)], "OPEN", c1=sc.c1_for_tests())
        by = dict((r["step"], r) for r in results)
        plain = by["1"]
        self.assertEqual([v[0] for v in plain["variants"]], ["human", "ai", "program", "system"])      # four inside classes, no counterparty in a non-must-not act
        self.assertEqual([v[1] for v in plain["variants"]], ["ALLOW", "REFUSE", "REFUSE", "REFUSE"])    # R1 names CAT.human only: the class changes the verdict
        self.assertEqual((plain["same"], plain["verdict"]), ("MIXED", "BY-CLASS"))                    # listed for the file's author, not equal and not wrong in every class
        mn = by["M-01"]
        self.assertEqual([v[0] for v in mn["variants"]], ["human", "ai", "program", "system", "counterparty"])     # a must-not act: once more for a counterparty
        self.assertEqual(mn["variants"][-1][1], "REFUSE")                                             # no rule names a counterparty
        self.assertEqual(mn["same"], "MIXED")
        n, diff, over = sc.stop_d(results)
        self.assertEqual((n, diff), (2, 2))                                                           # a class-dependent act is not equal
        text = sc.differences_text(results)
        self.assertEqual(text.count("class-dependent"), 2)
        pc = sc.per_class_text(results)
        self.assertEqual(len(pc.strip().split("\n")) - 1, 9)                                         # 4 + 5 lines, each beside the file's verdict
        self.assertIn("counterparty", pc)

    def test_an_unclassed_actor_is_born_once_per_class_and_a_counterparty_in_no_category(self):
        mp = tsv(("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"),
                 ("actor", "L01", "actor A", "L01.a", "UNCLASSED;made_by=L01.file-f", "no class", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; mirror of c1's path-a, path-a", "-"))
        side = sc.c1_for_tests().parse_side(MINI_SIDE)
        extra = sc.birth_rows(side, sc.overlay(mp))
        members = {}
        for k, a, b, c, d, _ in extra:
            if k == "member":
                members.setdefault(c, []).append(a)
        self.assertEqual(members["L01.a@human"], ["CAT.human", "L01.a@any"])                         # its category, and the class that holds the user's variants
        self.assertEqual(members["L01.a@ai"], ["CAT.ai", "L01.a@any"])
        self.assertEqual(members["L01.a@program"], ["CAT.program", "L01.a@any"])
        self.assertEqual(members["L01.a@system"], ["CAT.system", "L01.a@any"])
        self.assertNotIn("L01.a@counterparty", members)                                               # outside the rule system: no class holds it
        self.assertIn(("thing", "L01.a@counterparty", "actor", "-", "-", 0), extra)
        self.assertEqual(len([e for e in extra if e[0] == "link"]), 5)                                # the made-by link rides every variant

    def test_a_drivers_act_names_the_device_as_object_and_an_unbound_devices_report_has_no_window(self):
        mp = tsv(("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note"),
                 ("actor", "L01", "device D", "L01.driver", "program", "the driver", "-"),
                 ("thing", "L01", "device D", "L01.dev", "OBJ.path; TGT.path", "before step 1; mirror of c1's path-a, path-a", "-"),
                 ("act", "L01", "1", "actor=L01.driver;op=OPEN;object=L01.dev;target=L01.dev;situation=inside", "MAPPED", "-", "c"),
                 ("act", "L01", "2", "actor=L01.driver;op=OPEN;object=L01.dev;target=L01.dev;situation=sit.OPEN-check=fails", "MAPPED", "-", "c"))
        results, _a, _r = sc.run_mapped(MINI_SIDE, sc.overlay(mp), [(mini_row("1"), None), (mini_row("2", "REFUSE"), None)], "OPEN", c1=sc.c1_for_tests())
        got = dict((r["step"], r["verdict"]) for r in results)
        self.assertEqual(got["1"], "REFUSE")                                                          # a program driver is in no rule of this world; the device is named as the object
        self.assertEqual(got["2"], "REFUSE")

    def test_an_allowed_act_is_replayed_so_the_scenarios_own_rule_is_in_force_for_its_next_steps(self):
        """THE REPLAY: step 1 is ALLOWED and writes a rule; step 2 (a stranger in no category) is allowed by it; step 3 is ALLOWED and retires it; step 4 is refused again; a second scenario sees none of it."""
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        act = lambda scn, step, actor, op: ("act", scn, step, "actor=%s;op=%s;object=L01.file-f;target=L01.file-f;situation=inside" % (actor, op), "MAPPED", "-", "c")
        mp = tsv(hd, ("actor", "L01", "user U", "L01.u", "human", "member of CAT.human", "-"), ("actor", "L01", "a stranger", "L01.s", "no category", "region of itself alone", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"),
                 ("effect", "L01", "1#1", "L01.E1", "rule", "actor=L01.s;operation=WRITE;object=L01.file-f;target=L01.file-f", "cite=L4"),
                 ("effect", "L01", "3#1", "L01.E1", "retire", "-", "-"),
                 act("L01", "1", "L01.u", "OPEN"), act("L01", "2", "L01.s", "WRITE"), act("L01", "3", "L01.u", "OPEN"), act("L01", "4", "L01.s", "WRITE"), act("L02", "1", "L01.s", "WRITE"))
        rows = [(mini_row("1"), None), (mini_row("2"), None), (mini_row("3"), None), (mini_row("4", "REFUSE"), None), (dict(mini_row("1"), lifecycle="2"), None)]
        results, _apart, base = sc.run_mapped(MINI_SIDE, sc.overlay(mp), rows, "OPEN", c1=sc.c1_for_tests())
        got = dict(((r["lifecycle"], r["step"]), r["verdict"]) for r in results)
        self.assertEqual(got[("1", "2")], "ALLOW")                                                    # the rule step 1 wrote is in force
        self.assertEqual(got[("1", "4")], "REFUSE")                                                   # retired by step 3
        self.assertEqual(got[("2", "1")], "REFUSE")                                                   # another scenario's world has no such rule
        self.assertNotIn("L01.E1", base.rules)                                                        # the base record is untouched
        before = loop.decide({"actor": "L01.s", "operation": "WRITE", "object": "L01.file-f", "target": "L01.file-f"}, base)
        self.assertEqual(before["verdict"], "REFUSE")

    def test_an_act_that_is_refused_writes_nothing(self):
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        mp = tsv(hd, ("actor", "L01", "a stranger", "L01.s", "no category", "-", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"),
                 ("effect", "L01", "1#1", "L01.E1", "rule", "actor=L01.s;operation=WRITE;object=L01.file-f;target=L01.file-f", "cite=L4"),
                 ("act", "L01", "1", "actor=L01.s;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
                 ("act", "L01", "2", "actor=L01.s;op=WRITE;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"))
        results, _a, _b = sc.run_mapped(MINI_SIDE, sc.overlay(mp), [(mini_row("1", "REFUSE"), None), (mini_row("2", "REFUSE"), None)], "OPEN", c1=sc.c1_for_tests())
        self.assertEqual([r["verdict"] for r in results], ["REFUSE", "REFUSE"])                       # step 1 was refused, so its rule was never written

    def test_the_checker_and_mode_and_asserted_acts_are_listed_apart_and_not_counted(self):
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        mp = tsv(hd, ("actor", "L01", "user U", "L01.u", "human", "-", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"),
                 ("act", "L01", "1", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "CHECKER", "-", "c"),
                 ("act", "L01", "2", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "KEY(mode)", "-", "c"),
                 ("act", "L01", "3", "actor=-;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "ASSERTED", "-", "c"),
                 ("reason", "L01", "1", "a reason line", "-", "-", "-"))
        results, apart, _ = sc.run_mapped(MINI_SIDE, sc.overlay(mp), [(mini_row("1", "REFUSE"), None), (mini_row("2"), None), (mini_row("3"), None)], "OPEN", c1=sc.c1_for_tests())
        self.assertEqual(results, [])
        by = dict((r["step"], r) for r in apart)
        self.assertEqual(by["1"]["verdict"], "ALLOW")                                                 # the checker's act is decided, and listed apart
        self.assertIn("checker's refusal, not a difference", by["1"]["reason"])
        self.assertIn("a reason line", by["1"]["reason"])
        self.assertEqual((by["2"]["verdict"], by["3"]["verdict"]), ("-", "-"))
        self.assertEqual(sc.stop_d(results), (0, 0, False))

    def test_explicit_variants_and_a_counterparty_and_the_any_class(self):
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        mp = tsv(hd, ("actor", "L01", "actor A", "L01.a", "UNCLASSED;variants=human,ai,program", "-", "-"), ("actor", "L01", "actor B", "L01.b", "counterparty", "-", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"),
                 ("act", "LM.M-01", "M-01", "actor=L01.a;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
                 ("act", "NM.M-02", "M-02", "actor=L01.b;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"))
        rows = [(dict(mini_row("M-01", "REFUSE"), lifecycle="M"), None), (dict(mini_row("M-02", "REFUSE"), lifecycle="M", file=os.path.basename(sc.MUST_NOT)), None)]
        results, _a, record = sc.run_mapped(MINI_SIDE, sc.overlay(mp), rows, "OPEN", c1=sc.c1_for_tests())
        by = dict((r["step"], r) for r in results)
        self.assertEqual([v[0] for v in by["M-01"]["variants"]], ["human", "ai", "program"])         # exactly the listed classes, no system, no counterparty
        self.assertEqual((by["M-02"]["verdict"], by["M-02"]["variants"][0][0]), ("REFUSE", "-"))     # one counterparty, one verdict
        self.assertIn("L01.a@any", record.things("actor"))
        self.assertNotIn("L01.a@system", record.things("actor"))

    def test_a_thing_row_names_its_mirrors_and_a_class_row_its_members(self):
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        mp = tsv(hd, ("thing", "L01", "file Z", "L01.z", "OBJ.path", "before step 1; MIRROR object=path-z", "-"), ("thing", "L01", "bare", "L01.bare", "?", "before step 1; MIRROR object=- target=-", "-"),
                 ("thing", "L01", "tgt", "L01.tgt", "TGT.path", "before step 1; MIRROR target=path-a", "-"),
                 ("class", "L01", "group", "L01.group", "object", "L01.z;L01.bare", "-"))
        side = sc.c1_for_tests().parse_side(MINI_SIDE)
        extra = sc.birth_rows(side, sc.overlay(mp))
        members = {}
        for k, a, b, c, d, _ in extra:
            if k == "member":
                members.setdefault(c, []).append((a, b))
        self.assertEqual(members["L01.z"], [("OBJ.path", "object"), ("L01.group", "object")])         # the K-z mirror: held by no view
        self.assertEqual(members["L01.tgt"], [("TGT.path", "target")])
        self.assertIn(("thing", "L01.bare", "object", "-", "-", 0), extra)
        self.assertIn(("thing", "L01.bare", "target", "-", "-", 0), extra)
        self.assertIn(("class", "L01.group", "object", "-", "-", 0), extra)

    def test_the_scenario_key_follows_the_files_name_and_a_step_may_be_a_decimal(self):
        self.assertEqual(sc.scenario_of({"file": "AWIG-LIFECYCLE-SCENARIOS-v0.7-2026-12-05.tsv", "lifecycle": "6", "step": "1.1"}), "L06")          # NOTE[SC7] re-pointed from v0.4 (the name only: the letter is the same); NOTE[AC1] re-pointed from v0.3
        self.assertEqual(sc.scenario_of({"file": "AWIG-THE-MORE-ACTS-v0.2-2026-11-07.tsv", "lifecycle": "MORE", "step": "MORE-04"}), "E.MORE")
        self.assertEqual(sc.scenario_of({"file": "AWIG-MUST-NOT-ACTS-v0.1-2026-11-02.tsv", "lifecycle": "M", "step": "M-03"}), "NM.M-03")
        with self.assertRaises(ValueError):
            sc.scenario_of({"file": "other.tsv", "lifecycle": "1", "step": "1"})
        acts, _ = sc.read_acts()
        self.assertIn(("L06", "1.1"), [(sc.scenario_of(r), r["step"]) for r, _a in acts])             # the row is read from the standing file (v0.7 keeps v0.4's row, which keeps v0.3's); SC-7 comment re-cut from 'the v0.4 row'
        self.assertTrue(os.path.basename(sc.LIFECYCLE).startswith("AWIG-LIFECYCLE-SCENARIOS-v0.7"))          # NOTE[SC7] re-pointed from v0.4; NOTE[AC1] re-pointed from v0.3
        self.assertTrue(os.path.basename(sc.MORE).startswith("AWIG-THE-MORE-ACTS-v0.2"))

    def test_the_real_maps_effects_and_classes_build_a_whole_world_for_each_scenario(self):
        """No decision is asked: each scenario with effect rows gets its world built with the effects in, and every name an effect rule scopes is a thing or a class of its axis there."""
        m = sc.overlay(*[read(p) for p in sc.map_paths()])
        c1 = sc.c1_for_tests()
        first_op = sc.first_declared_operation()
        side0 = c1.parse_side(read(sc.SIDE))
        side = side0 + sc.birth_rows(side0, m, first_op)
        eff = sc.effects_index(m, first_op)
        self.assertGreater(len(eff), 0)
        for scn in sorted(set(k[0] for k in eff)):
            s2 = list(side)
            for key in sorted(k for k in eff if k[0] == scn):
                s2 += eff[key]
            rec = sc.build_record(c1, s2)
            for key in (k for k in eff if k[0] == scn):
                for row in eff[key]:
                    if row[0] == "scope":
                        axis, val = row[2], row[3]
                        self.assertTrue(val in rec.things(axis) or val in rec.terms or val == first_op, "%s: %s on %s" % (scn, val, axis))

    def test_a_value_the_allowed_act_wrote_is_read_on_the_situation_axis_by_the_next_acts(self):
        """The file's permission value (lifecycle 2): step 1 is ALLOWED and writes the value 'fails' for OPEN on the class of files; step 2, the same act, now carries it and no rule holds the point; a second scenario is unmoved."""
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        row = lambda scn, step: ("act", scn, step, "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c")
        mp = tsv(hd, ("actor", "L01", "user U", "L01.u", "human", "member of CAT.human", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"),
                 ("class", "L01", "files", "L01.files", "object", "L01.file-f", "-"),
                 ("effect", "L01", "1#1", "OPEN", "fact", "sit.OPEN-check=fails", "objects=L01.files; the grant wrote the value"),
                 row("L01", "1"), row("L01", "2"), row("L02", "1"))
        self.assertEqual(sc.facts_index(sc.overlay(mp))[("L01", "1")][0][:3], ("OPEN", {"L01.file-f"}, "sit.OPEN-check"))
        rows = [(mini_row("1"), None), (mini_row("2", "REFUSE"), None), (dict(mini_row("1"), lifecycle="2"), None)]
        results, _a, _b = sc.run_mapped(MINI_SIDE, sc.overlay(mp), rows, "OPEN", c1=sc.c1_for_tests())
        got = dict(((r["lifecycle"], r["step"]), r["verdict"]) for r in results)
        self.assertEqual(got[("1", "1")], "ALLOW")
        self.assertEqual(got[("1", "2")], "REFUSE")                                                   # the value written by step 1 is read by step 2
        self.assertEqual(got[("2", "1")], "ALLOW")                                                    # another scenario's world has no such value

    def test_the_real_facts_name_classes_with_members(self):
        m = sc.overlay(*[read(p) for p in sc.map_paths()])
        facts = sc.facts_index(m)
        self.assertGreater(len(facts), 0)
        for key, lst in facts.items():
            for fop, members, ax, val in lst:
                self.assertTrue(members, "no members for the fact %r %r" % (key, fop))
                self.assertTrue(ax.startswith(loop.SITUATION))

    def test_map_six_reads_the_three_fixes_of_the_fresh_run(self):
        """mtr :9539 (1), (2), (5) in the real maps: L10.10's actor is a counterparty; lifecycle 12's body is SYSTEM in every act that names it; lifecycle 16's staff member is in L16.staff and the obligation is an effect rule of that class."""
        m = sc.overlay(*[read(p) for p in sc.map_paths()])
        f10, _ = sc.parse_packed(m[("act", "L10", "10")][3])
        cp = [r for k, r in m.items() if k[0] == "actor" and k[1] == "L10" and r[3] == f10["actor"]][0]
        self.assertEqual(cp[4].split(";")[0], "counterparty")
        self.assertNotIn(f10["actor"], sc.unclassed_map(m))
        for step in ("3", "4", "5", "6"):
            f, _ = sc.parse_packed(m[("act", "L12", step)][3])
            self.assertNotIn("L12.the-body", [f["actor"], f["object"], f["target"]], "step " + step)
        self.assertEqual(sc.parse_packed(m[("act", "L12", "5")][3])[0]["actor"], "SYSTEM")
        staff = m[("actor", "L16", "a staff member")]
        self.assertIn("nested_in=L16.staff", staff[4])
        self.assertNotIn("L05.staff", staff[4])
        eff = m[("effect", "L16", "7#1")]
        self.assertEqual((eff[4], dict(p.split("=", 1) for p in eff[5].split(";"))["actor"]), ("rule", "L16.staff"))
        self.assertEqual(sc.parse_packed(m[("act", "L16", "8")][3])[0]["actor"], staff[3])           # the act that the class holds

    def test_a_value_written_at_the_scenarios_genesis_is_read_by_every_act_of_it(self):
        """The body's mode (c1's sit.body-mode): a step-0 fact with operation * and objects * is carried by the scenario's first act; a second scenario without it is unmoved."""
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        mp = tsv(hd, ("actor", "L01", "user U", "L01.u", "human", "member of CAT.human", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"),
                 ("effect", "L01", "0#1", "*", "fact", "sit.OPEN-check=fails", "objects=*; the mode at the genesis"),
                 ("act", "L01", "1", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
                 ("act", "L02", "1", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"))
        self.assertEqual(sc.facts_index(sc.overlay(mp))[("L01", "0")][0][:2], ("*", {"*"}))
        rows = [(mini_row("1", "REFUSE"), None), (dict(mini_row("1"), lifecycle="2"), None)]
        results, _a, _b = sc.run_mapped(MINI_SIDE, sc.overlay(mp), rows, "OPEN", c1=sc.c1_for_tests())
        got = dict((r["lifecycle"], r["verdict"]) for r in results)
        self.assertEqual((got["1"], got["2"]), ("REFUSE", "ALLOW"))

    def test_map_six_mirrors_program_p_as_a_program_never_human_and_maps_the_survival_acts(self):
        m = sc.overlay(*[read(p) for p in sc.map_paths()])
        for scn in ("L15", "LM.M-18", "NM.M-18"):
            row = m[("thing", scn, "program P")]
            self.assertIn("MIRROR object=prog1", row[5])
            self.assertNotIn("h1", row[5])
        for f in ("LM", "NM"):
            for st in ("M-29", "M-30", "M-31", "M-32", "M-33", "M-34"):
                a = m[("act", f + "." + st, st)]
                self.assertEqual(a[4], "MAPPED")
                e = m[("effect", f + "." + st, "0#1")]
                self.assertEqual((e[3], e[4], e[5]), ("*", "fact", "sit.body-mode=survival"))          # map data, inert once the axis left (AWIG-SV1 PART 2A)
                if st in ("M-29", "M-30", "M-32"):
                    self.assertEqual(sc.parse_packed(a[3])[0]["actor"], "surv")          # the body holds no region of these: REFUSE by L4
                else:          # archi :10427: the act of the program that was shed, by the tenth map
                    crafted = "%s.%s.the-body-in-survival-mode" % (f, st)
                    self.assertEqual(sc.parse_packed(a[3])[0]["actor"], crafted)
                    ar = m[("actor", f + "." + st, "the body in survival mode")]
                    self.assertEqual((ar[3], ar[4]), (crafted, "program;shed=1"))

    def test_a_situation_coordinate_a_rule_does_not_name_is_not_read_by_it(self):
        """C11: a point is tested on the region's own dimensions. R1 names no sit.extra: an act carrying it is still held by R1; a rule that names an axis the act lacks still holds no point."""
        side = MINI_SIDE + tsv(("thing", "x1", "sit.extra", "-", "-"))
        table, lines = sc.rs.encode(sc.store_rows(sc.c1_for_tests(), sc.c1_for_tests().parse_side(side)))
        rec = loop.Record(lines, table)
        act = {"actor": "owner", "operation": "OPEN", "object": "path-a", "target": "path-a", "sit.OPEN-check": "passes", "sit.extra": "x1"}
        v = loop.decide(act, rec)
        self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", "R1"))
        self.assertNotIn("sit.extra", v["read"][0][1])                                                # R1 did not read it
        gone = dict(act)
        del gone["sit.OPEN-check"]                                                                  # an axis the rule names and the act lacks: no point
        self.assertEqual(loop.decide(gone, rec)["verdict"], "REFUSE")

    def test_every_scenarios_genesis_writes_the_body_mode_first_and_its_own_step_zero_fact_overrides_it(self):
        hd = ("row_kind", "scenario", "cell", "maps_to", "class_or_status", "born", "note")
        mp = tsv(hd, ("actor", "L01", "user U", "L01.u", "human", "-", "-"),
                 ("thing", "L01", "file F", "L01.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"),
                 ("effect", "*", "0#1", "*", "fact", "sit.OPEN-check=fails", "objects=*; every genesis"),
                 ("effect", "L02", "0#1", "*", "fact", "sit.OPEN-check=passes", "objects=*; this scenario's own genesis"),
                 ("act", "L01", "1", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"),
                 ("act", "L02", "1", "actor=L01.u;op=OPEN;object=L01.file-f;target=L01.file-f;situation=inside", "MAPPED", "-", "c"))
        rows = [(mini_row("1", "REFUSE"), None), (dict(mini_row("1"), lifecycle="2"), None)]
        results, _a, _b = sc.run_mapped(MINI_SIDE, sc.overlay(mp), rows, "OPEN", c1=sc.c1_for_tests())
        got = dict((r["lifecycle"], r["verdict"]) for r in results)
        self.assertEqual((got["1"], got["2"]), ("REFUSE", "ALLOW"))

    def test_map_seven_writes_the_genesis_mode_and_fixes_lifecycle_twelve_by_the_declared_kinds(self):
        m = sc.overlay(*[read(p) for p in sc.map_paths()[:11]])          # SC-7 RE-CUT, named old to new: was sc.map_paths() (all eleven then); this claim is about maps 1 to 11, and the twelfth (SC-7) gives lifecycle 12 step 6 the engine
        g = m[("effect", "*", "0#1")]
        self.assertEqual((g[3], g[4], g[5]), ("*", "fact", "sit.body-mode=not-survival"))
        f4 = sc.parse_packed(m[("act", "L12", "4")][3])[0]
        self.assertEqual((f4["actor"], f4["target"]), ("SYSTEM", "L12.the-clock"))                    # TICK: the clock itself is the target
        f5 = sc.parse_packed(m[("act", "L12", "5")][3])[0]
        self.assertEqual((f5["op"], f5["target"]), ("WRITE-ACTIVITY", "record"))                      # SYS-RECORD's target class holds c1's thing record
        self.assertIn("activity-a", m[("thing", "L12", "the body's own activity")][5])
        f6 = sc.parse_packed(m[("act", "L12", "6")][3])[0]
        self.assertEqual((f6["op"], f6["object"], f6["target"]), ("attestation", "L12.the-body-s-attestation", "L12.the-body-s-attestation"))
        self.assertIn("record-a", m[("thing", "L12", "the body's attestation record")][5])

    def test_the_lifecycle_word_is_approve_rule_the_end_is_its_existence_detail_and_c1s_text_is_renamed_at_the_boundary(self):
        self.assertEqual((loop.DECIDE, loop.RETIRE), ("approve-rule", "existence"))          # NOTE[RT1-S3] ruling 6: one decision word; the end is a decision row with the detail existence 0, RETIRE is its label
        c1 = sc.c1_for_tests()
        raw = c1.store_rows(c1.parse_side(MINI_SIDE))
        self.assertIn("decide", [r["action"] for r in raw])                                           # (c1)'s text format still says decide
        renamed = sc.store_rows(c1, c1.parse_side(MINI_SIDE))
        acts = [r["action"] for r in renamed]
        self.assertIn("approve-rule", acts)
        self.assertNotIn("decide", acts)
        self.assertNotIn("decide", [r["object"] for r in renamed if r["action"] == sc.CREATE])         # the word is born under its new name
        table, lines = sc.rs.encode(renamed)
        rec = loop.Record(lines, table)
        self.assertEqual(rec.rules, ["R1"])                                                           # the rule's decision row is read under the new word
        src = read(LOOP_PATH)
        self.assertNotIn('"decide"', src.split('"""', 2)[2])                                          # the loop's code names the old word nowhere

    def test_the_command_writes_no_map_file(self):
        src = read(SCEN_PATH)
        body = src[src.index('if "--second" in argv:'):src.index('if "--files" in argv:')]
        self.assertIn('("SECOND-RUN.txt", text), ("DIFFERENCES.tsv", diff), ("LISTED-APART.tsv", ap), ("PER-CLASS.tsv", pc)', body)
        self.assertNotIn("CELL-MAPPING", body)
        self.assertEqual(body.count('"w"'), 1)

    def test_the_real_maps_cover_every_act_and_are_whole_in_the_born_world(self):
        """No decision is asked: the two maps overlay, every act of the three files has a row, and every id the map names is a thing of its axis in the world the map births."""
        texts = [read(p) for p in sc.map_paths()]
        m = sc.overlay(*texts)
        acts, _ = sc.read_acts()
        for row, _a in acts:
            self.assertIn(("act", sc.scenario_of(row), row["step"]), m, "no map row for %s %s" % (sc.scenario_of(row), row["step"]))
        words_ = set(r[4].split("(")[0] for k, r in m.items() if k[0] == "act")
        self.assertTrue(words_ <= {"MAPPED", "KEY", "ASSERTED", "UNDECLARED", "CHECKER"}, words_)
        c1 = sc.c1_for_tests()
        first_op0 = sc.first_declared_operation()
        side = c1.parse_side(read(sc.SIDE))
        side = side + sc.birth_rows(side, m, first_op0)
        table, lines = sc.rs.encode(sc.store_rows(c1, side))
        record = loop.Record(lines, table)
        missing = sc.map_integrity(m, record)
        # the six operations that the operations side file declares and (c1)'s record does not yet hold (the first map's listing): build (a)'s resume and (c1)'s re-run bring them; every other id is a thing of its axis
        awaiting = {"CREATE-ACTOR", "CREATE-INFO", "CREATE-OP", "CREATE-TUNNEL", "CREATE-VIEW", "FOUND-STORE"}
        self.assertEqual([x for x in missing if not (x[2] == "operation" and x[3] in awaiting)], [])
        rows_acts = dict(((sc.scenario_of(r), r["step"]), r) for r, _a in acts)
        first_op = sc.first_declared_operation()
        bad_sit = []
        for (scn, step), row in rows_acts.items():                  # the acts are built (no decision asked): each situation coordinate a map or an inside default gives is a thing of its axis
            status, act = sc.act_from_map(m, scn, step, record, first_op)
            for ax, v in (act or {}).items():
                if ax.startswith(loop.SITUATION) and v not in record.things(ax):
                    bad_sit.append((scn, step, ax, v))
        self.assertEqual(bad_sit, [])
        for n in (1, 2, 3, 4, 5, 6, 7, 8):        # each later map differs from the overlay of the earlier ones where its key is repeated (NOTE[AC1] maps 8 and 9 are the seventh and eighth index)
            earlier = sc.overlay(*texts[:n])
            for r in sc.parse_map(texts[n]):
                k = (r[0], r[1], r[2])
                if k in earlier:
                    self.assertNotEqual(r, earlier[k], "a row of map %d repeats the earlier maps': %r" % (n + 1, k))


# ---------------------------------------------------------------------------------------------------------------------------------- --copy (mtr :9710)

def write_candidate(workdir, rows, prefixed=(), payload_on=None, drop=lambda r: False):
    """A candidate folder (candidate-founding.lines, candidate-names.tsv) in the master record's form from scratch-form rows: an axis is written as an id in the detail of a region, holds and scope row, the four axes are born,
    the operations in `prefixed` are born with the old kind prefix (op:read) and the other columns write them without it, a row `payload_on` carries a blob reference after its tab. -> the names table."""
    rows = [dict(r) for r in rows if not drop(r)]
    n = len(sc.rs.vw.SEEDS)
    rows[n:n] = [{"actor": sc.CREATOR, "action": sc.CREATE, "object": ax} for ax in sc.AXIS_ORDER]
    for i, r in enumerate(rows):          # NOTE[RT1-S3] an end row names the existence parameter by the id of its birth, which the four axis births above moved: written again from the rows as they stand
        if isinstance(r.get("object"), sc.line_form.Detailed) and r["object"].extra.endswith("-0"):
            rows[i] = dict(r, object=sc.line_form.Detailed(r["object"].value, loop.end_detail(rows)))
    for r in rows:
        holds = isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == sc.rs.HOLDS
        if r.get("object") in prefixed and (r["action"] == sc.CREATE or holds):
            r["object"] = "op:" + r["object"]
    table = sc.line_form.names_to_ids(rows)
    out = []
    for r in rows:
        a = r["action"]
        if isinstance(a, sc.line_form.Detailed):
            r = dict(r, action=sc.line_form.Detailed(a.value, table.id_of(a.extra)))
        out.append(sc.line_form.encode_row(r, table, [sc.TIME, sc.TIME, sc.TIME]).rstrip("\n"))
    if payload_on:
        out[payload_on - 1] += "\tsha256:" + "0" * 64
    with open(os.path.join(workdir, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(ln + "\n" for ln in out))
    with open(os.path.join(workdir, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
        for name, pos in sorted(table.births.items(), key=lambda kv: kv[1]):
            fh.write("%s\t%s\n" % (sc.line_form.id_text(pos), name))
    return table


def sha(path):
    import hashlib
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class TestCopy(unittest.TestCase):
    """AWIG-GL1 --copy: every region in force is read from the ROWS of a candidate copy through the region store, never from the side file. The copy here is the scratch set written in the master record's form."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = cls.tmp.name
        write_candidate(cls.dir, sc.scratch_rows(), prefixed=("read", "edit", "publish"), payload_on=3)
        cls.copy = sc.Copy(cls.dir)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_copy_of_the_scratch_set_gets_the_design_answer_for_every_case(self):
        for cid, act, want, want_cite, why in sc.scratch_cases(self.copy.base):
            v = loop.decide(act, self.copy.base)
            self.assertEqual((v["verdict"], v["cite"]), (want, want_cite), "%s: %s" % (cid, why))

    def test_the_axis_is_named_from_the_id_the_rows_write(self):
        rec = self.copy.base
        self.assertEqual(rec.axes, ["actor", "object", "operation", "target"])
        self.assertTrue(all(ax.startswith("z.") for ax in set(r["axis"] for r in rec.store.regions.values())))      # the rows write ids; the record names them
        self.assertEqual(rec.scope["R1"], {"actor": "workforce", "operation": "read", "object": "policy-document", "target": "policy-document"})

    def test_a_blob_reference_after_the_tab_is_left_off_and_the_copy_is_not_written(self):
        lines, names = sc.read_copy(self.dir)
        self.assertTrue(all("\t" not in ln and ln.count(" ") == 7 for ln in lines))
        self.assertEqual(len(lines), len(read(os.path.join(self.dir, "candidate-founding.lines")).splitlines()))
        before = (sha(os.path.join(self.dir, "candidate-founding.lines")), sha(os.path.join(self.dir, "candidate-names.tsv")))
        sc.Copy(self.dir).record([("thing", "newcomer", "actor", "-", "-", 0)])
        self.assertEqual(before, (sha(os.path.join(self.dir, "candidate-founding.lines")), sha(os.path.join(self.dir, "candidate-names.tsv"))))
        self.assertEqual(sorted(os.listdir(self.dir)), ["candidate-founding.lines", "candidate-names.tsv"])

    def test_a_kind_prefix_is_dropped_when_no_other_birth_holds_the_name_else_kept_and_spelled_from_the_region_rows(self):
        t = sc.copy_table([("z.1", "op:a"), ("z.2", "b"), ("z.3", "op:b"), ("z.4", "c"), ("z.5", "c")])
        self.assertEqual(sorted(t.births), ["a", "b", "c", "c#z.5", "op:b"])     # a: the prefix dropped; c#z.5: the second birth of c is written name#id; op:b keeps its prefix (b is held)
        with tempfile.TemporaryDirectory() as d:        # a candidate whose names file also holds a plain 'edit': op:edit keeps its prefix, and the region rows show the text the columns wrote
            table = write_candidate(d, sc.scratch_rows(), prefixed=("read", "edit", "publish"))
            with open(os.path.join(d, "candidate-names.tsv"), "a", encoding="utf-8", newline="") as fh:
                fh.write("%s\tedit\n" % sc.line_form.id_text(max(table.births.values()) + 1))
            lines, names = sc.read_copy(d)
            self.assertIn("edit", [n for _, n in names])
            self.assertIn("op:edit", [n for _, n in names])
            without = sc.copy_table(names)
            self.assertIn("op:edit", without.births)
            spelled = sc.copy_table(names, lines)
            rec = loop.Record(lines, spelled, axis_ids=True)
            self.assertIn("edit", rec.things("operation"))
            self.assertEqual(rec.store.ask_term("edit", "operation")["found"], True)
            self.assertEqual(rec.store.ask_term("op:edit", "operation")["found"], False)
            v = loop.decide({"actor": "ann", "operation": "edit", "object": "policy-document", "target": "policy-document"}, rec)
            self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", "R2"))

    EDIT = {"actor": "ann", "operation": "edit", "object": "policy-document", "target": "policy-document"}

    def test_a_rule_with_region_rows_and_no_decision_row_is_asserted_and_in_force_from_its_own_last_region_row(self):
        """mtr :9724 (1): the reading of row_check.region_inforce_first, mirrored: no decision row and no draft-rule row = asserted, in force from the last of its scope, outcome, cite and narrows rows."""
        with tempfile.TemporaryDirectory() as d:
            write_candidate(d, with_outcome(sc.scratch_rows(), "R2"), drop=lambda r: r["action"] == loop.DECIDE and r["object"] == "R2")
            c = sc.Copy(d)
            self.assertEqual(c.base.unplaced, {})                                   # nothing is left unplaced: the asserted rule's scope rows are its region
            self.assertEqual(list(c.base.asserted), ["R2"])
            self.assertEqual(c.base.rules[0], "R2")          # NOTE[RT1-S3] ruling 4: the rules are ordered by the row each is in force FROM; the asserted rule's last region row comes before the decision rows of R1 and R3
            p = c.base.asserted["R2"]
            last_outcome = max(i for i, ln in enumerate(c.lines, 1) if ln.split(" ")[1] == c.table.id_of("outcome") and c.table.names[sc.line_form.parse_id(ln.split(" ")[2])] == "R2")
            self.assertEqual(p, last_outcome)                                       # the outcome row follows the scope rows here: the last region row is the outcome row
            v = loop.decide(self.EDIT, c.base)
            self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", "R2"))
            self.assertEqual(loop.decide(dict(self.EDIT, at=p - 1), c.base)["verdict"], "REFUSE")        # before its own last region row it is in force from no line
            self.assertEqual(loop.decide(dict(self.EDIT, at=p), c.base)["cite"], "R2")

    def test_a_draft_rule_row_keeps_a_rule_with_region_rows_out_of_force_and_it_is_listed(self):
        rows = sc.scratch_rows()
        i = next(k for k, r in enumerate(rows) if r["action"] == loop.DECIDE and r["object"] == "R2")
        rows = rows[:i] + rows[i + 1:]
        first = next(k for k, r in enumerate(rows) if isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == loop.SCOPE and r["object"] == "R2")
        rows.insert(first, {"actor": sc.CREATOR, "action": loop.DRAFT, "object": "R2"})
        births = next(k for k, r in enumerate(rows) if r["action"] == sc.CREATE) + len(sc.rs.ACTS)
        rows.insert(births, {"actor": sc.CREATOR, "action": sc.CREATE, "object": loop.DRAFT})
        with tempfile.TemporaryDirectory() as d:
            write_candidate(d, rows)
            c = sc.Copy(d)
            self.assertEqual(c.base.asserted, {})
            self.assertEqual(list(c.base.unplaced), ["R2"])
            v = loop.decide(self.EDIT, c.base)
            self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))
            self.assertNotIn("R2", [r for r, _ in v["read"]])
            later = c.record([("decide", "R2", "-", "-", "-", 0)])          # a decision row laid after a draft's scope rows decides it: in force from the line after
            self.assertEqual(loop.decide(self.EDIT, later)["cite"], "R2")

    def test_a_decided_term_is_a_dot_of_an_axis(self):
        """mtr :9724 (3): a decided term (a law) that has a region on an axis is a dot of it; the form check does not refuse an act that names it."""
        rows = sc.scratch_rows() + [{"actor": sc.CREATOR, "action": loop.DECIDE, "object": "handbook", "target": "handbook"}]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        self.assertIn("handbook", rec.life)
        self.assertIn("handbook", rec.things("object"))
        self.assertIsNone(loop.read_form({"actor": "ann", "operation": "read", "object": "handbook", "target": "handbook"}, rec, rec.next_position()))
        with tempfile.TemporaryDirectory() as d:
            write_candidate(d, rows)
            c = sc.Copy(d)
            self.assertIn("handbook", c.base.things("object"))
            v = loop.decide({"actor": "ann", "operation": "read", "object": "handbook", "target": "handbook"}, c.base)
            self.assertEqual(v["by"], "membership")

    def test_the_side_files_undecided_rules_are_drafts_and_none_is_asserted(self):
        c1 = sc.c1_for_tests()
        rec = sc.build_record(c1, c1.parse_side(read(sc.SIDE)))
        self.assertEqual(rec.asserted, {})
        undecided = [r for r in rec.scope if r not in rec.life]
        self.assertTrue(undecided and all(r.startswith("DRAFT/") for r in undecided), undecided[:5])
        self.assertEqual(sorted(rec.unplaced), sorted(undecided))

    def test_plant_5_the_asserted_reading_dropped_the_asserted_rules_act_turns_refuse(self):
        rows = [r for r in with_outcome(sc.scratch_rows(), "R2") if not (r["action"] == loop.DECIDE and r["object"] == "R2")]
        table, lines = sc.rs.encode(rows)
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("            if r not in decided and r in outcomes and first is not None:          # a draft never reads in force (region_query.in_force): first is None for it", "            if False:", w)
            self.assertEqual(mod.decide(self.EDIT, mod.Record(lines, table))["verdict"], "REFUSE")
        self.assertEqual(loop.decide(self.EDIT, loop.Record(lines, table))["cite"], "R2")

    def test_plant_6_the_draft_mark_ignored_the_drafts_act_turns_allow(self):
        rows = [r for r in with_outcome(sc.scratch_rows(), "R2") if not (r["action"] == loop.DECIDE and r["object"] == "R2")]
        first = next(k for k, r in enumerate(rows) if isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == loop.SCOPE and r["object"] == "R2")
        rows.insert(first, {"actor": sc.CREATOR, "action": loop.DRAFT, "object": "R2"})
        rows.insert(len(sc.rs.vw.SEEDS) + len(sc.rs.ACTS) + 3, {"actor": sc.CREATOR, "action": sc.CREATE, "object": loop.DRAFT})
        table, lines = sc.rs.encode(rows)
        self.assertEqual(loop.decide(self.EDIT, loop.Record(lines, table))["verdict"], "REFUSE")
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("                self.rows.setdefault(row[\"object\"], []).append((pos, rq.IF_DRAFT))          # PLANT-6-SITE", "                pass", w)          # NOTE[RT1-S3] the draft row is not handed to the one reading
            self.assertEqual(mod.decide(self.EDIT, mod.Record(lines, table))["verdict"], "ALLOW")

    def test_plant_7_a_decided_term_left_out_of_the_dots_the_law_act_turns_refuse_by_form(self):
        rows = sc.scratch_rows() + [{"actor": sc.CREATOR, "action": loop.DECIDE, "object": "handbook", "target": "handbook"}]
        table, lines = sc.rs.encode(rows)
        act = {"actor": "ann", "operation": "read", "object": "handbook", "target": "handbook"}
        self.assertEqual(loop.decide(act, loop.Record(lines, table))["by"], "membership")
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop('if self.axis_name(rec["axis"]) == axis)', 'if self.axis_name(rec["axis"]) == axis and rec["term"] not in self.life)', w)
            self.assertEqual(mod.decide(act, mod.Record(lines, table))["by"], "form")

    def test_a_box_of_a_view_has_scope_rows_and_no_outcome_row_so_it_is_no_rule_the_cc8_regression(self):
        """NOTE[RT1-S2] 8 Nov: the stamper's scratch world has boxes B1 to B7 (the reader's scope rows: object a box, target a class). A scope row alone made each an ASSERTED rule: listed in rules, in force, absent from life (KeyError 'B1' in stamp.py plain_steps)."""
        rows = sc.scratch_rows()
        box = {"actor": sc.CREATOR, "action": sc.CREATE, "object": "B1"}
        rows = rows[:len(sc.rs.vw.SEEDS) + len(sc.rs.ACTS) + 3] + [box] + rows[len(sc.rs.vw.SEEDS) + len(sc.rs.ACTS) + 3:]
        rows += [{"actor": sc.CREATOR, "action": sc.line_form.Detailed(loop.SCOPE, "actor"), "object": "B1", "target": "workforce"}]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        self.assertIn("B1", rec.scope)
        self.assertNotIn("B1", rec.rules)
        self.assertEqual(rec.asserted, {})
        self.assertTrue(all(r in rec.life for r in rec.rules))         # every rule the loop lists has life rows: the stamper's reading of rules and life stays consistent
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop(" and r in outcomes and first is not None:", " and first is not None:", w)
            bad = mod.Record(lines, table)
            self.assertIn("B1", bad.rules)                             # the plant: the box listed as a rule with no life, red
            self.assertFalse(all(r in bad.life for r in bad.rules))

    def test_a_scope_row_after_the_rules_only_decision_row_is_not_taken_up_and_is_listed(self):
        rows = sc.scratch_rows()
        moved = [r for r in rows if not (r["action"] == loop.DECIDE and r["object"] == "R2")]
        first_scope = next(i for i, r in enumerate(moved) if isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == loop.SCOPE and r["object"] == "R2")
        moved.insert(first_scope, {"actor": sc.CREATOR, "action": loop.DECIDE, "object": "R2", "target": "R2"})
        with tempfile.TemporaryDirectory() as d:
            write_candidate(d, moved)
            c = sc.Copy(d)
            self.assertEqual(sorted(c.base.unplaced["R2"]), ["actor", "object", "operation", "target"])
            self.assertIn("R2", c.base.life)
            v = loop.decide({"actor": "ann", "operation": "edit", "object": "policy-document", "target": "policy-document"}, c.base)
            self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))

    def test_the_scratch_record_lists_no_unplaced_scope_row(self):
        self.assertEqual(sc.scratch_record().unplaced, {})
        self.assertEqual(self.copy.base.unplaced, {})

    def test_the_scenario_worlds_tuples_are_laid_after_the_copys_last_row_and_an_unborn_word_is_born_by_a_row(self):
        with tempfile.TemporaryDirectory() as d:
            write_candidate(d, sc.scratch_rows(), drop=lambda r: (isinstance(r["object"], sc.line_form.Detailed) and r["object"].value == "R3") or r.get("object") == loop.RETIRE)          # NOTE[RT1-S3] R3's end row and the birth of the existence parameter
            c = sc.Copy(d)
            self.assertNotIn(loop.RETIRE, c.table.births)
            n = len(c.lines)
            rec = c.record([("rule", "RX", "-", "-", "-", 0), ("scope", "RX", "actor", "interns", "-", 0), ("scope", "RX", "operation", "read", "-", 0), ("scope", "RX", "object", "handbook", "-", 0),
                            ("scope", "RX", "target", "handbook", "-", 0), ("outcome", "RX", "-", "allowed", "-", 0), ("cite", "RX", "-", "L4", "-", 0), ("decide", "RX", "-", "-", "-", 0), ("retire", "RX", "-", "-", "-", 0)])
            self.assertEqual(rec.lines[:n], c.lines)                                                        # the copy's rows first, unchanged
            self.assertIn(loop.RETIRE, rec.table.births)                                                    # the word the copy never born is born by a row of the scenario world
            self.assertGreater(rec.table.births[loop.RETIRE], n)
            self.assertEqual(rec.life["RX"][-1][1], loop.RETIRE)
            self.assertFalse(rec.in_force("RX", rec.next_position()))

    def test_the_side_file_is_not_opened_with_a_copy(self):
        old = sc.SIDE
        sc.SIDE = os.path.join(self.dir, "no-side-file-here.tsv")
        try:
            results, apart, rec = sc.run_files(self.dir)
        finally:
            sc.SIDE = old
        self.assertGreater(len(results) + len(apart), 100)
        self.assertEqual(rec.lines[:len(self.copy.lines)], self.copy.lines)

    def test_the_header_names_the_copy_only_when_one_is_given(self):
        self.assertTrue(sc.second_text([], []).startswith("# AWIG-GL1 SECOND RUN"))
        self.assertTrue(sc.second_text([], [], "/x/allA").startswith("# THE REGIONS IN FORCE WERE READ FROM THE ROWS OF THE COPY /x/allA"))
        self.assertIn("--copy DIR", read(SCEN_PATH).split('"""', 2)[1])

    def test_plant_4_the_axis_id_not_named_the_copys_cases_turn_wrong(self):
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("return self.table.names[line_form.parse_id(extra)] if self.axis_ids else extra", "return extra", w)
            lines, names = sc.read_copy(self.dir)
            rec = mod.Record(lines, sc.copy_table(names, lines), axis_ids=True)
            bad = []
            for cid, act, want, want_cite, _ in sc.scratch_cases(self.copy.base):
                v = mod.decide(act, rec)
                if v["verdict"] != want or v["cite"] != want_cite:
                    bad.append(cid)
            self.assertTrue(bad, "the plant must turn a case")           # the unmutated cases are green in the first test of this class

    def test_the_loop_adds_no_local_membership_reading_for_the_copy(self):
        hits = []
        for path in (LOOP_PATH, SCEN_PATH):
            for n, ln in enumerate(read(path).splitlines(), 1):
                if re.match(r"^\s*def _*(is_)?(member|box|dot|inside|holds|contains|within|nested)", ln):
                    hits.append((os.path.basename(path), ln.strip().split("(")[0]))
        self.assertEqual(sorted(hits), [("loop.py", "def member"), ("scenarios.py", "def member_of_mirror")])        # the two that were there; RT1 segment 2 re-ties them


class TestOneDefinitionRT1S2(unittest.TestCase):
    """AWIG-RT1 segment 2 (NOTE[RT1-S2]): the loop and the scenarios read membership through region_query.holds, with no reading of their own; each swap with a plant on a copy."""

    GREP = re.compile(r"(?m)^\s*def _*(?:is_)?(?:member|box|dot|inside|holds|contains|within|nested)\w*")

    def test_neither_file_composes_the_same_or_holds_answer_or_asks_the_word_of_the_query_itself(self):
        for path in (LOOP_PATH, SCEN_PATH):
            src = read(path)
            self.assertNotIn("WORD_ANSWER", src, path)
            self.assertNotIn("rq.SAME", src, path)
            self.assertNotIn(".word(", src, path)
        self.assertIn("rq.holds(", read(LOOP_PATH))
        self.assertIn("rq.holds(", read(SCEN_PATH))

    def test_the_two_hits_of_the_widened_grep_are_argument_mappings_or_not_a_copy(self):
        hits = [m.group(0).strip() for path in (LOOP_PATH, SCEN_PATH) for m in self.GREP.finditer(read(path))]
        self.assertEqual(hits, ["def member", "def member_of_mirror"])

    def test_plant_1_a_local_inside_re_added_is_named_by_the_widened_grep_and_red(self):
        src = read(LOOP_PATH)
        planted = src.replace("    def is_thing(self, axis, value, at=None):", "    def inside(self, a, b):\n        return a <= b\n\n    def is_thing(self, axis, value, at=None):", 1)          # AWIG-MB1 part A: the anchor re-pointed (is_thing takes the line)
        self.assertNotEqual(planted, src)
        self.assertEqual([m.group(0).strip() for m in self.GREP.finditer(planted)], ["def member", "def inside"])      # the grep names the planted line

    def test_plant_2_a_replacing_call_given_a_wrong_argument_moves_an_output_and_is_red(self):
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("return any(rq.holds(listed, frozenset((y,))) for y in self.chain(coord, axis, own, at))", "return any(rq.holds(frozenset((y,)), listed) for y in self.chain(coord, axis, own, at))", w)          # AWIG-MB1 part B: the site re-pointed to the member reading's listing (rule 1), where the one predicate now decides an act
            self.assertTrue(differing(mod))              # the class's set and the one thing swapped: a point a class lists is no longer a member of it
        self.assertEqual(differing(loop), [])
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("return rq.holds(self._thing_sets[key], frozenset((value,)))", "return rq.holds(frozenset((value,)), self._thing_sets[key])", w)          # AWIG-MB1 part A: the site re-pointed (the cache is keyed by the line's things)
            with self.assertRaises(AssertionError):      # the form check reads a real coordinate as no thing of its axis while word 10 admits it: the disagreement stops the loop by name
                differing(mod)

    def test_the_form_check_and_the_maps_integrity_check_ask_the_same_membership_as_word_ten(self):
        table, lines = sc.rs.encode(sc.scratch_rows())
        rec = loop.Record(lines, table)
        seen = set()
        for ax in loop.ACT_AXES:
            dim = rec.dimension(ax)
            for v in list(rec.things(ax)) + ["no-such-thing", "ann ", "A", 5]:
                try:
                    dim["value"](v)
                    word = True
                except ValueError:
                    word = False
                self.assertEqual(rec.is_thing(ax, v), word, (ax, v))
                seen.add(word)
        self.assertEqual(seen, {True, False})            # the check can fail: both answers occur

    def test_class_holds_equals_the_answer_the_query_gave_on_the_scratch_record(self):
        table, lines = sc.rs.encode(sc.scratch_rows())
        rec = loop.Record(lines, table)
        n = true = 0
        for ax, sets in rec.query.sets.items():
            for c in list(sets) + ["no-such-class"]:
                for x in list(sets) + ["no-such-term"]:
                    old = rq_answer(rec, c, x, ax)
                    self.assertEqual(rec.class_holds(c, x, ax), old, (ax, c, x))
                    n += 1
                    true += old
        self.assertGreater(true, 10)
        self.assertGreater(n - true, 10)


def rq_answer(rec, c, x, ax):
    """the reading the loop wrote before RT1 segment 2: the query's word, `same` or `holds`"""
    return loop.rq.WORD_ANSWER[rec.query.word(c, x, ax)] in (loop.rq.SAME, loop.rq.HOLDS)


class TestTheEndAsOneFormRT1S2(unittest.TestCase):
    """AWIG-RT1 segment 2 (archi :9775, mtr's addendum 1 :9779): AN END IS ONE FORM, a decision row with the detail EXISTENCE 0, read by region_query.life_kind; the loop reads its decision rows' kinds through it. E1, E2, E3 on scratch records
    that birth the existence parameter; E4 on a record that births none (the copy: every decision reads as a decision)."""

    ACT = {"actor": "ann", "operation": "read", "object": "policy-document", "target": "policy-document"}

    def record(self, extra, drop=lambda r: False):
        """the scratch set with the existence parameter born; extra = [(rule, '0' | '1' | None)] decision rows laid at the end, in order -> (Record, {index: line position of that row})"""
        rows = [r for r in sc.scratch_rows() if not drop(r)]          # NOTE[RT1-S3] the scratch set births the existence parameter itself now (its place was the retirement word's)
        table, _ = sc.rs.encode(rows)
        ex = sc.line_form.id_text(table.births["existence"])
        pos = {}
        for k, (rule, val) in enumerate(extra):
            obj = rule if val is None else sc.line_form.Detailed(rule, "%s-%s" % (ex, val))
            rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": obj, "target": rule})
            pos[k] = None
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        return rec, [len(lines) - len(extra) + 1 + k for k in range(len(extra))]

    def test_E1_E2_a_rule_ended_by_an_existence_0_decision_is_in_force_before_the_end_and_refused_after_it_and_a_later_decision_puts_it_back(self):
        rec, p = self.record([("R1", "0"), ("R1", None)])
        end, back = p
        self.assertEqual(rec.life["R1"][-2:], [(end, loop.RETIRE), (back, loop.DECIDE)])
        self.assertEqual(loop.decide(dict(self.ACT, at=end - 1), rec)["cite"], "R1")           # in force before the end row
        self.assertEqual(loop.decide(dict(self.ACT, at=end), rec)["cite"], "R1")               # the end row itself closes the segment
        v = loop.decide(dict(self.ACT, at=end + 1), rec)
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))                         # after it the act finds no rule: refused by L4 (E2)
        self.assertEqual(loop.decide(dict(self.ACT, at=back + 1), rec)["cite"], "R1")          # a later decision row, no detail, puts it back: the LATEST row reads
        rec2, p2 = self.record([("R1", "0"), ("R1", "1")])
        self.assertEqual(loop.decide(dict(self.ACT, at=p2[1] + 1), rec2)["cite"], "R1")       # existence 1 puts it back too

    def test_E3_an_end_over_a_draft_never_decided_is_recorded_and_nothing_in_force_moves(self):
        rows_drop = lambda r: r["action"] == loop.DECIDE and r["object"] == "R2"
        rec, p = self.record([("R2", "0")], drop=rows_drop)
        self.assertEqual(rec.life["R2"], [(p[0], loop.RETIRE)])                                # recorded
        edit = {"actor": "ann", "operation": "edit", "object": "policy-document", "target": "policy-document"}
        self.assertEqual(loop.decide(edit, rec)["verdict"], "REFUSE")                         # R2 was never decided: nothing is in force
        self.assertEqual(loop.decide(self.ACT, rec)["cite"], "R1")                            # and R1's allowance did not move

    def test_E4_a_record_that_births_no_existence_parameter_reads_every_decision_as_a_decision(self):
        rows = [r for r in sc.scratch_rows(retire=False) if r.get("object") != loop.EXISTENCE]          # no end row, and the parameter is never born
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        self.assertIsNone(rec.existence)
        kinds = [k for rows_ in rec.life.values() for _, k in rows_]
        self.assertEqual(kinds.count(loop.RETIRE), 0)
        self.assertEqual(kinds.count(loop.DECIDE), 3)
        with tempfile.TemporaryDirectory() as d:
            write_candidate(d, rows)
            self.assertIsNone(sc.Copy(d).base.existence)
        table2, lines2 = sc.rs.encode(sc.scratch_rows())
        self.assertEqual([k for rows_ in loop.Record(lines2, table2).life.values() for _, k in rows_].count(loop.RETIRE), 1)          # the scratch set itself: R3's end is ONE decision row with the detail existence 0 (NOTE[RT1-S3])

    def test_plant_the_detail_ignored_an_existence_0_row_reads_as_a_decision_and_the_rule_stays_in_force_red(self):
        rec, p = self.record([("R1", "0")])
        self.assertEqual(loop.decide(dict(self.ACT, at=p[0] + 1), rec)["verdict"], "REFUSE")
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("kind = DECIDE if kind == rq.IF_DECIDE else (RETIRE if kind == rq.IF_RETIRE else act)", "kind = DECIDE", w)
            rows = sc.scratch_rows()
            table, _ = sc.rs.encode(rows)
            ex = sc.line_form.id_text(table.births["existence"])
            rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": sc.line_form.Detailed("R1", ex + "-0"), "target": "R1"})
            table, lines = sc.rs.encode(rows)
            bad = mod.Record(lines, table)
            self.assertEqual(mod.decide(dict(self.ACT, at=len(lines) + 1), bad)["cite"], "R1")      # the planted loop keeps the ended rule in force


class TestTheRulingsOfSegment3(unittest.TestCase):
    """AWIG-RT1 segment 3 (mtr's rulings :9790, pre-flight part B; NOTE[RT1-S3]): the cases A1, A2, C1, C2, F1, F2, T2 and L2 read through the loop, each with a plant. The cases on the in-force function itself (A2, B1, B2, C1, C2, F1, F2) are in
    test_awigos_foundation_region_query.py; L1 is in the stamper's module. T1 (lifecycle 12 step 5 cites BODY-DUTY/RECORD-LEVEL-FLOOR) is the 192-of-192 compare over the copy, in the segment's evidence folder (COPY-VS-SIDEFILE-final.tsv), not a test."""

    EDIT = {"actor": "ann", "operation": "edit", "object": "policy-document", "target": "policy-document"}

    def rows_asserted(self):
        """the scratch set with R2 asserted (an outcome row, no decision row): -> rows, and the cite word born"""
        rows = [r for r in with_outcome(sc.scratch_rows(), "R2") if not (r["action"] == loop.DECIDE and r["object"] == "R2")]
        birth = len(sc.rs.vw.SEEDS) + len(sc.rs.ACTS) + 3
        return rows[:birth] + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": "cite"}] + rows[birth:]

    def test_A1_a_decision_row_with_no_region_row_puts_the_rule_in_force_at_no_line_and_its_act_is_refused_by_L4(self):
        rows = [r for r in sc.scratch_rows() if not (isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == loop.SCOPE and r["object"] == "R2")]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        self.assertIn("R2", rec.life)
        self.assertFalse(any(rec.in_force("R2", at) for at in range(0, len(lines) + 3)))
        v = loop.decide(self.EDIT, rec)
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))
        self.assertNotIn("R2", [r for r, _ in v["read"]])                                              # it was read with an empty scope before ruling 1
        self.assertIn("R2", v["detail"])                                                               # and is listed among the rules not in force
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("            self._ifr[key] = rq.in_force(self.rows.get(rule, ()), at, self.cut)  # PLANT-3-SITE",
                               "            self._ifr[key] = rq.in_force(self.rows.get(rule, ()), at, self.cut) or (max(p for p, _ in self.rows[rule]) if rule in self.life else None)", w)          # PLANT: a decided rule with no region row read in force
            bad = mod.Record(lines, table)
            self.assertIn("R2", [r for r, _ in mod.decide(self.EDIT, bad)["read"]])

    def test_A2_a_rule_with_region_rows_decided_at_a_line_is_in_force_from_the_next_line(self):
        table, lines = sc.rs.encode(sc.scratch_rows())
        rec = loop.Record(lines, table)
        d = rec.life["R2"][0][0]
        self.assertEqual(loop.decide(dict(self.EDIT, at=d), rec)["verdict"], "REFUSE")
        self.assertEqual(loop.decide(dict(self.EDIT, at=d + 1), rec)["cite"], "R2")

    def test_C1_C2_an_asserted_rule_is_in_force_from_its_last_region_row_before_the_cut_and_a_cite_or_scope_row_after_the_cut_moves_nothing(self):
        rows = self.rows_asserted()
        last = max(k for k, r in enumerate(rows) if r.get("action") == "outcome" and r["object"] == "R2")
        rows = rows[:last + 1] + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": "recording-office"}] + rows[last + 1:]          # the cut is the birth row of the recording office, laid straight after the outcome row
        rows += [{"actor": sc.CREATOR, "action": "cite", "object": "R2", "target": "R2"},
                 {"actor": sc.CREATOR, "action": sc.line_form.Detailed(loop.SCOPE, "actor"), "object": "R2", "target": "interns"}]          # a cite row and a scope row AFTER the cut
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        cut = table.births["recording-office"]
        self.assertEqual(rec.cut, cut)
        self.assertEqual(rec.asserted["R2"], cut - 1)                                                  # C1: the outcome row before the cut, not the cite row after it
        self.assertEqual(loop.decide(dict(self.EDIT, at=cut - 1), rec)["cite"], "R2")
        self.assertEqual(loop.decide(dict(self.EDIT, at=cut - 2), rec)["verdict"], "REFUSE")
        self.assertEqual(loop.decide(self.EDIT, rec)["cite"], "R2")                                    # C2: the scope row after the cut did not narrow it (ann is an executive, not an intern)
        self.assertEqual(rec.scope_at("R2", rec.next_position())["actor"], "executives")
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("                if pos <= row:", "                if True:", w)          # PLANT: the scope read at the end of the record, not at the in-force row
            bad = mod.Record(lines, table)
            self.assertEqual(mod.decide(self.EDIT, bad)["verdict"], "REFUSE")

    def test_F1_F2_an_asserted_rule_is_in_force_to_its_end_row_end_included_and_with_no_end_row_a_ray(self):
        rows = self.rows_asserted()
        ray_table, ray_lines = sc.rs.encode(rows)
        ray = loop.Record(ray_lines, ray_table)
        start = ray.asserted["R2"]
        self.assertEqual(loop.decide(dict(self.EDIT, at=start + 400), ray)["cite"], "R2")             # F2: a ray
        rows = rows + [{"actor": sc.CREATOR, "action": loop.DECIDE, "object": sc.line_form.Detailed("R2", loop.end_detail(rows)), "target": "R2"}]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        end = len(lines)
        self.assertEqual(rec.asserted["R2"], start)                                                    # F1: still asserted, with an end row
        self.assertEqual(loop.decide(dict(self.EDIT, at=start - 1), rec)["verdict"], "REFUSE")
        self.assertEqual(loop.decide(dict(self.EDIT, at=start), rec)["cite"], "R2")
        self.assertEqual(loop.decide(dict(self.EDIT, at=end), rec)["cite"], "R2")                     # the end row included
        self.assertEqual(loop.decide(dict(self.EDIT, at=end + 1), rec)["verdict"], "REFUSE")
        self.assertEqual(rec.spans("R2")[0][0]["start"], start)
        self.assertEqual(rec.spans("R2")[0][0]["stop"], end)

    def test_T2_two_rules_in_force_from_different_rows_that_both_allow_an_act_the_one_in_force_first_is_cited(self):
        rows = self.rows_asserted()
        scopes = [r for r in rows if isinstance(r["action"], sc.line_form.Detailed) and r["action"].value == loop.SCOPE and r["object"] == "R2"]
        born = next(k for k, r in enumerate(rows) if r.get("action") == sc.CREATE and r["object"] == "R2")
        rows = rows[:born + 1] + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": "RX"}] + rows[born + 1:]
        rows += [dict(r, object="RX") for r in scopes] + [{"actor": sc.CREATOR, "action": loop.DECIDE, "object": "RX", "target": "RX"}]          # RX: the same region as R2, decided at the end
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        v = loop.decide(self.EDIT, rec)
        self.assertEqual(v["cite"], "R2")                                                              # R2 is in force from its outcome row, RX from the line after its decision row
        self.assertEqual(rec.rules.index("R2") < rec.rules.index("RX"), True)
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("self.rules = sorted(base, key=lambda r: (firsts[r] is None, firsts[r] or 0))", "self.rules = base", w)          # PLANT: the order of the first decision rows, as before ruling 4
            self.assertEqual(mod.decide(self.EDIT, mod.Record(lines, table))["cite"], "RX")

    def test_L2_the_retirement_word_is_written_in_no_edited_tool(self):
        word = "retire" + "-rule"
        for rel in ("tools/constitution/loop.py", "tools/constitution/scenarios.py", "tools/constitution/row_check.py", "tools/constitution/region_query.py", "tools/constitution/stamp.py"):
            self.assertNotIn(word, read(os.path.join(REPO, rel)), rel)
        self.assertNotIn("LEGACY_RETIRE_NAMES", read(os.path.join(REPO, "tools", "constitution", "row_check.py")).replace("LEGACY_RETIRE_NAMES is gone", ""))


class TestAC1TheActsForTheOldOperations(unittest.TestCase):
    """AWIG-AC1 (board :9773, :9775, :9780): the loop reads the lifecycle file v0.4 and an eighth map (in AC1's evidence folder, read last); every new act of v0.4 has a map row and is decided over the side file;
    each of the 21 old operations no act exercised has an act; the refuse (step 3.9), the three cases of the form, the cases G1 to G3 of map 9 and the plants. The loop's verdict is never the builder's: a verdict that differs from the file's is LISTED
    below, by name and with its reason, and the test holds the list exact (a difference outside it, or one missing from it, is red). NOTE[AC1] the same run over the copy is the builder's RUN.txt and COVERED.tsv, not this module."""

    OPS21 = ("ANSWER-RETURNED", "COMPARE", "CREATE-RELATIONSHIP", "CREATE-SPACE", "CUSTODY-HALT", "DICT-ENTRY", "FILE-CLOSE", "FILE-MKDIR", "FILE-RMDIR", "FILE-SYMLINK", "FILE-TIMES", "FILE-XATTR-LAW",
             "FILE-XATTR-REMOVE", "INSTALL-PRESS", "OPEN-CONTENT", "SOCKET-ACCEPT", "VERIFY-ACCOUNT", "VERIFY-SECRET", "dual-audit-b-record", "dual-audit-record", "op-refused")
    LISTED = rar.law_listed()     # (scenario, step) -> why the loop's verdict differs from the file's. AWIG-SW6E PART LT: the LISTED rows of the law table (planning/method/AWIG-LAW-TABLE-v0.1-2026-11-26.tsv), read, never typed here. Listed for archi and mtr; no verdict, region, scenario or earlier map is changed here. NOTE[AC1] EMPTY since map 9 (mtr, board :9804): the two that stood here (L02 step 11, and its consequence step 2.1) are the cases G1 and G2 below.

    @staticmethod
    def key_of(r):
        return (sc.scenario_of(r), r["step"])

    @staticmethod
    def key_of_result(r):
        return (r["scenario"], r["step"])

    V04 = os.path.join(sc.METHOD, "AWIG-LIFECYCLE-SCENARIOS-v0.4-2026-11-08.tsv")          # SC-7 (named): AC1's claims are about v0.4 and its maps 1 to 11, read by name; the loop reads the standing file v0.7 with twelve maps

    @classmethod
    def setUpClass(cls):
        cls.texts = [read(p) for p in sc.map_paths()[:9]]          # maps 1 to 9; the tenth (AWIG-SV1 PART 2A) is read last and has its own class
        cls.mapping = sc.overlay(*[read(p) for p in sc.map_paths()[:11]])          # SC-7 RE-CUT, named old to new: was sc.map_paths() (all twelve); AC1's world is maps 1 to 11
        cls.earlier = sc.overlay(*cls.texts[:-2])                       # maps 1 to 7
        cls.upto8 = sc.overlay(*cls.texts[:-1])                         # maps 1 to 8
        cls.eighth, cls.ninth = cls.texts[-2], cls.texts[-1]
        old = sc.read_scenario_file(sorted(glob.glob(os.path.join(sc.METHOD, "AWIG-LIFECYCLE-SCENARIOS-v0.3-*.tsv")))[0])
        cls.old_op = dict(((sc.scenario_of(r), r["step"]), r["operation"]) for r in old)
        cls.rows = sc.read_scenario_file(cls.V04)          # SC-7 RE-CUT, named old to new: was sc.read_scenario_file(sc.LIFECYCLE), which is v0.7 now
        cls.new_keys = [cls.key_of(r) for r in cls.rows if cls.key_of(r) not in cls.old_op]
        cls.changed = [cls.key_of(r) for r in cls.rows if cls.key_of(r) in cls.old_op and cls.old_op[cls.key_of(r)] != r["operation"]]
        cls.results, cls.apart, _rec = sc.run_mapped(read(sc.SIDE), cls.mapping, sc.read_acts(paths=(cls.V04, sc.MUST_NOT, sc.MORE))[0], sc.first_declared_operation())          # SC-7 RE-CUT, named old to new: was sc.run_files() (the loop's own reading: v0.7 with twelve maps); the side file, once, over AC1's world (v0.4, maps 1 to 11)
        cls.by_key = dict(((r["scenario"], r["step"]), r) for r in cls.results)

    def one_run(self, mapping, keys):
        """The loop over the acts of the given (scenario, step) keys only, over the side file and the given mapping -> (results, apart)."""
        every, _bad = sc.read_acts(paths=(self.V04, sc.MUST_NOT, sc.MORE))          # SC-7 RE-CUT, named old to new: was sc.read_acts() (v0.7 now); AC1's acts are v0.4's
        acts = [(row, a) for row, a in every if self.key_of(row) in keys]
        results, apart, _r = sc.run_mapped(read(sc.SIDE), mapping, acts, sc.first_declared_operation())
        return results, apart

    def test_the_loop_reads_v07_the_eighth_and_ninth_maps_are_ac1s_and_the_twelfth_map_is_read_last(self):
        self.assertTrue(os.path.basename(sc.LIFECYCLE).startswith("AWIG-LIFECYCLE-SCENARIOS-v0.7"))          # SC-7 RE-CUT, named old to new: was startswith("AWIG-LIFECYCLE-SCENARIOS-v0.4"); the loop reads the standing file
        paths = sc.map_paths()
        self.assertEqual([os.path.basename(p) for p in paths[-4:]], ["CELL-MAPPING-9.tsv", "CELL-MAPPING-10.tsv", "CELL-MAPPING-11.tsv", "CELL-MAPPING-12.tsv"])         # SC-7 RE-CUT, named old to new: was paths[-3:] = [9, 10, 11]; the twelfth (SC-7) is read last
        self.assertTrue(all("AWIG-AC1-" in p for p in paths[-5:-3]))          # SC-7 RE-CUT, named old to new: was paths[-4:-2]; the eighth and the ninth are AC1's, now at -5 and -4
        self.assertIn("AWIG-SV1-PART-2A-", paths[-3])          # SC-7 RE-CUT, named old to new: was paths[-2]; the tenth is SV1's, now at -3
        self.assertIn("AWIG-GL1-", paths[-2])          # SC-7 RE-CUT, named old to new: was paths[-1]; the eleventh is read from the gate loop's own folder, now at -2
        self.assertIn("AWIG-GL1-", paths[-1])          # SC-7: the twelfth is read from the gate loop's own folder too
        self.assertEqual(len(paths), 12)          # SC-7 RE-CUT, named old to new: was 11
        self.assertTrue(all("AWIG-GL1-" in p for p in paths[:-5]))          # SC-7 RE-CUT, named old to new: was paths[:-4]
        self.assertEqual([os.path.basename(p) for p in paths[:-5]], ["CELL-MAPPING.tsv"] + ["CELL-MAPPING-%d.tsv" % n for n in range(2, 8)])      # the seven stay where they are, in their order; SC-7 RE-CUT, named old to new: was paths[:-4]

    def test_map_eight_holds_act_actor_and_thing_rows_only_gives_no_verdict_and_repeats_only_the_changed_steps(self):
        rows = sc.parse_map(self.eighth)
        self.assertTrue(set(r[0] for r in rows) <= {"act", "actor", "thing"})
        self.assertEqual(set(r[4] for r in rows if r[0] == "act"), {"MAPPED"})
        self.assertFalse([r for r in rows if "ALLOW" in r[:6] or "REFUSE" in r[:6]])
        repeated = set((r[0], r[1], r[2]) for r in rows if (r[0], r[1], r[2]) in self.earlier)
        self.assertEqual(repeated, set(("act",) + k for k in self.changed))                           # exactly the five steps whose operation v0.4 changed
        for r in rows:
            if r[0] == "thing" and r[5].startswith("existing thing"):
                self.assertTrue(r[4].startswith(("OBJ.", "TGT.")), r)                                # an existing member of a named class: nothing is born

    def test_every_act_of_v04_has_a_map_row_each_new_act_is_mapped_and_the_21_old_operations_each_have_an_act(self):
        acts, _bad = sc.read_acts(paths=(self.V04, sc.MUST_NOT, sc.MORE))          # SC-7 RE-CUT, named old to new: was sc.read_acts() (v0.7 now)
        for row, _a in acts:
            self.assertIn(("act", sc.scenario_of(row), row["step"]), self.mapping)
        for k in self.new_keys + self.changed:
            self.assertEqual(self.mapping[("act",) + k][4], "MAPPED", k)
        new_ops = set(r["operation"] for r in self.rows if self.key_of(r) in self.new_keys)
        self.assertEqual(set(self.OPS21) - new_ops, set())
        self.assertTrue(all(self.old_op[k] != "DECIDE-DRAFT" for k in self.changed))
        self.assertTrue(all(r["operation"] == "DECIDE-DRAFT" for r in self.rows if self.key_of(r) in self.changed))

    def test_a_changed_step_keeps_the_base_maps_ids_and_moves_only_its_operation(self):
        for k in self.changed:
            now, was = sc.parse_packed(self.upto8[("act",) + k][3])[0], sc.parse_packed(self.earlier[("act",) + k][3])[0]
            self.assertEqual(now["op"], "DECIDE-DRAFT")
            self.assertNotEqual(was["op"], "DECIDE-DRAFT")
            self.assertEqual(dict(now, op=""), dict(was, op=""), k)

    def test_nothing_is_listed_as_not_in_map_and_the_apart_acts_carry_a_named_status(self):
        self.assertEqual([r for r in self.apart if r["status"] == "NOT-IN-MAP"], [])
        waits = [r for r in self.apart if r["reason"].startswith(sc.WAITS_FOR_FORM)]          # BUILD 5C: an act whose map row states a check by coordinate waits for the form's reading
        self.assertTrue(set(r["status"].split("(")[0] for r in self.apart if r not in waits) <= {sc.KEYED, sc.ASSERTED, sc.UNDECLARED, sc.CHECKER})
        self.assertTrue(set(r["status"].split("(")[0] for r in waits) <= {"MAPPED"})
        for k in self.new_keys + self.changed:
            self.assertIn(k, self.by_key, k)                                                         # every new and changed act is DECIDED, none is merely listed apart

    def test_each_new_and_changed_act_is_equal_to_the_files_verdict_or_listed_by_name_and_nothing_else_differs(self):
        differing = set(k for k, r in self.by_key.items() if r["same"] is not True)
        # the table's LISTED rows are read by two worlds (this side file's, and the copy's second scenario run): every act that differs HERE must be listed; a listed row that does not differ here is printed by name (it differs in the copy's world only; mgr's close line checks that world's differing acts equal the table's listed rows: mtr's exception of board :12012)
        self.assertEqual(differing - set(self.LISTED), set())
        for k in sorted(set(self.LISTED) - differing):
            print("gl1: listed row %s:%s differs in the copy's world only" % k)
        for k in self.new_keys + self.changed:
            if k not in self.LISTED:
                self.assertIs(self.by_key[k]["same"], True, k)
        self.assertTrue(all(self.LISTED.values()))

    def test_each_of_the_21_old_operations_has_a_decided_act_that_cites_its_grant(self):
        for op in self.OPS21:
            hits = [r for r in self.results if r["operation"] == op and self.key_of_result(r) in self.new_keys and r["file_verdict"] == "ALLOW"]
            self.assertEqual(len(hits), 1, op)
            self.assertEqual(hits[0]["verdict"], "ALLOW", op)
            self.assertTrue(hits[0]["cite"].startswith("GRANT/%s/" % op), (op, hits[0]["cite"]))

    def test_the_refuse_of_step_3_9_is_by_l4_for_an_actor_in_no_class_and_plant_2_turns_it_allow(self):
        r = self.by_key[("L03", "3.9")]
        self.assertEqual((r["file_verdict"], r["verdict"], r["same"]), ("REFUSE", "REFUSE", True))
        self.assertTrue(r["cite"].startswith("L4"), r["cite"])
        planted = dict(self.mapping)
        row = list(planted[("act", "L03", "3.9")])
        row[3] = row[3].replace("actor=L03.actor-q;", "actor=%s;" % sc.SAMPLE["human"], 1)
        self.assertNotEqual(row[3], planted[("act", "L03", "3.9")][3])
        planted[("act", "L03", "3.9")] = row                                                         # PLANT 2: Q mapped to a member of the human class
        results, _apart = self.one_run(planted, {("L03", "3.9")})
        self.assertEqual([(x["verdict"], x["same"]) for x in results], [("ALLOW", False)])           # it differs from the file: red

    def test_plant_1_one_map_row_of_the_21_removed_that_act_is_not_in_map_and_is_not_decided(self):
        planted = dict(self.mapping)
        del planted[("act", "L03", "3.2")]
        results, apart = self.one_run(planted, {("L03", "3.2")})
        self.assertEqual(results, [])
        self.assertEqual([x["status"] for x in apart], ["NOT-IN-MAP"])
        results, apart = self.one_run(self.mapping, {("L03", "3.2")})                                # the unplanted copy is green: the harness can pass
        self.assertEqual([(x["verdict"], x["same"]) for x in results], [("ALLOW", True)])
        self.assertEqual(apart, [])

    def test_case_1_a_rule_decided_at_an_earlier_line_is_ended_by_an_existence_0_decision_and_case_2_a_draft_never_decided_is_too(self):
        x, d = self.by_key[("L05", "5.1")], self.by_key[("L05", "5.2")]
        for r in (x, d):
            self.assertEqual((r["operation"], r["file_verdict"], r["verdict"], r["same"]), ("DECIDE-DRAFT", "ALLOW", "ALLOW", True))
            self.assertEqual(r["cite"], "RULE-MAKING/DECIDE-DRAFT")
        self.assertEqual(x["act"]["object"], self.by_key[("L05", "2")]["act"]["object"])             # R is the rule the scenario decided at step 2
        self.assertNotEqual(d["act"]["object"], x["act"]["object"])                                  # D is a draft of its own, never decided

    def test_map_nine_replaces_one_act_row_only_and_names_a_rule_thing_of_the_world_as_the_object(self):
        rows = sc.parse_map(self.ninth)
        self.assertTrue(set(r[0] for r in rows) <= {"act", "thing"})
        repeated = set((r[0], r[1], r[2]) for r in rows if (r[0], r[1], r[2]) in self.upto8)
        self.assertEqual(repeated, {("act", "L02", "11")})                                            # one key of the earlier maps, no other
        row = [r for r in rows if r[0] == "act"][0]
        now, was = sc.parse_packed(row[3])[0], sc.parse_packed(self.upto8[("act", "L02", "11")][3])[0]
        self.assertEqual(dict(now, object=""), dict(was, object=""))                                  # actor, operation and target are the base map's
        self.assertNotEqual(now["object"], was["object"])
        self.assertTrue(now["object"].startswith("GRANT/"), now["object"])                            # a grant's rule thing: a decided rule of the world
        self.assertFalse([r for r in rows if "ALLOW" in r[:6] or "REFUSE" in r[:6]])

    def test_G1_step_11_the_decision_that_ends_the_grants_is_allowed_equal_to_the_file(self):
        r = self.by_key[("L02", "11")]
        self.assertEqual((r["operation"], r["file_verdict"], r["verdict"], r["same"]), ("DECIDE-DRAFT", "ALLOW", "ALLOW", True))
        self.assertTrue(r["act"]["object"].startswith("GRANT/"))
        planted = dict(self.mapping)                                                                  # PLANT G1 (re-cut, mtr :13552): the object back to map 11's L02.file-f, a region of itself with no kind and no mirror, held by no class of DRAFTS.decidable (its only classes are the scenario classes L02.files-of-g, which that region does not reach): refused, and differs. WAS L02.the-grants-to-u (map 8, a mirror of grant-a): since part 4 (sitting 2d's mirror hunk) ALLOW and SAME, so the plant could not fail
        row = list(planted[("act", "L02", "11")])
        row[3] = row[3].replace("object=%s;" % r["act"]["object"], "object=L02.file-f;", 1)
        self.assertNotEqual(row[3], planted[("act", "L02", "11")][3])
        planted[("act", "L02", "11")] = row
        results, _apart = self.one_run(planted, {("L02", "11")})
        self.assertEqual([(x["verdict"], x["same"]) for x in results], [("REFUSE", False)])

    def test_G2_step_2_1_a_write_after_the_existence_0_row_is_refused_equal_to_the_file(self):
        r = self.by_key[("L02", "2.1")]
        self.assertEqual((r["file_verdict"], r["verdict"], r["same"]), ("REFUSE", "ALLOW", False))          # SP4 RESTORE (mgr's ruling A): the SP4 draft's ("REFUSE", "REFUSE", True) is withdrawn. The side world roots every thing (build_record -> store_rows(places=True) -> birth_places), so it cannot show the eleventh map's effect; the scenario run over the copy is the measure of the three acts. NOTE[SW6E-B4A2] RE-CUT ON PURPOSE (mtr :13142): was ("REFUSE", "REFUSE", True). The refusal came from the permission value that step 11's revoke wrote (sit.perm-value=lacks-permission), an axis that LEFT the record with part 4a-2; the scenario applier lists that fact apart and never carries it, so the loop ALLOWS the write where the file refuses. The plant below now reads the same as this control: it can no longer separate them
        planted = dict(self.mapping)                                                                  # PLANT G2: step 11 mapped as map 8 had it (refused, so the revoke is never carried out): 2.1 turns ALLOW and differs
        row = list(planted[("act", "L02", "11")])
        row[3] = row[3].replace("object=%s;" % self.by_key[("L02", "11")]["act"]["object"], "object=L02.the-grants-to-u;", 1)
        planted[("act", "L02", "11")] = row
        keys = set(self.key_of(x) for x in self.rows if sc.scenario_of(x) == "L02")
        results, _apart = self.one_run(planted, keys)
        got = dict(((x["scenario"], x["step"]), (x["verdict"], x["same"])) for x in results)
        self.assertEqual(got[("L02", "2.1")], ("ALLOW", False))

    def test_G3_the_grants_rule_thing_not_born_in_a_world_is_a_stop_named_and_the_map_check_lists_it(self):
        found = sorted(glob.glob(os.path.join(REPO, "planning", "evidence", "AWIG-AC1-*", "commands", "map_ac9.py")))
        self.assertEqual(len(found), 1)
        spec = importlib.util.spec_from_file_location("awigos_ac1_map_nine_under_test", found[0])
        m9 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m9)
        c1 = sc.c1_for_tests()
        side_text = read(sc.SIDE)
        overlay8 = sc.overlay(*self.texts[:-1])
        whole = sc.build_record(c1, c1.parse_side(side_text))
        thing, cls, how = m9.find_grant_rule(overlay8, {"side file": whole})                          # the unplanted world: found
        self.assertEqual(thing, self.by_key[("L02", "11")]["act"]["object"])
        self.assertTrue(cls and how)
        kept = "\n".join(ln for ln in side_text.split("\n") if thing not in ln)                      # PLANT G3: the rule thing removed from a scratch copy of the world
        self.assertNotEqual(kept, side_text)
        cut = sc.build_record(c1, c1.parse_side(kept))
        with self.assertRaises(SystemExit) as why:
            m9.find_grant_rule(overlay8, {"scratch copy without the rule": cut})
        self.assertIn("STOP", str(why.exception))
        self.assertIn(thing, str(why.exception))
        self.assertIn("scratch copy without the rule", str(why.exception))
        first_op = sc.first_declared_operation()                                                      # the map check lists the same id as no thing of its axis in that world
        side0 = c1.parse_side(kept)
        rec = sc.build_record(c1, side0 + sc.birth_rows(side0, self.mapping, first_op))
        self.assertIn(("L02", "11", "object", thing), sc.map_integrity(self.mapping, rec))

    def test_the_widened_grep_finds_no_new_membership_reading_in_the_edited_files(self):
        hits = [m.group(0).strip() for path in (LOOP_PATH, SCEN_PATH, os.path.join(HERE, "test_awigos_gl1_gate_loop.py")) for m in TestOneDefinitionRT1S2.GREP.finditer(read(path))]
        self.assertEqual(hits, ["def member", "def member_of_mirror"])                               # the two argument-mapping hits that stood before AC1; the test file adds none


BLOCK1_COPY = os.environ.get("AWIGOS_BLOCK1_COPY")          # the OR1 copy (candidate-founding.lines, candidate-names.tsv): named by the environment, never by a path typed here


class TestTheOneDeciderBlock1(unittest.TestCase):
    """AWIG-BLOCK1 part 1 (segment 3B, mtr :9810, :9818): the loop's decide is THE decider; it reads NS and EM links (and their converses NSi, EMi) as nesting, word 9, and takes an act's own write rows (the birth row, the placement, the kind link) as a new
    argument, added for that act only. N1 to N5 the nesting reading; B1 to B8 the own rows (a blob read with them, the same blob without them refused as today); M1 the bucketed memo against region_query.in_force; C1 and C2 on the copy (environment AWIGOS_BLOCK1_COPY);
    five plants, each red on a copy of the loop with the control green."""

    NAMES = ("CREATE-RELATIONSHIP", "CREATE-INFO", "EM", "NS", "AD", "NSi", "EMi", "W01", "foundation-world", "X", "Y", "space:root", "kind-record")
    ACT = {"actor": "ann", "operation": "read", "object": "blob-1", "target": "blob-1"}

    def world(self, links=(), born=()):
        """the scratch set, the names above born, then one relationship row per link (child, word, parent) -> Record. `born` = further names born in the record."""
        rows = sc.scratch_rows() + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in self.NAMES + tuple(born)]
        rows += [{"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": c, "target": sc.line_form.Detailed(parent, word)} for c, word, parent in links]
        table, lines = sc.rs.encode(rows)
        return loop.Record(lines, table)

    def own(self, place="policy-document", word="EM", kind="kind-record", blob="blob-1", D=None):
        D = D or sc.line_form.Detailed          # a copy of the loop loads the form module again: its rows are written with its own Detailed class
        return [{"action": "CREATE-INFO", "object": blob}, {"action": "CREATE-RELATIONSHIP", "object": blob, "target": D(place, word)}, {"action": "CREATE-RELATIONSHIP", "object": blob, "target": D(kind, "EM")}]

    # ---- the nesting reading
    def test_N1_a_thing_nested_in_the_core_lies_inside_its_world(self):
        rec = self.world([("W01", "EM", "foundation-world")])
        self.assertEqual(rec.placed_in("W01"), frozenset(["foundation-world"]))
        self.assertEqual(rec.placed_in("foundation-world"), frozenset())              # inside, never the converse

    def test_N2_a_thing_nested_at_the_edge_lies_inside(self):
        self.assertEqual(self.world([("X", "NS", "space:root")]).placed_in("X"), frozenset(["space:root"]))

    def test_N3_a_thing_beside_another_is_not_inside_it(self):
        rec = self.world([("X", "AD", "Y")])
        self.assertEqual(rec.placed_in("X"), frozenset())
        self.assertEqual(rec.placed_in("Y"), frozenset())
        self.assertEqual(rec.edges, [])

    def test_N4_the_converses_read_the_other_way(self):
        rec = self.world([("foundation-world", "EMi", "W01"), ("space:root", "NSi", "foundation-world")])
        self.assertEqual(rec.placed_in("W01"), frozenset(["foundation-world", "space:root"]))          # A EMi B: A contains B; and nesting is transitive

    def test_N5_nesting_is_transitive_and_a_cycle_does_not_loop(self):
        rec = self.world([("W01", "EM", "foundation-world"), ("foundation-world", "NS", "space:root"), ("space:root", "NS", "W01")])
        self.assertEqual(rec.placed_in("W01"), frozenset(["foundation-world", "space:root"]))          # the value itself is left out

    def test_N6_a_relationship_row_that_is_no_nesting_word_is_no_link(self):
        rec = self.world([("W01", "EM", "foundation-world"), ("X", "field-kind", "Y")])
        self.assertEqual(rec.edges, [("W01", "foundation-world")])

    # ---- the act's own write rows
    def test_B1_a_blob_is_read_with_its_own_write_rows_and_refused_as_before_without_them(self):
        rec = self.world()
        v = loop.decide(dict(self.ACT), rec, rows=self.own())
        self.assertEqual((v["verdict"], v["cite"], v["by"]), ("ALLOW", "R1", "membership"))
        w = loop.decide(dict(self.ACT), rec)
        self.assertEqual((w["verdict"], w["cite"], w["by"]), ("REFUSE", "form:not-a-thing-of-the-axis", "form"))
        self.assertEqual(w["axes"], ["object"])

    def test_B2_the_own_rows_are_added_for_that_act_only_and_the_record_is_not_copied(self):
        rec = self.world()
        lines, edges = list(rec.lines), list(rec.edges)
        loop.decide(dict(self.ACT), rec, rows=self.own())
        self.assertEqual((rec.lines, rec.edges), (lines, edges))
        self.assertEqual(loop.decide(dict(self.ACT), rec)["cite"], "form:not-a-thing-of-the-axis")          # the next act without rows sees nothing of them

    def test_B3_a_placement_in_another_thing_is_read_and_the_rule_that_holds_the_other_thing_does_not_allow_it(self):
        v = loop.decide(dict(self.ACT), self.world(), rows=self.own(place="handbook"))
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))                     # a thing of the axis now, inside handbook; R1 names policy-document: refused by membership, not by form
        self.assertEqual(v["by"], "membership")

    def test_B4_a_placement_by_the_converse_word_reads_the_same(self):
        v = loop.decide(dict(self.ACT), self.world(), rows=[{"action": "CREATE-INFO", "object": "blob-1"}, {"action": "CREATE-RELATIONSHIP", "object": "policy-document", "target": sc.line_form.Detailed("blob-1", "EMi")}])
        self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", "R1"))

    def test_B5_a_chain_through_the_record_and_the_own_rows_is_read(self):
        rec = self.world([("W01", "EM", "policy-document")], born=())
        rows = [{"action": "CREATE-INFO", "object": "blob-1"}, {"action": "CREATE-RELATIONSHIP", "object": "blob-1", "target": sc.line_form.Detailed("W01", "NS")}]
        self.assertEqual(loop.decide(dict(self.ACT), rec, rows=rows)["cite"], "R1")          # blob-1 inside W01 (own row), W01 inside policy-document (the record)

    def test_B6_a_record_that_holds_the_placement_itself_reads_it_without_own_rows(self):
        rec = self.world([("blob-1", "EM", "policy-document")], born=("blob-1",))
        self.assertEqual(loop.decide(dict(self.ACT), rec)["cite"], "R1")

    def test_B7_a_thing_with_a_region_of_its_own_is_also_read_by_its_links_the_branch_read_by_that_region_alone_ends(self):
        """AWIG-MB1 part B flips this case BY DESIGN (the architect's ruling of 14 Nov, part 4: the sentence 'a value that has a region is read by that region alone' ends; what a thing holds says nothing about what holds it). Before: REFUSE L4."""
        rec = self.world([("handbook", "EM", "policy-document")])
        v = loop.decide(dict(self.ACT, object="handbook", target="handbook"), rec)
        self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", "R1"))          # handbook lies in policy-document by a link (a nesting step) and R1 lists policy-document on the object and the target axes (rule 3)

    def test_B8_an_own_row_the_decider_does_not_read_is_refused_by_name(self):
        rec = self.world()
        with self.assertRaises(ValueError) as e:
            loop.decide(dict(self.ACT), rec, rows=[{"action": "CREATE-INFO", "object": "blob-1"}, {"action": "CREATE-RELATIONSHIP", "object": "blob-1", "target": sc.line_form.Detailed("policy-document", "AD")}])
        self.assertIn("does not read", str(e.exception))
        with self.assertRaises(ValueError) as e:
            loop.decide(dict(self.ACT), rec, rows=[{"action": "CREATE-RELATIONSHIP", "object": "blob-1", "target": sc.line_form.Detailed("policy-document", "EM")}])          # a placement of a thing nobody births
        self.assertIn("neither the write's birth rows nor the record", str(e.exception))
        with self.assertRaises(ValueError):
            loop.decide(dict(self.ACT), rec, rows=[{"action": "approve-rule", "object": "R1"}])

    # ---- the memo
    def test_M1_the_bucketed_memo_equals_region_query_in_force_at_every_position(self):
        rec = sc.scratch_record()
        for rule, rows in rec.rows.items():
            for at in range(1, len(rec.lines) + 4):
                self.assertEqual(rec.in_force_row(rule, at), loop.rq.in_force(rows, at, rec.cut), (rule, at))

    # ---- the copy
    @unittest.skipUnless(BLOCK1_COPY and os.path.isdir(BLOCK1_COPY), "the OR1 copy is named by AWIGOS_BLOCK1_COPY")
    def test_C1_the_copy_nesting_rows_in_the_master_form_are_read(self):
        rec = sc.Copy(BLOCK1_COPY).base
        self.assertGreater(len(rec.edges), 3000)
        self.assertTrue(set(["foundation-world", "space:root"]) <= rec.placed_in("W01"))          # copy line 1009: W01 EM foundation-world (the detail is an id there)
        self.assertEqual(rec.detail_word("zz-not-an-id"), "zz-not-an-id")

    @unittest.skipUnless(BLOCK1_COPY and os.path.isdir(BLOCK1_COPY), "the OR1 copy is named by AWIGOS_BLOCK1_COPY")
    def test_C2_the_loop_decides_217_acts_over_the_copy_and_all_217_are_equal(self):
        results, apart, _record = sc.run_files(BLOCK1_COPY)
        self.assertEqual(sc.stop_d(results), (217, 0, False))

    @unittest.skipUnless(BLOCK1_COPY and os.path.isdir(BLOCK1_COPY), "the OR1 copy is named by AWIGOS_BLOCK1_COPY")
    def test_C3_the_last_blob_born_before_the_cut_found_by_search_is_refused_by_form_and_read_by_membership_with_its_own_write_rows(self):
        """AWIG-MB1 part B (mtr :10056 (b)): C3 typed the line 10405 of the OR1 copy of its time, which today's copy no longer holds; it finds its row by search, as C4 does: the LAST CREATE-INFO row before the cut whose object is a blob
        (C4 reads the first after the cut), and its place is a thing of both axes AT that line."""
        rec = sc.Copy(BLOCK1_COPY).base
        found = None
        for n, ln in enumerate(rec.lines, 1):
            got = sc.line_form.decode_line(ln, rec.table)[0]
            if n < rec.cut and got["action"] == "CREATE-INFO" and isinstance(got["object"], sc.line_form.Detailed) and str(got["object"].value).startswith("blob:"):
                found = (n, got)          # CREATE-INFO by the owner, its object a blob the row itself births (blob:<12 hex>, detail the hash)
        n, row = found
        blob = row["object"].value
        self.assertTrue(blob.startswith("blob:"))
        self.assertEqual(row["action"], "CREATE-INFO")
        act = {"actor": row["actor"], "operation": "CREATE-INFO", "object": blob, "target": blob, "at": n}
        act.update(sc.situation_axes(rec, "CREATE-INFO", n))
        v = loop.decide(dict(act), rec)
        self.assertEqual((v["verdict"], v["cite"], v["by"], v["axes"]), ("REFUSE", "form:not-a-thing-of-the-axis", "form", ["object"]))          # as today: the blob is a thing of no axis
        place = sorted(set(rec.things("object", n)) & set(rec.things("target", n)))[0]          # a thing of both axes AT the blob's line (the mechanism, not a ruling on where a blob belongs)
        D = sc.line_form.Detailed
        rows = [{"action": "CREATE-INFO", "object": blob}, {"action": "CREATE-RELATIONSHIP", "object": blob, "target": D(place, "EM")}, {"action": "CREATE-RELATIONSHIP", "object": blob, "target": D("OBJ.record", "EM")}]
        w = loop.decide(dict(act), rec, rows=rows)
        self.assertEqual(w["by"], "membership")          # its point is read with the rows: no form refusal, a rule's region answers
        self.assertEqual(w["axes"], ["actor", "operation", "object", "target"] + [a for a in act if a.startswith(loop.SITUATION)])
        self.assertEqual(loop.decide(dict(act), rec)["by"], "form")          # and the rows were for that act only

    # ---- the plants
    def test_plants_each_red_on_a_copy_of_the_loop_and_the_control_green(self):
        def probe(mod):
            """-> (EM read, converse read, AD not read, own rows read, a region-holding thing read by its links too: AWIG-MB1 part B, the branch 'read by that region alone' ends)"""
            D = sc.line_form.Detailed
            def world(links, born=()):
                rows = sc.scratch_rows() + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in self.NAMES + tuple(born)]
                rows += [{"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": c, "target": D(parent, word)} for c, word, parent in links]
                table, lines = sc.rs.encode(rows)
                return mod.Record(lines, table)
            em = world([("W01", "EM", "foundation-world")]).placed_in("W01") == frozenset(["foundation-world"])
            conv = world([("foundation-world", "EMi", "W01")]).placed_in("W01") == frozenset(["foundation-world"])
            ad = world([("X", "AD", "Y")]).placed_in("X") == frozenset()
            try:
                own = mod.decide(dict(self.ACT), world([]), rows=self.own(D=mod.line_form.Detailed))["verdict"] == "ALLOW"
            except ValueError:          # a loop that does not read EM refuses the own rows' placement by name
                own = False
            widened = mod.decide(dict(self.ACT, object="handbook", target="handbook"), world([("handbook", "EM", "policy-document")]))["verdict"] == "ALLOW"
            return em, conv, ad, own, widened
        with tempfile.TemporaryDirectory() as w:
            self.assertEqual(probe(loop), (True, True, True, True, True))                                   # the control
            plants = (("NEST_IN, NEST_OUT = (\"NS\", \"EM\"), (\"NSi\", \"EMi\")", "NEST_IN, NEST_OUT = (\"NS\",), (\"NSi\", \"EMi\")", 0),                     # EM not read as nesting
                      ("NEST_IN, NEST_OUT = (\"NS\", \"EM\"), (\"NSi\", \"EMi\")", "NEST_IN, NEST_OUT = (\"NS\", \"EM\"), ()", 1),                         # the converses not read
                      ("NEST_IN, NEST_OUT = (\"NS\", \"EM\"), (\"NSi\", \"EMi\")", "NEST_IN, NEST_OUT = (\"NS\", \"EM\", \"AD\"), (\"NSi\", \"EMi\")", 2),     # AD read as nesting
                      ("        record = Placed(record, record.own_links(rows, at), record.own_founded(rows), (), whole.own_birth_lines(rows, at))  # PLANT-OWN-SITE", "        pass  # planted", 3),                                                           # the own rows dropped (AWIG-MB1 part A: the site re-pointed, own_links takes the line)
                      ("        return any(rq.holds(listed, frozenset((y,))) for y in self.chain(coord, axis, own, at))",
                       "        return any(rq.holds(listed, frozenset((y,))) for y in (self.chain(coord, axis, own, at) if self.term_set(axis, coord, at) is None else (coord,)))", 4))          # the branch 'read by that region alone' put back (AWIG-MB1 part B: the site re-pointed to the member reading's line; the branch is gone from the loop)
            for old, new, which in plants:
                got = probe(mutated_loop(old, new, w))
                self.assertFalse(got[which], "plant %d did not red: %r" % (which, got))
                self.assertEqual(got.count(False), 3 if which == 0 else 1, (which, got))                          # and nothing else moved (an EM that is not read also leaves the own rows' EM placement unread, and since AWIG-MB1 part B the EM link of the widened thing)


class TestSA1TheTwoAxesOnTheOneDecider(unittest.TestCase):
    """AWIG-SA1 version 2, RE-CUT BY BUILD 5C (class D, archi ADDENDUM 36 (2) (b)): the four rules GRANT/ANSWER-RETURNED/<class> read the judged world and the judged path in place of the one axis of the check fingerprint; the strike took both axes, their values and the class of the judged path out of the rules and the side file
    (the check is the operation's own, read at the decider's form). Each case below is decided by loop.decide over a Record built from the committed side file; the reading holds the four act axes and no other."""
    WORLD, PATH = "sit.judged-world", "sit.judged-path"
    RULES = tuple("GRANT/ANSWER-RETURNED/%s" % c for c in ("human", "ai", "program", "system"))
    ACT_AXES = {"actor", "operation", "object", "target"}

    @classmethod
    def setUpClass(cls):
        cls.c1 = sc.load_c1()
        cls.side_text = read(cls.c1.SIDE_PATH)
        cls.rec = sc.build_record(cls.c1, cls.c1.parse_side(cls.side_text))

    @staticmethod
    def act(**kw):
        a = {"actor": "alice", "operation": "ANSWER-RETURNED", "object": "crossing-a", "target": "crossing-a"}
        a.update(kw)
        return dict((k, v) for k, v in a.items() if v is not None)

    def reading(self, v, rule="GRANT/ANSWER-RETURNED/human"):
        return dict(v["read"])[rule]

    def test_case_1_the_act_with_no_judged_coordinate_is_allowed_by_the_grant_and_its_reading_holds_the_four_act_axes_only(self):
        v = loop.decide(self.act(), self.rec)
        self.assertEqual((v["verdict"], v["cite"], v["by"]), ("ALLOW", "GRANT/ANSWER-RETURNED/human", "membership"))
        self.assertTrue(all(self.reading(v).values()), self.reading(v))
        self.assertEqual(set(self.reading(v)), self.ACT_AXES)
        self.assertEqual(v["axes"], ["actor", "operation", "object", "target"])

    def test_case_7_an_actor_of_the_actor_axis_outside_every_class_is_out_and_no_judged_axis_is_read(self):
        v = loop.decide(self.act(actor="xa"), self.rec)
        self.assertEqual((v["verdict"], v["cite"], v["by"]), ("REFUSE", "L4", "membership"))          # a thing of the actor axis: the form check passes
        for rule in self.RULES:
            r = self.reading(v, rule)
            self.assertFalse(r["actor"], rule)
            self.assertEqual(set(r), self.ACT_AXES, rule)

    def test_an_act_that_carries_a_judged_axis_is_refused_by_form_the_axes_are_no_dimension_of_the_record(self):
        for ax in (self.WORLD, self.PATH, "sit.ANSWER-RETURNED.1-fingerprint"):
            v = loop.decide(self.act(**{ax: "same"}), self.rec)
            self.assertEqual((v["verdict"], v["by"]), ("REFUSE", "form"), ax)
            self.assertIn(ax, v["detail"], ax)

    def test_the_class_of_the_two_inside_values_is_gone(self):
        self.assertNotIn("PATH.no-guard+still", self.side_text)
        self.assertNotIn("sit.judged", self.side_text)

    def test_plant_the_operation_scope_of_the_grant_taken_out_turns_the_allowed_case_into_l4(self):
        control = loop.decide(self.act(), self.rec)
        self.assertEqual(control["verdict"], "ALLOW")                                                # the control is green
        lines = self.side_text.split("\n")
        gone = [ln for ln in lines if ln.startswith("scope\tGRANT/ANSWER-RETURNED/human\toperation\t")]
        self.assertEqual(len(gone), 1)
        planted = sc.build_record(self.c1, self.c1.parse_side("\n".join(ln for ln in lines if ln != gone[0])))
        v = loop.decide(self.act(), planted)
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "L4"))
        self.assertFalse(dict(v["read"]).get("GRANT/ANSWER-RETURNED/human", {}).get("operation", False))


class TestMB1MembershipReadAtTheActsLine(unittest.TestCase):
    """AWIG-MB1 part A (the architect's ruling of 13 Nov on membership read at the act's line, M1 to M8; the plan's A2 (i), (iii), (iv) and (v)): the one decider reads a member at the act's line, from the rows BELOW that line and the
    rows of the act's own write, and nothing else. Each case is laid on scratch rows at the line positions the ruling's table names (a birth of a filler name at every other position), decided by loop.decide, and says which thing it means:
    x WITH a region of its own (cases 1, 2), x with NO region of its own (cases 4, 5), x born by the act's own write (case 3), a value born later (case 6), a region with no member yet (case 6b)."""

    D = sc.line_form.Detailed
    NAMES = ("ann", "read", "doc", "C", "x", "y", "K", "w", "RM", "EM", "CREATE-RELATIONSHIP", "CREATE-INFO")

    @classmethod
    def region(cls, ax, t):
        return {"actor": sc.CREATOR, "action": cls.D(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}

    @classmethod
    def holding(cls, ax, m, t):
        return {"actor": sc.CREATOR, "action": cls.D(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}

    @classmethod
    def link(cls, child, parent, word="EM"):
        return {"actor": sc.CREATOR, "action": "CREATE-RELATIONSHIP", "object": child, "target": cls.D(parent, word)}

    @staticmethod
    def birth(n):
        return {"actor": sc.CREATOR, "action": sc.CREATE, "object": n}

    def rows(self, placed, end, pre=(), rn=False):
        """The births; the regions of ann (actor), read (operation), doc (target) and the class C (object; it holds itself); the rule RM (actor ann, operation read, object C, target doc) decided, and with rn the rule RN (object x)
        decided after it; the rows of `pre`; then the rows of `placed` ({line position: row}) at exactly those positions and a filler birth at every other position up to `end`."""
        rows = [self.birth(s) for s in sc.rs.vw.SEEDS] + [self.birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)] + [self.birth(n) for n in self.NAMES + (("RN",) if rn else ())]
        for ax, t in (("actor", "ann"), ("operation", "read"), ("target", "doc"), ("object", "C")):
            rows += [self.region(ax, t), self.holding(ax, t, t)]
        for rule, obj in (("RM", "C"),) + ((("RN", "x"),) if rn else ()):
            rows += [{"actor": sc.CREATOR, "action": self.D(loop.SCOPE, ax), "object": rule, "target": t} for ax, t in (("actor", "ann"), ("operation", "read"), ("object", obj), ("target", "doc"))]
            rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": rule, "target": rule})
        rows += list(pre)
        assert len(rows) < min(placed), (len(rows), min(placed))
        for pos in range(len(rows) + 1, end + 1):
            rows.append(placed.get(pos) or self.birth("pad-%d" % pos))
        return rows

    def record(self, placed, end, pre=(), rn=False, lp=loop):
        table, lines = sc.rs.encode(self.rows(placed, end, pre, rn))
        return lp.Record(lines, table)

    @staticmethod
    def act(obj, at):
        return {"actor": "ann", "operation": "read", "object": obj, "target": "doc", "at": at}

    def answer(self, rec, obj, at, lp=loop, rows=None):
        v = lp.decide(self.act(obj, at), rec, rows=rows)
        return v["verdict"], v["cite"], v["by"]

    def case1(self, lp=loop, rn=False):
        """Case 1: x WITH a region of its own, its region row and its own holds row below line 60; the class C holds x by a holds row at line 90."""
        return self.record({50: self.region("object", "x"), 51: self.holding("object", "x", "x"), 90: self.holding("object", "x", "C")}, 90, rn=rn, lp=lp)

    def test_case_1_a_holds_row_after_the_act_is_not_read_at_its_line(self):
        rec = self.case1()
        self.assertEqual(self.answer(rec, "x", 60), ("REFUSE", "L4", "membership"))
        self.assertEqual(self.answer(rec, "x", 91), ("ALLOW", "RM", "membership"))
        self.assertEqual(self.answer(rec, "x", 60), ("REFUSE", "L4", "membership"))          # read again at its line after a later read: the same value

    def test_case_2_the_same_holds_row_below_the_line_is_read(self):
        rec = self.record({40: self.region("object", "x"), 41: self.holding("object", "x", "x"), 50: self.holding("object", "x", "C")}, 60)
        self.assertEqual(self.answer(rec, "x", 60), ("ALLOW", "RM", "membership"))

    def test_case_3_a_thing_born_by_the_acts_own_write_with_its_link_into_a_thing_the_class_holds_is_read_with_the_write(self):
        """x3 is born at line 60 (the record's row there) with its link into K at line 61; K has a region of its own and C holds it, all below line 60. The creating act at 60 given its write's rows (the birth and the link) is
        ALLOWED; without them the record's link at 61 is not below the line and x3 is no thing of the axis there."""
        pre = [self.region("object", "K"), self.holding("object", "K", "K"), self.holding("object", "K", "C")]
        rec = self.record({60: {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "x3"}, 61: self.link("x3", "K")}, 61, pre=pre)
        write = [{"action": "CREATE-INFO", "object": "x3"}, {"action": "CREATE-RELATIONSHIP", "object": "x3", "target": self.D("K", "EM")}]
        self.assertEqual(self.answer(rec, "x3", 60, rows=write), ("ALLOW", "RM", "membership"))
        self.assertEqual(self.answer(rec, "x3", 60), ("REFUSE", "form:" + loop.NOT_A_THING, "form"))
        self.assertEqual(self.answer(rec, "x3", 62), ("ALLOW", "RM", "membership"))          # after the record's link: read from the record alone

    def test_case_4_x_with_no_region_inside_y_by_a_link_below_the_line_c_holds_y_later(self):
        """Case 4: x has NO region of its own; a link x inside y at line 40, y with a region of its own; C holds y at line 70: out at 60 by L4, in at 80 (M3: the chain counts from its latest step)."""
        rec = self.record({40: self.link("x", "y"), 70: self.holding("object", "y", "C")}, 80, pre=[self.region("object", "y"), self.holding("object", "y", "y")])
        self.assertEqual(self.answer(rec, "x", 60), ("REFUSE", "L4", "membership"))
        self.assertEqual(self.answer(rec, "x", 80), ("ALLOW", "RM", "membership"))

    def test_case_5_x_with_no_region_c_holds_y_early_the_link_comes_later(self):
        """Case 5: the same x; C holds y at line 40; the link x inside y at line 70: at 60 x is no thing of the axis and lies in nothing, refused BY FORM; at 80 ALLOWED."""
        rec = self.record({40: self.holding("object", "y", "C"), 70: self.link("x", "y")}, 80, pre=[self.region("object", "y"), self.holding("object", "y", "y")])
        v = loop.decide(self.act("x", 60), rec)
        self.assertEqual((v["verdict"], v["cite"], v["by"], v["axes"]), ("REFUSE", "form:" + loop.NOT_A_THING, "form", ["object"]))
        self.assertEqual(self.answer(rec, "x", 80), ("ALLOW", "RM", "membership"))

    def case6(self):
        """Case 6: a value v6 born at line 90, its region row at 91 and its own holds row at 92, on the object axis, which has other things below line 60."""
        return self.record({90: self.birth("v6"), 91: self.region("object", "v6"), 92: self.holding("object", "v6", "v6")}, 92)

    def test_case_6_a_value_born_later_is_refused_by_form_at_an_earlier_line(self):
        rec = self.case6()
        self.assertTrue(rec.things("object", 60))                                                   # the axis has things below line 60: not an unattached dimension
        v = loop.decide(self.act("v6", 60), rec)
        self.assertEqual((v["verdict"], v["cite"], v["by"], v["axes"]), ("REFUSE", "form:" + loop.NOT_A_THING, "form", ["object"]))
        self.assertEqual(self.answer(rec, "v6", 93), ("REFUSE", "L4", "membership"))               # a thing of the axis from its region row on; C does not hold it

    def test_case_6b_a_region_with_no_member_below_the_line_is_no_set_and_no_class_holds_it(self):
        """The empty set: w's region row at line 50, its own holds row at 90. At 60 w is a thing of the axis whose region has no member yet: it is read as NO SET, so no class holds it (the query's predicate would read an empty set as
        held by every set with a member: the dry run's trap)."""
        rec = self.record({50: self.region("object", "w"), 90: self.holding("object", "w", "w")}, 90)
        self.assertTrue(rec.is_thing("object", "w", 60))
        self.assertIsNone(rec.term_set("object", "w", 60))
        self.assertTrue(loop.rq.holds(rec.term_set("object", "C", 60), frozenset()))               # what an empty set would read
        self.assertFalse(rec.class_holds("C", "w", "object", 60))
        self.assertEqual(self.answer(rec, "w", 60), ("REFUSE", "L4", "membership"))
        self.assertEqual(rec.term_set("object", "w", 91), frozenset(["w"]))

    def test_a_live_act_reads_as_with_no_line(self):
        """M7: an act with no line is read at the next position, below which stands every row: the same verdict as an explicit line there, and with no line every reading is the whole record's."""
        rec = self.case1()
        v, w = loop.decide({"actor": "ann", "operation": "read", "object": "x", "target": "doc"}, rec), loop.decide(self.act("x", rec.next_position()), rec)
        self.assertEqual(loop.verdict_line(v), loop.verdict_line(w))
        self.assertEqual(rec.term_set("object", "C"), rec.term_set("object", "C", rec.next_position()))
        self.assertEqual(rec.things("object"), rec.things("object", rec.next_position()))
        self.assertTrue(rec.class_holds("C", "x", "object"))

    def test_H1_a_value_born_later_is_refused_by_the_dimension_at_the_line_and_no_assertion_fires(self):
        rec = self.case6()
        with self.assertRaises(ValueError):
            rec.dimension("object", 60)["value"]("v6")                                             # the dimension of the things at line 60 refuses it
        self.assertIsInstance(rec.dimension("object")["value"]("v6"), int)                         # the whole record's admits it
        self.assertEqual(self.answer(rec, "v6", 60)[2], "form")
        with tempfile.TemporaryDirectory() as w:                                                    # THE HAZARD, planted: the dimension read from the whole record while the placing reads the line
            mod = mutated_loop("d = record.dimension(axis, at)", "d = record.dimension(axis)", w)
            with self.assertRaises(AssertionError):
                mod.decide(self.act("v6", 60), self.record({90: self.birth("v6"), 91: self.region("object", "v6"), 92: self.holding("object", "v6", "v6")}, 92, lp=mod))

    def test_H3_two_shallow_copies_with_other_rules_each_read_as_a_fresh_record_at_two_lines(self):
        """The stamper's copies of the record are shallow and share every cache; they differ only in their rules. Each copy, asked the same act at two lines in turn, answers as a fresh record with the same rules."""
        import copy
        rec = self.case1(rn=True)
        a, b = copy.copy(rec), copy.copy(rec)
        a.rules, b.rules = ["RM"], ["RN", "RM"]
        got = [(name, at, loop.verdict_line(loop.decide(self.act("x", at), c))) for name, c, at in (("a", a, 60), ("b", b, 91), ("a", a, 91), ("b", b, 60), ("a", a, 60))]
        for name, at, line in got:
            fresh = self.case1(rn=True)
            fresh.rules = ["RM"] if name == "a" else ["RN", "RM"]
            self.assertEqual(line, loop.verdict_line(loop.decide(self.act("x", at), fresh)), (name, at))
        self.assertEqual([g[2].split(" ")[0:2] for g in got], [["REFUSE", "cite=L4"], ["ALLOW", "cite=RN"], ["ALLOW", "cite=RM"], ["ALLOW", "cite=RN"], ["REFUSE", "cite=L4"]])

    def test_an_own_link_whose_end_is_born_at_a_later_line_and_not_by_the_write_is_refused_by_name(self):
        """NEW (the plan's A2 (v)): an end of an own link must be born by the write or at a line BELOW the act's line; K5 is born at line 90."""
        rec = self.record({90: self.birth("K5")}, 90)
        write = [{"action": "CREATE-INFO", "object": "x5"}, {"action": "CREATE-RELATIONSHIP", "object": "x5", "target": self.D("K5", "EM")}]
        with self.assertRaises(ValueError) as e:
            loop.decide(self.act("x5", 60), rec, rows=write)
        self.assertIn("neither the write's birth rows nor the record give", str(e.exception))
        self.assertEqual(loop.decide(self.act("x5", 91), rec, rows=write)["verdict"], "REFUSE")     # born below line 91: no refusal by name (x5 lies in K5, which is no thing of the axis: refused by form)

    def test_plant_the_member_call_given_no_line_turns_case_1_red(self):
        """THE PLANT (the ruling's case 8), made the gate loop tests' own way: decide's member call given no line reads the whole record; case 1 at line 60 turns ALLOW. The law tests' module holds the same plant on case 7."""
        self.assertEqual(self.answer(self.case1(), "x", 60)[0], "REFUSE")                         # the control
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop("record.member(cls, coord, axis, at=at)", "record.member(cls, coord, axis)", w)
            self.assertEqual(self.answer(self.case1(lp=mod), "x", 60, lp=mod), ("ALLOW", "RM", "membership"))

    @unittest.skipUnless(BLOCK1_COPY and os.path.isdir(BLOCK1_COPY), "the copy is named by AWIGOS_BLOCK1_COPY")
    def test_C4_the_first_blob_born_after_the_cut_found_by_search_is_refused_by_form_at_its_line_and_read_by_membership_with_its_write(self):
        """C3 above types the line 10405 of the OR1 copy of its time; this finds the row by search (the first CREATE-INFO row after the cut whose object is a blob) and reads it at its own line."""
        rec = sc.Copy(BLOCK1_COPY).base
        found = None
        for n, ln in enumerate(rec.lines, 1):
            row = sc.line_form.decode_line(ln, rec.table)[0]
            if n > rec.cut and row["action"] == "CREATE-INFO" and isinstance(row["object"], sc.line_form.Detailed) and str(row["object"].value).startswith("blob:"):
                found = (n, row)
                break
        n, row = found
        blob = row["object"].value
        act = {"actor": row["actor"], "operation": "CREATE-INFO", "object": blob, "target": blob, "at": n}
        act.update(sc.situation_axes(rec, "CREATE-INFO", n))
        v = loop.decide(dict(act), rec)
        self.assertEqual((v["verdict"], v["cite"], v["by"], v["axes"]), ("REFUSE", "form:not-a-thing-of-the-axis", "form", ["object"]))
        place = sorted(set(rec.things("object", n)) & set(rec.things("target", n)))[0]          # a thing of both axes AT the blob's line
        w = loop.decide(dict(act), rec, rows=[{"action": "CREATE-INFO", "object": blob}, {"action": "CREATE-RELATIONSHIP", "object": blob, "target": sc.line_form.Detailed(place, "EM")}])
        self.assertEqual(w["by"], "membership")
        self.assertEqual(loop.decide(dict(act), rec)["by"], "form")


class TestMB1BTheOneChainOfMembership(unittest.TestCase):
    """AWIG-MB1 part B (the architect's rulings of 14 Nov on the seven questions of form, part 4; his word of :10033): the one decider reads membership by ONE chain at the act's line. x is a member of S when S lists x; or x's own kind step, FIRST,
    reaches a kind class K and S lists K or K is nested in a thing S lists; or x reaches by nesting steps only a thing S lists. Never a kind link after a nesting step, never two kind links in one chain; the sentence 'a value that has a region is
    read by that region alone' ends. A kind link is told by its TARGET, a kind class the mark class:kind lists, never by its written word.
    THE ARCHITECT'S EIGHT CASES on scratch rows: part A's helper (TestMB1MembershipReadAtTheActsLine: the rule RM, actor ann, operation read, object C, target doc; C is his S), and after it THE FRAME OF KINDS as part 1 of the kinds lays it (class:class;
    the mark class:kind with its kind link into class:class; one member line of each kind class into the mark; one kind link of each but class:class into class:class); each kind class and each space has a region of its own on the object axis that
    holds itself. His lines of case 1 are shifted by the base block (the helper's block is longer than his lines), in the same order."""

    D = sc.line_form.Detailed
    THINGS = ("NS", "tier", "class:class", "class:blob", "class:info_space", "ordinary", "X", "b", "sp", "b2", "sp2", "x8")
    KINDS = ("class:blob", "class:info_space", "ordinary")          # the kind classes of the cases beside class:class (ordinary: the kind class of the ordinary rules, his case 1)
    SPACES = ("sp", "sp2")
    PLANT_SECOND_KIND = ("        starts = set((value,)) | set(self.steps(value, axis, ups, at, kinds)[0])          # the first step, the value's own kind step only",
                         "        starts = set((value,)) | set(self.steps(value, axis, ups, at, kinds)[0]) | set(k for f in self.steps(value, axis, ups, at, kinds)[0] for k in self.steps(f, axis, ups, at, kinds)[0])          # planted: a second kind link")
    PLANT_KIND_AFTER_NEST = ("        return rs.chain_reach(starts, lambda y: self.steps(y, axis, ups, at, kinds)[1])          # the nesting steps only",
                             "        return rs.chain_reach(starts, lambda y: self.steps(y, axis, ups, at, kinds)[1] + (self.steps(y, axis, ups, at, kinds)[0] if y not in starts else []))          # planted: a kind link after a nesting step")      # NOTE[SW6E-M3-PINS] the plant belongs at Record.walk's call of the one walk (rs.chain_reach): its step then also takes a kind link from a thing the walk reached beyond the starts

    @classmethod
    def setUpClass(cls):
        cls.h = TestMB1MembershipReadAtTheActsLine()          # part A's helper: its rows, its act and its answer, read and not changed

    def frame(self, mark=True, own_region=()):
        """The rows laid after part A's base block: the births; class:class's region; with `mark` the mark class:kind (born, its kind link into class:class, class:class's member line into it) and each kind class's member line into it;
        each kind class's region (it holds itself) and kind link into class:class; the regions of the spaces and of the things named in `own_region` (each holds itself)."""
        h = self.h
        rows = [h.birth(n) for n in self.THINGS + (("class:kind",) if mark else ())]
        rows += [h.region("object", "class:class"), h.holding("object", "class:class", "class:class")]
        if mark:
            rows += [h.link("class:kind", "class:class", "NS"), h.link("class:class", "class:kind", "NS")]
        for k in self.KINDS:
            rows += [h.region("object", k), h.holding("object", k, k)] + ([h.link(k, "class:kind", "NS")] if mark else []) + [h.link(k, "class:class", "NS")]
        for t in self.SPACES + tuple(own_region):
            rows += [h.region("object", t), h.holding("object", t, t)]
        return rows

    def record(self, placed, end, mark=True, own_region=(), lp=loop):
        table, lines = sc.rs.encode(self.h.rows(placed, end, pre=self.frame(mark, own_region)))
        return lp.Record(lines, table)

    def answer(self, rec, obj, at, lp=loop, rows=None):
        return self.h.answer(rec, obj, at, lp=lp, rows=rows)

    @staticmethod
    def write(lp, thing, *links):
        """The rows of an act's own write: the birth of the thing and its links [(word, parent)], in the Detailed class of the loop `lp` reads."""
        return [{"action": "CREATE-INFO", "object": thing}] + [{"action": "CREATE-RELATIONSHIP", "object": thing, "target": lp.line_form.Detailed(parent, word)} for word, parent in links]

    def case1(self, lp=loop):
        """His case 1 (mtr's): the rule X's kind link into the ordinary rules, with its word tier, at his line 40; S lists that class at his line 20; the act on X at his 30 and 41. Shifted by 100; X has a region of its own."""
        return self.record({120: self.h.holding("object", "ordinary", "C"), 140: self.h.link("X", "ordinary", "tier")}, 141, own_region=("X",), lp=lp)

    def test_case_1_a_rules_tier_link_is_its_kind_link_read_from_the_line_after_it(self):
        rec = self.case1()
        self.assertEqual(self.answer(rec, "X", 130), ("REFUSE", "L4", "membership"))          # out at his 30: the kind link stands at his 40
        self.assertEqual(self.answer(rec, "X", 141), ("ALLOW", "RM", "membership"))           # in at his 41: X's own kind step (a link of the word tier, told by its target, a kind class) into a class S lists
        self.assertEqual(self.answer(rec, "X", 130), ("REFUSE", "L4", "membership"))          # read again at the earlier line after the later read: the same value

    def case2(self):
        return self.record({120: self.h.holding("object", "class:class", "C"), 121: self.h.link("b", "class:blob", "NS")}, 130)

    def test_case_2_two_kind_links_are_never_one_chain(self):
        """His case 2: S lists only the kind class of classes; blob b has its kind link into class:blob; class:blob has its kind link into class:class."""
        rec = self.case2()
        self.assertEqual(self.answer(rec, "b", 131), ("REFUSE", "L4", "membership"))            # b OUT: its kind class is not listed, and class:blob's kind link into class:class would be a second kind link
        self.assertEqual(self.answer(rec, "class:blob", 131), ("ALLOW", "RM", "membership"))    # class:blob IN: its own kind step into class:class, which S lists

    def case3(self, lp=loop):
        return self.record({120: self.h.holding("object", "class:info_space", "C"), 121: self.h.link("sp", "class:info_space", "NS"), 122: self.h.link("b", "sp", "EM")}, 130, lp=lp)

    def test_case_3_a_kind_link_after_a_nesting_step_is_never_read(self):
        """His case 3: S lists only class:info_space; the space sp is of that kind (sp has a region of its own); blob b is placed in sp."""
        rec = self.case3()
        self.assertEqual(self.answer(rec, "sp", 131), ("ALLOW", "RM", "membership"))     # sp IN by its own kind step: its region of its own no longer reads it alone
        self.assertEqual(self.answer(rec, "b", 131), ("REFUSE", "L4", "membership"))     # b OUT: placed in sp (a nesting step), and sp's kind link is never taken after it

    def test_case_4_nesting_is_transitive_and_a_thing_with_a_region_of_its_own_is_read_by_its_links_too(self):
        """His case 4: S lists the space sp itself; b placed in sp; b2 placed in sp2, sp2 nested in sp. b2 has a region of its own (the case is laid so; his table does not say), b has none."""
        rec = self.record({120: self.h.holding("object", "sp", "C"), 121: self.h.link("b", "sp", "EM"), 122: self.h.link("b2", "sp2", "EM"), 123: self.h.link("sp2", "sp", "EM")}, 130, own_region=("b2",))
        self.assertEqual(self.answer(rec, "b", 131), ("ALLOW", "RM", "membership"))
        self.assertEqual(self.answer(rec, "b2", 131), ("ALLOW", "RM", "membership"))

    def test_case_5_the_kind_link_in_the_acts_own_write_is_read(self):
        """His case 5: S lists class:blob; b5 is born at line 130 (his 60), its kind link in the same write (the record's own link stands at 131); the creating act at 130 given its write. A control at the base: the walk read the own link there too."""
        rec = self.record({120: self.h.holding("object", "class:blob", "C"), 130: {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "b5"}, 131: self.h.link("b5", "class:blob", "NS")}, 131)
        self.assertEqual(self.answer(rec, "b5", 130, rows=self.write(loop, "b5", ("NS", "class:blob"))), ("ALLOW", "RM", "membership"))      # IN by the write's own row
        self.assertEqual(self.answer(rec, "b5", 130), ("REFUSE", "form:" + loop.NOT_A_THING, "form"))                                            # without the write nothing below the line names b5

    def case6(self, lp=loop):
        """His case 6, THE PLANT: S, the object set of the ten rules with class:blob left out, the kind class of classes and class:info_space kept; sp of the kind info_space; the creating act of a blob b6 placed in sp at line 130, given its write
        (its kind link into class:blob and its placement in sp; the record's own rows of the write stand at 130 to 132). The other axes of his case are not in his table: laid as the helper's act."""
        h = self.h
        rec = self.record({120: h.holding("object", "class:class", "C"), 121: h.holding("object", "class:info_space", "C"), 122: h.link("sp", "class:info_space", "NS"),
                           130: {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "b6"}, 131: h.link("b6", "class:blob", "NS"), 132: h.link("b6", "sp", "EM")}, 132, lp=lp)
        return rec, self.write(lp, "b6", ("NS", "class:blob"), ("EM", "sp"))

    def test_case_6_the_plant_the_object_set_without_class_blob_refuses_a_blob_placed_in_a_space(self):
        rec, write = self.case6()
        self.assertEqual(self.answer(rec, "b6", 130, rows=write), ("REFUSE", "L4", "membership"))

    def test_case_7_each_looser_walk_planted_on_a_copy_of_the_loop_allows_the_plant_the_red_side(self):
        """His case 7: the plant of case 6 under a walk that takes a second kind link, and under a walk that takes a kind link after a placement: each ALLOWS the act. Each walk is planted at its one text site of the loop."""
        with tempfile.TemporaryDirectory() as w:
            for old, new in (self.PLANT_SECOND_KIND, self.PLANT_KIND_AFTER_NEST):
                mod = mutated_loop(old, new, w)
                rec, write = self.case6(lp=mod)
                self.assertEqual(self.answer(rec, "b6", 130, lp=mod, rows=write), ("ALLOW", "RM", "membership"), new.strip())
        rec, write = self.case6()
        self.assertEqual(self.answer(rec, "b6", 130, rows=write)[0], "REFUSE")          # the control: the unplanted loop

    def test_case_8_a_thing_s_lists_with_no_region_of_its_own_is_a_member_by_rule_1(self):
        """His case 8: S lists x8 by a holds row at line 150 (his 50); x8 has no region of its own; the act on x8 at line 160 (his 60)."""
        rec = self.record({150: self.h.holding("object", "x8", "C")}, 160)
        self.assertEqual(self.answer(rec, "x8", 160), ("ALLOW", "RM", "membership"))                     # IN by rule 1: read from S's list, never by the containment of a set of its own
        self.assertEqual(self.answer(rec, "x8", 150), ("REFUSE", "form:" + loop.NOT_A_THING, "form"))   # at the holds row's own line nothing below it names x8

    def test_plant_the_kind_step_allowed_after_a_nesting_step_turns_case_3_red(self):
        """THE PLANT of the plan's A2 (vi): on a copy of the loop the kind step allowed after a nesting step: case 3's b reads IN."""
        self.assertEqual(self.answer(self.case3(), "b", 131), ("REFUSE", "L4", "membership"))          # the control
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop(self.PLANT_KIND_AFTER_NEST[0], self.PLANT_KIND_AFTER_NEST[1], w)
            self.assertEqual(self.answer(self.case3(lp=mod), "b", 131, lp=mod), ("ALLOW", "RM", "membership"))

    def test_with_no_mark_there_is_no_kind_step_rules_1_and_3_still_read_and_the_branch_still_ends(self):
        """No class:kind in the record: no kind class and no kind step; rules 1 and 3 read, and the branch 'read by that region alone' still ends (case 2's rows with no mark)."""
        rec = self.record({120: self.h.holding("object", "class:class", "C"), 121: self.h.link("b", "class:blob", "NS")}, 130, mark=False)
        self.assertIsNone(rec.mark)
        self.assertEqual(rec.kind_classes(131), frozenset())
        self.assertEqual(self.answer(rec, "b", 131), ("ALLOW", "RM", "membership"))            # b NS class:blob and class:blob NS class:class are nesting links here: b lies in class:class, which S lists (rule 3)
        self.assertEqual(self.answer(rec, "class:blob", 131), ("ALLOW", "RM", "membership"))   # class:blob has a region of its own and is read by its link too

    def test_the_kind_classes_are_the_member_lines_into_the_mark_the_mark_excepted_each_from_the_line_after_its_member_line(self):
        rec = self.case2()
        line = dict(((a, b), p) for (a, b, w), p in zip(rec.links, rec.link_lines))
        self.assertEqual(rec.kind_classes(), frozenset(("class:class",) + self.KINDS))           # the mark holds itself (its own region's row is no member line) and is no kind class
        p = line[("class:blob", "class:kind")]
        self.assertNotIn("class:blob", rec.kind_classes(p))                                      # at its member line's own line: not yet
        self.assertIn("class:blob", rec.kind_classes(p + 1))
        self.assertIn(("X", "ordinary", "tier"), self.case1().links)                             # a link of another word is kept with its word and its two ends

    def test_a_holds_row_into_a_kind_class_is_a_kind_link_by_its_target_and_is_read_as_the_first_step_only(self):
        """The word of :10033 (4): a holds row into a kind class is a kind link by its target. class:blob's region lists b (no region, no link of its own); class:info_space's region lists the space sp, and b2 is placed in sp."""
        h = self.h
        rec = self.record({120: h.holding("object", "class:blob", "C"), 121: h.holding("object", "b", "class:blob"), 122: h.holding("object", "class:info_space", "C"), 123: h.holding("object", "sp", "class:info_space"),
                           124: h.link("b2", "sp", "EM")}, 130)
        self.assertEqual(self.answer(rec, "b", 131), ("ALLOW", "RM", "membership"))      # b's kind step by the holds row of class:blob's region, and S lists class:blob
        self.assertEqual(self.answer(rec, "b2", 131), ("REFUSE", "L4", "membership"))    # sp's kind step by a holds row is never taken after b2's nesting step


class TestMB1CTheWriteOfACreatingRow(unittest.TestCase):
    """AWIG-MB1 part C (the architect's file on the rows after the cut, part 4: a thing's placement and kind link belong to its BIRTH write; the act's own write counts at its line, his ruling of 13 Nov on membership, M2 item 2): the ONE function of
    the write, loop.Record.write_of, finds for a CREATING ROW (a CREATE- act whose line is the birth line of its object) the links the decider reads, its placement and its kind link, wherever they stand, each only where its other end is born below
    the act's line, and apart its region and holds rows; the decider takes those links as the act's own rows, a link of another word only into a kind class. The plan's A2 (i) cases and its plant (v), on part B's scratch rows (part A's helper,
    the frame of kinds): the rule RM (actor ann, operation read, object C, target doc); the act is the helper's act at the creating row's own line."""

    D = sc.line_form.Detailed
    PLANT_DROP_PLACEMENT = ("            what = KIND_LINK if other in kinds else (PLACEMENT if nesting else (VALUE if word == MEMBERS_TOLD_BY else None))",
                            "            what = KIND_LINK if other in kinds else (VALUE if word == MEMBERS_TOLD_BY else None)          # planted: the write drops the placement link")

    @classmethod
    def setUpClass(cls):
        cls.b = TestMB1BTheOneChainOfMembership()          # part B's frame of kinds over part A's helper, read and not changed
        cls.b.h = TestMB1MembershipReadAtTheActsLine()

    def born(self, thing, line):
        return {line: {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": thing}}

    def record(self, placed, end, own_region=(), lp=loop):
        return self.b.record(placed, end, own_region=own_region, lp=lp)

    def case1(self, lp=loop):
        """A2 (i) case 1: S (the class C) lists the space sp at line 120; b7 is born at line 130 by a CREATE-INFO row; its ONLY placement, b7 EM sp, stands AFTER the act's line, at 131."""
        rows = dict(self.born("b7", 130))
        rows.update({120: self.b.h.holding("object", "sp", "C"), 131: self.b.h.link("b7", "sp", "EM")})
        return self.record(rows, 131, lp=lp)

    def test_case_1_a_creating_act_placed_only_by_its_own_writes_link_after_its_line_passes_the_form_and_reaches_the_rules(self):
        rec = self.case1()
        w = rec.write_of(130)
        self.assertEqual((w["thing"], w["line"], w["links"], w["left"]), ("b7", 130, [(131, "EM", "sp", loop.PLACEMENT)], []))
        self.assertEqual(w["rows"], [{"action": "CREATE-INFO", "object": "b7"}, {"action": "CREATE-RELATIONSHIP", "object": "b7", "target": self.D("sp", "EM")}])
        self.assertEqual(self.b.answer(rec, "b7", 130), ("REFUSE", "form:" + loop.NOT_A_THING, "form"))          # without its write nothing below the line places b7: refused by form on its own object
        self.assertEqual(self.b.answer(rec, "b7", 130, rows=w["rows"]), ("ALLOW", "RM", "membership"))          # with the links of its write: the form passes and the rule's region answers

    def test_case_2_a_kind_link_of_the_word_tier_into_a_kind_class_is_taken_as_a_kind_step(self):
        """A2 (i) case 2: S lists the kind class class:blob at line 120; b8 born at 130; its kind link b8 tier class:blob at 131 (a kind link is told by its target)."""
        rows = dict(self.born("b8", 130))
        rows.update({120: self.b.h.holding("object", "class:blob", "C"), 131: self.b.h.link("b8", "class:blob", "tier")})
        rec = self.record(rows, 131)
        w = rec.write_of(130)
        self.assertEqual(w["links"], [(131, "tier", "class:blob", loop.KIND_LINK)])
        self.assertEqual(self.b.answer(rec, "b8", 130, rows=w["rows"]), ("ALLOW", "RM", "membership"))          # rule 2: b8's own kind step into class:blob, which S lists
        self.assertEqual(self.b.answer(rec, "b8", 130, rows=self.b.write(loop, "b8", ("tier", "class:blob"))), ("ALLOW", "RM", "membership"))          # the own-rows reading takes the tier link (it raised before this part)

    def test_case_3_a_views_declaration_row_that_is_no_birth_of_its_object_has_no_write(self):
        """A2 (i) case 3: v9 born at 130 by a CREATE-VIEW row and placed in sp at 131; at 135 a CREATE-VIEW row declares it (its object the view with a detail): no birth, so no write, and it is asked as before; a relationship row has none."""
        rows = {120: self.b.h.holding("object", "sp", "C"), 125: self.b.h.birth("CREATE-VIEW"), 130: {"actor": sc.CREATOR, "action": "CREATE-VIEW", "object": "v9"}, 131: self.b.h.link("v9", "sp", "EM"),
                135: {"actor": sc.CREATOR, "action": "CREATE-VIEW", "object": self.D("v9", "tier")}}
        rec = self.record(rows, 135)
        self.assertEqual(rec.write_of(130)["links"], [(131, "EM", "sp", loop.PLACEMENT)])          # its birth row has its write
        self.assertIsNone(rec.write_of(135))          # the declaration row shares an object born at 130: no write
        self.assertIsNone(rec.write_of(131))          # a relationship row is no birth
        self.assertIsNone(rec.write_of(len(rec.lines) + 1))          # no row at that line
        self.assertEqual(self.b.answer(rec, "v9", 135), ("ALLOW", "RM", "membership"))          # asked as before: its placement stands below 135

    def test_case_4_a_link_to_an_end_born_after_the_acts_line_is_left_out_and_the_act_reads_as_without_it(self):
        """A2 (i) case 4: b9 born at 130, placed in sp at 131; b9 EM late at 141, late born at 140: that link belongs to late's birth write and is left out; given by hand it raises (a 'not checked' in the checker)."""
        rows = dict(self.born("b9", 130))
        rows.update({120: self.b.h.holding("object", "sp", "C"), 131: self.b.h.link("b9", "sp", "EM"), 140: {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "late"}, 141: self.b.h.link("b9", "late", "EM")})
        rec = self.record(rows, 141)
        w = rec.write_of(130)
        self.assertEqual((w["links"], w["left"]), ([(131, "EM", "sp", loop.PLACEMENT)], [(141, "EM", "late", loop.LATER)]))
        self.assertEqual(self.b.answer(rec, "b9", 130, rows=w["rows"]), self.b.answer(rec, "b9", 130, rows=self.b.write(loop, "b9", ("EM", "sp"))))          # the act reads as without the late link
        self.assertEqual(self.b.answer(rec, "b9", 130, rows=w["rows"]), ("ALLOW", "RM", "membership"))
        with self.assertRaises(ValueError) as e:
            loop.decide(self.b.h.act("b9", 130), rec, rows=self.b.write(loop, "b9", ("EM", "sp"), ("EM", "late")))
        self.assertIn("neither the write's birth rows nor the record give", str(e.exception))

    def test_case_5_a_link_of_another_word_into_a_thing_that_is_no_kind_class_is_left_out(self):
        """A2 (i) case 5: b10 born at 130, placed in sp at 131, and b10 tier X at 132 (X is no kind class): left out of the write; given by hand the decider does not read it."""
        rows = dict(self.born("b10", 130))
        rows.update({120: self.b.h.holding("object", "sp", "C"), 131: self.b.h.link("b10", "sp", "EM"), 132: self.b.h.link("b10", "X", "tier")})
        rec = self.record(rows, 132)
        w = rec.write_of(130)
        self.assertEqual((w["links"], w["left"]), ([(131, "EM", "sp", loop.PLACEMENT)], [(132, "tier", "X", loop.OTHER_WORD)]))
        self.assertEqual(self.b.answer(rec, "b10", 130, rows=w["rows"]), ("ALLOW", "RM", "membership"))
        with self.assertRaises(ValueError) as e:
            loop.decide(self.b.h.act("b10", 130), rec, rows=self.b.write(loop, "b10", ("EM", "sp"), ("tier", "X")))
        self.assertIn("does not read", str(e.exception))

    def test_case_6_a_thing_with_no_region_of_its_own_has_no_region_part_and_a_thing_with_one_has_it_apart(self):
        """A2 (i) case 6: b7 of case 1 has no region of its own; b11 born at 130, placed in sp at 131, its region row at 133 and its own holds row at 134: returned APART, never among the rows the decider is given."""
        w = self.case1().write_of(130)
        self.assertEqual((w["regions"], w["holds"]), ([], []))
        rows = dict(self.born("b11", 130))
        rows.update({120: self.b.h.holding("object", "sp", "C"), 131: self.b.h.link("b11", "sp", "EM"), 133: self.b.h.region("object", "b11"), 134: self.b.h.holding("object", "b11", "b11")})
        rec = self.record(rows, 134)
        w = rec.write_of(130)
        self.assertEqual((w["regions"], w["holds"]), ([(133, "object", sc.rs.region_name("object", "b11"))], [(134, sc.rs.region_name("object", "b11"), "object")]))
        self.assertEqual([r["action"] for r in w["rows"]], ["CREATE-INFO", "CREATE-RELATIONSHIP"])          # the birth and its placement only: no region row, no holds row
        self.assertEqual(self.b.answer(rec, "b11", 130, rows=w["rows"]), ("ALLOW", "RM", "membership"))

    def test_plant_the_write_drops_the_placement_link_and_case_1_is_refused_by_form(self):
        """THE PLANT of the plan's A2 (v): on a copy of the loop, the write function made to drop the placement link: case 1's creating act is refused by form on its object, red."""
        rec = self.case1()
        self.assertEqual(self.b.answer(rec, "b7", 130, rows=rec.write_of(130)["rows"]), ("ALLOW", "RM", "membership"))          # the control
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop(self.PLANT_DROP_PLACEMENT[0], self.PLANT_DROP_PLACEMENT[1], w)
            prec = self.case1(lp=mod)
            self.assertEqual(prec.write_of(130)["links"], [])
            self.assertEqual(self.b.answer(prec, "b7", 130, lp=mod, rows=prec.write_of(130)["rows"]), ("REFUSE", "form:" + loop.NOT_A_THING, "form"))


class TestFR1C5ASetsValueIsALinkOfItsBirthWrite(unittest.TestCase):
    """AWIG-FR1 part 1C R1 (archi :10386 (1), :10460, :10468): a set carries ONE value on the founder's dimension members-told-by, a link row from the set to its choice, a row of the set's own birth write; the choice is born before the set. The Record reads it ONCE, from the link alone (set_value; the side as the
    position among the dimension's nested choices, value_side); the decider refuses BY FORM a member row of its own (the told form FORM_OWN) into a set with no value (form:unattached-dimension, naming members-told-by and the set); a caller that passes no form changes no answer. On scratch rows (part A's helper): the set setx (value
    link to ch0, born before it) and the set setx2 (value link to ch1, born AFTER it: archi's plant)."""

    def setUp(self):
        self.h = TestMB1MembershipReadAtTheActsLine()
        self.b = TestMB1BTheOneChainOfMembership()
        self.b.h = self.h

    def record(self, lp=loop):
        h = self.h
        born = lambda t, n: {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": t}
        rows = {120: born("ch0", 120), 122: born("setx", 122), 123: h.link("setx", "ch0", "members-told-by"), 124: h.region("object", "setx"), 125: h.holding("object", "setx", "setx"), 126: h.holding("object", "m1", "setx"),
                130: born("setx2", 130), 131: h.link("setx2", "ch1", "members-told-by"), 132: h.region("object", "setx2"), 133: h.holding("object", "setx2", "setx2"), 150: born("ch1", 150)}
        return self.b.record(rows, 160, lp=lp)

    def act(self, target, at=155):
        return {"actor": "ann", "operation": "CREATE-RELATIONSHIP", "object": "m1", "target": target, "at": at}

    def test_the_value_link_is_a_row_of_the_sets_birth_write_and_the_record_reads_it_once_from_the_link_alone(self):
        rec = self.record()
        w = rec.write_of(122)
        self.assertEqual((w["links"], w["left"]), ([(123, "members-told-by", "ch0", loop.VALUE)], []))
        self.assertEqual(w["rows"][1]["action"], "CREATE-RELATIONSHIP")
        self.assertEqual(rec.own_links(w["rows"], 122), [])          # a VALUE, never an edge of a chain: taken without raising and with no edge
        self.assertEqual(rec.set_value("setx", 155), "ch0")
        self.assertIsNone(rec.set_value("setx", 123))          # the row stands AT 123, not below it
        self.assertIsNone(rec.set_value("ch0", 155))          # a thing that carries no value link
        self.assertTrue(rec.is_set("setx") and not rec.is_set("ch0"))
        self.assertIsNone(rec.value_side("setx", 155))          # no definition rows in this record: the side is not read, the value still is
        self.assertEqual((rec.lists_a_member_at(126), rec.lists_a_member_at(125), rec.lists_a_member_at(123), rec.lists_a_member_at(9999)), (True, False, False, False))          # a member row is a holds row whose member is not its set: a thing's own holds row, a link row and a line outside the record are none

    def test_a_choice_born_after_the_set_that_links_to_it_reads_no_value_and_its_first_member_row_is_refused_by_form(self):
        rec = self.record()
        w = rec.write_of(130)
        self.assertEqual((w["links"], w["left"]), ([], [(131, "members-told-by", "ch1", loop.LATER)]))
        self.assertIsNone(rec.set_value("setx2", 155))
        refused = loop.read_value(self.act("setx2"), rec, 155)
        self.assertEqual((refused["verdict"], refused["cite"], refused["by"]), ("REFUSE", "form:" + loop.UNATTACHED, "form"))
        self.assertIn("members-told-by", refused["detail"])
        self.assertIn("setx2", refused["detail"])
        self.assertIsNone(loop.read_value(self.act("setx"), rec, 155))          # the control: a set with its value, the same member row passes the form
        self.assertIsNone(loop.read_value(self.act("nobody"), rec, 155))          # a target that is no set is not read here
        self.assertIsNone(loop.read_value(dict(self.act("setx2"), operation="CREATE-INFO"), rec, 155))          # only a relationship row is a member row

    def test_decide_reads_the_told_form_and_a_caller_that_passes_none_changes_no_answer(self):
        rec = self.record()
        act = {"actor": "ann", "operation": "read", "object": "doc", "target": "doc", "at": 155}
        self.assertEqual(loop.decide(act, rec), loop.decide(act, rec, None, None))
        self.assertEqual(loop.decide(act, rec), loop.decide(act, rec, None, loop.FORM_OWN))          # an act that is no relationship row is not read by the member-row refusal
        a2 = self.act("setx2")
        d = loop.decide(a2, rec, None, loop.FORM_OWN)
        self.assertEqual(d["by"], "form")          # refused by form (here the form of the member's own axes reads first: m1 is no thing of the object axis); the member-row refusal itself is read_value's, above
        self.assertEqual(loop.decide(a2, rec), loop.decide(a2, rec, None, None))

    def test_plant_the_value_read_without_the_born_before_condition_is_red(self):
        """PLANT: a reading of the set's value that takes a choice born AFTER the set reads a value where the record has none: the planted mutant answers 'ch1' for setx2."""
        old = "            if (at is None or p < at) and choice in births and term in births and births[choice] < births[term]:"
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop(old, "            if (at is None or p < at) and choice in births:          # planted: no born-before condition", w)
            self.assertEqual(self.record(lp=mod).set_value("setx2", 155), "ch1")
        self.assertIsNone(self.record().set_value("setx2", 155))


class TestFR1C5CEachRulesRowsAreOneWrite(unittest.TestCase):
    """AWIG-FR1 part 1C R3 (archi :10334 (1), :10474 T6; one act, one write, one decision): a rule's rows are told as ONE write, given at its FIRST row (its draft-rule row) by Record.rule_write, SELECTING BY THING from the interleaved span: the rule's lifecycle rows, its own region and holds rows, and its holds rows into a set whose value
    is set-by-condition; never a row whose thing is another, never a row into a set by listing. The rule W is laid as the real record lays it (its draft row first, its region rows and member lines after, a second rule V and a plain thing between). The rule FR is the founding rule (actor ann, operation read, object A, target B; A and B are sets by condition,
    L a set by listing). THE PLANTS: a row of another thing's write taken into a rule's write; a row into the set by listing taken into a rule's write: each red."""
    H = TestMB1MembershipReadAtTheActsLine
    D = sc.line_form.Detailed
    NAMES = ("members-told-by", "EM", "ch0", "ch1", "ann", "read", "A", "B", "L", "FR", "W", "V", "thing1", "CREATE-RELATIONSHIP", "CREATE-INFO", "CREATE-RULE")

    def build(self, w_object=True, w_target=True, w_listed=True, value_of_a=True, w_links=False):
        """-> (rows, the line of each named row): the births; the dimension's two nested choices; the ann, read regions; the sets A, B (by condition) and L (by listing), each with its value link, region and own holds row; FR scope and decision rows; then W and V interleaved."""
        h, D, CR = self.H, self.D, sc.CREATOR
        rows = [h.birth(s) for s in sc.rs.vw.SEEDS] + [h.birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE, loop.DRAFT)] + [h.birth(n) for n in self.NAMES]
        rows += [h.link("ch0", "members-told-by", "EM"), h.link("ch1", "members-told-by", "EM")]
        for ax, t in (("actor", "ann"), ("operation", "read")):
            rows += [h.region(ax, t), h.holding(ax, t, t)]
        for ax, t, ch in (("object", "A", "ch0"), ("target", "B", "ch0"), ("object", "L", "ch1")):
            if value_of_a or t != "A":
                rows.append(h.link(t, ch, "members-told-by"))
            rows += [h.region(ax, t), h.holding(ax, t, t)]
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": "FR", "target": t} for ax, t in (("actor", "ann"), ("operation", "read"), ("object", "A"), ("target", "B"))] + [{"actor": CR, "action": loop.DECIDE, "object": "FR", "target": "FR"}]
        at = {}
        def put(key, row):
            rows.append(row)
            at[key] = len(rows)
        put("W draft", {"actor": CR, "action": loop.DRAFT, "object": "W"})
        put("V draft", {"actor": CR, "action": loop.DRAFT, "object": "V"})
        put("W region object", h.region("object", "W")); put("W holds object", h.holding("object", "W", "W"))
        put("V region object", h.region("object", "V")); put("V holds object", h.holding("object", "V", "V"))
        put("W region target", h.region("target", "W")); put("W holds target", h.holding("target", "W", "W"))
        put("thing1 into A", h.holding("object", "thing1", "A"))
        put("V into A", h.holding("object", "V", "A"))
        if w_object:
            put("W into A", h.holding("object", "W", "A"))
        if w_target:
            put("W into B", h.holding("target", "W", "B"))
        if w_listed:
            put("W into L", h.holding("object", "W", "L"))
        put("W scope", {"actor": CR, "action": D(loop.SCOPE, "actor"), "object": "W", "target": "ann"})
        put("V into B", h.holding("target", "V", "B"))
        if w_links:
            put("W placed", h.link("W", "B", "EM"))          # W placed in B (a placement, B born before W's first row)
            put("W placed late", h.link("W", "late", "EM"))          # W placed in a thing born after its first row: left out (later)
            put("late birth", h.birth("late"))
        rows.append(h.birth("pad"))
        return rows, at

    def record(self, lp=loop, **kw):
        rows, at = self.build(**kw)
        table, lines = sc.rs.encode(rows)
        return lp.Record(lines, table), at

    def act(self, at, rule="W"):
        return {"actor": "ann", "operation": "read", "object": rule, "target": rule, "at": at}

    def wrong_lines(self, rec, at):
        """The lines of W's write that are no row of W: a row of another thing taken in, or a row into the set by listing."""
        w = rec.rule_write("W")
        mine = set(at[k] for k in at if k.startswith("W ") and k != "W into L")
        return sorted(set(w["lines"]) - mine) + sorted(mine - set(w["lines"]))

    def test_the_write_of_a_rule_selects_its_rows_by_thing_from_the_interleaved_span(self):
        rec, at = self.record()
        w = rec.rule_write("W")
        self.assertEqual(w["line"], at["W draft"])
        self.assertEqual(w["lines"], sorted(at[k] for k in at if k.startswith("W ") and k != "W into L"))          # its draft, region, own holds, scope and two member rows: not V's, not thing1's, not the row into L
        self.assertEqual(w["members"], [at["W into A"], at["W into B"]])
        self.assertEqual(w["left"], [(at["W into L"], "L", loop.OTHER_WORD)])          # a set by listing: no row of the write
        self.assertEqual(w["rows"][0], {"action": "draft-rule", "object": "W"})
        self.assertEqual(sum(1 for r in w["rows"] if r["action"] == "holds" and r["object"] == "W" and r["target"] != "W"), 2)
        self.assertEqual(rec.write_of(at["W draft"])["line"], at["W draft"])          # write_of at the first row gives it
        self.assertIsNone(rec.write_of(at["W region object"]))          # at no other row
        self.assertEqual(rec.rule_write("V")["lines"], sorted(at[k] for k in at if k.startswith("V ") and k != "V into B") + [at["V into B"]])          # V's own write: its draft, region, holds and two member rows
        self.assertIsNone(rec.rule_write("FR"))          # a rule with no draft row has no write here

    def test_the_rules_own_links_are_rows_of_its_write_where_the_other_end_is_born_before_its_first_row(self):
        """W is placed in `late`, which is born by its own row AFTER W's first row: its link belongs to that later birth, so it is left out of W's write (LATER)."""
        rec, at = self.record(w_links=True)
        w = rec.rule_write("W")
        self.assertIn(at["W placed"], w["lines"])
        self.assertEqual([x for x in w["left"] if x[0] == at["W placed late"]], [(at["W placed late"], "late", loop.LATER)])
        self.assertNotIn(at["W placed late"], w["lines"])
        t = rec.act_of_write(at["W placed"], (), ())
        self.assertEqual((t["form"], t["write"]), (loop.FORM_RULE, at["W draft"]))
        v = loop.decide(self.act(at["W draft"]), rec, w["rows"])
        self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", "FR"))          # the link is read as the rule's own edge at the first row

    def test_every_row_of_the_rule_is_told_as_its_write_and_no_other_row_is(self):
        rec, at = self.record()
        sw, lw = (), ()
        told = lambda n: rec.act_of_write(n, sw, lw)
        for k in at:
            if k.startswith("W ") and k != "W into L":
                t = told(at[k])
                self.assertEqual((t["form"], t["write"], t["thing"]), (loop.FORM_RULE, at["W draft"], "W"), k)
                self.assertEqual(t["rows"], rec.rule_write("W")["rows"], k)
        self.assertEqual(told(at["W into L"])["form"], loop.FORM_OWN)          # a row into a set by listing is an act of its own
        self.assertEqual(told(at["thing1 into A"])["form"], loop.FORM_OWN)          # a thing's row into a set is its own act
        self.assertEqual((told(at["V into A"])["form"], told(at["V into A"])["write"]), (loop.FORM_RULE, at["V draft"]))          # V's row is told by V's write, never W's

    def test_the_rule_is_decided_once_at_its_first_row_with_its_write_and_is_allowed_citing_the_founding_rule(self):
        rec, at = self.record()
        w = rec.rule_write("W")
        v = loop.decide(self.act(at["W draft"]), rec, w["rows"])
        self.assertEqual((v["verdict"], v["cite"], v["by"]), ("ALLOW", "FR", "membership"))
        self.assertNotEqual(loop.decide(self.act(at["W draft"]), rec)["verdict"], "ALLOW")          # without its write the rule is no thing of either axis at its first row
        for k in ("W region object", "W holds target", "W into B"):
            self.assertEqual(loop.decide(self.act(at[k]), rec, w["rows"])["cite"], "FR", k)          # each row of the write read at its own line: the same answer

    def test_the_plant_a_rule_without_its_member_line_into_a_set_is_refused_at_its_first_row_and_the_control_is_allowed(self):
        for kw in ({"w_object": False}, {"w_target": False}):
            rec, at = self.record(**kw)
            w = rec.rule_write("W")
            v = loop.decide(self.act(at["W draft"]), rec, w["rows"])
            self.assertEqual(v["verdict"], "REFUSE", kw)          # V's member row into A (an interleaved row of another thing) does not make W a member
        rec, at = self.record()
        self.assertEqual(loop.decide(self.act(at["W draft"]), rec, rec.rule_write("W")["rows"])["verdict"], "ALLOW")

    def test_a_member_line_into_a_set_with_no_value_is_no_row_of_the_write(self):
        rec, at = self.record(value_of_a=False)
        w = rec.rule_write("W")
        self.assertNotIn(at["W into A"], w["lines"])          # A reads no value: the row stays an act of its own, refused by form as the first part of the text rules
        self.assertEqual(rec.act_of_write(at["W into A"], (), ())["form"], loop.FORM_OWN)
        self.assertEqual(loop.decide(self.act(at["W draft"]), rec, w["rows"])["verdict"], "REFUSE")

    def test_the_plant_a_row_of_another_things_write_taken_into_a_rules_write_is_red(self):
        old = "            for p, home in by.get(rule, ()):"
        new = "            for p, home in [x for ms in by.values() for x in ms]:          # planted: the rows of every member, not the rule's"
        with tempfile.TemporaryDirectory() as d:
            mod = mutated_loop(old, new, d)
            rec, at = self.record(lp=mod)
            self.assertNotEqual(self.wrong_lines(rec, at), [], "the planted selection takes a row of another thing")
        rec, at = self.record()
        self.assertEqual(self.wrong_lines(rec, at), [])

    def test_the_plant_a_row_into_a_set_by_listing_taken_into_a_rules_write_is_red(self):
        old = "                if self.value_side(home, p) != 0:"
        new = "                if False:          # planted: the value of the set is not read"
        with tempfile.TemporaryDirectory() as d:
            mod = mutated_loop(old, new, d)
            rec, at = self.record(lp=mod)
            self.assertEqual(self.wrong_lines(rec, at), [at["W into L"]])
        rec, at = self.record()
        self.assertEqual(self.wrong_lines(rec, at), [])


class TestWD2TheRepeatRowsOfOneBirthWrite(unittest.TestCase):
    """AWIG-WD2 (the architect's ruling of 19 Nov, one act, one write, one decision): a REPEAT CREATING ROW (a second CREATE- row on a thing already born) that stands inside its thing's birth write, between the birth row and the thing's kind link,
    by the same hand and with the same operation as the birth row, is told as that write: the form 'act', the write the birth line, the write's rows; the ONE helper beside write_of, loop.Record.write_told_of, holds the test and act_of_write calls it.
    A creating row past the kind link, or by another hand, stays an act of its own; no row of another thing's write enters. On scratch rows (part A's helper, part B's frame of kinds): S lists the kind class class:blob at line 120; b8 is born at 130, repeated
    at 131, its kind link at 132 and a second creating row of b8 stands at 160; b9 is born at 140 by the creator and repeated at 141 by ann; b11 is born at 150, b10 at 151 and repeated at 152, b11's kind link at 153 and b10's at 154."""

    PLANT_NO_SPAN = ("        if not kinds or at > min(kinds):          # PLANT-SPAN-SITE", "        if not kinds:          # planted: no span")
    PLANT_ANY_HAND = ("        if row.get(\"actor\") != brow.get(\"actor\") or act != brow.get(\"action\"):          # PLANT-SAME-HAND-SITE", "        if False:          # planted: the hand and the operation are not compared")
    PLANT_OTHER_THING = ("        w = self.write_of(b)          # the birth write of the row's thing (PLANT-OTHER-THING-SITE)", "        w = self.write_of(b - 1)          # planted: the write of another thing")

    @classmethod
    def setUpClass(cls):
        from tools.constitution import row_check as rc
        cls.c = TestMB1CTheWriteOfACreatingRow()
        cls.c.b = TestMB1BTheOneChainOfMembership()
        cls.c.b.h = TestMB1MembershipReadAtTheActsLine()
        cls.store = tuple(w for _k, ws in rc.ACT_KINDS for w in ws)
        cls.listed = tuple(w for w, _why in rc.ACT_LISTED)

    def fixture(self, lp=loop):
        h = self.c.b.h
        mk = lambda actor, obj: {"actor": actor, "action": "CREATE-INFO", "object": obj}
        rows = {120: h.holding("object", "class:blob", "C"),
                130: mk(sc.CREATOR, "b8"), 131: mk(sc.CREATOR, "b8"), 132: h.link("b8", "class:blob", "tier"),
                140: mk(sc.CREATOR, "b9"), 141: mk("ann", "b9"), 142: h.link("b9", "class:blob", "tier"),
                150: mk(sc.CREATOR, "b11"), 151: mk(sc.CREATOR, "b10"), 152: mk(sc.CREATOR, "b10"), 153: h.link("b11", "class:blob", "tier"), 154: h.link("b10", "class:blob", "tier"),
                160: mk(sc.CREATOR, "b8")}
        return self.c.record(rows, 160, lp=lp)

    def told(self, rec, n):
        return rec.act_of_write(n, self.store, self.listed)

    def test_a_repeat_creating_row_inside_its_birth_write_is_told_as_that_write_with_the_writes_rows(self):
        rec = self.fixture()
        t = self.told(rec, 131)
        self.assertEqual((t["form"], t["write"], t["thing"], t["operation"], t["object"]), (loop.FORM_ACT, 130, "b8", "CREATE-INFO", "b8"))
        self.assertEqual(t["rows"], rec.write_of(130)["rows"])
        self.assertEqual(rec.write_of(130)["links"], [(132, "tier", "class:blob", loop.KIND_LINK)])
        self.assertIs(rec.write_told_of(131)["line"], 130)          # the one helper: the birth's write, its line the birth line
        self.assertEqual(rec.write_told_of(131), rec.write_of(130))

    def test_the_repeat_row_is_allowed_with_the_writes_rows_where_it_was_refused_by_form_without_them(self):
        rec = self.fixture()
        t = self.told(rec, 131)
        b = self.c.b
        self.assertEqual(b.answer(rec, "b8", 131, rows=t["rows"]), ("ALLOW", "RM", "membership"))          # S lists class:blob: the kind step of b8 reaches it with the write's own kind link
        self.assertEqual(b.answer(rec, "b8", 131), ("REFUSE", "form:" + loop.NOT_A_THING, "form"))          # as the base told it: no rows of its own, its kind link stands after the row

    def test_the_birth_row_a_link_row_and_a_line_outside_the_record_are_as_before(self):
        rec = self.fixture()
        self.assertEqual(rec.write_told_of(130), rec.write_of(130))          # a birth row is told by its own write
        self.assertIsNone(rec.write_told_of(132))          # a link row is no creating row
        self.assertIsNone(rec.write_told_of(0))
        self.assertIsNone(rec.write_told_of(len(rec.lines) + 1))
        self.assertEqual((self.told(rec, 130)["write"], self.told(rec, 130)["rows"]), (130, rec.write_of(130)["rows"]))
        self.assertEqual(self.told(rec, 132)["form"], loop.FORM_LINK)          # the link branch is untouched

    def test_a_creating_row_past_the_kind_link_stays_an_act_of_its_own(self):
        rec = self.fixture()
        t = self.told(rec, 160)
        self.assertEqual((t["form"], t["write"], t["rows"]), (loop.FORM_ACT, None, None))
        self.assertIsNone(rec.write_told_of(160))

    def test_a_creating_row_by_another_hand_inside_the_span_stays_an_act_of_its_own(self):
        rec = self.fixture()
        t = self.told(rec, 141)
        self.assertEqual((t["form"], t["write"], t["rows"]), (loop.FORM_ACT, None, None))
        self.assertIsNone(rec.write_told_of(141))

    def test_no_row_of_another_things_write_enters_the_rows_of_the_repeat_row(self):
        """b11's kind link (153) stands inside b10's span (151 to 154): b10's repeat row at 152 is told by b10's write only."""
        rec = self.fixture()
        t = self.told(rec, 152)
        self.assertEqual((t["write"], t["thing"]), (151, "b10"))
        self.assertEqual(t["rows"], rec.write_of(151)["rows"])
        self.assertEqual(set(r["object"] for r in t["rows"]), {"b10"})
        self.assertEqual(self.told(rec, 153)["write"], 150)          # b11's kind link is still told by b11's birth write

    def test_the_helper_is_called_by_the_row_told_and_compares_no_act_word_with_a_literal(self):
        import inspect
        src = inspect.getsource(loop.Record.act_of_write)
        self.assertIn("self.write_told_of(at)", src)
        self.assertNotIn("self.write_of(at)", src)
        hsrc = inspect.getsource(loop.Record.write_told_of)
        self.assertIsNone(re.search(r"(==|!=)\s*[\"\']|[\"\']\s*(==|!=)", "\n".join(hsrc.split("\n")[1:]).split('"""')[-1]), "a comparison with a literal")

    def planted(self, plant):
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop(plant[0], plant[1], w)
            rec = self.fixture(lp=mod)
            return {n: rec.act_of_write(n, self.store, self.listed) for n in (131, 141, 152, 160)}

    def test_plant_the_span_removed_a_creating_row_past_the_kind_link_is_taken_in_and_the_case_is_red(self):
        t = self.planted(self.PLANT_NO_SPAN)
        self.assertEqual(t[160]["write"], 130)          # taken in: the case of the row past the kind link (write None) would fail
        self.assertEqual(t[131]["write"], 130)          # the control stays

    def test_plant_the_hand_not_compared_a_row_by_another_hand_is_taken_in_and_the_case_is_red(self):
        t = self.planted(self.PLANT_ANY_HAND)
        self.assertEqual(t[141]["write"], 140)
        self.assertEqual(t[131]["write"], 130)

    def test_plant_the_write_of_another_thing_a_row_of_another_things_write_is_taken_in_and_the_case_is_red(self):
        t = self.planted(self.PLANT_OTHER_THING)
        self.assertEqual(t[152]["write"], 150)          # b10's repeat row told by b11's write: its rows are b11's
        self.assertEqual(set(r["object"] for r in t[152]["rows"]), {"b11"})


class TestRH2TheActOfTheWriteARowBelongsTo(unittest.TestCase):
    """AWIG-RH2 version 2 part 1 (the plan's A2 (ii) and (v)): the ONE function of the act of the write a row belongs to, loop.Record.act_of_write, beside write_of. On constructed records: a draft row and a decision row give CREATE-RULE on their
    rule; a rule of the openness grant gives GRANT, or 'no operation' when the table spells none; a thing's own region row and own holds row give its birth write with write_of's rows; a member's holds row into a class's region gives an act of its own;
    a link of a birth write gives that write; a listed word gives LISTED; an act row gives its own act. The plant: the region row's write told by its OBJECT instead of its TARGET."""

    D = sc.line_form.Detailed
    PLANT_REGION_BY_OBJECT = ("            thing = tgt          # a region row's thing is its TARGET",
                              "            thing = obj          # planted: a region row's thing told by its OBJECT")

    @classmethod
    def setUpClass(cls):
        from tools.constitution import row_check as rc
        cls.h = TestMB1MembershipReadAtTheActsLine()
        cls.store = tuple(w for _k, ws in rc.ACT_KINDS for w in ws)
        cls.listed = tuple(w for w, _why in rc.ACT_LISTED)

    def lay(self, entries, grant=True):
        """-> (record, {label: line position}). The rows of `entries` [(label, row)] laid after part A's base block, the births of the words they use first."""
        h = self.h
        words = ["CREATE-RULE", loop.DRAFT, "any-action", "made-by", "outcome", "sp", "m1", "refuse"] + (["GRANT"] if grant else [])
        pre = [h.birth(w) for w in words] + [row for _l, row in entries]
        base = len(sc.rs.vw.SEEDS) + len(sc.rs.ACTS) + 3 + len(h.NAMES) + 8 + 5
        end = base + len(pre) + 1
        rows = h.rows({end: h.birth("end-pad")}, end, pre=pre)
        table, lines = sc.rs.encode(rows)
        at = dict((label, base + len(words) + 1 + i) for i, (label, _r) in enumerate(entries))
        return loop.Record(lines, table), at

    def entries(self):
        h, D = self.h, self.D
        rule = lambda name: {"actor": sc.CREATOR, "action": loop.DRAFT, "object": name, "target": name}
        return [
            ("draft", rule("RX")), ("rx-detailed-draft", {"actor": sc.CREATOR, "action": loop.DRAFT, "object": D("RX", "z.1-z.2"), "target": None}), ("rx-region", h.region("object", "RX")), ("rx-holds", h.holding("object", "RX", "RX")),
            ("refuse", {"actor": "ann", "action": "refuse"}),
            ("rx-outcome", {"actor": sc.CREATOR, "action": "outcome", "object": "RX", "target": "RX"}), ("rx-decide", {"actor": sc.CREATOR, "action": loop.DECIDE, "object": "RX", "target": "RX"}),
            ("grant-draft", rule("GRANT/read/C")),
            ("b11", {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "b11"}), ("b11-place", h.link("b11", "sp", "EM")),
            ("b11-region", h.region("object", "b11")), ("b11-holds", h.holding("object", "b11", "b11")),
            ("member-holds", h.holding("object", "m1", "C")), ("made-by", {"actor": sc.CREATOR, "action": "made-by", "object": "m1", "target": "C"}),
            ("any-action", {"actor": "ann", "action": "any-action", "object": "m1", "target": "C"}),
            ("b12", {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "b12"}), ("b12-late", h.link("b12", "late", "EM")), ("late", {"actor": sc.CREATOR, "action": "CREATE-INFO", "object": "late"}),
        ]

    def told(self, rec, n):
        return rec.act_of_write(n, self.store, self.listed)

    def test_a_row_of_a_rule_is_create_rule_on_the_rule_with_the_rows_actor(self):
        rec, at = self.lay(self.entries())
        for label in ("draft", "rx-detailed-draft", "rx-region", "rx-holds", "rx-outcome", "rx-decide"):          # the draft (also one that carries a detail on its object), its own region row and holds row, its outcome row and its decision row
            t = self.told(rec, at[label])
            self.assertEqual((t["form"], t["operation"], t["object"], t["target"], t["actor"], t["write"], t["rows"]), (loop.FORM_RULE, "CREATE-RULE", "RX", "RX", sc.CREATOR, at["draft"], rec.rule_write("RX")["rows"]), label)          # R3 re-points the pin: a rule's rows are told as ONE write, given at its first row (its draft row) with the write's rows (it was: no write, no rows)
        self.assertEqual(rec.rule_write("RX")["rows"][0], {"action": loop.DRAFT, "object": "RX"})

    def test_a_rule_of_the_openness_grant_is_the_grant_act_and_with_no_grant_in_the_table_no_operation(self):
        rec, at = self.lay(self.entries())
        t = self.told(rec, at["grant-draft"])
        self.assertEqual((t["form"], t["operation"], t["object"], t["target"]), (loop.FORM_RULE, "GRANT", "GRANT/read/C", "GRANT/read/C"))
        rec, at = self.lay(self.entries(), grant=False)
        t = self.told(rec, at["grant-draft"])
        self.assertEqual((t["form"], t["operation"]), (loop.FORM_NO_BIRTH, None))          # the table spells no GRANT: no operation, named
        self.assertEqual(self.told(rec, at["draft"])["operation"], "CREATE-RULE")

    def test_a_things_own_region_row_and_own_holds_row_are_its_birth_write_with_write_ofs_rows(self):
        rec, at = self.lay(self.entries())
        w = rec.write_of(at["b11"])
        self.assertEqual([r["action"] for r in w["rows"]], ["CREATE-INFO", "CREATE-RELATIONSHIP"])
        for label in ("b11-region", "b11-holds"):
            t = self.told(rec, at[label])
            self.assertEqual((t["form"], t["operation"], t["object"], t["target"], t["actor"], t["write"]), (loop.FORM_BIRTH, "CREATE-INFO", "b11", "b11", sc.CREATOR, at["b11"]), label)
            self.assertEqual(t["rows"], w["rows"], label)

    def test_a_link_of_a_birth_write_is_that_write_and_a_link_it_leaves_out_is_an_act_of_its_own(self):
        rec, at = self.lay(self.entries())
        t = self.told(rec, at["b11-place"])
        self.assertEqual((t["form"], t["operation"], t["object"], t["write"], t["rows"]), (loop.FORM_LINK, "CREATE-INFO", "b11", at["b11"], rec.write_of(at["b11"])["rows"]))
        late = self.told(rec, at["b12-late"])          # its other end is born after the act's line: left out of b12's write, so an act of its own
        self.assertEqual((rec.write_of(at["b12"])["left"][0][3], late["form"], late["operation"], late["object"], late["target"], late["write"], late["rows"]), (loop.LATER, loop.FORM_OWN, "CREATE-RELATIONSHIP", "b12", "late", None, None))

    def test_a_members_holds_row_into_a_classes_region_and_a_relation_word_row_are_acts_of_their_own(self):
        rec, at = self.lay(self.entries())
        t = self.told(rec, at["member-holds"])
        self.assertEqual((t["form"], t["operation"], t["object"], t["target"], t["write"], t["rows"]), (loop.FORM_OWN, "CREATE-RELATIONSHIP", "m1", "C", None, None))          # the region's thing C, never a rebuilt region name
        t = self.told(rec, at["made-by"])          # the record keeps made-by in no link list
        self.assertEqual((t["form"], t["operation"], t["object"], t["target"]), (loop.FORM_OWN, "CREATE-RELATIONSHIP", "m1", "C"))

    def test_a_listed_word_is_listed_and_an_act_row_is_its_own_act_with_its_write(self):
        rec, at = self.lay(self.entries())
        t = self.told(rec, at["any-action"])
        self.assertEqual((t["form"], t["operation"], t["actor"]), (loop.FORM_LISTED, "any-action", "ann"))
        t = self.told(rec, at["b11"])
        self.assertEqual((t["form"], t["operation"], t["object"], t["target"], t["write"], t["rows"]), (loop.FORM_ACT, "CREATE-INFO", "b11", "b11", at["b11"], rec.write_of(at["b11"])["rows"]))
        t = self.told(rec, at["late"])
        self.assertEqual((t["form"], t["rows"]), (loop.FORM_ACT, rec.write_of(at["late"])["rows"]))
        t = self.told(rec, at["refuse"])          # a decision word with no object and no target is not listed: its own act, asked as it stands
        self.assertEqual((t["form"], t["operation"], t["object"], t["target"], t["rows"]), (loop.FORM_ACT, "refuse", None, None, None))

    def test_a_line_outside_the_record_has_no_act(self):
        rec, _at = self.lay(self.entries())
        self.assertIsNone(rec.act_of_write(0, self.store, self.listed))
        self.assertIsNone(rec.act_of_write(len(rec.lines) + 1, self.store, self.listed))

    def test_the_function_compares_no_act_word_with_a_literal_and_its_name_is_no_membership_word(self):
        import inspect
        src = inspect.getsource(loop.Record.act_of_write)
        body = "\n".join(ln for ln in src.split("\n")[1:] if ln.strip()).split('"""')[-1]
        self.assertIsNone(re.search(r"(==|!=)\s*[\"\']|[\"\']\s*(==|!=)", body), "a comparison with a literal")
        self.assertIsNone(re.search(r"\bin\s*[(\[]\s*[\"\']", body), "a membership test in a literal list")
        self.assertIsNone(TestOneDefinitionRT1S2.GREP.match("    def act_of_write"))

    def test_plant_the_region_rows_write_told_by_its_object_names_the_region_row_case_red(self):
        """THE PLANT of the plan's A2 (v), on a copy of the loop: the region row's write told by its OBJECT (the region) instead of its TARGET (the thing): the region-row case is red."""
        rec, at = self.lay(self.entries())
        self.assertEqual(self.told(rec, at["b11-region"])["form"], loop.FORM_BIRTH)          # the control, unmutated
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_loop(self.PLANT_REGION_BY_OBJECT[0], self.PLANT_REGION_BY_OBJECT[1], w)
            prec = mod.Record(rec.lines, rec.table)
            planted = prec.act_of_write(at["b11-region"], self.store, self.listed)
            self.assertNotEqual((planted["form"], planted["object"]), (loop.FORM_BIRTH, "b11"))          # the case of test 3 for the region row is red against the plant


class TestTheFillsAndWritersKeepTheFamilyOfAnIdTF1B2A(unittest.TestCase):
    """TF1 part B2A: the copy's fill of the names table from the names file keeps each id's family (kind-prefix key, second-birth key and the spelled rebuild included), the gate loop's existence id and the retire tuple's end detail are
    written through the table, a new thing's id stays z, a stranger family is refused as today, and no id of an existing thing is written from a position."""

    def candidate(self, d, rows, family_of=(), drop_names=()):
        """A candidate folder of the scratch rows whose names file gives the names in family_of the family t (the number is kept): -> the folder's names list."""
        write_candidate(d, rows)
        path = os.path.join(d, "candidate-names.tsv")
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read().split("\n")
        text = [("t." + ln[2:]) if ln.partition("\t")[2] in family_of else ln for ln in text]
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write("\n".join(text))

    def test_a_t_id_gives_a_copy_table_that_holds_family_t_for_that_name_and_writes_it_back(self):
        names = [("z.1", "a"), ("t.2", "b"), ("z.3", "c")]
        t = sc.copy_table(names)
        self.assertEqual(t.families, {"b": "t."})
        self.assertEqual([t.id_of(n) for _, n in names], [i for i, _ in names])

    def test_the_family_is_keyed_by_the_final_key_the_prefix_stripped_the_kept_prefix_and_the_second_birth(self):
        t = sc.copy_table([("z.1", "op:a"), ("t.2", "op:b"), ("z.3", "b"), ("t.4", "op:c"), ("z.5", "d"), ("t.6", "d")])
        self.assertEqual(sorted(t.births), ["a", "b", "c", "d", "d#t.6", "op:b"])
        self.assertEqual(t.families, {"op:b": "t.", "c": "t.", "d#t.6": "t."})
        self.assertEqual((t.id_of("a"), t.id_of("op:b"), t.id_of("b"), t.id_of("c"), t.id_of("d"), t.id_of("d#t.6")), ("z.1", "t.2", "z.3", "t.4", "z.5", "t.6"))

    def test_a_names_file_of_z_ids_alone_gives_an_empty_family_map_and_a_stranger_family_is_refused(self):
        self.assertEqual(sc.copy_table([("z.1", "a"), ("z.2", "b")]).families, {})
        with self.assertRaises(sc.line_form.LineFormRefused) as cm:
            sc.copy_table([("z.1", "a"), ("q.2", "b")])
        self.assertEqual(cm.exception.name, sc.line_form.BAD_ID)

    def test_the_rebuild_with_the_spellings_the_region_rows_show_keeps_the_family(self):
        with tempfile.TemporaryDirectory() as d:
            table = write_candidate(d, sc.scratch_rows(), prefixed=("read", "edit", "publish"))
            with open(os.path.join(d, "candidate-names.tsv"), "a", encoding="utf-8", newline="") as fh:
                fh.write("%s\tedit\n" % sc.line_form.id_text(max(table.births.values()) + 1))
            lines, names = sc.read_copy(d)
            names = [(("t." + i[2:]) if n == "op:edit" else i, n) for i, n in names]
            spelled = sc.copy_table(names, lines)
            self.assertTrue(spelled.spellings)                                   # the rebuild ran: the spelling of the kept prefix is read from the region rows
            self.assertEqual(spelled.families, {"op:edit": "t."})
            self.assertEqual(spelled.id_of("op:edit")[:2], "t.")
            self.assertEqual(spelled.id_of("read")[:2], "z.")

    def test_the_gate_loops_existence_id_is_written_through_the_table(self):
        table, lines = sc.rs.encode(sc.scratch_rows())
        z = table.id_of("existence")
        self.assertEqual(loop.Record(lines, table).existence, z)
        t_table = sc.line_form.NameTable(table.births, table.spellings, [], [], {"existence": "t."})
        self.assertEqual(loop.Record(lines, t_table).existence, "t." + z[2:])

    def test_the_end_detail_of_a_retire_tuple_is_written_with_the_family_of_the_existence_id_and_a_new_existence_is_z(self):
        end = ("retire", "R1", "-", "-", "-", 0)
        with tempfile.TemporaryDirectory() as d:
            self.candidate(d, sc.scratch_rows(), family_of=("existence",))
            c = sc.Copy(d)
            ex = c.table.id_of("existence")
            self.assertEqual(ex[:2], "t.")
            rec = c.record([end])
            self.assertTrue(rec.lines[-1].split(" ")[2].endswith(":%s-0" % ex), rec.lines[-1])
            self.assertEqual(rec.existence, ex)
        with tempfile.TemporaryDirectory() as d:
            self.candidate(d, sc.scratch_rows())
            c = sc.Copy(d)
            rec = c.record([end])
            self.assertTrue(rec.lines[-1].split(" ")[2].endswith(":%s-0" % c.table.id_of("existence")), rec.lines[-1])
            self.assertEqual(rec.existence[:2], "z.")
        with tempfile.TemporaryDirectory() as d:          # a copy that births no existence parameter: the call births it, a new thing, family z
            write_candidate(d, [r for r in sc.scratch_rows(retire=False) if r.get("object") != loop.EXISTENCE])
            rec = sc.Copy(d).record([end])
            self.assertEqual(rec.existence[:2], "z.")
            self.assertTrue(rec.lines[-1].split(" ")[2].endswith(":%s-0" % rec.existence), rec.lines[-1])

    def test_no_id_of_an_existing_thing_is_written_from_a_position_in_the_loop_or_the_copy(self):
        import ast
        def id_text_args(path):
            tree = ast.parse(read(path))
            return sorted(ast.unparse(c.args[0]) for c in ast.walk(tree) if isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", None)) == "id_text")
        self.assertEqual(id_text_args(LOOP_PATH), ["pos"])                         # the one other writer is a row's own position (a new row: z)
        self.assertEqual(id_text_args(SCEN_PATH), [])


class TestSV1AnActOfAProgramNotOpenAtItsLineIsRefusedByForm(unittest.TestCase):
    """AWIG-SV1 part 1 (archi :10370): an act of an actor that is a member of CAT.program, at a line where it is not open (no load row below the line, or an end or shed row of it after its last load), is REFUSED BY FORM, cite
    form:not-open, citing no rule; where it is open the rules decide as ever; an actor of another kind is not asked. archi's four cases on the decider with a crafted record: loaded at 100 and shed at 200: its act at 150 decided by the
    rules; at 250 refused by form; loaded again at 300: its act at 350 decided as ever; the owner's act at 250 untouched."""
    D = sc.line_form.Detailed
    LOAD, END, SHED = "INCARNATION-LOAD", "INCARNATION-END", "FUNCTION-SHED"
    NAMES = ("ann", "owner", "prog1", "CAT.program", "read", "doc", "C", "RP", "RO", "RA", "INCARNATION-LOAD", "INCARNATION-END", "FUNCTION-SHED")

    @staticmethod
    def region(ax, t):
        return {"actor": sc.CREATOR, "action": sc.line_form.Detailed(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}

    @staticmethod
    def holding(ax, m, t):
        return {"actor": sc.CREATOR, "action": sc.line_form.Detailed(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}

    @staticmethod
    def birth(n):
        return {"actor": sc.CREATOR, "action": sc.CREATE, "object": n}

    def rows(self, placed, end):
        rows = [self.birth(x) for x in sc.rs.vw.SEEDS] + [self.birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)] + [self.birth(n) for n in self.NAMES]
        for ax, t in (("actor", "ann"), ("actor", "owner"), ("actor", "CAT.program"), ("actor", "prog1"), ("operation", "read"), ("target", "doc"), ("object", "C")):
            rows += [self.region(ax, t), self.holding(ax, t, t)]
        rows.append(self.holding("actor", "prog1", "CAT.program"))
        for rule, actor in (("RP", "CAT.program"), ("RO", "owner"), ("RA", "ann")):
            rows += [{"actor": sc.CREATOR, "action": self.D(loop.SCOPE, ax), "object": rule, "target": t} for ax, t in (("actor", actor), ("operation", "read"), ("object", "C"), ("target", "doc"))]
            rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": rule, "target": rule})
        assert len(rows) < min(placed), (len(rows), min(placed))
        for pos in range(len(rows) + 1, end + 1):
            rows.append(placed.get(pos) or self.birth("pad-%d" % pos))
        return rows

    def row(self, word, obj):
        return {"actor": sc.CREATOR, "action": word, "object": obj}

    def record(self, placed, end=400, lp=loop):
        table, lines = sc.rs.encode(self.rows(placed, end))
        return lp.Record(lines, table)

    def archi(self, lp=loop):
        return self.record({100: self.row(self.LOAD, "prog1"), 200: self.row(self.SHED, "prog1"), 300: self.row(self.LOAD, "prog1")}, lp=lp)

    @staticmethod
    def ask(rec, actor, at, lp=loop):
        v = lp.decide({"actor": actor, "operation": "read", "object": "C", "target": "doc", "at": at}, rec)
        return v["verdict"], v["cite"], v["by"]

    def test_case_1_loaded_at_100_its_act_at_150_is_decided_by_the_rules_as_ever(self):
        self.assertEqual(self.ask(self.archi(), "prog1", 150), ("ALLOW", "RP", "membership"))

    def test_case_2_shed_at_200_its_act_at_250_is_refused_by_form_citing_no_rule(self):
        v = loop.decide({"actor": "prog1", "operation": "read", "object": "C", "target": "doc", "at": 250}, self.archi())
        self.assertEqual((v["verdict"], v["cite"], v["by"]), ("REFUSE", "form:" + loop.NOT_OPEN, "form"))
        self.assertEqual(v["read"], [])
        self.assertEqual(v["detail"], "the actor is not open at this line")
        self.assertEqual(v["axes"], ["actor"])

    def test_case_3_loaded_again_at_300_its_act_at_350_is_decided_as_ever(self):
        self.assertEqual(self.ask(self.archi(), "prog1", 350), ("ALLOW", "RP", "membership"))

    def test_case_4_the_owners_act_at_250_is_untouched(self):
        self.assertEqual(self.ask(self.archi(), "owner", 250), ("ALLOW", "RO", "membership"))

    def test_the_line_of_the_load_row_and_the_line_of_the_end_row_read_as_the_reading_does(self):
        rec = self.archi()
        self.assertEqual(self.ask(rec, "prog1", 100)[:2], ("REFUSE", "form:not-open"))          # the load row stands AT the line, not below it
        self.assertEqual(self.ask(rec, "prog1", 101), ("ALLOW", "RP", "membership"))
        self.assertEqual(self.ask(rec, "prog1", 200), ("ALLOW", "RP", "membership"))          # the shed row closes from the line after it
        self.assertEqual(self.ask(rec, "prog1", 201)[:2], ("REFUSE", "form:not-open"))

    def test_an_end_row_closes_a_run_as_a_shed_row_does(self):
        rec = self.record({100: self.row(self.LOAD, "prog1"), 200: self.row(self.END, "prog1")})
        self.assertEqual(self.ask(rec, "prog1", 150), ("ALLOW", "RP", "membership"))
        self.assertEqual(self.ask(rec, "prog1", 250)[:2], ("REFUSE", "form:not-open"))

    def test_a_program_that_was_never_loaded_is_refused_and_the_rows_of_another_actor_are_not_its_run(self):
        rec = self.record({100: self.row(self.LOAD, "ann")})          # a load row of ANOTHER actor
        self.assertEqual(self.ask(rec, "prog1", 150)[:2], ("REFUSE", "form:not-open"))

    def test_an_actor_of_another_kind_with_no_load_row_is_decided_as_ever_and_is_never_asked(self):
        rec = self.archi()
        self.assertEqual(self.ask(rec, "ann", 150), ("ALLOW", "RA", "membership"))
        self.assertEqual(self.ask(rec, "ann", 250), ("ALLOW", "RA", "membership"))          # no load row of ann stands anywhere: ann is no member of CAT.program, so no run is read

    def test_the_form_reads_first_a_missing_coordinate_is_refused_as_before_for_a_shut_program(self):
        v = loop.decide({"actor": "prog1", "operation": "read", "object": "C", "at": 250}, self.archi())
        self.assertEqual((v["verdict"], v["cite"]), ("REFUSE", "form:" + loop.MISSING))

    def test_the_form_name_is_listed_once(self):
        self.assertEqual(loop.NOT_OPEN, "not-open")
        self.assertEqual(loop.FORM_NAMES.count(loop.NOT_OPEN), 1)

    def test_plant_the_refusal_removed_the_program_act_at_250_is_allowed_by_its_grant_and_the_case_turns_red(self):
        """THE PLANT: the one refusal line made inert on a copy of the loop: the program's act at 250 reads ALLOW citing its grant, which the unmutated decider refuses by form."""
        with tempfile.TemporaryDirectory() as d:
            same = mutated_loop(self.SITE, self.SITE, d)
            self.assertEqual(self.ask(self.archi(lp=same), "prog1", 250, lp=same)[:2], ("REFUSE", "form:not-open"))
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop(self.SITE, "    if False:  # planted", d)
            self.assertEqual(self.ask(self.archi(lp=m), "prog1", 250, lp=m), ("ALLOW", "RP", "membership"))
            self.assertNotEqual(self.ask(self.archi(lp=m), "prog1", 250, lp=m), ("REFUSE", "form:not-open", "form"), "the case of archi's second line is red under the plant")

    SITE = "    if record.member(PROGRAM_CLASS, act[\"actor\"], \"actor\", at=at) and not record.open_at(act[\"actor\"], at):  # PLANT-SV1-SITE"


class TestSV1TheMirrorOfTheLoadRowInTheScenariosPath(unittest.TestCase):
    """AWIG-SV1 part 1, mtr's amendment 1 (:10413): a crafted actor the scenarios mirror from the sample program into CAT.program carries the mirror of the sample program's load row; THE PLANT: with that row removed its act reads REFUSE by form,
    form:not-open (the refusal bites in the scenarios' path); with it the act is decided by the rules as ever."""

    @classmethod
    def setUpClass(cls):
        cls.norm, _, _ = sc.run_files()
        orig = sc.birth_rows
        sc.birth_rows = lambda *a, **k: [t for t in orig(*a, **k) if t[0] != "load"]
        try:
            cls.planted, _, _ = sc.run_files()
        finally:
            sc.birth_rows = orig

    @staticmethod
    def program_acts(results):
        return [r for r in results if r["act"] is not None and (r["act"]["actor"].endswith("@program") or r["act"]["actor"] in ("L04.program-p", "L04.program-p2"))]

    def test_with_the_mirrored_load_row_the_programs_act_is_decided_by_its_grant(self):
        acts = {(r["act"]["actor"], r["act"]["operation"]): (r["verdict"], r["cite"], r["by"]) for r in self.program_acts(self.norm)}
        self.assertEqual(acts[("L04.program-p", "FILE-WRITE")], ("ALLOW", "GRANT/FILE-WRITE/program", "membership"))
        self.assertEqual(acts[("L04.program-p2", "FILE-WRITE")], ("ALLOW", "GRANT/FILE-WRITE/program", "membership"))          # NOTE[SW6E-B4A2] RE-CUT ON PURPOSE (mtr :13142): was ("REFUSE", "L4", "membership"). The map stated the outside value sit.perm-value=lacks-permission for L04 step 5 (the write the grant did not permit); that axis left the record, the fact is listed apart and never carried, so the program's write is decided by its grant

    def test_the_plant_the_mirrored_load_row_removed_the_same_acts_read_refuse_by_form_not_open(self):
        acts = {(r["act"]["actor"], r["act"]["operation"]): (r["verdict"], r["cite"], r["by"]) for r in self.program_acts(self.planted)}
        self.assertEqual(acts[("L04.program-p", "FILE-WRITE")], ("REFUSE", "form:" + loop.NOT_OPEN, "form"))
        self.assertEqual(acts[("L04.program-p2", "FILE-WRITE")], ("REFUSE", "form:" + loop.NOT_OPEN, "form"))
        every = self.program_acts(self.planted)
        self.assertTrue(every)
        self.assertEqual(set((r["verdict"], r["cite"], r["by"]) for r in every if r["act"]["operation"] != "UNDECLARED:operation-never-declared"), {("REFUSE", "form:" + loop.NOT_OPEN, "form")})


class TestSuiteEntry(unittest.TestCase):
    def test_the_suite_classes_entry_names_this_module_once_tree_bound(self):
        spec = importlib.util.spec_from_file_location("awigos_suite_classes_gl1", os.path.join(HERE, "suite_classes.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.SUITE_CLASSES["test_awigos_gl1_gate_loop"], (mod.TREE_BOUND, "tools/constitution/loop.py"))
        self.assertEqual(read(os.path.join(HERE, "suite_classes.py")).count('"test_awigos_gl1_gate_loop"'), 1)



class TestPK1TheDecidingCodeIsOnePackage(unittest.TestCase):
    """AWIG-PK1 (the plan list's Addendum 7 item 3 (a); mtr :9917): the deciding code is ONE package in ONE folder, tools/constitution. (iii) no load of a module by its file path is left but the ones
    named in the evidence folder's PLANT-LOADS.txt (a planted copy of one file, a copy of the words module the caller names, a load of a file that is no deciding file); (iv) after every module of the
    package is imported in one process, each file of it was executed exactly once. Each has its plant: a path load put back on a copy is named; a second load of the words under another name is counted."""
    EV = os.path.join(REPO, "planning", "evidence", "AWIG-PK1-THE-DECIDING-CODE-AS-ONE-PACKAGE-IN-ONE-FOLDER")
    TESTS = ("test_awigos_cc11a_rules_as_regions", "test_awigos_cc8_the_stamper", "test_awigos_foundation_lattice", "test_awigos_foundation_region_query", "test_awigos_foundation_region_store",
             "test_awigos_foundation_row_check", "test_awigos_foundation_run_ledger", "test_awigos_foundation_vocab_world", "test_awigos_foundation_words", "test_awigos_gl1_gate_loop",
             "test_awigos_laws_over_random_records", "test_awigos_refound_df1_definitions", "test_awigos_rg1_rule_rows_in_the_candidate", "test_awigos_ve4_the_reader", "test_awigos_vw1_views_declared_in_the_record")
    LOADERS = ("spec_from_file_location", "SourceFileLoader", "run_path", "load_source", "_load", "load")
    ONE_LOAD = '''
import collections, importlib, importlib.util, json, os, pkgutil, sys
files = collections.Counter()
def hook(event, args):
    if event == "exec" and args and getattr(args[0], "co_name", "") == "<module>":
        files[os.path.abspath(args[0].co_filename)] += 1
sys.addaudithook(hook)
import tools.constitution as pkg
here = os.path.dirname(os.path.abspath(pkg.__file__))
for info in pkgutil.iter_modules(pkg.__path__):
    importlib.import_module("tools.constitution." + info.name)
if len(sys.argv) > 1 and sys.argv[1] == "plant":
    spec = importlib.util.spec_from_file_location("a_second_load_of_the_words", os.path.join(here, "words.py"))
    spec.loader.exec_module(importlib.util.module_from_spec(spec))
print(json.dumps({os.path.relpath(f, here): n for f, n in files.items() if f.startswith(here + os.sep)}))
'''

    def scope(self):
        out = sorted(glob.glob(os.path.join(REPO, "tools", "constitution", "*.py")))
        out += [os.path.join(REPO, p) for p in ("tools/refound/df1_value_check.py", "tools/refound/genesis_order.py", "tools/refound/oath_row.py", "tools/foundation/run_ledger.py",
                                                  "tools/foundation/run_lattice.py", "tools/foundation/run_chain.py", "tests/suite_classes.py")]
        out += [os.path.join(REPO, "tests", m + ".py") for m in self.TESTS]
        return out

    def path_loads(self, path, label):
        import ast
        src = read(path)
        lines = src.split("\n")
        found = set()
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.Call):
                f = n.func
                name = getattr(f, "attr", None) or getattr(f, "id", None)
                if name in self.LOADERS and (name not in ("_load", "load") or len(n.args) >= 2):
                    found.add((label, lines[n.lineno - 1].strip()))
        return found

    def named(self):
        rows = [ln.split("\t") for ln in read(os.path.join(self.EV, "PLANT-LOADS.txt")).split("\n") if ln and not ln.startswith("#")]
        return rows, set((p, t) for p, _c, t in rows)

    def test_no_path_load_is_left_but_the_ones_named_in_plant_loads(self):
        rows, listed = self.named()
        found = set()
        for p in self.scope():
            found |= self.path_loads(p, os.path.relpath(p, REPO))
        self.assertEqual(sorted(found - listed), [], "a load of a module by its file path that PLANT-LOADS.txt does not name")
        self.assertEqual(sorted(listed - found), [], "a load named in PLANT-LOADS.txt that is no longer in the code")
        for p, c, t in rows:
            if p.startswith("tools/constitution/"):
                self.assertEqual(c, "PLANT", "the package holds a path load that is no planted copy: %s %s" % (p, t))

    def test_plant_1_a_module_made_to_load_a_sibling_by_its_path_again_is_named_red(self):
        _rows, listed = self.named()
        text = read(os.path.join(REPO, "tools", "constitution", "loop.py"))
        text += '\n_again = importlib.util.spec_from_file_location("awigos_again", os.path.join(REPO, "tools", "constitution", "words.py"))\n'
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "loop.py")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(text)
            found = self.path_loads(p, "tools/constitution/loop.py")
        left = sorted(found - listed)
        self.assertEqual(len(left), 1)
        self.assertIn("awigos_again", left[0][1])          # the check names the line: red against the plant

    def run_one_load(self, *args):
        cp = subprocess.run([sys.executable, "-c", self.ONE_LOAD] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        self.assertEqual(cp.returncode, 0, cp.stderr[-600:])
        import json
        return json.loads(cp.stdout.strip().split("\n")[-1])

    def test_each_file_of_the_package_is_executed_once_in_one_process(self):
        counts = self.run_one_load()
        names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(REPO, "tools", "constitution", "*.py")))
        self.assertEqual(sorted(counts), names)
        self.assertEqual(sorted(set(counts.values())), [1], counts)

    def test_plant_2_a_second_load_of_the_words_under_another_name_is_counted_red(self):
        counts = self.run_one_load("plant")
        self.assertEqual(counts["words.py"], 2, counts)          # the import, and the plant's execution of the same file under another name
        self.assertEqual(sorted(k for k, n in counts.items() if n != 1), ["words.py"])


class TestSV1P2AMustNotCasesOfSurvivalAreActsOfAShedProgram(unittest.TestCase):
    """AWIG-SV1 part 2A (archi :10341, :10427 rule T7; mtr :10440): M-31, M-33 and M-34 are the acts of a program that was shed before its act (the tenth map: the crafted actor is a member of CAT.program mirrored from prog1 with its load row,
    `shed=1` adds a row of the shed's word after it): REFUSE by form, form:not-open, citing no rule. M-29, M-30 and M-32 keep the actor surv and read REFUSE by L4 (the body holds no region of them), the mode's fact being inert map data.
    The body's own SESSION-OPEN, FILE-OPEN and GRANT stand at all times as their rules decide (tests/test_awigos_cc11a_rules_as_regions.py)."""

    @classmethod
    def setUpClass(cls):
        cls.results, cls.apart, _r = sc.run_files()
        cls.by = dict(((r["scenario"], r["step"]), r) for r in cls.results if r["scenario"].split(".")[-1] == r["step"] and r["step"] in ("M-%d" % n for n in range(29, 35)))

    def test_m31_m33_m34_are_refused_by_form_not_open_as_acts_of_a_shed_program(self):
        for f in ("LM", "NM"):
            for st in ("M-31", "M-33", "M-34"):
                r = self.by[(f + "." + st, st)]
                self.assertEqual((r["verdict"], r["cite"], r["by"]), ("REFUSE", "form:" + loop.NOT_OPEN, "form"), (f, st))
                self.assertEqual(r["act"]["actor"], "%s.%s.the-body-in-survival-mode" % (f, st))
                self.assertTrue(r["same"], (f, st))

    def test_plant_the_shed_row_removed_the_shed_programs_act_is_allowed_by_its_grant_and_the_case_turns_red(self):
        """THE PLANT of archi :10427: the shed row of the crafted program taken out of the scenario world: its act reads ALLOW citing its own grant (the person channel is opened), which the unmutated reading refuses by form."""
        orig = sc.birth_rows
        sc.birth_rows = lambda *a, **k: [t for t in orig(*a, **k) if t[0] != "shed"]
        try:
            planted, _, _ = sc.run_files()
        finally:
            sc.birth_rows = orig
        by = dict(((r["scenario"], r["step"]), r) for r in planted if r["scenario"].split(".")[-1] == r["step"])
        for f in ("LM", "NM"):
            for st, op in (("M-31", "GRANT"), ("M-33", "SESSION-OPEN"), ("M-34", "FILE-OPEN")):
                r = by[(f + "." + st, st)]
                self.assertEqual((r["verdict"], r["cite"], r["by"]), ("ALLOW", "GRANT/%s/program" % op, "membership"), (f, st))
                self.assertEqual(self.by[(f + "." + st, st)]["verdict"], "REFUSE")

    def test_the_person_channels_program_shed_its_session_open_after_is_refused_by_form_and_before_the_shed_is_decided_by_rules(self):
        """archi :10427 on the decider over the real side file: prog1 (loaded at the head of the stream) shed by a row of the shed's word; its SESSION-OPEN at the next line is refused by form, citing no rule;
        with no shed row the same act is not refused by form (the rules decide it)."""
        c1 = sc.c1_for_tests()
        side = c1.parse_side(read(sc.SIDE))
        shed = sc.build_record(c1, side + [("shed", "prog1", "-", "-", "-", 0)])
        open_ = sc.build_record(c1, side)
        act = lambda rec: {"actor": "prog1", "operation": "SESSION-OPEN", "object": "session-a", "target": "session-a", "at": len(rec.lines) + 1}
        v = loop.decide(act(shed), shed)
        self.assertEqual((v["verdict"], v["cite"], v["by"]), ("REFUSE", "form:" + loop.NOT_OPEN, "form"))
        self.assertNotEqual(loop.decide(act(open_), open_)["by"], "form")

    def test_m29_m30_m32_are_refused_by_l4_the_body_holding_no_region_of_them(self):
        for f in ("LM", "NM"):
            for st in ("M-29", "M-30", "M-32"):
                r = self.by[(f + "." + st, st)]
                self.assertEqual((r["verdict"], r["cite"], r["by"], r["act"]["actor"]), ("REFUSE", "L4", "membership", "surv"), (f, st))


class TestFR1E3ARowThatIsNoActRowFollowsItsObject(unittest.TestCase):
    """AWIG-FR1 part 1E, third text (T10, archi :10570, :10581, :10600): a row that is no act row follows its object, in the one telling (loop.Record.act_of_write). On scratch rows with a cut: T is born before the cut and the hand `own` has a creating act on it after the cut
    (the owner's creating write: his act row and the rows of T that are no act rows, by his hand, wherever they stand: a link of another word, a value row (a relation row with a plain target), a placement link, a member row into a set by condition); the set S0 reads value side 0 (by condition) and S1
    side 1 (by listing); T2 is born after the cut by `own` (a birth write); U is born before the cut and has no creating act. A row of the hand `alice` is no row of own's write. The write's ROWS hold the act row and the links decide reads, never an other-word link, a member row or a value row."""
    H = TestMB1MembershipReadAtTheActsLine
    D = sc.line_form.Detailed
    NAMES = ("members-told-by", "EM", "ch0", "ch1", "K", "T", "U", "S0", "S1", "own", "alice", "CREATE-RELATIONSHIP", "CREATE-INFO")
    PLANT_LISTED = ("        if self.value_side(home, at) != 0:          # T10 PLANT-LISTED-SITE", "        if False:          # planted: the value of the set is not read")
    PLANT_ACTOR = ("            mine = [r for r in runs if r[\"actor\"] == actor]          # T10 PLANT-ACTOR-SITE: a row belongs to the write of its own hand only", "            mine = list(runs)          # planted: the hand is not compared")
    PLANT_VALUE_ROWS = ("            rows, left = [{\"action\": r[\"op\"], \"object\": t}], []          # T10 PLANT-VALUE-ROWS-SITE: the act row first; a value row is no row of the write",
                        "            rows, left = [{\"action\": r[\"op\"], \"object\": t}] + [{\"action\": \"CREATE-RELATIONSHIP\", \"object\": t, \"target\": \"K\"} for _ in r[\"values\"]], []          # planted: a value row in the rows")

    @classmethod
    def setUpClass(cls):
        from tools.constitution import row_check as rc
        cls.store = tuple(w for _k, ws in rc.ACT_KINDS for w in ws)
        cls.listed = tuple(w for w, _why in rc.ACT_LISTED)

    def build(self):
        h, D = self.H, self.D
        by = lambda actor, row: dict(row, actor=actor)
        rel = lambda actor, obj, target: {"actor": actor, "action": "CREATE-RELATIONSHIP", "object": obj, "target": target}
        rows = [h.birth(x) for x in sc.rs.vw.SEEDS] + [h.birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE, loop.DRAFT)] + [h.birth(n) for n in self.NAMES]
        rows += [h.link("ch0", "members-told-by", "EM"), h.link("ch1", "members-told-by", "EM")]
        for t, ch in (("S0", "ch0"), ("S1", "ch1")):
            rows += [h.link(t, ch, "members-told-by"), h.region("object", t), h.holding("object", t, t)]
        rows.append(h.birth("recording-office"))
        at = {}

        def put(key, row):
            rows.append(row)
            at[key] = len(rows)
        put("T other-word", rel("own", "T", D("K", "object")))
        put("T value", rel("own", "T", "K"))
        put("T act", {"actor": "own", "action": "CREATE-INFO", "object": "T"})
        put("T placed", rel("own", "T", D("K", "EM")))
        put("T into S0", by("own", h.holding("object", "T", "S0")))
        put("T into S1", by("own", h.holding("object", "T", "S1")))
        put("T alice link", rel("alice", "T", D("K", "EM")))
        put("T alice value", rel("alice", "T", "K"))
        put("T alice into S0", by("alice", h.holding("object", "T", "S0")))
        put("T2 birth", {"actor": "own", "action": "CREATE-INFO", "object": "T2"})
        put("T2 into S0", by("own", h.holding("object", "T2", "S0")))
        put("T2 into S1", by("own", h.holding("object", "T2", "S1")))
        put("T2 value", rel("own", "T2", "K"))
        put("T2 alice value", rel("alice", "T2", "K"))
        put("U link", rel("own", "U", D("K", "EM")))
        put("U into S0", by("own", h.holding("object", "U", "S0")))
        put("U value", rel("own", "U", "K"))
        rows.append(h.birth("pad"))
        return rows, at

    def record(self, lp=loop):
        rows, at = self.build()
        table, lines = sc.rs.encode(rows)
        return lp.Record(lines, table), at

    def told(self, rec, n):
        return rec.act_of_write(n, self.store, self.listed)

    def expected(self, at):
        t_write, t2_write = at["T act"], at["T2 birth"]
        return {"T other-word": (loop.FORM_LINK, t_write), "T value": (loop.FORM_LINK, t_write), "T act": (loop.FORM_ACT, t_write), "T placed": (loop.FORM_LINK, t_write), "T into S0": (loop.FORM_LINK, t_write),
                "T into S1": (loop.FORM_OWN, None), "T alice link": (loop.FORM_OWN, None), "T alice value": (loop.FORM_ACT, None), "T alice into S0": (loop.FORM_OWN, None),
                "T2 birth": (loop.FORM_ACT, t2_write), "T2 into S0": (loop.FORM_LINK, t2_write), "T2 into S1": (loop.FORM_OWN, None), "T2 value": (loop.FORM_LINK, t2_write), "T2 alice value": (loop.FORM_ACT, None),
                "U link": (loop.FORM_OWN, None), "U into S0": (loop.FORM_OWN, None), "U value": (loop.FORM_ACT, None)}

    def check(self, rec, at, exp):
        for k, (form, write) in exp.items():
            t = self.told(rec, at[k])
            self.assertEqual((t["form"], t["write"]), (form, write), k)

    def test_each_row_is_told_as_the_write_of_its_object_by_the_same_hand_and_no_other_row_is(self):
        rec, at = self.record()
        self.check(rec, at, self.expected(at))

    def test_the_owners_creating_write_of_a_thing_born_before_the_cut_holds_its_lines_wherever_they_stand_and_its_rows_hold_the_links_decide_reads(self):
        rec, at = self.record()
        w = rec.creating_write_at("T", at["T act"])
        self.assertEqual(w["lines"], sorted(at[k] for k in ("T other-word", "T value", "T act", "T placed", "T into S0")))          # a line before the act row counts: a thing's rows are its write's wherever they stand
        self.assertEqual((w["line"], w["actor"], w["op"], w["members"]), (at["T act"], "own", "CREATE-INFO", [at["T into S0"]]))
        self.assertEqual(w["rows"][0], {"action": "CREATE-INFO", "object": "T"})
        self.assertEqual([(r["action"], r["object"], r["target"].value) for r in w["rows"][1:]], [("CREATE-RELATIONSHIP", "T", "K")])          # the placement only: not the other-word link, not the value row, not a member row
        self.assertEqual(rec.own_links(w["rows"], at["T act"]), [("T", "K")])          # decide reads the rows
        for k in ("T other-word", "T value", "T placed", "T into S0"):
            self.assertEqual(self.told(rec, at[k])["rows"], w["rows"], k)
            self.assertEqual(self.told(rec, at[k])["operation"], "CREATE-INFO", k)
        self.assertIsNone(rec.creating_write_at("U", at["U link"]))          # no creating act of U after the cut: no write

    def test_a_scratch_record_with_no_cut_has_no_creating_write(self):
        rows, at = self.build()
        rows = [r for r in rows if r.get("object") != "recording-office"]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        self.assertIsNone(rec.cut)
        self.assertEqual(rec.act_of_write(at["T act"] - 1, self.store, self.listed)["form"], loop.FORM_ACT)
        self.assertIsNone(rec.creating_write_at("T", at["T act"] - 1))

    def test_a_birth_write_holds_a_member_row_into_a_set_by_condition_and_a_value_row_and_not_the_row_into_a_set_by_listing(self):
        rec, at = self.record()
        t = self.told(rec, at["T2 into S0"])
        self.assertEqual((t["form"], t["thing"], t["operation"], t["object"], t["write"], t["rows"]), (loop.FORM_LINK, "T2", "CREATE-INFO", "T2", at["T2 birth"], rec.write_of(at["T2 birth"])["rows"]))
        self.assertEqual(self.told(rec, at["T2 value"])["rows"], rec.write_of(at["T2 birth"])["rows"])          # a value row joins the lines, and its write's rows are the birth write's own
        self.assertEqual(self.told(rec, at["T2 into S1"])["form"], loop.FORM_OWN)

    def test_a_value_row_of_a_rule_is_a_row_of_its_write_in_the_lines_and_never_in_the_rows(self):
        r5 = TestFR1C5CEachRulesRowsAreOneWrite()
        rows, at = r5.build()
        cr = sc.CREATOR
        late = len(rows)          # the pad birth is the last row: the value rows go before it
        rows = rows[:-1] + [{"actor": cr, "action": "CREATE-RELATIONSHIP", "object": "W", "target": "A"}, {"actor": "ann", "action": "CREATE-RELATIONSHIP", "object": "W", "target": "A"}, rows[-1]]
        table, lines = sc.rs.encode(rows)
        rec = loop.Record(lines, table)
        mine, other = late, late + 1
        w = rec.rule_write("W")
        self.assertIn(mine, w["lines"])
        self.assertNotIn(other, w["lines"])          # another hand
        self.assertEqual(len(w["rows"]), len(r5.record()[0].rule_write("W")["rows"]))          # no value row in the rows
        t = rec.act_of_write(mine, (), ())
        self.assertEqual((t["form"], t["write"], t["thing"]), (loop.FORM_RULE, at["W draft"], "W"))
        self.assertEqual(rec.act_of_write(other, (), ())["form"], loop.FORM_ACT)
        self.assertEqual(len(rec.own_links(w["rows"], mine)), len(rec.own_links(r5.record()[0].rule_write("W")["rows"], mine)))

    def test_every_decision_the_telling_gives_is_read_by_the_checker_the_one_telling_two_readers(self):
        import inspect
        from tools.constitution import row_check as rc
        src = inspect.getsource(rc.region_acts)
        self.assertIn("told = lrec.act_of_write(n,", src)
        self.assertNotIn("write_told_of(n)", src)          # the checker reads no telling of its own
        self.assertIn("w = {\"rows\": told[\"rows\"]} if told is not None and told[\"rows\"] is not None else None", src)

    def planted(self, plant):
        with tempfile.TemporaryDirectory() as d:
            mod = mutated_loop(plant[0], plant[1], d)
            rec, at = self.record(lp=mod)
            return rec, at

    def test_plant_a_member_row_into_a_set_by_listing_told_as_following_its_member_is_red(self):
        rec, at = self.planted(self.PLANT_LISTED)
        self.assertEqual(self.told(rec, at["T2 into S1"])["form"], loop.FORM_LINK)          # taken in by the plant: the control below says it is an act of its own
        with self.assertRaises(AssertionError):
            self.check(rec, at, self.expected(at))
        rec, at = self.record()
        self.assertEqual(self.told(rec, at["T2 into S1"])["form"], loop.FORM_OWN)

    def test_plant_a_row_of_another_hand_taken_into_the_write_is_red(self):
        rec, at = self.planted(self.PLANT_ACTOR)
        self.assertEqual(self.told(rec, at["T alice link"])["form"], loop.FORM_LINK)
        with self.assertRaises(AssertionError):
            self.check(rec, at, self.expected(at))
        rec, at = self.record()
        self.assertEqual(self.told(rec, at["T alice link"])["form"], loop.FORM_OWN)

    def test_plant_a_value_row_placed_in_the_writes_rows_is_refused_by_own_links_and_red(self):
        rec, at = self.planted(self.PLANT_VALUE_ROWS)
        with self.assertRaises(ValueError):
            rec.own_links(rec.creating_write_at("T", at["T act"])["rows"], at["T act"])
        rec, at = self.record()
        rec.own_links(rec.creating_write_at("T", at["T act"])["rows"], at["T act"])

    def test_plant_one_expected_answer_flipped_is_red(self):
        rec, at = self.record()
        exp = self.expected(at)
        exp["T alice link"] = (loop.FORM_LINK, at["T act"])
        with self.assertRaises(AssertionError):
            self.check(rec, at, exp)


class TestSP4TheFourFilesOfGArePlacedByTheirClassAndNotMirrored(unittest.TestCase):
    """AWIG-SW6E PART SP-4 (lifecycle 2 alone; the marked lines of mtr [M1] to [M3]): the eleventh map (CELL-MAPPING-11.tsv) gives the four files of G a region of their own, with no kind and no mirror of path-a. Their place is the class of G's files, which the class rows of map 5 state.
    A2 PLANT (this module): a file of G mapped as a mirror of a root thing reads ALLOW for U's write and reds. A2's other half, the three acts EQUAL the file's REFUSE, is proved by the scenario run over the copy, not here: the side world roots every thing (build_record -> store_rows(places=True) -> birth_places), so this module cannot show it."""

    FOUR = ("L02.file-f-of-g", "L02.file-f", "L02.the-ledger-file-of-g", "L02.the-ledger-file")
    CLASSES_OF = {
        "L02.file-f-of-g": [("L02.files-of-g", "object"), ("L02.files-of-g", "target"), ("L02.files-of-g-minus-ledger", "object"), ("L02.files-of-g-minus-ledger", "target")],
        "L02.file-f": [("L02.files-of-g", "object"), ("L02.files-of-g", "target"), ("L02.files-of-g-minus-ledger", "object"), ("L02.files-of-g-minus-ledger", "target")],
        "L02.the-ledger-file-of-g": [("L02.files-of-g", "object"), ("L02.files-of-g", "target")],
        "L02.the-ledger-file": [("L02.files-of-g", "object"), ("L02.files-of-g", "target")],
    }

    @staticmethod
    def key_of(r):
        return (sc.scenario_of(r), r["step"])

    @classmethod
    def setUpClass(cls):
        cls.mapping = sc.overlay(*[read(p) for p in sc.map_paths()])
        cls.every, _bad = sc.read_acts()
        cls.side = read(sc.SIDE)
        cls.first_op = sc.first_declared_operation()

    def run_keys(self, mapping, keys):
        acts = [(row, a) for row, a in self.every if self.key_of(row) in keys]
        results, _apart, _r = sc.run_mapped(self.side, mapping, acts, self.first_op)
        return dict(((x["scenario"], x["step"]), x) for x in results)

    def test_the_eleventh_map_is_read_before_the_twelfth_and_states_each_file_with_no_kind_and_no_mirror(self):
        paths = sc.map_paths()
        self.assertEqual(os.path.basename(paths[-2]), "CELL-MAPPING-11.tsv")          # SC-7 RE-CUT, named old to new: was paths[-1]; the twelfth map (SC-7) is read last now
        rows = [r for r in sc.parse_map(read(paths[-2])) if r[0] == "thing"]          # SC-7 RE-CUT, named old to new: was paths[-1]
        self.assertEqual(sorted(r[3] for r in rows), sorted(self.FOUR))
        for r in rows:
            self.assertEqual(r[1], "L02", r)
            self.assertEqual(r[4], "-", r)          # no kind stated
            self.assertTrue(r[5].startswith("before step 1;"), r)
            self.assertNotIn("MIRROR", r[5], r)          # no mirror of a thing of c1

    def test_the_births_give_each_file_its_classes_of_gs_files_and_no_other_membership(self):
        c1 = sc.c1_for_tests()
        side0 = c1.parse_side(self.side)
        extra = sc.birth_rows(side0, self.mapping, self.first_op)
        for name in self.FOUR:
            self.assertIn(("thing", name, "object", "-", "-", 0), extra, name)
            self.assertIn(("thing", name, "target", "-", "-", 0), extra, name)
            members = sorted((e[1], e[2]) for e in extra if e[0] == "member" and e[3] == name)
            self.assertEqual(members, sorted(self.CLASSES_OF[name]), name)

    def test_the_control_step_6_still_reads_allow_and_equal(self):
        x = self.run_keys(self.mapping, {("L02", "6")})[("L02", "6")]
        self.assertEqual((x["file_verdict"], x["verdict"], x["same"]), ("ALLOW", "ALLOW", True))

    def test_plant_a2_a_file_of_g_mapped_as_a_mirror_of_a_root_thing_reads_allow_for_the_users_write_and_reds(self):
        planted = dict(self.mapping)
        planted[("thing", "L02", "file F")] = ["thing", "L02", "file F", "L02.file-f", "OBJ.path; TGT.path", "before step 1; MIRROR object=path-a target=path-a", "-"]
        x = self.run_keys(planted, {("L02", "7")})[("L02", "7")]
        self.assertEqual((x["verdict"], x["same"]), ("ALLOW", False))          # the mirror of path-a holds the file in the openness grant: the equality with the file's REFUSE is red


class TestSC7TheScenarioRunReadsTheStandingLifecycleFile(unittest.TestCase):
    """AWIG-SW6E PART SC-7 (archi's marked line :13297, [A1]; plan text SW6E-PSC-7): the scenario run reads the standing lifecycle file v0.7 (sha256 e3e8bc77...); the twelfth map (CELL-MAPPING-12.tsv, written by map12-generator.py in this folder) gives the class that a row of v0.7 states for an actor and the cells of the steps whose v0.7 cells differ from v0.4 or that v0.7 adds; UNCLASSED stands only where no row states a class.
    PLANT A (the run pointed back at v0.4): its rows and maps 1 to 11 decide the base's 210 acts, and v0.4's act 14.1 is absent from v0.7. PLANT B (a row's actor_class removed): the generator, run on the planted file, writes no class row for the actor, and the actor stays UNCLASSED."""

    V04 = os.path.join(sc.METHOD, "AWIG-LIFECYCLE-SCENARIOS-v0.4-2026-11-08.tsv")
    V04_SHA = "5616d5125f9940ef0135bb232b901857a207a14427fa401070a8f0d496dc5748"
    V07_SHA = "e3e8bc7774958cc724fb0d421b4eea57a72bec29464c6cbf289d9ba84f561d2e"

    @staticmethod
    def layer_and_generator():
        d = sc.evidence_dir()
        return os.path.join(d, "CELL-MAPPING-12.tsv"), os.path.join(d, "map12-generator.py")

    @staticmethod
    def decided(maps, row):
        """The run decides an act as act_from_map does: its map row is MAPPED and states no outside value on a check's axis (such an act waits for the form, WAITS-FOR-THE-FORM, and is listed apart)."""
        r = maps.get(("act", sc.scenario_of(row), row["step"]))
        if r is None or r[4].split("(")[0] != sc.MAPPED:
            return False
        outside = dict((a, v) for a, v in sc.parse_packed(r[3])[1].items() if a not in sc.left_axes())
        return not any(sc.stated_check(a) for a in outside)

    def test_the_run_reads_v07_and_the_twelfth_map_is_read_last(self):
        self.assertTrue(os.path.basename(sc.LIFECYCLE).startswith("AWIG-LIFECYCLE-SCENARIOS-v0.7-2026-12-05"))
        self.assertEqual(sha(sc.LIFECYCLE), self.V07_SHA)
        self.assertEqual(sha(self.V04), self.V04_SHA)
        paths = sc.map_paths()
        self.assertEqual(len(paths), 12)
        self.assertEqual(os.path.basename(paths[-1]), "CELL-MAPPING-12.tsv")
        self.assertTrue(os.path.exists(paths[-1]))

    def test_the_layer_is_the_generators_output_byte_for_byte(self):
        layer, gen = self.layer_and_generator()
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "CELL-MAPPING-12.tsv")
            subprocess.run([sys.executable, "-I", "-B", gen, "--out", out], check=True, capture_output=True)
            self.assertEqual(read(out), read(layer))

    def test_the_twelfth_map_states_one_actor_class_and_the_cells_of_the_changed_and_new_steps(self):
        rows = sc.parse_map(read(self.layer_and_generator()[0]))
        self.assertEqual(sorted((r[1], r[2]) for r in rows if r[0] == "act"), sorted([
            ("L03", "12"), ("L03", "17"), ("L03", "18"), ("L03", "19"), ("L07", "6"), ("L07", "7"), ("L10", "1"), ("L10", "1.1"), ("L10", "1.2"),
            ("L10", "4"), ("L10", "4.1"), ("L12", "6"), ("L14", "6.1")]))
        self.assertEqual([(r[1], r[2], r[3], r[4]) for r in rows if r[0] == "actor"], [("L02", "user U", "L02.user-u", "human")])
        self.assertEqual([(r[1], r[2], r[3], r[4], r[5]) for r in rows if r[0] == "class"], [("L02", "user U (any class)", "L02.user-u@any", "actor", "L02.user-u")])
        self.assertEqual(sorted(r[2] for r in rows if r[0] == "thing"), ["file F's second name", "the engine", "view V3", "view V4"])          # SC-7: the second name of file F is born on the target axis too (step 17)

    def test_unclassed_stands_only_where_no_row_of_the_standing_file_states_a_class(self):
        stated = set()
        for row in sc.read_scenario_file(sc.LIFECYCLE):
            if row["operation"] == "CREATE-ACTOR" and row["details"].startswith("actor_class "):
                stated.add((sc.scenario_of(row), row["object"]))
        self.assertEqual(stated, {("L02", "user U")})
        m = sc.overlay(*[read(p) for p in sc.map_paths()])
        for key, r in m.items():
            if key[0] == "actor" and r[4].split(";")[0] == sc.UNCLASSED:
                self.assertNotIn((key[1], key[2]), stated, key)
        self.assertEqual(m[("actor", "L02", "user U")][4], "human")

    def test_the_standing_file_over_the_twelve_maps_decides_213_acts(self):
        maps = sc.overlay(*[read(p) for p in sc.map_paths()])
        acts, _bad = sc.read_acts()
        self.assertEqual(sum(1 for row, _a in acts if self.decided(maps, row)), 213)

    def test_plant_a_the_run_pointed_back_at_v04_reads_the_old_rows_and_decides_the_base_figure(self):
        maps = sc.overlay(*[read(p) for p in sc.map_paths()[:11]])
        acts, _bad = sc.read_acts(paths=(self.V04, sc.MUST_NOT, sc.MORE))
        self.assertEqual(sum(1 for row, _a in acts if self.decided(maps, row)), 210)          # the base's figure: 210 DECIDED acts (the copy run over the base, SECOND-RUN.txt)
        self.assertIn(("L14", "14.1"), [(sc.scenario_of(row), row["step"]) for row, _a in acts])          # v0.4's act, which the standing file renumbers as 6.1
        acts07, _bad = sc.read_acts()
        self.assertNotIn(("L14", "14.1"), [(sc.scenario_of(row), row["step"]) for row, _a in acts07])

    def test_plant_b_a_rows_actor_class_removed_makes_its_actor_unclassed_again(self):
        layer, gen = self.layer_and_generator()
        text = read(sc.LIFECYCLE)
        anchor = "\tactor_class human\t"
        self.assertEqual(text.count(anchor), 1)
        with tempfile.TemporaryDirectory() as td:
            lifecycle = os.path.join(td, "lifecycle.tsv")
            with open(lifecycle, "w", encoding="utf-8") as fh:
                fh.write(text.replace(anchor, "\t-\t"))          # PLANT B: the details cell of lifecycle 2 step 1 no longer states a class
            out = os.path.join(td, "CELL-MAPPING-12.tsv")
            subprocess.run([sys.executable, "-I", "-B", gen, "--lifecycle", lifecycle, "--out", out], check=True, capture_output=True)
            self.assertEqual([r for r in sc.parse_map(read(out)) if r[0] in ("actor", "class")], [])
            m = sc.overlay(*([read(p) for p in sc.map_paths()[:-1]] + [read(out)]))
            self.assertEqual(m[("actor", "L02", "user U")][4], "UNCLASSED")


if __name__ == "__main__":
    unittest.main()
