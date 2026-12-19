# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the generator of the rules as regions reads the constant object of a definition as a thing of its kind, each generated case of that operation asks it, and the scenario run
# gives an act of that operation the object its definition derives). HOST ONLY: the founding pack, the generator and scratch tables; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PLTC - A DEFINITION'S CONSTANT OBJECT IS A THING OF ITS KIND, AND EVERY CASE AND SCENARIO ACT OF ITS OPERATION ASKS IT: tools/constitution/rules_as_regions.py (Op.constant_template, Pack.constant_objects, Model.constants, base_point) and
tools/constitution/scenarios.py (constant_objects, act_from_map's `constants`, run_mapped over a copy). (plan sha256 bb489a0e00776885914836119cc6d00070957f1faed231997a9ccb89b83e189c; archi :11894, :12103 [R1], :12105; mtr :12076, :12082.)
Four definitions of the founding pack derive their object from a template that names no input: TICK ('system:clock'), ACCEPT-SUCCESSION and REVOKE-SUCCESSION ('system:succession'), HANDOVER ('system:root-authority'). Every act of such an operation has that one object. The
generator reads each as a thing of its kind (the kind prefix of its template names the kind), in every view where root-authority stood by a typed list; no member is typed. The generated cases of the operation ask that constant, never the fixture of the kind. The scenario run,
over a copy, gives an act of the operation the object that the comparison tool's own reading of the definition gives (sw6e_comparison.draft_things), as the record writes it; this module holds no second reading. Each check is a function that asserts; each plant is a change that the
same check must refuse. The binding read for tests/suite_classes.py is the generator's path: tools/constitution/rules_as_regions.py (the scenario tool's file is read here too); its suite line and typed-figures row are the manager's at the close.
"""
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import rules_as_regions as rar, scenarios as sc
from tools.constitution import sw6e_comparison as C
from tools.constitution import born_in_candidate as bic

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
SCEN_PATH = os.path.join(REPO, "tools", "constitution", "scenarios.py")
FOUR = {"TICK": "system:clock", "ACCEPT-SUCCESSION": "system:succession", "REVOKE-SUCCESSION": "system:succession", "HANDOVER": "system:root-authority"}          # the four by command (the pack's templates), the census of the plan's A0
SPELLED = {"TICK": "system:clock", "ACCEPT-SUCCESSION": "system:succession", "REVOKE-SUCCESSION": "system:succession", "HANDOVER": "root-authority"}          # as the side file spells each: the bare name where the pack holds that word nowhere else
ROOT_AUTHORITY_LINES = [          # every line of the kept side file that names root-authority, in order: they stay byte for byte (the plan's A1 (i))
    "thing\troot-authority\tobject\t-\t-", "member\tOBJ.system\tobject\troot-authority\t-", "member\tVIEW.ai\tobject\troot-authority\t-", "member\tVIEW.external\tobject\troot-authority\t-", "member\tVIEW.human\tobject\troot-authority\t-",
    "member\tVIEW.outside\tobject\troot-authority\t-", "member\tVIEW.owners\tobject\troot-authority\t-", "member\tVIEW.program\tobject\troot-authority\t-", "member\tVIEW.system\tobject\troot-authority\t-", "thing\troot-authority\ttarget\t-\t-",
    "member\tTGT.system\ttarget\troot-authority\t-"]
# RE-CUT ON PURPOSE by AWIG-SW6E PART 4 SITTING 1c: the five classes with '@' that listed it by a member row (OBJ.system@ai, @human, @owners, @program, @system) are meets since part 4's sitting 1 and list no member row: the decider reads it in each; and the class SIGHT.<view> that a meet of a view that the generator lists reads as its second class lists it by name, as the view does (sight_lines). was: those five lines in this list
ROOT_AUTHORITY_MEETS = ("OBJ.system@ai", "OBJ.system@human", "OBJ.system@owners", "OBJ.system@program", "OBJ.system@system")


def sight_lines(text, name):
    """the member lines of the classes SIGHT.<view> (the second class of a meet of a view that the generator lists) for the name: one for each such class, read from the text's own class rows"""
    return ["member\t%s\tobject\t%s\t-" % (r[1], name) for r in rar.parse_side(text) if r[0] == "class" and r[1].startswith(rar.SIGHT_PREFIX + ".") and r[2] == "object"]


