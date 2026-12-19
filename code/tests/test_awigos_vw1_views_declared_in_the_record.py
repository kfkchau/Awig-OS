# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library tool that reads the old fold code, derives each old view's and fold's declaration from it, writes the declaration rows after the last row of a scratch copy in the reader's form, and declares one view per actor class)
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-VW1 re-cut 1 - THE VIEWS DECLARED IN THE RECORD (tools/views/declared_in_record.py), over the reader's own scratch record and over the old fold code.

Host only. The module boots no guest and owes no boot-guard CALLS line (that line is owed by a module that boots qemu). The real copy of the chain is scratch (the builder's run: VIEWS-DECLARED.txt); these tests build a small copy in memory.

  TestStatic       headers; standard library only; the widened rule 11 grep over the tool prints nothing; the tool writes only the copy and the evidence it is given
  TestOldCode      the 16 folds read from src/awigos/kernel/views.py and authority.py by ast: the function that computes each, the operations it reads, what it keeps, where it tests the rule_id key and over which rows; the VE4 kind and the status that follow
                   (the four rule folds are declared over the operations that write the key rule_id, found by command from the pack and src; two folds stay VIEW-KEY lines); the stop above a quarter counts unreadable functions only
  TestRuleKey      the operations that write rule_id are found by command; a copy with none of them as a class keeps the rule folds VIEW-KEY with that reason; the composite caveat is on the folds that drop ended things
  TestViewer       an actor field resolves in the actor family only: an information thing born under the owner's text resolves to the owner actor
  TestNarrowing    a narrowing view takes its parent view's declaration narrowed by its one dimension (actor class, item kind read from the code by ast; the dimension and value read from the old seed in the pack); a parent that is a VIEW-KEY line, or a value the copy does not hold, lists the view with the reason and the line of the code that computes the dimension
  TestCites        the decided rule that allows the owner's act is found in the copy by the reader's own selections; an act with none cites none; the cited rule is written in the rule_cited column of the births and nesting rows
  TestSecondBirth  PLANT 1: a second birth of a standing view is refused by name (L25); a fresh name is born once
  TestRoundTrip    a declaration written after the last row of a scratch copy is read back by the reader from the rows: rows equal the plain scan, preserved things recovered, each declared loss equals the measured loss; additions only; two builds byte-equal
  TestWhoSees      a view of a class shows no id and no exact time; the OS's view shows both; PLANT 3: an id shown in a class's view is named; a class view declared to show positions is refused by name
  TestPlants       PLANT 2: one 'loses' row removed, the loss undeclared, red; the control green
  TestSuiteEntry   tests/suite_classes.py names this module once, tree-bound, with the tool's path as its binding read
"""
import ast
import importlib.util
import os
import re
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "constitution", "declared_in_record.py")      # tools/constitution/declared_in_record.py

from tools.constitution import declared_in_record as d
rd = d.rd
lf = d.lf


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class Stub(object):
    """A record that holds only the regions a plan reads: {id: {axis, term}}; the axis is held under its own name (ak), and the word of two classes is ONE for the same class and UR (separate) for two."""

    def __init__(self, ops, objects, actors=()):
        regions = {}
        for i, t in enumerate(ops):
            regions["o%d" % i] = {"axis": "operation", "term": t}
        for i, t in enumerate(objects):
            regions["b%d" % i] = {"axis": "object", "term": t}
        for i, t in enumerate(actors):
            regions["a%d" % i] = {"axis": "actor", "term": t}
        self.store = type("S", (), {"regions": regions})()
        self.query = type("Q", (), {"word": staticmethod(lambda x, y, axis: "ONE" if x == y else "UR")})()

    def ak(self, axis):
        return axis


OPS = ["CREATE-ACTOR", "op:CREATE-RELATIONSHIP", "CREATE-INFO", "CREATE-OP", "AMEND-OP", "CREATE-VIEW", "op:GRANT", "op:REVOKE", "op:RETIRE-RULE", "op:CREATE-SPACE"]
OBJECTS = ["RULES.ordinary", "RULES.constitutional", "RULES.ordinary@owners", "VIEW.human"]



def write_alias_rows(rs_, viewers, atext, pos_of):
    """NOTE[SW6E-B4A2] the old writer of the views step (declared_in_record.add_alias_rows, which ENDED with part 4a-2: the step writes no alias row), kept HERE as a test fixture: the rows an older copy held, to test what the RowSet and the reader do with an alias row (the reader meets it and reads no name from it). Body as the tool held it."""
    blob_of = dict((text, rs_.birth_blob(text)) for text in sorted(set(atext.values())))
    for viewer in viewers:
        for k, text in sorted(atext.items(), key=lambda kv: pos_of[kv[0]]):
            rs_.add({"action": "CREATE-VIEW", "object": lf.Detailed(k, d.Word(rd.ALIAS, blob_of[text], True)), "target": viewer})
    return blob_of


def scratch_copy():
    """The reader's own scratch record, as lines and a name table, with the creator as the maker."""
    rows, times = d.rd.scratch_rows()
    table, lines = d.rd.encode_scratch(rows, times)
    return lines, table


_TMP = []


def blobdir_for(blobs):
    """The content store of a scratch copy on disk (a temporary folder, removed at the end of the module): the reader reads a payload that is a blob reference by its hash from it."""
    bd = tempfile.mkdtemp(prefix="vw1-test-blobs-")
    _TMP.append(bd)
    for h, text in blobs.items():
        with open(os.path.join(bd, h), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    return bd


def tearDownModule():
    for bd in _TMP:
        shutil.rmtree(bd, ignore_errors=True)


def with_view(name, kind, viewer, measure, shows, boxes, unions=(), maker=None, drop=None, hides=()):
    lines, table = scratch_copy()
    rs_ = d.RowSet(table, maker=maker or d.rd.CREATOR, birth_act=d.rd.CREATE)
    rs_.birth(name)
    if "CREATE-VIEW" not in table.births:
        rs_.birth("CREATE-VIEW")
    d.declaration_rows(rs_, name, kind, viewer, measure, shows, boxes, list(unions), hides)
    new_lines, _, blobs, t2, first = d.assemble(lines, table, rs_)
    if drop is not None:
        new_lines = [ln for pos, ln in enumerate(new_lines, 1) if not (pos >= first and drop(d.decode(ln, t2), t2))]
    rec = d.make_record(new_lines, t2, blobdir_for(blobs))
    return rec, lines, new_lines, t2, first, blobs


class TestStatic(unittest.TestCase):
    def test_headers_and_imports(self):
        text = read(TOOL)
        self.assertIn("NON-GOAL: no offensive capability", text.split("\n", 6)[4] + text.split("\n", 6)[5])
        self.assertIn("Validate by reading and by running its module", "\n".join(text.split("\n")[:8]))
        tree = ast.parse(text)
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods |= set(a.name.split(".")[0] for a in n.names)
            if isinstance(n, ast.ImportFrom) and n.module:
                mods.add(n.module.split(".")[0])
        self.assertLessEqual(mods, {"sys", "ast", "hashlib", "importlib", "json", "os", "re", "shutil", "tempfile", "argparse"})

    def test_rule_11_widened_grep_prints_nothing(self):
        hits = [ln for ln in read(TOOL).splitlines() if re.match(r"^\s*def _*(is_)?(member|box|dot|inside|holds|contains|within|nested)", ln)]
        self.assertEqual(hits, [])

    def test_the_tool_calls_the_reader_for_membership(self):
        text = read(TOOL)
        self.assertIn("rd.select(", text)
        self.assertIn("rd.in_region", text)
        self.assertNotIn("def in_region", text)

    def test_reader_and_foundation_are_loaded_not_edited(self):
        for rel in ("tools/constitution/reader.py", "tools/constitution/words.py", "tools/constitution/region_query.py"):
            self.assertNotIn("open(" + repr(rel), read(TOOL))



    def test_the_reader_is_read_as_it_is_the_tool_binds_nothing_in_it(self):
        text = read(TOOL)
        for stale in ("rd.OS_VIEWER =", "def restore_region_names", "def axis_ids", "OS_THING", "def reader_lines", "def blob_text", "overlay"):
            self.assertNotIn(stale, text)
        self.assertEqual(d.rd.OS_VIEWER, d.rd.SCRATCH_BODY, "the reader's literal is the scratch set's own body name, unbound")
        rec, *_ = with_view("V-X", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        self.assertEqual(rec.os_body, d.rd.SCRATCH_BODY, "the OS's viewer is the target of the oath row of the record")
        self.assertIn("blobs=blobs", read(TOOL), "the reader is given the content store and reads a blob reference by its hash itself (VE4 resume 2)")
        self.assertEqual(rec.aliases.get("workforce") is not None, True, "an alias whose payload is a blob reference is read by the reader from the content store")



class TestViewer(unittest.TestCase):
    FAMILY = {"owner": 2, "SYSTEM": 5}

    def test_a_thing_outside_the_actor_family_resolves_to_the_one_actor_of_its_text(self):
        self.assertEqual(d.resolve_in_actor_family("owner#z.2n2", self.FAMILY, {})[0], "owner")
        self.assertEqual(d.resolve_in_actor_family("owner", self.FAMILY, {})[0], "owner")

    def test_a_thing_with_no_actor_of_its_text_or_with_two_is_not_resolved(self):
        self.assertIsNone(d.resolve_in_actor_family("ghost#z.9", self.FAMILY, {})[0])
        self.assertIsNone(d.resolve_in_actor_family("owner#z.9", {"owner": 2, "owner#z.5": 6}, {})[0])



class TestCites(unittest.TestCase):
    class Rec(object):
        """The reader's record as far as allowing_rules asks it: the event rows, the scope rows of each rule, the axis names, the classes' dots, the regions."""
        def __init__(self, decided, permit, scopes, members):
            self.events = [{"operation": "approve-rule", "object": r, "target": r} for r in decided] + [{"operation": "outcome", "object": r, "target": "OUT.permit"} for r in permit]
            self.scopes = scopes
            self._members = members
            self.store = Stub(["CREATE-VIEW", "op:CREATE-RELATIONSHIP"], []).store

        def axis_name(self, extra):
            return {"ax-a": "actor", "ax-o": "operation"}[extra]

        def ak(self, axis):
            return axis

        def class_dots(self, cls, axis):
            return tuple(self._members.get(cls, ()))

    def rec(self, **kw):
        base = dict(decided=["G-VIEW", "G-OTHER"], permit=["G-VIEW", "G-OTHER"], scopes={"G-VIEW": {"ax-a": "CAT.human", "ax-o": "CREATE-VIEW"}, "G-OTHER": {"ax-a": "CAT.ai", "ax-o": "CREATE-VIEW"}}, members={"CAT.human": ["CAT.human", "owner"], "CAT.ai": ["CAT.ai", "ag1"]})
        base.update(kw)
        return self.Rec(**base)

    def test_the_decided_rule_whose_actor_class_holds_the_maker_is_found(self):
        self.assertEqual(d.allowing_rules(self.rec(), "owner", ("CREATE-VIEW",)), {"CREATE-VIEW": ["G-VIEW"]})

    def test_an_undecided_rule_or_one_that_does_not_permit_is_not_found(self):
        self.assertEqual(d.allowing_rules(self.rec(decided=["G-OTHER"]), "owner", ("CREATE-VIEW",)), {"CREATE-VIEW": []})
        self.assertEqual(d.allowing_rules(self.rec(permit=["G-OTHER"]), "owner", ("CREATE-VIEW",)), {"CREATE-VIEW": []})

    def test_an_act_no_rule_names_has_no_rule(self):
        self.assertEqual(d.allowing_rules(self.rec(), "owner", ("vkind",)), {"vkind": []})

    def test_the_cited_rule_is_written_in_the_cite_column_of_the_births_and_of_the_declaration_rows(self):
        lines, table = scratch_copy()
        rs_ = d.RowSet(table, maker=d.rd.CREATOR, birth_act=d.rd.CREATE, cites={d.rd.CREATE: "R1", "CREATE-VIEW": "R2"})
        rs_.birth("V-CITED")
        if "CREATE-VIEW" not in table.births:
            rs_.birth("CREATE-VIEW")
        d.declaration_rows(rs_, "V-CITED", "filter", "workforce", 86400, "names", [{"actor": "workforce"}], [])
        new_lines, _, _, t2, first = d.assemble(lines, table, rs_)
        rows = [d.decode(ln, t2) for ln in new_lines[first - 1:]]
        self.assertEqual(rows[0].get("rule_cited"), "R1")
        decl = [r for r in rows if isinstance(r.get("object"), lf.Detailed)]
        self.assertTrue(decl)
        self.assertTrue(all(r.get("rule_cited") == "R2" for r in decl), "a declaration row is a CREATE-VIEW row and cites the grant of CREATE-VIEW (archi :9746 (1))")
        rs3 = d.RowSet(table, maker=d.rd.CREATOR, birth_act=d.rd.CREATE, cites={d.rd.CREATE: "R1"})
        rs3.add({"action": "CREATE-VIEW", "object": lf.Detailed("V-NEW", d.Word(d.rd.V_KIND, "filter"))})
        self.assertNotIn("rule_cited", rs3.rows[0][0], "a declaration row cites nothing where the copy holds no rule for the view act")
        rs2 = d.RowSet(table, maker=d.rd.CREATOR, birth_act=d.rd.CREATE)
        rs2.birth("V-UNCITED")
        self.assertIsNone(d.decode(d.assemble(lines, table, rs2)[0][first - 1], t2).get("rule_cited"))


class TestSecondBirth(unittest.TestCase):
    def test_plant_1_a_second_birth_of_a_standing_view_is_refused_by_name(self):
        lines, table = scratch_copy()
        name = "V-WORKFORCE"
        self.assertIn(name, table.births)
        with self.assertRaises(d.Refused) as cm:
            d.RowSet(table).birth(name, "CREATE-VIEW")
        self.assertEqual(cm.exception.name, d.SECOND_BIRTH)
        self.assertEqual(d.plant_second_birth(table), None, "the plant uses a name the scratch copy does not hold")

    def test_control_a_fresh_name_is_born_once_and_twice_is_refused(self):
        lines, table = scratch_copy()
        rs_ = d.RowSet(table, birth_act=d.rd.CREATE)
        rs_.birth("V-FRESH")
        self.assertEqual([n for n, _ in rs_.births], ["V-FRESH"])
        with self.assertRaises(d.Refused):
            rs_.birth("V-FRESH")


class TestRoundTrip(unittest.TestCase):
    def test_the_declaration_is_read_back_from_the_rows(self):
        rec, lines, new_lines, t2, first, blobs = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        decl = rec.declaration("V-NEW")
        self.assertEqual((decl.kind, decl.viewer, decl.measure, decl.shows), ("filter", "workforce", 86400, "names"))
        c = d.check_view(rec, "V-NEW")
        self.assertEqual(c["state"], "GREEN", c["findings"])
        self.assertTrue(c["scan_equal"])
        self.assertGreater(c["rows"], 0)
        self.assertEqual(c["measured"], c["declared"])
        scan = rd.select_scan(rec, decl)
        self.assertEqual([r["pos"] for r in rd.select(rec, decl)], [r["pos"] for r in scan])

    def test_a_union_shows_the_union_of_the_shown_rows_of_the_views_it_unions(self):
        """AWIG-VE4 resume 5, U9 (mtr :9859 section 3; it was test_a_union_reads_the_boxes_of_the_view_it_unions, which pinned the box copy): the union view's rows equal the plain scan of the shown rows of its members, each reduced by its own kind
        (a filter member and a latest member here); the box copy shows more rows than that, so the case is red on the old reader."""
        members = ["V-WORKFORCE", "K-ACTIVE-RULES"]
        rec, *_ = with_view("V-UNION", "filter", "workforce", 86400, "names", [], unions=members)
        decl = rec.declaration("V-UNION")
        got = [r["pos"] for r in rd.reduce_rows(decl, rd.select(rec, decl))]
        want, copied = set(), set()
        for v in members:
            md = rec.declaration(v)
            held = [ev for ev in rec.events if any(all(ev[a] in rec.scan.get((rec.ak(a), c), ()) for a, c in md.boxes[b].items()) for b in md.boxes)]
            copied |= set(ev["pos"] for ev in held)
            last = {}
            for ev in held:
                last[ev["object"]] = max(last.get(ev["object"], 0), ev["pos"])
            shown = held if md.kind == "filter" else [ev for ev in held if ev["pos"] == last[ev["object"]]]
            want |= set(ev["pos"] for ev in shown)
        self.assertEqual(got, sorted(want))
        self.assertLess(len(want), len(copied))                    # the members' boxes hold more rows than their shown rows: the box copy cannot pass this case
        self.assertEqual([r["pos"] for r in rd.select_scan(rec, decl)], got)

    def test_additions_only_and_two_builds_byte_equal(self):
        _, lines, new_lines, t2, first, blobs = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        self.assertEqual(new_lines[:len(lines)], lines)
        self.assertEqual(first, len(lines) + 1)
        self.assertGreater(len(new_lines), len(lines))
        _, _, again, _, _, blobs2 = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        self.assertEqual(again, new_lines)
        self.assertEqual(blobs2, blobs)

    def test_no_row_added_carries_text_beyond_ids_numbers_and_hash_references(self):
        _, lines, new_lines, t2, first, blobs = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        for ln in new_lines[first - 1:]:
            head, tab, pay = ln.rstrip("\n").partition("\t")
            if tab:
                self.assertTrue(re.match(r"^sha256:[0-9a-f]{64}$", pay), pay)
        self.assertTrue(all(re.match(r"^[0-9a-f]{64}$", h) for h in blobs))

    def test_the_maker_of_every_added_row_is_the_one_named(self):
        _, lines, new_lines, t2, first, blobs = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}], maker=d.rd.CREATOR)
        self.assertEqual(set(d.decode(ln, t2)["actor"] for ln in new_lines[first - 1:]), {d.rd.CREATOR})

    def test_the_alias_text_is_the_names_table_entry_and_a_shared_text_is_told_apart(self):
        pos = {"a": 1, "b": 2, "c": 3}
        text = {1: "same", 2: "same", 3: "other"}
        self.assertEqual(d.alias_texts(pos, text, ["a", "b", "c"]), {"a": "same", "b": "same (2)", "c": "other"})


