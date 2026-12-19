# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library writer and reader of the constitution's rules as allowed regions: a side file of regions generated from the
# founding pack, a scratch copy of the region store read back by id, each worked case read by membership, the plants made on copies of the side file).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-CC11A - THE RULES AS ALLOWED REGIONS (tools/regions/rules_as_regions.py), build c1.

Host only; the pack, the side file and the evidence folder are tree files. The binding read of this module in tests/suite_classes.py is the tool's path: tools/regions/rules_as_regions.py.
It boots no guest and owes no boot-guard line.

  TestStatic       the headers; standard library only; the tool opens the pack for reading only and writes only the side file it is asked to write
  TestSideFile     the committed side file is what the generator writes; two generations are byte-equal; the pack is unchanged by a generation; no row says deny; no axis reads '*'
  TestRules        every rule block is read back by its id from the rows of the store equal to the side file; every act axis and an outcome named; every class read back with its declared members
  TestList         the list of rules is made by command (26 constitutional, the law's rules, the grant, the owner's regions, the law_cited ids) and every rule is a region or a KEY-RULES line
  TestCases        each hand case of CASES.tsv with a point gives the answer the text gives; each generated case gives its answer; the cases of the statement rules are read and listed
  TestNarrowings   (D18) the grants are born inside the bound as first and only rows; the constraints are the latest rows of the decide-rule region, each with its class of drafts; a draft that lacks a bound is refused by L4 at the decision row; the law's own narrowings stay later rows
  TestTwoAxes      the script re-run over build (a)'s operation list (mtr :9467): every operation of the list has its grant; AMEND-PACK's object leaves out the z rows (L23) and HANDOVER's target is the human class (T-L-045, L7), so C15b and C16b are refused by membership
                   (D12 the three acts of the ledger as operations with the founding rules' own regions; D13 the successor axis on all three succession operations)
  TestFilterSuccessorMode  mtr :9539: (3) NET-LAW-FILTER's region, its actor axis the outside source read from the rule's text (D15); (4) the successor axis is the human class on the first row (D16); (6) the body's mode:
                   one dimension on the body, set by one operation, read as the latest row at a line position, the three later rows on the system class's regions (D17)
  TestPackScopeAndSettings  mtr :9615 (1), archi :9610, :9604, :9606: PACK-SCOPE the decide-rule region's sixth row (classes by world, their nesting sources, less the z packs, the owner's reach the root; clause (iii) for
                   another decider the formula stop); the body's two floor rows, SYS-RECORD the ceiling unchanged, the owner-only row, the delegate world, no default row
  TestDelegationAndRowForms  archi :9631, mtr :9632 (2): a decider's reach (its own delegation region), the fifth clause read recursively, the survival region owner-only, no new act word, rule 11
  TestPlants       the plants, each made on a copy of the side file text and each red; the control is green
  TestSuiteEntry   tests/suite_classes.py names this module once, tree-bound, with the tool's path as its binding read.
"""
import hashlib
import importlib.util
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_PATH = os.path.join(REPO, "tools", "constitution", "rules_as_regions.py")        # tools/constitution/rules_as_regions.py

from tools.constitution import rules_as_regions as rar
from tools.constitution import scenarios as sc


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


_CACHE = {}
_PLANTS = {}


def plants_once():
    """The plants, run once for the module (NOTE[CC11A] the plants read about 30 copies of the side file; two tests read the same report)."""
    if not _PLANTS:
        _PLANTS["r"] = rar.plants()
    return _PLANTS["r"]


def world():
    """The pack, the generator's text and model, the record built from the COMMITTED side file, the cases: built once for the module."""
    if not _CACHE:
        pack = rar.Pack()
        text, model = rar.generate(pack)
        committed = read(rar.SIDE_PATH)
        record, rows, lines, side = rar.build_record(committed)
        ev = rar.evidence_dir()
        hand, listed = rar.hand_cases(pack, ev)
        hand_all = rar.hand_cases(pack, ev, True)[0]          # BUILD 5C: the 19 point-only ALLOWED cases that wait for the form's reading over the candidate are listed in `hand`; the generator's own run keeps them here
        gen = rar.generated_cases(model)
        key = rar.read_key_rules(os.path.join(ev, "KEY-RULES.tsv"))
        _CACHE.update(pack=pack, text=text, model=model, committed=committed, record=record, rows=rows, lines=lines, side=side, evidence=ev, hand=hand, hand_all=hand_all, listed=listed, gen=gen, key=key)
    return _CACHE


HELD_NOT_BOUND = []          # held for PART RL-1B (the reader of the two forms of a bound): the rule read a second way is not born inside its bound; any other rule here is a new break
HELD_RED = []          # SW6E PART GC-1: empty. The generator's own cases follow the laid table (HANDOVER names no successor, a left-out grant has no openness case, a draft over an inside class is read by its ceilings); any red generated case is a new break


class TestStatic(unittest.TestCase):
    def test_headers_and_standard_library_only(self):
        src = read(TOOL_PATH)
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertIn("NON-GOAL: no offensive capability.", src.split('"""')[0])
        imports = set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", src, re.M))
        std = {"sys", "glob", "hashlib", "importlib", "json", "os", "re"}
        self.assertEqual(imports - std, set(), "the tool imports only the standard library; the estate's modules are loaded by path")

    def test_the_tool_writes_only_the_side_file_it_is_asked_for(self):
        src = read(TOOL_PATH)
        writes = re.findall(r"open\([^)]*[\"']w[\"']", src)
        self.assertEqual(len(writes), 1, "one write: the side file of --write-side")
        self.assertNotIn("tools/constitution", " ".join(re.findall(r"open\([^)]*\)", src)))

    def test_the_tool_names_no_rule_by_a_branch_in_the_reader(self):
        # NOTE[CC11A] ONE PATH: the reader (Record.decide) holds no rule id; the rules come from rows
        src = read(TOOL_PATH)
        body = src[src.index("    def decide(self, point, at=None):"):src.index("    def position_of")]
        for rid in ("SOP", "SIGHT-IS-LAW", "ROOT-NEG-6", "GRANT/", "RULE-MAKING", "OWNER-TUNNEL", "SYS-RECORD"):
            self.assertNotIn(rid, body)


class TestSideFile(unittest.TestCase):
    def test_the_committed_side_file_is_what_the_generator_writes(self):
        w = world()
        self.assertEqual(w["committed"], w["text"], "the side file is stale: run python3 tools/constitution/rules_as_regions.py --write-side")

    def test_the_tool_marks_the_things_it_invents_for_its_cases_and_not_the_real_words(self):
        """TF1 part B2B2: each thing row of a name the case lists hold carries 'case fixture' in its note cell, chosen by name; a name a real source holds carries none."""
        things = {}
        for ln in read(rar.SIDE_PATH).split("\n"):
            c = ln.split("\t")
            if len(c) == 5 and c[0] == "thing":
                things.setdefault(c[1], []).append(c[4])
        for name in ("alice", "bob", "h1", "x2", "path-a", "entity-z", "rr1", "rule-a", "q1", "nowhere", "step-0", "v-off", "below-the-gate", "cp1", "xa"):
            self.assertIn(name, things, name)
            self.assertEqual(set(things[name]), {"case fixture"}, "%s: every thing row of a test name carries the mark" % name)
        for name in ("stamp-climb", "attestation", "dual-audit-record", "dual-audit-b-record", "owner", "SYSTEM", "PC_RUNTIME", "record", "root-authority", "dual-audit-actions", "place"):
            self.assertIn(name, things, name)
            self.assertEqual(set(things[name]), {"-"}, "%s: a real word carries no mark" % name)
        self.assertEqual(len([n for n, notes in things.items() if "case fixture" in notes]), 149)          # BUILD 5C: 151 less no-guard and still (the judged path left)          # SW6E PART I: 149 + the a and z of the one kind the code operations bring (engine, the attestation's constant object); SV1 part 2B: 133 + FUNCTION-SHED, the unlisted program, seven parameters, seven input rows
        self.assertEqual(sorted(set(n for notes in things.values() for n in notes)), ["-", "case fixture"], "a thing row's note cell holds nothing else")
        self.assertEqual(rar.CASE_FIXTURE, "case fixture", "the one definition of the mark: the words the tool's test rules carry as their source")

    def test_two_generations_are_byte_equal_and_the_pack_is_unchanged(self):
        before = hashlib.sha256(open(rar.PACK_PATH, "rb").read()).hexdigest()
        a, _ = rar.generate(rar.Pack())
        b, _ = rar.generate(rar.Pack())
        after = hashlib.sha256(open(rar.PACK_PATH, "rb").read()).hexdigest()
        self.assertEqual(a, b)
        self.assertEqual(before, after)

    def test_two_builds_of_the_store_are_byte_equal(self):
        # AWIG-SW6E PART SP-2: build_record lays the store's rows and then the place links of the case world's births (build_record); a second build of the same text is the same lines, and the rows before the place links are the store's own
        w = world()
        side = rar.parse_side(w["text"])
        base = rar.store_rows(side)
        self.assertEqual(w["rows"][:len(base)], base)
        _, lines2 = rar.rs.encode(base + w["rows"][len(base):])
        self.assertEqual(lines2, w["lines"])
        self.assertEqual(rar.build_record(w["text"])[2], w["lines"])

    def test_no_row_says_deny_and_no_axis_reads_star(self):
        w = world()
        self.assertEqual([ln for ln in w["committed"].split("\n") if rar.DENY_WORDS.search(ln)], [])
        for kind, name, axis, value, note, n in w["side"]:
            if kind == "scope":
                self.assertNotIn(value, ("*", "any", "all"), "line %d" % n)

    def test_every_row_is_one_of_the_declared_kinds(self):
        w = world()
        self.assertEqual(set(r[0] for r in w["side"]) - set(rar.SIDE_KINDS), set())


class TestRules(unittest.TestCase):
    def test_each_rule_block_is_read_back_by_its_id_equal_to_the_side_file(self):
        w = world()
        side_book = rar.RuleBook(rar.events_of_side(w["side"]))
        want = rar.read_back_blocks(side_book)
        rec = w["record"]
        self.assertGreater(len(side_book.order), 300)
        for r in side_book.order:
            rid = rar.line_form.id_text(rec.table.births[r])
            got = rec.rule_by_id(rid)
            self.assertIsNotNone(got, r)
            self.assertEqual(got[0], r)
            self.assertEqual(got[1], want[r], r)

    def test_every_rule_names_the_four_act_axes_and_an_outcome(self):
        w = world()
        for r in w["record"].book.order:
            for pos, sc, oc in w["record"].book.versions[r]:
                for a in rar.ACT_AXES:
                    self.assertIn(a, sc, "%s at %d" % (r, pos))
                # NOTE[CC11A] D21 a permission's outcome is its own point; the body's duty rows are obligations, their outcome the situation class that must come to hold (C16)
                duty = rar.RECORD_AXIS in sc or rar.DEPTH_AXIS in sc
                want = (rar.OUT_RECORDED if rar.RECORD_AXIS in sc else rar.OUT_STAMPED) if duty else rar.OUT_PERMIT
                self.assertEqual(oc, want, r)

    def test_every_class_and_thing_is_read_back_by_id_with_its_declared_members(self):
        w = world()
        rec = w["record"]
        decl = rar.class_declarations(w["side"])
        self.assertGreater(len(decl), 1000)
        for (axis, cls), mem in decl.items():
            rid = rec.store.id_of(cls, axis)
            self.assertIsNotNone(rid, (axis, cls))
            got = rec.store.ask(rid)
            self.assertTrue(got["found"])
            self.assertEqual(frozenset(got["members"]), frozenset(mem), (axis, cls))

    def test_the_openness_grant_is_one_region_per_operation_per_actor_class(self):
        w = world()
        pack, model, book = w["pack"], w["model"], w["record"].book
        # the table's NARROW rows leave named grants out (read from the table, none typed here): such a grant has no region, every other grant has its one
        left_out = set(x for r in rar.law_table_rows() if r["row"] == rar.ROW_NARROW for x in rar._cells(r["narrows"]))
        want = ["GRANT/%s/%s" % (op.name, c) for op in model.generic_ops for c in model.actor_cats(op)]
        for g in want:
            if g in left_out:
                self.assertNotIn(g, book.versions, "narrowed out by the table: " + g)
            else:
                self.assertIn(g, book.versions)
        self.assertTrue(left_out & set(want), "the table's NARROW rows leave out at least one grant the generator would lay (else this pin reads nothing)")
        self.assertEqual(len([r for r in book.order if r.startswith("GRANT/")]), len([g for g in want if g not in left_out]))
        names = [o.name for o in pack.ops]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len([o for o in pack.ops if not o.extra]), 99)

    def test_the_owner_only_operations_have_no_grant_beside_their_region(self):
        w = world()
        for name in rar.OWNER_ONLY_OPS:
            self.assertFalse([r for r in w["record"].book.order if r.startswith("GRANT/%s/" % name)], name)


class TestList(unittest.TestCase):
    def test_the_list_is_made_by_command_from_the_pack(self):
        w = world()
        pack = w["pack"]
        self.assertEqual(len(pack.constitutional()), 26)
        self.assertEqual(len(pack.law_rules()), 12)
        ids = pack.list_ids()
        self.assertEqual(len(ids), len(set(ids)))
        for x in ("OPENNESS-GRANT", "L21-OWNER-REGIONS", "FS-LAW-PERM", "CAP-IS-LAW"):
            self.assertIn(x, ids)

    def test_every_rule_of_the_list_is_a_region_or_a_key_rules_line(self):
        w = world()
        rows, missing = rar.accounting(w["pack"], w["record"].book, w["key"])
        self.assertEqual(missing, [])
        self.assertEqual(len(rows), len(w["pack"].list_ids()))

    def test_no_more_than_half_of_the_rules_of_the_first_list_are_key_lines(self):
        # plan section 7 (b): MORE than half of the rules landing in KEY-RULES.tsv is a stop; exactly half is not
        w = world()
        first = [r["id"] for r in w["pack"].constitutional()] + [r["id"] for r in w["pack"].law_rules()]
        keyed = [x for x in first if x in w["key"]]
        self.assertLessEqual(len(keyed) * 2, len(first))

    def test_key_rules_lines_name_a_class_and_a_reason(self):
        w = world()
        for rid, row in w["key"].items():
            self.assertTrue(row["class"], rid)
            self.assertGreater(len(row["reason"]), 40, rid)

    def test_pack_scope_is_a_region_and_no_formula_stop_is_left(self):
        # NOTE[CC11A] D20 D23 the stop of :9603 answered in part by :9610 and whole by archi :9631: PACK-SCOPE left KEY-RULES.tsv; no FORMULA-STOP line is left
        w = world()
        self.assertNotIn("PACK-SCOPE", w["key"])
        self.assertFalse([r for r, row in w["key"].items() if row["class"] == "FORMULA-STOP"])
        self.assertFalse([r for r in w["record"].book.order if "PACK-SCOPE" in r])          # no rule block of its own: its bound is a row of the decide-rule region
        self.assertEqual([r for r, cs in w["record"].book.cites.items() if rar.PACK_SCOPE in cs], [rar.DECIDE_DRAFT_REGION])
        rows, missing = rar.accounting(w["pack"], w["record"].book, w["key"])
        st = dict((r[0], r) for r in rows)
        self.assertEqual(st["PACK-SCOPE"][1], "REGION")

    def test_a_case_with_no_point_belongs_to_a_key_rules_line(self):
        w = world()
        for cid, why in w["listed"]:
            self.assertFalse(why.startswith("no point"), "%s: %s" % (cid, why))


class TestCases(unittest.TestCase):
    def test_each_hand_case_gives_the_answer_the_text_gives(self):
        w = world()
        rows, red, holes = rar.run_cases(w["record"], w["hand"])
        self.assertEqual(red, [])
        checked = [r for r in rows if r[1] in ("ALLOWED", "REFUSED")]
        self.assertGreater(len(checked), 45)
        # the independent answers must include both sides, and an allowed case must cite the region that holds it
        self.assertTrue(any(r[1] == "ALLOWED" and r[2] == rar.ALLOW for r in checked))
        self.assertTrue(any(r[1] == "REFUSED" and r[2] == rar.REFUSE and r[3] == rar.LAW_DEFAULT for r in checked))

    def test_each_generated_case_gives_its_answer(self):
        w = world()
        rows, red, holes = rar.run_cases(w["record"], w["gen"])
        self.assertEqual(red, HELD_RED, "every generated case answers as written, but the one held red (SW6E PART SA-2: HANDOVER has no target class)")
        self.assertGreater(len(rows), 1000)

    def test_the_cases_of_the_statement_rules_are_read_and_listed(self):
        w = world()
        info = [c for c in w["hand"] if c.role == "info"]
        self.assertGreater(len(info), 5)
        rows, red, holes = rar.run_cases(w["record"], info)
        self.assertEqual(red, [])
        for h in holes:                                   # a hole is a refusal of the old that no region carries: named, never hidden
            self.assertIn(h, [c.id for c in info])

    def test_a_refusal_by_form_reads_no_region(self):
        w = world()
        rec = w["record"]
        before = rec.asked
        v = rec.decide({"actor": "alice", "operation": "NO-SUCH-OP", "object": "path-a", "target": "path-a"})
        self.assertEqual((v["verdict"], v["by"]), (rar.REFUSE, "form"))
        self.assertEqual(rec.asked, before)
        v = rec.decide({"actor": "alice", "operation": "FILE-WRITE", "object": "path-a"})
        self.assertEqual(v["cite"], "form:missing-coordinate")

    def test_two_outputs_only(self):
        w = world()
        rows, _, _ = rar.run_cases(w["record"], w["gen"][:200] + w["hand"])
        self.assertEqual(set(r[2] for r in rows), {rar.ALLOW, rar.REFUSE})