def meets_read(text, name):
    """-> the meets of ROOT_AUTHORITY_MEETS that the decider reads the name in"""
    rec0 = rar.build_record(text)[0]
    rec, _at = rar.loop_world_of(rec0.lines, rec0.table)
    return [c for c in ROOT_AUTHORITY_MEETS if rec.member(c, name, "object")]
# archi's draft 4 rows of edit 1a (planning/method/AWIG-LAW-TABLE-THE-ARCHITECTS-FIRST-ROWS-DRAFT-4-ONE-CELL-MENDED-2026-11-26.tsv), the two rows that need the constant: held here as text so that this module reads no draft
EDIT_1A = [
    "RULE\tL21/REVOKE-SUCCESSION\tOWNERS\tREVOKE-SUCCESSION\tsystem:succession\t-\t-\tpermit\tCAP-IS-LAW\tsteps[5].records[3]\tfb27a7b1d445a56ded4654a775a57ab2b177720c3e2e4e6e9534b6993bd46551\tsrc/awigos/kernel/gate.py:584\tL21/REVOKE-SUCCESSION\t-\trestates the generator's rule: the definition holds the constant object (op:REVOKE-SUCCESSION, steps[29].records[2])\t:11894",
    "RULE\tL21/HANDOVER\tOWNERS\tHANDOVER\troot-authority\t-\t-\tpermit\tCAP-IS-LAW\tsteps[5].records[3]\tfb27a7b1d445a56ded4654a775a57ab2b177720c3e2e4e6e9534b6993bd46551\tsrc/awigos/kernel/gate.py:592\tL21/HANDOVER\t-\trestates the generator's rule: the definition holds the constant object (op:HANDOVER, steps[29].records[3]); no target class: the definition names no target input, so the target is the object (R14, as the kept row of draft 5)\t:11894"]
_CACHE = {}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


KINDS_READ = ("LISTED",)          # the row kinds of the kept table this module's world reads: LISTED rows write no line of the side file (the kind the kept table held alone when this part closed). The rows of the other kinds (CLASS, RULE: the law's own views and grants) are the table's own and are tested by the calculation and by the module of each; this part's property is the same over any table that adds none.


def kept_table_by_kind(kinds=None, less_edit_1a=False):
    """The kept law table as text, its header and notes and only its rows of these kinds (read by command from the table, never typed). With less_edit_1a: also without the rows that EDIT_1A restates, by their kind and name (the kept table now holds rows of those names, laid 30 Nov by draft 5; the scratch table puts archi's two back, so a name is not twice in it)."""
    kinds = kinds or KINDS_READ
    restated = set(tuple(r.split("\t")[:2]) for r in EDIT_1A) if less_edit_1a else set()
    out, header = [], False
    for ln in read(rar.LAW_TABLE_PATH).split("\n"):
        if not ln.strip():
            continue
        if ln.startswith("#") or not header:
            out.append(ln)
            header = header or not ln.startswith("#")
        elif ln.split("\t")[0] in kinds and tuple(ln.split("\t")[:2]) not in restated:
            out.append(ln)
    return "\n".join(out) + "\n"


HELD_RED = []          # the one generated case held red (SA-2's close): the decide-draft act written ALLOWED reads REFUSE L4, a law-table class matter, held for the table's owner; a second red case is a new break and fails the pin
KINDS_OF_THE_WHOLE_KEPT_LAW = tuple(k for k in rar.LAW_ROW_KINDS if k != rar.ROW_FOUNDS)          # re-pointed 30 Nov: the kept table's own law as it stands, read from the table's own form (every kind less FOUNDS: a FOUNDS row writes a founding line of the side file and answers no case); none typed


def world(table=None, kinds=None):
    """The pack, the generator's text and model over the kept law table's rows of KINDS_READ (or over the scratch table of edit 1a: those rows and archi's two), the record built from that text, the generated cases: built once for each."""
    key = ("1a" if table else "kept") + ("-" + "+".join(kinds) if kinds else "")
    if key not in _CACHE:
        fd, path = tempfile.mkstemp(prefix="ltc-table-", suffix=".tsv")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(kept_table_by_kind(kinds, bool(table)) + ("\n".join(EDIT_1A) + "\n" if table else ""))
        try:
            pack = rar.Pack()
            text, model = rar.generate(pack, path)
        finally:
            if path:
                os.unlink(path)
        record, _rows, _lines, _side = rar.build_record(text)
        _CACHE[key] = dict(pack=pack, text=text, model=model, record=record, cases=rar.generated_cases(model))
    return _CACHE[key]