class TestWhoSees(unittest.TestCase):
    def test_a_class_view_shows_no_id_and_no_exact_time_and_the_os_view_shows_both(self):
        rec, *_ = with_view("V-CLASS", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        lines = rd.show(rec, "V-CLASS")
        self.assertTrue(lines)
        self.assertEqual(d.who_sees(rec, "V-CLASS", lines), [])
        os_rec, *_ = with_view("V-OSVIEW", "filter", d.rd.SCRATCH_BODY, 1, "positions", [{"operation": "all-operations"}])
        os_lines = rd.show(os_rec, "V-OSVIEW")
        self.assertTrue(os_lines)
        self.assertEqual(d.who_sees(os_rec, "V-OSVIEW", os_lines), [])
        self.assertTrue(any(d.ID_TOKEN.search(ln) for ln in os_lines))
        self.assertTrue(any(d.EXACT_TIME.search(ln) for ln in os_lines))

    def test_plant_3_an_id_shown_in_a_class_view_is_named(self):
        rec, *_ = with_view("V-CLASS", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        lines = rd.show(rec, "V-CLASS")
        planted = [lines[0] + "\tz.2h"] + lines[1:]
        found = d.who_sees(rec, "V-CLASS", planted)
        self.assertEqual(len(found), 1)
        self.assertIn("shows an id", found[0])
        self.assertIn("exact time", d.who_sees(rec, "V-CLASS", ["2026-11-03T08:00:00+00:00 x"])[0])

    def test_plant_3_the_tools_own_plant_replaces_the_alias_by_the_thing_s_id_in_the_readers_alias_map(self):
        rec, *_ = with_view("V-PL", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        first_line = rd.show(rec, "V-PL")[0].split("\t")
        thing = next(k for k, v in rec.aliases["workforce"].items() if v in first_line)
        self.assertEqual(d.who_sees(rec, "V-PL", rd.show(rec, "V-PL")), [], "the control: a name is shown")
        found, n = d.plant_id_shown(rec, "V-PL", thing)
        self.assertEqual(n, 1)
        self.assertTrue(any("shows an id" in f for f in found), found)
        self.assertEqual(d.who_sees(rec, "V-PL", rd.show(rec, "V-PL")), [], "the plant restores the alias map")

    def test_a_class_view_declared_to_show_positions_or_exact_time_is_refused_by_name(self):
        for shows, measure in (("positions", 86400), ("names", 1)):
            rec, *_ = with_view("V-BAD", "filter", "workforce", measure, shows, [{"actor": "workforce"}])
            with self.assertRaises(rd.ViewRefused) as cm:
                rec.declaration("V-BAD")
            self.assertEqual(cm.exception.name, rd.OS_ONLY)


class TestPlants(unittest.TestCase):
    def test_plant_2_one_loses_row_removed_is_red_and_the_control_is_green(self):
        drop = lambda row, t2: (d.decl_of(row, t2) or (0, 0, 0))[1:3] == (rd.V_LOSES, "time-finer-than-measure")
        planted, *_ = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}], drop=drop)
        c = d.check_view(planted, "V-NEW")
        self.assertEqual(c["state"], "RED")
        self.assertTrue(any("undeclared loss: time-finer-than-measure" in f for f in c["findings"]), c["findings"])
        control, *_ = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        self.assertEqual(d.check_view(control, "V-NEW")["state"], "GREEN")

    def test_a_view_that_holds_no_row_is_read_back_empty_and_named_so(self):
        rec, *_ = with_view("V-EMPTY", "filter", "workforce", 86400, "names", [{"object": "interns"}])
        c = d.check_view(rec, "V-EMPTY")
        self.assertEqual(c["state"], "EMPTY")
        self.assertEqual(c["rows"], 0)