class TestNarrowings(unittest.TestCase):
    """NOTE[CC11A] D18 (mtr :9585 step 1, archi :9585): the grants are BORN INSIDE THE BOUND as their first and only rows; the constitutional constraints are the latest rows of the decide-rule region;
    the later-row shape stays for the narrowings the law makes (the survival rows) and a narrowing beside a wide region in force is refused by name."""

    def test_the_grants_are_born_inside_the_bound_as_their_first_and_only_rows(self):
        w = world()
        book = w["record"].book
        self.assertEqual((book.retires, book.narrows), ({}, {}), "no wide row is retired and no row narrows another")
        later = set([rar.DECIDE_DRAFT_REGION])       # the decide-rule region's later rows (the three grants' survival rows left with the stored mode, AWIG-SV1 PART 2A)
        for rule in book.order:
            if rule not in later:
                self.assertEqual(len(book.versions[rule]), 1, rule)
        v = book.versions["GRANT/FILE-WRITE/human"]
        # was: the object class typed 'OBJ.path@human'. Now READ from the side file: the grant's first row names the object class its scope row names, and that class is the sight class the actor's view holds (its class row says 'held by VIEW.<actor class>')
        scope = dict((r[2], r[3]) for r in w["side"] if r[0] == "scope" and r[1] == "GRANT/FILE-WRITE/human")
        self.assertEqual(dict(v[0][1])["object"], scope["object"])
        note = [r[4] for r in w["side"] if r[0] == "class" and r[1] == scope["object"]][0]
        self.assertIn("held by VIEW." + scope["actor"].split("CAT.")[1], note)
        self.assertFalse([r for r in book.order if r.startswith("GRANT/REVIEW/")])
        boxes = [r for r in book.order if r.startswith("SOP/REVIEW/")]
        self.assertEqual(len(boxes), sum(len(rar.ACTORS_BY_CAT[c]) for c in rar.CATS))
        for r in boxes:
            self.assertEqual(len(book.versions[r]), 1, r)

    def test_a_thing_no_view_holds_lies_outside_the_grant_from_its_first_row(self):
        w = world()
        rec = w["record"]
        pt = {"actor": "alice", "operation": "FILE-WRITE", "object": "f9", "target": "f9"}          # NOTE[SW6E-B4A2] the situation axis sit.perm-value left the record (mtr [M3])
        first = rec.position_of(rar.DECIDE, "GRANT/FILE-WRITE/human", 0)
        for at in (first + 1, None):
            self.assertEqual(rec.decide(pt, at)["verdict"], rar.REFUSE)
        pt["actor"] = "SYSTEM"
        self.assertEqual(rec.decide(pt)["verdict"], rar.REFUSE, "a thing of a declared other world lies outside the openness grant for every actor class; sight alone gives no act (archi :12292)")

    def test_the_decision_region_holds_no_root_neg_6_step_the_contradiction_check_is_the_operations_own(self):
        """RE-CUT (BUILD 5C): the ROOT-NEG-6 step of the region (its cite row, its decision row and its one scope row sit.conflict-check=run) left; the contradiction check is archi's CHECK row of DECIDE-DRAFT (cited ROOT-NEG-6), read at the decider's form."""
        w = world()
        rec = w["record"]
        v = rec.book.versions["RULE-MAKING/DECIDE-DRAFT"]
        self.assertEqual(len(v), 1)          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was 7 (the founding row and six rows, one for each class of drafts that carried a bound); the region stands in ONE version over DRAFTS.decidable, and the bounds it carried are the six CHECK rows of DECIDE-DRAFT (sitting 2). Kept: the region holds no ROOT-NEG-6 step and decides the point d1
        self.assertNotIn("ROOT-NEG-6", rec.book.cites["RULE-MAKING/DECIDE-DRAFT"])
        pt = {"actor": "owner", "operation": "DECIDE-DRAFT", "object": "d1", "target": "d1"}
        self.assertEqual(rec.decide(pt, v[0][0] + 1)["verdict"], rar.ALLOW)             # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was v[1][0]: at the line after the region's one row the point is held
        self.assertEqual(rec.decide(pt)["verdict"], rar.ALLOW)

    def test_the_constraints_are_the_latest_rows_of_the_decide_rule_region_each_with_its_class_of_drafts(self):
        w = world()
        rec = w["record"]
        v = rec.book.versions[rar.DECIDE_DRAFT_REGION]
        self.assertEqual([dict(sc)["object"] for _, sc, _ in v], ["DRAFTS.decidable"])          # BUILD 5C: the ROOT-NEG-6 row (the second OBJ.record) left
        for law in ("SIGHT-IS-LAW", "SOP", "L07", "PACK-SCOPE", "OWNER-SETTINGS", "FULL-AUTO-LONGEVITY", "ROOT-NEG-3"):          # BUILD 5C: ROOT-NEG-6 is the CHECK row's cite, no cite of the region
            self.assertIn(law, rec.book.cites[rar.DECIDE_DRAFT_REGION])
        self.assertEqual((dict(v[-1][1])["actor"], dict(v[-1][1])["operation"]), (rar.RULE_MAKERS, "DECIDE-DRAFT"))      # NOTE[CC11A] D19 the rule-making region's actor set
        # the region is the rule-making region (z): no grant of the law is a later row of it. AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: the six later rows (each narrowed the class before it) left; the narrowing chain is the generator's own model (its seven classes, kept as the oracle), and the decider reads the same four bounds as CHECK rows (the p4b module pins their equality draft by draft)
        model = w["model"]
        sets = [frozenset(model.sets[c]) for c in (rar.DRAFTS_SIGHT, rar.DRAFTS_SOP, rar.DRAFTS_L07, rar.DRAFTS_PACK, rar.DRAFTS_NOT_OWNER_ONLY, rar.DRAFTS_ATTENUATED)]
        self.assertTrue(sets[5] <= sets[4] <= sets[3] <= sets[2] <= sets[1] <= sets[0])
        self.assertTrue(sets[4] < sets[3], "the seventh row leaves the owner-only drafts out")
        self.assertTrue(sets[5] < sets[4], "the fifth clause leaves the delegation whose object class lies outside out")
        lrec, _at = rar.loop_world_of(rec.lines, rec.table)
        at = lrec.next_position()
        self.assertTrue(lrec.member("DRAFTS.decidable", rar.DRAFT_NONHUMAN, "object", at=at), "the decide-rule class holds the draft with a non-human successor: the L07 bound is a CHECK row, read at the form (p4b), no class of drafts")
        self.assertFalse(model.flags[rar.DRAFT_NONHUMAN][2] or model.flags[rar.DRAFT_SELF][1], "the oracle: that draft lacks L07, the self-review draft lacks SOP")

    def test_the_drafts_that_lack_a_bound_are_refused_by_l4_at_the_decision_row_and_the_good_one_is_allowed(self):
        w = world()
        rec = w["record"]
        hand = dict((c.id, c) for c in w["hand_all"])
        waits = lambda i: dict(w["listed"]).get(i, "").startswith("waits for the form's reading")
        asked = [i for i in ("C43a", "C43b", "C43c", "C43d", "C43f") if i in hand]
        got = dict((i, rar.case_verdict(rec, hand[i])) for i in asked)
        self.assertEqual((got["C43a"]["verdict"], got["C43a"]["cite"]), (rar.ALLOW, rar.DECIDE_DRAFT_REGION))
        for i in asked[1:]:
            self.assertEqual((got[i]["verdict"], got[i]["cite"], got[i]["by"]), (rar.REFUSE, rar.LAW_DEFAULT, "membership"), i)
        for i in set(("C43a", "C43b", "C43c", "C43d", "C43f")) - set(asked):          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: a case whose draft lacks a bound waits for the form's reading of the draft checks (listed, named); its answer is the CHECK rows', read over the copy and pinned draft by draft in p4b
            self.assertTrue(waits(i), i)
        self.assertTrue(any(not all(f[:4]) for f in w["model"].flags.values()), "the drafts that lack a bound are among those the oracle reads (the check can fail)")
        cls = dict((c, frozenset(w["model"].sets[c])) for c in rar.DRAFT_CLASSES)
        T, F = True, False
        #                  sight sop l07 pack not-owner-only attenuated duty survival
        PLAIN, DUTY = (T, T, T, T, T, T, F, F), (T, T, T, T, F, F, T, F)
        want = {rar.DRAFT_OK: PLAIN, rar.DRAFT_WIDE: (F, F, F, F, F, F, F, F), rar.DRAFT_SELF: (T, F, F, F, F, F, F, F), rar.DRAFT_NONHUMAN: (T, T, F, F, F, F, F, F),
                rar.DRAFT_PACK_W1: PLAIN, rar.DRAFT_PACK_W2: PLAIN, rar.DRAFT_PACK_ROOT: PLAIN, rar.DRAFT_PACK_Z: (T, T, T, F, F, F, F, F), rar.DRAFT_PACK_HAND: (T, T, T, F, F, F, F, F),
                rar.DRAFT_DUTY_RECORD: DUTY, rar.DRAFT_DUTY_DEPTH: DUTY, rar.DRAFT_DUTY_LOW: DUTY, rar.DRAFT_DUTY_OFF: (T, T, T, T, F, F, F, F), rar.DRAFT_DUTY_GATE: (T, T, T, T, F, F, F, F),
                rar.DRAFT_DELEG_W1: PLAIN, rar.DRAFT_DELEG_BOB: PLAIN, rar.DRAFT_SUB_W1: PLAIN, rar.DRAFT_SUB_ROOT: PLAIN, rar.DRAFT_DELEG_UNB: (T, T, T, T, T, F, F, F),
                rar.DRAFT_DUTY_DEPTH_W1: DUTY, rar.DRAFT_DUTY_DEPTH_W2: DUTY, rar.DRAFT_DUTY_RECORD_W1: DUTY,          # D27 the duty rows for a region
                rar.DRAFT_DELEG_DEPTH_W1: (T, T, T, T, T, F, T, F), rar.DRAFT_SUB_DEPTH_W1: (T, T, T, T, T, F, T, F)}       # D27 delegations inside the owner's settings
        flags = dict((d, tuple(d in cls[c] for c in rar.DRAFT_CLASSES) + (False,)) for d in want)          # the eighth class, the survival drafts, left with the mode (AWIG-SV1 PART 2A)
        self.assertEqual(flags, want)
        # the drafts are rule blocks awaiting a decision: no decide row, so none is in force
        self.assertEqual(sorted(r for r in rec.book.undecided if r.startswith("DRAFT/")), sorted(want))
        self.assertFalse([r for r in rec.book.order if r.startswith("DRAFT/")])

    def test_every_rule_the_law_decides_is_born_inside_the_bound_read_a_second_way(self):
        w = world()
        rec, model = w["record"], w["model"]
        n, mism, viol = rar.bound_report(rec, model)
        self.assertGreater(n, 400)
        self.assertEqual((mism, viol), ([], HELD_NOT_BOUND))
        # a second reading, written here and not in the tool: the object set of every decided rule that is not the rule-making region lies in the view of its actor class
        book = rec.book
        lrec = rec.loop_world()[0]
        checked = 0
        for rule in book.order:
            if book.cites[rule][0] == "CAP-IS-LAW":
                continue
            sc = dict(book.versions[rule][0][1])
            obj = rec.sets["object"][sc["object"]] - frozenset([sc["object"]])
            told = lrec.computed_by(sc["object"], "object", None)
            if told is not None and told[0] == "world":          # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b): a class told by a world lists no member row; its set is the evaluator's (the things whose recorded chain reaches the world, read from the one decider's record of these rows)
                obj = frozenset(x for x in lrec.things("object") if told[1] in lrec.chain(x, "object", (), None)) - frozenset([sc["object"]])
            if sc["object"] in lrec._meet or sc["object"] in lrec._less:          # [SW6E-P4A re-cut]: a meet and a class less a class list no member row; their set is the decider's one reading of them (the things of the axis that it holds in them)
                obj = frozenset(x for x in lrec.things("object") if lrec.member(sc["object"], x, "object")) - frozenset([sc["object"]])
            obj = obj or frozenset([sc["object"]])
            actor = sc["actor"]
            view = rar.VIEW_OF_ACTOR_CLASS.get(actor) or rar.VIEW_OF_ACTOR_CLASS["CAT." + model.actor_class[actor]]
            self.assertLessEqual(obj, frozenset(model.view_members[view]), rule)
            checked += 1
        self.assertGreater(checked, 400)
        g17 = [c for c in w["gen"] if c.id.startswith("G17.")]
        self.assertEqual(len(g17), len(model.decided_drafts))
        rows, red, holes = rar.run_cases(rec, g17)
        self.assertEqual((red, holes), (HELD_RED, []), "every rule's decide-draft act answers as written, but the one held red")
        duty = set([rar.RECORD_FLOOR_RULE, rar.DEPTH_FLOOR_RULE])           # NOTE[CC11A] D21 D23 the body's duty rows through the owner-only row, the regions of the body's mode through the survival region, every other rule the decide-rule region
        for r in rows:
            if r[0] in HELD_RED:
                continue          # the held case reads REFUSE L4: it names no region to compare
            rid = r[0][len("G17."):]
            self.assertEqual(r[3], rar.TABLE_SETTINGS_REGIONS if rid in ("SETTINGS/CREATE-RULE", "SETTINGS/DECIDE-DRAFT", "SETTINGS/RETIRE-RULE") else rar.DECIDE_DRAFT_REGION, r[0])          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was SETTINGS_REGION for the two floors and the SETTINGS rules. The region RULE-MAKING/DECIDE-DRAFT/SETTINGS left (archi's draft 2, gap (c)); the owner's decision of the owner-only drafts of the laid SETTINGS rules (archi :12568) cites the owner's region over his own regions (mtr :13531 (2)), and every other rule the one decide-rule region (the two floors stand in its class: they are decided by it)

    def test_sop_boxes_are_born_as_first_rows_and_no_wide_review_grant_stands(self):
        w = world()
        rec = w["record"]
        pt = {"actor": "alice", "operation": "REVIEW", "object": "x2", "target": "x2"}          # BUILD 5C: the SOP check is the operation's own, read at the form; the box excludes the object as before
        first = rec.position_of(rar.DECIDE, "SOP/REVIEW/alice", 0)
        for at in (first + 1, None):
            self.assertEqual(rec.decide(pt, at)["verdict"], rar.REFUSE)
        pt["actor"] = "bob"
        self.assertEqual(rec.decide(pt)["verdict"], rar.ALLOW)

    def test_a_retired_rule_is_not_in_force_after_its_retirement_row(self):
        # the mechanism stays for the narrowings the law makes: a row appended to a copy of the side file
        w = world()
        text = w["committed"].rstrip("\n") + "\n" + "\t".join(("retire", "SOP/REVIEW/bob", "-", "-", "-")) + "\n"
        book = rar.build_record(text)[0].book
        r = "SOP/REVIEW/bob"
        ret = book.retires[r][0]
        self.assertIsNotNone(book.scope_at(r, ret))              # still in force at its own retirement line
        self.assertIsNone(book.scope_at(r, ret + 1))

    def test_the_makers_exclusion_is_computed_from_the_link_rows_a_second_way(self):
        w = world()
        rec, model = w["record"], w["model"]
        links = dict(rec.made_by)
        self.assertEqual(links, {"x2": "alice", "x3": "bob"})
        lrec, _at = rar.loop_world_of(rec.lines, rec.table)          # [SW6E-P4A re-cut from rec.sets["object"][cls]: the class is the kind held by the view less the things whose own rows state 'made by a' and lists no member; the decider's one reading holds what it holds]
        for a in model.all_actors:
            cls = "OBJ.object@%s~%s" % (model.actor_class[a], a)
            for obj, maker in links.items():
                self.assertEqual(lrec.member(cls, obj, "object"), maker != a, "%s %s" % (cls, obj))

    # RETIRED 15 Dec 2026 with board :13802 (mtr's word, by mgr's hand): test_c43e_is_superseded_and_runs_as_its_cases_and_c43i_runs; its own setup read a file that left with the old part (commit 1601195e6); its property is guarded elsewhere: the making's output: the side file sha256 b6207a60... equal across the removal and the copy's check rc 0


class TestTwoAxes(unittest.TestCase):
    # NOTE[CC11A] D8 D9 D10 the script re-run: every probe of the re-run is a test here

    @staticmethod
    def _members(rec, axis, cls):
        """The things linked to the class: the store's set for a class also holds the class thing itself (a thing is a region of itself alone)."""
        return rec.sets[axis][cls] - frozenset([cls])

    @staticmethod
    def _ops_file_names():
        names = []
        for ln in read(rar.SIDE_OPS_PATH).split("\n"):
            if not ln.strip() or ln.startswith("#") or ln.startswith("id\t"):
                continue
            n = ln.split("\t")[1].split(" (")[0].strip()
            names.append(n)
        return names

    def test_every_operation_of_the_operations_side_file_is_an_operation_of_the_list_with_its_grant(self):
        w = world()
        names = self._ops_file_names()
        self.assertEqual(len(names), len(set(names)), "one row per operation name")
        book = w["record"].book
        pack_names = [o.name for o in w["pack"].ops]
        left_out = set(x for r in rar.law_table_rows() if r["row"] == rar.ROW_NARROW for x in rar._cells(r["narrows"]))
        for n in names:
            self.assertTrue(n in pack_names or n in rar.EXTRA_OPS, n)       # NOTE[CC11A] D11 the three named acts have hand regions, not a grant per class
            self.assertTrue(w["record"].is_thing("operation", n), n)
            if n in rar.OWNER_ONLY_OPS or n in rar.EXTRA_OPS:
                continue
            if n == "REVIEW":          # D18 born as SOP's per-actor boxes, not a grant per class
                self.assertTrue([r for r in book.versions if r.startswith("SOP/REVIEW/")])
                continue
            for c in w["model"].actor_cats(w["pack"].op_by_name[n]):
                if "GRANT/%s/%s" % (n, c) in left_out:          # the table's NARROW rows leave this grant out (read from the table, none typed here)
                    self.assertNotIn("GRANT/%s/%s" % (n, c), book.versions, n)
                    continue
                self.assertIn("GRANT/%s/%s" % (n, c), book.versions, n)
        for n in ("ACT-KIND-01", "ACT-KIND-12", "INCARNATION-LOAD", "INCARNATION-END", "CREATE-OP", "FOUND-STORE"):
            self.assertIn(n, names)

    def test_a_new_operation_is_allowed_to_each_actor_class_and_to_no_actor_without_a_class(self):
        w = world()
        rec = w["record"]
        for c in rar.CATS:
            a = rar.ACTORS_BY_CAT[c][0]
            v = rec.decide({"actor": a, "operation": "INCARNATION-LOAD", "object": "record-a", "target": "record-a"})
            self.assertEqual((v["verdict"], v["cite"]), (rar.ALLOW, "GRANT/INCARNATION-LOAD/%s" % c))
        v = rec.decide({"actor": "xa", "operation": "INCARNATION-LOAD", "object": "record-a", "target": "record-a"})
        self.assertEqual((v["verdict"], v["cite"]), (rar.REFUSE, rar.LAW_DEFAULT))

    def test_the_three_named_acts_are_operations_of_the_list_and_their_one_region_is_the_founding_rules_own(self):
        # NOTE[CC11A] D12 WRITE-ACTIVITY, owner-tunnel-consumer, external-tunnel-consumer: rows of the law, each with ONE region, the hand region, no grant per actor class beside it
        w = world()
        pack, book, rec = w["pack"], w["record"].book, w["record"]
        self.assertEqual(sorted(rar.HAND_REGION_OPS), sorted(pack.hand_ops))
        self.assertEqual(len(pack.ops), 126)                   # the operations file's 126 rows less AMEND-OP, which it does not hold: 123 + 3
        self.assertEqual(pack.side_extra and len(pack.side_extra), 24)
        for n, rule in rar.HAND_REGION_OPS.items():
            op = pack.op_by_name[n]
            self.assertTrue(op.extra)
            self.assertEqual(op.tier, "ordinary")              # never joined AMEND-OP's object class, as at the :9467 close
            self.assertNotIn(n, w["model"].owner_tier_ops)
            self.assertTrue(rec.is_thing("operation", n), n)
            self.assertFalse([r for r in book.order if r.startswith("GRANT/%s/" % n)], n)
            regions = [r for r in book.order if dict(book.versions[r][0][1])["operation"] == n and book.versions[r][0][2] == rar.OUT_PERMIT]
            self.assertEqual(regions, [rule], n)               # exactly one permission is the operation's region, the founding rule's own
            duties = [r for r in book.order if dict(book.versions[r][0][1])["operation"] == n and book.versions[r][0][2] != rar.OUT_PERMIT]
            self.assertEqual(duties, [rar.RECORD_FLOOR_RULE] if n == rar.RECORD_OP else [], n)       # NOTE[CC11A] D21 the body's record-level floor row, an obligation over the recording act
            self.assertEqual(len(book.versions[rule]), 1)      # born inside the sight bound: its first and only row (D18)

    def test_the_hand_regions_name_the_actor_the_founding_rules_text_names(self):
        w = world()
        book = w["record"].book
        want = {"SYS-RECORD": "SYSTEM", "OWNER-TUNNEL": "OWNERS", "EXTERNAL-TUNNEL": "EXTERNAL-SENDERS"}
        for rule, actor in want.items():
            self.assertEqual(dict(book.versions[rule][0][1])["actor"], actor)
            self.assertEqual(dict(book.versions[rule][0][1])["operation"], [n for n, r in rar.HAND_REGION_OPS.items() if r == rule][0])

    def test_a_grant_per_actor_class_for_the_three_acts_would_turn_their_own_cases_red(self):
        # the cases decide D12: C13b (alice, owner tunnel) and C14b (unverified identity) and the generated G12 cases; plant 11 is the same probe on the side file
        w = world()
        ok, rep = plants_once()
        line = [x for x in rep if x.startswith("PLANT 11")][0]
        self.assertIn("red (as it must be)", line)
        self.assertIn("C13b", line)

    def test_the_generated_cases_of_the_three_acts_read_their_own_regions(self):
        w = world()
        cases = [c for c in w["gen"] if c.id.startswith("G12.")]
        self.assertGreater(len(cases), 25)
        rows, red, holes = rar.run_cases(w["record"], cases)
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r) for r in rows)
        self.assertEqual(got["G12.WRITE-ACTIVITY.rule"][3], "SYS-RECORD")
        self.assertEqual(got["G12.owner-tunnel-consumer.rule"][3], "OWNER-TUNNEL")
        self.assertEqual(got["G12.external-tunnel-consumer.rule"][3], "EXTERNAL-TUNNEL")
        self.assertEqual(got["G12.owner-tunnel-consumer.actor.alice"][2], rar.REFUSE)
        self.assertEqual(got["G12.WRITE-ACTIVITY.actor.PC_RUNTIME"][2], rar.REFUSE)       # the system class is not named by the rule: SYSTEM is

    def test_the_ops_file_without_the_three_names_changes_nothing_a_hand_region_holds(self):
        # a 123-row operations file (the three rows removed) still gives their regions: the operation things come from EXTRA_OPS
        import tempfile
        keep = [ln for ln in read(rar.SIDE_OPS_PATH).split("\n") if not (ln.split("\t")[1:2] and ln.split("\t")[1].split(" (")[0].strip() in rar.HAND_REGION_OPS)]
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ops.tsv")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(keep))
            pack = rar.Pack(side_ops_path=path)
            self.assertEqual(len(pack.ops), 123)
            gen, model = rar.generate(pack)
            record, rows, lines, side = rar.build_record(gen)
            for n, rule in rar.HAND_REGION_OPS.items():
                self.assertTrue(record.is_thing("operation", n), n)
                self.assertIn(rule, record.book.versions)

    def test_the_successor_is_the_human_class_on_all_three_succession_operations(self):
        # NOTE[CC11A] D13 DESIGNATE-SUCCESSOR (object), ACCEPT-SUCCESSION (actor), HANDOVER (target)
        w = world()
        rec, model = w["record"], w["model"]
        humans = frozenset(rar.ACTORS_BY_CAT["human"])
        self.assertEqual(self._members(rec, "object", rar.SUCCESSOR_OBJECT_CLASS), humans)
        for pos, sc, oc in rec.book.versions["L21/DESIGNATE-SUCCESSOR"]:
            self.assertTrue(dict(sc)["object"].startswith(rar.SUCCESSOR_OBJECT_CLASS))
            self.assertEqual(dict(sc)["target"], rar.HANDOVER_TARGET_CLASS)
            self.assertEqual(dict(sc)["actor"], "OWNERS")
        for a in model.all_actors + rar.NO_CLASS_ACTORS:
            human = a in humans
            v = rec.decide({"actor": "owner", "operation": "DESIGNATE-SUCCESSOR", "object": a, "target": a})
            self.assertEqual(v["verdict"], rar.ALLOW if human else rar.REFUSE, "DESIGNATE-SUCCESSOR %s" % a)
            if not human:
                self.assertEqual((v["cite"], v["by"]), (rar.LAW_DEFAULT, "membership"), a)
            v = rec.decide({"actor": a, "operation": "ACCEPT-SUCCESSION", "object": "system:succession", "target": "system:succession"})          # the definition's constant object (PART LT-C), not the fixture
            self.assertEqual(v["verdict"], rar.ALLOW if human else rar.REFUSE, "ACCEPT-SUCCESSION %s" % a)
            if not human:
                self.assertEqual((v["cite"], v["by"]), (rar.LAW_DEFAULT, "membership"), a)
            v = rec.decide({"actor": "owner", "operation": "HANDOVER", "object": "root-authority", "target": a})
            self.assertEqual((v["verdict"], v["cite"], v["by"]), (rar.REFUSE, rar.LAW_DEFAULT, "membership"), "HANDOVER %s: a successor is the fold's, never the act's target (R14)" % a)

    def test_accept_succession_has_one_region_the_human_class_and_revoke_succession_is_unchanged(self):
        w = world()
        book = w["record"].book
        self.assertEqual([r for r in book.order if r.startswith("GRANT/ACCEPT-SUCCESSION/")], ["GRANT/ACCEPT-SUCCESSION/human"])
        self.assertEqual(dict(book.versions["GRANT/ACCEPT-SUCCESSION/human"][0][1])["actor"], "CAT.human")
        self.assertEqual([r for r in book.order if r.startswith("GRANT/REVOKE-SUCCESSION/")], [])
        self.assertEqual(dict(book.versions["L21/REVOKE-SUCCESSION"][0][1])["actor"], "OWNERS")

    def test_c16c_to_c16f_are_run_checked_cases_and_agree_with_the_text(self):
        w = world()
        hand = dict((c.id, c) for c in w["hand_all"])
        rows, red, holes = rar.run_cases(w["record"], [hand[c] for c in ("C16c", "C16d", "C16e", "C16f")])
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r) for r in rows)
        self.assertEqual([got[c][1:3] for c in ("C16c", "C16d", "C16e", "C16f")],
                         [("ALLOWED", rar.ALLOW), ("REFUSED", rar.REFUSE), ("ALLOWED", rar.ALLOW), ("REFUSED", rar.REFUSE)])
        for c in ("C16d", "C16f"):
            self.assertEqual((got[c][3]), rar.LAW_DEFAULT)

    def test_the_mode_dimension_is_content_of_the_law_and_moves_no_frozen_word(self):
        # NOTE[CC11A] D17 archi :9531 (1): the dimension is a row of the law (W10), not a word; the frozen sources hold no line of it, before or after this build
        frozen = ["design/79-THE-FOUNDATION-AS-FORMULAS.md", "planning/method/AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv",
                  "planning/method/AWIG-TERM-NESTING-v0.5-2026-11-06.tsv", "tools/constitution/words.py"]
        for rel in frozen:
            text = read(os.path.join(REPO, *rel.split("/")))
            self.assertIsNone(re.search(r"\bsurviv|\bmodes?\b|degraded", text, re.I), rel)
        # no operation of the pack is a survival act (function-shed, survival-seal): the descent plan's rows are not written here
        self.assertFalse([o.name for o in world()["pack"].ops if "shed" in o.name or "seal" in o.name])


    def test_the_z_rows_are_read_by_command_from_the_pack(self):
        import json
        w = world()
        data = json.loads(read(rar.PACK_PATH))
        want = []
        for step in data["steps"]:
            for r in step["records"]:
                if r["action"] == "CREATE-RULE":
                    for x in r["payload"].get("protected_packs") or []:
                        if x not in want:
                            want.append(x)
        self.assertTrue(want)
        self.assertEqual(w["pack"].z_packs(), want)
        self.assertEqual(self._members(w["record"], "object", rar.PACKS_Z), frozenset(want))

    def test_amend_packs_object_and_target_leave_out_the_z_rows_at_every_row_of_every_region(self):
        w = world()
        rec, model = w["record"], w["model"]
        z = set(model.z_packs)
        self.assertTrue(z)
        self.assertEqual(self._members(rec, "object", rar.PACKS_NOT_Z), frozenset(model.members["name"]) - z)
        self.assertTrue(self._members(rec, "object", rar.PACKS_NOT_Z))                       # not an empty class
        for c in rar.CATS:
            vers = rec.book.versions["GRANT/AMEND-PACK/%s" % c]
            self.assertEqual(len(vers), 1)           # born inside the bound: its first and only row
            for pos, sc, oc in vers:
                self.assertTrue(dict(sc)["object"].startswith(rar.PACKS_NOT_Z))
                self.assertEqual(dict(sc)["target"], rar.TGT_PACKS_NOT_Z)
                self.assertFalse(self._members(rec, "object", dict(sc)["object"]) & z, dict(sc)["object"])
                self.assertFalse(self._members(rec, "target", dict(sc)["target"]) & z)

    def test_an_amendment_naming_any_z_row_is_refused_by_membership_and_a_pack_that_is_no_z_row_is_allowed(self):
        w = world()
        rec = w["record"]
        for z in w["model"].z_packs:
            for a in ("owner", "alice", "ag1", "prog1", "SYSTEM"):
                for at in (None, rec.position_of(rar.DECIDE, "GRANT/AMEND-PACK/%s" % rar.CATS[0], 0) + 1):
                    v = rec.decide({"actor": a, "operation": "AMEND-PACK", "object": z, "target": z}, at)
                    self.assertEqual((v["verdict"], v["cite"], v["by"]), (rar.REFUSE, rar.LAW_DEFAULT, "membership"), "%s %s %s" % (z, a, at))
        v = rec.decide({"actor": "owner", "operation": "AMEND-PACK", "object": "pk1", "target": "pk1"})
        self.assertEqual((v["verdict"], v["cite"]), (rar.ALLOW, "GRANT/AMEND-PACK/human"))

    def test_handovers_target_is_its_object_and_a_successor_as_the_target_is_refused_by_membership(self):
        # SW6E PART SA-2 (archi's draft 5, row L21/HANDOVER, R14): the definition names no target input, so the target is the object; the successor is the fold's situation (sit.successor-accepted), never a class on the act's target
        w = world()
        rec = w["record"]
        for pos, sc, oc in rec.book.versions["L21/HANDOVER"]:
            sc = dict(sc)
            self.assertEqual(sc["target"], sc["object"], "HANDOVER's target is its object")
            self.assertNotEqual(sc["target"], rar.HANDOVER_TARGET_CLASS)
            self.assertEqual(sc["actor"], "OWNERS")
        model = w["model"]
        for a in model.all_actors + rar.NO_CLASS_ACTORS:
            v = rec.decide({"actor": "owner", "operation": "HANDOVER", "object": "root-authority", "target": a})
            self.assertEqual((v["verdict"], v["cite"], v["by"]), (rar.REFUSE, rar.LAW_DEFAULT, "membership"), a)
        # control and plant: the generated case that asks the object as the target is answered as written; the same point with a human successor as the target is red against it
        hc = [c for c in w["gen"] if c.id == "G1.HANDOVER.owner"][0]
        self.assertEqual(hc.point["target"], hc.point["object"])
        self.assertEqual(rar.run_cases(rec, [hc])[1:], ([], []))
        for a in rar.ACTORS_BY_CAT["human"]:
            made = rar.Case("PLANT.handover-successor-%s" % a, "plant", dict(hc.point, target=a), hc.at, "ALLOWED", "plant")
            self.assertEqual(rar.run_cases(rec, [made])[1], [made.id], "the plant: a successor as the target turns red")

    def test_c15b_and_c16b_are_run_checked_cases_and_refused_by_membership(self):
        w = world()
        hand = dict((c.id, c) for c in w["hand_all"])
        for cid in ("C15a", "C15b", "C16a", "C16b", "C40c"):
            self.assertIn(cid, hand)
            self.assertNotEqual(hand[cid].role, "info", cid)
        rows, red, holes = rar.run_cases(w["record"], [hand[c] for c in ("C15a", "C15b", "C16a", "C16b", "C40c")])
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r) for r in rows)
        self.assertEqual((got["C15b"][1], got["C15b"][2], got["C15b"][3]), ("REFUSED", rar.REFUSE, rar.LAW_DEFAULT))
        self.assertEqual((got["C16b"][1], got["C16b"][2], got["C16b"][3]), ("REFUSED", rar.REFUSE, rar.LAW_DEFAULT))
        self.assertEqual((got["C40c"][1], got["C40c"][2]), ("ALLOWED", rar.ALLOW))
        self.assertEqual(got["C15a"][1], "NONE")          # the text only forbids: read and listed, never red
        self.assertEqual(got["C16a"][1], "NONE")

    def test_the_cases_file_is_unchanged_in_its_answers_for_the_two_cases(self):
        w = world()
        rows = dict((r["case"], r) for r in rar.read_tsv(os.path.join(w["evidence"], "CASES.tsv")))
        self.assertEqual(rows["C15b"]["text_answer"], "REFUSED")
        self.assertEqual(rows["C16b"]["text_answer"], "REFUSED")
        self.assertIn("pure-agentic", rows["C16b"]["ground"])
        self.assertIn("audit floor", rows["C15b"]["ground"])