def pack_constants():
    """The census by command, from the pack's own records: {operation: its template} for each definition whose object_derive template holds no replacement field. Reads no code of the generator."""
    with open(PACK, encoding="utf-8") as fh:
        data = json.load(fh)
    out = {}
    for step in data["steps"]:
        for r in step["records"]:
            if r.get("action") == "CREATE-OP":
                d = r["payload"]["definition"]
                od = d.get("object_derive")
                if od and not re.search(r"[{}]", od["tpl"]):
                    out[r["payload"]["name"]] = od["tpl"]
    return out


def lines_naming(text, name):
    return [ln for ln in text.split("\n") if ln.split("\t")[1:2] == [name] or (len(ln.split("\t")) > 3 and ln.split("\t")[3] == name)]


def typed_constants(hand_members, specials, real_in_case_lists):
    """The constants that a typed list of the generator holds: the names the pack's four definitions derive, read in any of the three lists a constant was typed in before PART LT-C."""
    names = set(t.partition(":")[2] for t in pack_constants().values()) | set(pack_constants().values())
    held = set(hand_members.get("system", [])) | set(specials) | set(real_in_case_lists)
    return sorted(names & held)


def second_reading(src):
    """The lines of a tool's source that read a definition's object by themselves: the key of a definition's object slot, its template, or a template filled over inputs. Empty for a tool that follows the comparison tool's one reading."""
    return [ln for ln in src.split("\n") if re.search(r"object_derive|object_const|\[\"tpl\"\]|\.get\(\"tpl\"\)|\[\"object_param\"\]", ln) and not ln.lstrip().startswith("#")]


class TestTheConstantsAreReadFromTheDefinitions(unittest.TestCase):
    def test_the_four_definitions_are_read_from_the_pack_and_no_other(self):
        census = pack_constants()
        self.assertEqual(census, FOUR, "the census of the plan's A0 by command: four definitions derive their object with no input")
        got = rar.Pack().constant_objects()
        self.assertEqual(sorted(got), sorted(FOUR))
        self.assertEqual(dict((op, kind_name) for op, kind_name in got.items()), dict((op, ("system", SPELLED[op])) for op in FOUR), "the kind is the template's, the name as the side file spells a held thing")
        for op, (kind, name) in got.items():
            self.assertEqual(kind, "system")
            self.assertIn(name, (FOUR[op], FOUR[op].partition(":")[2]))

    def test_a_definition_with_an_input_in_its_template_holds_no_constant(self):
        pack = rar.Pack()
        withinput = [o for o in pack.ops if isinstance(o.defn.get("object_derive"), dict) and re.search(r"[{}]", o.defn["object_derive"]["tpl"])]
        self.assertGreater(len(withinput), 5, "the pack holds operations whose template names an input")
        for o in withinput:
            self.assertIsNone(o.constant_template(), o.name)
            self.assertNotIn(o.name, pack.constant_objects())

    def test_the_spelling_keeps_the_prefix_only_where_the_pack_holds_the_bare_word_as_another_word(self):
        words = rar.pack_words(rar.Pack().data)
        for op, tpl in FOUR.items():
            bare = tpl.partition(":")[2]
            self.assertEqual(rar.Pack().constant_objects()[op][1], tpl if bare in words else bare, op)
        self.assertIn("clock", words)
        self.assertIn("succession", words)
        self.assertNotIn("root-authority", words, "root-authority's bare spelling names one thing: the side file's spelling today")

    def test_no_constant_is_typed_in_the_generator(self):
        self.assertEqual(typed_constants(rar.HAND_MEMBERS, world()["model"].specials, rar.REAL_IN_THE_CASE_LISTS), [])
        self.assertNotIn("root-authority", rar.HAND_MEMBERS.get("system", []))
        src = read(rar.__file__)
        self.assertEqual([ln for ln in src.split("\n") if re.search(r"[\"']root-authority[\"']", ln) and not ln.lstrip().startswith(("#", '"""'))], [], "no line of the generator names the constant in code")

    def test_plant_a_constant_typed_back_into_the_list_is_found_and_turns_the_side_file(self):
        self.assertEqual(typed_constants({"system": ["root-authority"]}, [], ()), ["root-authority"])
        self.assertEqual(typed_constants({}, ["x", "root-authority"], ()), ["root-authority"])
        self.assertEqual(typed_constants({}, [], ("owner", "root-authority")), ["root-authority"])
        saved = rar.HAND_MEMBERS["system"] if "system" in rar.HAND_MEMBERS else None
        rar.HAND_MEMBERS["system"] = ["root-authority"]
        try:
            text = rar.generate(rar.Pack())[0]
        finally:
            if saved is None:
                del rar.HAND_MEMBERS["system"]
            else:
                rar.HAND_MEMBERS["system"] = saved
        self.assertNotEqual(text, world()["text"], "a typed constant is marked as a thing the cases invent: the side file moves")
        self.assertIn("thing\troot-authority\tobject\t-\tcase fixture", text)