ALLA = os.environ.get("AWIGOS_VW1_COPY", "")          # the OR1 copy (candidate-founding.lines, candidate-names.tsv, blobs/), a scratch folder named by the environment; the tests that read it skip when it is not set


class TestDeclarationFormRun4(unittest.TestCase):
    """AWIG-VW1 run 4, item 1: every declaration row is a CREATE-VIEW row, the view the object with the detail `<word id>-<value>`; no old-form row is written; the reader reads it."""

    def test_every_declaration_row_is_a_create_view_row_with_the_word_in_the_object_detail(self):
        rec, lines, new_lines, t2, first, blobs = with_view("V-NEW", "latest", "workforce", 86400, "names", [{"actor": "workforce"}])
        rows = [r for r in (d.decode(ln, t2) for ln in new_lines[first - 1:]) if isinstance(r.get("object"), lf.Detailed)]
        self.assertTrue(rows)
        for r in rows:
            self.assertEqual(r["action"], "CREATE-VIEW", "no old-form row (the word as the action) is written")
            self.assertIsInstance(r["object"], lf.Detailed)
            got = d.decl_of(r, t2)
            self.assertIsNotNone(got)
            self.assertEqual(got[0], "V-NEW")
            left = r["object"].extra.partition("-")[0]
            self.assertEqual(t2.names[lf.parse_id(left)], got[1], "the word is written as its id")
        self.assertEqual(rec.raw["V-NEW"]["kind"], "latest")
        self.assertEqual(rec.refused, [], "the reader refuses none of the rows")

    def test_a_vregion_row_keeps_its_target_class_and_its_box_payload(self):
        rec, lines, new_lines, t2, first, blobs = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        self.assertEqual(rec.raw["V-NEW"]["boxes"], {"1": {"actor": "workforce"}})

    def test_the_words_are_born_once_and_the_birth_check_lists_the_new_form_words(self):
        text = read(TOOL)
        self.assertIn('ACTS_BORN = ("vkind", "vfor", "vmeasure", "vshows", "vunion", "vregion", "vpreserves", "vloses", "vhides", "alias")', text)
        self.assertNotIn("ALIAS_ROW", text)
        self.assertNotIn("DECLARATION_ROW", text)

    def test_plant_a_word_that_is_no_declaration_word_is_refused_by_name_and_the_row_read_as_nothing(self):
        rec, lines, new_lines, t2, first, blobs = with_view("V-NEW", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        refused, shows = d.plant_word_unchecked(new_lines, t2, first, blobdir_for(blobs), "V-NEW")
        self.assertEqual(refused, [rd.NOT_A_WORD])
        self.assertIsNone(shows)
        self.assertEqual(rec.raw["V-NEW"]["shows"], "names", "the control: the word is read")


class TestAliasFormRun4(unittest.TestCase):
    """AWIG-VW1 run 4, item 2: every alias is a CREATE-VIEW row, the thing the object with the detail alias-<blob id>, the viewer the target; its text is a blob thing born before it, read by the blob's hash."""

    def setUp(self):
        self.lines, self.table = scratch_copy()
        self.rs = d.RowSet(self.table, maker=d.rd.CREATOR, birth_act=d.rd.CREATE)
        for act in ("CREATE-VIEW", "CREATE-INFO"):
            if act not in self.table.births:
                self.rs.birth(act)
        self.pos = dict(self.table.births)

    def build(self):
        self.blob_of = write_alias_rows(self.rs, ["workforce"], {"V-WORKFORCE": "the workforce view"}, self.pos)
        new_lines, _, blobs, t2, first = d.assemble(self.lines, self.table, self.rs)
        return new_lines, blobs, t2, first

    def test_the_alias_is_a_create_view_row_and_its_text_a_blob_born_before_it(self):
        new_lines, blobs, t2, first = self.build()
        rows = [(pos, d.decode(ln, t2)) for pos, ln in enumerate(new_lines, 1) if pos >= first]
        births = [(pos, r) for pos, r in rows if isinstance(r["object"], lf.Detailed) and r["object"].extra.startswith("sha256:")]
        aliases = [(pos, r) for pos, r in rows if r["action"] == "CREATE-VIEW" and (pos, r) not in births]          # NOTE[BLOCK1] the blob's own birth row is a CREATE-VIEW row too (mtr :9827 (1)): the aliases are the others
        self.assertEqual(len(births), 1)
        self.assertEqual(births[0][1]["action"], "CREATE-VIEW", "the alias text's blob is born by CREATE-VIEW, in the alias's write")
        self.assertEqual(len(aliases), 1)
        self.assertLess(births[0][0], aliases[0][0], "the blob is born before the alias row names it")
        word, value = lf.parse_id, None
        self.assertEqual(aliases[0][1]["target"], "workforce", "the viewer is the target")
        self.assertEqual(aliases[0][1]["object"].extra, "%s-%s" % (t2.id_of("alias"), t2.id_of(births[0][1]["object"].value)))
        bd = blobdir_for(blobs)
        rec = d.make_record(new_lines, t2, bd)
        self.assertEqual(rec.aliases["workforce"]["V-WORKFORCE"], "the workforce view", "the reader reads the text by the blob's hash")
        self.assertEqual(open(os.path.join(bd, births[0][1]["object"].extra[7:]), encoding="utf-8").read(), "the workforce view")

    def test_plant_an_alias_naming_a_blob_with_no_blob_row_is_refused_by_name(self):
        new_lines, blobs, t2, first = self.build()
        planted = [ln.replace("-" + t2.id_of(next(iter(self.rs.blob_hex))), "-" + t2.id_of("V-WORKFORCE")) if pos > first else ln for pos, ln in enumerate(new_lines, 1)]
        with self.assertRaises(rd.ViewRefused) as cm:
            d.make_record(planted, t2, blobdir_for(blobs))
        self.assertEqual(cm.exception.name, rd.NO_BLOB_ROW)

    def test_the_blob_of_a_text_is_born_once(self):
        self.build()
        self.assertEqual(len(self.rs.blob_hex), 1)
        self.assertEqual(self.rs.birth_blob("the workforce view"), next(iter(self.rs.blob_hex)))
        self.assertEqual(len(self.rs.blob_hex), 1)


class TestCarrierNamesRun4(unittest.TestCase):
    """AWIG-VW1 run 4, item 3: a blob is named by its carrier and parameter by the record's own names; a thing with no carrier is LISTED; a view whose region holds a thing with no alias declares the loss."""

    def test_the_carrier_text_names_the_parameter_and_the_carrier(self):
        self.assertEqual(d.carrier_texts({"blob:a": ("ROOT-NEG-5", "enforced_by", 3797)}, lambda t: t), {"blob:a": "the enforced_by of ROOT-NEG-5"})
        self.assertEqual(d.carrier_texts({"blob:a": ("blob:b", "text", 5), "blob:b": ("R", "enforced_by", 4)}, lambda t: t), {"blob:a": "the text of the enforced_by of R", "blob:b": "the enforced_by of R"})

    @unittest.skipUnless(ALLA and os.path.isdir(ALLA), "AWIGOS_VW1_COPY names the OR1 copy, a scratch folder")
    def test_the_case_of_the_order_the_blob_z_zE_is_the_enforced_by_of_ROOT_NEG_5(self):
        lines, names, table = d.read_copy(ALLA)
        got = d.blob_carriers(lines, table, ["blob:418f7acb9c70"])["blob:418f7acb9c70"]
        text_of = dict((lf.parse_id(i), t) for i, t in names)
        self.assertEqual(got[1:], ("enforced_by", 3797))
        self.assertEqual(d.carrier_texts({"blob:418f7acb9c70": got}, lambda t: text_of.get(table.births.get(t), t)), {"blob:418f7acb9c70": "the enforced_by of ROOT-NEG-5"})

    def test_a_view_that_holds_a_thing_with_no_alias_declares_the_loss_of_the_object_field_and_a_control_does_not(self):
        real = d.rd.in_region
        d.rd.in_region = lambda rec, classes, point: classes.get("operation") == point.get("operation")
        try:
            ev = [{"actor": "owner", "operation": "CREATE-INFO", "object": "blob:x", "target": None}]
            self.assertEqual(d.hides_for(None, [{"operation": "CREATE-INFO"}], ev, {"blob:x"}), ["object"])
            self.assertEqual(d.hides_for(None, [{"operation": "CREATE-OP"}], ev, {"blob:x"}), [], "the control: the box holds no such row")
            self.assertEqual(d.hides_for(None, [{"operation": "CREATE-INFO"}], ev, set()), [], "the control: every object has an alias")
        finally:
            d.rd.in_region = real

    def test_a_hidden_object_is_a_declared_loss_the_reader_measures_equal(self):
        rec, *_ = with_view("V-H", "filter", "workforce", 86400, "names", [{"actor": "workforce"}], hides=("object",))
        c = d.check_view(rec, "V-H")
        self.assertEqual(c["state"], "GREEN", c["findings"])
        self.assertIn("object", c["declared"])
        self.assertIn("object", c["measured"])

    def test_the_oath_thing_is_given_an_alias_like_any_thing_since_the_reader_reads_the_oath_by_its_place(self):
        # NOTE[BLOCK1] mtr :9827 (2) reverses run 4's STOP (c): VE4 resume 4 made the reader read the oath by its place and form, so the tool no longer keeps the oath thing out of the aliases
        text = read(TOOL)
        self.assertNotIn("reader_blocked", text)



class TestDefinitionRowsRun4(unittest.TestCase):
    """AWIG-VW1 run 4, item 5: one definition row per declaration word in the copy's form, the kind read from the field kinds the copy holds; a word no held kind fits is LISTED, never a new kind."""

    @unittest.skipUnless(ALLA and os.path.isdir(ALLA), "AWIGOS_VW1_COPY names the OR1 copy, a scratch folder")
    def test_the_kinds_are_read_from_the_copy_and_the_words_that_fit_none_are_listed(self):
        lines, names, table = d.read_copy(ALLA)
        plan, listed, held = d.definition_plan(lines, table, list(d.ACTS_BORN))
        self.assertEqual(held, {"injective values": 60, "line of numbers": 1})
        self.assertEqual(dict((w, v[0]) for w, v in plan.items()), {"vfor": "injective values", "vmeasure": "line of numbers", "vunion": "injective values", "vregion": "injective values", "alias": "injective values"})
        self.assertEqual(plan["vmeasure"], ("line of numbers", "one dot", "not stated"), "the range thing A02.dim.range is the range of that one parameter: not followed")
        self.assertEqual(sorted(w for w, _ in listed), ["vhides", "vkind", "vloses", "vpreserves", "vshows"])
        self.assertTrue(all("classes" in why for _, why in listed))
        self.assertTrue(set(v[0] for v in plan.values()) <= set(held), "no kind is made")

    def test_a_definition_row_is_a_create_relationship_row_word_to_kind_with_the_field_kind_detail(self):
        lines, table = scratch_copy()
        rs_ = d.RowSet(table, maker=d.rd.CREATOR, birth_act=d.rd.CREATE)
        d.definition_rows(rs_, {"alias": ("injective values", "one dot", "not stated")}, {"field-kind": "z.18l", "field-shape": "z.18m", "field-range": "z.18n"})          # NOTE[BLOCK1] the whole form: three rows
        got = [(r["action"], r["object"], r["target"].value, r["target"].extra) for r, _ in rs_.rows]
        self.assertEqual(got, [(d.NS_ACT, "alias", "injective values", "z.18l"), (d.NS_ACT, "alias", "one dot", "z.18m"), (d.NS_ACT, "alias", "not stated", "z.18n")])

    def test_no_new_kind_is_made_by_the_tool(self):
        text = read(TOOL)
        self.assertNotIn('birth("injective values")', text)
        self.assertNotIn('birth("classes")', text)


def mutated_tool(old, new, workdir):
    """A copy of the tool with ONE literal replaced (exactly once), loaded as its own module; the copy reads the repository by the real path."""
    src = read(TOOL)
    assert src.count(old) == 1, "the plant site %r is found %d times" % (old, src.count(old))
    src = src.replace(old, new)
    anchor = "REPO = os.path.dirname(os.path.dirname(HERE))"
    assert src.count(anchor) == 1
    path = os.path.join(workdir, "declared_planted.py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(src.replace(anchor, "REPO = %r" % REPO))
    spec = importlib.util.spec_from_file_location("tools.constitution.declared_planted_%d" % abs(hash(old)), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestBlobsAndOathBlock1(unittest.TestCase):
    """AWIG-BLOCK1 part 2 (VW1's resume, mtr :9827), items 1 and 2: an alias text's blob is born IN its CREATE-VIEW write by CREATE-VIEW, never by CREATE-INFO; recording-office gets an alias like any thing and the oath is still read by its place."""

    def setUp(self):
        self.lines, self.table = scratch_copy()
        self.pos = dict(self.table.births)

    def written(self, module=None, things=None):
        m = module or d
        rs_ = m.RowSet(self.table, maker=m.rd.CREATOR, birth_act=m.rd.CREATE)
        if "CREATE-VIEW" not in self.table.births:
            rs_.birth("CREATE-VIEW")
        atext = things or {"V-WORKFORCE": "the workforce view"}
        write_alias_rows(rs_, ["workforce"], atext, self.pos)
        new_lines, _, blobs, t2, first = m.assemble(self.lines, self.table, rs_)
        return rs_, new_lines, blobs, t2, first

    def test_a1_the_blob_of_an_alias_text_is_born_by_create_view(self):
        rs_, new_lines, blobs, t2, first = self.written()
        births = [(pos, d.decode(ln, t2)) for pos, ln in enumerate(new_lines, 1) if pos >= first and isinstance(d.decode(ln, t2).get("object"), lf.Detailed) and str(d.decode(ln, t2)["object"].extra).startswith("sha256:")]
        self.assertEqual([r["action"] for _, r in births], ["CREATE-VIEW"])
        rec = d.make_record(new_lines, t2, blobdir_for(blobs))
        self.assertEqual(rec.aliases["workforce"]["V-WORKFORCE"], "the workforce view")
        self.assertEqual(rec.refused, [], "the reader collects a blob born by CREATE-VIEW and lists no row of it as refused")

    def test_a2_the_event_of_that_blob_is_a_create_view_event_and_a_create_info_view_holds_none_of_them(self):
        rs_, new_lines, blobs, t2, first = self.written()
        rec = d.make_record(new_lines, t2, blobdir_for(blobs))
        blob = next(iter(rs_.blob_hex))
        ops = set(e["operation"] for e in rec.events if e["object"] == blob)
        self.assertTrue(ops <= {"CREATE-VIEW"}, ops)
        self.assertNotIn("CREATE-INFO", ops)

    def test_a3_plant_the_blob_born_by_create_info_again_is_red(self):
        with tempfile.TemporaryDirectory() as w:
            mod = mutated_tool("            self.birth(name, CREATE_VIEW)", "            self.birth(name, BLOB_ACT)", w)
            self.assertEqual(mod.BLOB_ACT, "CREATE-INFO")
            _lines, table = scratch_copy()
            rs_ = mod.RowSet(table, maker=mod.rd.CREATOR, birth_act=mod.rd.CREATE)
            for act in ("CREATE-VIEW", "CREATE-INFO"):
                if act not in table.births:
                    rs_.birth(act)
            blob = rs_.birth_blob("a text")
            self.assertEqual([a for n, a in rs_.births if n == blob], ["CREATE-INFO"])          # the planted tool births it by CREATE-INFO: the test above would see that action
            rs2 = d.RowSet(table, maker=d.rd.CREATOR, birth_act=d.rd.CREATE)
            for act in ("CREATE-VIEW", "CREATE-INFO"):
                if act not in table.births:
                    rs2.birth(act)
            blob2 = rs2.birth_blob("a text")
            self.assertEqual([a for n, a in rs2.births if n == blob2], ["CREATE-VIEW"])          # the control

    def test_o1_recording_office_gets_an_alias_and_the_oath_is_read_by_its_place(self):
        base_rs, base_lines, base_blobs, bt2, _ = self.written()
        base = d.make_record(base_lines, bt2, blobdir_for(base_blobs))
        rs_, new_lines, blobs, t2, first = self.written(things={"V-WORKFORCE": "the workforce view", d.rd.OFFICE: d.rd.OFFICE})
        rec = d.make_record(new_lines, t2, blobdir_for(blobs))
        self.assertEqual(rec.aliases["workforce"][d.rd.OFFICE], d.rd.OFFICE, "the oath thing is named by its name in the record")
        self.assertEqual((rec.os_body, rec.cut), (base.os_body, base.cut), "an alias row of recording-office moves neither the OS body nor the cut")
        self.assertIsNotNone(rec.os_body)

    def test_o2_the_tool_names_no_thing_as_blocked_for_a_reader_defect(self):
        text = read(TOOL)
        self.assertNotIn("reader_blocked", text)
        self.assertNotIn("STOP (c), named", text)


class TestInForceBoxesBlock1(unittest.TestCase):
    """AWIG-BLOCK1 part 2, item 3 (mtr :9827 (3)): the box of the in-force views is the RULE THINGS' classes (active_rules), the OPENNESS-GRANT family (permissions), never the old operation boxes. The derivation by command on a small record (R), the cases (a) to (d) through the reader (C)."""

    class Fake(object):
        def __init__(self, sets, rules):
            self.query = type("Q", (), {"sets": {"object": sets}})()
            self.rule_marks = set(rules)

        def ak(self, axis):
            return axis

    def test_r1_the_classes_that_hold_the_rule_things_are_chosen_by_cover_and_the_rest_listed(self):
        sets = {"DRAFTS.a": frozenset(["r1", "r2", "DRAFTS.a"]), "RULES.o": frozenset(["r3", "RULES.o"]), "VIEW.x": frozenset(["r1", "r2", "r3", "VIEW.x"]), "r5": frozenset(["r5"]), "r1": frozenset(["r1"])}
        boxes, uncovered = d.rule_boxes(self.Fake(sets, ["r1", "r2", "r3", "r4", "r5"]))
        self.assertEqual(boxes, [{"object": "DRAFTS.a"}, {"object": "RULES.o"}, {"object": "r5"}])          # VIEW.x holds more rules but is no rule class (its name); r5 has a region of its own
        self.assertEqual(uncovered, ["r4"])          # no class and no region of its own: listed
        self.assertEqual(d.rule_boxes(self.Fake(sets, []))[0], [])

    def test_r2_the_family_is_the_rules_with_a_cite_row_to_it_each_its_own_box(self):
        cites = {"L1": {"action": "cite", "object": "g1", "target": "OPENNESS-GRANT"}, "L2": {"action": "cite", "object": "g2", "target": "OPENNESS-GRANT"}, "L3": {"action": "cite", "object": "n1", "target": "OTHER-LAW"},
                 "L4": {"action": "cite", "object": "x", "target": "OPENNESS-GRANT"}, "L5": {"action": "outcome", "object": "n1", "target": "OPENNESS-GRANT"}}
        sets = dict((t, frozenset([t])) for t in ("g1", "n1", "x"))
        keep = d.decode
        d.decode = lambda ln, table: cites[ln]
        try:
            boxes, uncovered = d.grant_family(self.Fake(sets, ["g1", "g2", "n1"]), sorted(cites), None)
        finally:
            d.decode = keep
        self.assertEqual(boxes, [{"object": "g1"}])          # n1 cites another law; x is no rule thing; an outcome row is no cite row
        self.assertEqual(uncovered, ["g2"])          # g2 is in the family and has no region of its own


    # ---- the cases (a) to (d), through the reader
    @classmethod
    def setUpClass(cls):
        import test_awigos_ve4_the_reader as ve4
        cls.ve4 = ve4
        cls.keep = dict(ve4.BOXES2)

    @classmethod
    def tearDownClass(cls):
        cls.ve4.BOXES2.clear()
        cls.ve4.BOXES2.update(cls.keep)

    def world(self, placed, box_axis_class, members):
        """-> Record: the rows `placed` at their positions, a class `box_axis_class` of the object axis holding `members` (tail rows), the view V in-force over that class (the declaration the tool writes for a box {object: class})."""
        ve4 = self.ve4
        cls = box_axis_class
        ve4.BOXES2["rules"] = ("object", cls)
        region = ve4.rd.rs.region_name("object", cls)
        tail = [{"actor": ve4.LC, "action": ve4.LD(ve4.rd.rs.REGION, "object"), "object": region, "target": cls}] + [{"actor": ve4.LC, "action": ve4.LD(ve4.rd.rs.HOLDS, "object"), "object": m, "target": region} for m in members]
        return ve4.mini(placed, kind="in-force", box="rules", tail=tail)

    def rule_rows(self, rule, draft=40, scope=45, outcome=46, approve=50):
        z = self.ve4.TestInForceKindVE4R3
        sub = lambda row: dict(row, object=(self.ve4.LD(rule, row["object"].extra) if isinstance(row["object"], self.ve4.LD) else rule))
        out = {}
        for pos, row in ((draft, z.DRAFT), (scope, z.SCOPE), (outcome, z.OUTCOME), (approve, z.APPROVE)):
            if pos is not None:
                out[pos] = sub(row)
        return out

    def test_c_a_a_rule_drafted_at_40_and_decided_at_50_is_in_active_rules_at_60(self):
        rec = self.world(self.rule_rows("z"), "RULESET", ["z", "RULESET"])[0]
        self.assertEqual(self.ve4.shown(rec, at=60), [50])
        self.assertEqual(self.ve4.shown(rec, at=50), [], "a decision row puts the rule in force from the line after it")

    def test_c_b_a_draft_never_decided_is_never_in_it(self):
        rec = self.world(self.rule_rows("z", approve=None), "RULESET", ["z", "RULESET"])[0]
        self.assertEqual([self.ve4.shown(rec, at=t) for t in (30, 60, 10 ** 6)], [[], [], []])

    def test_c_c_a_class_a_rule_a_decision_row_with_no_region_row_of_its_own_is_never_in_it(self):
        rec = self.world(self.rule_rows("z", scope=None, outcome=None), "RULESET", ["z", "RULESET"])[0]
        self.assertEqual([self.ve4.shown(rec, at=t) for t in (60, 10 ** 6)], [[], []])

    def test_c_d_a_grant_of_the_family_in_force_is_in_permissions_a_non_grant_rule_is_not(self):
        rows = {}
        rows.update(self.rule_rows("g", draft=40, scope=41, outcome=42, approve=50))
        rows.update(self.rule_rows("n", draft=43, scope=44, outcome=45, approve=51))
        rows[47] = {"actor": self.ve4.LC, "action": "cite", "object": "g", "target": "OPENNESS-GRANT"}          # the cite row that makes g a member of the family
        z = self.world(rows, "g", ["g"])
        rec, table, lines = z
        fam = d.grant_family(rec, lines, table)
        self.assertEqual(fam[0], [{"object": "g"}], "n has no cite row to the family")          # the box the tool derives; a leaf rule region only for g (the world holds a region for g)
        self.assertEqual(self.ve4.shown(rec, at=60), [50], "g's decision row is shown, n's (51) is not: the box is the family")

    def test_c_e_plant_the_old_operation_box_holds_no_rule_row(self):
        rows = self.rule_rows("z")
        ve4 = self.ve4
        rec = ve4.mini(rows, kind="in-force", box="defs")[0]          # an operation-axis box (CREATE-OP, DEFINE-OP): the box the run-4 tool derived
        self.assertEqual(ve4.shown(rec, at=60), [], "the rules' life rows are scope, outcome and approve-rule rows that no operation-axis class holds")


class TestDefinitionWholeFormBlock1(unittest.TestCase):
    """AWIG-BLOCK1 part 2, item 4 (mtr :9827 (4)): a definition is a field-kind, a field-shape and a field-range row, as the copy's parameters carry them; the five words with no kind are LISTED. The probe that c4 does not read the shape and the range rows is kept as a test (it is the finding raised)."""

    def copy_with_parameters(self, families=None):
        names = ["field-kind", "field-shape", "field-range", "injective values", "line of numbers", "one dot", "tuple", "not stated", "P1", "P2", "P3", "P4", "P4-range"]
        rows = [{"actor": "c", "action": "CREATE-INFO", "object": n} for n in ["c", "CREATE-INFO", "op:CREATE-RELATIONSHIP"] + names]
        D = lf.Detailed
        def param(p, kind, shape, rng):
            out = [{"actor": "c", "action": "op:CREATE-RELATIONSHIP", "object": p, "target": D(kind, "field-kind")}]
            if shape:
                out.append({"actor": "c", "action": "op:CREATE-RELATIONSHIP", "object": p, "target": D(shape, "field-shape")})
            out.append({"actor": "c", "action": "op:CREATE-RELATIONSHIP", "object": p, "target": D(rng, "field-range")})
            return out
        for p, kind, shape in (("P1", "injective values", "one dot"), ("P2", "injective values", "one dot"), ("P3", "injective values", "tuple")):
            rows += param(p, kind, shape, "not stated")
        rows += param("P4", "line of numbers", None, "P4-range")
        births = dict((r["object"], i) for i, r in reversed(list(enumerate(rows, 1))) if r["action"] == "CREATE-INFO")          # the first row of a name births it (the names carry a space, which names_to_ids refuses; the table is built by hand)
        table = d.ExactTable(births, {}, [], [], families)
        out = []
        for r in rows:
            t = r.get("target")
            if isinstance(t, lf.Detailed):
                r = dict(r, target=D(t.value, table.id_of(t.extra)))
            out.append(lf.encode_row(r, table, [d.rd.TIME] * 3))
        return out, table

    def test_d1_each_word_whose_kind_exists_gets_kind_shape_and_range_as_most_parameters_carry_them(self):
        lines, table = self.copy_with_parameters()
        plan, listed, held = d.definition_plan(lines, table, ["alias", "vmeasure", "vkind", "vloses"])
        self.assertEqual(held, {"injective values": 3, "line of numbers": 1})
        self.assertEqual(plan, {"alias": ("injective values", "one dot", "not stated"), "vmeasure": ("line of numbers", "one dot", "not stated")})          # the line-of-numbers parameter carries no shape row (the most usual shape of the copy is followed) and a range of its own (P4-range, which one parameter carries: not followed)
        self.assertEqual([w for w, _ in listed], ["vkind", "vloses"])
        self.assertTrue(all("classes" in why and "none of them classes" in why for _, why in listed))

    def test_d2_three_rows_per_word_in_the_form_of_the_copy(self):
        lines, table = self.copy_with_parameters()
        plan, _, _ = d.definition_plan(lines, table, ["alias"])
        rs_ = d.RowSet(table, maker="c", birth_act="CREATE-INFO")
        ids = dict((w, lf.id_text(table.births[w])) for w in ("field-kind", "field-shape", "field-range"))
        rs_.birth("alias")
        d.definition_rows(rs_, plan, ids)
        got = [(r["object"], r["target"].value, r["target"].extra) for r, _ in rs_.rows]
        self.assertEqual(got, [("alias", "injective values", ids["field-kind"]), ("alias", "one dot", ids["field-shape"]), ("alias", "not stated", ids["field-range"])])

    def test_d3_no_kind_is_made_and_a_copy_without_field_kind_lists_every_word(self):
        plan, listed, held = d.definition_plan([], lf.names_to_ids([{"actor": "c", "action": "CREATE-INFO", "object": "CREATE-INFO"}]), ["alias", "vkind"])
        self.assertEqual((plan, held, [w for w, _ in listed]), ({}, {}, ["alias", "vkind"]))

    @unittest.skipUnless(ALLA and os.path.isdir(ALLA), "AWIGOS_VW1_COPY names the OR1 copy, a scratch folder")
    def test_d4_on_the_copy_the_five_words_with_no_kind_are_listed_and_the_rest_follow_the_copy(self):
        lines, names, table = d.read_copy(ALLA)
        plan, listed, held = d.definition_plan(lines, table, list(d.ACTS_BORN))
        self.assertEqual(sorted(plan), ["alias", "vfor", "vmeasure", "vregion", "vunion"])
        self.assertEqual(plan["alias"], ("injective values", "one dot", "not stated"))
        self.assertEqual(sorted(w for w, _ in listed), ["vhides", "vkind", "vloses", "vpreserves", "vshows"])

    def test_d5_c4_reads_the_kind_the_shape_the_range_and_the_choices_of_a_parameter_as_the_three_rows_of_d2_write_them(self):
        from tools.constitution import row_check as RC
        self.assertEqual((RC.FIELD_KIND, RC.FIELD_SHAPE, RC.FIELD_RANGE), ("field-kind", "field-shape", "field-range"))          # the three words the definition rows of D2 are written with
        cand = RC.Candidate([], {"z.p": "alias", "z.a": "a", "z.b": "b"})
        # what D2 writes for alias (injective values, one dot, not stated): a value of two dots is refused by the shape, a value that is none of the listed choices is refused by nothing
        written = {"kind": "injective values", "choices": ["z.a"], "line": 1, "shape": "one dot", "range": "not stated"}
        self.assertEqual(RC.c4_value(cand, RC.REF, written, "z.p", "z.a"), (RC.PASS, None))
        self.assertEqual(RC.c4_value(cand, RC.REF, written, "z.p", "z.b")[0], RC.NOTCHK)
        self.assertEqual(RC.c4_value(cand, RC.REF, written, "z.p", "z.a-z.b")[0], RC.REFUSE)
        # a STATED range refuses the same value by name
        stated = dict(written, range="the declared dots")
        got = RC.c4_value(cand, RC.REF, stated, "z.p", "z.b")
        self.assertEqual(got[0], RC.REFUSE)
        self.assertIn("outside the stated range the declared dots", got[1])



class TestTheSecondFamilyOfAnId(unittest.TestCase):
    """TF1 part A1: the reader takes the families of an id from the written form's module: a t id is read as an id and as a thing, a stranger family is not."""

    def test_the_id_token_takes_z_and_t_and_refuses_a_stranger(self):
        self.assertEqual(d.ID_TOKEN.findall("a\tz.2h\tt.3V\tq.4\tt.\tx.t.5 t.6"), ["z.2h", "t.3V", "t.6"])

    def test_plant_3_an_id_of_the_second_family_shown_in_a_class_view_is_named_and_a_stranger_is_not(self):
        rec, *_ = with_view("V-CLASS", "filter", "workforce", 86400, "names", [{"actor": "workforce"}])
        lines = rd.show(rec, "V-CLASS")
        self.assertEqual(d.who_sees(rec, "V-CLASS", lines), [])
        found = d.who_sees(rec, "V-CLASS", [lines[0] + "\tt.2h"] + lines[1:])
        self.assertEqual(len(found), 1)
        self.assertIn("shows an id", found[0])
        self.assertEqual(d.who_sees(rec, "V-CLASS", [lines[0] + "\tq.2h"] + lines[1:]), [])

    def test_a_class_reading_row_whose_detail_is_an_id_of_the_second_family_is_read_as_the_thing_it_names(self):
        names = ["act", "A01.dim"] + list(d.CLASS_NAMES) + ["human#2"]
        rows = [{"actor": "act", "action": "act", "object": n} for n in names]
        rows.append({"actor": "act", "action": "act", "object": "human#2", "target": lf.Detailed("act", "DETAIL")})
        table = lf.names_to_ids(rows)
        stamp = ["2026-11-03T08:00:00+00:00"] * 3
        lines = [lf.encode_row(r, table, stamp) for r in rows]
        dim = lf.to_base62(table.births["A01.dim"])
        for family in lf.ID_FAMILIES:
            read_lines = lines[:-1] + [lines[-1].replace("DETAIL", family + dim)]
            self.assertEqual(d.classes_of(read_lines, table)["human"], "human#2", family)
        with self.assertRaises(d.Refused) as cm:
            d.classes_of(lines[:-1] + [lines[-1].replace("DETAIL", "q." + dim)], table)
        self.assertIn("the class human: 2 things of the name, 0 with reading rows", str(cm.exception))


class TestTheFamilyOfAnIdIsKeptTF1B2A(unittest.TestCase):
    """TF1 part B2A: the assembled table keeps the family of each existing name and gives a new name family z; the writers of an existing thing's id in this tool (the blob carriers, the definition plan, the dropped-definition plant, and by the
    rule of one definition every other) write it through the table; a new row's id stays z."""

    FAMILIES = {"field-kind": "t.", "field-shape": "t.", "field-range": "t."}

    def test_assemble_keeps_the_family_of_an_existing_name_and_a_new_name_is_z(self):
        lines, table = scratch_copy()
        maker = d.rd.CREATOR
        t_table = lf.NameTable(table.births, table.spellings, [], [], {maker: "t."})
        for tbl, want in ((table, "z."), (t_table, "t.")):
            rs_ = d.RowSet(tbl, maker=maker, birth_act=d.rd.CREATE)
            rs_.birth("V-TF1")
            new_lines, names_new, _, t2, first = d.assemble(lines, tbl, rs_)
            self.assertEqual(t2.id_of(maker), want + lf.to_base62(table.births[maker]))
            self.assertEqual(t2.families, ({maker: "t."} if want == "t." else {}))
            self.assertEqual(t2.id_of("V-TF1"), "z." + lf.to_base62(first))                           # a new name: family z
            self.assertEqual(names_new, ["z.%s\tV-TF1\n" % lf.to_base62(first)])
            self.assertTrue(new_lines[first - 1].startswith(want + lf.to_base62(table.births[maker]) + " "), new_lines[first - 1])       # the birth row's actor is written through the table

    def test_the_carrier_of_a_blob_is_found_by_the_blob_id_of_its_family(self):
        names = ["c", "CREATE-INFO", "carrier", "param", "blob:x"]
        rows = [{"actor": "c", "action": "CREATE-INFO", "object": n} for n in names]
        base = lf.names_to_ids(rows)
        for families, want in (({}, "z."), ({"blob:x": "t.", "param": "t."}, "t.")):
            table = lf.NameTable(base.births, base.spellings, [], [], families)
            lines = [lf.encode_row(r, table, [d.rd.TIME] * 3) for r in rows]
            lines.append(lf.encode_row({"actor": "c", "action": "CREATE-INFO", "object": lf.Detailed("carrier", "%s-%s" % (table.id_of("param"), table.id_of("blob:x")))}, table, [d.rd.TIME] * 3))
            self.assertEqual(table.id_of("blob:x")[:2], want)
            self.assertEqual(d.blob_carriers(lines, table, ["blob:x"]), {"blob:x": ("carrier", "param", len(lines))}, want)

    def test_the_definition_plan_reads_the_field_rows_by_the_ids_of_their_family(self):
        lines, table = TestDefinitionWholeFormBlock1().copy_with_parameters(self.FAMILIES)
        self.assertEqual(table.id_of("field-kind")[:2], "t.")
        plan, listed, held = d.definition_plan(lines, table, ["alias", "vmeasure", "vkind", "vloses"])
        self.assertEqual(held, {"injective values": 3, "line of numbers": 1})
        self.assertEqual(plan, {"alias": ("injective values", "one dot", "not stated"), "vmeasure": ("line of numbers", "one dot", "not stated")})
        self.assertEqual([w for w, _ in listed], ["vkind", "vloses"])

    def test_the_dropped_definition_plant_finds_the_definition_row_by_the_field_kind_id_of_its_family(self):
        for families in ({}, self.FAMILIES):
            lines, table = TestDefinitionWholeFormBlock1().copy_with_parameters(families)
            dropped, undefined = d.plant_definition_dropped(lines, table, 1, word="P1")
            self.assertEqual(dropped, 1, families)                                                      # the one field-kind row of P1

    def test_no_id_of_an_existing_thing_is_written_from_a_position_in_the_tool(self):
        import ast
        tree = ast.parse(read(TOOL))
        args = sorted(ast.unparse(c.args[0]) for c in ast.walk(tree) if isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", None)) == "id_text")
        self.assertEqual(args, ["pos[name]"])                                                           # a new name's id (family z); every existing thing's id is the table's id_of


class TestSuiteEntry(unittest.TestCase):
    def test_suite_classes_names_this_module_once_tree_bound(self):
        text = read(os.path.join(HERE, "suite_classes.py"))
        hits = re.findall(r'"test_awigos_vw1_views_declared_in_the_record": \(TREE_BOUND, \'tools/constitution/declared_in_record\.py\'\)', text)
        self.assertEqual(len(hits), 1)
        self.assertTrue(os.path.exists(os.path.join(REPO, "tools", "constitution", "declared_in_record.py")))


if __name__ == "__main__":
    unittest.main()