class TestFilterSuccessorMode(unittest.TestCase):
    """mtr :9539 (3), (4), (6): the filter's outside source, the successor axis, the body's mode; every probe of the run is a test here."""

    @staticmethod
    def _members(rec, axis, cls):
        return rec.sets[axis][cls] - frozenset([cls])

    def _hand(self, *ids):
        w = world()
        hand = dict((c.id, c) for c in w["hand_all"])
        return [hand[i] for i in ids]

    # ---- (3) NET-LAW-FILTER's actor axis is read from its text
    def test_the_text_of_the_filter_names_the_outside_source_and_a_text_that_does_not_is_refused_by_name(self):
        self.assertTrue(world()["pack"].outside_source_named())
        p2 = rar.Pack()
        for rr in p2.rules:
            if rr["id"] == rar.FILTER_RULE:
                rr["payload"]["text"] = rr["payload"]["text"].replace("HANDS US A FACT", "gives a thing")
        self.assertFalse(p2.outside_source_named())
        with self.assertRaises(rar.RulesRefused) as cm:
            rar.generate(p2)
        self.assertEqual(cm.exception.name, rar.TEXT_NAMES_NO_SOURCE)

    def test_the_filter_has_one_region_of_its_own_and_its_actor_axis_is_the_outside_source_class(self):
        rec = world()["record"]
        rids = [r for r in rec.book.order if r.startswith(rar.FILTER_RULE + "/")]
        self.assertEqual(rids, ["NET-LAW-FILTER/SOCKET-CONNECT"])
        first = dict(rec.book.versions[rids[0]][0][1])
        self.assertEqual((first["actor"], first["operation"]), (rar.OUTSIDE_CLASS, "SOCKET-CONNECT"))
        self.assertEqual(self._members(rec, "actor", rar.OUTSIDE_CLASS), frozenset(rar.OUTSIDE_SOURCES))
        for axis in ("actor", "operation", "object", "target"):
            self.assertIn(axis, first)
        self.assertEqual(rec.book.cites[rids[0]][0], rar.FILTER_RULE)

    def test_l14_6_an_outside_actors_socket_connect_is_allowed_by_the_filters_region_and_nothing_else_widens(self):
        w = world()
        rec = w["record"]
        pt = {"actor": "cp1", "operation": "SOCKET-CONNECT", "object": "sk2", "target": "sk2"}          # BUILD 5C: no check is stated by a coordinate
        v = rec.decide(pt)
        self.assertEqual((v["verdict"], v["cite"], v["by"]), (rar.ALLOW, "NET-LAW-FILTER/SOCKET-CONNECT", "membership"))
        for c in self._hand("C37e", "C37f", "C37g"):         # refusals by MEMBERSHIP, not by form: the source and the socket are things of their axes (C37d, fail:1, states a check outside: LISTED by BUILD 5C, 'waits for the form's reading')
            v = rar.case_verdict(rec, c)
            self.assertEqual((v["verdict"], v["cite"], v["by"]), (rar.REFUSE, rar.LAW_DEFAULT, "membership"), c.id)
        # the inside classes keep their grants, an uncategorised actor that is no source is refused, and the source holds no other operation of the list
        for a in ("alice", "ag1", "prog1", "SYSTEM"):
            self.assertEqual(rec.decide(dict(pt, actor=a))["verdict"], rar.ALLOW, a)
        self.assertEqual(rec.decide(dict(pt, actor="xa"))["verdict"], rar.REFUSE)
        others = [c for c in w["gen"] if c.id.startswith("G15.") and c.expect == "REFUSED"]
        self.assertGreater(len(others), len(w["pack"].ops) - 2)
        rows, red, holes = rar.run_cases(rec, [c for c in w["gen"] if c.id.startswith("G15.")])
        self.assertEqual((red, holes), ([], []))

    def test_the_c37_cases_are_run_checked_and_agree_with_the_text(self):
        w = world()
        cs = self._hand("C37c", "C37e", "C37f", "C37g")          # C37d (fail:1) states a check outside: LISTED by BUILD 5C
        self.assertTrue(all(c.role == "" for c in cs))
        rows, red, holes = rar.run_cases(w["record"], cs)
        self.assertEqual((red, holes), ([], []))
        self.assertEqual([r[1:3] for r in rows], [("ALLOWED", rar.ALLOW)] + [("REFUSED", rar.REFUSE)] * 3)

    # ---- (4) the human-class successor axis
    def test_a_program_or_an_agent_as_successor_is_refused_by_membership_for_the_owner_too(self):
        w = world()
        rec = w["record"]
        for c in self._hand("C16g", "C16h", "C16i"):
            v = rar.case_verdict(rec, c)
            self.assertEqual((v["verdict"], v["cite"], v["by"]), (rar.REFUSE, rar.LAW_DEFAULT, "membership"), c.id)
        for a in ("prog1", "ag1", "peer1", "SYSTEM", "PC_RUNTIME", "surv", "cp1", "xa"):
            for pt in ({"actor": "owner", "operation": "DESIGNATE-SUCCESSOR", "object": a, "target": a},
                       {"actor": "owner", "operation": "HANDOVER", "object": "root-authority", "target": a},
                       {"actor": a, "operation": "ACCEPT-SUCCESSION", "object": "system-a", "target": "system-a"}):
                v = rec.decide(pt)
                self.assertEqual((v["verdict"], v["by"]), (rar.REFUSE, "membership"), (a, pt["operation"]))

    def test_the_successor_axis_stands_on_the_first_row_of_the_three_regions_so_no_wide_row_is_in_force_before_or_beside_it(self):
        # archi :9447 (4): a smaller region beside a wide one in force is refused; none of the three ever had a wide row
        rec = world()["record"]
        want = {"L21/DESIGNATE-SUCCESSOR": ("object", rar.SUCCESSOR_OBJECT_CLASS), "GRANT/ACCEPT-SUCCESSION/human": ("actor", "CAT.human")}
        for rid, (axis, cls) in want.items():
            for pos, sc, oc in rec.book.versions[rid]:
                self.assertTrue(dict(sc)[axis].startswith(cls), (rid, pos))
        for pos, sc, oc in rec.book.versions["L21/HANDOVER"]:
            self.assertEqual(dict(sc)["target"], dict(sc)["object"], ("L21/HANDOVER", pos, "its target is its object: no successor axis on it (SA-2, R14)"))
        for op in ("DESIGNATE-SUCCESSOR", "HANDOVER", "ACCEPT-SUCCESSION"):
            holders = [r for r in rec.book.order if dict(rec.book.versions[r][0][1]).get("operation") == op]
            self.assertEqual(len(holders), 1, (op, holders))
            self.assertEqual(rec.book.narrows.get(holders[0]), None)

    # ---- (6) the body's mode HAS LEFT (AWIG-SV1 PART 2A; archi :10341, :10427, mtr :10440, :10447)
    MODE_NAMES = ("SET-BODY-MODE", "sit.body-mode", "sit.SET-BODY-MODE.dot", "survival", "not-survival", "DOT.both", "BODY", "BODY@system", "TGT.body", "L21/SET-BODY-MODE", "SURVIVAL/SET-BODY-MODE/system",
                  "RULE-MAKING/DECIDE-DRAFT/SURVIVAL", "DRAFTS.survival", "DRAFTS.survival-descent", "DRAFT/delegation-survival", "set-mode")

    def test_no_row_of_the_stored_mode_its_act_or_its_rules_stands_in_the_side_file(self):
        w = world()
        cells = set(c for r in w["side"] for c in r[:4])
        for name in self.MODE_NAMES:
            self.assertNotIn(name, cells, name)
        self.assertEqual([r for r in w["side"] if r[0] == "set-mode"], [])
        for gone in ("SET_MODE", "MODE_AXIS", "DOT_AXIS", "SET_BODY_MODE", "SURVIVAL_NARROWED", "SYSTEM_DESCENT", "OWNER_SETS_MODE", "DRAFTS_SURVIVAL", "SURVIVAL_REGION", "WORLD_SURVIVAL"):
            self.assertFalse(hasattr(rar, gone), gone)
        self.assertEqual(set(rar.WORLDS) & set(("switch-on", "survival", "restored", "survival-delegated")), set())
        self.assertNotIn("set-mode", rar.BOOK_KINDS + rar.SIDE_KINDS)
        rec = w["record"]
        self.assertFalse(rec.is_thing("operation", "SET-BODY-MODE"))
        self.assertFalse(hasattr(rec.book, "mode_rows"))

    def test_the_three_grants_of_the_body_keep_no_condition_and_stand_at_all_times_as_their_rules_decide(self):
        rec = world()["record"]
        for op, o, extra in (("SESSION-OPEN", "session-a", {}), ("FILE-OPEN", "path-a", {}), ("GRANT", "grant-a", {})):          # NOTE[SW6E-B4A2] FILE-OPEN carries no situation now: sit.perm-value left the record (mtr [M3])
            rid = "GRANT/%s/system" % op
            self.assertEqual(len(rec.book.versions[rid]), 1, rid)          # the founding row only: no later row of a condition
            self.assertFalse([ax for ax in dict(rec.book.versions[rid][0][1]) if ax.startswith("sit.body")], rid)
            self.assertFalse([l for l in rec.book.cites[rid] if l.startswith("CONST-SURVIVAL")], rid)
            for a in rar.ACTORS_BY_CAT["system"]:
                v = rec.decide(dict({"actor": a, "operation": op, "object": o, "target": o}, **extra))
                self.assertEqual((v["verdict"], v["cite"]), (rar.ALLOW, rid), (op, a))

    def test_g13_is_the_bodys_own_session_open_file_open_and_grant_in_the_founding_world(self):
        w = world()
        g13 = [c for c in w["gen"] if c.id.startswith("G13.")]
        self.assertEqual(len(g13), 3 * (len(rar.ACTORS_BY_CAT["system"]) + 3))
        self.assertTrue(all(c.expect == "ALLOWED" and "_world" not in c.point for c in g13))
        rows, red, holes = rar.run_cases(w["record"], g13)
        self.assertEqual((red, holes), ([], []))
        self.assertEqual([c.id for c in w["gen"] if c.id.startswith("G16.")], [])          # the setting of the mode has no case

    def test_handover_create_rule_resolve_dispute_and_designate_hold_no_system_class_region_so_m29_m30_m32_are_l4(self):
        w = world()
        rec = w["record"]
        for op in rar.SURVIVAL_NO_REGION:
            for r in rec.book.order:
                for _, sc, _ in rec.book.versions[r]:
                    if dict(sc).get("operation") == op:
                        self.assertNotIn(dict(sc)["actor"], ("CAT.system", "SYSTEM"), (r, op))
        rows, red, holes = rar.run_cases(rec, [c for c in w["gen"] if c.id.startswith("G14.")])
        self.assertEqual((red, holes), ([], []))
        self.assertEqual(len(rows), len(rar.SURVIVAL_NO_REGION) * 3)          # the founding world only (AWIG-SV1 PART 2A)
        for c in self._hand("C22c", "C23c", "C24d"):
            v = rar.case_verdict(rec, c)
            self.assertEqual((v["verdict"], v["cite"]), (rar.REFUSE, rar.LAW_DEFAULT), c.id)

    def test_the_hand_cases_that_read_the_mode_are_repointed_or_superseded_and_no_case_row_is_deleted(self):
        # AWIG-SV1 PART 2A, mtr :10447: (i) a case whose answer does not hang on the mode is re-pointed to the founding world; (ii) a case whose answer hangs on the mode, its act or its rules is role=superseded with a note naming this part
        w = world()
        cases, listed = rar.hand_cases(w["pack"])
        run, lst = set(c.id for c in cases), dict(listed)
        ev = rar.evidence_dir()
        rows = dict((r["case"], r) for r in rar.read_tsv(os.path.join(ev, "CASES.tsv")))
        pts = dict((r["case"], r) for r in rar.read_tsv(os.path.join(ev, "CASE-POINTS.tsv")))
        for cid in ("C22c", "C23c", "C24d"):
            self.assertIn(cid, run)
            self.assertNotIn("world=", pts[cid]["situation"], cid)
        rows_, red, holes = rar.run_cases(w["record"], self._hand("C22c", "C23c", "C24d"))
        self.assertEqual((red, holes), ([], []))
        for cid in ('C24c', 'C25b', 'C25c', 'C25d', 'C42a', 'C42b', 'C42c', 'C42d', 'C42e', 'C42f', 'C47a', 'C47b', 'C49a', 'C49b'):
            self.assertIn(cid, rows, cid)                       # no case row is deleted
            self.assertEqual(pts[cid]["role"], "superseded", cid)
            self.assertNotIn(cid, run, cid)
            self.assertIn("AWIG-SV1 PART 2A", lst[cid], cid)

    def test_the_survival_laws_are_regions_or_key_lines_and_none_stands_owed_since_sv1_part_2b(self):
        w = world()
        rows, missing = rar.accounting(w["pack"], w["record"].book, w["key"])
        st = dict((r[0], r[1]) for r in rows)
        self.assertEqual(missing, [])
        # SV1 part 2B: the three laws owed by part 2A each stand as a KEY-RULES line now; no law stands owed, any other missing law stays red
        self.assertEqual([k for k, v in st.items() if v == "OWED"], [])
        self.assertEqual(rar.OWED_WITH_SV1_PART_2B, ())
        for rid in ("CONST-SURVIVAL-NO-PERSON-OR-VAULT", rar.SURVIVAL_ACT_RULE, "CONST-SURVIVAL-NO-INVENTED-AUTHORITY"):
            self.assertEqual(st[rid], "KEY", rid)
        self.assertEqual(st[rar.SWITCH_RULE], "REGION")
        self.assertEqual(st["NET-LAW-FILTER"], "REGION")
        for rid, case in (("CONST-SURVIVAL-NO-HANDOVER", "C22c"), ("CONST-SURVIVAL-NO-LAW-CHANGE", "C23c")):
            self.assertEqual(st[rid], "KEY")
            self.assertIn(case, w["key"][rid]["frozen_reading"], rid)
            self.assertNotIn("FORMULA STOP", w["key"][rid]["frozen_reading"], rid)


class TestPackScopeAndSettings(unittest.TestCase):
    """mtr :9615 (1), archi :9610 (PACK-SCOPE), :9604 and :9606 (the two settings); every probe of the run is a test here (NOTE[CC11A] D19 to D21)."""

    @staticmethod
    def _members(rec, axis, cls):
        return rec.sets[axis][cls] - frozenset([cls])

    def _hand(self, *ids):
        hand = dict((c.id, c) for c in world()["hand_all"])
        return [hand[i] for i in ids]

    # ---- PACK-SCOPE (D20)
    def test_the_packs_lie_in_worlds_by_nesting_links_and_each_class_by_world_names_its_source(self):
        w = world()
        rec, model = w["record"], w["model"]
        links = rec.links                                             # read back from the rows of the store
        self.assertEqual([x for x in links.nest["pk1"] if not x.startswith(rar.KIND_CLASS_PREFIX)], [rar.CHILD_WORLD])          # [SW6E-P4A re-cut: a pack is a case fixture of the kind name and takes its one kind link at its birth: its places are its world and its kind class]
        self.assertEqual([x for x in links.nest["pk9"] if not x.startswith(rar.KIND_CLASS_PREFIX)], [rar.WORLD_2])
        self.assertIn(rar.KIND_CLASS_PREFIX + "name", links.nest["pk1"])
        self.assertIn(rar.KIND_CLASS_PREFIX + "name", links.nest["pk9"])
        self.assertEqual(links.nest[rar.CHILD_WORLD], [rar.ROOT_WORLD])
        self.assertNotIn(rar.ROOT_WORLD, links.nest, "the root is placed in nothing (R16)")
        for x in model.members["name"]:
            self.assertIn(x, links.under(rar.ROOT_WORLD), x)      # every pack lies in the root (archi :9610 (2)); the walk is region_query.scan_below
        self.assertEqual(links.source[rar.PACKS_NOT_Z], rar.ROOT_WORLD)
        self.assertEqual(links.source[rar.PACKS_W1], rar.CHILD_WORLD)
        self.assertNotIn(rar.PACKS_HAND, links.source)
        z = self._members(rec, "object", rar.PACKS_Z)
        # a second reading, written here: the class by world holds the packs whose chain passes through its world, less the z packs
        packs = [x for x in model.members["name"] if x in links.under(links.source[rar.PACKS_NOT_Z])]
        self.assertEqual(self._members(rec, "object", rar.PACKS_NOT_Z), frozenset(packs) - z)
        self.assertEqual(self._members(rec, "object", rar.PACKS_W1), frozenset(["pk1"]))
        for c in rar.CATS:          # the grants' object classes (the classes their views hold) are classes by world of the root
            obj = dict(rec.book.versions["GRANT/AMEND-PACK/%s" % c][0][1])["object"]
            self.assertEqual(links.source[obj], rar.ROOT_WORLD, obj)

    def test_pack_scope_is_the_sixth_row_of_the_decide_rule_region_and_its_cases_read_their_answers(self):
        rec = world()["record"]
        v = rec.book.versions[rar.DECIDE_DRAFT_REGION]
        self.assertEqual([dict(sc)["object"] for _, sc, _ in v], ["DRAFTS.decidable"])          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was dict(v[4][1])["object"] == DRAFTS_PACK (the sixth row of seven); the region is ONE version and PACK-SCOPE is a CHECK row of DECIDE-DRAFT (cited), read at the form
        self.assertIn("PACK-SCOPE", rec.book.cites[rar.DECIDE_DRAFT_REGION])
        pk = frozenset(world()["model"].sets[rar.DRAFTS_PACK]) - frozenset([rar.DRAFTS_PACK])          # the oracle's class of the drafts that carry the four bounds (the class left)
        self.assertIn(rar.DRAFT_PACK_W1, pk)
        self.assertNotIn(rar.DRAFT_PACK_Z, pk)
        self.assertNotIn(rar.DRAFT_PACK_HAND, pk)
        for c in rar.CATS:
            self.assertIn("GRANT/AMEND-PACK/%s" % c, pk)               # every founding pack grant passes: the owner's reach is the root
        ids = [i for i in ("C43g", "C43h", "C43j") if i in set(c.id for c in world()["hand_all"])]          # C43g waits for the form's reading of the draft checks (listed, named)
        cases = self._hand(*ids)
        rows, red, holes = rar.run_cases(rec, cases)
        self.assertEqual((red, holes), ([], []))
        self.assertTrue(dict(world()["listed"])["C43g"].startswith("waits for the form's reading"))
        # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: the cases can fail: was a member row of the left class; the plant is a draft whose pack scope reads the oracle's way (the draft that names no world lacks the bound): the oracle's flags say so, and a decider that held it would turn the p4b pin red
        self.assertFalse(world()["model"].flags[rar.DRAFT_PACK_HAND][3], "the draft that names no world lacks PACK-SCOPE (the oracle)")
        self.assertTrue(world()["model"].flags[rar.DRAFT_PACK_W1][3])

    def test_c21a_and_c21b_on_the_wide_region_and_c21b_in_the_narrowed_world(self):
        # NOTE[CC11A] D20 archi :9503 and :9610 (5): on the wide region every pack lies inside alice's reach, so pk9 is allowed (the old's day-one output, not a hole); C21b's premise holds in the narrowed world
        w = world()
        rec = w["record"]
        pt = {"actor": "alice", "operation": "AMEND-PACK", "object": "pk9", "target": "pk9"}
        v = rec.decide(pt)
        self.assertEqual((v["verdict"], v["cite"]), (rar.ALLOW, "GRANT/AMEND-PACK/human"))
        nw = rec.world("narrowed")
        self.assertEqual(len(nw.book.versions["GRANT/AMEND-PACK/human"]), 2)
        self.assertEqual(dict(nw.book.versions["GRANT/AMEND-PACK/human"][-1][1])["object"], rar.PACKS_W1 + "@human")
        self.assertEqual(nw.decide(pt)["verdict"], rar.REFUSE)
        self.assertEqual(nw.decide(dict(pt, object="pk1", target="pk1"))["verdict"], rar.ALLOW)            # pk1 lies in w1: inside alice's space in the narrowed world
        rows, red, holes = rar.run_cases(rec, self._hand("C21a", "C21b"))
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r) for r in rows)
        self.assertEqual(got["C21a"][1:3], ("NONE", rar.ALLOW))
        self.assertEqual(got["C21b"][1:4], ("REFUSED", rar.REFUSE, rar.LAW_DEFAULT))

    def test_a_delegate_holds_its_own_delegation_region_and_the_rule_making_actor_set_stays_the_owner(self):
        # NOTE[CC11A] D23 archi :9631 (1): the decider's reach is the object class of the region that holds its decision act; the world 'delegate' is the owner's decision row of bob's delegation, no member link
        w = world()
        rec = w["record"]
        self.assertEqual(self._members(rec, "actor", rar.RULE_MAKERS), frozenset(["owner"]))
        self.assertEqual(rar.WORLDS["delegate"], [(rar.DECIDE, rar.DRAFT_DELEG_BOB, "-", "-", "-")])
        dl = rec.world("delegate")
        self.assertEqual(self._members(dl, "actor", rar.RULE_MAKERS), frozenset(["owner"]))
        sc = dict(dl.book.versions[rar.DRAFT_DELEG_BOB][0][1])
        self.assertEqual((sc["actor"], sc["operation"], sc["object"]), (rar.DELEGATE, "DECIDE-DRAFT", "DRAFTS.decidable"))  # AWIG-SW6E PART 4 SITTING 2c: the one version of the decide-rule region names DRAFTS.decidable (sitting 2 (i): the seven DRAFTS classes left)
        self.assertNotIn(rar.DRAFT_DELEG_BOB, rec.book.order, "no delegation is in force at founding")

    # ---- THE TWO SETTINGS (D21)
    def test_the_two_floor_rows_are_obligations_of_the_body_in_force_and_sys_record_is_unchanged(self):
        rec = world()["record"]
        book = rec.book
        for rid, axis, op, cls, outc in ((rar.RECORD_FLOOR_RULE, rar.RECORD_AXIS, rar.RECORD_OP, rar.LEVEL_FLOOR, rar.OUT_RECORDED),
                                         (rar.DEPTH_FLOOR_RULE, rar.DEPTH_AXIS, rar.STAMP_OP, rar.DEPTH_FLOOR, rar.OUT_STAMPED)):
            self.assertEqual(len(book.versions[rid]), 1)
            pos, sc, oc = book.versions[rid][0]
            sc = dict(sc)
            self.assertEqual((sc["actor"], sc["operation"], sc[axis], oc), (rar.BODY_THING, op, cls, outc), rid)
            self.assertIsNotNone(book.scope_at(rid, book.length + 1))
        self.assertEqual(self._members(rec, rar.RECORD_AXIS, rar.LEVEL_FLOOR), frozenset(rar.FLOOR_KINDS))
        self.assertEqual(self._members(rec, rar.DEPTH_AXIS, rar.DEPTH_FLOOR), frozenset([rar.STEPS[0]]))
        # SYS-RECORD, the record level's ceiling, as it stood: one row, the body's hand region, reading no setting axis
        v = book.versions["SYS-RECORD"]
        self.assertEqual(len(v), 1)
        self.assertEqual(dict(v[0][1]), {"actor": "SYSTEM", "operation": "WRITE-ACTIVITY", "object": "ACTIVITIES@system", "target": "TGT.activities"})

    def test_the_ceilings_are_every_kind_of_act_and_every_step_of_the_declared_climb(self):
        w = world()
        rec, pack = w["record"], w["pack"]
        kinds = set(o.name for o in pack.ops) | set(rar.EXTRA_OPS) | set([rar.PLACE_KIND])
        self.assertEqual(self._members(rec, rar.RECORD_AXIS, rar.LEVEL_CEILING), frozenset(kinds))
        self.assertNotIn(rar.BELOW_GATE, kinds)
        links = rec.links
        climb = [rar.VIEW_CLIMB[0]]
        while climb[-1] in links.nest and links.nest[climb[-1]][0] != rar.ROOT_WORLD:
            climb.append(links.nest[climb[-1]][0])
        self.assertEqual(tuple(climb), rar.VIEW_CLIMB)                              # the act's declared nesting, read back
        self.assertEqual(self._members(rec, rar.DEPTH_AXIS, rar.DEPTH_CEILING), frozenset("step-%d" % k for k in range(len(climb))))
        self.assertIn(rar.VIEW_OFF, links.under(rar.VIEW_CLIMB[-1]))
        self.assertFalse(any(v in links.under(rar.VIEW_OFF) or v == rar.VIEW_OFF for v in climb))     # v-off is off the climb

    def test_the_owner_only_row_holds_the_duty_row_drafts_within_the_bounds_and_the_decide_rule_region_leaves_them_out(self):
        rec = world()["record"]
        book = rec.book
        model = world()["model"]
        # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was the generated region RULE-MAKING/DECIDE-DRAFT/SETTINGS over DRAFTS.duty-in-bounds (both left, archi's draft 2 gap (c)). The owner-only row is the law table's SETTINGS/DECIDE-DRAFT (one version: the owner, DECIDE-DRAFT, the class inside the two boxes, TGT.record); the three drafts of his own regions over a setting are held by his region SETTINGS/DECIDE-DRAFT-REGIONS (mtr :13531 (2)). Kept: the owner alone, the duty drafts inside the bounds are his, the decide-rule region leaves them out
        v = book.versions[rar.TABLE_SETTINGS_DECIDE]
        self.assertEqual(len(v), 1)
        sc = dict(v[0][1])
        self.assertEqual((sc["actor"], sc["operation"], sc["object"]), ("OWNERS", "DECIDE-DRAFT", "DRAFTS.setting-in-bounds"))
        self.assertNotIn("sit.conflict-check", sc)          # BUILD 5C: the contradiction check is the operation's own, no axis of the rule
        self.assertEqual(book.cites[rar.TABLE_SETTINGS_DECIDE][:1], ["CAP-IS-LAW"])
        regions = dict(book.versions[rar.TABLE_SETTINGS_REGIONS][0][1])
        self.assertEqual((regions["actor"], regions["operation"], regions["object"]), ("OWNERS", "DECIDE-DRAFT", "DRAFTS.of-a-setting"))
        lrec, _at = rar.loop_world_of(rec.lines, rec.table)
        at = lrec.next_position()
        held = lambda cls: frozenset(x for x in lrec.things("object", at) if x != cls and lrec.member(cls, x, "object", at=at))
        duty = frozenset(model.sets[rar.DRAFTS_DUTY]) - frozenset([rar.DRAFTS_DUTY])          # the oracle's owner-only drafts: the duty rows, the delegations inside the setting, the owner's three regions
        inside, owners_regions, decidable = held("DRAFTS.setting-in-bounds"), held("DRAFTS.of-a-setting"), held("DRAFTS.decidable")
        owner_only = frozenset(r[1] for r in world()["side"] if r[0] == "rule" and r[1].startswith("SETTINGS/") and r[1] != rar.TABLE_SETTINGS_REGIONS
                               and any(s[0] == "scope" and s[1] == r[1] and s[2] == "actor" and s[3] == "OWNERS" for s in world()["side"]))
        self.assertEqual(len(owner_only), 3)
        self.assertEqual(owners_regions, owner_only, "the class of the owner's own regions over a setting holds the three SETTINGS rules, read from their own scope rows")
        self.assertTrue(inside <= duty and inside >= frozenset([rar.RECORD_FLOOR_RULE, rar.DEPTH_FLOOR_RULE, rar.DRAFT_DUTY_RECORD, rar.DRAFT_DUTY_DEPTH, rar.DRAFT_DUTY_DEPTH_W1, rar.DRAFT_DUTY_DEPTH_W2, rar.DRAFT_DUTY_RECORD_W1, rar.DRAFT_DUTY_LOW]), "the duty drafts inside the bounds lie in the owner's class (the two floors and the drafts of the laid settings)")
        self.assertFalse(decidable & (inside | owners_regions), "the decide-rule region leaves the owner's drafts out")
        plain = frozenset(model.sets[rar.DRAFTS_NOT_OWNER_ONLY])
        for r in list(book.versions) + list(book.undecided):
            sc_ = dict(book.versions[r][0][1]) if r in book.versions else book.undecided[r]
            if rar.RECORD_AXIS in sc_ or rar.DEPTH_AXIS in sc_:
                self.assertNotIn(r, plain, r)

    def test_the_settings_cases_read_their_answers_by_membership(self):
        rec = world()["record"]
        ids = ("C44a", "C44b", "C45a", "C45b", "C46a", "C46b", "C46c", "C46d", "C46e", "C46g", "C46h")
        rows, red, holes = rar.run_cases(rec, self._hand(*ids))
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r[2:4]) for r in rows)
        self.assertEqual(got["C46a"], (rar.ALLOW, rar.TABLE_SETTINGS_DECIDE))          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was SETTINGS_REGION (the generated region left): the owner's decision of a duty draft cites the law table's SETTINGS/DECIDE-DRAFT
        self.assertEqual(got["C46d"], (rar.ALLOW, rar.TABLE_SETTINGS_DECIDE))
        self.assertEqual(got["C46e"], (rar.ALLOW, rar.DRAFT_DELEG_BOB))          # D23 bob's own delegation region holds his decision
        self.assertEqual(got["C46h"], (rar.ALLOW, rar.TABLE_SETTINGS_DECIDE))          # D23 C46f's draft, ALLOWED as ruled (mtr :9629 (4), archi :9631 (4))
        self.assertTrue(dict(world()["listed"])["C46f"].startswith("superseded"))
        self.assertEqual(got["C44a"], (rar.ALLOW, rar.RECORD_FLOOR_RULE))
        self.assertEqual(got["C45a"], (rar.ALLOW, rar.DEPTH_FLOOR_RULE))
        for c in ("C44b", "C45b", "C46b", "C46c", "C46g"):
            self.assertEqual(got[c], (rar.REFUSE, rar.LAW_DEFAULT), c)
        # the delegate's refusal is the owner-only row's, not the actor set's: outside the world 'delegate' bob decides nothing, inside it he decides DRAFT/ok (C46e) and not the duty-row draft (C46b)
        pt = {"actor": rar.DELEGATE, "operation": "DECIDE-DRAFT", "object": rar.DRAFT_OK, "target": rar.DRAFT_OK}          # BUILD 5C: no check is stated by a coordinate
        self.assertEqual(rec.decide(pt)["verdict"], rar.REFUSE)
        self.assertEqual(rec.decide(dict(pt, actor="owner"))["verdict"], rar.ALLOW, "the control: the same point is held for the owner")
        self.assertEqual(rec.world("delegate").decide(pt)["cite"], rar.DRAFT_DELEG_BOB)

    def test_no_default_row_is_born(self):
        w = world()
        book = w["record"].book
        self.assertEqual(rar.default_rows(book), [])
        decided_duty = [r for r in book.order if rar.RECORD_AXIS in dict(book.versions[r][0][1]) or rar.DEPTH_AXIS in dict(book.versions[r][0][1])]
        self.assertEqual(sorted(decided_duty), sorted([rar.RECORD_FLOOR_RULE, rar.DEPTH_FLOOR_RULE]))
        settings = [r[1] for r in w["side"] if r[0] == "rule" and r[3] in (rar.RECORD_LEVEL, rar.STAMP_DEPTH)]          # the floors and the duty-row fixtures
        self.assertEqual(sorted(settings), sorted([rar.RECORD_FLOOR_RULE, rar.DEPTH_FLOOR_RULE, rar.DRAFT_DUTY_RECORD, rar.DRAFT_DUTY_LOW, rar.DRAFT_DUTY_GATE, rar.DRAFT_DUTY_DEPTH, rar.DRAFT_DUTY_OFF,
                                                  rar.DRAFT_DUTY_DEPTH_W1, rar.DRAFT_DUTY_DEPTH_W2, rar.DRAFT_DUTY_RECORD_W1]))          # D27 the duty rows for a region: drafts, none decided
        self.assertFalse([r for r in settings if "default" in r.lower()])

    def test_the_generated_cases_of_the_drafts_and_the_floors_give_their_answers(self):
        w = world()
        g = [c for c in w["gen"] if c.id.startswith(("G18.", "G19."))]
        self.assertGreater(len(g), 60)
        rows, red, holes = rar.run_cases(w["record"], g)
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r) for r in rows)
        self.assertEqual(got["G19.record.FILE-WRITE"][2:4], (rar.ALLOW, "SYS-RECORD"))          # allowed under the ceiling, not obliged by the floor
        self.assertEqual(got["G19.record.DECIDE-DRAFT"][2:4], (rar.ALLOW, rar.RECORD_FLOOR_RULE))

    def test_the_founding_packs_owe_their_links_to_the_root_and_the_side_file_writes_none(self):
        w = world()
        rows = rar.founding_pack_links(w["pack"])
        self.assertEqual(len(rows), 27)
        self.assertTrue(all(r[0].startswith("pack:") and r[2] == rar.ROOT_WORLD for r in rows))
        self.assertFalse([ln for ln in w["committed"].split("\n") if "pack:" in ln])