class TestEachConstantIsAThingOfItsKindWhereRootAuthorityStood(unittest.TestCase):
    def test_every_line_of_root_authority_is_byte_for_byte_as_before(self):
        text = world()["text"]
        got = [ln for ln in text.split("\n") if "\troot-authority\t" in ln or ln.endswith("\troot-authority")]
        want = ROOT_AUTHORITY_LINES + sight_lines(text, "root-authority")
        self.assertTrue(sight_lines(text, "root-authority"), "the generator lists the views here: a class SIGHT.<view> stands for each view a meet reads")
        self.assertEqual(sorted(got), sorted(want))
        self.assertEqual([ln for ln in text.split("\n") if "root-authority" in ln and ln not in want], [], "no other line names it")
        self.assertEqual(meets_read(text, "root-authority"), list(ROOT_AUTHORITY_MEETS), "the decider reads it in each class that listed it by a member row")

    def test_each_constant_stands_in_the_same_classes_and_views_as_root_authority(self):
        text = world()["text"]
        want = sorted(ln.replace("root-authority", "@") for ln in ROOT_AUTHORITY_LINES + sight_lines(text, "root-authority"))
        for name in sorted(set(n for _k, n in rar.Pack().constant_objects().values())):
            got = sorted(ln.replace(name, "@") for ln in text.split("\n") if ln.split("\t")[1:2] == [name] or ln.split("\t")[3:4] == [name])
            self.assertEqual(got, want, name)
            self.assertEqual(meets_read(text, name), list(ROOT_AUTHORITY_MEETS), name)
            self.assertNotIn("case fixture", "\n".join(lines_naming(text, name)), "a constant is a real word of the pack, never a case fixture")

    def test_the_things_are_members_of_their_kind_and_of_every_view(self):
        model = world()["model"]
        for op, (kind, name) in model.constants.items():
            self.assertIn(name, model.members[kind], op)
            self.assertIn(name, model.object_things)
            for v, mem in model.view_members.items():
                self.assertIn(name, mem, "%s lies in the view %s as root-authority does" % (name, v))
        self.assertEqual(sorted(model.constants), sorted(FOUR))

    def test_the_kept_table_gains_only_the_new_things_and_their_member_lines(self):
        text = world()["text"]
        added = [ln for ln in text.split("\n") if any(("\t%s\t" % n in ln or ln.endswith("\t" + n)) for n in ("system:clock", "system:succession"))]
        root = [ln for ln in text.split("\n") if any(("\troot-authority\t" in ln, ln.endswith("\troot-authority")))]
        self.assertTrue(root, "root-authority stands in the kept table")
        self.assertEqual(len(added), 2 * len(root), "two things, each with exactly the lines root-authority has (its thing rows, its classes and views)")
        for kind in ("thing\t", "member\t"):
            self.assertEqual(len([ln for ln in added if ln.startswith(kind)]), 2 * len([ln for ln in root if ln.startswith(kind)]), kind)
        self.assertEqual([ln for ln in text.split("\n") if ln.startswith(("rule\t", "scope\t")) and ("system:clock" in ln or "system:succession" in ln)], [], "the kept table writes no rule over them")


