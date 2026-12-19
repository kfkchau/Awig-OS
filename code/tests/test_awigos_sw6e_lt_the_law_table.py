# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for the generator's reader of the law table: a kept table of rule rows, each citing the founding pack's law text by path and hash,
# read as the generator's input, each RULE row expanded by block(), the rules a row narrows left out; nothing of the record, the chain or a guest is opened).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART LT - THE LAW TABLE: THE GENERATOR READS RULINGS AS ROWS (tools/constitution/rules_as_regions.py; planning/method/AWIG-LAW-TABLE-v0.1-2026-11-26.tsv).

Host only; the pack, the table and the side file are tree files. It boots no guest.

  TestTheKeptTable        the kept table reads clean against the pack; the side file is what the generator writes over it; LISTED rows move no row of the side file
  TestTheTableIsRead      (A1 ii) one scratch RULE row that narrows GRANT/CREATE-VIEW/human: the side file holds that rule's rows and lacks exactly the narrowed rule's rows, nothing else moved
  TestRefusedByName       (A1 iii, iv) a row with no law text, text that moved, a 'names:' class the law does not name, a typed member, a 'founding:' class the pack holds no row of: each REFUSED BY NAME, and --write-side writes no file
  TestTheGuards           ([M1] (2), [M2] (2)) a law rule left out with no replacing row; an openness rule restated; a rule the generator does not write; a rule written twice
  TestARuleRowIsExpanded  ([M2] (1), (2)) the operation's own situation axes stay; a restatement replaces the rule's own rows and leaves its thing rows and memberships
  TestTheListedRows       (A1 v) gl1's LISTED is the table's LISTED rows, byte for byte what stood there
  TestThePinsReadTheTable (A3) the pinned counts are gone from the three modules; a scratch table of archi's draft rows 4 and 5 trips the content pins that are named here; a side file changed by hand is still red
"""
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL_PATH = os.path.join(REPO, "tools", "constitution", "rules_as_regions.py")        # tools/constitution/rules_as_regions.py

from tools.constitution import rules_as_regions as rar

VIEWS_LAW = "steps[56].records[0]"          # VIEWS-ARE-THE-SYSTEMS
CAP_LAW = "steps[5].records[3]"             # CAP-IS-LAW
_CACHE = {}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def pack():
    if "pack" not in _CACHE:
        _CACHE["pack"] = rar.Pack()
    return _CACHE["pack"]


def row(**kw):
    d = dict.fromkeys(rar.LAW_COLUMNS, "-")
    d.update(kw)
    return "\t".join(d[c] for c in rar.LAW_COLUMNS)


def law(path):
    return {"law_path": path, "law_sha256": rar.record_sha256(rar.pack_record_at(pack(), path))}


def rule_row(name="LAW/CREATE-VIEW/system", narrows="GRANT/CREATE-VIEW/human", path=VIEWS_LAW, cite="VIEWS-ARE-THE-SYSTEMS", **kw):
    d = dict(row="RULE", name=name, actor="SYSTEM", operation="CREATE-VIEW", object="OBJ.view", target="TGT.view", outcome="permit", cite=cite, old_site="src/awigos/kernel/gate.py:731", narrows=narrows, ruled_by=":11873")
    d.update(law(path))
    d.update(kw)
    return row(**d)


def scratch_table(*rows):
    fd, path = tempfile.mkstemp(suffix=".tsv", prefix="lt-table-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
        fh.write("# a scratch table\n" + "\t".join(rar.LAW_COLUMNS) + "\n" + "".join(r + "\n" for r in rows))
    return path


def generated(*rows, **kw):
    """-> the side text the generator writes over a scratch table of these rows."""
    path = scratch_table(*rows)
    try:
        return rar.generate(kw.get("pack_obj") or pack(), law_table=path)[0]
    finally:
        os.unlink(path)


def refusal(*rows, **kw):
    path = scratch_table(*rows)
    try:
        rar.generate(kw.get("pack_obj") or pack(), law_table=path)
    except rar.RulesRefused as e:
        return e
    finally:
        os.unlink(path)
    return None


def kept_table_rows():
    """The data lines of the kept law table as written (cells joined by tabs), by command: no header, no note. A scratch table made of these lays the kept table's own rows, so a pin may add rows to them."""
    return [ln for ln in read(rar.LAW_TABLE_PATH).split("\n") if ln.strip() and not ln.startswith("#") and ln.split("\t") != list(rar.LAW_COLUMNS)]


def base_text():
    if "base" not in _CACHE:
        _CACHE["base"] = generated()
    return _CACHE["base"]


def lines_with(text, rid):
    """The side rows (lines) that carry a rule id as one of their cells."""
    return [ln for ln in text.split("\n") if rid in ln.split("\t")]


def lacks(text, rid):
    """The check of A1 (ii): no row of the side text carries the rule id."""
    return not lines_with(text, rid)


class TestTheKeptTable(unittest.TestCase):
    def test_the_kept_table_reads_clean_against_the_pack_and_the_side_file_is_what_the_generator_writes_over_it(self):
        rows = rar.read_law_table(rar.LAW_TABLE_PATH, pack())
        self.assertTrue(rows)
        text, _model = rar.generate(pack())
        self.assertEqual(text, read(rar.SIDE_PATH), "the committed side file is the generator's output over the kept table (re-made by --write-side after a table edit)")

    def test_a_table_with_a_header_only_and_a_table_with_listed_rows_only_give_the_same_side_text(self):
        self.assertEqual(generated(), generated(row(row="LISTED", name="X9:1", reason="a reason", ruled_by=":1")))
        self.assertEqual(base_text(), generated())

    def test_the_kept_table_leaves_each_rule_row_to_a_row_that_cites_the_pack(self):
        for r in rar.read_law_table(rar.LAW_TABLE_PATH, pack()):
            if r["row"] != rar.ROW_LISTED:
                self.assertEqual(rar.record_sha256(rar.pack_record_at(pack(), r["law_path"])), r["law_sha256"], r["name"])

    def test_the_tool_names_the_table_as_its_input_and_writes_no_rule_of_its_own_name_from_it(self):
        src = read(TOOL_PATH)
        self.assertIn("AWIG-LAW-TABLE-v0.1-2026-11-26.tsv", src)
        self.assertIn("--law-table", src)


class TestTheTableIsRead(unittest.TestCase):
    """A1 (ii): a scratch table of ONE RULE row that narrows GRANT/CREATE-VIEW/human and cites VIEWS-ARE-THE-SYSTEMS by its path and hash."""

    @classmethod
    def setUpClass(cls):
        cls.new = generated(rule_row())

    def test_the_narrowed_rule_is_gone_and_the_new_rule_is_there(self):
        self.assertTrue(lines_with(base_text(), "GRANT/CREATE-VIEW/human"))
        self.assertTrue(lacks(self.new, "GRANT/CREATE-VIEW/human"))
        self.assertTrue(lines_with(self.new, "LAW/CREATE-VIEW/system"))

    def test_the_plant_the_check_of_the_narrowed_rule_turns_red_on_the_text_that_still_writes_it(self):
        self.assertFalse(lacks(base_text(), "GRANT/CREATE-VIEW/human"), "the base writes the rule: the check 'lacks it' is red there")

    def test_exactly_the_narrowed_rules_rows_are_removed_and_nothing_else_moved(self):
        diff = [x for x in difflib.unified_diff(base_text().split("\n"), self.new.split("\n"), lineterm="", n=0) if not x.startswith(("@@", "---", "+++"))]
        removed = [x[1:] for x in diff if x[0] == "-"]
        added = [x[1:] for x in diff if x[0] == "+"]
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 2 (archi :13493 (b)): the facts opened-for and own-region-for are not laid any more, so the rows removed carry the narrowed rule's name alone, as before sitting 1c
        self.assertEqual(sorted(removed), sorted(lines_with(base_text(), "GRANT/CREATE-VIEW/human")), "every row removed carries the narrowed rule, and every such row is removed")
        born = [ln for ln in added if "LAW/CREATE-VIEW/system" not in ln.split("\t")]
        self.assertEqual(born, ["name\tVIEWS-ARE-THE-SYSTEMS\t-\t-\ta law or a family named by a cite row"], "the one other row is the birth of the law the row cites")
        self.assertEqual([ln for ln in added if "LAW/CREATE-VIEW/system" in ln.split("\t")], lines_with(self.new, "LAW/CREATE-VIEW/system"))

    def test_the_class_rows_of_a_table_are_declared_before_the_rules_and_name_the_world_they_list(self):
        t = generated(row(row="CLASS", name="ROOT.every-thing", cite="CAP-IS-LAW", members="lists:root", reason="every thing in the root", ruled_by=":1", **law(CAP_LAW)))
        self.assertIn("class\tROOT.every-thing\tobject\t-\tevery thing in the root", t)
        self.assertIn("link\tnesting-source\tROOT.every-thing\troot\t-", t)
        self.assertIn("class\tROOT.every-thing.target\ttarget\t-\tevery thing in the root", t)
        self.assertNotIn("member\tROOT.every-thing\tobject\t", t)          # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b): was assertIn '...\towner'; a class told by a world lists no member row, the evaluator holds what its chain reaches

    def test_a_names_class_holds_the_names_the_law_names_and_a_founding_class_the_things_the_pack_bears(self):
        t = generated(row(row="CLASS", name="FOUNDING.views", cite="VIEWS-ARE-THE-SYSTEMS", members="founding:CREATE-VIEW", ruled_by=":1", **law(VIEWS_LAW)))
        self.assertEqual(len([ln for ln in t.split("\n") if ln.startswith("member\tFOUNDING.views\tobject\t")]), 42, "the founding's 42 views, by command")
        self.assertEqual(rar.founding_things(pack(), "CREATE-VIEW")[0], "view:rule-master")