class TestDelegationAndRowForms(unittest.TestCase):
    """archi :9631, mtr :9632 (2), the coordinator's resume (NOTE[CC11A] D22 to D25): a decider's reach, the fifth clause read recursively, the survival region owner-only, no new act word, rule 11."""

    @staticmethod
    def _members(rec, axis, cls):
        return rec.sets[axis][cls] - frozenset([cls])

    def _hand(self, *ids):
        hand = dict((c.id, c) for c in world()["hand_all"])
        return [hand[i] for i in ids]

    def test_c43i_and_the_four_cases_of_9631_3_read_their_answers(self):
        rec = world()["record"]
        listed = dict(world()["listed"])
        hand_ids = set(c.id for c in world()["hand_all"])
        ran = [c for c in ("C43i", "C43k", "C43l", "C43m", "C43n") if c in hand_ids]          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: C43n (the fifth clause: a delegation over a class outside the delegate's own) waits for the form's reading (listed, named); the clause is the CHECK row, pinned in p4b (TestTheFifthClause)
        rows, red, holes = rar.run_cases(rec, self._hand(*ran))
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r[2:4]) for r in rows)
        self.assertEqual(got["C43k"], (rar.ALLOW, rar.DECIDE_DRAFT_REGION))          # case 1: the owner's delegation over drafts within w1
        self.assertEqual(got["C43l"], (rar.REFUSE, rar.LAW_DEFAULT))                 # case 2: the delegate's draft over the packs of w2
        self.assertEqual(got["C43m"], (rar.ALLOW, rar.DRAFT_DELEG_W1))               # case 3: the control, within w1, held by the delegate's own region
        for c in set(("C43i", "C43k", "C43l", "C43m", "C43n")) - set(ran):
            self.assertTrue(listed[c].startswith("waits for the form's reading"), c)
        got.setdefault("C43n", (rar.REFUSE, rar.LAW_DEFAULT))                 # case 4: the fifth clause (waits: the CHECK row reads it)
        self.assertEqual(got["C43i"], (rar.REFUSE, rar.LAW_DEFAULT))                 # the packs of the root lie outside bob's region (w1)
        # the cases turn on bob's region, not on bob: outside the world 'delegated-w1' bob decides none of them, the owner decides all three pack drafts
        for d in (rar.DRAFT_PACK_W1, rar.DRAFT_PACK_W2, rar.DRAFT_PACK_ROOT):
            pt = {"actor": rar.DELEGATE, "operation": "DECIDE-DRAFT", "object": d, "target": d}          # BUILD 5C: no check is stated by a coordinate
            self.assertEqual(rec.decide(pt)["verdict"], rar.REFUSE, d)
            self.assertEqual(rec.decide(dict(pt, actor="owner"))["verdict"], rar.ALLOW, d)

    def test_the_fifth_clause_is_the_eighth_row_and_holds_a_delegation_only_when_its_object_class_lies_within(self):
        rec = world()["record"]
        v = rec.book.versions[rar.DECIDE_DRAFT_REGION]
        self.assertEqual(dict(v[-1][1])["object"], "DRAFTS.decidable")  # AWIG-SW6E PART 4 SITTING 2c: the last row of the one version names DRAFTS.decidable (sitting 2 (i))
        self.assertIn("ROOT-NEG-3", rec.book.cites[rar.DECIDE_DRAFT_REGION])
        oracle = world()["model"].sets          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was the store's members of the class DRAFTS.bounded-attenuated, which left: its oracle is the generator's own model (the class the fifth clause bounds), pinned by p4b against the decider's CHECK row
        att = frozenset(oracle[rar.DRAFTS_ATTENUATED]) - frozenset([rar.DRAFTS_ATTENUATED])
        dele = [r for r in rec.book.undecided if rec.book.undecided[r].get("operation") == "DECIDE-DRAFT"]
        self.assertEqual(sorted(dele), sorted([rar.DRAFT_DELEG_W1, rar.DRAFT_DELEG_UNB, rar.DRAFT_DELEG_BOB, rar.DRAFT_SUB_W1, rar.DRAFT_SUB_ROOT, rar.DRAFT_DELEG_DEPTH_W1, rar.DRAFT_SUB_DEPTH_W1]))
        for d in dele:          # a second reading, here: the clause read by region_query.relation on the classes as the store holds them
            oc = rec.book.undecided[d]["object"]
            obj = (frozenset(oracle[oc]) if oc in oracle else self._members(rec, "object", oc)) - frozenset([oc])
            self.assertEqual(d in att, rar.rq.holds(att, obj), d)
        self.assertNotIn(rar.DRAFT_DELEG_UNB, att)
        self.assertIn(rar.DRAFT_DELEG_BOB, att)          # its object class is the region's own class: it lies within it

    def test_a_sub_delegation_is_held_by_the_same_clause_read_on_the_delegates_own_region(self):
        rec = world()["record"]
        rows, red, holes = rar.run_cases(rec, self._hand("C43o", "C43p"))
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r[2:4]) for r in rows)
        self.assertEqual(got["C43o"], (rar.ALLOW, rar.DRAFT_DELEG_W1))
        self.assertEqual(got["C43p"], (rar.REFUSE, rar.LAW_DEFAULT))
        w1 = self._members(rec, "object", rar.DRAFTS_IN_W1)
        self.assertEqual(w1, frozenset([rar.DRAFT_PACK_W1, rar.DRAFT_DELEG_W1, rar.DRAFT_SUB_W1]))
        oracle = world()["model"].sets          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: the classes that left (DRAFTS.bounded-attenuated, DRAFTS.duty-in-bounds) are read from the generator's model, the oracle of the fifth clause
        members_of = lambda c: (frozenset(oracle[c]) if c in oracle else self._members(rec, "object", c)) - frozenset([c])
        for cls in (rar.DRAFTS_IN_W1, rar.DRAFTS_IN_ROOT, rar.DRAFTS_ATTENUATED, rar.DRAFTS_DUTY, rar.DRAFTS_DEPTH_W1):          # every delegation a class holds has its object class within that class
            held = members_of(cls)
            for d in held:
                sc = rec.book.undecided.get(d)
                if sc and sc.get("operation") == "DECIDE-DRAFT":
                    self.assertTrue(rar.rq.holds(held, members_of(sc["object"])), (cls, d))
        self.assertEqual(rec.links.source[rar.DRAFTS_IN_W1], rar.CHILD_WORLD)

    def test_no_new_act_word_a_nesting_link_and_source_are_create_relationship_rows(self):
        # NOTE[CC11A] D24 mtr :9629, archi :9631 (4): the scratch record writes CREATE-RELATIONSHIP with the NS detail (a link) or the field-range detail (a definition row); no act named nesting-link or nesting-source
        w = world()
        rows = w["rows"]
        acts = set(r["action"] for r in rows if isinstance(r["action"], str))
        self.assertNotIn(rar.NESTING_LINK, acts)
        self.assertNotIn(rar.NESTING_SOURCE, acts)
        rel = [r for r in rows if r["action"] == rar.CREATE_REL]
        details = sorted(set(r["target"].extra for r in rel))
        self.assertEqual(details, sorted([rar.NS_DETAIL, rar.FIELD_RANGE]))
        side_links = [x for x in w["side"] if x[0] == "link" and x[1] in (rar.NESTING_LINK, rar.NESTING_SOURCE)]
        # AWIG-SW6E PART SP-2: beyond the side file's own links build_record lays one NS place link into the root for each birth the generator's model puts there by default (build_record); each is read from the rows after the store's
        laid = rows[len(rar.store_rows(w["side"])):]
        self.assertTrue(laid)
        self.assertTrue(all(r["action"] == rar.CREATE_REL and r["target"].extra == rar.NS_DETAIL and r["target"].value == rar.GL.root_birth([x["object"] for x in rows if x["action"] == rar.CREATE and isinstance(x["object"], str)]) for r in laid))
        self.assertEqual(len(rel), len(side_links) + len(laid))
        self.assertEqual(sorted((r["object"], r["target"].value) for r in rel if r["target"].extra == rar.NS_DETAIL),
                         sorted([(x[2], x[3]) for x in side_links if x[1] == rar.NESTING_LINK] + [(r["object"], r["target"].value) for r in laid]))

    def test_the_owners_rule_on_settings_its_five_cases_and_the_survival_region_the_same(self):
        # NOTE[CC11A] D27 archi :9671 (1): the owner hands a setting for a region (C48a), the delegate sets it inside (C48b) and not outside or another setting (C48c, C48d), sub-delegates within (C48e), and after the owner
        # takes it back sets nothing (C48f); the survival region's draft the same (C49a, C49b)
        rec = world()["record"]
        ids = ("C48a", "C48b", "C48c", "C48d", "C48e", "C48f")
        rows, red, holes = rar.run_cases(rec, self._hand(*ids))
        self.assertEqual((red, holes), ([], []))
        got = dict((r[0], r[2:4]) for r in rows)
        self.assertEqual(got["C48a"], (rar.ALLOW, rar.DECIDE_DRAFT_REGION))          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was SETTINGS_REGION: the owner's delegation over the setting for a region is a draft of the kind record outside the owner's own class: the one decide-rule region holds it, the owner decides it
        for c in ("C48b", "C48e"):
            self.assertEqual(got[c], (rar.ALLOW, rar.DRAFT_DELEG_DEPTH_W1), c)
        for c in ("C48c", "C48d", "C48f"):
            self.assertEqual(got[c], (rar.REFUSE, rar.LAW_DEFAULT), c)
        # the SETTINGS row's actor stays the owner (D26): the delegate's acts lie in its own delegation region, so the record level it was not given stays outside it
        self.assertEqual(dict(rec.book.versions[rar.TABLE_SETTINGS_DECIDE][0][1])["actor"], "OWNERS")          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was SETTINGS_REGION (left)
        self.assertEqual(self._members(rec, "object", rar.DRAFTS_DEPTH_W1), frozenset([rar.DRAFT_DUTY_DEPTH_W1, rar.DRAFT_DELEG_DEPTH_W1, rar.DRAFT_SUB_DEPTH_W1]))
        # taken back: the owner's later row retires the delegation region; before it the same act is held
        back = rec.world("settings-w1-back")
        r = back.book.retires[rar.DRAFT_DELEG_DEPTH_W1][0]
        self.assertIsNotNone(back.book.scope_at(rar.DRAFT_DELEG_DEPTH_W1, r))
        self.assertIsNone(back.book.scope_at(rar.DRAFT_DELEG_DEPTH_W1, r + 1))
        # the creator's musts are fixed against the owner too: the floor rows are no draft any region over decide-rule holds for a delegate, and stay in force
        for f in (rar.RECORD_FLOOR_RULE, rar.DEPTH_FLOOR_RULE):
            self.assertNotIn(f, self._members(rec, "object", rar.DRAFTS_DEPTH_W1))
            self.assertIsNotNone(rec.book.scope_at(f, rec.book.length + 1))

    READING_DEF = r"^\s*def (_*(?:is_)?(?:member|box|dot|inside|holds|contains|within|nested)\w*)"

    def test_rule_11_the_tool_defines_no_reading_of_its_own(self):
        # NOTE[SW6E-M2-REPOINT] the PROPERTY, read from the source (board :12408): the tool defines no reading of its own membership. Every definition whose name is a reading word is a declaration read ("members", of the rows' declarations) and nothing else;
        # no count is typed (PART M2 chopped Record.member: the tool's decide is one call of the one decider, so no reading of a region is defined here at all).
        src = read(TOOL_PATH)
        names = re.findall(self.READING_DEF, src, re.M)
        self.assertEqual([n for n in names if n != "members"], [], "a definition that reads a region, a box or a membership is a second reading")
        self.assertTrue(names, "the declaration reads (members) are defined, so the read below is a read of something")
        self.assertNotIn("def member(", src, "no reading of one value's membership of a class is defined here: the one decider reads it")
        self.assertNotIn("rq.relation(", src, "every class-against-class reading is region_query.holds, segment 0's one predicate")
        self.assertNotIn("def nested_in", src)
        self.assertNotIn("def within_reach", src)
        self.assertIn("rs.chain_reach(", src)          # NOTE[SW6E-M3-PINS] the nesting walk is the one walk, called (was rq.scan_below, the generator no longer calls it)
        self.assertNotIn("rq.scan_below(", src, "the second walk is chopped: the generator calls the one walk")
        self.assertIn("rq.holds(", src)
        # the decide of the case world is a call of the one decider, never a reading
        body = src[src.index("    def decide(self, point, at=None):"):src.index("    def position_of(self, kind, rule, nth=0):")]
        self.assertIn("GL.decide(", body)
        self.assertNotIn("rq.", body)

    def test_rule_11_plant_a_reading_defined_in_the_tool_turns_the_pin_red(self):
        # the plant: the same read, over the tool's source with ONE reading of its own added, finds it; the control (the source as it is) finds none
        src = read(TOOL_PATH)
        control = [n for n in re.findall(self.READING_DEF, src, re.M) if n != "members"]
        self.assertEqual(control, [])
        for planted in ("    def member(self, axis, cls, value):\n        return True\n", "def inside(a, b):\n    return a == b\n", "    def _is_nested(self, x):\n        return False\n"):
            found = [n for n in re.findall(self.READING_DEF, src + "\n" + planted, re.M) if n != "members"]
            self.assertEqual(len(found), 1, planted)


class TestSA1TheTwoAxesOfTheOldRule(unittest.TestCase):
    """AWIG-SA1 version 2, RE-CUT BY BUILD 5C (class D, archi ADDENDUM 36 (2) (b)): the check fingerprint of ANSWER-RETURNED gave the judged world and the judged path by ONE row of a typed table; no rule names a check's axis now, so the table, the two axes, their values
    and the class of the judged path LEFT the generator and the side file. Each test below reads the same lines as before and asserts the strike; the cites of the four grants stay."""
    OP = "ANSWER-RETURNED"
    RULES = tuple("GRANT/ANSWER-RETURNED/%s" % c for c in ("human", "ai", "program", "system"))
    CLASS = "PATH.no-guard+still"

    @staticmethod
    def lines():
        return [ln.split("\t") for ln in read(rar.SIDE_PATH).split("\n") if ln and not ln.startswith("#")]

    def test_the_table_that_gave_the_two_axes_is_gone_and_no_operation_gives_a_check_axis(self):
        self.assertFalse(hasattr(rar, "CHECK_AXES"))
        self.assertFalse(hasattr(rar.Op, "sit_axes"))
        self.assertFalse([a for a in rar.VALUES_BY_AXIS if a.startswith("sit.judged")])

    def test_the_side_file_holds_no_thing_line_and_no_class_line_for_the_judged_axes(self):
        self.assertEqual([(l[1], l[2]) for l in self.lines() if l[0] == "thing" and l[2] in ("sit.judged-world", "sit.judged-path")], [])
        self.assertFalse([l for l in self.lines() if l[0] == "thing" and l[1] == self.CLASS])
        self.assertEqual([l[1:3] for l in self.lines() if l[0] == "class" and l[2] == "sit.judged-path"], [])
        self.assertEqual([l[3] for l in self.lines() if l[0] == "member" and l[1] == self.CLASS], [])

    def test_no_scope_line_names_the_old_axes_and_the_four_grants_keep_their_cites(self):
        ls = self.lines()
        self.assertEqual([(l[1], l[2], l[3]) for l in ls if l[0] == "scope" and l[2] in ("sit.judged-world", "sit.judged-path")], [])
        self.assertNotIn("1-fingerprint", read(rar.SIDE_PATH))
        self.assertEqual([l[1] for l in ls if l[0] == "rule" and "CROSSING-STALE" in l[1]], [])           # archi :9977 part 7: no rule of that name
        for r in self.RULES:
            self.assertEqual([l[3] for l in ls if l[0] == "cite" and l[1] == r], ["OPENNESS-GRANT", "CROSSING-CORRELATION", "CROSSING-STALE"])

    def test_no_generated_case_states_a_judged_axis_and_the_hand_case_that_states_one_outside_is_listed(self):
        w = world()
        gen = dict((c.id, c) for c in w["gen"])
        self.assertFalse([c for c in gen if c.startswith("G3.ANSWER-RETURNED")])
        self.assertFalse([c for c in gen if "fingerprint" in c])
        hand = dict((c.id, c) for c in w["hand_all"])
        self.assertIn("C30a", hand)
        self.assertEqual(hand["C30a"].expect, "ALLOWED")
        self.assertNotIn("sit.judged-world", hand["C30a"].point)
        self.assertNotIn("C30b", hand)          # fail:1, a check stated outside: LISTED, 'waits for the form's reading'
        self.assertTrue(dict(w["listed"])["C30b"].startswith("waits for the form's reading"))
        rows, red, holes = rar.run_cases(w["record"], [hand["C30a"]])
        self.assertEqual((red, [r[2] for r in rows]), ([], [rar.ALLOW]))


