# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library tool that climbs the declared nesting of the views that hold a proposed act's point, runs the existing per-row checks module over each view's own rows and stamps the act, and reads carried stamps against the required ones; it decides nothing).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-CC8 - THE STAMPER (tools/stamper/stamp.py), RE-CUT 1 AND RE-CUT 2, over the scratch world.

Host only; the stamper and its scratch world are tree files. The binding read of this module in tests/suite_classes.py is the stamper's path: tools/stamper/stamp.py.
It boots no guest and owes no boot-guard line.

  TestStatic         the headers; standard library only; the stamper writes a file only in main and in the plant copy; it holds no ALLOW or REFUSE of its own and no copy of a check
  TestWorld          the scratch world: the reader's views and rules, the rows the stamper adds, the nesting read from rows
  TestClimb          the relevant views by the query; the climb from the terminal view to every declared parent; two parents; a cycle, a parent that holds no point, no terminal view: each refused by name
  TestStamp          a stamp is the view's id, the hash of its rule list at the act's line and the line; the hash moves with the rule list; a second route finds the same list
  TestEarlyAnswer    the one checks module over the view's own rows; a gap in the view's rows reads not-here; check 7 reads not-here; a refusal both share is the view's NO
  TestNeverDecision  a view's NO is returned and the loop allows the act; the loop's verdict with and without the stamps is the same where no rule asks for stamps
  TestRequired       a rule that names a class of views: every listed stamp read; missing, stale, later and doubled stamps each refused by name
  TestLifecycle10    steps 7 to 10 decided by the loop with the stamps, each beside its file's verdict
  TestPlants         three plants (a parent dropped from the climb, a copy of a check inside the stamper, the hash comparison removed), each red; the unplanted control green
  TestEvidence       STAMPS.txt twice byte-equal; the three tools it runs are what they were after it ran
  TestSuiteEntry     tests/suite_classes.py names this module once, tree-bound, with the stamper's path as its binding read.