class TestRefusedByName(unittest.TestCase):
    """A1 (iii), (iv) and the plants of A2: each is a table that is REFUSED BY NAME, never repaired."""

    def test_a_row_with_no_law_text_is_refused(self):
        e = refusal(rule_row(law_path="-", law_sha256="-"))
        self.assertEqual(e.name, rar.LAW_TEXT_MISSING)
        e = refusal(rule_row(cite="-"))
        self.assertEqual(e.name, rar.LAW_TEXT_MISSING)

    def test_a_law_path_the_pack_does_not_hold_is_refused(self):
        self.assertEqual(refusal(rule_row(law_path="steps[900].records[0]")).name, rar.LAW_TEXT_MISSING)
        self.assertEqual(refusal(rule_row(law_path="steps[56]")).name, rar.LAW_TEXT_MISSING)

    def test_a_cite_that_is_not_the_rule_at_the_path_is_refused(self):
        self.assertEqual(refusal(rule_row(cite="CAP-IS-LAW")).name, rar.LAW_TEXT_MISSING)

    def test_a_hash_that_differs_from_the_packs_is_refused(self):
        self.assertEqual(refusal(rule_row(law_sha256="0" * 64)).name, rar.LAW_TEXT_MOVED)

    def test_the_law_text_that_moved_by_one_byte_in_a_scratch_copy_of_the_pack_is_refused(self):
        d = tempfile.mkdtemp(prefix="lt-pack-")
        try:
            with open(rar.PACK_PATH, encoding="utf-8") as fh:
                data = json.load(fh)
            rec = data["steps"][56]["records"][0]
            rec["payload"]["text"] = rec["payload"]["text"] + "."
            path = os.path.join(d, "founding-pack.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
            e = refusal(rule_row(), pack_obj=rar.Pack(path=path))
            self.assertEqual(e.name, rar.LAW_TEXT_MOVED)
            self.assertIsNone(refusal(rule_row()), "the control: the same row over the real pack is read")
        finally:
            shutil.rmtree(d)

    def test_a_names_class_the_law_does_not_name_is_refused(self):
        e = refusal(row(row="CLASS", name="X.named", cite="VIEWS-ARE-THE-SYSTEMS", members="names:no-such-thing-anywhere", ruled_by=":1", **law(VIEWS_LAW)))
        self.assertEqual(e.name, rar.LAW_NAMES_NOT_HELD)
        self.assertEqual(e.listing, ["no-such-thing-anywhere"])
        self.assertIsNone(refusal(row(row="CLASS", name="X.named", cite="VIEWS-ARE-THE-SYSTEMS", members="names:VIEWS-ARE-THE-SYSTEMS", ruled_by=":1", **law(VIEWS_LAW))), "the control: a name the law holds is read")

    def test_a_typed_member_in_a_lists_class_is_refused(self):
        for cell in ("lists:root;alice", "lists:alice", "lists:", "alice;bob", "less:root", "tier:owner"):
            e = refusal(row(row="CLASS", name="X.typed", cite="CAP-IS-LAW", members=cell, ruled_by=":1", **law(CAP_LAW)))
            self.assertEqual(e.name, rar.TYPED_MEMBER, cell)

    def test_a_founding_class_of_an_operation_the_pack_holds_no_row_of_is_refused(self):
        e = refusal(row(row="CLASS", name="X.f", cite="CAP-IS-LAW", members="founding:NO-SUCH-OPERATION", ruled_by=":1", **law(CAP_LAW)))
        self.assertEqual(e.name, rar.FOUNDING_HOLDS_NONE)
        self.assertIsNone(refusal(row(row="CLASS", name="X.f", cite="VIEWS-ARE-THE-SYSTEMS", members="founding:CREATE-VIEW", ruled_by=":1", **law(VIEWS_LAW))))

    def test_a_malformed_row_is_refused(self):
        self.assertEqual(refusal("RULE\tonly\tthree").name, rar.LAW_BAD_ROW)
        self.assertEqual(refusal(row(row="WHAT", name="x")).name, rar.LAW_BAD_ROW)
        self.assertEqual(refusal(rule_row(outcome="-")).name, rar.LAW_BAD_ROW)
        self.assertEqual(refusal(rule_row(operation="NO-SUCH-OP")).name, rar.OPERATION_UNKNOWN)
        self.assertEqual(refusal(rule_row(situation="no-equals")).name, rar.LAW_BAD_ROW)

    def test_a_refused_table_writes_no_side_file(self):
        d = tempfile.mkdtemp(prefix="lt-side-")
        table = scratch_table(rule_row(law_sha256="0" * 64))
        try:
            out = os.path.join(d, "side.tsv")
            cp = subprocess.run([sys.executable, TOOL_PATH, "--write-side", out, "--law-table", table], cwd=REPO, capture_output=True, text=True)
            self.assertEqual(cp.returncode, 1, cp.stderr)
            self.assertIn("REFUSED " + rar.LAW_TEXT_MOVED, cp.stdout)
            self.assertFalse(os.path.exists(out), "no side file is written")
            cp = subprocess.run([sys.executable, TOOL_PATH, "--write-side", out, "--law-table", scratch_table(rule_row())], cwd=REPO, capture_output=True, text=True)
            self.assertEqual(cp.returncode, 0, cp.stdout + cp.stderr)
            self.assertTrue(os.path.exists(out), "the control: a good table writes the file")
        finally:
            shutil.rmtree(d)
            os.unlink(table)


class TestTheGuards(unittest.TestCase):
    def test_a_narrow_row_that_leaves_out_a_law_rule_with_no_replacing_rule_row_is_refused(self):
        narrow = row(row="NARROW", name="N/1", cite="CAP-IS-LAW", narrows="L21/HANDOVER", ruled_by=":1", **law(CAP_LAW))
        e = refusal(narrow)
        self.assertEqual(e.name, rar.LAW_RULE_LEFT_OUT)
        self.assertEqual(e.listing, ["L21/HANDOVER"])
        replace = rule_row(name="L21/HANDOVER2", narrows="-", cite="CAP-IS-LAW", path=CAP_LAW, operation="HANDOVER", object="system:root-authority", target="TGT.human", actor="OWNERS")
        self.assertIsNone(refusal(narrow, replace), "the control: a RULE row citing the same law replaces it")

    def test_a_narrow_row_that_leaves_out_an_openness_rule_alone_is_read(self):
        narrow = row(row="NARROW", name="N/2", cite="VIEWS-ARE-THE-SYSTEMS", narrows="GRANT/CREATE-VIEW/human;GRANT/CREATE-VIEW/ai", ruled_by=":1", **law(VIEWS_LAW))
        t = generated(narrow)
        self.assertTrue(lacks(t, "GRANT/CREATE-VIEW/human") and lacks(t, "GRANT/CREATE-VIEW/ai"))
        self.assertFalse(lacks(t, "GRANT/CREATE-VIEW/program"))

    def test_an_openness_rule_is_only_left_out_never_restated(self):
        e = refusal(rule_row(name="GRANT/CREATE-VIEW/human", narrows="GRANT/CREATE-VIEW/human"))
        self.assertEqual(e.name, rar.OPENNESS_RESTATED)

    def test_a_narrows_cell_naming_a_rule_the_generator_does_not_write_is_refused(self):
        e = refusal(rule_row(narrows="GRANT/NO-SUCH/human"))
        self.assertEqual(e.name, rar.NARROWS_NOTHING)

    def test_a_rule_row_named_as_a_rule_the_generator_writes_without_a_restatement_is_refused(self):
        self.assertEqual(refusal(rule_row(name="L21/HANDOVER", narrows="-", path=CAP_LAW, cite="CAP-IS-LAW", operation="HANDOVER")).name, rar.RULE_BORN_TWICE)
        self.assertEqual(refusal(rule_row(name="SYS-RECORD", narrows="-")).name, rar.RULE_BORN_TWICE)


class TestARuleRowIsExpanded(unittest.TestCase):
    """[M2] (1), (2): block(name, old_row = ruled_by, family = cite, cites = [cite], scopes); the operation's own situation axes stay; a restatement replaces the rule's own rows only."""

    def new_rule(self):
        return rule_row(name="L21/CREATE-SPACE", operation="CREATE-SPACE", actor="OWNERS", object="OBJ.space", target="-", narrows="-", cite="CAP-IS-LAW", path=CAP_LAW)

    def test_a_rule_row_names_no_axis_of_the_checks_its_operation_declares(self):
        """RE-CUT (AWIG-SW6E BUILD 5C, archi ADDENDUM 36 (2) (b)): a check is the operation's own condition, read at the decider's form: no rule names its axis. The operation still declares its checks."""
        op = pack().op_by_name["CREATE-SPACE"]
        self.assertTrue(op.checks, "CREATE-SPACE declares a check")
        t = generated(self.new_rule())
        scopes = [ln.split("\t")[2] for ln in t.split("\n") if ln.startswith("scope\tL21/CREATE-SPACE\t")]
        self.assertEqual(scopes[:4], ["actor", "operation", "object", "target"])
        self.assertEqual([a for a in scopes if a.startswith("sit.CREATE-SPACE.")], [])

    def test_the_plant_a_block_that_names_a_check_axis_turns_the_check_red(self):
        """RE-CUT PLANT: a scope line that names the check's axis put into the block is found by the same reading (the check can fail)."""
        t = generated(self.new_rule()) + "\nscope\tL21/CREATE-SPACE\tsit.CREATE-SPACE.1-space-tree\tpasses\t-"
        scopes = [ln.split("\t")[2] for ln in t.split("\n") if ln.startswith("scope\tL21/CREATE-SPACE\t")]
        self.assertEqual([a for a in scopes if a.startswith("sit.CREATE-SPACE.")], ["sit.CREATE-SPACE.1-space-tree"])

    def test_a_rule_row_is_laid_with_its_ruled_by_as_old_row_and_its_cite_as_family(self):
        t = generated(self.new_rule())
        self.assertIn("rule\tL21/CREATE-SPACE\t:11873\tCAP-IS-LAW\t-", t)
        self.assertEqual([ln for ln in t.split("\n") if ln.startswith("cite\tL21/CREATE-SPACE\t")], ["cite\tL21/CREATE-SPACE\t-\tCAP-IS-LAW\t-"])
        self.assertIn("scope\tL21/CREATE-SPACE\ttarget\tOBJ.space\t-", t)

    def restate(self):
        return rule_row(name="L21/REVOKE-SUCCESSION", narrows="L21/REVOKE-SUCCESSION", actor="OWNERS", operation="REVOKE-SUCCESSION", object="system:succession", target="-", cite="CAP-IS-LAW", path=CAP_LAW, ruled_by=":11894")

    def test_a_restatement_replaces_the_rules_own_rows_and_leaves_its_things_and_memberships(self):
        base, t = base_text(), generated(self.restate())
        mine = lambda text: [ln for ln in text.split("\n") if ln.split("\t")[:2] in (["rule", "L21/REVOKE-SUCCESSION"], ["scope", "L21/REVOKE-SUCCESSION"], ["outcome", "L21/REVOKE-SUCCESSION"], ["cite", "L21/REVOKE-SUCCESSION"], ["decide", "L21/REVOKE-SUCCESSION"])]
        self.assertNotEqual(mine(base), mine(t))
        self.assertIn("scope\tL21/REVOKE-SUCCESSION\tobject\tsystem:succession\t-", t)
        for keep in ("thing\tL21/REVOKE-SUCCESSION\tobject\t-\t-", "thing\tL21/REVOKE-SUCCESSION\ttarget\t-\t-", "link\tnesting-link\tL21/REVOKE-SUCCESSION\tclass:rule\tKD-1: the one kind of L21/REVOKE-SUCCESSION, stated at its birth"):          # RE-CUT ON PURPOSE (PART KD-1): the rule's TGT.record membership is its one kind link (class:rule is a kind of record)
            self.assertIn(keep, base.split("\n"))
            self.assertIn(keep, t.split("\n"), keep)
        plant = "\n".join(ln for ln in t.split("\n") if ln != "thing\tL21/REVOKE-SUCCESSION\tobject\t-\t-")
        self.assertNotIn("thing\tL21/REVOKE-SUCCESSION\tobject\t-\t-", plant.split("\n"), "the plant: the check above reads the missing thing row")

    def test_a_restatement_moves_no_row_of_another_rule(self):
        base, t = base_text(), generated(self.restate())
        diff = [x for x in difflib.unified_diff(base.split("\n"), t.split("\n"), lineterm="", n=0) if not x.startswith(("@@", "---", "+++"))]
        self.assertTrue(diff)
        for x in diff:
            self.assertIn("L21/REVOKE-SUCCESSION", x[1:].split("\t"), x)

    def test_archis_draft_rows_four_and_five_are_read_and_the_rest_of_the_rules_stand(self):
        rows = [self.restate(), rule_row(name="L21/HANDOVER", narrows="L21/HANDOVER", actor="OWNERS", operation="HANDOVER", object="system:root-authority", target="TGT.human", cite="CAP-IS-LAW", path=CAP_LAW, ruled_by=":11894")]
        t = generated(*rows)
        self.assertIn("scope\tL21/HANDOVER\ttarget\tTGT.human\t-", t)
        for rid in ("L21/DESIGNATE-SUCCESSOR", "L21/CREATE-OP", "GRANT/CREATE-VIEW/human"):
            self.assertEqual(lines_with(t, rid), lines_with(base_text(), rid), rid)


class TestTheListedRows(unittest.TestCase):
    def test_the_loops_listed_is_the_tables_listed_rows_byte_for_byte_what_stood_in_gl1(self):
        import ast
        base = subprocess.run(["git", "show", "HEAD:tests/test_awigos_gl1_gate_loop.py"], cwd=REPO, capture_output=True, text=True)
        listed = rar.law_listed()
        self.assertIn(("L12", "6"), listed)          # the table may hold more LISTED rows (archi's, laid by mgr); the first is PART I's, moved there
        src = read(os.path.join(HERE, "test_awigos_gl1_gate_loop.py"))
        self.assertIn("LISTED = rar.law_listed()", src)
        self.assertNotIn('("L12", "6"):', src, "the entry is no longer typed in the module")
        if base.returncode == 0 and '("L12", "6"):' in base.stdout:          # a checkout that holds the history: the old entry equals the row's reason, byte for byte
            for n in ast.walk(ast.parse(base.stdout)):
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "LISTED" and isinstance(n.value, ast.Dict) and n.value.keys:
                    old = ast.literal_eval(n.value)
                    self.assertEqual({k: listed[k] for k in old}, old)

    def test_a_listed_row_without_a_step_or_a_reason_is_refused(self):
        for bad in (row(row="LISTED", name="L12", reason="r"), row(row="LISTED", name="L12:6")):
            path = scratch_table(bad)
            try:
                with self.assertRaises(rar.RulesRefused):
                    rar.law_listed(path)
            finally:
                os.unlink(path)


class TestThePinsReadTheTable(unittest.TestCase):
    def test_no_module_pins_a_count_of_the_side_files_content(self):
        rg1 = read(os.path.join(HERE, "test_awigos_rg1_rule_rows_in_the_candidate.py"))
        self.assertNotIn("assertEqual(len(rset), 183", rg1)
        self.assertNotIn("marks_181_names", rg1)
        self.assertIn("madeup_names(generated, pack)", rg1)

    def test_the_marked_names_pin_is_red_on_a_side_file_changed_by_hand(self):
        sys.path.insert(0, HERE)
        import test_awigos_rg1_rule_rows_in_the_candidate as rg1
        text = read(rar.SIDE_PATH)
        generated_text, _m = rar.generate(rar.Pack())
        self.assertEqual(sorted(rg1.madeup_names(text)), sorted(rg1.madeup_names(generated_text)))
        by_hand = text.replace("\n", "\nthing\thand-made-thing\tobject\t-\tcase fixture\n", 1)
        self.assertNotEqual(sorted(rg1.madeup_names(by_hand)), sorted(rg1.madeup_names(generated_text)), "a marked thing added by hand is found")

    def test_a_side_file_changed_by_hand_is_not_the_generators_output(self):
        text = read(rar.SIDE_PATH)
        self.assertEqual(text, rar.generate(rar.Pack())[0])
        was = "scope\tL21/HANDOVER\ttarget\troot-authority"          # the kept law table holds the handover rule of edit 1a (laid 30 Nov): its target scope line is the line changed by hand
        self.assertIn(was, text)
        self.assertNotEqual(text.replace(was, "scope\tL21/HANDOVER\ttarget\tTGT.system", 1), rar.generate(rar.Pack())[0])


class TestTheScratchTableOfArchisRowsFourAndFive(unittest.TestCase):
    """A3's plant: the content pin of cc11a that names ONE rule (L21/REVOKE-SUCCESSION) and the founding-rule pins of rg1 run over a side file made from a scratch table of archi's draft rows 4 and 5 (the objects spelled as the copy spells
    them today: 'root-authority'; as drafted, 'system:succession' and 'system:root-authority' are refused by the record builder as ambiguous names, archi's to spell) and trip nothing. The pins of a VERDICT stay and turn only by archi's word:
    over the same scratch table three cc11a tests turn on the generated case G1.REVOKE-SUCCESSION.owner (listed in the evidence folder)."""
    PINS = (("tests.test_awigos_cc11a_rules_as_regions", "TestSH1P3fR2TheFoundingRuleOfTheRevoke"), ("tests.test_awigos_rg1_rule_rows_in_the_candidate", "TestFR1AFoundingRulesAreAssertedRows"))

    def rows(self):
        return [rule_row(name="L21/REVOKE-SUCCESSION", narrows="L21/REVOKE-SUCCESSION", actor="OWNERS", operation="REVOKE-SUCCESSION", object="root-authority", target="-", cite="CAP-IS-LAW", path=CAP_LAW, ruled_by=":11894"),
                rule_row(name="L21/HANDOVER", narrows="L21/HANDOVER", actor="OWNERS", operation="HANDOVER", object="root-authority", target="TGT.human", cite="CAP-IS-LAW", path=CAP_LAW, ruled_by=":11894")]

    def test_the_named_content_pins_stay_green_over_a_side_file_of_the_scratch_table(self):
        d = tempfile.mkdtemp(prefix="lt-pins-")
        table = scratch_table(*self.rows())
        try:
            side = os.path.join(d, "side.tsv")
            cp = subprocess.run([sys.executable, TOOL_PATH, "--write-side", side, "--law-table", table], cwd=REPO, capture_output=True, text=True)
            self.assertEqual(cp.returncode, 0, cp.stdout + cp.stderr)
            self.assertNotEqual(read(side), read(rar.SIDE_PATH), "the scratch table moved the side file")
            code = ("import sys, unittest\nfrom tools.constitution import rules_as_regions as rar\nrar.LAW_TABLE_PATH, rar.SIDE_PATH = sys.argv[1], sys.argv[2]\n"
                    "names = sys.argv[3:]\nres = unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.loadTestsFromNames(names))\nsys.exit(0 if res.wasSuccessful() else 1)\n")
            names = ["%s.%s" % pin for pin in self.PINS]
            cp = subprocess.run([sys.executable, "-c", code, table, side] + names, cwd=REPO, capture_output=True, text=True)
            self.assertEqual(cp.returncode, 0, cp.stderr[-3000:])
        finally:
            shutil.rmtree(d)
            os.unlink(table)


class TestAListsWorldIsReadWithoutItsKindPrefix(unittest.TestCase):
    """AWIG-SW6E PART LT-A [M1] (1), (2), (3): the world of a 'lists:' cell is a name that a row gives; it is read WITHOUT ITS KIND PREFIX, as the generator spells its own worlds, before it is read against the worlds a 'lists:' class may name
    and before it is written as the class's nesting source. ('lists:space:root' reads 'lists:root': R16's root, which the chain resolves to the root space.) The names of the other cells stay as the row gives them ([M2] (2)); the chain's read-back
    compares by id (its own tests, not this module's)."""
    DRAFT4 = os.path.join(REPO, "planning", "method", "AWIG-LAW-TABLE-THE-ARCHITECTS-FIRST-ROWS-DRAFT-4-ONE-CELL-MENDED-2026-11-26.tsv")

    def cls(self, cell):
        return row(row="CLASS", name="W.every-thing", cite="CAP-IS-LAW", members=cell, ruled_by=":1", **law(CAP_LAW))

    def member_rows(self, text):          # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b): a class told by a world lists no member row; what the cell's world changes is the world the class's definition row names (its nesting source), which the decider's evaluator reads
        return sorted(ln.split("\t", 3)[3].split("\t")[0] for ln in text.split("\n") if ln.startswith("link\tnesting-source\tW.every-thing\t"))

    def test_a_lists_cell_spelled_with_its_prefix_reads_the_world_the_generator_spells_and_writes_it_without_the_prefix(self):
        t = generated(self.cls("lists:space:root"))
        self.assertIn("link\tnesting-source\tW.every-thing\troot\t-", t)
        self.assertNotIn("space:root", "\n".join(ln for ln in t.split("\n") if ln.startswith("link\tnesting-source")), "no nesting source is written with a kind prefix")
        self.assertEqual(t, generated(self.cls("lists:root")).replace("(lists:root)", "(lists:space:root)"), "the two spellings write the same side text but the class's note, which quotes the row's cell")
        self.assertEqual(self.member_rows(t), self.member_rows(generated(self.cls("lists:root"))))

    def test_the_prefixed_cell_reads_its_own_world_and_no_other(self):
        root, w1 = self.member_rows(generated(self.cls("lists:space:root"))), self.member_rows(generated(self.cls("lists:space:w1")))
        self.assertEqual(w1, self.member_rows(generated(self.cls("lists:w1"))))
        self.assertNotEqual(root, w1, "w1 is not the root: the prefix is taken off and nothing else")
        self.assertTrue(root and w1)

    def test_a_name_that_is_no_world_after_the_prefix_is_off_stays_refused_by_name(self):
        for cell in ("lists:space:alice", "lists:system:root;alice", "lists:space:", "lists:space:space:root"):
            e = refusal(self.cls(cell))
            self.assertIsNotNone(e, cell)
            self.assertEqual(e.name, rar.TYPED_MEMBER, cell)

    def test_the_plant_a_reader_that_keeps_the_prefix_refuses_the_prefixed_world(self):
        keep = rar.world_of
        try:
            rar.world_of = lambda cell: cell
            e = refusal(self.cls("lists:space:root"))
            self.assertIsNotNone(e, "the plant: the world with its prefix reads as no world")
            self.assertEqual(e.name, rar.TYPED_MEMBER)
        finally:
            rar.world_of = keep
        self.assertIsNone(refusal(self.cls("lists:space:root")), "the control: the reader as it stands reads it")

    def test_the_plant_a_reader_that_reads_another_world_is_seen(self):
        keep = rar.world_of
        try:
            rar.world_of = lambda cell: "w1" if cell.startswith("space:") else cell
            self.assertNotEqual(self.member_rows(generated(self.cls("lists:space:root"))), self.member_rows(generated(self.cls("lists:root"))), "the plant reads w1 for root: the member rows differ")
        finally:
            rar.world_of = keep

    def test_a_name_with_no_prefix_is_written_as_it_is(self):
        for name in ("root", "w1", "w2"):
            self.assertEqual(rar.world_of(name), name)
        self.assertEqual(rar.world_of("space:root"), "root")
        self.assertEqual(rar.world_of("view:w1"), "w1")

    def test_archis_edit_1_and_his_edit_2_class_row_are_read_and_the_side_file_holds_the_world_without_its_prefix(self):
        edit1, edit2 = [], []
        for ln in read(self.DRAFT4).split("\n"):
            if ln.startswith("#EDIT2\tCLASS\tROOT.every-thing"):
                edit2.append(ln[len("#EDIT2\t"):])
            elif ln and not ln.startswith("#") and not ln.startswith("row\t"):
                edit1.append(ln)
        self.assertEqual(len(edit2), 1)
        self.assertEqual(len([x for x in edit1 if x.startswith("RULE\t")]), 3, "archi's draft 4: three rule rows")
        path = scratch_table(*(edit1 + edit2))
        try:
            text = rar.generate(pack(), law_table=path)[0]
        finally:
            os.unlink(path)
        self.assertIn("link\tnesting-source\tROOT.every-thing\troot\t-", text)
        self.assertIn("link\tnesting-source\tROOT.every-thing.target\troot\t-", text)
        self.assertEqual([ln for ln in text.split("\n") if ln.startswith("link\tnesting-source\t") and "space:" in ln], [])


class TestTheReadBackComparesByTheChainsPicks(unittest.TestCase):
    """AWIG-SW6E PART LT-A [M4] (born_in_candidate.read_back, over a small crafted candidate; the whole-chain proof is the chain's step 2a). The id of a side name in the compare is THE CHAIN's OWN PICK: 'system:succession' (one birth) and
    the bare 'succession' (the value word's birth, then the thing's) are two things that decode_rows spells alike; a side name taken by 'else the first' is REFUSED BY NAME and LISTED; an id of an added row that is no pick of the chain is named.
    The read_back's one caller passes the copy; decode_rows is not changed by this part."""
    EXTRA = ("succession", "system:succession", "REVIEW", "actor", "actor")

    def setUp(self):
        from tests import test_awigos_rg1_rule_rows_in_the_candidate as rg1
        from tools.constitution import born_in_candidate as bic
        self.rg1, self.bic = rg1, bic

    def side(self, obj="system:succession", op="REVIEW"):
        rows = list(self.rg1.SIDE_ROWS) + [
            ("rule", "LAW/SUCC", "steps[0].records[1]", "FAM-LAW", "-"),
            ("scope", "LAW/SUCC", "actor", "CAT.human", "-"), ("scope", "LAW/SUCC", "operation", op, "-"), ("scope", "LAW/SUCC", "object", obj, "-"), ("scope", "LAW/SUCC", "target", "T1", "-"),
            ("outcome", "LAW/SUCC", "-", "OUT.permit", "-"), ("cite", "LAW/SUCC", "-", "FAM-LAW", "-"), ("decide", "LAW/SUCC", "-", "-", "-")]
        return self.rg1.side_text(rows)

    def made(self, **kw):
        lines, names = self.rg1.crafted_candidate(self.EXTRA)
        text = self.side(**kw)
        b = self.bic.build(lines, names, text, self.rg1.PACK)
        cl, cn = self.rg1.copy_of(lines, names, b)
        return lines, names, text, b, cl, cn

    def ids(self, names):
        by = {}
        for i, n in names:
            by.setdefault(n, []).append(i)
        return by

    def swapped(self, lines, cl, thing, word):
        """the copy with every piece of its added rows that is `thing` written as `word`, in the target piece too (a scope row holds its value there)"""
        bad = list(cl)
        n = 0
        for k in range(len(lines), len(bad)):
            head, tab, slot = bad[k].partition("\t")
            p = head.split(" ")
            q = [":".join(word if y == thing else y for y in x.split(":")) for x in p]
            if q != p:
                n += 1
                bad[k] = " ".join(q) + tab + slot
        self.assertTrue(n, "the copy has rows that name the thing")
        return bad

    def read_back(self, lines, text, b, cl, cn, with_copy=True):
        dec = self.bic.decode_rows(cl, cn, len(lines))
        if with_copy:
            return self.bic.read_back(dec, text, [], copy_lines=cl, copy_names=cn, built=b)
        return self.bic.read_back(dec, text, [])

    def test_a_prefixed_name_is_read_equal_by_its_id_where_the_spelling_compare_reads_it_apart(self):
        lines, names, text, b, cl, cn = self.made()
        ok, rep, mism = self.read_back(lines, text, b, cl, cn)
        self.assertTrue(ok, (rep, mism))
        ok2, _rep2, mism2 = self.read_back(lines, text, b, cl, cn, with_copy=False)
        self.assertTrue(ok2, "after PART LT-C a kind prefix is kept where its bare spelling is another birth of the copy: the spelling compare agrees with the compare by id")

    def test_the_pick_of_a_name_on_an_axis_is_taken_and_not_refused(self):
        lines, names, text, b, cl, cn = self.made()
        by = self.ids(names)
        self.assertEqual(len(by["REVIEW"]), 1)
        self.assertEqual(len(by["op:REVIEW"]), 1, "REVIEW is held twice (spelling), op:REVIEW is its CREATE-OP birth")
        self.assertEqual(b["hmap"]["REVIEW"], by["op:REVIEW"][0], "the chain's pick on the operation axis")
        ok, rep, mism = self.read_back(lines, text, b, cl, cn)
        self.assertTrue(ok, (rep, mism))
        self.assertEqual([m for m in mism if "refused by name" in m[1]], [])
        ok, rep = self.bic.run_checks(lines, names, cl, cn, text, b)
        self.assertTrue(ok, rep)

    def test_an_axis_cell_held_twice_is_the_chains_word_and_is_not_refused(self):
        lines, names, text, b, cl, cn = self.made()
        self.assertEqual(len(self.ids(names)["actor"]), 2, "the axis word 'actor' is held twice, as the kept copy holds it (z.L, z.10a)")
        self.assertEqual([x for x in b["resolved"] if x[0] == "actor"][0][1].count("else the first"), 1)
        ok, rep, mism = self.read_back(lines, text, b, cl, cn)
        self.assertTrue(ok, (rep, mism))

    def test_a_name_taken_by_else_the_first_is_refused_by_name_and_listed(self):
        lines, names, text, b, cl, cn = self.made(obj="succession")
        ok, rep, mism = self.read_back(lines, text, b, cl, cn)
        self.assertFalse(ok)
        refused = [m for m in mism if m[0] == "succession" and "refused by name" in m[1] and "else the first" in m[1]]
        self.assertEqual(len(refused), 1, mism)
        by = self.ids(names)
        self.assertIn(by["succession"][0], refused[0][1])
        self.assertIn(by["system:succession"][0], refused[0][1], "both births are listed")
        self.assertEqual(b["hmap"]["succession"], by["succession"][0], "the chain took the first: the value word, the wrong thing")

    def test_the_plant_a_name_taken_by_else_the_first_that_is_compared_and_not_refused(self):
        lines, names, text, b, cl, cn = self.made(obj="succession")
        keep = self.bic.CORE_NAMES
        try:
            self.bic.CORE_NAMES = keep + ("succession",)
            ok, rep, mism = self.read_back(lines, text, b, cl, cn)
        finally:
            self.bic.CORE_NAMES = keep
        self.assertTrue(ok, "the plant: the bare name read as one thing passes by its spelling; only the refusal by name stops it")
        self.assertFalse(self.read_back(lines, text, b, cl, cn)[0], "the control: refused")

    def test_a_copy_whose_row_names_the_other_birth_of_a_spelling_is_named_by_its_id(self):
        lines, names, text, b, cl, cn = self.made()
        by = self.ids(names)
        thing, word = by["system:succession"][0], by["succession"][0]
        self.assertEqual(b["hmap"]["system:succession"], thing)
        bad = self.swapped(lines, cl, thing, word)
        ok, rep, mism = self.read_back(lines, text, b, bad, cn)
        self.assertFalse(ok)
        self.assertTrue(any("LAW/SUCC" in str(m[0]) for m in mism), "after PART LT-C the wrong birth is refused by the decision rows of its rule: " + str(mism))

    def test_the_plant_a_read_back_that_compares_by_spelling_reads_the_other_birth_equal(self):
        lines, names, text, b, cl, cn = self.made()
        by = self.ids(names)
        thing, word = by["system:succession"][0], by["succession"][0]
        bad = self.swapped(lines, cl, thing, word)
        keep = self.bic.by_id_form
        try:
            self.bic.by_id_form = lambda side, *_a: ([tuple(self.bic._spelled(x) if i in (1, 2, 3) and row[0] != "rule" else x for i, x in enumerate(row)) for row in side], [], [])
            ok, rep, mism = self.read_back(lines, text, b, bad, cn)
        finally:
            self.bic.by_id_form = keep
        self.assertTrue(ok, "the plant: a prefixed name and its bare twin read equal, the wrong birth passes")
        self.assertFalse(self.read_back(lines, text, b, bad, cn)[0], "the control: the id decides")

    def test_decode_rows_is_not_changed_by_this_part_and_a_plant_that_changes_it_turns_the_read_back_red(self):
        lines, names, text, b, cl, cn = self.made()
        dec = self.bic.decode_rows(cl, cn, len(lines))
        by = self.ids(names)
        spelled = set(x for row in dec for x in row[1:] if isinstance(x, str))
        self.assertIn("system:succession", spelled, "after PART LT-C decode_rows keeps the kind prefix where the bare spelling is another birth of the copy (the one rule of _spelled)")
        keep = self.bic.decode_rows

        def keeping_prefix(copy_lines, copy_names, start):
            return keep(copy_lines, [(i, n if n.startswith("system:") else n) for i, n in copy_names], start) if False else _with_prefix(copy_lines, copy_names, start)

        def _with_prefix(copy_lines, copy_names, start):
            saved = self.bic._spelled
            try:
                self.bic._spelled = lambda n, keep=None: n
                return keep(copy_lines, copy_names, start)
            finally:
                self.bic._spelled = saved
        try:
            self.bic.decode_rows = keeping_prefix
            dec2 = self.bic.decode_rows(cl, cn, len(lines))
            ok, rep, mism = self.bic.read_back(dec2, text, [], copy_lines=cl, copy_names=cn, built=b)
        finally:
            self.bic.decode_rows = keep
        self.assertFalse(ok, "the plant: a decode_rows that keeps the prefix is no more the spelling the compare is made in")
        self.assertTrue(by)

    def test_the_one_caller_passes_the_copy_and_the_other_arguments_are_optional(self):
        import inspect
        sig = inspect.signature(self.bic.read_back)
        self.assertEqual(list(sig.parameters)[:3], ["decoded", "side_text", "extra_links"])
        for k in ("copy_lines", "copy_names", "built"):
            self.assertIs(sig.parameters[k].default, None, k)
        src = inspect.getsource(self.bic.run_checks)
        self.assertIn("copy_lines=copy_lines, copy_names=copy_names, built=built", src)
        self.assertEqual(inspect.getsource(self.bic).count("= read_back("), 1, "run_checks is the one caller")


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-SW6E PART V-F

OPEN_LAW = "steps[51].records[0]"          # the openness grant as the founding pack writes it (grantee '*', actions '*', info '*', space space:root)
VIEWS = ("VIEW.ai", "VIEW.external", "VIEW.human", "VIEW.outside", "VIEW.owners", "VIEW.program", "VIEW.system")


def root_class_row():
    return row(row="CLASS", name="ROOT.every-thing", cite="OPENNESS-GRANT", members="lists:root", reason="every thing in the root", ruled_by=":11819", **law(OPEN_LAW))


def star_row(c, **kw):
    d = dict(row="RULE", name="GRANT/*/%s" % c, actor="CAT.%s" % c, operation="*", object="ROOT.every-thing@%s" % c, target="=", outcome="permit", cite="OPENNESS-GRANT", old_site="src/awigos/kernel/gate.py:460",
             narrows="GRANT/*/%s" % c, ruled_by=":12061", reason="the openness grant as the law writes it, one row over the class of operations")
    d.update(law(OPEN_LAW))
    d.update(kw)
    return row(**d)


def view_row(v, members="lists:root", **kw):
    d = dict(row="CLASS", name=v, cite="SIGHT-IS-LAW", members=members, reason="a view is the root's things", ruled_by=":11819")
    d.update(law("steps[5].records[2]"))
    d.update(kw)
    return row(**d)


def four_star_rows():
    return [root_class_row()] + [star_row(c) for c in rar.CATS]


def grant_rules(text):
    """-> {rule id: {'rule': the rule row, 'scope': [(axis, value)], 'cite': [...], 'rest': [the other rows of the rule]}} for the openness rules of a side text, read by rar.parse_side."""
    out = {}
    for kind, name, axis, value, note, _n in rar.parse_side(text):
        if kind == "rule" and name.startswith("GRANT/") and value == "OPENNESS-GRANT":
            out[name] = {"rule": (axis, value, note), "scope": [], "cite": [], "rest": []}
    for kind, name, axis, value, note, _n in rar.parse_side(text):
        if name in out and kind != "rule":
            g = out[name]
            if kind == "scope":
                g["scope"].append((axis, value))
            elif kind == "cite":
                g["cite"].append(value)
            else:
                g["rest"].append((kind, axis, value, note))
    return out


def check_pairs(text, model):
    """V-F A1 (ii): the openness rules of the text are EXACTLY one GRANT/<operation>/<class> for each pair the generator reads (generic_ops, actor_cats), and no other. -> the problems."""
    want = set("GRANT/%s/%s" % (o.name, c) for o in model.generic_ops for c in model.actor_cats(o))
    have = set(grant_rules(text))
    return ["missing %s" % x for x in sorted(want - have)] + ["extra %s" % x for x in sorted(have - want)]


def check_kept(text, base, rid_filter=None):
    """V-F A1 (ii), A0 (ii) against the new text, field by field: the source cell, the family, the cites, the situation axes of the operation (the scope rows after the four), the rows beside the rule (decide, thing rows, the OBJ.grant and TGT.grant members). -> the problems."""
    new, old = grant_rules(text), grant_rules(base)
    bad = []
    mem = lambda t, cls: sorted(ln for ln in t.split("\n") if ln.startswith("member\t%s\t" % cls))
    for rid, o in sorted(old.items()):
        if rid not in new:
            continue
        n = new[rid]
        for field in ("rule", "cite", "rest"):
            if n[field] != o[field]:
                bad.append("%s: %s moved" % (rid, field))
        if [x for x in n["scope"][4:]] != [x for x in o["scope"][4:]]:
            bad.append("%s: its situation axes moved" % rid)
        if [x[0] for x in n["scope"][:4]] != ["actor", "operation", "object", "target"] or n["scope"][:2] != o["scope"][:2]:
            bad.append("%s: its actor or operation moved" % rid)
    for cls in ("OBJ.grant", "TGT.grant"):
        if mem(text, cls) != mem(base, cls) and not [x for x in bad if x.endswith("pairs")]:
            if sorted(set(l.split("\t")[3] for l in mem(text, cls))) != sorted(set(l.split("\t")[3] for l in mem(base, cls))):
                bad.append("%s: its member lines moved" % cls)
    return bad


def check_source(text):
    return ["%s: source %s" % (rid, g["rule"][0]) for rid, g in sorted(grant_rules(text).items()) if g["rule"][0] != "steps[51].records[0]"]


class TestTheOpennessGrantIsOneRowOverTheClassOfOperations(unittest.TestCase):
    """AWIG-SW6E PART V-F A1 (ii): the scratch table of archi's four RULE rows and his CLASS row ROOT.every-thing. The new forms: '*' in the operation cell (F-a), '<class>@<view>' in the object cell (F-b), '=' in the target cell (F-c)."""

    @classmethod
    def setUpClass(cls):
        cls.text = generated(*four_star_rows())
        cls.model = rar.Model(pack())
        cls.rules = grant_rules(cls.text)
        cls.base_rules = grant_rules(base_text())

    def test_the_rules_are_exactly_one_for_each_pair_the_generator_reads_and_no_other(self):
        self.assertEqual(check_pairs(self.text, self.model), [])
        self.assertEqual(len(self.rules), sum(len(self.model.actor_cats(o)) for o in self.model.generic_ops))
        self.assertEqual(sorted(self.rules), sorted(self.base_rules), "the same names as today")

    def test_each_rule_keeps_its_source_cites_family_situation_axes_and_member_lines_field_by_field(self):
        self.assertEqual(check_kept(self.text, base_text()), [])
        self.assertEqual(check_source(self.text), [])

    def test_the_object_is_the_meet_of_the_class_with_the_actor_classs_view(self):
        n = 0
        for rid, g in self.rules.items():
            _g, op, c = rid.split("/")
            sc = dict(g["scope"][:4])
            if op in self.model.constants or op == "AMEND-PACK":
                continue
            n += 1
            self.assertEqual(sc["object"], "ROOT.every-thing@%s" % c, rid)
            if self.model.pack.op_by_name[op].tgt_kind is None:
                self.assertEqual(sc["target"], "ROOT.every-thing.target@%s" % c, rid)
        self.assertGreater(n, 400)

    def test_an_operation_that_names_a_target_input_keeps_todays_target_class(self):
        named = [o.name for o in self.model.generic_ops if o.tgt_kind is not None]
        self.assertEqual(sorted(named), ["COMMS-SEND", "FILE-LINK", "FILE-RENAME", "FILE-SYMLINK", "SHM-GRANT"])
        for op in named:
            for c in rar.CATS:
                rid = "GRANT/%s/%s" % (op, c)
                self.assertEqual(dict(self.rules[rid]["scope"][:4])["target"], dict(self.base_rules[rid]["scope"][:4])["target"], rid)
                self.assertTrue(dict(self.rules[rid]["scope"][:4])["object"].startswith("ROOT.every-thing@"), rid)

    def test_an_operation_whose_definition_holds_a_constant_object_names_that_thing_read_from_the_definition(self):
        consts = dict((w, c) for w, c in self.model.constants.items() if any(o.name == w for o in self.model.generic_ops))
        self.assertEqual(sorted(consts), ["ACCEPT-SUCCESSION", "TICK"])
        for w, (kind, name) in consts.items():
            self.assertIn(name, self.model.object_things)
            for c in self.model.actor_cats(self.model.pack.op_by_name[w]):
                sc = dict(self.rules["GRANT/%s/%s" % (w, c)]["scope"][:4])
                self.assertEqual((sc["object"], sc["target"]), (name, name), w)

    def test_an_operation_the_generator_gives_a_class_of_its_own_keeps_it_and_amend_pack_is_the_one(self):
        own = [o.name for o in self.model.generic_ops if self.model.object_class(o)[0] != "OBJ." + o.obj_kind]
        self.assertEqual(own, ["AMEND-PACK"])
        for c in rar.CATS:
            rid = "GRANT/AMEND-PACK/%s" % c
            self.assertEqual(self.rules[rid]["scope"], self.base_rules[rid]["scope"])

    def test_the_narrower_actor_class_of_accept_succession_is_the_generators_and_no_row_of_the_table_types_it(self):
        self.assertEqual(self.model.actor_cats(self.model.pack.op_by_name["ACCEPT-SUCCESSION"]), ("human",))
        self.assertEqual([x for x in self.rules if "ACCEPT-SUCCESSION" in x], ["GRANT/ACCEPT-SUCCESSION/human"])

    def test_the_met_classes_are_classes_by_world_on_both_axes_and_declared_once(self):
        for c in rar.CATS:
            for ax, nm in (("object", "ROOT.every-thing@%s" % c), ("target", "ROOT.every-thing.target@%s" % c)):
                self.assertEqual(self.text.split("\n").count("class\t%s\t%s\t-\tthe class %s held by VIEW.%s, a declared set, stored as the smaller class" % (nm, ax, nm.rpartition("@")[0], c)), 1, nm)
                self.assertIn("link\tnesting-source\t%s\troot\t-" % nm, self.text)

    def test_a_row_over_the_class_of_operations_for_one_class_lays_that_class_only(self):
        t = generated(root_class_row(), star_row("ai"))
        have = grant_rules(t)
        for rid, g in have.items():
            if rid.endswith("/ai"):
                self.assertTrue(dict(g["scope"][:4])["object"].startswith("ROOT.every-thing@ai") or "AMEND-PACK" in rid or rid.split("/")[1] in self.model.constants, rid)
            else:
                self.assertEqual(g["scope"], self.base_rules[rid]["scope"], rid)

    def test_a_narrow_row_that_leaves_a_rule_out_is_not_laid_again_by_the_expansion(self):
        narrow = row(row="NARROW", name="N/CREATE-VIEW/human", narrows="GRANT/CREATE-VIEW/human", cite="VIEWS-ARE-THE-SYSTEMS", reason="left out", ruled_by=":1", **law(VIEWS_LAW))
        t = generated(narrow, *four_star_rows())
        self.assertTrue(lacks(t, "GRANT/CREATE-VIEW/human"))
        self.assertEqual(check_pairs(t, self.model), ["missing GRANT/CREATE-VIEW/human"])
        self.assertFalse(lacks(self.text, "GRANT/CREATE-VIEW/human"), "the plant: the same star rows without the NARROW row lay the rule again, and the check 'lacks it' reads it present")
        for c in ("ai", "program", "system"):
            self.assertFalse(lacks(t, "GRANT/CREATE-VIEW/%s" % c))

    def test_the_plant_the_check_of_the_pairs_turns_red_on_a_list_typed_in_code(self):
        typed = [x for x in sorted(self.rules) if "FILE-WRITE" not in x]          # a list typed by hand: one operation short
        text = "\n".join(ln for ln in self.text.split("\n") if not any(ln.split("\t")[1:2] == [x] for x in self.rules if x not in typed))
        self.assertEqual(sorted(grant_rules(text)), typed)
        self.assertEqual(sorted(check_pairs(text, self.model)), sorted("missing GRANT/FILE-WRITE/%s" % c for c in rar.CATS))
        text2 = self.text + "rule\tGRANT/NEW-OP/human\tsteps[51].records[0]\tOPENNESS-GRANT\t-\n"
        self.assertEqual(check_pairs(text2, self.model), ["extra GRANT/NEW-OP/human"])

    def test_the_plant_a_rule_that_loses_one_of_its_operations_situation_axes_turns_the_check_red(self):
        rid = "GRANT/COMMS-SEND/human"
        self.assertEqual(self.rules[rid]["scope"][4:], [], "BUILD 5C: no grant names a check's axis")
        text = self.text + "scope\t%s\tsit.COMMS-SEND.1-live-present\tpasses\t-\n" % rid          # the plant: an axis the rule does not hold, put into its scope
        self.assertEqual(check_kept(self.text, base_text()), [], "the unplanted text passes the check")
        self.assertIn("%s: its situation axes moved" % rid, check_kept(text, base_text()))

    def test_the_plant_a_named_target_input_replaced_by_the_twin_turns_the_check_red(self):
        rid = "GRANT/FILE-LINK/human"
        today = dict(self.base_rules[rid]["scope"][:4])["target"]
        text = self.text.replace("scope\t%s\ttarget\t%s\t" % (rid, today), "scope\t%s\ttarget\tROOT.every-thing.target@human\t" % rid)
        self.assertNotEqual(text, self.text)
        got = dict(grant_rules(text)[rid]["scope"][:4])["target"]
        self.assertNotEqual(got, today, "the plant: the target is no longer the input's class, as the check above reads it")

    def test_the_plant_a_source_that_turns_to_a_board_string_turns_the_check_red(self):
        self.assertEqual(check_source(self.text), [])
        text = self.text.replace("rule\tGRANT/FILE-WRITE/human\tsteps[51].records[0]\t", "rule\tGRANT/FILE-WRITE/human\tboard :12062\t")
        self.assertEqual(check_source(text), ["GRANT/FILE-WRITE/human: source board :12062"])
        self.assertIn("GRANT/FILE-WRITE/human: rule moved", check_kept(text, base_text()))


class TestTheFormsOfTheTableAreRefusedByNameWhereTheyAreBad(unittest.TestCase):
    def refused(self, *rows):
        e = refusal(*rows)
        self.assertIsNotNone(e)
        return e.name

    def test_a_star_row_must_be_named_for_its_actor_class_and_restate_itself(self):
        self.assertEqual(self.refused(root_class_row(), star_row("ai", name="GRANT/*/human")), rar.LAW_BAD_ROW)
        self.assertEqual(self.refused(root_class_row(), star_row("ai", narrows="-")), rar.LAW_BAD_ROW)

    def test_a_star_row_needs_the_meet_the_twin_target_the_openness_cite_and_no_situation_of_its_own(self):
        self.assertEqual(self.refused(root_class_row(), star_row("ai", object="ROOT.every-thing")), rar.LAW_BAD_ROW)
        self.assertEqual(self.refused(root_class_row(), star_row("ai", target="-")), rar.LAW_BAD_ROW)
        self.assertEqual(self.refused(root_class_row(), star_row("ai", situation="sit.x=y")), rar.LAW_BAD_ROW)

    def test_a_meet_names_a_class_of_the_table_and_the_view_of_the_rows_actor(self):
        self.assertEqual(self.refused(root_class_row(), star_row("ai", object="ROOT.every-thing@human")), rar.LAW_BAD_ROW)
        self.assertEqual(self.refused(star_row("ai")), rar.LAW_BAD_ROW)          # the table declares no ROOT.every-thing

    def test_a_target_equal_to_the_object_needs_a_class_of_the_table(self):
        self.assertEqual(self.refused(rule_row(name="L21/CREATE-SPACE", operation="CREATE-SPACE", actor="OWNERS", object="OBJ.space", target="=", narrows="-", cite="CAP-IS-LAW", path=CAP_LAW)), rar.LAW_BAD_ROW)

    def test_a_star_in_a_name_of_another_row_is_refused(self):
        self.assertEqual(self.refused(rule_row(name="LAW/*/system", narrows="-")), rar.LAW_BAD_ROW)

    def test_a_constant_object_that_is_no_thing_of_the_model_is_a_stop_never_a_thing_typed(self):
        orig = rar.Model

        def fake(pack_):
            mm = orig(pack_)
            mm.constants["TICK"] = ("system", "not-a-thing-of-the-model")
            return mm
        rar.Model = fake
        try:
            self.assertEqual(self.refused(*four_star_rows()), rar.CONSTANT_NOT_A_THING)
        finally:
            rar.Model = orig

    def test_a_class_named_as_a_view_holds_lists_and_nothing_typed(self):
        self.assertEqual(self.refused(view_row("VIEW.human", members="names:owner;alice")), rar.TYPED_MEMBER)
        self.assertEqual(self.refused(view_row("VIEW.human", members="founding:CREATE-VIEW")), rar.TYPED_MEMBER)
        self.assertEqual(self.refused(view_row("VIEW.human", members="lists:owner")), rar.TYPED_MEMBER)
        self.assertEqual(self.refused(view_row("VIEW.nobody")), rar.LAW_BAD_ROW)


class TestAClassRowNamedAsAViewTakesThePlaceOfTheGeneratorsList(unittest.TestCase):
    """V-F A1 (iii): the seven VIEW rows added to the four star rows and ROOT.every-thing."""

    @classmethod
    def setUpClass(cls):
        cls.rows = four_star_rows() + [view_row(v) for v in VIEWS]
        path = scratch_table(*cls.rows)
        try:
            cls.text, cls.model = rar.generate(pack(), law_table=path)
        finally:
            os.unlink(path)
        path = scratch_table(*four_star_rows())
        try:
            cls.ii, cls.ii_model = rar.generate(pack(), law_table=path)
        finally:
            os.unlink(path)

    def test_each_views_members_are_the_roots_things_by_lists_and_the_frame_classes_and_nothing_typed(self):
        base_m = rar.Model(pack())
        root = rar.things_in_world(base_m, "root")
        frame = [kc for kcs in base_m.founding_sets.values() for kc in kcs] + list(base_m.own_kind_classes.values())          # the frame's classes and the kind classes KL-1 writes, both read from the generator's own model
        self.assertGreater(len(base_m.own_kind_classes), 0)
        for v in VIEWS:
            self.assertEqual(self.model.view_members[v], root + frame, v)
            side = [ln.split("\t")[3] for ln in self.text.split("\n") if ln.startswith("member\t%s\tobject\t" % v)]
            self.assertEqual(side, [], v)          # RE-CUT ON PURPOSE by AWIG-SW6E BUILD 4A-3 (b): was root + frame; a view lists no member row, the decider holds what its chain reaches (the model's list above stays the generator's own reading)
            self.assertIn("link\tnesting-source\t%s\troot\t-" % v, self.text)

    def test_the_generator_declares_no_second_class_of_the_name(self):
        for v in VIEWS:
            self.assertEqual(len([ln for ln in self.text.split("\n") if ln.startswith("class\t%s\t" % v)]), 1, v)
            self.assertEqual(len([ln for ln in self.ii.split("\n") if ln.startswith("class\t%s\t" % v)]), 1)

    def test_the_meet_serves_every_at_class_and_the_count_that_changes_is_named(self):
        # RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c (R3: the cause of '0 not greater than 0' is that the '@' classes list no member row since part 4's sitting 1: they are meets, read at the act's line): the lists of the '@' classes are the listings that the model keeps of each meet (what the class held before it was computed, which the generator's own bounds read). was: the member rows of the side file under each '@' class
        def at_classes(model):
            return dict((name, list(held)) for name, held in model.meet_listing.items() if "@" in name)
        self.assertEqual([ln for ln in self.text.split("\n") if ln.startswith("member\t") and ln.split("\t")[1] in self.model.meet_listing], [], "the side file lists no member under a class with '@' that the generator lays as a meet")
        a, b = at_classes(self.ii_model), at_classes(self.model)
        changed = sorted(k for k in set(a) | set(b) if sorted(a.get(k, ())) != sorted(b.get(k, ())))
        self.assertGreater(len(changed), 0)
        self.assertTrue(all(len(b[k]) <= len(rar.things_in_world(self.model, "root")) + 6 for k in changed if k.startswith("ROOT.every-thing") and k in b))

    def test_the_pairs_and_the_fields_stand_over_the_views(self):
        self.assertEqual(check_pairs(self.text, self.model), [])
        self.assertEqual(check_kept(self.text, base_text()), [])

    def test_a_table_edit_moves_only_the_side_files_lines_its_rows_generate(self):
        """was: the kept table (a header and eight LISTED rows) moves no byte of the side file: generated() == read(SIDE_PATH). The property: the side file holds the lines the kept table's rows generate and no line besides, and a row that generates nothing (a LISTED row) moves no byte."""
        self.assertEqual(generated(*kept_table_rows()), read(rar.SIDE_PATH))
        listed = [r for r in kept_table_rows() if r.split("\t")[0] == rar.ROW_LISTED]
        self.assertGreater(len(listed), 0)
        # a LISTED row lays no rule, scope or member; the one line it may lay is the name line of the law family its cite cell names (the generator names a family a cite row names), read from the rows themselves
        cites = set(c for c in (ln.split("\t")[list(rar.LAW_COLUMNS).index("cite")] for ln in listed) if c not in ("", "-"))
        base_lines, with_lines = generated().split("\n"), generated(*listed).split("\n")
        self.assertEqual([ln for ln in base_lines if ln not in with_lines], [], "a LISTED row takes no line away")
        added = [ln for ln in with_lines if ln not in base_lines]
        for ln in added:
            cells = ln.split("\t")
            self.assertEqual((cells[0], cells[1] in cites), ("name", True), "a LISTED row adds only the name line of a family its cite names: " + ln)
        self.assertEqual(len(added), len(set(added)))
        self.assertEqual([ln for ln in with_lines if ln not in set(added)], base_lines, "the rest of the side file keeps its lines and its order")


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-SW6E PART LT-E: a FOUNDS row says which input names the thing an operation founds

def definition_path(op):
    """The path of the pack's record that defines an operation (CREATE-OP on op:<name>), by command."""
    for i, step in enumerate(pack().data["steps"]):
        for j, rec in enumerate(step["records"]):
            if rec.get("action") == "CREATE-OP" and rec.get("object") == "op:" + op:
                return "steps[%d].records[%d]" % (i, j)
    raise AssertionError("the pack defines no operation " + op)


def founds_row(op="DECLARE-IO-WINDOW", inp="window", name=None, law_of=None):
    """a FOUNDS row: the operation and the input (object); it cites the record that defines the operation (the record's own id), by path and hash"""
    path = definition_path(law_of or op)
    d = dict(row="FOUNDS", name=name or "FOUNDS/" + op, operation=op, object=inp, cite="op:" + (law_of or op), reason="the description says this op is how the thing comes into existence", ruled_by=":12060")
    d.update(law(path))
    return row(**d)


def ops_with_a_template_and_no_founding_word():
    return [o.name for o in pack().ops if rar.template_inputs(o.defn) and not any(k in o.defn for k in rar.FOUNDING_ATTRS)]


class TestAFoundsRowSaysWhichInputNamesTheThing(unittest.TestCase):
    """AWIG-SW6E PART LT-E (A1, A2): the fifth kind of row. The reader takes the operation and the input; refuses by name an operation the pack does not hold, an input the template does not name, an operation that holds a founding word; writes ONE side line
    (link mints <operation> <input>) for a row and nothing for a table with none; the chain's writer (born_in_candidate) writes the pack's own row for it, once."""

    @classmethod
    def setUpClass(cls):
        cls.kept = read(rar.SIDE_PATH)
        cls.two = generated(founds_row("DECLARE-IO-WINDOW", "window"), founds_row("DECLARE-INTAKE", "intake"))

    def test_no_founds_row_and_no_founding_line_but_those_the_table_names(self):
        """was: the kept table holds no FOUNDS row, the side file holds no founding line, and generated() == the side file. The property: every founding line (link mints <operation> <input>) of the side file is one a FOUNDS row of the kept table names, and every FOUNDS row of the table has its line."""
        named = sorted((r["operation"], r["object"]) for r in rar.law_table_rows() if r["row"] == "FOUNDS")
        held = sorted(tuple(l.split("\t")[2:4]) for l in self.kept.split("\n") if l.startswith("link\t" + rar.MINTS_WORD + "\t"))
        self.assertEqual(held, named)
        self.assertEqual(generated(*kept_table_rows()), self.kept)

    def test_n_rows_move_exactly_the_lines_the_generator_writes_for_them(self):
        """was: two rows move exactly two lines at the end of the side file, read against a kept table of no rows. The property: over the kept table's own rows (which already hold FOUNDS rows), N FURTHER FOUNDS rows (N = 1, 2), each of an operation the kept table does not found and whose template names an input, add exactly N lines, the lines the generator writes for them, at the end; nothing before the end moves. The further operations and their inputs are read from the pack and the table by command, none typed."""
        a = self.kept.split("\n")
        base = kept_table_rows()
        founded = set(r["operation"] for r in rar.law_table_rows() if r["row"] == "FOUNDS")
        further = [(n, rar.template_inputs(pack().op_by_name[n].defn)[0]) for n in ops_with_a_template_and_no_founding_word() if n not in founded][:2]
        self.assertEqual(len(further), 2)
        for n in (1, 2):
            b = generated(*(base + [founds_row(op, inp) for op, inp in further[:n]])).split("\n")
            added = [l for l in difflib.ndiff(a, b) if l[:1] in "+-"]
            self.assertEqual([l[0] for l in added], ["+"] * n)
            self.assertEqual([l[2:].split("\t")[:4] for l in added], [["link", "mints", op, inp] for op, inp in further[:n]])
            rest = list(b)
            for x in (l[2:] for l in added):          # AWIG-SW6E PART 4 SITTING 2c: the generator sorts its link lines, so a founding link lands at its sorted place; the N added lines are removed and nothing else moved
                rest.remove(x)
            self.assertEqual(rest, a)

    def test_the_two_operations_are_the_ones_the_law_calls_founding_and_hold_no_founding_word(self):
        by_word = [o.name for o in pack().ops if "this op is how such" in (o.defn.get("description") or "") and "comes into existence" in (o.defn.get("description") or "")]
        self.assertEqual(sorted(by_word), ["DECLARE-INTAKE", "DECLARE-IO-WINDOW"])
        self.assertTrue(all(n in ops_with_a_template_and_no_founding_word() for n in by_word))
        self.assertFalse(any(k in pack().op_by_name[n].defn for n in by_word for k in rar.FOUNDING_ATTRS))

    def refused(self, *rows):
        e = refusal(*rows)
        self.assertIsNotNone(e)
        return e.name

    def test_plant_a_row_whose_input_the_template_does_not_name_is_refused_by_name(self):
        self.assertEqual(self.refused(founds_row("DECLARE-IO-WINDOW", "surface")), rar.FOUNDS_INPUT_NOT_NAMED)
        self.assertEqual(self.refused(founds_row("DECLARE-IO-WINDOW", "nothing-of-the-pack")), rar.FOUNDS_INPUT_NOT_NAMED)

    def test_plant_a_row_for_an_operation_that_holds_a_founding_word_is_refused_by_name(self):
        held = sorted(o.name for o in pack().ops if any(k in o.defn for k in rar.FOUNDING_ATTRS) and rar.template_inputs(o.defn))
        self.assertGreaterEqual(len(held), 5)
        for op in held:
            self.assertEqual(self.refused(founds_row(op, rar.template_inputs(pack().op_by_name[op].defn)[0])), rar.FOUNDS_ALREADY_HELD, op)

    def test_plant_a_second_row_for_one_operation_is_refused_by_name(self):
        self.assertEqual(self.refused(founds_row("DECLARE-INTAKE", "intake"), founds_row("DECLARE-INTAKE", "intake", name="FOUNDS/DECLARE-INTAKE/again")), rar.FOUNDS_ALREADY_HELD)

    def test_plant_a_row_for_an_operation_the_pack_does_not_hold_is_refused_by_name(self):
        self.assertEqual(self.refused(founds_row("NO-SUCH-OPERATION", "window", law_of="DECLARE-IO-WINDOW")), rar.OPERATION_UNKNOWN)

    def test_a_row_cites_the_law_and_names_no_other_cell(self):
        r = founds_row()
        self.assertEqual(self.refused(r.replace("\tthis op", "\tthis op").replace("\t" + "-" + "\t", "\tSYSTEM\t", 1)), rar.LAW_BAD_ROW)          # the actor cell says something
        bad_sha = founds_row().replace(law(definition_path("DECLARE-IO-WINDOW"))["law_sha256"], "0" * 64)
        self.assertEqual(self.refused(bad_sha), rar.LAW_TEXT_MOVED)
        none = row(row="FOUNDS", name="FOUNDS/x", operation="DECLARE-IO-WINDOW", object="window")
        self.assertEqual(self.refused(none), rar.LAW_TEXT_MISSING)

    def test_plant_the_two_operations_typed_in_code_are_found_by_the_scan(self):
        def typed(src):
            return dict((w, len(re.findall(r"""['"]%s['"]""" % w, src))) for w in ("DECLARE-IO-WINDOW", "DECLARE-INTAKE"))
        # the reader held ONE literal of the second name before BUILD 5C (its situation row of DEV-LAW-INTAKE): that typed row left with the strike (archi's CHECK row of DECLARE-INTAKE holds it); the reader types neither now
        self.assertEqual(typed(read(TOOL_PATH)), {"DECLARE-IO-WINDOW": 0, "DECLARE-INTAKE": 0})
        self.assertEqual(typed(read(os.path.join(REPO, "tools", "constitution", "born_in_candidate.py"))), {"DECLARE-IO-WINDOW": 0, "DECLARE-INTAKE": 0})
        self.assertEqual(typed(read(TOOL_PATH) + "\nTYPED = 'DECLARE-INTAKE'\n")["DECLARE-INTAKE"], 1)
        self.assertEqual(typed(read(TOOL_PATH) + "\nTYPED = 'DECLARE-IO-WINDOW'\n")["DECLARE-IO-WINDOW"], 1)

    def crafted(self, declared="second", side_input="win"):
        """a small candidate: an operation born, the founding word's name, the input name HELD TWICE, and the operation's own declaring row on one of the two (the second by default)"""
        from tests import test_awigos_rg1_rule_rows_in_the_candidate as rg1
        from tools.constitution import born_in_candidate as bic
        lines, names = rg1.crafted_candidate(("op:WIN", "mints", "win", "win", "content"))
        ids = dict((n, i) for i, n in names)
        wins = [i for i, n in names if n == "win"]
        self.assertEqual(len(wins), 2)
        if declared:
            lines = list(lines) + ["%s %s %s %s _ %s %s %s\n" % (ids["PC_RUNTIME"], ids["op:CREATE-RELATIONSHIP"], ids["op:WIN"], wins[1 if declared == "second" else 0] + ":" + ids["content"], rg1.T3, rg1.T3, rg1.T3)]
        text = rg1.side_text(list(rg1.SIDE_ROWS) + [("link", "mints", "WIN", side_input, "-")])
        return rg1, bic, lines, names, ids, wins, text

    def built(self, **kw):
        rg1, bic, lines, names, ids, wins, text = self.crafted(**kw)
        b = bic.build(lines, names, text, rg1.PACK)
        cl, cn = rg1.copy_of(lines, names, b)
        return rg1, bic, lines, names, ids, wins, text, b, cl, cn

    def test_the_writer_writes_the_pack_form_once_with_the_input_id_of_the_operations_own_row(self):
        rg1, bic, lines, names, ids, wins, text, b, cl, cn = self.built()
        rows = [l.split("\t")[0].split(" ") for l in b["lines"]]
        mine = [p for p in rows if p[1] == ids["CREATE-OP"] and p[2].partition(":")[0] == ids["op:WIN"] and ":" in p[2]]
        self.assertEqual(len(mine), 1)
        p = mine[0]
        self.assertEqual(p[2], "%s:%s-%s" % (ids["op:WIN"], ids["mints"], wins[1]))          # the input is the one the operation's own row carries, the second birth of 'win'
        self.assertEqual((p[3], p[4]), ("_", ids["CAP-IS-LAW"]))          # no target; the rule-making region as its cite, as the pack's definition rows
        good, rep = bic.run_checks(lines, names, cl, cn, text, b)
        self.assertTrue(good, rep)
        self.assertTrue(any(l.startswith("(vii) FOUNDING WORDS yes") for l in rep), rep)

    def test_the_pick_is_the_operations_own_row_and_the_first_birth_by_name_is_not_taken(self):
        rg1, bic, lines, names, ids, wins, text, b, cl, cn = self.built(declared="first")
        p = [l.split("\t")[0].split(" ") for l in b["lines"] if ":" in l.split(" ")[2] and l.split(" ")[1] == ids["CREATE-OP"]][0]
        self.assertTrue(p[2].endswith("-" + wins[0]))
        rg1, bic, lines, names, ids, wins, text, b, cl, cn = self.built(declared="second")
        self.assertEqual(bic.input_ids_of(lines, dict(names), ids["op:CREATE-RELATIONSHIP"], ids["op:WIN"], "win"), [wins[1]])

    def test_a_line_whose_input_no_row_of_the_operation_declares_is_refused_by_name(self):
        rg1, bic, lines, names, ids, wins, text = self.crafted(declared=None)
        with self.assertRaises(bic.BornRefused) as c:
            bic.build(lines, names, text, rg1.PACK)
        self.assertIn(bic.FOUNDS_INPUT_UNDECLARED, str(c.exception))

    def test_plant_a_founding_word_written_in_a_second_form_turns_the_check_red(self):
        rg1, bic, lines, names, ids, wins, text, b, cl, cn = self.built()
        k = [i for i in range(len(lines), len(cl)) if cl[i].split(" ")[1] == ids["CREATE-OP"] and ":" in cl[i].split(" ")[2] and "-" in cl[i].split(" ")[2]][0]
        p = cl[k].split(" ")
        second = list(cl)
        second[k] = " ".join([p[0], ids["mints"], p[2].partition(":")[0], wins[1], p[4]] + p[5:])          # the word as an act: mints <operation> <input>
        bad = bic.check_founding_words(second[len(lines):], cn, rar.parse_side(text), bic.prefix_kept(second, cn))
        self.assertIn(bic.FOUNDING_SECOND_FORM, [x[0] for x in bad])
        good, rep = bic.run_checks(lines, names, second, cn, text, b)
        self.assertFalse(good)

    def test_plant_a_founding_word_written_twice_or_not_at_all_turns_the_check_red(self):
        rg1, bic, lines, names, ids, wins, text, b, cl, cn = self.built()
        k = [i for i in range(len(lines), len(cl)) if cl[i].split(" ")[1] == ids["CREATE-OP"] and ":" in cl[i].split(" ")[2] and "-" in cl[i].split(" ")[2]][0]
        side = rar.parse_side(text)
        twice = list(cl) + [cl[k]]
        none = cl[:k] + cl[k + 1:]
        for copy in (twice, none):
            bad = bic.check_founding_words(copy[len(lines):], cn, side, bic.prefix_kept(copy, cn))
            self.assertIn(bic.FOUNDING_NOT_ONCE, [x[0] for x in bad])
        self.assertEqual(bic.check_founding_words(cl[len(lines):], cn, side, bic.prefix_kept(cl, cn)), [])

    def test_a_side_file_with_no_founding_line_adds_no_line_to_the_report_and_no_row_to_the_copy(self):
        from tests import test_awigos_rg1_rule_rows_in_the_candidate as rg1
        from tools.constitution import born_in_candidate as bic
        lines, names = rg1.crafted_candidate()
        text = rg1.side_text()
        b = bic.build(lines, names, text, rg1.PACK)
        cl, cn = rg1.copy_of(lines, names, b)
        good, rep = bic.run_checks(lines, names, cl, cn, text, b)
        self.assertFalse(any("FOUNDING" in l for l in rep), rep)
        self.assertEqual(bic.check_founding_words(cl[len(lines):], cn, rar.parse_side(text), bic.prefix_kept(cl, cn)), [])

    def test_the_decoded_row_reads_as_the_link_it_says(self):
        rg1, bic, lines, names, ids, wins, text, b, cl, cn = self.built()
        dec = bic.decode_rows(cl, cn, len(lines))
        self.assertIn(("mints", "WIN", "win"), [(x[2], x[4], x[5]) for x in dec])
        self.assertIn(("mints", "WIN", "win"), bic.links_of(dec))


if __name__ == "__main__":
    unittest.main()