def cases_mended_by_another_part():
    """-> the ids of the generated cases that the kept table's later rows turn red until PART GC-1 (the generator's own cases) mends them, read from the table and never typed: the G1 cases of a grant the table's NARROW rows leave out, and the G17 case of each rule the table lays over an 'inside' class (a draft of a setting inside its bounds). Everything else must answer green."""
    rows = rar.law_table_rows()
    left_out = set(x for r in rows if r["row"] == rar.ROW_NARROW for x in rar._cells(r["narrows"]))
    inside = set(r["name"] for r in rows if r["row"] == rar.ROW_CLASS and r["members"].partition(":")[0] == "inside")
    return set("G1." + g[len("GRANT/"):].replace("/", ".") for g in left_out if g.startswith("GRANT/")) | set("G17." + r["name"] for r in rows if r["row"] == rar.ROW_RULE and r["object"] in inside)


class TestEveryGeneratedCaseOfSuchAnOperationAsksTheConstant(unittest.TestCase):
    def asks(self, cases, op):
        return [c for c in cases if c.point.get("operation") == op and c.group == "generated" and re.match(r"G(1|2|3|6|7|10|11|12)\.%s\." % re.escape(op), c.id)]

    def test_each_case_of_the_four_operations_asks_the_constant_and_none_asks_the_fixture(self):
        w = world()
        for op, (kind, name) in w["model"].constants.items():
            mine = [c for c in self.asks(w["cases"], op) if c.id.startswith(("G1.", "G3.", "G6.", "G2."))]
            self.assertGreater(len(mine), 0, op)
            for c in mine:
                self.assertEqual(c.point["object"], name, c.id)
            self.assertNotIn("%s-a" % kind, [c.point["object"] for c in mine], op)
        handover = [c for c in w["cases"] if c.id == "G1.HANDOVER.owner"][0]
        self.assertEqual(handover.point["object"], "root-authority", "HANDOVER's case asks it with no typed line")

    def test_the_cases_of_the_four_operations_answer_as_the_text_gives_over_the_kept_table(self):
        w = world()
        ids = set(c.id for op in FOUR for c in self.asks(w["cases"], op))
        mine = [c for c in w["cases"] if c.id in ids]
        _rows, red, holes = rar.run_cases(w["record"], mine)
        self.assertEqual((red, holes), ([], []))
        w = world(kinds=KINDS_OF_THE_WHOLE_KEPT_LAW)          # the property: every generated case answers over the kept law as it stands (the views and grants as well as the listed things), not over the listed things alone
        _rows, red, holes = rar.run_cases(w["record"], w["cases"])
        self.assertEqual(holes, [])
        self.assertLessEqual(set(red), set(HELD_RED) | cases_mended_by_another_part(), "every generated case answers as the written text gives, but the one held red and the cases the table's later rows turn red until PART GC-1 mends them")
        self.assertNotIn("G17.L21/HANDOVER", red, "PART GC-1 mended the held case: it reads green")

    def test_the_cases_answer_over_the_scratch_table_of_edit_1a_the_four_cases_of_mgr_included(self):
        w = world("1a", KINDS_READ + (rar.ROW_CLASS,))          # AWIG-SW6E PART 4 SITTING 2d (mtr :13531 pins; mtr :13519 (1)): RE-CUT, named old to new: was world("1a") (the LISTED rows alone). The decide-rule region names ONE class, DRAFTS.decidable, a class that the law table's CLASS rows tell (the things of the kind record, less the duty drafts): a world that reads no CLASS row lays the region's class with no member, so the decision of a restated rule (G17.L21/REVOKE-SUCCESSION, G17.L21/HANDOVER) read REFUSE L4. The property is kept: the four cases answer as the restated rows give, no held red
        ids = ["G1.REVOKE-SUCCESSION.owner", "G17.L21/REVOKE-SUCCESSION", "G1.HANDOVER.owner", "G17.L21/HANDOVER"]
        mine = [c for c in w["cases"] if c.id in ids]
        self.assertEqual(sorted(c.id for c in mine), sorted(ids))
        _rows, red, holes = rar.run_cases(w["record"], mine)
        self.assertEqual((red, holes), (HELD_RED, []), "the four cases of mgr answer as the restated rows give, but the one held red")
        w = world("1a", KINDS_OF_THE_WHOLE_KEPT_LAW)          # the property: the two restated rows beside the kept law as it stands
        _rows, red, holes = rar.run_cases(w["record"], w["cases"])
        self.assertEqual(holes, [])
        self.assertLessEqual(set(red), set(HELD_RED) | cases_mended_by_another_part(), "no generated case is red over the two restated rows but the one held red and the cases the table's later rows turn red until PART GC-1 mends them")
        self.assertNotEqual(w["text"], world(kinds=KINDS_OF_THE_WHOLE_KEPT_LAW)["text"])

    def test_the_fixture_of_the_kind_is_refused_under_the_restated_row_and_the_constant_allowed(self):
        rec = world("1a")["record"]
        for op, const in (("REVOKE-SUCCESSION", "system:succession"), ("HANDOVER", "root-authority")):
            tgt = const          # every one of the four: the target is the object (HANDOVER's too, R14)
            ok = rec.decide({"actor": "owner", "operation": op, "object": const, "target": tgt})
            self.assertEqual((ok["verdict"], ok["cite"]), (rar.ALLOW, "L21/%s" % op), op)
            no = rec.decide({"actor": "owner", "operation": op, "object": "system-a", "target": tgt})
            self.assertEqual(no["verdict"], rar.REFUSE, "%s asked on the fixture: the row's meant effect" % op)

    def test_plant_a_generated_case_that_asks_the_fixture_is_found(self):
        w = world()
        model = w["model"]
        saved = dict(model.constants)
        model.constants.clear()          # the generator no longer names the constants: base_point asks the fixture of the kind, as before PART LT-C
        try:
            cases = rar.generated_cases(model)
        finally:
            model.constants.update(saved)
        for op in ("TICK", "ACCEPT-SUCCESSION", "REVOKE-SUCCESSION"):
            asked = [c.point["object"] for c in cases if c.id.startswith("G1.%s." % op)]
            self.assertIn("system-a", asked, "the plant asks the fixture")
        planted = [c for c in cases if c.id == "G1.REVOKE-SUCCESSION.owner"][0]
        real = [c for c in w["cases"] if c.id == "G1.REVOKE-SUCCESSION.owner"][0]
        self.assertNotEqual(planted.point["object"], real.point["object"])
        self.assertEqual(real.point["object"], "system:succession")
        rec = world("1a")["record"]
        self.assertEqual(rec.decide(dict(planted.point))["verdict"], rar.REFUSE, "over the restated row the fixture's case turns red: the case the plan's A1 (ii) removes")
        self.assertEqual(rec.decide(dict(real.point))["verdict"], rar.ALLOW)