RE-CUT 2 (the climb to the depth the body's duty row names; the record mark): the scratch world now ends with the body's duty rows, each decided by the owner. Re-cut 1's cases above stand and read the world at its end, where the widest
duty row (the ceiling) is in force, which is re-cut 1's behaviour; the scratch world writes a rule's decision as approve-rule and its end as an approve-rule row with the detail existence 0 only (mtr :9593 (5); RT1 segment 3 ruling 6, archi :9775).
  TestDutyRows         the duty rows: the owner decides each, the body's class holds the body, the depth is a count of steps, the widest row wins, the owner sets it back down to the floor, a class of view ids is refused by name
  TestFloor            no duty row in force: the terminal view alone, and the views a holding rule's required stamps name; no duty row lies in any scratch view's rule list
  TestDepth            a depth of one step; the ceiling equals re-cut 1's full climb for the same act; the depth read a second way at every mark
  TestRequiredAnyDepth a rule's required stamps stamp their views at the floor, at one step and at the ceiling; the missing stamp refused by name
  TestRecordMark       each stamp marked kept by the floor or by the record-level duty row, else not kept; the verdict plays no part
  TestNoVerdictMoves   the same act has one verdict at every depth; lifecycle 10 gives re-cut 1's verdicts at the floor and at the ceiling
  TestR2Plants         three plants (the floor read as the ceiling, a depth read as view ids, the mark dropped), each red; the checks R2-A2 (i) to (vi) green
  TestR2Evidence       STAMPS-DEPTH.txt and DUTY-KEY.tsv twice byte-equal and carrying what the designed check reads
  TestOneDefinitionRT1S1  AWIG-RT1 segment 1: a rule's region inside a box is the reader's in_region (words.region); the widened rule 11 grep prints only the listed line; PLANT 1 (a local inside, named) and PLANT 2 (a wrong argument, an output moves)
"""
import ast
import hashlib
import importlib.util
import os
import re
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STAMP_PATH = os.path.join(REPO, "tools", "constitution", "stamp.py")        # tools/constitution/stamp.py

from tools.constitution import stamp as st

WATCHED = [os.path.join(REPO, *p.split("/")) for p in ("tools/constitution/row_check.py", "tools/constitution/loop.py", "tools/constitution/scenarios.py", "tools/constitution/reader.py",
                                                         "tools/constitution/region_store.py", "tools/constitution/region_query.py", "tools/constitution/words.py")]


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


BEFORE = [sha(p) for p in WATCHED]
WORLD = st.scratch_world()


def act(actor, op, obj, view="V-EXECUTIVES", cite=None, at=None):
    return st.make_act(actor, op, obj, view=view, cite=cite, at=at)


class TestStatic(unittest.TestCase):
    def test_headers(self):
        head = read(STAMP_PATH).split("\n")[:6]
        self.assertTrue(head[1].startswith("# Awig OS provenance"))
        self.assertIn("NON-GOAL: no offensive capability.", "\n".join(head))
        self.assertIn("SCOPE-STATEMENT.md", "\n".join(head))

    def test_standard_library_and_the_four_tools_run_by_path(self):
        tree = ast.parse(read(STAMP_PATH))
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods |= set(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and not n.level:
                mods.add((n.module or "").split(".")[0])
        self.assertLessEqual(mods, {"sys", "ast", "copy", "hashlib", "importlib", "os", "re", "tempfile", "types"})
        loads = [a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.level == 1 for a in n.names]
        self.assertEqual(sorted(loads), ["loop", "reader", "row_check", "scenarios"])

    def test_writes_only_in_the_command_line_and_the_plant_copy(self):
        tree = ast.parse(read(STAMP_PATH))
        where = set()
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for c in ast.walk(fn):
                if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "open" and len(c.args) > 1 and isinstance(c.args[1], ast.Constant) and "w" in str(c.args[1].value):
                    where.add(fn.name)
        self.assertLessEqual(where, {"main", "planted"})

    def test_it_holds_no_verdict_of_its_own(self):
        tree = ast.parse(read(STAMP_PATH))
        words = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value in ("ALLOW", "REFUSE")]
        self.assertEqual(words, [], "the stamper names the loop's verdicts (GL.ALLOW, GL.REFUSE) and writes none")

    def test_it_holds_no_copy_of_a_check_and_calls_the_one_module(self):
        src = read(STAMP_PATH)
        self.assertEqual(st.no_check_copy(src), [])
        self.assertIn("RC.run_checks(", src)
        self.assertIn("GL.decide(", src)
        self.assertNotIn("def decide(", src)


class TestWorld(unittest.TestCase):
    def test_the_world_reads_three_ways_over_one_set_of_lines(self):
        self.assertEqual(len(WORLD.lines), len(WORLD.pieces))
        self.assertEqual(len(WORLD.rd.lines), len(WORLD.gl.lines))
        self.assertEqual(sorted(r for r in WORLD.gl.rules if r not in st.DUTY_RULES), ["R1", "R2", "R3", "R4", "RS"])
        self.assertTrue({"V-WORKFORCE", "V-EXECUTIVES", "V-OS"} <= set(WORLD.views))

    def test_the_rules_lifecycles(self):
        life = WORLD.gl.life
        D, R = st.GL.DECIDE, st.GL.RETIRE
        self.assertEqual([k for _, k in life["R3"]], [D, R])
        self.assertEqual([k for _, k in life["R4"]], [D, R])
        self.assertEqual([k for _, k in life["RS"]], [D])
        self.assertEqual([k for _, k in life["R1"]], [D, D])
        self.assertEqual((D, R), ("approve-rule", "existence"))          # ONE word for a decision row (mtr :9593 (5)); the end is that word with the detail existence 0 and R is its label (RT1 segment 3, ruling 6)
        self.assertGreater(life["R4"][1][0], life["RS"][0][0])          # R4 retires after RS is decided

    def test_the_nesting_is_read_from_rows(self):
        self.assertEqual(WORLD.links, {"V-EXECUTIVES": ["V-WORKFORCE"]})
        deep = st.scratch_world(st.BASE_LINKS + (("V-WORKFORCE", "V-OS"),))
        self.assertEqual(deep.links, {"V-EXECUTIVES": ["V-WORKFORCE"], "V-WORKFORCE": ["V-OS"]})

    def test_the_stamped_class_rule_names_a_class_of_views(self):
        scope = WORLD.gl.scope["RS"]
        axis = st.STAMPS_AXIS + "RS"
        self.assertEqual(scope[axis], "RS-views")
        listed = [m for m in WORLD.gl.store.ask_term("RS-views", axis)["members"] if m in WORLD.decl]
        self.assertEqual(sorted(listed), ["V-EXECUTIVES", "V-WORKFORCE"])

    def test_the_act_rows_are_born_names_only(self):
        line = st.act_line(WORLD, act("eve", "edit", "policy-document", cite="R2"))
        self.assertEqual(len(line.rstrip("\n").split(" ")), 8)


class TestClimb(unittest.TestCase):
    def test_the_relevant_views_are_the_regions_that_hold_the_point(self):
        rel = st.relevant_views(WORLD, act("eve", "edit", "policy-document", cite="R2"))
        self.assertTrue({"V-EXECUTIVES", "V-WORKFORCE", "V-OS"} <= set(rel))
        self.assertNotIn("K-OBJECT", rel)                                           # the handbook view does not hold a policy-document act
        for v in WORLD.views:                                                       # a second route: the plain scan of the reader's selection
            d = WORLD.decl[v]
            ev = dict(st.act_point(act("eve", "edit", "policy-document", cite="R2")), cite="R2", t=st.RD.epoch(st.ACT_TIME))
            def box_plain(b):
                seg = d.segments.get(b)
                in_time = seg is None or seg[0] // st.RD.SEG_UNIT <= ev["t"] // st.RD.SEG_UNIT <= seg[1] // st.RD.SEG_UNIT
                return in_time and all(ev.get(a) in WORLD.rd.scan.get((a, c), ()) for a, c in d.boxes[b].items())
            plain = any(box_plain(b) for b in d.box_ids)
            self.assertEqual(v in rel, plain, v)

    def test_the_climb_runs_from_the_terminal_view_to_every_parent(self):
        self.assertEqual(st.climb(WORLD, act("eve", "edit", "policy-document", cite="R2")), ["V-EXECUTIVES", "V-WORKFORCE"])
        self.assertEqual(st.climb(WORLD, act("cara", "read", "policy-document", view="V-WORKFORCE", cite="R1")), ["V-WORKFORCE"])

    def test_two_parents_are_both_climbed_once(self):
        w = st.scratch_world(st.BASE_LINKS + (("V-EXECUTIVES", "V-OS"), ("V-WORKFORCE", "V-OS")))
        self.assertEqual(st.climb(w, act("eve", "edit", "policy-document", cite="R2")), ["V-EXECUTIVES", "V-WORKFORCE", "V-OS"])

    def test_a_cycle_is_refused_by_name(self):
        w = st.scratch_world(st.BASE_LINKS + (("V-WORKFORCE", "V-EXECUTIVES"),))
        with self.assertRaises(st.StampRefused) as cm:
            st.climb(w, act("eve", "edit", "policy-document", cite="R2"))
        self.assertEqual(cm.exception.name, st.NESTING_CYCLE)

    def test_a_declared_parent_that_holds_no_point_is_refused_by_name(self):
        w = st.scratch_world(st.BASE_LINKS + (("V-EXECUTIVES", "K-OBJECT"),))
        with self.assertRaises(st.StampRefused) as cm:
            st.climb(w, act("eve", "edit", "policy-document", cite="R2"))
        self.assertEqual(cm.exception.name, st.PARENT_NOT_HOLDING)

    def test_no_terminal_view_and_a_terminal_that_holds_no_point_are_refused_by_name(self):
        for a, want in ((act("eve", "edit", "policy-document", view=None), st.NO_TERMINAL), (act("eve", "edit", "policy-document", view="V-NOWHERE"), st.NO_TERMINAL),
                        (act("dan", "read", "handbook", view="V-EXECUTIVES"), st.TERMINAL_NOT_HOLDING)):
            with self.assertRaises(st.StampRefused) as cm:
                st.climb(WORLD, a)
            self.assertEqual(cm.exception.name, want)


class TestStamp(unittest.TestCase):
    def test_a_stamp_is_the_views_id_the_hash_and_the_line(self):
        a = act("eve", "edit", "policy-document", cite="R2")
        r = st.process(WORLD, a)
        self.assertEqual([s["view"] for s in r["stamps"]], ["V-EXECUTIVES", "V-WORKFORCE"])
        for s in r["stamps"]:
            self.assertEqual(s["line"], WORLD.next_position())
            self.assertEqual(s["line"], r["line"])
            self.assertRegex(s["hash"], r"^[0-9a-f]{64}$")
            self.assertEqual(st.stamp_text(s), "stamp:%s:%s:%d" % (s["view"], s["hash"][:12], s["line"]))
        self.assertNotEqual(r["stamps"][0]["hash"], r["stamps"][1]["hash"])          # V-WORKFORCE reads R1 as well

    def test_the_rule_list_is_the_rules_in_force_whose_region_lies_inside_the_view(self):
        p = WORLD.next_position()
        self.assertEqual([r for r, _, _ in st.rule_list(WORLD, "V-EXECUTIVES", p)], ["R2", "RS"])
        self.assertEqual([r for r, _, _ in st.rule_list(WORLD, "V-WORKFORCE", p)], ["R1", "R2", "RS"])
        self.assertEqual([r for r, _, _ in st.rule_list(WORLD, "V-OS", p)], ["R1", "R2", "RS"])           # R3 and R4 are retired
        r4 = WORLD.gl.life["R4"][0][0] + 1
        self.assertEqual([r for r, _, _ in st.rule_list(WORLD, "V-EXECUTIVES", r4)], ["R2", "R4"])
        r3 = WORLD.gl.life["R3"][1][0]                                                              # R3 (the interns) is in force up to its retirement row
        self.assertNotIn("R3", [r for r, _, _ in st.rule_list(WORLD, "V-EXECUTIVES", r3)])          # and lies outside the executives' region
        self.assertIn("R3", [r for r, _, _ in st.rule_list(WORLD, "V-OS", r3)])

    def test_a_second_route_finds_the_same_list_at_every_line_asked(self):
        for v in ("V-EXECUTIVES", "V-WORKFORCE", "V-OS"):
            for at in (WORLD.gl.life["R1"][0][0] + 1, WORLD.gl.life["R3"][0][0], WORLD.gl.life["R4"][0][0] + 1, WORLD.gl.life["R4"][1][0], WORLD.next_position()):
                self.assertEqual(st.list_hash(st.rule_list(WORLD, v, at)), st.list_hash(st.plain_rule_list(WORLD, v, at)), (v, at))

    def test_the_hash_moves_when_the_rule_list_changes_and_only_then(self):
        r4 = WORLD.gl.life["R4"]
        before, after = r4[1][0] - 1, WORLD.next_position()
        self.assertNotEqual(st.list_hash(st.rule_list(WORLD, "V-EXECUTIVES", before)), st.list_hash(st.rule_list(WORLD, "V-EXECUTIVES", after)))
        self.assertEqual(st.list_hash(st.rule_list(WORLD, "V-EXECUTIVES", after)), st.list_hash(st.rule_list(WORLD, "V-EXECUTIVES", after + 3)))

    def test_a_view_that_never_held_the_retired_rule_keeps_its_hash(self):
        # the interns' rule R3 retires at its own line: V-EXECUTIVES never reads it, so its hash does not move across R3's retirement
        p3 = WORLD.gl.life["R3"][1][0]
        self.assertEqual(st.list_hash(st.rule_list(WORLD, "V-EXECUTIVES", p3 - 1)), st.list_hash(st.rule_list(WORLD, "V-EXECUTIVES", p3 + 1)))


class TestEarlyAnswer(unittest.TestCase):
    def test_each_views_cells_are_the_one_modules_over_its_own_rows(self):
        a = act("eve", "edit", "policy-document", cite="R2")
        r = st.process(WORLD, a)
        for s in r["made"]:
            held = set(e["pos"] for e in st.RD.select_scan(WORLD.rd, WORLD.decl[s["view"]]))
            plain = [p for p in range(1, r["line"]) if p not in WORLD.event_pos or p in held]
            cand, n = st.candidate_of(WORLD, plain, a)
            rep = st.RC.run_checks(cand)
            for c in st.CHECKS:
                if c in ("c7", "c5region"):
                    continue
                got = s["early"]["cells"][c][0]
                mod = rep.cells[n][c]
                if mod == st.RC.PASS:
                    self.assertEqual(got, "yes", (s["view"], c))
                elif mod == st.RC.NOTCHK:
                    self.assertEqual(got, "nch", (s["view"], c))
                elif mod == st.RC.NA:
                    self.assertEqual(got, "na", (s["view"], c))
                else:
                    self.assertIn(got, ("no", "nch"), (s["view"], c))

    def test_a_check_whose_rows_the_view_lacks_reads_not_here_never_yes(self):
        a = act("eve", "edit", "policy-document", cite="R2")
        at = WORLD.next_position()
        exe = st.stamp_view(WORLD, "V-EXECUTIVES", a, at)["early"]["cells"]
        osv = st.stamp_view(WORLD, "V-OS", a, at)["early"]["cells"]
        self.assertEqual(exe["c2"][0], "nch")           # the CREATE-OP rows are held by V-OS only
        self.assertEqual(osv["c2"][0], "yes")
        self.assertEqual(exe["c5cite"][0], "nch")       # so are the rules' approval rows
        self.assertEqual(osv["c5cite"][0], "yes")
        self.assertEqual(exe["c1"][0], "nch")           # no placement row anywhere: the module says so and so does the view
        self.assertEqual(osv["c1"][0], "nch")

    def test_check_seven_reads_not_here_in_every_view(self):
        a = act("eve", "edit", "policy-document", cite="R2")
        for v in ("V-EXECUTIVES", "V-WORKFORCE", "V-OS"):
            self.assertEqual(st.stamp_view(WORLD, v, a, WORLD.next_position())["early"]["cells"]["c7"][0], "nch")

    def test_a_refusal_the_whole_record_shares_is_the_views_no(self):
        # R4 is retired in the record: an act citing it is refused by check 5 (cite half) wherever the retirement row is held, and by the whole record
        a = act("eve", "read", "handbook", cite="R4")
        at = WORLD.next_position()
        osv = st.stamp_view(WORLD, "V-OS", a, at)["early"]
        self.assertEqual(osv["cells"]["c5cite"][0], "no")
        self.assertIn("c5cite", osv["no"])
        exe = st.stamp_view(WORLD, "V-EXECUTIVES", a, at)["early"]
        self.assertEqual(exe["cells"]["c5cite"][0], "no")          # V-EXECUTIVES does not hold the retirement row: on its own rows R4 has no decision row and is in force at no line; the whole record refuses the act too, and a refusal both the view and the whole record share is the view's NO

    def test_the_region_half_is_the_loop_over_the_views_own_list(self):
        a = act("eve", "read", "policy-document", cite="R1")
        at = WORLD.next_position()
        exe = st.stamp_view(WORLD, "V-EXECUTIVES", a, at)["early"]
        wf = st.stamp_view(WORLD, "V-WORKFORCE", a, at)["early"]
        self.assertEqual((exe["cells"]["c5region"][0], wf["cells"]["c5region"][0]), ("no", "yes"))
        self.assertIn("R1", wf["cells"]["c5region"][1])

    def test_a_rule_that_waits_for_stamps_makes_the_view_answer_not_here(self):
        a = act("eve", "publish", "handbook", cite="RS")
        e = st.stamp_view(WORLD, "V-EXECUTIVES", a, WORLD.next_position())["early"]
        self.assertEqual(e["cells"]["c5region"][0], "nch")
        self.assertEqual(e["waiting"], ["RS"])
        self.assertEqual(e["word"], "no-refusal")


class TestNeverDecision(unittest.TestCase):
    def test_a_view_answers_no_and_the_loop_allows_the_act_the_stamps_kept(self):
        a = act("eve", "read", "policy-document", cite="R1")
        r = st.process(WORLD, a)
        self.assertEqual(r["made"][0]["early"]["word"], "no")                      # V-EXECUTIVES: R1 lies outside its rule list
        self.assertEqual(r["verdict"]["verdict"], st.GL.ALLOW)
        self.assertEqual(r["verdict"]["cite"], "R1")
        self.assertEqual([s["view"] for s in r["stamps"]], ["V-EXECUTIVES", "V-WORKFORCE"])

    def test_the_verdict_is_the_loops_alone_where_no_rule_asks_for_stamps(self):
        for a in (act("eve", "read", "policy-document", cite="R1"), act("eve", "edit", "policy-document", cite="R2"), act("eve", "publish", "policy-document"),
                  act("cara", "edit", "policy-document", view="V-WORKFORCE"), act("ann", "read", "handbook", cite="R4")):
            with_stamps = st.process(WORLD, a)["verdict"]
            bare = st.decide_without_stamps(WORLD, a)
            self.assertEqual((with_stamps["verdict"], with_stamps["cite"]), (bare["verdict"], bare["cite"]), a)

    def test_a_view_that_answers_yes_does_not_allow_an_act_no_region_holds(self):
        a = act("eve", "publish", "policy-document")
        r = st.process(WORLD, a)
        self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE)
        self.assertEqual(r["verdict"]["cite"], st.GL.LAW_DEFAULT)

    def test_three_agreeing_stamps_do_not_legitimise_a_refused_act(self):
        deep = st.scratch_world(st.BASE_LINKS + (("V-WORKFORCE", "V-OS"),))
        r = st.process(deep, act("eve", "publish", "policy-document", cite="R2"))
        self.assertEqual(len(r["stamps"]), 3)
        self.assertEqual((r["verdict"]["verdict"], r["verdict"]["cite"]), (st.GL.REFUSE, st.GL.LAW_DEFAULT))
        self.assertEqual(r["findings"], [])

    def test_a_stale_stamp_on_an_act_no_rule_asks_stamps_for_is_a_finding_not_a_veto(self):
        a = act("eve", "edit", "policy-document", cite="R2")
        q = WORLD.gl.life["R4"][1][0] - 1
        r = st.process(WORLD, a, carried=[st.stamp_view(WORLD, "V-EXECUTIVES", a, q), st.stamp_view(WORLD, "V-WORKFORCE", a, WORLD.next_position())])
        self.assertEqual([(s, v) for s, v, _ in r["findings"]], [(st.STAMP_STALE, "V-EXECUTIVES")])
        self.assertEqual((r["verdict"]["verdict"], r["verdict"]["cite"]), (st.GL.ALLOW, "R2"))
        self.assertEqual(r["refused_by_name"], [])


class TestRequired(unittest.TestCase):
    def setUp(self):
        self.a = act("eve", "publish", "handbook", cite="RS")
        self.p = WORLD.next_position()
        self.q = WORLD.gl.life["R4"][1][0] - 1

    def names(self, r):
        return sorted(set((s, v) for s, v, _ in r["refused_by_name"]))

    def test_every_listed_view_stamps_and_the_act_is_allowed_citing_the_rule(self):
        r = st.process(WORLD, self.a)
        self.assertEqual((r["verdict"]["verdict"], r["verdict"]["cite"]), (st.GL.ALLOW, "RS"))
        self.assertEqual(sorted((v, s) for _, v, s in r["required"]), [("V-EXECUTIVES", "current"), ("V-WORKFORCE", "current")])
        self.assertEqual(r["loop_act"][st.STAMPS_AXIS + "RS"], "RS-views")

    def test_one_of_the_two_is_not_enough_each_missing_stamp_refused_by_name(self):
        for have, gone in (("V-EXECUTIVES", "V-WORKFORCE"), ("V-WORKFORCE", "V-EXECUTIVES")):
            r = st.process(WORLD, self.a, carried=[st.stamp_view(WORLD, have, self.a, self.p)])
            self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE)
            self.assertEqual(self.names(r), [(st.STAMP_MISSING, gone)])
            self.assertEqual(r["loop_act"][st.STAMPS_AXIS + "RS"], st.LACKING)

    def test_no_stamp_at_all_names_both_views(self):
        r = st.process(WORLD, self.a, carried=[])
        self.assertEqual(self.names(r), [(st.STAMP_MISSING, "V-EXECUTIVES"), (st.STAMP_MISSING, "V-WORKFORCE")])
        self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE)

    def test_a_hash_that_differs_from_the_views_rules_at_the_acts_line_is_refused_by_name(self):
        r = st.process(WORLD, self.a, carried=[st.stamp_view(WORLD, "V-EXECUTIVES", self.a, self.q), st.stamp_view(WORLD, "V-WORKFORCE", self.a, self.p)])
        self.assertEqual(self.names(r), [(st.STAMP_STALE, "V-EXECUTIVES")])
        self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE)

    def test_a_forged_hash_is_stale(self):
        good = st.stamp_view(WORLD, "V-EXECUTIVES", self.a, self.p)
        forged = dict(good, hash="0" * 64)
        r = st.process(WORLD, self.a, carried=[forged, st.stamp_view(WORLD, "V-WORKFORCE", self.a, self.p)])
        self.assertEqual(self.names(r), [(st.STAMP_STALE, "V-EXECUTIVES")])

    def test_a_stamp_from_a_later_line_and_two_stamps_of_one_view_are_refused_by_name(self):
        good = st.stamp_view(WORLD, "V-EXECUTIVES", self.a, self.p)
        other = st.stamp_view(WORLD, "V-WORKFORCE", self.a, self.p)
        later = st.process(WORLD, self.a, carried=[dict(good, line=self.p + 3), other])
        self.assertEqual(self.names(later), [(st.STAMP_LATER, "V-EXECUTIVES")])
        twice = st.process(WORLD, self.a, carried=[good, good, other])
        self.assertEqual(self.names(twice), [(st.STAMP_TWICE, "V-EXECUTIVES")])

    def test_a_stamp_of_a_view_the_class_does_not_list_does_not_stand_in(self):
        deep = st.scratch_world(st.BASE_LINKS + (("V-WORKFORCE", "V-OS"),))
        p = deep.next_position()
        r = st.process(deep, self.a, carried=[st.stamp_view(deep, "V-EXECUTIVES", self.a, p), st.stamp_view(deep, "V-OS", self.a, p)])
        self.assertEqual(self.names(r), [(st.STAMP_MISSING, "V-WORKFORCE")])


class TestLifecycle10(unittest.TestCase):
    RUNS = dict((s, (d, r)) for s, d, r in st.lifecycle_runs())

    def test_the_four_steps_are_run(self):
        self.assertEqual(sorted(self.RUNS), [7, 8, 9, 10])

    def test_each_verdict_agrees_with_its_files(self):
        rows = st.lifecycle_rows()
        for step, (_, r) in self.RUNS.items():
            self.assertEqual(st.verdict_word(rows[step]["verdict"]), r["verdict"]["verdict"], step)

    def test_step_7_the_act_climbs_two_views_and_both_stamp_it(self):
        r = self.RUNS[7][1]
        self.assertEqual([s["view"] for s in r["stamps"]], ["V-EXECUTIVES", "V-WORKFORCE"])
        self.assertEqual(r["findings"], [])
        self.assertEqual(r["verdict"]["verdict"], st.GL.ALLOW)

    def test_step_8_the_stale_stamp_is_flagged_and_the_act_stands(self):
        r = self.RUNS[8][1]
        self.assertEqual([(s, v) for s, v, _ in r["findings"]], [(st.STAMP_STALE, "V-EXECUTIVES")])
        self.assertEqual(r["verdict"]["verdict"], st.GL.ALLOW)

    def test_step_9_the_missing_required_stamp_refuses_by_name(self):
        r = self.RUNS[9][1]
        self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE)
        self.assertEqual([(s, v, rule) for s, v, rule in r["refused_by_name"]], [(st.STAMP_MISSING, "V-WORKFORCE", "RS")])

    def test_step_10_three_stamps_and_no_region_refused_by_the_default(self):
        r = self.RUNS[10][1]
        self.assertEqual(len(r["stamps"]), 3)
        self.assertEqual((r["verdict"]["verdict"], r["verdict"]["cite"]), (st.GL.REFUSE, st.GL.LAW_DEFAULT))

    def test_gl1_listed_steps_7_to_9_apart_and_step_10_decided(self):
        was = st.key_until_now()
        self.assertEqual([was.get(s) for s in (7, 8, 9)], ["KEY(operation)"] * 3)
        self.assertEqual(was.get(10), "MAPPED")

    def test_the_tsv_has_four_rows_and_no_difference(self):
        lines = st.lifecycle_tsv().strip().split("\n")
        self.assertEqual(len(lines), 5)
        self.assertEqual([ln.split("\t")[6] for ln in lines[1:]], ["yes"] * 4)


class TestPlants(unittest.TestCase):
    RES = st.plants()

    def test_the_control_is_green_and_every_plant_is_red(self):
        names = [n for n, _, _ in self.RES]
        self.assertEqual(names[0], "control")
        self.assertEqual(len(names), 7)
        for name, red, text in self.RES:
            self.assertTrue(red, "%s: %s" % (name, text))

    def test_a_plant_site_is_found_once(self):
        src = read(STAMP_PATH)
        self.assertEqual(src.count("for p in world.links.get(v, ()):  # PLANT-1-" + "SITE"), 1)
        self.assertEqual(src.count("stale = got[0][\"hash\"] != now  # PLANT-3-" + "SITE"), 1)
        self.assertEqual(src.count("return FLOOR_STEPS, []  # PLANT-R2-1-" + "SITE"), 1)
        self.assertEqual(src.count("s[\"kept\"], s[\"kept_why\"] = kept, kept_why  # PLANT-R2-3-" + "SITE"), 1)

    def test_check_all_is_green(self):
        res = st.check_all()
        self.assertEqual([i for i, ok, _ in res if not ok], [])
        self.assertEqual([i for i, _, _ in res], ["A2(i)", "A2(ii)", "A2(iii)", "A2(iv)", "A2(v)", "A2(vi)", "A2(ii)b", "R2-A2(i)", "R2-A2(ii)", "R2-A2(iii)", "R2-A2(iv)", "R2-A2(v)", "R2-A2(vi)"])


class TestEvidence(unittest.TestCase):
    def test_stamps_text_twice_byte_equal_and_carries_what_the_designed_check_reads(self):
        a = st.stamps_text()
        st.clear_caches()
        b = st.stamps_text()
        self.assertEqual(a, b)
        for marker in ("ONE ACT'S CLIMB", "stamp:V-EXECUTIVES:", "stamp:V-WORKFORCE:", "REFUSED BY NAME: stamp-missing of V-WORKFORCE", "ANSWERS NO WHILE A RULE OUTSIDE THE VIEW HOLDS IT",
                       "step 7", "step 8", "step 9", "step 10", "KEY(operation)"):
            self.assertIn(marker, a)
        self.assertEqual(len(re.findall(r"^-- step \d+:", a, re.M)), 4)

    def test_the_tools_it_runs_are_what_they_were(self):
        st.stamps_text()
        st.plants()
        self.assertEqual([sha(p) for p in WATCHED], BEFORE)

    def test_nothing_is_written_by_running_it(self):
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            before = sorted(os.listdir(wd))
            st.stamps_text()
            self.assertEqual(sorted(os.listdir(wd)), before)


# ---------------------------------------------------------------------------------------------------------------------------------- RE-CUT 2

DEEP = st.scratch_world(st.DEEP)
PLAIN = st.scratch_world(duty=None)
M, MB = st.duty_marks(DEEP), st.duty_marks(WORLD)


def edit_act(at, view="V-EXECUTIVES"):
    return act("eve", "edit", "policy-document", view=view, cite="R2", at=at)


class TestMB1TheTwoMemberCallsReadAtTheLine(unittest.TestCase):
    """AWIG-MB1 part A (the plan's A1 (c); the architect's ruling of 13 Nov on membership read at the act's line, M1): the stamper's two member calls read at the line: duty_rules (the body in a duty row's actor class) and
    holding_stamp_rules (the act's point in a stamped-class rule's region). A crafted world, built by the stamper's own builder: the body's holds row in the body class moved after the duty rows' decisions, and ONE holds row appended
    that puts dan in the executives (the class RS names on the actor axis). Before those rows the body is in no duty row's class and RS does not hold dan's act; after them both hold."""

    @classmethod
    def setUpClass(cls):
        from unittest import mock
        body = lambda r: isinstance(r["action"], st.line_form.Detailed) and r["action"].value == st.rs.HOLDS and r["object"] == st.RD.OS_VIEWER and r["target"] == st.rs.region_name("actor", st.BODY_CLASS)
        real = st._duty_rows

        def late(variant):
            rows = real(variant)
            dan = {"actor": st.RD.CREATOR, "action": st.line_form.Detailed(st.rs.HOLDS, "actor"), "object": "dan", "target": st.rs.region_name("actor", "executives")}
            return [x for x in rows if not body(x[0])] + [x for x in rows if body(x[0])] + [(dan, rows[-1][1])]
        with mock.patch.object(st, "_duty_rows", late):
            cls.w = st._build_world(st.BASE_LINKS, "ladder")          # built here and never kept: scratch_world's store of worlds is not touched
        cls.marks = st.duty_marks(cls.w)
        cls.dan = st.make_act("dan", "publish", "handbook", view="V-EXECUTIVES", cite="RS")

    def test_the_body_in_a_duty_rows_class_is_read_at_the_line(self):
        self.assertEqual(st.stamp_depth(self.w, self.marks["depth-1"]), (st.FLOOR_STEPS, []))                # the body's holds row stands after this line: no duty row is the body's duty here
        self.assertEqual([r for r, _ in st.duty_rules(self.w, self.w.next_position(), st.DEPTH_AXIS)], [st.DUTY_CEIL])      # after it: the ceiling row is

    def test_the_act_in_a_stamped_class_rules_region_is_read_at_the_line(self):
        self.assertEqual(st.holding_stamp_rules(self.w, self.dan, self.marks["ceiling"]), [])               # dan's holds row in the executives stands after this line
        self.assertEqual(st.holding_stamp_rules(self.w, self.dan, self.w.next_position()), ["RS"])

    def test_the_rows_are_where_the_case_puts_them(self):
        last = [st.line_form.decode_line(ln, self.w.table)[0] for ln in self.w.lines[-2:]]
        self.assertEqual([(r["object"], r["target"]) for r in last], [(st.RD.OS_VIEWER, st.rs.region_name("actor", st.BODY_CLASS)), ("dan", st.rs.region_name("actor", "executives"))])
        self.assertEqual(self.marks["ceiling"], len(self.w.lines) - 1)


class TestDutyRows(unittest.TestCase):
    def test_the_marks_run_floor_one_step_both_floor_again_ceiling(self):
        self.assertEqual(sorted(MB, key=MB.get), ["floor", "depth-1", "depth-1-and-record", "floor-again", "ceiling"])
        self.assertEqual(MB["ceiling"], WORLD.next_position())                    # the end of the record is the ceiling, so re-cut 1's cases read the ceiling
        self.assertEqual([MB[k] for k in ("floor", "depth-1", "depth-1-and-record", "floor-again", "ceiling")], list(range(MB["floor"], MB["floor"] + 5)))

    def test_the_owner_decides_every_duty_row_and_the_body_class_holds_the_body(self):
        self.assertEqual(st.owner_decides_every_duty_row(WORLD), [])
        for rule in st.DUTY_RULES:
            self.assertTrue(WORLD.gl.member(WORLD.gl.scope[rule]["actor"], st.RD.OS_VIEWER, "actor"), rule)
            self.assertEqual(WORLD.gl.scope[rule]["actor"], st.BODY_CLASS)

    def test_the_depth_is_a_count_of_steps(self):
        self.assertEqual(st.stamp_depth(WORLD, MB["floor"]), (0, []))
        self.assertEqual(st.stamp_depth(WORLD, MB["depth-1"]), (1, [(st.DUTY_DEPTH_1, 1)]))
        self.assertEqual(st.stamp_depth(WORLD, MB["ceiling"]), (len(st.STEPS), [(st.DUTY_CEIL, len(st.STEPS))]))
        self.assertEqual(st.stamp_depth(WORLD, MB["floor-again"]), (0, []))

    def test_a_record_level_row_is_not_a_depth_row(self):
        self.assertEqual(st.record_kinds(WORLD, MB["floor"]), (set(), []))
        self.assertEqual(st.record_kinds(WORLD, MB["depth-1"]), (set(), []))                        # decided on the next line
        self.assertEqual(st.record_kinds(WORLD, MB["ceiling"]), ({"read"}, [st.DUTY_RECORD_1]))

    def test_the_owner_sets_it_back_down_to_the_floor(self):
        r = st.process(DEEP, edit_act(M["floor-again"]))
        self.assertEqual((r["depth"], r["stamped"]), (0, ["V-EXECUTIVES"]))

    def test_the_widest_row_in_force_wins(self):
        both = st.scratch_world(st.DEEP, "both")
        end = both.next_position()
        steps, used = st.stamp_depth(both, end)
        self.assertEqual(steps, len(st.STEPS))
        self.assertEqual(sorted(used), sorted([(st.DUTY_DEPTH_1, 1), (st.DUTY_CEIL, len(st.STEPS))]))
        self.assertEqual(st.plain_steps(both, end), steps)

    def test_a_class_of_view_ids_is_refused_by_name(self):
        wv = st.scratch_world(st.BASE_LINKS, "as-views")
        with self.assertRaises(st.StampRefused) as cm:
            st.process(wv, edit_act(st.duty_marks(wv)["depth-1"]))
        self.assertEqual(cm.exception.name, st.DEPTH_AS_VIEWS)
        st.process(wv, edit_act(st.duty_marks(wv)["floor"]))                           # the row is not in force at the floor: no refusal there

    def test_a_row_of_another_actor_class_is_not_the_bodys_duty(self):
        self.assertEqual([r for r, _ in st.duty_rules(WORLD, MB["ceiling"], st.DEPTH_AXIS)], [st.DUTY_CEIL])
        other = st.scratch_world(st.BASE_LINKS, "other-actor")
        end = other.next_position()
        self.assertEqual(st.duty_rules(other, end, st.DEPTH_AXIS), [])
        self.assertEqual(st.stamp_depth(other, end), (0, []))                                    # a row naming the workforce is no duty of the body: the floor

    def test_the_plain_world_is_a_byte_prefix_of_the_ladder(self):
        self.assertEqual(PLAIN.lines, WORLD.lines[:len(PLAIN.lines)])
        self.assertEqual(st.duty_marks(PLAIN), {})
        self.assertEqual(st.stamp_depth(PLAIN, PLAIN.next_position()), (0, []))


class TestFloor(unittest.TestCase):
    def test_no_duty_row_in_force_the_terminal_view_alone(self):
        for w, marks in ((WORLD, MB), (DEEP, M)):
            for key in ("floor", "floor-again"):
                r = st.process(w, edit_act(marks[key]))
                self.assertEqual(r["stamped"], ["V-EXECUTIVES"], key)
                self.assertEqual([s["view"] for s in r["stamps"]], ["V-EXECUTIVES"])
                self.assertEqual(r["depth"], 0)
                self.assertEqual(r["duty"], [])
                self.assertEqual(r["findings"], [])
                self.assertEqual(r["climb"], ["V-EXECUTIVES", "V-WORKFORCE"] if w is WORLD else ["V-EXECUTIVES", "V-WORKFORCE", "V-OS"])        # the declared climb is read whole; only the terminal view is stamped

    def test_the_plain_world_with_no_duty_row_anywhere_is_the_floor(self):
        r = st.process(PLAIN, edit_act(None))
        self.assertEqual(r["stamped"], ["V-EXECUTIVES"])

    def test_a_terminal_view_that_is_the_only_stamp_still_climbs_the_nesting_to_refuse_a_broken_one(self):
        w = st.scratch_world(st.BASE_LINKS + (("V-EXECUTIVES", "K-OBJECT"),))
        with self.assertRaises(st.StampRefused) as cm:
            st.process(w, edit_act(st.duty_marks(w)["floor"]))
        self.assertEqual(cm.exception.name, st.PARENT_NOT_HOLDING)

    def test_no_duty_row_lies_in_any_scratch_views_rule_list(self):
        self.assertEqual(st.duty_rows_in_no_view_list(DEEP), [])
        for v in ("V-EXECUTIVES", "V-WORKFORCE", "V-OS"):
            for at in M.values():
                self.assertFalse(set(r for r, _, _ in st.rule_list(DEEP, v, at)) & set(st.DUTY_RULES), (v, at))

    def test_the_hash_of_a_views_rule_list_is_the_same_at_every_depth(self):
        h = [st.list_hash(st.rule_list(DEEP, "V-EXECUTIVES", M[k])) for k in M]
        self.assertEqual(len(set(h)), 1)

    def test_the_floor_is_not_the_ceiling_the_second_route_names_the_difference(self):
        a = edit_act(M["floor"])
        self.assertEqual(sorted(st.owed_plain(DEEP, a, M["floor"], 0)), ["V-EXECUTIVES"])
        self.assertEqual(sorted(st.owed_plain(DEEP, a, M["floor"], 3)), ["V-EXECUTIVES", "V-OS", "V-WORKFORCE"])


class TestDepth(unittest.TestCase):
    def test_one_step_stamps_the_terminal_view_and_its_parent_and_none_above(self):
        r = st.process(DEEP, edit_act(M["depth-1"]))
        self.assertEqual((r["depth"], r["stamped"]), (1, ["V-EXECUTIVES", "V-WORKFORCE"]))
        self.assertEqual(r["findings"], [])
        self.assertNotIn("V-OS", [s["view"] for s in r["stamps"]])

    def test_the_ceiling_stamps_every_parent_to_the_master_view(self):
        r = st.process(DEEP, edit_act(M["ceiling"]))
        self.assertEqual(r["stamped"], ["V-EXECUTIVES", "V-WORKFORCE", "V-OS"])
        self.assertEqual(r["stamped"], st.climb(DEEP, r["act"]))

    def test_the_ceiling_equals_re_cut_1_for_the_same_act(self):
        for args in st.PLAIN_ACTS:
            old = st.recut1_reading(st.DEEP, args)
            new, _ = st.ceiling_reading(st.DEEP, args)
            self.assertEqual(old, new, args)

    def test_two_parents_one_step_stamps_both_parents(self):
        w = st.scratch_world(st.BASE_LINKS + (("V-EXECUTIVES", "V-OS"),))
        r = st.process(w, edit_act(st.duty_marks(w)["depth-1"]))
        self.assertEqual(sorted(r["stamped"]), ["V-EXECUTIVES", "V-OS", "V-WORKFORCE"])

    def test_the_depth_is_relative_to_the_terminal_view(self):
        r = st.process(DEEP, act("cara", "read", "policy-document", view="V-WORKFORCE", cite="R1", at=M["depth-1"]))
        self.assertEqual(r["stamped"], ["V-WORKFORCE", "V-OS"])                  # one step up from V-WORKFORCE is V-OS

    def test_the_depth_read_a_second_way_at_every_mark(self):
        for w, marks in ((WORLD, MB), (DEEP, M)):
            for k, at in marks.items():
                self.assertEqual(st.stamp_depth(w, at)[0], st.plain_steps(w, at), k)

    def test_no_stamp_beyond_the_depth_in_an_unplanted_run(self):
        r = st.process(DEEP, edit_act(M["depth-1"]), carried=None)
        self.assertEqual([f for f in r["findings"] if f[0] == st.STAMP_BEYOND], [])


class TestRequiredAnyDepth(unittest.TestCase):
    def test_the_listed_views_stamp_at_every_depth_and_the_act_stands(self):
        for k, at in MB.items():
            a = act("eve", "publish", "handbook", cite="RS", at=at)
            r = st.process(WORLD, a)
            self.assertEqual(sorted(r["stamped"]), ["V-EXECUTIVES", "V-WORKFORCE"], k)
            self.assertEqual((r["verdict"]["verdict"], r["verdict"]["cite"]), (st.GL.ALLOW, "RS"), k)
            self.assertEqual(r["holding"], ["RS"])

    def test_the_missing_stamp_is_refused_by_name_at_every_depth(self):
        for k, at in MB.items():
            a = act("eve", "publish", "handbook", cite="RS", at=at)
            r = st.process(WORLD, a, carried=[st.stamp_view(WORLD, "V-EXECUTIVES", a, at)])
            self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE, k)
            self.assertEqual(sorted(set((s, v) for s, v, _ in r["refused_by_name"])), [(st.STAMP_MISSING, "V-WORKFORCE")], k)

    def test_an_act_no_stamps_rule_holds_does_not_stamp_the_rules_views(self):
        r = st.process(WORLD, edit_act(MB["floor"]))
        self.assertEqual(r["holding"], [])
        self.assertEqual(r["stamped"], ["V-EXECUTIVES"])

    def test_a_listed_view_off_the_acts_climb_cannot_be_stamped_and_is_missing(self):
        w = st.scratch_world(())          # no nesting at all: V-WORKFORCE is not on the climb of V-EXECUTIVES
        r = st.process(w, act("eve", "publish", "handbook", cite="RS", at=st.duty_marks(w)["floor"]))
        self.assertEqual(r["stamped"], ["V-EXECUTIVES"])
        self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE)
        self.assertEqual(sorted(set((s, v) for s, v, _ in r["refused_by_name"])), [(st.STAMP_MISSING, "V-WORKFORCE")])


class TestRecordMark(unittest.TestCase):
    def kept(self, a, at):
        r = st.process(WORLD, dict(a, at=at))
        self.assertTrue(r["made"])
        self.assertEqual(set(s["kept"] for s in r["made"]), {r["kept"]})                        # every stamp of an act carries the act's mark
        return r["kept"]

    def test_L1_a_retirement_written_by_the_scratch_set_is_a_decision_row_with_the_existence_detail_0_and_life_kind_reads_it_as_the_end(self):
        """RT1 segment 3, ruling 6 (mtr :9790 (6), L1): R3, R4 and the owner's one-step duty row end by a decision row whose object piece carries `<existence id>-0`; there is no retirement word in the world."""
        ex = st.line_form.id_text(WORLD.table.births[st.rq.EXISTENCE_NAME])
        ends = []
        for pos, ln in enumerate(WORLD.lines, 1):
            row, _, _ = st.line_form.decode_line(ln, WORLD.table)
            o = row["object"]
            if isinstance(o, st.line_form.Detailed):
                ends.append((pos, row["action"], o.value, o.extra))
        self.assertEqual([(a, o, d) for _, a, o, d in ends], [("approve-rule", "R3", ex + "-0"), ("approve-rule", "R4", ex + "-0"), ("approve-rule", "DUTY-STAMP-DEPTH-1", ex + "-0")])
        for pos, a, o, d in ends:
            self.assertEqual(st.rq.life_kind(a, [d], ex), st.rq.IF_RETIRE)
            self.assertIn((pos, st.GL.RETIRE), WORLD.gl.life[o])
        self.assertEqual(st.rq.life_kind("approve-rule", [], ex), st.rq.IF_DECIDE)
        word = "retire" + "-rule"
        self.assertNotIn(word, WORLD.table.births)
        self.assertNotIn(word, "".join(WORLD.lines))

    def test_plant_L1_the_end_detail_dropped_the_rule_never_ends_red(self):
        src = open(os.path.join(REPO, "tools", "constitution", "stamp.py"), encoding="utf-8").read()
        old = 'return [dict(r, object=line_form.Detailed(r["object"].value, GL.end_detail(rows)))'
        self.assertEqual(src.count(old), 1)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "stamp_planted.py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(src.replace(old, 'return [dict(r, object=r["object"].value)').replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % os.path.join(REPO, "tools", "constitution"), 1))
            spec = importlib.util.spec_from_file_location("tools.constitution.stamp_planted_l1", path)
            bad = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(bad)
            life = bad.scratch_world().gl.life
        self.assertNotIn(st.GL.RETIRE, [k for _, k in life["R4"]])                                  # the end row is a plain decision again: R4 never ends

    def test_the_floor_keeps_a_rules_decision_and_retirement_rows(self):
        for kind in (st.GL.DECIDE, st.GL.RETIRE):
            a = act("the-os", kind, "P1", view="V-OS")
            self.assertTrue(self.kept(a, MB["floor"]))
            self.assertTrue(self.kept(a, MB["ceiling"]))

    def test_the_floor_keeps_a_link_into_a_class_a_rule_in_force_names_and_no_other(self):
        named = st.make_act("the-os", st.PLACE, "fay", target="executives", view="V-OS")
        unnamed = st.make_act("the-os", st.PLACE, "fay", target="interns", view="V-OS")                  # R3 named interns and is retired
        self.assertTrue(self.kept(named, MB["floor"]))
        self.assertFalse(self.kept(unnamed, MB["floor"]))
        before = WORLD.gl.life["R3"][0][0] + 1
        self.assertTrue(st.class_named_by_a_rule(WORLD, "interns", before))
        self.assertFalse(st.class_named_by_a_rule(WORLD, "interns", MB["floor"]))

    def test_an_ordinary_act_is_not_kept_at_the_floor_and_kept_under_the_record_level_row(self):
        read = act("eve", "read", "policy-document", cite="R1")
        edit = act("eve", "edit", "policy-document", cite="R2")
        self.assertFalse(self.kept(read, MB["floor"]))
        self.assertFalse(self.kept(read, MB["depth-1"]))
        self.assertTrue(self.kept(read, MB["depth-1-and-record"]))
        self.assertTrue(self.kept(read, MB["ceiling"]))
        self.assertFalse(self.kept(edit, MB["ceiling"]))                                          # the row names `read` only

    def test_the_mark_does_not_read_the_verdict(self):
        refused = act("bob", "edit", "policy-document", cite="R2")                                # bob is no executive: the loop refuses it
        r = st.process(WORLD, dict(refused, at=MB["ceiling"], view="V-WORKFORCE"))
        self.assertEqual(r["verdict"]["verdict"], st.GL.REFUSE)
        self.assertFalse(r["kept"])
        rd = st.process(WORLD, act("fay", "read", "handbook", view="V-OS", at=MB["ceiling"]))
        self.assertEqual(rd["verdict"]["verdict"], st.GL.REFUSE)
        self.assertTrue(rd["kept"])                                                               # a refused read is a row too (L18): kept by the row naming read

    def test_the_stamper_writes_no_row(self):
        n = len(WORLD.lines)
        st.process(WORLD, act("eve", "read", "policy-document", cite="R1", at=MB["ceiling"]))
        self.assertEqual(len(WORLD.lines), n)

    def test_a_carried_stamp_is_not_marked(self):
        a = act("eve", "edit", "policy-document", cite="R2", at=MB["ceiling"])
        r = st.process(WORLD, a, carried=[st.stamp_view(WORLD, "V-EXECUTIVES", a, MB["ceiling"])])
        self.assertNotIn("kept", r["stamps"][0])


class TestNoVerdictMoves(unittest.TestCase):
    def test_one_verdict_at_every_depth(self):
        for args in st.PLAIN_ACTS:
            got = set()
            for k, at in MB.items():
                a = st.make_act(*args[:3], view=args[3], cite=args[4], at=at)
                r = st.process(WORLD, a)
                got.add((r["verdict"]["verdict"], r["verdict"]["cite"]))
            self.assertEqual(len(got), 1, (args, got))

    def test_lifecycle_10_at_the_floor_and_at_the_ceiling_gives_re_cut_1s_verdicts(self):
        rows, was = st.lifecycle_rows(), st.recut1_lifecycle()
        self.assertEqual(sorted(was), [7, 8, 9, 10])
        for mode in ("floor", "ceiling"):
            runs = st.lifecycle_runs(mode)
            self.assertEqual([s for s, _, _ in runs], [7, 8, 9, 10])
            for step, _, r in runs:
                self.assertEqual((r["verdict"]["verdict"], r["verdict"]["cite"]), was[step], (mode, step))
                self.assertEqual(st.verdict_word(rows[step]["verdict"]), r["verdict"]["verdict"], (mode, step))

    def test_lifecycle_10_stamps_follow_the_depth(self):
        floor = dict((s, r) for s, _, r in st.lifecycle_runs("floor"))
        top = dict((s, r) for s, _, r in st.lifecycle_runs("ceiling"))
        self.assertEqual(floor[7]["stamped"], ["V-EXECUTIVES"])
        self.assertEqual(top[7]["stamped"], ["V-EXECUTIVES", "V-WORKFORCE"])
        self.assertEqual(floor[9]["stamped"], ["V-EXECUTIVES", "V-WORKFORCE"])                    # the rule's required stamps name both views
        self.assertEqual(len(floor[10]["stamped"]), 1)
        self.assertEqual(len(top[10]["stamped"]), 3)
        self.assertEqual([(s, v) for s, v, _ in floor[8]["findings"]], [(st.STAMP_STALE, "V-EXECUTIVES")])
        self.assertEqual([(s, v, r) for s, v, r in floor[9]["refused_by_name"]], [(st.STAMP_MISSING, "V-WORKFORCE", "RS")])

    def test_no_decision_reads_a_depth_in_the_loop_call(self):
        r = st.process(DEEP, edit_act(M["ceiling"]))
        self.assertNotIn(st.DEPTH_AXIS, r["loop_act"])
        self.assertNotIn(st.RECORD_AXIS, r["loop_act"])


class TestR2Plants(unittest.TestCase):
    def test_the_r2_plants_are_red(self):
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            res = st.plants_r2(wd)
        self.assertEqual(len(res), 3)
        for name, red, text in res:
            self.assertTrue(red, "%s: %s" % (name, text))

    def test_the_r2_checks_are_green(self):
        res = st.check_r2()
        self.assertEqual([i for i, ok, _ in res if not ok], [])
        self.assertEqual([i for i, _, _ in res], ["R2-A2(i)", "R2-A2(ii)", "R2-A2(iii)", "R2-A2(iv)", "R2-A2(v)", "R2-A2(vi)"])


class TestR2Evidence(unittest.TestCase):
    def test_stamps_depth_twice_byte_equal_and_carries_what_the_designed_check_reads(self):
        a, k = st.depth_text(), st.duty_key_tsv()
        st.clear_caches()
        b, k2 = st.depth_text(), st.duty_key_tsv()
        self.assertEqual((a, k), (b, k2))
        for marker in ("THE FLOOR (no duty row in force), A DEPTH OF ONE STEP, THE CEILING", "floor    ", "depth-1  ", "ceiling  ", "REQUIRED STAMPS AT THE FLOOR", "REFUSED BY NAME: stamp-missing of V-WORKFORCE",
                       "THE RECORD MARK", "KEPT: the floor: a rule's decision", "NOT KEPT: no row of the floor", "KEPT: the record-level duty row", "LIFECYCLE 10", "EQUAL TO RE-CUT 1", "differences for mtr's word: none"):
            self.assertIn(marker, a)
        self.assertNotIn("DIFFERS", a)
        self.assertEqual(len(re.findall(r"^   step \d+:", a, re.M)), 8)

    def test_the_duty_key_names_each_row_and_the_forms_for_mtrs_word(self):
        k = st.duty_key_tsv().strip().split("\n")
        self.assertEqual(k[0].split("\t")[0], "item")
        items = [ln.split("\t")[0] for ln in k[1:]]
        for rule in st.DUTY_RULES:
            self.assertIn(rule, items)
        self.assertEqual(sum(1 for ln in k[1:] if ln.endswith("FOR-MTR-WORD")), 4)
        self.assertTrue(all(len(ln.split("\t")) == 4 for ln in k))

    def test_the_tools_it_runs_are_what_they_were_after_the_r2_run(self):
        st.depth_text()
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            st.plants_r2(wd)
        self.assertEqual([sha(p) for p in WATCHED], BEFORE)


GREP_WIDE = re.compile(r"^\s*def _*(is_)?(member|box|dot|inside|holds|contains|within|nested)")      # NOTE[RT1-S1] the widened grep of the method 3c rule 11 (mtr :9645)
NOT_A_COPY = {"holds_point": "composes the reader's box_holds over the view's boxes (any box); no reading of membership of its own"}


class TestOneDefinitionRT1S1(unittest.TestCase):
    """AWIG-RT1 segment 1: a rule's region inside a view's box is read by the reader's in_region (words.region); the stamper holds no `inside`."""

    def _hits(self, text):
        return sorted(re.search(r"def (\w+)", ln).group(1) for ln in text.split("\n") if GREP_WIDE.search(ln))

    def _old_inside(self, world, scope, box):         # the retired reading, written here apart as the oracle: the region query answers same or holds on every axis the box names
        rq = st.rq
        for axis, cls in box.items():
            rc = scope.get(axis)
            if rc is None or rq.WORD_ANSWER[world.rd.query.word(cls, rc, axis)] not in (rq.SAME, rq.HOLDS):
                return False
        return True

    def test_the_widened_grep_prints_only_the_listed_not_a_copy_lines(self):
        self.assertEqual(self._hits(read(STAMP_PATH)), sorted(NOT_A_COPY))

    def test_plant_1_a_local_inside_added_on_a_copy_is_named_by_the_grep(self):
        planted = read(STAMP_PATH) + "\n\ndef inside(world, scope, box):\n    return True\n"
        self.assertIn("inside", self._hits(planted))
        self.assertFalse(hasattr(st, "inside"))

    def test_rule_lists_use_the_readers_in_region(self):
        self.assertIn("RD.in_region(world.rd, decl.boxes[b]", read(STAMP_PATH))

    def test_in_region_equals_the_retired_inside_on_every_rule_scope_and_view_box(self):
        n = 0
        for w in (WORLD, st.scratch_world(st.DEEP), st.scratch_world(st.BASE_LINKS, None)):
            for rule in w.gl.rules:
                for seg, scope in w.gl.spans(rule):
                    for view in w.views:
                        for b in w.decl[view].box_ids:
                            box = w.decl[view].boxes[b]
                            self.assertEqual(st.RD.in_region(w.rd, box, dict((a, scope.get(a)) for a in box)), self._old_inside(w, scope, box), (rule, view, b))
                            n += 1
        self.assertGreater(n, 500)

    def test_plant_2_a_wrong_argument_on_a_copy_moves_an_output(self):
        site = "RD.in_region(world.rd, decl.boxes[b], dict((a, scope.get(a)) for a in decl.boxes[b]))"
        wrong = 'RD.in_region(world.rd, decl.boxes[b], dict((a, scope.get("actor")) for a in decl.boxes[b]))'
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            mod = st.planted(site, wrong, wd)
            w = mod.scratch_world()
            moved = [[r for r, _, _ in mod.rule_list(w, v, w.next_position())] for v in w.views]
        self.assertNotEqual(moved, [[r for r, _, _ in st.rule_list(WORLD, v, WORLD.next_position())] for v in WORLD.views])


class TestSegmentAndNestingRT1S1(unittest.TestCase):
    """AWIG-RT1 segment 1 resume: a rule version's segment (open end included) is read by region_query.holds; the declared nesting by region_query.scan_below."""

    class _GL(object):
        def __init__(self, spans):
            self._s = spans

        def spans(self, rule):
            return self._s

    class _W(object):
        def __init__(self, spans):
            self.gl = TestSegmentAndNestingRT1S1._GL(spans)

    def test_segment_at_equals_the_retired_comparison_on_every_span_and_position(self):
        n = 0
        cases = [[({"start": a, "stop": b}, "S")] for a in range(0, 8) for b in [None] + list(range(a, 10))]
        cases += [[({"start": 2, "stop": 5}, "S1"), ({"start": 5, "stop": None}, "S2")]]
        for sp in cases:
            for at in range(0, 13):
                old = [x for x in sp if x[0]["start"] <= at and (x[0]["stop"] is None or at <= x[0]["stop"])]
                got = st.segment_at(self._W(sp), "R", at)
                self.assertEqual(got, old[0] if old else (None, None), (sp, at))
                n += 1
        self.assertGreater(n, 700)

    def test_segment_at_reads_the_open_end(self):
        w = self._W([({"start": 5, "stop": None}, "S")])
        self.assertEqual(st.segment_at(w, "R", 4), (None, None))
        self.assertEqual(st.segment_at(w, "R", 5)[1], "S")
        self.assertEqual(st.segment_at(w, "R", 9999)[1], "S")

    def _old_above(self, world, view):
        got, grew = set(), True
        while grew:
            grew = False
            for child, parents in world.links.items():
                if (child == view or child in got) and not set(parents) <= got:
                    got |= set(parents)
                    grew = True
        return got

    def _old_reaches(self, world, a, b):
        seen, queue = set(), [a]
        while queue:
            v = queue.pop()
            if v == b:
                return True
            if v in seen:
                continue
            seen.add(v)
            queue += world.links.get(v, ())
        return False

    def test_declared_above_and_reaches_equal_the_retired_walks_incl_cycles(self):
        worlds = [WORLD, st.scratch_world(st.DEEP), st.scratch_world(st.BASE_LINKS + (("V-WORKFORCE", "V-EXECUTIVES"),)), st.scratch_world(st.BASE_LINKS + (("V-OS", "V-OS"),)),
                  st.scratch_world(st.BASE_LINKS + (("V-WORKFORCE", "V-OS"), ("V-OS", "V-EXECUTIVES")))]
        n = 0
        for w in worlds:
            names = sorted(set(w.views) | set(w.links) | set(p for ps in w.links.values() for p in ps) | {"V-NOT-A-VIEW"})
            for v in names:
                self.assertEqual(st.declared_above(w, v), self._old_above(w, v), v)
                for u in names:
                    self.assertEqual(st._reaches(w, v, u), self._old_reaches(w, v, u), (v, u))
                    n += 1
        self.assertGreater(n, 3000)
        cyc = st.scratch_world(st.BASE_LINKS + (("V-WORKFORCE", "V-EXECUTIVES"),))
        self.assertIn("V-EXECUTIVES", st.declared_above(cyc, "V-EXECUTIVES"))      # the cyclic input: a view is its own ancestor

    def test_plant_2_a_wrong_argument_on_a_copy_moves_an_output(self):
        import tempfile
        site = 'if rq.holds((seg["start"], seg["stop"]), at):'
        wrong = 'if rq.holds((seg["start"], seg["stop"]), at + 1):'
        with tempfile.TemporaryDirectory() as wd:
            mod = st.planted(site, wrong, wd)
            w = mod.scratch_world()
            moved = [[mod.segment_at(w, r, at)[0] for at in range(0, w.next_position() + 2)] for r in w.gl.rules]
        self.assertNotEqual(moved, [[st.segment_at(WORLD, r, at)[0] for at in range(0, WORLD.next_position() + 2)] for r in WORLD.gl.rules])


class TestSuiteEntry(unittest.TestCase):
    def test_the_suite_classes_entry_names_this_module_once_tree_bound(self):
        spec = importlib.util.spec_from_file_location("awigos_suite_classes_cc8", os.path.join(HERE, "suite_classes.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.SUITE_CLASSES["test_awigos_cc8_the_stamper"], (mod.TREE_BOUND, "tools/constitution/stamp.py"))
        self.assertEqual(read(os.path.join(HERE, "suite_classes.py")).count('"test_awigos_cc8_the_stamper"'), 1)


if __name__ == "__main__":
    unittest.main()