class TestPlants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ok, cls.rep = plants_once()

    def test_every_plant_is_red_and_the_control_green(self):
        self.assertTrue(self.ok, "\n".join(self.rep))
        self.assertTrue(self.rep[0].startswith("control green: True"))

    def test_the_plants_name_their_refusals(self):
        text = "\n".join(self.rep)
        for name in (rar.AXIS_UNNAMED, rar.DENY_ROW, rar.NARROWING_BESIDE_WIDE, rar.NO_OUTCOME, rar.AXIS_READS_ANY):
            self.assertIn(name, text)
        self.assertIn("C35a", text)         # plant 2: the case on the dropped member link
        self.assertIn("C03b", text)         # plant 4b: the case on the narrowing left beside the wide region
        self.assertIn("PLANT 7", text)
        self.assertIn("PLANT 8", text)
        self.assertIn("C15b", text)         # plant 7: the case on a z pack linked into AMEND-PACK's classes
        self.assertIn("C16b", text)         # plant 8: the case on a non-human linked into HANDOVER's target class
        for k in ("PLANT 9", "PLANT 10", "PLANT 11", "C16d", "C16f", "C13b"):
            self.assertIn(k, text)          # plants 9 to 11: the successor axis on DESIGNATE-SUCCESSOR and ACCEPT-SUCCESSION, and a grant beside OWNER-TUNNEL
        for k in ("PLANT 12", "PLANT 13", "PLANT 14", "C37c", "C37g", rar.TEXT_NAMES_NO_SOURCE):
            self.assertIn(k, text)          # plants 12 to 14 (D15): the outside source's member link dropped, an uncategorised actor linked in, the filter's text without the words that name the source
        for k in ("PLANT 19", "PLANT 20", "PLANT 21", "PLANT 22", "PLANT 23", "PLANT 24", "PLANT 26", "PLANT 30"):
            self.assertNotIn(k, text)          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: plants 19 to 22 (a draft that lacks a bound declared a member of the class that carries it, the last row of the decide-rule region dropped), 23 and 24 (two pack drafts claimed, a definition row dropped), 26 (a duty row claimed by the decide-rule region) and 30 (the fifth clause) turned the classes of drafts that LEFT (sitting 2). The property each guarded is kept where it can go red: p4b's plants (a member row in a class told by a condition, a class that left laid again, a reader that passes every bound, the sop by its own predicate, a draft outside the boxes) and TestTheFifthClause, and gc1's plants (the put-back of HANDOVER, the settings drafts put back into the delegate's class)
        for k in ("PLANT 4b", "a narrowing of the law written as a smaller region"):
            self.assertIn(k, text)          # AWIG-SV1 PART 2A: plants 15 to 18 and 33 left with the stored mode and its survival region; plant 4b is re-pointed to the law's narrowing SIGHT-IS-LAW
        for k in ("PLANT 25", "PLANT 27", "PLANT 28", "PLANT 29", "C46b", "C46c", "C45a"):          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: less 22 to 24 and 26 (left, above) and the draft names of the left plants
            self.assertIn(k, text)          # plants 22 to 29 (D20, D21, D23): a duty row claimed by the decide-rule region, two pack drafts claimed, a definition row dropped, a view's id claimed, the owner-only row widened, a default row, the floor's dot dropped
        for k in ("PLANT 31", "PLANT 32", "C43p", "C43l"):          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: less plant 30 and C43n (the fifth clause waits for the form's reading: p4b's TestTheFifthClause)
            self.assertIn(k, text)          # plants 30 to 32 (D23): the fifth clause, its recursion on the delegate's region, the delegate's class
        for k in ("PLANT 34", "PLANT 35", "C48c", "C48d"):
            self.assertIn(k, text)          # plants 34 and 35 (D27): a setting not given claimed inside the delegate's class, a delegation written over the whole setting
        self.assertEqual(len([x for x in self.rep if x.startswith("PLANT ")]), 23)          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: was 31: plants 1 to 35 and 4b, less 15 to 18 and 33 (the mode left, AWIG-SV1 PART 2A), less 19 to 24, 26 and 30 (the classes of drafts that left, sitting 2)


class TestTheFamilyOfAnIdIsKeptTF1B2A(unittest.TestCase):
    """TF1 part B2A: the record's names by id (and so the rule read by its id) take each name's id from the table's id_of: a rule whose id is of family t is found by that id and not by the z form of its number; no id of an existing
    thing is written from a position in this tool."""

    def test_a_rule_whose_id_is_of_family_t_is_read_by_that_id_and_not_by_the_z_form_of_its_number(self):
        w = world()
        rec = w["record"]
        rules = rar.RuleBook(rar.events_of_side(w["side"])).order
        rule, other = rules[0], rules[1]
        t_table = rar.line_form.NameTable(rec.table.births, rec.table.spellings, [], [], {rule: "t."})
        rec_t = rar.Record(w["lines"], t_table)
        rid_z, rid_t = rec.table.id_of(rule), t_table.id_of(rule)
        self.assertEqual((rid_z[:2], rid_t[:2], rid_z[2:]), ("z.", "t.", rid_t[2:]))
        self.assertEqual(rec_t.rule_by_id(rid_t), rec.rule_by_id(rid_z))
        self.assertEqual(rec_t.rule_by_id(rid_t)[0], rule)
        self.assertIsNone(rec_t.rule_by_id(rid_z))
        self.assertEqual(rec_t.rule_by_id(rec.table.id_of(other))[0], other)                    # a rule of family z is found as before
        self.assertEqual(rec_t.names_by_id[rid_t], rule)

    def test_no_id_of_an_existing_thing_is_written_from_a_position_in_the_tool(self):
        import ast
        tree = ast.parse(read(TOOL_PATH))
        args = [ast.unparse(c.args[0]) for c in ast.walk(tree) if isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", None)) == "id_text"]
        self.assertEqual(args, [])


class TestFR1AFoundingRules(unittest.TestCase):
    """AWIG-FR1 part 1A, third text (the owner's ruling, board :10289; archi :10293), and part 1D (archi's table of 13 Nov rows 1, 8 and 9): the OS's own founding rules are written as the founder's assertion (the source cell is a board string, no pack record, so step 2 reads them as asserted).
    Their object and target are their own sets, each holding the kind class the operation creates (held by step 1, never made here): class:operation, class:view.
    The owner's three (L21/CREATE-OP, L21/CREATE-VIEW, L21/CREATE-INFO; CREATE-INFO's sets also hold class:blob and the kind class of each information kind of the pack) scope the class OWNERS; the body's one (BODY-ACTS/CREATE-OP) scopes the thing SYSTEM, as SYS-RECORD does, over the SAME set, citing L15 and L05.
    The gate cases run over a small record laid from the side file's own scope rows, decided by the one decider (loop.decide)."""
    INFO = ("class:blob", "class:category_pack", "class:info_space", "class:standing_item")
    BODY_SOURCE = "board :9919, :9920"
    # (rule, operation, the actor scope, the kind classes its sets hold, the family, the source cell, the cites besides the family)
    RULES = (("L21/CREATE-OP", "CREATE-OP", "OWNERS", ("class:operation",), "L21-OWNER-REGIONS", rar.FOUNDING_SOURCE, ("CAP-IS-LAW",)),
             ("L21/CREATE-VIEW", "CREATE-VIEW", "OWNERS", ("class:view",), "L21-OWNER-REGIONS", rar.FOUNDING_SOURCE, ("CAP-IS-LAW",)),
             ("L21/CREATE-INFO", "CREATE-INFO", "OWNERS", INFO, "L21-OWNER-REGIONS", rar.FOUNDING_SOURCE, ("CAP-IS-LAW",)),
             ("BODY-ACTS/CREATE-OP", "CREATE-OP", "SYSTEM", ("class:operation",), "BODY-ACTS", BODY_SOURCE, ("L15", "L05")),
             ("BODY-ACTS/CREATE-INFO", "CREATE-INFO", "SYSTEM", INFO, "BODY-ACTS", BODY_SOURCE, ("L15", "L05")))
    SETS = (("CREATE-OP", ("class:operation",)), ("CREATE-VIEW", ("class:view",)), ("CREATE-INFO", INFO))

    @staticmethod
    def rows_of(side, kind, name):
        return [r for r in side if r[0] == kind and r[1] == name]

    def test_the_information_kind_classes_are_read_on_the_pack_by_command(self):
        """the three information kinds of the pack's CREATE-INFO records (category_pack, info_space, standing_item), counted by the test itself from the pack's own records, never from the candidate"""
        import json
        with open(rar.PACK_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
        kinds = sorted(set("class:" + r["payload"]["kind"] for st in data["steps"] for r in st["records"] if r["action"] == "CREATE-INFO"))
        self.assertEqual(kinds, ["class:category_pack", "class:info_space", "class:standing_item"])
        self.assertEqual(tuple(sorted(("class:blob",) + tuple(kinds))), self.INFO)
        self.assertEqual(tuple(sorted(rar.founding_kind_classes(world()["pack"])["CREATE-INFO"])), self.INFO)
        self.assertEqual(rar.founding_kind_classes(world()["pack"])["CREATE-OP"], ("class:operation",))
        self.assertEqual(rar.founding_kind_classes(world()["pack"])["CREATE-VIEW"], ("class:view",))

    def test_each_founding_rule_is_the_founders_assertion_over_its_own_sets(self):
        w = world()
        # the table's NARROW rows name the rules the generator leaves out; a founding rule so named has no block in the side file, and the table's own RULE row of that operation stands in its place (read from the table, no name typed here)
        table = rar.law_table_rows()
        left_out = set(x for r in table if r["row"] == rar.ROW_NARROW for x in rar._cells(r["narrows"]))
        for rid, op, actor, kcs, family, source, cites in self.RULES:
            if rid in left_out:
                self.assertEqual(self.rows_of(w["side"], "rule", rid), [], "narrowed out by the table: " + rid)
                self.assertEqual([r for r in w["side"] if r[1] == rid], [], "no row of a left-out rule stays: " + rid)
                own = [r for r in table if r["row"] == rar.ROW_RULE and r["operation"] == op]
                self.assertEqual(len(own), 1, "the table's one rule of the operation takes its place: " + op)
                got = dict((r[2], r[3]) for r in self.rows_of(w["side"], "scope", own[0]["name"]))
                self.assertEqual(got["operation"], op)
                self.assertEqual((got["actor"], got["object"], got["target"]), (own[0]["actor"], "FOUNDING." + op, "FOUNDING.%s.target" % op))
                self.assertNotEqual(got["actor"], actor, "the replacing rule is not the left-out rule's actor: " + rid)
                continue
            rule = self.rows_of(w["side"], "rule", rid)
            self.assertEqual(len(rule), 1, rid)
            self.assertEqual((rule[0][2], rule[0][3]), (source, family), rid)
            self.assertIsNone(re.match(r"steps\[\d+\]\.records\[\d+\]$", rule[0][2]), "the source cell is no pack pointer: step 2 reads it as asserted")
            scopes = dict((r[2], r[3]) for r in self.rows_of(w["side"], "scope", rid))
            self.assertEqual(scopes, {"actor": actor, "operation": op, "object": "FOUNDING." + op, "target": "FOUNDING.%s.target" % op})
            self.assertEqual([r[3] for r in self.rows_of(w["side"], "outcome", rid)], ["OUT.permit"])
            self.assertEqual(sorted(r[3] for r in self.rows_of(w["side"], "cite", rid)), sorted((family,) + cites), rid)
            self.assertEqual(len(self.rows_of(w["side"], "decide", rid)), 1, "the side file keeps its decision row; step 2 drops it for an asserted rule")
        for op, kcs in self.SETS:
            for cls, axis in (("FOUNDING." + op, "object"), ("FOUNDING.%s.target" % op, "target")):
                self.assertEqual(sorted((r[2], r[3]) for r in w["side"] if r[0] == "member" and r[1] == cls), sorted((axis, kc) for kc in kcs), "one member row per kind class: " + cls)
                self.assertEqual(len([r for r in w["side"] if r[0] == "class" and r[1] == cls]), 1, cls)

    def test_the_bodys_rules_scope_the_thing_system_over_the_owners_sets_in_a_family_of_their_own(self):
        w = world()
        for rid, op in (("BODY-ACTS/CREATE-OP", "CREATE-OP"), ("BODY-ACTS/CREATE-INFO", "CREATE-INFO")):
            own = dict((r[2], r[3]) for r in self.rows_of(w["side"], "scope", "L21/" + op))
            body = dict((r[2], r[3]) for r in self.rows_of(w["side"], "scope", rid))
            self.assertEqual(body["actor"], "SYSTEM", "the thing SYSTEM as SYS-RECORD scopes it, not the class CAT.system (PC_RUNTIME and surv are not named)")
            self.assertEqual(dict(body, actor=own["actor"]), own, "the same operation, object set and target set as the owner's rule")
            self.assertNotEqual(self.rows_of(w["side"], "rule", rid)[0][3], "L21-OWNER-REGIONS")
        self.assertIn(("scope", "SYS-RECORD", "actor", "SYSTEM"), [r[:4] for r in w["side"]])

    def test_the_kind_classes_are_no_thing_row_of_the_side_file_and_the_founding_rules_stay_out_of_the_ordinary_rules(self):
        w = world()
        for kc in sorted(set(k for _o, ks in self.SETS for k in ks)):
            self.assertEqual([r for r in w["side"] if r[0] in ("thing", "class", "name") and r[1] == kc], [], "held by step 1: the file declares no second thing")
        ordinary = set(r[3] for r in w["side"] if r[0] == "member" and r[1] == "RULES.ordinary")
        for rid, *_rest in self.RULES:
            self.assertNotIn(rid, ordinary, "an amendment naming a founding rule must read outside the rule-making rule's object class")
            self.assertNotIn(rid, w["model"].ordinary_rule_ids)

    def test_every_kind_class_of_the_sets_stands_in_every_views_member_list(self):
        w = world()
        every = set(k for _o, ks in self.SETS for k in ks)
        self.assertEqual(len(every), 6)
        views = sorted(set(r[1] for r in w["side"] if r[0] == "class" and r[1].startswith("VIEW.")))
        self.assertEqual(len(views), 7)
        for v in views:
            mem = [r[3] for r in w["side"] if r[0] == "member" and r[1] == v]
            told = any(r[0] == "link" and r[1] == "nesting-source" and r[2] == v for r in w["side"])
            if told:          # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b) (archi :13146 Q2): a view told by a world lists no member row, and a kind class lies in no place: no kind class stands in its list (it was: every kind class of the sets stands in every view's member list)
                self.assertEqual(mem, [], v)
            else:
                self.assertTrue(every <= set(mem), v)          # the view that lists everything (the OS's own) keeps its rows
            self.assertTrue(every <= set(w["model"].view_members[v]), v)          # the generator's own reading of the view (the cases are written from it) is unchanged
            self.assertEqual(len(mem), len(set(mem)), "no member row twice: " + v)

    # ---- the gate: one small record, the rule's own scope rows read from the side file, decided by loop.decide
    D = sc.line_form.Detailed

    @classmethod
    def row(cls, act, obj, target=None):
        d = {"actor": sc.CREATOR, "action": act, "object": obj}
        if target is not None:
            d["target"] = target
        return d

    def laid(self, rule_after_act, held=None):
        """-> (record, the act's line). The founding rule's four scope rows are the side file's; the kind frame, the owner, the rule-making rule and the ordinary rule G1 are laid by hand. `rule_after_act`: the rule's rows stand after the act (the plant)."""
        D, CR = self.D, sc.CREATOR
        birth = lambda n: {"actor": CR, "action": sc.CREATE, "object": n}
        region = lambda ax, t: {"actor": CR, "action": D(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}
        holding = lambda ax, m, t: {"actor": CR, "action": D(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}
        link = lambda c, p: {"actor": CR, "action": "CREATE-RELATIONSHIP", "object": c, "target": D(p, "NS")}
        scopes = [(r[2], r[3]) for r in world()["side"] if r[0] == "scope" and r[1] == "L21/CREATE-OP"]
        names = ("owner", "OWNERS", "CREATE-OP", "class:class", "class:kind", "class:operation", "FOUNDING.CREATE-OP", "FOUNDING.CREATE-OP.target", "L21/CREATE-OP", "CREATE-RULE", "RULES.ordinary", "TGT.rules", "G1", "RM/CREATE-RULE", "CREATE-INFO", "CREATE-RELATIONSHIP")
        loop = sc.loop
        rows = [birth(s) for s in sc.rs.vw.SEEDS] + [birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)] + [birth(n) for n in names]
        rows += [region("actor", "OWNERS"), holding("actor", "OWNERS", "OWNERS"), holding("actor", "owner", "OWNERS")]
        for op in ("CREATE-OP", "CREATE-RULE"):
            rows += [region("operation", op), holding("operation", op, op)]
        rows += [region("object", "class:class"), holding("object", "class:class", "class:class"), link("class:kind", "class:class"), link("class:class", "class:kind")]
        rows += [region("object", "class:operation"), holding("object", "class:operation", "class:operation"), link("class:operation", "class:kind"), link("class:operation", "class:class")]
        rows += [region("object", "FOUNDING.CREATE-OP"), holding("object", "FOUNDING.CREATE-OP", "FOUNDING.CREATE-OP"), holding("object", "class:operation", "FOUNDING.CREATE-OP")]
        rows += [region("target", "FOUNDING.CREATE-OP.target"), holding("target", "FOUNDING.CREATE-OP.target", "FOUNDING.CREATE-OP.target"), holding("target", "class:operation", "FOUNDING.CREATE-OP.target")]
        rows += [region("object", "RULES.ordinary"), holding("object", "RULES.ordinary", "RULES.ordinary"), holding("object", "G1", "RULES.ordinary"), region("object", "G1"), holding("object", "G1", "G1")]
        rows += [region("target", "TGT.rules"), holding("target", "TGT.rules", "TGT.rules"), holding("target", "G1", "TGT.rules"), holding("target", "L21/CREATE-OP", "TGT.rules")]
        rows += [region("object", "L21/CREATE-OP"), holding("object", "L21/CREATE-OP", "L21/CREATE-OP"), region("target", "L21/CREATE-OP"), holding("target", "L21/CREATE-OP", "L21/CREATE-OP"), region("target", "G1"), holding("target", "G1", "G1")]
        founding = [{"actor": CR, "action": D(loop.SCOPE, ax), "object": "L21/CREATE-OP", "target": t} for ax, t in scopes] + [{"actor": CR, "action": loop.DECIDE, "object": "L21/CREATE-OP", "target": "L21/CREATE-OP"}]
        if not rule_after_act:
            rows += founding
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": "RM/CREATE-RULE", "target": t} for ax, t in (("actor", "OWNERS"), ("operation", "CREATE-RULE"), ("object", "RULES.ordinary"), ("target", "TGT.rules"))]
        rows.append({"actor": CR, "action": loop.DECIDE, "object": "RM/CREATE-RULE", "target": "RM/CREATE-RULE"})
        if held:          # AWIG-FR1 part 1B: a thing born BEFORE the act (a held thing: the act is a declaration with no write of its own); its kind link stands below the act or after it
            rows += [birth("oldop"), region("object", "oldop"), holding("object", "oldop", "oldop"), region("target", "oldop"), holding("target", "oldop", "oldop")]
            if held == "link-before":
                rows.append(link("oldop", "class:operation"))
        act_line = len(rows) + 1
        rows += [birth("newop"), link("newop", "class:operation"), region("object", "newop"), holding("object", "newop", "newop"), region("target", "newop"), holding("target", "newop", "newop"), birth("bareop")]
        if rule_after_act:
            rows += founding
        if held == "link-after":
            rows.append(link("oldop", "class:operation"))
        table, lines = sc.rs.encode(rows)
        return sc.loop.Record(lines, table), act_line

    WRITE = [{"action": "CREATE-INFO", "object": "newop"}, {"action": "CREATE-RELATIONSHIP", "object": "newop", "target": D("class:operation", "NS")}]

    def answer(self, rec, op, obj, at=None, rows=None):
        act = {"actor": "owner", "operation": op, "object": obj, "target": obj}
        if at is not None:
            act["at"] = at
        v = sc.loop.decide(act, rec, rows=rows)
        return v["verdict"], v["cite"], v["by"]

    def test_an_owner_create_op_whose_write_carries_its_kind_link_is_allowed_at_its_own_row_citing_the_founding_rule(self):
        rec, at = self.laid(False)
        self.assertEqual(self.answer(rec, "CREATE-OP", "newop", at, self.WRITE), ("ALLOW", "L21/CREATE-OP", "membership"))
        self.assertEqual(self.answer(rec, "CREATE-OP", "newop", at, self.WRITE[:1])[0], "REFUSE", "the write without its kind link: no kind step into the class the rule's set lists")
        self.assertEqual(self.answer(rec, "CREATE-OP", "bareop", at + 6, [{"action": "CREATE-INFO", "object": "bareop"}])[0], "REFUSE", "an operation with no kind row of its own stays refused")

    def test_fr1b_an_owner_create_op_on_a_thing_born_before_it_reads_allowed_at_its_row_only_when_the_kind_link_stands_below_the_act(self):
        """AWIG-FR1 part 1B: the kind link of a thing born before the act stands with its birth (below the act): allowed at the act's own row citing the founding rule;
        THE PLANT: the same link left after the act and the act is refused at its row (L4, no kind step below the line) while the control read at the last line is allowed."""
        rec, at = self.laid(False, "link-before")
        self.assertEqual(self.answer(rec, "CREATE-OP", "oldop", at), ("ALLOW", "L21/CREATE-OP", "membership"))
        rec, at = self.laid(False, "link-after")
        self.assertEqual(self.answer(rec, "CREATE-OP", "oldop", at), ("REFUSE", "L4", "membership"))
        self.assertEqual(self.answer(rec, "CREATE-OP", "oldop", rec.next_position())[0:2], ("ALLOW", "L21/CREATE-OP"), "the control: read at the last line, with the link standing, the act is allowed")

    def test_the_plant_the_founding_rules_rows_placed_after_the_act_leave_the_act_refused_at_its_row(self):
        rec, at = self.laid(True)
        self.assertEqual(self.answer(rec, "CREATE-OP", "newop", at, self.WRITE), ("REFUSE", "L4", "membership"))
        # NOTE[SW6E-BN1 re-point] an act asked PAST the record's last line whose own birth row bears a name that already stands is refused by form (name:stands): newop stands in this record, so the control is the same act with a name that does not stand
        self.assertEqual(self.answer(rec, "CREATE-OP", "newop", rec.next_position(), self.WRITE)[0:2], ("REFUSE", "form:name-stands"), "the arm: past the last line the name newop stands, a thing is born once")
        fresh = [{"action": "CREATE-INFO", "object": "freshop"}, {"action": "CREATE-RELATIONSHIP", "object": "freshop", "target": self.D("class:operation", "NS")}]
        self.assertEqual(self.answer(rec, "CREATE-OP", "freshop", rec.next_position(), fresh)[0:2], ("ALLOW", "L21/CREATE-OP"), "the control: read after the rule's rows the same act with a name that does not stand is allowed")

    def test_an_amendment_of_a_founding_rule_is_refused_citing_l4_while_an_ordinary_rule_is_amendable(self):
        for placed in (False, True):
            rec, _ = self.laid(placed)
            self.assertEqual(self.answer(rec, "CREATE-RULE", "G1"), ("ALLOW", "RM/CREATE-RULE", "membership"), "the control: the rule-making rule allows an ordinary rule")
            self.assertEqual(self.answer(rec, "CREATE-RULE", "L21/CREATE-OP"), ("REFUSE", "L4", "membership"))


class TestFR1c5TheFoundingRuleOfTheGrant(unittest.TestCase):
    """AWIG-FR1 part 1C, fifth text, R2 (archi's table of 13 Nov row 7; board :10371 (4), :10386 (3)): the founding rule L21/GRANT is the founder's assertion (a board string is its source cell): actor OWNERS, operation GRANT, object OBJ.grant, target TGT.grant (the kind's own classes);
    each GRANT rule (the rules named GRANT/..., counted here from the side file's own rule rows, never typed) is a member of both sets by its own member lines. THE PLANT: a GRANT rule without its OBJ.grant (or TGT.grant) member line is refused at its first row; the same act with both member lines is allowed citing L21/GRANT."""
    RULE, OBJ, TGT = "L21/GRANT", "OBJ.grant", "TGT.grant"
    D = sc.line_form.Detailed
    SAMPLE = "GRANT/REGISTER-CAPABILITY/human"

    @staticmethod
    def rows_of(side, kind, name):
        return [r for r in side if r[0] == kind and r[1] == name]

    def test_the_founding_rule_is_the_founders_assertion_over_the_kinds_own_classes(self):
        w = world()
        rule = self.rows_of(w["side"], "rule", self.RULE)
        self.assertEqual(len(rule), 1)
        self.assertEqual((rule[0][2], rule[0][3]), (rar.GRANT_FOUNDING_SOURCE, rar.GRANT_FOUNDING_FAMILY))
        self.assertEqual(rar.GRANT_FOUNDING_FAMILY, "CAP-IS-LAW", "the owner's making of a GRANT rule is rule-making: the family the sight bound does not read")
        self.assertIsNone(re.match(r"steps\[\d+\]\.records\[\d+\]$", rule[0][2]), "the source cell is no pack pointer: step 2 reads it as asserted")
        self.assertEqual(dict((r[2], r[3]) for r in self.rows_of(w["side"], "scope", self.RULE)), {"actor": "OWNERS", "operation": "GRANT", "object": self.OBJ, "target": self.TGT})
        self.assertEqual([r[3] for r in self.rows_of(w["side"], "outcome", self.RULE)], ["OUT.permit"])
        self.assertEqual([r[3] for r in self.rows_of(w["side"], "cite", self.RULE)][0], "CAP-IS-LAW")
        self.assertEqual([c.id for c in w["gen"] if c.id == "G17." + self.RULE], [], "a rule of the rule-making family is no draft: no decision-act case, no sight bound read on its object set")
        self.assertEqual([c.expect for c in w["gen"] if c.id == "G4b.GRANT.human"], ["ALLOWED"], "the owner's act of GRANT over a thing of the kind lies in the founding rule")
        self.assertEqual(len(self.rows_of(w["side"], "decide", self.RULE)), 1)
        self.assertNotIn(self.RULE, set(r[3] for r in w["side"] if r[0] == "member" and r[1] == "RULES.ordinary"), "an amendment naming a founding rule reads outside the rule-making rule's object class")
        self.assertNotIn(self.RULE, w["model"].ordinary_rule_ids)

    def test_each_grant_rule_is_a_member_of_both_sets_once_and_no_other_rule_is(self):
        w = world()
        grants = sorted(r[1] for r in w["side"] if r[0] == "rule" and r[1].startswith("GRANT/"))
        self.assertGreater(len(grants), 0)
        rules = set(r[1] for r in w["side"] if r[0] == "rule")
        # RE-CUT ON PURPOSE (PART KD-1, archi :13170): a GRANT rule carries ONE kind link into class:grant and the kind sets list no member row of it; each set holds it by the one reading
        held = sorted(r[2] for r in w["side"] if r[0] == "link" and r[1] == rar.NESTING_LINK and r[3] == "class:grant" and r[2] in rules)
        self.assertEqual(held, grants, "one kind link for each GRANT rule, no other rule")
        for cls, axis in ((self.OBJ, "object"), (self.TGT, "target")):
            self.assertEqual([r[3] for r in w["side"] if r[0] == "member" and r[1] == cls and r[3] in rules], [], "no member row of a rule in " + cls)
            self.assertTrue(all(r[2] == axis for r in w["side"] if r[0] == "member" and r[1] == cls), cls)
        self.assertEqual(len([r for r in w["side"] if r[0] == "class" and r[1] == self.OBJ]), 1)
        self.assertEqual(len([r for r in w["side"] if r[0] == "class" and r[1] == self.TGT]), 1)
        self.assertIn(self.SAMPLE, grants)

    def test_the_sets_are_sets_by_condition(self):
        for cls in (self.OBJ, self.TGT):
            self.assertEqual(rar.value_of_class(cls), rar.SET_BY_CONDITION)

    def laid(self, hold_object=True, hold_target=True):
        """-> (record, the act's line). The founding rule's scope rows are the side file's; the rule SAMPLE stands a thing of both axes with the member lines asked for, below the act (the rule's own write, as its rows stand at its first row)."""
        D, CR, loop = self.D, sc.CREATOR, sc.loop
        birth = lambda n: {"actor": CR, "action": sc.CREATE, "object": n}
        region = lambda ax, t: {"actor": CR, "action": D(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}
        holding = lambda ax, m, t: {"actor": CR, "action": D(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}
        scopes = [(r[2], r[3]) for r in world()["side"] if r[0] == "scope" and r[1] == self.RULE]
        names = ("owner", "OWNERS", "GRANT", self.OBJ, self.TGT, self.RULE, self.SAMPLE)
        rows = [birth(s) for s in sc.rs.vw.SEEDS] + [birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)] + [birth(n) for n in names]
        rows += [region("actor", "OWNERS"), holding("actor", "OWNERS", "OWNERS"), holding("actor", "owner", "OWNERS"), region("operation", "GRANT"), holding("operation", "GRANT", "GRANT")]
        rows += [region("object", self.OBJ), holding("object", self.OBJ, self.OBJ), region("target", self.TGT), holding("target", self.TGT, self.TGT)]
        rows += [region("object", self.RULE), holding("object", self.RULE, self.RULE), region("target", self.RULE), holding("target", self.RULE, self.RULE)]
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": self.RULE, "target": t} for ax, t in scopes] + [{"actor": CR, "action": loop.DECIDE, "object": self.RULE, "target": self.RULE}]
        rows += [region("object", self.SAMPLE), holding("object", self.SAMPLE, self.SAMPLE), region("target", self.SAMPLE), holding("target", self.SAMPLE, self.SAMPLE)]
        if hold_object:
            rows.append(holding("object", self.SAMPLE, self.OBJ))
        if hold_target:
            rows.append(holding("target", self.SAMPLE, self.TGT))
        act_line = len(rows) + 1
        rows.append(birth("after-the-act"))
        table, lines = sc.rs.encode(rows)
        return loop.Record(lines, table), act_line

    def answer(self, rec, at):
        v = sc.loop.decide({"actor": "owner", "operation": "GRANT", "object": self.SAMPLE, "target": self.SAMPLE, "at": at}, rec)
        return v["verdict"], v["cite"], v["by"]

    def test_the_first_grant_rule_is_allowed_at_its_first_row_citing_the_founding_rule(self):
        rec, at = self.laid()
        self.assertEqual(self.answer(rec, at), ("ALLOW", self.RULE, "membership"))

    def test_the_plant_a_grant_rule_without_its_object_member_line_is_refused_at_its_first_row(self):
        rec, at = self.laid(hold_object=False)
        v = self.answer(rec, at)
        self.assertEqual(v[0], "REFUSE")
        self.assertNotEqual(v[1], self.RULE)
        ok, ok_at = self.laid()
        self.assertEqual(self.answer(ok, ok_at)[0:2], ("ALLOW", self.RULE), "the control: the same act with both member lines stands allowed")

    def test_the_plant_a_grant_rule_without_its_target_member_line_is_refused_at_its_first_row(self):
        rec, at = self.laid(hold_target=False)
        v = self.answer(rec, at)
        self.assertEqual(v[0], "REFUSE")
        self.assertNotEqual(v[1], self.RULE)

    def laid_write(self, hold_object=True, hold_target=True, with_owners_row=False):
        """AWIG-FR1 part 1C R3: -> (record, {name of a row: its line}). The rule SAMPLE laid as the real record lays a rule: its draft-rule row FIRST, then its own region and holds rows, a second rule OTHER between (its draft row and its member line into OBJ.grant), then the member lines asked for (after the act's first row), the sets
        OBJ.grant and TGT.grant by condition (each a value link to set-by-condition, a choice born before it, the two choices nested in the dimension members-told-by), OWNERS by listing; with_owners_row a member line of SAMPLE into OWNERS."""
        D, CR, loop = self.D, sc.CREATOR, sc.loop
        birth = lambda n: {"actor": CR, "action": sc.CREATE, "object": n}
        link = lambda c, p, w: {"actor": CR, "action": "CREATE-RELATIONSHIP", "object": c, "target": D(p, w)}
        region = lambda ax, t: {"actor": CR, "action": D(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}
        holding = lambda ax, m, t: {"actor": CR, "action": D(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}
        scopes = [(r[2], r[3]) for r in world()["side"] if r[0] == "scope" and r[1] == self.RULE]
        names = ("members-told-by", "EM", "set-by-condition", "set-by-listing", "CREATE-RELATIONSHIP", "CREATE-INFO", "owner", "OWNERS", "GRANT", self.OBJ, self.TGT, self.RULE, self.SAMPLE, "GRANT/OTHER")
        rows = [birth(s) for s in sc.rs.vw.SEEDS] + [birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE, loop.DRAFT)] + [birth(n) for n in names]
        rows += [link("set-by-condition", "members-told-by", "EM"), link("set-by-listing", "members-told-by", "EM"), link("OWNERS", "set-by-listing", "members-told-by"), link(self.OBJ, "set-by-condition", "members-told-by"), link(self.TGT, "set-by-condition", "members-told-by")]
        rows += [region("actor", "OWNERS"), holding("actor", "OWNERS", "OWNERS"), holding("actor", "owner", "OWNERS"), region("operation", "GRANT"), holding("operation", "GRANT", "GRANT")]
        rows += [region("object", self.OBJ), holding("object", self.OBJ, self.OBJ), region("target", self.TGT), holding("target", self.TGT, self.TGT)]
        rows += [region("object", self.RULE), holding("object", self.RULE, self.RULE), region("target", self.RULE), holding("target", self.RULE, self.RULE)]
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": self.RULE, "target": t} for ax, t in scopes] + [{"actor": CR, "action": loop.DECIDE, "object": self.RULE, "target": self.RULE}]
        at = {}
        def put(key, row):
            rows.append(row)
            at[key] = len(rows)
        put("draft", {"actor": "owner", "action": loop.DRAFT, "object": self.SAMPLE})
        put("other draft", {"actor": "owner", "action": loop.DRAFT, "object": "GRANT/OTHER"})
        put("region object", region("object", self.SAMPLE)); put("holds object", holding("object", self.SAMPLE, self.SAMPLE))
        put("region target", region("target", self.SAMPLE)); put("holds target", holding("target", self.SAMPLE, self.SAMPLE))
        put("other into OBJ", holding("object", "GRANT/OTHER", self.OBJ))
        if hold_object:
            put("into OBJ", holding("object", self.SAMPLE, self.OBJ))
        if hold_target:
            put("into TGT", holding("target", self.SAMPLE, self.TGT))
        if with_owners_row:
            put("into OWNERS", holding("actor", self.SAMPLE, "OWNERS"))
        rows.append(birth("after"))
        table, lines = sc.rs.encode(rows)
        return sc.loop.Record(lines, table), at

    def test_the_first_grant_rule_is_one_write_told_at_its_first_row_and_allowed_there_citing_the_founding_rule(self):
        rec, at = self.laid_write()
        loop = sc.loop
        told = rec.act_of_write(at["draft"], (), ())
        self.assertEqual((told["form"], told["actor"], told["operation"], told["object"], told["target"], told["write"]), (loop.FORM_RULE, "owner", "GRANT", self.SAMPLE, self.SAMPLE, at["draft"]))
        v = loop.decide({"actor": "owner", "operation": "GRANT", "object": self.SAMPLE, "target": self.SAMPLE, "at": at["draft"]}, rec, told["rows"], None)
        self.assertEqual((v["verdict"], v["cite"], v["by"]), ("ALLOW", self.RULE, "membership"))          # at its FIRST row, its region rows and member lines standing after it
        for k in ("region object", "holds object", "region target", "holds target", "into OBJ", "into TGT"):
            t = rec.act_of_write(at[k], (), ())
            self.assertEqual((t["form"], t["write"], t["rows"]), (loop.FORM_RULE, at["draft"], told["rows"]), k)          # every row of the rule is told as its write
            self.assertEqual(loop.decide({"actor": "owner", "operation": "GRANT", "object": self.SAMPLE, "target": self.SAMPLE, "at": at[k]}, rec, t["rows"], t["form"])["cite"], self.RULE, k)
        o = rec.act_of_write(at["other into OBJ"], (), ())
        self.assertEqual((o["form"], o["write"], o["thing"]), (loop.FORM_RULE, at["other draft"], "GRANT/OTHER"), "another rule's row is its own write's")
        self.assertNotIn(at["other into OBJ"], rec.rule_write(self.SAMPLE)["lines"])

    def test_the_plant_the_first_rule_without_either_member_line_is_refused_at_its_first_row_and_a_row_into_owners_is_no_row_of_its_write(self):
        loop = sc.loop
        for kw in ({"hold_object": False}, {"hold_target": False}):
            rec, at = self.laid_write(**kw)
            v = loop.decide({"actor": "owner", "operation": "GRANT", "object": self.SAMPLE, "target": self.SAMPLE, "at": at["draft"]}, rec, rec.rule_write(self.SAMPLE)["rows"])
            self.assertEqual(v["verdict"], "REFUSE", kw)
            self.assertNotEqual(v["cite"], self.RULE, kw)
        rec, at = self.laid_write(with_owners_row=True)
        self.assertNotIn(at["into OWNERS"], rec.rule_write(self.SAMPLE)["lines"], "OWNERS is a set by listing: the row is an act of its own")
        self.assertEqual(rec.act_of_write(at["into OWNERS"], (), ())["form"], loop.FORM_OWN)
        v = loop.decide({"actor": "owner", "operation": "GRANT", "object": self.SAMPLE, "target": self.SAMPLE, "at": at["draft"]}, rec, rec.rule_write(self.SAMPLE)["rows"])
        self.assertEqual((v["verdict"], v["cite"]), ("ALLOW", self.RULE))          # the control: the same write with the row into OWNERS beside it


class TestSH1P3fR2TheFoundingRuleOfTheRevoke(unittest.TestCase):
    """AWIG-SH1 part 3f, R2 (archi's word of 21 Nov, A3 and A4; mtr :10555): the founding rule L21/REVOKE, the mirror of L21/GRANT, is the founder's assertion (a board string is its source cell): actor OWNERS, operation REVOKE, object OBJ.grant, target TGT.grant (the kind's own classes);
    it is a thing of both axes and a member of TGT.record by its own rows, and NO member of OBJ.grant or TGT.grant (a founding rule is no GRANT rule). THE CASES: the owner's REVOKE of a GRANT rule is allowed citing it; alice's is refused; a REVOKE of a founding rule or of a rule that is no
    GRANT rule is refused. THE PLANTS: its rows after the cut (read at the decider), one answer of a case flipped, the rule scoped to the human class's sight (OBJ.grant@human)."""
    RULE, OBJ, TGT, OP = "L21/REVOKE", "OBJ.grant", "TGT.grant", "REVOKE"
    GRANT_RULE, FOUNDING_GRANT, NOT_A_GRANT_RULE = "GRANT/VIEW-SERVICE/human", "L21/GRANT", "BODY-DUTY/RECORD-LEVEL-FLOOR"
    D = sc.line_form.Detailed

    @staticmethod
    def rows_of(side, kind, name):
        return [r for r in side if r[0] == kind and r[1] == name]

    @staticmethod
    def cases(gen=None):
        return [c for c in (gen if gen is not None else world()["gen"]) if c.id.startswith("G21.REVOKE.")]

    def answer(self, rec, actor, obj, at=None):
        v = rar.case_verdict(rec, rar.Case("probe", "generated", {"actor": actor, "operation": self.OP, "object": obj, "target": obj}, "", "", ""))
        return v["verdict"], v["cite"], v["by"]

    def test_the_founding_rule_is_the_founders_assertion_over_the_kinds_own_classes(self):
        w = world()
        rule = self.rows_of(w["side"], "rule", self.RULE)
        self.assertEqual(len(rule), 1)
        self.assertEqual((rule[0][2], rule[0][3]), (rar.REVOKE_FOUNDING_SOURCE, rar.REVOKE_FOUNDING_FAMILY))
        self.assertEqual(rar.REVOKE_FOUNDING_FAMILY, rar.GRANT_FOUNDING_FAMILY, "the mirror: the same family as the founding rule of the grant")
        self.assertIsNone(re.match(r"steps\[\d+\]\.records\[\d+\]$", rule[0][2]), "the source cell is no pack pointer: step 2 reads it as asserted")
        self.assertEqual(dict((r[2], r[3]) for r in self.rows_of(w["side"], "scope", self.RULE)), {"actor": "OWNERS", "operation": self.OP, "object": self.OBJ, "target": self.TGT})
        self.assertEqual([r[3] for r in self.rows_of(w["side"], "outcome", self.RULE)], ["OUT.permit"])
        cites = [r[3] for r in self.rows_of(w["side"], "cite", self.RULE)]
        self.assertEqual(cites[0], "CAP-IS-LAW")
        self.assertEqual(cites, [r[3] for r in self.rows_of(w["side"], "cite", self.FOUNDING_GRANT)], "the cites of the pack's REVOKE are the pack's GRANT's")
        self.assertEqual(len(self.rows_of(w["side"], "decide", self.RULE)), 1)

    def test_the_rule_is_a_thing_of_both_axes_and_a_member_of_the_record_target_set_as_the_founding_rule_of_the_grant_is(self):
        side = world()["side"]
        for name in (self.RULE, self.FOUNDING_GRANT):
            self.assertEqual(sorted(r[2] for r in self.rows_of(side, "thing", name)), ["object", "target"], name)
            self.assertEqual([r[3] for r in side if r[0] == "link" and r[1] == rar.NESTING_LINK and r[2] == name], ["class:rule"], name)          # RE-CUT ON PURPOSE (PART KD-1): the founding rule carries ONE kind link into class:rule; class:rule is a kind of record (one nesting link), so TGT.record holds it
        self.assertEqual([r[3] for r in side if r[0] == "link" and r[1] == rar.NESTING_LINK and r[2] == "class:rule"].count("class:record"), 1)
        self.assertEqual([r[1] for r in side if r[0] == "member" and r[3] == self.RULE], [], "no set lists the founding rule: its kind link is its one statement")

    def test_the_generators_reading_of_the_revoke_operation_is_its_reading_of_the_grant_operation(self):
        """The premise of the rule (stop (b) of the plan): the pack's REVOKE reads as its GRANT in the generator: the object kind, the target kind, the situation axes and the cites; so one rule of the same shape serves both."""
        pack = world()["pack"]
        g, r = pack.op_by_name[rar.GRANT_FOUNDING_OP], pack.op_by_name[rar.REVOKE_FOUNDING_OP]
        self.assertEqual((r.obj_kind, r.tgt_kind, r.tgt_optional, [c["check"] for c in r.checks], r.cites(), r.law), (g.obj_kind, g.tgt_kind, g.tgt_optional, [c["check"] for c in g.checks], g.cites(), g.law))          # BUILD 5C: the checks stand where the situation axes stood
        self.assertEqual(r.obj_kind, "grant")
        self.assertEqual(world()["model"].target_class(r), world()["model"].target_class(g))
        self.assertEqual(world()["model"].object_class(r), world()["model"].object_class(g))

    def test_the_name_is_exact_and_the_succession_rule_stands_as_another_rule(self):
        side = world()["side"]
        names = sorted(set(r[1] for r in side if r[0] == "rule" and r[1].startswith("L21/REVOKE")))
        self.assertEqual(names, ["L21/REVOKE", "L21/REVOKE-SUCCESSION"])
        succ = dict((r[2], r[3]) for r in self.rows_of(side, "scope", "L21/REVOKE-SUCCESSION"))
        self.assertEqual(succ["operation"], "REVOKE-SUCCESSION")
        # AWIG-SW6E PART LT (PART LT [M2] (3)): the pin of ONE rule's content reads the generator's output for that rule, never a literal: a row of the law table may restate it
        gen_side = rar.parse_side(rar.generate(world()["pack"])[0])
        self.assertEqual(succ, dict((r[2], r[3]) for r in self.rows_of(gen_side, "scope", "L21/REVOKE-SUCCESSION")), "the succession rule is as the generator writes it")
        revoke = dict((r[2], r[3]) for r in self.rows_of(side, "scope", "L21/REVOKE"))
        self.assertNotEqual(succ["object"], revoke["object"], "the succession rule is untouched: another operation, another object")

    def test_no_founding_rule_and_no_rule_that_is_no_grant_rule_is_a_member_of_the_grant_sets_and_the_ordinary_rules_leave_it_out(self):
        w = world()
        grants = sorted(r[1] for r in w["side"] if r[0] == "rule" and r[1].startswith("GRANT/"))
        rules = set(r[1] for r in w["side"] if r[0] == "rule")
        held = sorted(r[2] for r in w["side"] if r[0] == "link" and r[1] == rar.NESTING_LINK and r[3] == "class:grant" and r[2] in rules)          # RE-CUT ON PURPOSE (PART KD-1): the kind link, not a member row
        self.assertEqual(held, grants, "the grant sets hold the GRANT rules and no other rule: only a GRANT rule carries the kind link into class:grant")
        for cls in (self.OBJ, self.TGT):
            self.assertEqual([r[3] for r in w["side"] if r[0] == "member" and r[1] == cls and r[3] in rules], [], cls)
        self.assertNotIn(self.RULE, set(r[3] for r in w["side"] if r[0] == "member" and r[1] == "RULES.ordinary"))
        self.assertNotIn(self.RULE, w["model"].ordinary_rule_ids)
        self.assertEqual([c.id for c in w["gen"] if c.id == "G17." + self.RULE], [], "a rule of the rule-making family is no draft: no decision-act case")

    def test_the_cases_read_the_design_s_answers_and_every_case_of_the_group_is_green(self):
        w = world()
        got = dict((c.id, c.expect) for c in self.cases())
        self.assertEqual(got, {
            "G21.REVOKE.owner." + self.GRANT_RULE: "ALLOWED",
            "G21.REVOKE.alice." + self.GRANT_RULE: "REFUSED",
            "G21.REVOKE.owner." + self.FOUNDING_GRANT: "REFUSED",
            "G21.REVOKE.owner." + self.RULE: "REFUSED",
            "G21.REVOKE.owner." + self.NOT_A_GRANT_RULE: "REFUSED"})
        rows, red, holes = rar.run_cases(w["record"], self.cases())
        self.assertEqual((red, holes), ([], []))

    def test_the_owner_s_revoke_of_a_grant_rule_cites_the_founding_rule_and_alice_s_cites_the_default(self):
        rec = world()["record"]
        self.assertEqual(self.answer(rec, "owner", self.GRANT_RULE), ("ALLOW", self.RULE, "membership"))
        self.assertEqual(self.answer(rec, "alice", self.GRANT_RULE)[0:2], ("REFUSE", "L4"))
        for obj in (self.FOUNDING_GRANT, self.RULE):
            self.assertEqual(self.answer(rec, "owner", obj), ("REFUSE", "L4", "membership"), obj)
        self.assertEqual(self.answer(rec, "owner", self.NOT_A_GRANT_RULE)[0], "REFUSE")

    def test_the_generated_case_of_a_revoke_over_a_grant_no_view_holds_has_the_owner_s_branch_as_the_grant_has(self):
        gen = dict((c.id, c) for c in world()["gen"])
        self.assertEqual(gen["G4b.REVOKE.human"].expect, "ALLOWED")
        self.assertIn(self.RULE, gen["G4b.REVOKE.human"].ground)
        self.assertEqual(gen["G4b.GRANT.human"].expect, "ALLOWED")
        self.assertIn(self.FOUNDING_GRANT, gen["G4b.GRANT.human"].ground)
        for cls in ("ai", "program"):
            for op in ("GRANT", "REVOKE"):
                if "G4b.%s.%s" % (op, cls) in gen:
                    self.assertEqual(gen["G4b.%s.%s" % (op, cls)].expect, "REFUSED", (op, cls))
        self.assertEqual(self.answer(world()["record"], "owner", "grant-z"), ("ALLOW", self.RULE, "membership"))

    # ---- the decider reads the rule as any rule, at the line; a founder's rule is in force from its last region row BEFORE the cut, and a rule asserted after the cut is no assertion (T1)
    def laid(self, the_cut_before_the_rule=False):
        """-> (record, the act's line). The rule L21/REVOKE is laid as the founder lays an asserted rule: its scope rows and its outcome row, no decision row. The rule GRANT_RULE stands a thing of both axes and a member of both sets. The cut (the recording office's birth) stands after the rule's last row
        (the control: the rows are the founder's) or before its first (the plant: the rows are an act's after the cut)."""
        D, CR, loop = self.D, sc.CREATOR, sc.loop
        birth = lambda n: {"actor": CR, "action": sc.CREATE, "object": n}
        region = lambda ax, t: {"actor": CR, "action": D(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}
        holding = lambda ax, m, t: {"actor": CR, "action": D(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}
        scopes = [(r[2], r[3]) for r in world()["side"] if r[0] == "scope" and r[1] == self.RULE]
        names = ("owner", "OWNERS", self.OP, self.OBJ, self.TGT, self.RULE, self.GRANT_RULE, "outcome")
        rows = [birth(s) for s in sc.rs.vw.SEEDS] + [birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)] + [birth(n) for n in names]
        rows += [region("actor", "OWNERS"), holding("actor", "OWNERS", "OWNERS"), holding("actor", "owner", "OWNERS"), region("operation", self.OP), holding("operation", self.OP, self.OP)]
        rows += [region("object", self.OBJ), holding("object", self.OBJ, self.OBJ), region("target", self.TGT), holding("target", self.TGT, self.TGT)]
        rows += [region("object", self.RULE), holding("object", self.RULE, self.RULE), region("target", self.RULE), holding("target", self.RULE, self.RULE)]
        rows += [region("object", self.GRANT_RULE), holding("object", self.GRANT_RULE, self.GRANT_RULE), region("target", self.GRANT_RULE), holding("target", self.GRANT_RULE, self.GRANT_RULE)]
        rows += [holding("object", self.GRANT_RULE, self.OBJ), holding("target", self.GRANT_RULE, self.TGT)]
        if the_cut_before_the_rule:
            rows.append(birth("recording-office"))
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": self.RULE, "target": t} for ax, t in scopes] + [{"actor": CR, "action": "outcome", "object": self.RULE, "target": self.RULE}]
        if not the_cut_before_the_rule:
            rows.append(birth("recording-office"))
        act_line = len(rows) + 1
        rows.append(birth("after-the-act"))
        table, lines = sc.rs.encode(rows)
        return loop.Record(lines, table), act_line

    def decide(self, rec, at, actor="owner", obj=None):
        obj = obj or self.GRANT_RULE
        v = sc.loop.decide({"actor": actor, "operation": self.OP, "object": obj, "target": obj, "at": at}, rec)
        return v["verdict"], v["cite"], v["by"]

    def test_a_founders_rule_is_in_force_at_the_line_after_the_cut_and_the_owner_s_revoke_of_a_grant_rule_cites_it(self):
        rec, at = self.laid()
        self.assertIsNotNone(rec.cut)
        self.assertEqual(self.decide(rec, at), ("ALLOW", self.RULE, "membership"))

    def test_the_plant_the_rows_of_the_founding_rule_after_the_cut_leave_the_owner_s_revoke_refused_at_its_line(self):
        rec, at = self.laid(the_cut_before_the_rule=True)
        v = self.decide(rec, at)
        self.assertEqual(v[0], "REFUSE")
        self.assertNotEqual(v[1], self.RULE)
        ok, ok_at = self.laid()
        self.assertEqual(self.decide(ok, ok_at)[0:2], ("ALLOW", self.RULE), "the control: the same rows before the cut stand in force")

    def test_the_plant_one_expected_answer_of_a_case_flipped_is_red_and_the_control_green(self):
        w = world()
        cases = self.cases()
        rows, red, holes = rar.run_cases(w["record"], cases)
        self.assertEqual(red, [], "the control")
        for i in range(len(cases)):
            flipped = [rar.Case(c.id, c.group, c.point, c.at, ("REFUSED" if c.expect == "ALLOWED" else "ALLOWED") if n == i else c.expect, c.ground) for n, c in enumerate(cases)]
            rows, red, holes = rar.run_cases(w["record"], flipped)
            self.assertEqual(red, [cases[i].id], "the flipped case alone is red")

    def test_the_plant_the_rule_scoped_to_the_human_class_s_sight_refuses_the_owner_s_revoke_of_the_grant_rule(self):
        text = world()["committed"]
        row = "scope\tL21/REVOKE\tobject\tOBJ.grant\t-"
        self.assertEqual(text.count(row), 1)
        planted = text.replace(row, "scope\tL21/REVOKE\tobject\tOBJ.grant@human\t-")
        rec = rar.build_record(planted)[0]
        self.assertEqual(self.answer(rec, "owner", self.GRANT_RULE)[0], "REFUSE", "OBJ.grant@human holds the grants in the human's sight, and a GRANT rule is in no view")
        rows, red, holes = rar.run_cases(rec, self.cases())
        self.assertIn("G21.REVOKE.owner." + self.GRANT_RULE, red)
        self.assertEqual(self.answer(world()["record"], "owner", self.GRANT_RULE)[0], "ALLOW", "the control")


class TestFR1DFoundingRulesForInformationAndTheBody(unittest.TestCase):
    """AWIG-FR1 part 1D: the gate's answer for each of the three new rules over a small record laid by hand from the side file's own scope rows (the rule's four scopes; the kind frame, the actors and the rule-making rule laid by hand), decided by loop.decide.
    R1 L21/CREATE-INFO: a blob born by the owner in its own write (its kind link into class:blob) is ALLOWED at its own row; THE PLANT: class:blob left out of the object set and the birth is refused by form.
    R2 BODY-ACTS/CREATE-OP: the body (the thing SYSTEM) is ALLOWED; THE PLANTS: the rule with OWNERS in place of SYSTEM (the body refused) and another actor (alice, PC_RUNTIME) refused.
    R3 BODY-ACTS/CREATE-INFO: by hand-laid cases only (no real act of the body carries a kind link into a class the set holds); the same plants."""
    D = sc.line_form.Detailed
    BLOB, OTHER_KIND = "class:blob", "class:view"
    INFO = TestFR1AFoundingRules.INFO

    def lay(self, rule, op, kcs, kind, hold=None, actor_scope=None):
        """-> (record, the act's line). `hold`: the kind classes the object set and the target set hold (default: kcs); `actor_scope`: the rule's actor scope in place of the side file's (the plant); `kind`: the kind class the act's thing is linked into by its own write."""
        D, CR = self.D, sc.CREATOR
        hold = kcs if hold is None else hold
        birth = lambda n: {"actor": CR, "action": sc.CREATE, "object": n}
        region = lambda ax, t: {"actor": CR, "action": D(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}
        holding = lambda ax, m, t: {"actor": CR, "action": D(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}
        link = lambda c, p: {"actor": CR, "action": "CREATE-RELATIONSHIP", "object": c, "target": D(p, "NS")}
        fs = "FOUNDING." + op
        scopes = [(r[2], r[3]) for r in world()["side"] if r[0] == "scope" and r[1] == rule]
        if actor_scope:
            scopes = [(ax, actor_scope if ax == "actor" else v) for ax, v in scopes]
        names = []
        for n in ("owner", "OWNERS", "SYSTEM", "alice", "PC_RUNTIME", op, "CREATE-RULE", "CREATE-INFO", "CREATE-RELATIONSHIP", "class:class", "class:kind") + tuple(kcs) + (self.OTHER_KIND, fs, fs + ".target", rule, "RULES.ordinary", "TGT.rules", "G1", "RM/CREATE-RULE"):
            if n not in names:
                names.append(n)
        loop = sc.loop
        rows = [birth(s_) for s_ in sc.rs.vw.SEEDS] + [birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)] + [birth(n) for n in names]
        rows += [region("actor", "OWNERS"), holding("actor", "OWNERS", "OWNERS"), holding("actor", "owner", "OWNERS")]
        for x in ("SYSTEM", "alice", "PC_RUNTIME"):
            rows += [region("actor", x), holding("actor", x, x)]
        for o_ in (op, "CREATE-RULE"):
            rows += [region("operation", o_), holding("operation", o_, o_)]
        rows += [region("object", "class:class"), holding("object", "class:class", "class:class"), link("class:kind", "class:class"), link("class:class", "class:kind")]
        for kc in tuple(kcs) + (self.OTHER_KIND,):
            if kc not in ("class:class", "class:kind"):
                rows += [region("object", kc), holding("object", kc, kc), link(kc, "class:kind"), link(kc, "class:class")]
        rows += [region("object", fs), holding("object", fs, fs)] + [holding("object", kc, fs) for kc in hold]
        rows += [region("target", fs + ".target"), holding("target", fs + ".target", fs + ".target")] + [holding("target", kc, fs + ".target") for kc in hold]
        rows += [region("object", "RULES.ordinary"), holding("object", "RULES.ordinary", "RULES.ordinary"), holding("object", "G1", "RULES.ordinary"), region("object", "G1"), holding("object", "G1", "G1")]
        rows += [region("target", "TGT.rules"), holding("target", "TGT.rules", "TGT.rules"), holding("target", "G1", "TGT.rules"), holding("target", rule, "TGT.rules")]
        rows += [region("object", rule), holding("object", rule, rule), region("target", rule), holding("target", rule, rule), region("target", "G1"), holding("target", "G1", "G1")]
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": rule, "target": t} for ax, t in scopes] + [{"actor": CR, "action": loop.DECIDE, "object": rule, "target": rule}]
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": "RM/CREATE-RULE", "target": t} for ax, t in (("actor", "OWNERS"), ("operation", "CREATE-RULE"), ("object", "RULES.ordinary"), ("target", "TGT.rules"))]
        rows.append({"actor": CR, "action": loop.DECIDE, "object": "RM/CREATE-RULE", "target": "RM/CREATE-RULE"})
        act_line = len(rows) + 1
        rows += [birth("thing1"), link("thing1", kind), region("object", "thing1"), holding("object", "thing1", "thing1"), region("target", "thing1"), holding("target", "thing1", "thing1")]
        table, lines = sc.rs.encode(rows)
        self.write = [{"action": "CREATE-INFO", "object": "thing1"}, {"action": "CREATE-RELATIONSHIP", "object": "thing1", "target": D(kind, "NS")}]
        return sc.loop.Record(lines, table), act_line

    def ask(self, rec, at, actor, op):
        v = sc.loop.decide({"actor": actor, "operation": op, "object": "thing1", "target": "thing1", "at": at}, rec, rows=self.write)
        return v["verdict"], v["cite"], v["by"]

    # ---- R1 L21/CREATE-INFO
    def test_r1_an_owner_blob_birth_whose_write_carries_its_kind_link_is_allowed_at_its_own_row_citing_l21_create_info(self):
        for kind in self.INFO:
            rec, at = self.lay("L21/CREATE-INFO", "CREATE-INFO", self.INFO, kind)
            self.assertEqual(self.ask(rec, at, "owner", "CREATE-INFO"), ("ALLOW", "L21/CREATE-INFO", "membership"), kind)
            for other in ("alice", "SYSTEM", "PC_RUNTIME"):
                self.assertEqual(self.ask(rec, at, other, "CREATE-INFO")[:2], ("REFUSE", "L4"), "the owner's rule gives the body and every other actor nothing: " + other)

    def test_r1_a_thing_of_a_kind_the_rule_does_not_list_stays_refused(self):
        rec, at = self.lay("L21/CREATE-INFO", "CREATE-INFO", self.INFO, self.OTHER_KIND)
        self.assertEqual(self.ask(rec, at, "owner", "CREATE-INFO")[0], "REFUSE")
        self.assertNotEqual(self.ask(rec, at, "owner", "CREATE-INFO")[1], "L21/CREATE-INFO")

    def test_r1_the_plant_class_blob_left_out_of_the_object_set_refuses_the_blob_birth_by_form(self):
        rec, at = self.lay("L21/CREATE-INFO", "CREATE-INFO", self.INFO, self.BLOB, hold=tuple(k for k in self.INFO if k != self.BLOB))
        v = self.ask(rec, at, "owner", "CREATE-INFO")
        self.assertEqual((v[0], v[2]), ("REFUSE", "form"), "no founding set on the object axis holds class:blob: the blob is no thing of the axis")
        self.assertEqual(v[1].split(":")[0], "form")
        rec2, at2 = self.lay("L21/CREATE-INFO", "CREATE-INFO", self.INFO, "class:standing_item", hold=tuple(k for k in self.INFO if k != self.BLOB))
        self.assertEqual(self.ask(rec2, at2, "owner", "CREATE-INFO"), ("ALLOW", "L21/CREATE-INFO", "membership"), "the control: the other kind classes of the set still pass")

    # ---- R2 BODY-ACTS/CREATE-OP
    def test_r2_the_bodys_create_op_whose_write_carries_its_kind_link_is_allowed_citing_the_body_acts_rule(self):
        rec, at = self.lay("BODY-ACTS/CREATE-OP", "CREATE-OP", ("class:operation",), "class:operation")
        self.assertEqual(self.ask(rec, at, "SYSTEM", "CREATE-OP"), ("ALLOW", "BODY-ACTS/CREATE-OP", "membership"))
        for other in ("owner", "alice", "PC_RUNTIME"):
            self.assertEqual(self.ask(rec, at, other, "CREATE-OP")[:2], ("REFUSE", "L4"), "an allowance of the thing SYSTEM alone: " + other)

    def test_r2_the_plant_the_rule_with_owners_in_place_of_system_refuses_the_body(self):
        rec, at = self.lay("BODY-ACTS/CREATE-OP", "CREATE-OP", ("class:operation",), "class:operation", actor_scope="OWNERS")
        self.assertEqual(self.ask(rec, at, "SYSTEM", "CREATE-OP")[:2], ("REFUSE", "L4"), "the body's act at row 14695 reads refused")
        self.assertEqual(self.ask(rec, at, "owner", "CREATE-OP"), ("ALLOW", "BODY-ACTS/CREATE-OP", "membership"), "the control: the plant moved the rule's actor, so the owner now passes")

    # ---- R3 BODY-ACTS/CREATE-INFO (hand-laid cases only: no real act of the body carries a kind link into a class the set holds)
    def test_r3_the_bodys_create_info_of_a_blob_is_allowed_citing_the_body_acts_rule_by_a_hand_laid_case(self):
        for kind in self.INFO:
            rec, at = self.lay("BODY-ACTS/CREATE-INFO", "CREATE-INFO", self.INFO, kind)
            self.assertEqual(self.ask(rec, at, "SYSTEM", "CREATE-INFO"), ("ALLOW", "BODY-ACTS/CREATE-INFO", "membership"), kind)
            for other in ("owner", "alice", "PC_RUNTIME"):
                self.assertEqual(self.ask(rec, at, other, "CREATE-INFO")[:2], ("REFUSE", "L4"), other)

    def test_r3_the_plants_owners_in_place_of_system_and_class_blob_out_of_the_set(self):
        rec, at = self.lay("BODY-ACTS/CREATE-INFO", "CREATE-INFO", self.INFO, self.BLOB, actor_scope="OWNERS")
        self.assertEqual(self.ask(rec, at, "SYSTEM", "CREATE-INFO")[:2], ("REFUSE", "L4"))
        rec, at = self.lay("BODY-ACTS/CREATE-INFO", "CREATE-INFO", self.INFO, self.BLOB, hold=tuple(k for k in self.INFO if k != self.BLOB))
        v = self.ask(rec, at, "SYSTEM", "CREATE-INFO")
        self.assertEqual((v[0], v[2]), ("REFUSE", "form"))

    def test_the_body_acts_rules_cite_the_ledgers_spelling_of_the_two_laws(self):
        ledger = read(os.path.join(REPO, "planning", "method", "AWIG-DERIVATION-LEDGER-v0.3-2026-11-01.tsv"))
        ids = set(ln.split("\t")[0] for ln in ledger.split("\n"))
        self.assertTrue({"L05", "L15"} <= ids)
        self.assertNotIn("L5", ids, "archi's table writes L5; the ledger spells L05")


class TestSV1TheLoadRowOfTheCaseFixtureProgram(unittest.TestCase):
    """AWIG-SV1 part 1 (archi :10370): the side file gains ONE row kind, load, in SIDE_KINDS and not in BOOK_KINDS (no case world appends it); the side file holds ONE load row, of the case fixture program prog1, so the candidate holds prog1 loaded from
    its first rows; the generator's own rule book passes the kind and decides nothing new (it is not the decider and is given no reading of a run)."""

    def test_the_kind_is_a_side_kind_and_no_book_kind(self):
        self.assertIn(rar.LOAD, rar.SIDE_KINDS)
        self.assertNotIn(rar.LOAD, rar.BOOK_KINDS)
        self.assertEqual((rar.LOAD, rar.INCARNATION_LOAD), ("load", "INCARNATION-LOAD"))
        for name, rows in rar.WORLDS.items():
            self.assertNotIn(rar.LOAD, [r[0] for r in rows], name)

    def test_the_side_file_holds_one_load_row_and_it_is_the_case_fixture_programs(self):
        rows = [r for r in world()["side"] if r[0] == rar.LOAD]
        self.assertEqual([r[1] for r in rows], list(rar.ACTORS_BY_CAT["program"]))
        self.assertEqual(len(rows), 1)
        side_rows = [r for r in world()["side"] if r[0] == "member" and r[1] == "CAT.program"]
        self.assertEqual([r[3] for r in side_rows], ["prog1"], "the loaded program is the member of the program class")
        self.assertEqual(len([ln for ln in read(rar.SIDE_PATH).split("\n") if ln.startswith(rar.LOAD + "\t")]), 1)

    def test_the_scratch_record_holds_the_load_row_and_its_rule_book_reads_none_of_it(self):
        rec = world()["record"]
        acts = [sc.line_form.decode_line(ln, rec.table)[0] for ln in rec.lines]
        loads = [(r["actor"], r["object"]) for r in acts if r["action"] == rar.INCARNATION_LOAD]
        self.assertEqual(loads, [(rar.CREATOR, "prog1")])
        stripped = "".join(ln + "\n" for ln in world()["text"].split("\n") if ln and not ln.startswith(rar.LOAD + "\t"))
        self.assertEqual(rec.events, rar.build_record(stripped)[0].events, "the load row adds no event to the rule book")

    @staticmethod
    def _without_and_with():
        w = world()
        side_text = w["text"]
        stripped = "".join(ln + "\n" for ln in side_text.split("\n") if ln and not ln.startswith(rar.LOAD + "\t"))
        assert stripped != side_text
        return w, rar.build_record(stripped)[0], w["hand"] + w["gen"]

    def test_the_generators_cases_answer_by_the_load_row_programs_open_with_it_and_not_open_without_it(self):
        # NOTE[SW6E-M2-REPOINT] archi's re-aim (board :12408 (6)): under the ONE decider the load row is read, so the property is (i) with it every case of a program actor gives its written answer; (ii) without it every case whose actor is a program reads REFUSE by form 'not open',
        # and every other case is equal. The two counts are read from the cases; no figure is typed. (The six held HANDOVER cases are red with AND without the row, the same cases: PART SA-2's, held; they are named by the equality of the two red lists, not mended here.)
        w, rec2, cases = self._without_and_with()
        programs = set(rar.ACTORS_BY_CAT["program"])
        rows_with, red, holes_with = rar.run_cases(w["record"], cases)
        rows_without, red2, holes_without = rar.run_cases(rec2, cases)
        is_prog = [c.point.get("actor") in programs for c in cases]
        self.assertTrue(any(is_prog) and not all(is_prog))
        self.assertTrue(any(c.point.get("actor") == "prog1" for c in cases))
        by_id_prog = dict((c.id, p) for c, p in zip(cases, is_prog))
        # (i) with the load row every worked case gives its written answer, but the one held red (G17.L21/HANDOVER)
        self.assertEqual(red, HELD_RED)
        self.assertEqual(holes_with, holes_without, "the cases that read a hole are the same with and without the load row: the row moves no hole")
        # (ii) without it: each program case reads REFUSE by form 'not open'; every other case is equal
        n_prog = n_other = 0
        for p, rw, rn in zip(is_prog, rows_with, rows_without):
            if p:
                n_prog += 1
                self.assertEqual((rn[2], rn[3]), (rar.REFUSE, "form:not-open"), rn[0])
            else:
                n_other += 1
                self.assertEqual(rw, rn, rn[0])
        self.assertEqual(n_prog, sum(is_prog))
        self.assertEqual(n_prog + n_other, len(cases))
        # the cases red with the row and red without it, outside the program cases, are the same cases (the held ones): the row moves nothing else
        self.assertEqual([i for i in red if not by_id_prog[i]], [i for i in red2 if not by_id_prog[i]])

    def test_plant_a_programs_act_allowed_with_no_load_row_turns_red(self):
        # the plant: a program's act the text writes ALLOWED, asked of the record with no load row, is red (it reads REFUSE by form 'not open'); the control: the same act, asked with the row, is not red
        w, rec2, cases = self._without_and_with()
        programs = set(rar.ACTORS_BY_CAT["program"])
        allowed = [c for c in cases if c.point.get("actor") in programs and c.expect == "ALLOWED"]
        self.assertTrue(allowed, "a program's act written ALLOWED exists among the worked cases")
        rows_ctl, red_ctl, _ = rar.run_cases(w["record"], allowed)
        self.assertEqual(red_ctl, [])
        rows_pl, red_pl, _ = rar.run_cases(rec2, allowed)
        self.assertEqual(sorted(red_pl), sorted(c.id for c in allowed))
        self.assertTrue(all((r[2], r[3]) == (rar.REFUSE, "form:not-open") for r in rows_pl))
        # and one case made up: a program's act written ALLOWED over an act the law refuses, with the row: red too
        c0 = allowed[0]
        made = rar.Case("PLANT.prog", "plant", dict(c0.point, operation="NO-SUCH-OPERATION"), c0.at, "ALLOWED", "plant")
        self.assertEqual(rar.run_cases(w["record"], [made])[1], ["PLANT.prog"])

    def test_a_row_of_the_kind_is_read_not_refused(self):
        rows = rar.parse_side("kind\tname\taxis\tvalue\tnote\n%s\tprog1\t-\t-\tx\n" % rar.LOAD)
        self.assertEqual([(r[0], r[1]) for r in rows], [(rar.LOAD, "prog1")])
        with self.assertRaises(rar.RulesRefused):
            rar.parse_side("kind\tname\taxis\tvalue\tnote\nunload\tprog1\t-\t-\tx\n")


class TestSV1P2BTheShedIsTheDefinedOperationFunctionShed(unittest.TestCase):
    """AWIG-SV1 part 2B, second text (archi :10461, :10469, :10475, rule T7): the shed is the defined operation FUNCTION-SHED (a case-fixture thing of the operation axis) with seven parameters (the body's nine fields less kind and function) carrying the
    held parameters' definition rows (kind row first, then shape, then range 'not stated'), final_act of the kind two choices with the record's own no and yes nested under it, each parameter's input row nested with EM in the operation; the owner's decided rule
    BODY-ACTS/FUNCTION-SHED over his set of programs, a set by listing; the three owed pack laws each a KEY-RULES line. THE PLANTS run on the side text: the set holding every program; the rule with no decide row; a law with no key line."""
    PARAMS = (("step", "line of numbers", "one dot"), ("of", "line of numbers", "one dot"), ("budget", "line of numbers", "tuple"), ("from_form", "injective values", "one dot"),
              ("to_form", "injective values", "one dot"), ("forced_by", "injective values", "one dot"), ("final_act", "two choices", "one dot"))
    SET, TWIN, RULE = "OWNER-SHED.programs", "OWNER-SHED.programs.target", "BODY-ACTS/FUNCTION-SHED"

    @staticmethod
    def side(text=None):
        return rar.parse_side(text) if text is not None else world()["side"]

    @staticmethod
    def shed_cases(model):
        return [c for c in rar.generated_cases(model) if c.id.startswith("G20.")]

    def test_the_word_is_the_defined_operation_everywhere_the_run_reading_names_it(self):
        rows = [r for r in self.side() if r[0] == "thing" and r[1] == "FUNCTION-SHED"]
        self.assertEqual([(r[2], r[4]) for r in rows], [("operation", rar.CASE_FIXTURE)])          # one thing, one name, a test thing
        self.assertEqual((rar.FUNCTION_SHED, sc.loop.rq.RUN_SHED), ("FUNCTION-SHED", "FUNCTION-SHED"))
        self.assertNotIn("function-shed", read(rar.SIDE_PATH))

    # RETIRED 15 Dec 2026 with board :13802 (mtr's word, by mgr's hand): test_the_parameters_are_the_bodys_fields_less_kind_and_function_each_a_case_fixture_thing; its own setup read a file that left with the old part (commit 1601195e6); its property is guarded elsewhere: the making's output: the side file sha256 b6207a60... equal across the removal and the copy's check rc 0

    def test_each_parameter_carries_its_definition_rows_the_kind_row_first_and_every_range_is_not_stated(self):
        for p, kind, shape in self.PARAMS:
            rows = [r for r in self.side() if r[0] == "link" and r[2] == p and r[1] in (rar.FIELD_KIND, rar.FIELD_SHAPE, rar.FIELD_RANGE)]
            self.assertEqual([(r[1], r[3]) for r in rows], [(rar.FIELD_KIND, kind), (rar.FIELD_SHAPE, shape), (rar.FIELD_RANGE, "not stated")], p)          # the order is the side file's: kind, shape, range
            self.assertEqual(sorted(r[5] for r in rows), [r[5] for r in rows], p)

    def test_final_acts_two_sides_are_the_records_own_no_and_yes_nested_under_it_and_born_by_no_row_of_this_part(self):
        nest = [(r[2], r[3]) for r in self.side() if r[0] == "link" and r[1] == rar.EM_DETAIL and r[3] == "final_act"]          # the choice rows of a definition: EM, '<parameter>:EM', as members-told-by's two choices stand (archi's ruling :10530)
        self.assertEqual(sorted(nest), [("no", "final_act"), ("yes", "final_act")])
        self.assertEqual([r for r in self.side() if r[0] == "link" and r[1] == rar.NESTING_LINK and r[3] == "final_act"], [], "no side of final_act is written by nesting-link: it is no choice row")
        for name in ("no", "yes"):
            self.assertEqual([r for r in self.side() if r[0] in ("thing", "class") and r[1] == name], [], "%s is the record's own thing, reused" % name)
        self.assertEqual(rar.SHED_TRUTH_SIDES, ("no", "yes"))

    def test_each_parameters_input_row_is_nested_with_em_in_the_operation(self):
        em = sorted((r[2], r[3]) for r in self.side() if r[0] == "link" and r[1] == rar.EM_DETAIL and r[3] == "FUNCTION-SHED")
        self.assertEqual(em, sorted(("FUNCTION-SHED.in." + p, "FUNCTION-SHED") for p, _k, _s in self.PARAMS))
        for p, _k, _s in self.PARAMS:
            self.assertEqual([(r[2], r[4]) for r in self.side() if r[0] == "thing" and r[1] == "FUNCTION-SHED.in." + p], [("object", rar.CASE_FIXTURE)], p)

    def test_the_owners_set_of_programs_is_a_set_by_listing_in_its_own_birth_and_so_is_its_target_twin(self):
        for cls, axis in ((self.SET, "object"), (self.TWIN, "target")):
            self.assertEqual(rar.value_of_class(cls), "set-by-listing", cls)
            self.assertEqual([r[2] for r in self.side() if r[0] == "class" and r[1] == cls], [axis])
            self.assertEqual([r[3] for r in self.side() if r[0] == "link" and r[1] == "members-told-by" and r[2] == cls], ["set-by-listing"])
            self.assertEqual([r[3] for r in self.side() if r[0] == "member" and r[1] == cls], list(rar.ACTORS_BY_CAT["program"]))
            at = dict((r[2] if r[0] == "link" else r[1], r[5]) for r in self.side() if (r[0] == "class" and r[1] == cls) or (r[0] == "link" and r[1] == "members-told-by" and r[2] == cls))
            self.assertLess(at[cls], min(r[5] for r in self.side() if r[0] == "member" and r[1] == cls), "the value row stands before the first member row")

    def test_the_rule_is_the_owners_decided_test_rule_with_the_four_scopes_and_its_cites(self):
        rows = [r for r in self.side() if r[1] == self.RULE and r[0] in ("rule", "scope", "outcome", "cite", "decide")]
        rule = [r for r in rows if r[0] == "rule"]
        self.assertEqual([(r[2], r[3]) for r in rule], [(rar.CASE_FIXTURE, "BODY-ACTS")], "source case fixture, never the founder's board string")
        self.assertEqual(dict((r[2], r[3]) for r in rows if r[0] == "scope"), {"actor": "SYSTEM", "operation": "FUNCTION-SHED", "object": self.SET, "target": self.TWIN})
        self.assertEqual([r[3] for r in rows if r[0] == "outcome"], ["OUT.permit"])
        self.assertEqual([r[3] for r in rows if r[0] == "cite"], ["BODY-ACTS", "L15", "L05"])
        self.assertEqual(len([r for r in rows if r[0] == "decide"]), 1)

    def test_archis_cases_the_listed_program_allowed_citing_the_rule_the_other_refused_by_the_default_and_another_actor_refused(self):
        w = world()
        cases = self.shed_cases(w["model"])
        self.assertGreaterEqual(len(cases), 3)
        rows, red, _ = rar.run_cases(w["record"], cases)
        self.assertEqual(red, [])
        by = dict((r[0], r) for r in rows)
        allowed = by["G20.FUNCTION-SHED.prog1"]
        self.assertEqual((allowed[2], allowed[3]), (rar.ALLOW, self.RULE))
        unlisted = by["G20.FUNCTION-SHED.unlisted"]
        self.assertEqual((unlisted[2], unlisted[3]), (rar.REFUSE, "L4"))
        others = [r for cid, r in by.items() if ".by." in cid]
        self.assertGreaterEqual(len(others), 8)
        self.assertEqual(set((r[2], r[3]) for r in others), set([(rar.REFUSE, "L4")]))

    def test_the_plant_the_set_holds_every_program_the_unlisted_program_is_shed_and_the_case_is_red(self):
        w = world()
        text = w["committed"]
        row = "member\t%s\tobject\tprog1\t-\n" % self.SET
        row_t = "member\t%s\ttarget\tprog1\t-\n" % self.TWIN
        self.assertEqual((text.count(row), text.count(row_t)), (1, 1))
        rec = rar.build_record(text.replace(row, row + "member\t%s\tobject\tprog-unlisted\t-\n" % self.SET).replace(row_t, row_t + "member\t%s\ttarget\tprog-unlisted\t-\n" % self.TWIN))[0]
        rows, red, _ = rar.run_cases(rec, self.shed_cases(w["model"]))
        self.assertEqual(red, ["G20.FUNCTION-SHED.unlisted"])

    def test_the_plant_a_decided_rule_read_as_a_draft_the_body_is_refused_by_the_default_and_the_case_is_red(self):
        w = world()
        text = w["committed"]
        row = "decide\t%s\t-\t-\t-\n" % self.RULE
        self.assertEqual(text.count(row), 1)
        rec = rar.build_record(text.replace(row, ""))[0]
        rows, red, _ = rar.run_cases(rec, self.shed_cases(w["model"]))
        self.assertEqual(red, ["G20.FUNCTION-SHED.prog1"])
        self.assertEqual(dict((r[0], r[2:4]) for r in rows)["G20.FUNCTION-SHED.prog1"], (rar.REFUSE, "L4"))

    def test_the_three_owed_laws_each_have_a_key_line_in_the_files_own_classes_by_what_their_pack_record_holds(self):
        w = world()
        data = w["pack"]
        import json
        recs = json.loads(read(w["pack"].path))["steps"][69]["records"]
        for rid, idx, cls in (("CONST-SURVIVAL-NO-INVENTED-AUTHORITY", 3, "NO-ACTOR"), ("CONST-SURVIVAL-NO-PERSON-OR-VAULT", 4, "NO-ACTOR"), (rar.SURVIVAL_ACT_RULE, 6, "NO-REFUSAL")):
            self.assertEqual(recs[idx]["payload"]["rule_id"], rid)
            self.assertEqual((w["key"][rid]["old_row"], w["key"][rid]["class"], w["key"][rid]["scope"]), ("steps[69].records[%d]" % idx, cls, "WHOLE"), rid)
        self.assertEqual(recs[4]["payload"]["when"], [])          # PERSON-OR-VAULT names no actor and no operation
        self.assertNotIn("when", recs[6]["payload"])          # SURVIVAL-ACT-RECORDED holds no when and no then
        self.assertNotIn("then", recs[6]["payload"])

    def test_the_plant_a_law_with_no_key_line_stands_missing(self):
        w = world()
        key = dict(w["key"])
        del key[rar.SURVIVAL_ACT_RULE]
        rows, missing = rar.accounting(w["pack"], w["record"].book, key)
        self.assertEqual(missing, [rar.SURVIVAL_ACT_RULE])

    def test_a_definitions_range_row_is_never_read_as_a_nesting_source_by_the_scratch_record(self):
        rec = world()["record"]
        self.assertEqual([c for c in rec.links.source if c in [p for p, _k, _s in self.PARAMS]], [])


class TestSH1P2TheViewPairListsItsKindClass(unittest.TestCase):
    """AWIG-SH1 part P2's view step (archi's words :10496, :10497, :10515): a thing is a member of OBJ.view and of TGT.view by its kind link into class:view, so each set LISTS the kind class (one member line, no thing row: step 1 holds it);
    each OBJ.view@<class> is what its note says, the members of OBJ.view that VIEW.<class> lists, so it lists class:view wherever VIEW.<class> does. view-z has no kind link and stays refused. OBJ.rule, OBJ.record and TGT.record are not touched.
    Every figure is read from the side file by the test itself: no typed count of a member row, no line number."""
    KC = "class:view"
    ACTOR_CLASSES = ("human", "ai", "program", "system")
    RULE = "GRANT/VIEW-SERVICE/human"

    @staticmethod
    def listed(side, cls):
        return [r[3] for r in side if r[0] == "member" and r[1] == cls]

    def test_the_view_pair_each_lists_the_kind_class_once_beside_its_two_test_things(self):
        w = world()
        for cls in ("OBJ.view", "TGT.view"):
            mem = self.listed(w["side"], cls)
            self.assertEqual(mem.count(self.KC), 1, cls)
            kinded = set(r[2] for r in w["side"] if r[0] == "link" and r[1] == "nesting-link" and r[3] == self.KC)          # [SW6E-P4A re-cut: the two test things take their one kind link at their birth and the sets list them no more]
            self.assertIn("view-a", kinded)
            self.assertIn("view-z", kinded)
            self.assertNotIn("view-a", mem)
            self.assertNotIn("view-z", mem)

    def test_each_view_sight_class_is_the_members_of_obj_view_that_its_view_lists(self):
        """archi :12292 (4): the sight class OBJ.view@<class> is no longer pinned (his rows replace it); what stays: the members of OBJ.view that VIEW.<class> lists, computed here from the side file's member lines, never typed; the kind class lies in each, view-z only in the system's."""
        w = world()
        worlds = dict((r[2], r[3]) for r in w["side"] if r[0] == "link" and r[1] == "nesting-source")
        placed = set((r[2], r[3]) for r in w["side"] if r[0] == "link" and r[1] == "nesting-link")
        for c in self.ACTOR_CLASSES:
            v = "VIEW." + c
            kinded = set(r[2] for r in w["side"] if r[0] == "link" and r[1] == "nesting-link" and r[3] == self.KC)          # [SW6E-P4A re-cut: a thing of kind view is a member of OBJ.view by its kind link]
            if v in worlds:          # RE-CUT ON PURPOSE (AWIG-SW6E BUILD 4A-3 (b)): a view told by a world holds what lies in its world (the nesting links of the side file); the kind class lies in no place and is no member
                sight = (set(self.listed(w["side"], "OBJ.view")) | kinded) & set(t for t, wd in placed if wd == worlds[v])
                self.assertNotIn(self.KC, sight, c)
            else:
                sight = (set(self.listed(w["side"], "OBJ.view")) | kinded) & set(self.listed(w["side"], v))
                self.assertIn(self.KC, sight, c)
            self.assertIn("view-a", sight)
            self.assertEqual("view-z" in sight, c == "system", c)

    def test_the_kind_class_has_no_thing_row_and_is_no_thing_of_the_kind_view(self):
        """class:view stays held by step 1: no thing or class row of the side file, and not among the things of kind view (which would give it thing rows and a second entry in VIEW.*)."""
        w = world()
        self.assertEqual([r for r in w["side"] if r[0] in ("thing", "class", "name") and r[1] == self.KC], [])
        self.assertNotIn(self.KC, w["model"].members["view"])
        told = set(r[2] for r in w["side"] if r[0] == "link" and r[1] == "nesting-source")
        for v in sorted(set(r[1] for r in w["side"] if r[0] == "class" and r[1].startswith("VIEW."))):
            self.assertEqual(self.listed(w["side"], v).count(self.KC), 0 if v in told else 1, v)          # RE-CUT ON PURPOSE (4A-3 (b)): a view told by a world lists no kind class; the one that lists everything keeps its row

    def test_the_sets_that_list_the_kind_class_are_the_views_the_founding_sets_and_exactly_the_six_of_this_part(self):
        w = world()
        listing = sorted(set(r[1] for r in w["side"] if r[0] == "member" and r[3] == self.KC))
        extra = [c for c in listing if not c.startswith("VIEW.") and not c.startswith("FOUNDING.")]
        # was: exactly the six, OBJ.view, TGT.view and the four OBJ.view@<class> sight classes (typed). Now the sight classes are gone (archi :12292 (4)): the extra sets are the view pair alone, and each actor class's view VIEW.<class> lists the kind class (read from the side file, as the test at :2080 reads OBJ.view meet VIEW.<class>)
        self.assertEqual(extra, sorted(["OBJ.view", "SIGHT.system", "TGT.view"]))  # AWIG-SW6E PART 4 SITTING 2c: ADDENDUM 43 (3) mend keeps SIGHT.system (class:view is no rule's or grant's member): the extra sets are the view pair and SIGHT.system
        for c in self.ACTOR_CLASSES:
            self.assertIn(self.KC, self.listed(w["side"], "VIEW." + c), c)
            self.assertIn(self.KC, set(self.listed(w["side"], "OBJ.view")) & set(self.listed(w["side"], "VIEW." + c)), c)

    def test_the_other_kinds_with_test_things_only_are_not_touched(self):
        """archi :10515 (a), as KL-1 reads it: OBJ.rule, OBJ.record and TGT.record list the kind class of their own kind (the generator's own_kind_classes) and no other kind class."""
        w = world()
        own = w["model"].own_kind_classes
        for cls in ("OBJ.rule", "OBJ.record", "TGT.record"):
            kind = cls.partition(".")[2]
            want = [own[kind]] if kind in own else []
            self.assertEqual([m for m in self.listed(w["side"], cls) if m.startswith("class:")], want, cls)

    def test_view_z_of_a_human_stays_refused_and_a_declared_view_is_allowed_in_the_generated_cases(self):
        w = world()
        z = [c for c in w["gen"] if c.id == "G4b.VIEW-SERVICE.human"]
        self.assertEqual([c.expect for c in z], ["REFUSED"])
        rows, red, _holes = rar.run_cases(w["record"], z)
        self.assertEqual(red, [])
        self.assertEqual([r[1] for r in rows], ["REFUSED"])

    # ---- the gate: one small record laid from the side file's own rows for the human's grant of VIEW-SERVICE, decided by the one decider (loop.decide)
    D = sc.line_form.Detailed

    def laid(self, side, linked=True):
        """-> the record. The rule's scope rows and the member lists of the sets it names are the SIDE's; a view thing v1 stands with its kind link into class:view (linked) or without it; 'owner' is held by CAT.human."""
        D, CR, loop = self.D, sc.CREATOR, sc.loop
        birth = lambda n: {"actor": CR, "action": sc.CREATE, "object": n}
        region = lambda ax, t: {"actor": CR, "action": D(sc.rs.REGION, ax), "object": sc.rs.region_name(ax, t), "target": t}
        holding = lambda ax, m, t: {"actor": CR, "action": D(sc.rs.HOLDS, ax), "object": m, "target": sc.rs.region_name(ax, t)}
        link = lambda c, p: {"actor": CR, "action": "CREATE-RELATIONSHIP", "object": c, "target": D(p, "NS")}
        scopes = [(r[2], r[3]) for r in side if r[0] == "scope" and r[1] == self.RULE]
        sets = dict(scopes)
        mem = lambda cls: [r[3] for r in side if r[0] == "member" and r[1] == cls]
        things = ["v1", "v2", "view-a", "view-z"]
        worlds = dict((r[2], r[3]) for r in side if r[0] == "link" and r[1] == "nesting-source")          # RE-CUT ON PURPOSE (AWIG-SW6E BUILD 4A-3 (b)): a class told by a world lists no member row; the scratch lays its definition row and the nesting link of each thing the side file places in that world
        placed = set((r[2], r[3]) for r in side if r[0] == "link" and r[1] == "nesting-link")
        source = lambda c, w: {"actor": CR, "action": "CREATE-RELATIONSHIP", "object": c, "target": D(w, loop.SOURCE_WORD)}
        names = ["owner", "CAT.human", "VIEW-SERVICE", "CREATE-RELATIONSHIP", "class:class", "class:kind", "class:view", sets["object"], sets["target"], self.RULE] + things + sorted(set(worlds[sets[a]] for a in ("object", "target") if sets[a] in worlds))
        rows = [birth(x) for x in sc.rs.vw.SEEDS] + [birth(a) for a in sc.rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)] + [birth(n) for n in names]
        rows += [region("actor", "CAT.human"), holding("actor", "CAT.human", "CAT.human"), holding("actor", "owner", "CAT.human")]
        rows += [region("operation", "VIEW-SERVICE"), holding("operation", "VIEW-SERVICE", "VIEW-SERVICE")]
        rows += [region("object", "class:class"), holding("object", "class:class", "class:class"), link("class:kind", "class:class"), link("class:class", "class:kind")]
        rows += [region("object", "class:view"), holding("object", "class:view", "class:view"), link("class:view", "class:kind"), link("class:view", "class:class")]
        for ax in ("object", "target"):
            cls = sets[ax]
            rows += [region(ax, cls), holding(ax, cls, cls)] + [holding(ax, m, cls) for m in mem(cls)]
            for x in things:
                rows += [region(ax, x), holding(ax, x, x)]
            if cls in worlds:
                rows += [source(cls, worlds[cls])] + [link(x, worlds[cls]) for x in things if (x, worlds[cls]) in placed]
        if linked:
            rows.append(link("v1", "class:view"))
        rows += [{"actor": CR, "action": D(loop.SCOPE, ax), "object": self.RULE, "target": t} for ax, t in scopes] + [{"actor": CR, "action": loop.DECIDE, "object": self.RULE, "target": self.RULE}]
        table, lines = sc.rs.encode(rows)
        return sc.loop.Record(lines, table)

    def answer(self, rec, obj):
        v = sc.loop.decide({"actor": "owner", "operation": "VIEW-SERVICE", "object": obj, "target": obj}, rec)
        return v["verdict"], v["cite"], v["by"]

    def test_a_declared_view_in_the_root_is_allowed_citing_the_human_grant_and_a_view_thing_of_another_world_is_refused(self):
        """archi :12292 (4): the owner's VIEW-SERVICE on a declared view that lies in the root is ALLOWED citing the human grant; view-z (a view thing of a declared other world: no member of the root's class) is REFUSED."""
        rec = self.laid(world()["side"])
        self.assertEqual(self.answer(rec, "view-a"), ("ALLOW", self.RULE, "membership"))
        self.assertEqual(self.answer(rec, "view-z")[0], "REFUSE", "view-z lies in no member line of the root's class for the human")
        self.assertEqual(self.answer(rec, "v2")[0], "REFUSE", "a view thing the root's class does not list stays outside the grant")

    def test_plant_the_kind_link_taken_out_turns_the_view_thing_refused(self):
        rec = self.laid(world()["side"], linked=False)
        self.assertEqual(self.answer(rec, "v1")[0], "REFUSE", "the same thing without its kind link into class:view")

    def test_plant_a_side_file_whose_human_sight_class_lacks_the_kind_class_refuses_the_view_thing(self):
        # was: the member line (OBJ.view@human, class:view) taken out, and len(side) == len(world side) - 1 (the sight class named by type). Now: the object set the human's VIEW-SERVICE grant names is READ from the side file's scope rows, the lines taken out are the ones that set holds
        # for the kind class (counted by command, never typed), and the view thing stays refused without them.
        grant_set = dict((r[2], r[3]) for r in world()["side"] if r[0] == "scope" and r[1] == self.RULE)["object"]
        gone = [r for r in world()["side"] if r[0] == "member" and r[1] == grant_set and r[3] == self.KC]
        side = [r for r in world()["side"] if r not in gone]
        self.assertEqual(len(side), len(world()["side"]) - len(gone))
        self.assertNotIn(self.KC, self.listed(side, grant_set))
        rec = self.laid(side)
        self.assertEqual(self.answer(rec, "v1")[0], "REFUSE", "OBJ.view@human without class:view: the kind link reaches nothing the set lists")


class TestBodysOwnOperations(unittest.TestCase):
    """AWIG-SW6E PART I (archi :11776, :11777, :11780, :11782, :11783; the EP's A1, A2, A3): the body's own operations are read by command from the code's own registrations and stand in the side file with their definitions; every class of a real
    rule that is told by a condition holds its condition, its members made from the condition and none typed; each check can fail (the plants)."""

    @classmethod
    def setUpClass(cls):
        from tools.constitution import code_registrations as codereg
        cls.codereg = codereg
        cls.w = world()
        cls.rows = [ln.split("\t") for ln in cls.w["text"].split("\n") if ln and not ln.startswith("#") and not ln.startswith("kind\t")]

    # ---- A1: the list is never typed
    def test_the_list_made_again_from_src_equals_the_one_the_generator_used(self):
        again = self.codereg.read()
        used = self.w["pack"].code_regs
        self.assertEqual(again, used)
        self.assertGreaterEqual(len(again), 21, "the sixteen registrations of the kernel and observe modules and the seam's five windows")
        names = sorted(set(r["op"] for r in again))
        for must in ("READ", "BLOCK", "CONSUME", "ATTEST-ENGINE", "HANDOVER-CUSTODY", "RECOVER-TO-CHECKPOINT", "OBSERVE-PROCESS", "OBSERVE-RESOURCE", "OBSERVE-FILE", "OBSERVE-MOUNT", "OBSERVE-DEVICE", "OBSERVE-CONNECTION", "WRITE-ACTIVITY"):
            self.assertIn(must, names)

    def test_the_count_by_a_plain_line_scan_equals_the_readers_rows(self):
        """a second route to the same list: the lines of src/awigos that hold a gate.register( call, less the pack's own replay (a loop over a module dict registers one row per name)"""
        src = os.path.join(REPO, "src", "awigos")
        lines = 0
        for dp, dn, fn in os.walk(src):
            dn[:] = [d for d in dn if d != "__pycache__"]
            for f in fn:
                if f.endswith(".py"):
                    for ln in read(os.path.join(dp, f)).split("\n"):
                        if re.match(r"^\s*gate\.register\(", ln) or re.search(r"^\s*gate\.register\($", ln):
                            lines += 1
        regs = self.codereg.read()
        calls = set((r["file"], r["line"]) for r in regs)
        self.assertEqual(len(calls), lines - 1, "the plain scan finds every call the reader found, and the one replay call the reader leaves out")

    # RETIRED 15 Dec 2026 with board :13802 (mtr's word, by mgr's hand): test_a_plant_one_register_calls_input_renamed_in_a_scratch_copy_of_src_turns_the_comparison_red; its own setup read a file that left with the old part (commit 1601195e6); its property is guarded elsewhere: the making's output: the side file sha256 b6207a60... equal across the removal and the copy's check rc 0

    def test_the_definition_is_the_register_call_and_the_handlers_record(self):
        by = {}
        for r in self.w["pack"].code_regs:
            by.setdefault(r["op"], r)          # the first registration of a name stands (the file order)
        self.assertEqual(by["WRITE-ACTIVITY"]["params"], {})
        self.assertEqual(by["WRITE-ACTIVITY"]["object"], ("input", "about"))
        self.assertEqual(by["ATTEST-ENGINE"]["object"], ("constant", "engine"))
        self.assertEqual(by["ATTEST-ENGINE"]["action"], ("constant", "attestation"))
        self.assertEqual(by["BLOCK"]["object"], ("none",))
        self.assertEqual(by["BLOCK"]["target"], ("input", "target"))
        self.assertEqual(by["OBSERVE-PROCESS"]["object"], ("constructed", "proc:{pid}"))
        self.assertEqual(by["CREATE-VIEW"]["object"], ("constructed", "view:{name}"))
        for op in ("OBSERVE-PROCESS", "OBSERVE-RESOURCE"):
            self.assertEqual(by[op]["action"][0], "input")          # the event word is an input: a detail of the act's row, never a second operation (archi :11783 (5))

    # ---- A2: the definitions land
    def test_each_code_operation_stands_as_a_thing_of_the_operation_axis_with_its_input_rows(self):
        pack = self.w["pack"]
        op_things = set(r[1] for r in self.rows if r[0] == "thing" and r[2] == "operation")
        for o in pack.code_ops:
            self.assertIn(o.name, op_things)
            for i in o.inputs:
                nm = "%s.in.%s" % (o.name, i)
                self.assertTrue(any(r[0] == "thing" and r[1] == nm and r[2] == "object" for r in self.rows), nm)
                self.assertTrue(any(r[0] == "link" and r[1] == "EM" and r[2] == nm and r[3] == o.name for r in self.rows), nm)
        body = set(r[1] for r in self.rows if r[0] == "thing" and r[2] == "object")
        for n in ("engine", "gate-steps", "refused-open", "system-signer-ceremony", "wake-checklist", "genesis-pair"):
            self.assertIn(n, body)
            self.assertTrue(any(r[0] == "link" and r[1] == "nesting-link" and r[2] == n and r[3] == "root" for r in self.rows), "%s is nested in the root, the creator's assertion" % n)

    def test_no_grant_stands_beside_a_code_only_operation(self):
        for o in self.w["pack"].code_ops:
            self.assertFalse(any(r[0] == "rule" and r[1].startswith("GRANT/%s/" % o.name) for r in self.rows), o.name)

    # RETIRED 15 Dec 2026 with board :13802 (mtr's word, by mgr's hand): test_the_attestation_carries_its_true_object_the_engine_and_its_target_is_the_object_itself; its own setup read a file that left with the old part (commit 1601195e6); its property is guarded elsewhere: the making's output: the side file sha256 b6207a60... equal across the removal and the copy's check rc 0
    def _closure_under_root(self):
        edges = [(r[2], r[3]) for r in self.rows if r[0] == "link" and r[1] in ("nesting-link", "EM")]
        kids = {}
        for c, p in edges:
            kids.setdefault(p, []).append(c)
        seen, todo = {"root"}, ["root"]
        while todo:
            for y in kids.get(todo.pop(), ()):
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
        return seen

    def _members(self, cls_, ax):
        return [r[3] for r in self.rows if r[0] == "member" and r[1] == cls_ and r[2] == ax]

    def test_each_class_by_condition_holds_the_members_made_again_from_its_condition(self):
        under = self._closure_under_root()
        things = lambda ax: [r[1] for r in self.rows if r[0] == "thing" and r[2] == ax]
        for cls_, ax in (("ACTIVITIES", "object"), ("TGT.activities", "target")):
            want = sorted(x for x in dict.fromkeys(things(ax)) if x in under)
            self.assertEqual(sorted(self._members(cls_, ax)), want, cls_)
            self.assertGreater(len(want), 50)
        nature = rar.NATURE_OF_CLASS
        for cls_, ax in (("INSTRUCTIONS", "object"), ("TUNNEL-REQUESTS", "object"), ("TGT.tunnel-targets", "target")):
            want = sorted(t for t, n in rar.CASE_THINGS.items() if n == nature[cls_])
            self.assertEqual(sorted(self._members(cls_, ax)), want, cls_)
        own = world()["model"].own_kind_classes          # [SW6E-KL-1] OBJ.<kind> also lists the kind class of its kind, read from the generator, never typed
        kept_rule_blocks = sorted(rar.HAND_REGION_OPS.values())          # AWIG-SW6E PART 4 SITTING 2d RE-CUT, named old to new: the three rule blocks that a record of the pack bears (SYS-RECORD, OWNER-TUNNEL, EXTERNAL-TUNNEL) keep their listing in the kind set of the record (sitting 2, named, KD-1's kept: the scratch world holds no frame that lays their kind link), so OBJ.record lists them with the fixtures
        self.assertEqual(sorted(self._members("OBJ.record", "object")), sorted(["record-a", "record-z"] + rar.HAND_MEMBERS["record"] + ([own["record"]] if "record" in own else []) + kept_rule_blocks))
        for x in ("a1", "activity-a", "owner", "engine", "gate-steps", "OBSERVE-PROCESS", "CREATE-INFO", "record"):
            self.assertIn(x, self._members("ACTIVITIES", "object") if x != "record" else self._members("TGT.activities", "target"), x)
        for x in ("nowhere", "f9"):          # the case world's own refusals stand: these hang, they lie in no root (RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (a), archi :13144: x2 was among them; a case fixture lies in the root by its own link now, as the old law has every record in the mother space)
            self.assertNotIn(x, self._members("ACTIVITIES", "object"))
            self.assertNotIn(x, self._members("TGT.activities", "target"))
        self.assertIn("x2", self._members("ACTIVITIES", "object"))          # the fixture the refusal pin used to name: placed in the root, so listed
        self.assertIn("x2", self._members("TGT.activities", "target"))

    @staticmethod
    def _literal_lists(source):
        """-> [(line, names)] the tuple, list and set displays of strings that hold a hand-case member name of a real rule's class, outside the case-making functions and the tables of the hand-case things"""
        import ast
        hand = {"a1", "activity-a", "q1", "q2", "t1-target"}
        tree = ast.parse(source)
        allowed_fn = ("hand_region_cases", "generated_cases")
        allowed_tbl = ("CASE_THINGS", "ACT_WORLDS", "HAND_MEMBERS")
        skip = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.FunctionDef) and n.name in allowed_fn:
                skip.update(id(x) for x in ast.walk(n))
            if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in allowed_tbl for t in n.targets):
                skip.update(id(x) for x in ast.walk(n))
        out = []
        for n in ast.walk(tree):
            if isinstance(n, (ast.Tuple, ast.List, ast.Set)) and id(n) not in skip:
                names = [e.value for e in n.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
                if hand & set(names):
                    out.append((n.lineno, sorted(hand & set(names))))
        return out

    def test_the_generator_holds_no_literal_member_list_for_a_real_rules_class(self):
        self.assertEqual(self._literal_lists(read(TOOL_PATH)), [])

    def test_a_plant_one_literal_put_back_turns_the_literal_check_red(self):
        src = read(TOOL_PATH)
        old = 'm.condition_members("INSTRUCTIONS"), "instruction information: "'
        self.assertEqual(src.count(old), 1)
        planted = src.replace(old, '("q1",), "instruction information: "')
        self.assertNotEqual(self._literal_lists(planted), [], "one literal put back must be found")

    def test_the_generated_members_change_when_the_root_changes(self):
        """the check can fail on the data side too: with one body thing left out of the nesting, ACTIVITIES lacks it and the made-again list differs from the committed rows"""
        pack = rar.Pack()
        model = rar.Model(pack)
        mem = model.condition_members("ACTIVITIES")
        self.assertIn("engine", mem)
        del model.nest["engine"]
        self.assertNotIn("engine", model.condition_members("ACTIVITIES"))


class TestSuiteEntry(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound(self):
        src = read(os.path.join(HERE, "suite_classes.py"))
        hits = re.findall(r'"test_awigos_cc11a_rules_as_regions":\s*\((\w+),\s*\'([^\']+)\'\)', src)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0][0], "TREE_BOUND")
        self.assertIn(hits[0][1], read(os.path.abspath(__file__)))


if __name__ == "__main__":
    unittest.main()