class TestTheScenarioRunGivesTheObjectItsDefinitionDerives(unittest.TestCase):
    MAP = ("row_kind\tscenario\tcell\tmaps_to\tclass_or_status\tborn\tnote\n"
           "act\tL99\t1\tactor=owner;op=HANDOVER;object=L99.the-owner-s-regions-actor-set;target=L99.human-h2;situation=inside\tMAPPED\t-\tc\n"
           "act\tL99\t2\tactor=owner;op=REVOKE-SUCCESSION;object=L99.the-designation;target=L99.office;situation=inside\tMAPPED\t-\tc\n"
           "act\tL99\t3\tactor=SYSTEM;op=WRITE-ACTIVITY;object=L99.some-activity;target=record;situation=inside\tMAPPED\t-\tc\n")

    def test_the_constants_are_the_comparison_tools_reading_of_each_definition(self):
        got = sc.constant_objects()
        self.assertEqual(got, FOUR)
        C._load()
        for op, obj in got.items():
            self.assertEqual(C.draft_things(op, {})[0], obj, "the tool's own call over no input gives it")
        self.assertEqual(sorted(got), sorted(rar.Pack().constant_objects()), "the operations are the generator's one list")

    def test_an_act_of_such_an_operation_gets_the_derived_object_and_another_keeps_the_maps_thing(self):
        record = sc.scratch_record()
        m = sc.overlay(self.MAP)
        c = sc.constant_objects()
        status, act = sc.act_from_map(m, "L99", "1", record, "OPEN", (), c)
        self.assertEqual((status, act["operation"], act["object"], act["target"]), ("MAPPED", "HANDOVER", "system:root-authority", "L99.human-h2"), "the target stays the map's")
        status, act = sc.act_from_map(m, "L99", "2", record, "OPEN", (), c)
        self.assertEqual(act["object"], "system:succession")
        status, act = sc.act_from_map(m, "L99", "3", record, "OPEN", (), c)
        self.assertEqual(act["object"], "L99.some-activity", "an operation with no constant object keeps the map's thing")
        status, act = sc.act_from_map(m, "L99", "1", record, "OPEN")
        self.assertEqual(act["object"], "L99.the-owner-s-regions-actor-set", "with no constants given, as before: the control of the plant below")

    def test_the_object_is_written_as_the_records_table_spells_it(self):
        class T(object):
            births = {"root-authority": 1, "system:clock": 2, "clock": 3, "system:succession": 4, "succession": 5}
        self.assertEqual(sc.spelled_in(T, "system:root-authority"), "root-authority", "the copy writes a held thing without its kind prefix")
        self.assertEqual(sc.spelled_in(T, "system:clock"), "system:clock", "where two things share the bare spelling the prefix stays")
        self.assertEqual(sc.spelled_in(T, "system:succession"), "system:succession")
        self.assertEqual(sc.spelled_in(T, "path-a"), "path-a")
        self.assertEqual(sc.spelled_in(T, "system:unheld"), "system:unheld", "a name the table holds in no spelling is left as given: the decider refuses it by name")

    def test_the_target_is_the_derived_object_where_the_definition_names_no_target_input_and_the_successors_class_keeps_the_maps(self):
        t = sc.constant_targets()
        self.assertEqual(t, dict((op, FOUR[op]) for op in FOUR), "every operation whose definition names no input has its object as its target, HANDOVER's included (R14)")
        self.assertEqual(sorted(rar.Pack().constant_target_ops()), sorted(t))
        for op in rar.SUCCESSOR_TARGET_OPS:
            self.assertNotIn(op, t, "an operation whose target is a successor keeps the map's target, never the object")
        record = sc.scratch_record()
        m = sc.overlay(self.MAP + "act\tL99\t4\tactor=owner;op=DESIGNATE-SUCCESSOR;object=L99.the-designation;target=L99.human-h2;situation=inside\tMAPPED\t-\tc\n")
        c = sc.constant_objects()
        act = sc.act_from_map(m, "L99", "2", record, "OPEN", (), c, t)[1]
        self.assertEqual((act["object"], act["target"]), ("system:succession", "system:succession"))
        act = sc.act_from_map(m, "L99", "1", record, "OPEN", (), c, t)[1]
        self.assertEqual((act["object"], act["target"]), ("system:root-authority", "system:root-authority"), "HANDOVER's target is its object")
        act = sc.act_from_map(m, "L99", "4", record, "OPEN", (), c, t)[1]
        self.assertEqual(act["target"], "L99.human-h2", "the successor class keeps the map's successor: a successor is the fold's, not the act's target")
        act = sc.act_from_map(m, "L99", "2", record, "OPEN", (), c, {})[1]
        self.assertEqual(act["target"], "L99.office", "the plant: no targets followed, the map's target stays")
        act = sc.act_from_map(m, "L99", "1", record, "OPEN", (), c, {})[1]
        self.assertEqual(act["target"], "L99.human-h2", "the plant for HANDOVER: no targets followed, the map's target stays")

    def test_plant_an_act_given_the_maps_object_is_found(self):
        record = sc.scratch_record()
        m = sc.overlay(self.MAP)
        c = sc.constant_objects()
        derived = sc.act_from_map(m, "L99", "1", record, "OPEN", (), c)[1]["object"]
        mapped = sc.act_from_map(m, "L99", "1", record, "OPEN", (), {})[1]["object"]          # the plant: the constants not followed
        self.assertNotEqual(derived, mapped)
        self.assertEqual(derived, FOUR["HANDOVER"])

    def test_the_run_over_a_copy_follows_the_constants_and_the_side_files_own_run_does_not(self):
        src = read(SCEN_PATH)
        body = src[src.index("def run_mapped("):src.index("def own_rows(")]
        self.assertIn("constants, targets = (constant_objects(), constant_targets()) if copy is not None else (None, None)", body)
        self.assertIn("scn_facts.get(scn, ()), constants, targets)", body)

    def test_the_scenario_tool_holds_no_second_reading_of_a_definition(self):
        src = read(SCEN_PATH)
        self.assertEqual(second_reading(src), [], "the object of a definition is the comparison tool's own reading, called")
        self.assertIn("cmp.draft_things(op, {})", src)
        self.assertIn("cmp.rs.Pack().constant_objects()", src)

    def test_plant_a_second_reading_beside_the_comparison_tool_is_found(self):
        src = read(SCEN_PATH)
        planted = src.replace("            obj, target, why = cmp.draft_things(op, {})", "            obj, target, why = cmp.defs[op][\"object_derive\"][\"tpl\"], 1, \"\"", 1)
        self.assertNotEqual(planted, src)
        self.assertNotEqual(second_reading(planted), [], "a template read in this file is found")
        self.assertNotIn("cmp.draft_things(op, {})", planted)
        planted2 = src + "\n    o = d[\"object_derive\"][\"tpl\"].format(**params)\n"
        self.assertNotEqual(second_reading(planted2), [])


class TestTheCopySpellsAPrefixOnlyWhereTheBareSpellingIsAnotherBirth(unittest.TestCase):
    """[M1] (1): born_in_candidate.prefix_kept / _spelled, computed from the copy: 'system:clock' beside 'clock' (one other birth, the same act) keeps its prefix; 'op:key-bind' beside a thing of another act, and 'space:root' beside two births of 'root', are spelled as before."""
    NAMES = [("z.1", "CREATE-INFO"), ("z.2", "CREATE-OP"), ("z.3", "system:clock"), ("z.4", "clock"), ("z.5", "op:key-bind"), ("z.6", "key-bind"), ("z.7", "space:root"), ("z.8", "root"), ("z.9", "root"), ("z.a", "system:root-authority")]

    def copy(self, names):
        acts = {"z.3": "z.1", "z.4": "z.1", "z.5": "z.2", "z.6": "z.1", "z.7": "z.1", "z.8": "z.1", "z.9": "z.1", "z.a": "z.1"}
        lines = []
        for k in range(1, 11):
            ident = [i for i, _n in names if bic.lf.parse_id(i) == k]
            lines.append("z.0 %s %s _ z.0 t t t\n" % (acts.get(ident[0], "z.1") if ident else "z.1", ident[0] if ident else "z.0"))
        return lines, names

    def test_only_the_name_with_one_other_birth_of_its_own_act_keeps_its_prefix(self):
        keep = bic.prefix_kept(*self.copy(self.NAMES))
        self.assertEqual(keep, {"system:clock"})
        self.assertEqual(bic._spelled("system:clock", keep), "system:clock")
        self.assertEqual(bic._spelled("system:root-authority", keep), "root-authority", "no other birth of the bare word: dropped, as before")
        self.assertEqual(bic._spelled("op:key-bind", keep), "key-bind", "a birth of another act: as before")
        self.assertEqual(bic._spelled("space:root", keep), "root", "the bare word held twice: the chain's own rule, as before")
        self.assertEqual(bic._spelled("system:clock"), "clock", "with no copy given the prefix is dropped, as before")

    def test_plant_a_prefix_dropped_for_every_collision_or_typed_for_two_names_is_found(self):
        keep = bic.prefix_kept(*self.copy(self.NAMES))
        everyone = set(n for _i, n in self.NAMES if n.partition(":")[2] and n.partition(":")[2] in set(m for _j, m in self.NAMES))
        self.assertNotEqual(everyone, keep, "a rule that keeps every collision also moves op:key-bind and space:root")
        self.assertIn("op:key-bind", everyone)
        src = read(os.path.join(REPO, "tools", "constitution", "born_in_candidate.py"))
        body = src[src.index("def prefix_kept("):src.index("def _spelled(")].split('"""')[2]
        self.assertNotRegex(body, r"[\"']system:(clock|succession)[\"']", "no name typed in the rule")


if __name__ == "__main__":
    unittest.main()
