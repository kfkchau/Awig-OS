# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for the kept comparison of the two deciders and the kept recorder of the old gate's own acts: the recorder's wrap on a stand-in gate,
# the census of the recorder's files, the birth scaffold and its kind link, the origin kept as a detail, the draft of a refused act, the classes, and the plants that each turn red).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E PART II - THE COMPARISON OF THE TWO DECIDERS AS A KEPT TOOL (tools/constitution/sw6e_comparison.py) AND ITS RECORDER (tools/constitution/sw6e_recorder.py).

Host only. The kept copy is PART I's after copy, a tree file (planning/evidence/AWIG-SW6E-PART-I-.../after-copy). The binding read of this module in tests/suite_classes.py is the tool's path: tools/constitution/sw6e_comparison.py.
It boots no guest and owes no boot-guard line. The round tables and the recorder's real files live in scratch and are NOT read here: the translation is run by the tool's own command (mgr's measure), and these tests lay their own small fixtures.

  TestStatic      standard library only at import; no path loader; the word of the writer's reader never written; no switch that adds a row by hand; ONE function writes a birth row; the tool lays no placement
  TestScaffold    the scaffold on the kept copy: births, a kind link only where class:<kind> is built (CREATE-OBLIGATION alone of the 16 founding operations); a first act reads SAME; the plants
  TestOrigin      the origin is a detail of the act's result, never laid as a nesting link; the lay refuses one
  TestDraft       a refused act's draft by the definition (never a class term); an operation no founding declares is listed
  TestClasses     the five classes and SAME as two counts
  TestCensus      the recorder's files: first acts, groups, the shortest whole world of a later class
  TestMendings    PART II-A: (a) a frame birth's kind link read from the copy, (b) a code operation's draft by the reader, (c) a draft with the object missing, (d) the asked operation; each with its plant
  TestRecorder    the wrap on a stand-in gate in a child process: the answers, the world, the block's own row, nothing set on the gate
  TestP0C         PART 0C: a listed key is (old site, new cite, axis); the two A2 plants; the new refusal's detail on a pair-not-listed line; the kind sets named; LISTED_PAIRS is archi's head
"""
import ast, json, os, re, shutil, subprocess, sys, tempfile, unittest

sys.dont_write_bytecode = True
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
COPY = os.path.join(REPO, "planning", "evidence", "AWIG-SW6E-PART-I-THE-BODYS-OWN-OPERATIONS-DECLARED-2026-11-26", "after-copy")
CMP_PATH = os.path.join(REPO, "tools", "constitution", "sw6e_comparison.py")
REC_PATH = os.path.join(REPO, "tools", "constitution", "sw6e_recorder.py")
from tools.constitution import sw6e_comparison as C          # noqa: E402

STDLIB = set(sys.stdlib_module_names)
LOADERS = ("spec_from_file_location", "SourceFileLoader", "load_source", "run_path")
BY_HAND = re.compile(r"(?i)what-?if|\bADT\b|\bown2\b|\bOWN\s*=|add_row_by_hand|hand_rows|\bFORCED_OFF\b")          # the names of the spikes' switches that added a row by hand


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def write(p, text):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def top_imports(src):
    out = set()
    for n in ast.parse(src).body:
        if isinstance(n, ast.Import):
            out |= set(a.name.split(".")[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.level == 0:
            out.add(n.module.split(".")[0])
    return out


def row_writers(src):
    """the functions that hold a dict display with an 'action' key (a row written): {function name: [the action values]}"""
    out = {}
    for fn in [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef)]:
        for d in [n for n in ast.walk(fn) if isinstance(n, ast.Dict)]:
            keys = [k.value for k in d.keys if isinstance(k, ast.Constant)]
            if "action" in keys and "actor" in keys:
                v = d.values[keys.index("action")]
                w = v.value if isinstance(v, ast.Constant) else getattr(v, "id", "?")
                if w == "act0" or (isinstance(w, str) and w.startswith("CREATE-")):          # a birth word (the act word the table gives, or a CREATE- word), or the link word of a kind link
                    out.setdefault(fn.name, []).append(w)
    return out


def by_hand_switch(src):
    return BY_HAND.findall(src)


class TestStatic(unittest.TestCase):



    def test_plant_a_switch_that_adds_a_row_by_hand_is_named(self):
        self.assertTrue(by_hand_switch(read(CMP_PATH) + "\nOWN = 1\n"))
        self.assertTrue(by_hand_switch(read(CMP_PATH) + "\n# the what-if mode\n"))

    def test_one_function_writes_a_birth_row_and_the_tool_lays_no_placement(self):
        w = row_writers(read(CMP_PATH))
        self.assertEqual(sorted(w), ["birth_scaffold"], w)          # the only function of the tool that writes a row
        self.assertEqual(sorted(set(w["birth_scaffold"])), ["CREATE-RELATIONSHIP", "act0"])          # births (the act word the table gives) and the kind link; no other word
        self.assertNotIn("placement", [x for x in re.findall(r"\"action\": \"([A-Za-z-]+)\"", read(CMP_PATH))])

    def test_plant_a_second_function_that_writes_a_birth_row_is_named(self):
        src = read(CMP_PATH) + '\n\ndef second_birth(maker, n):\n    return [{"actor": maker, "action": "CREATE-INFO", "object": n}]\n'
        self.assertEqual(sorted(row_writers(src)), ["birth_scaffold", "second_birth"])


class TestScaffold(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C.CFG.update(copy=COPY, work=tempfile.mkdtemp(prefix="sw6e-test-"))
        C.copy_state(boot=False)
        cls.copy, cls.bd = C.S["copy"], C.S["BASE"]["I"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(C.CFG["work"], ignore_errors=True)
        C.S.clear()

    def test_the_scaffold_bears_a_birth_row_each_and_a_kind_link_only_where_named(self):
        rows = C.birth_scaffold("owner", "CREATE-INFO", ["a", "b"], [("a", "class:rule")])
        self.assertEqual([(r["action"], r["object"]) for r in rows], [("CREATE-INFO", "a"), ("CREATE-INFO", "b"), ("CREATE-RELATIONSHIP", "a")])
        self.assertEqual((rows[2]["target"].value, rows[2]["target"].extra), ("class:rule", "NS"))
        self.assertEqual([r["action"] for r in C.birth_scaffold("owner", "CREATE-INFO", ["a"])], ["CREATE-INFO"])

    def test_of_the_founding_operations_only_create_obligation_has_a_built_kind_class(self):
        f = C.S["founding"]
        self.assertEqual(len(f), 16)
        self.assertEqual(sorted(w for _k, w in f.values()).count("mints"), 13)
        self.assertEqual(sorted(w for _k, w in f.values()).count("mints_from"), 3)
        built = sorted(op for op, (kind, _w) in f.items() if C.kind_class_of(kind, self.bd["record"]))
        self.assertEqual(built, ["CREATE-OBLIGATION"])
        self.assertEqual(C.kind_class_of("rule", self.bd["record"]), "class:rule")
        self.assertIsNone(C.kind_class_of("region", self.bd["record"]))

    def result_of(self, op, obj, births, answer="OK"):
        g = {"gid": "t", "op": op, "actor": "owner", "answer": answer, "rule": "", "site": ""}
        res = C.new_result(g, "I")
        return C.ask_and_classify(res, g, "I", self.bd, "owner", op, obj, obj, [op, obj], births, answer)

    def test_a_creating_act_of_a_built_kind_is_laid_with_its_kind_link(self):
        res = self.result_of("CREATE-OBLIGATION", "sw6e-test-rule", ["sw6e-test-rule"])
        self.assertEqual((res["kind_link"], res["scaffold_bore_object"], res["founding_op"], res["kind_class_built"]), ("class:rule", True, True, True))

    def test_a_creating_act_of_a_kind_with_no_class_is_listed_and_laid_with_no_link(self):
        res = self.result_of("MEM-GRANT", "sw6e-test-region", ["sw6e-test-region"])
        self.assertEqual((res["kind_link"], res["scaffold_bore_object"], res["kind_class_built"], res["kind_of_new_thing"]), ("", True, False, "region"))

    def test_plant_a_new_thing_of_a_built_kind_with_no_kind_link_is_named_red(self):
        keep = C.kind_class_of
        try:
            C.kind_class_of = lambda kind, rec, at=None: None          # the plant: the tool finds no class and lays no link
            res = self.result_of("CREATE-OBLIGATION", "sw6e-test-rule-2", ["sw6e-test-rule-2"])
        finally:
            C.kind_class_of = keep
        self.assertNotEqual(res["kind_link"], "class:rule")          # the check of the test above fails on this result

    def test_a_first_act_of_the_old_gate_reads_same(self):
        """the attestation of the engine by the system: old OK, and the body's own rule holds it (PART I): BOTH ALLOW"""
        g = {"gid": "t", "op": "ATTEST-ENGINE", "actor": "SYSTEM", "answer": "OK", "rule": "", "site": ""}
        res = C.ask_and_classify(C.new_result(g, "I"), g, "I", self.bd, "SYSTEM", "attestation", "engine", "engine", ["ATTEST-ENGINE", "attestation", "engine", "engine"], [], "OK")
        self.assertEqual((res["class"], res["same_kind"], res["new_answer"], res["new_cite"]), ("SAME", "BOTH ALLOW", "ALLOW", "GRANT/attestation/system"))

    def test_plant_a_first_act_that_reads_departure_is_not_same(self):
        g = {"gid": "t", "op": "ATTEST-ENGINE", "actor": "nobody-at-all", "answer": "OK", "rule": "", "site": ""}
        res = C.ask_and_classify(C.new_result(g, "I"), g, "I", self.bd, "nobody-at-all", "attestation", "engine", "engine", ["attestation"], [], "OK")
        self.assertNotEqual(res["class"], "SAME")

    def test_the_lay_bears_the_names_by_the_scaffold_and_lays_no_origin_link(self):
        rows = [{"actor": "owner", "action": "WRITE-ACTIVITY", "object": "sw6e-test-new-name", "target": None}]
        rec, lines, table, born, first, skipped, mp = C.lay(self.bd["lines"], self.bd["table"], self.copy.maker, rows)
        self.assertEqual(born, ["sw6e-test-new-name"])
        self.assertEqual((first, len(lines)), (len(self.bd["lines"]) + 2, len(self.bd["lines"]) + 2))
        self.assertIn("sw6e-test-new-name", table.births)


class TestOrigin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C._load()

    def rows(self):
        D = C.lf.Detailed
        return [{"actor": "owner", "action": "WRITE-ACTIVITY", "object": "x1", "target": None},
                {"actor": "owner", "action": "CREATE-RELATIONSHIP", "object": "x1", "target": D("observer:kernel", "IN")},
                {"actor": "owner", "action": "CREATE-RELATIONSHIP", "object": "x1", "target": D("window:build-0", "IN")},
                {"actor": "owner", "action": "CREATE-RELATIONSHIP", "object": "x1", "target": D("class:rule", "NS")}]

    def test_the_origin_is_split_off_as_details_and_other_links_stay(self):
        kept, origin = C.split_origin(self.rows())
        self.assertEqual(origin, {"x1": ["observer:kernel", "window:build-0"]})
        self.assertEqual([C.plain(r["target"]) for r in kept[1:]], ["class:rule"])

    def test_plant_the_origin_laid_as_a_nesting_link_is_refused(self):
        with self.assertRaises(ValueError):
            C.check_no_origin_link(self.rows())
        C.check_no_origin_link(C.split_origin(self.rows())[0])


class TestDraft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C.CFG.update(copy=COPY, work=tempfile.mkdtemp(prefix="sw6e-test-"))
        C.copy_state(boot=False)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(C.CFG["work"], ignore_errors=True)
        C.S.clear()

    def test_the_draft_is_the_thing_the_inputs_name_by_the_definition(self):
        self.assertEqual(C.draft_things("CREATE-SPACE", {"name": "s1"}), ("s1", "s1", ""))          # object_derive, no target input: R14; after PART LT-F the name is spelled by the copy's own rule (this copy holds s1)
        o, t, why = C.draft_things("MEM-GRANT", {"region": "r9", "size": 4})
        self.assertEqual((o, t, why), ("r9", "r9", ""))          # object_param
        o, t, why = C.draft_things("COMMS-SEND", {"to": "someone", "channel": "c", "entity": "e"})
        self.assertEqual(t, "someone")          # the target input where the definition names one

    def test_a_draft_that_cannot_be_made_says_why_and_is_never_a_class_term(self):
        self.assertEqual(C.draft_things("MEM-GRANT", {}), (None, None, ""))          # PART II-A (c): an absent input is a MISSING COORDINATE, not a draft that cannot be made
        o, t, why = C.draft_things("MEM-GRANT", {"region": 7})
        self.assertEqual((o, t), (None, None))
        self.assertIn("holds no name", why)          # an input that holds a thing other than a name still cannot be drafted
        classes = set(x for v in C.S["classes"].values() for x in v)
        o, t, _ = C.draft_things("MEM-GRANT", {"region": "r9"})
        self.assertNotIn(o, classes)
        self.assertIn("no definition", C.draft_things("NOT-AN-OPERATION", {})[2])

    def test_plant_a_class_term_as_a_drafts_coordinate_is_refused(self):
        term = sorted(C.S["classes"]["object"])[0]
        o, t, why = C.draft_things("MEM-GRANT", {"region": term})
        self.assertEqual((o, t), (None, None))
        self.assertIn("class term", why)
        self.assertEqual(C.draft_things("MEM-GRANT", {"region": "a-real-thing-name"})[2], "")

    def test_an_operation_that_no_founding_declares_is_listed_not_asked(self):
        self.assertFalse(C.declared("NOT-AN-OPERATION"))
        self.assertTrue(C.declared("MEM-GRANT"))


TYPED_CLASS = re.compile(r"^class:[A-Za-z_]+$")          # a kind class typed in the tool
TYPED_OBJECT = re.compile(r"^[a-z]+:\{[a-z_]+\}$")          # a code operation's object template typed in the tool ('view:{name}')


def typed_literals(src):
    return sorted(set(n.value for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Constant) and isinstance(n.value, str) and (TYPED_CLASS.match(n.value) or TYPED_OBJECT.match(n.value))))


class TestMendings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C.CFG.update(copy=COPY, work=tempfile.mkdtemp(prefix="sw6e-test-"))
        C.copy_state(boot=False)
        cls.bd = C.S["BASE"]["I"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(C.CFG["work"], ignore_errors=True)
        C.S.clear()

    def ask(self, op, opx, obj, births, answer="OK", actor="owner"):
        g = {"gid": "t", "op": op, "actor": actor, "answer": answer, "rule": "", "site": ""}
        return C.ask_and_classify(C.new_result(g, "I"), g, "I", self.bd, actor, opx, obj, obj, [op, opx, obj], births, answer)

    # (a) a frame birth's kind link, read from the copy
    def test_a_frame_births_kind_link_is_the_one_class_the_copys_own_births_enter(self):
        rec = self.bd["record"]
        self.assertEqual(C.frame_kind_class("CREATE-VIEW", rec), ("class:view", ""))
        self.assertEqual(C.frame_kind_class("CREATE-OP", rec), ("class:operation", ""))
        k, why = C.frame_kind_class("CREATE-ACTOR", rec)          # two classes: LISTED, no link
        self.assertIsNone(k)
        self.assertTrue(why.startswith("LISTED"), why)
        self.assertEqual(C.frame_kind_class("CREATE-INFO", rec)[0], None)          # several classes: LISTED
        self.assertEqual(C.frame_kind_class("NOT-A-BIRTH-OPERATION", rec)[0], None)

    def frame_link_ok(self, res):
        return res["frame_birth"] and res["kind_link"] == "class:view"

    def test_a_frame_birth_is_laid_with_its_kind_link_and_is_no_founding_operation(self):
        res = self.ask("CREATE-VIEW", "CREATE-VIEW", "view:sw6e-test-v", ["view:sw6e-test-v"])
        self.assertTrue(self.frame_link_ok(res), res["kind_link"])
        self.assertFalse(res["founding_op"])
        self.assertEqual(self.ask("CREATE-ACTOR", "CREATE-ACTOR", "sw6e-test-a", ["sw6e-test-a"])["kind_link"], "")          # LISTED, no link

    def test_plant_a_frame_births_kind_class_typed_or_unread_turns_the_check_red(self):
        keep = C.frame_kind_class
        try:
            C.frame_kind_class = lambda op, rec, at=None: ("class:rule", "")          # the plant: a class typed in the tool, not the copy's
            self.assertFalse(self.frame_link_ok(self.ask("CREATE-VIEW", "CREATE-VIEW", "view:sw6e-test-v2", ["view:sw6e-test-v2"])))
            C.frame_kind_class = lambda op, rec, at=None: (None, "LISTED: unread")          # the plant: the copy's births not read
            self.assertFalse(self.frame_link_ok(self.ask("CREATE-VIEW", "CREATE-VIEW", "view:sw6e-test-v3", ["view:sw6e-test-v3"])))
        finally:
            C.frame_kind_class = keep

    def test_the_tool_types_no_kind_class_and_no_object_template_and_the_plants_are_named(self):
        self.assertEqual(typed_literals(read(CMP_PATH)), [])
        self.assertEqual(typed_literals(read(CMP_PATH) + '\nFRAME = {"CREATE-VIEW": "class:view"}\n'), ["class:view"])
        self.assertEqual(typed_literals(read(CMP_PATH) + '\nOBJ = {"CREATE-VIEW": "view:{name}"}\n'), ["view:{name}"])

    # (b) a code operation's draft by PART I's reader
    def test_the_draft_of_a_code_operations_act_takes_its_object_as_the_reader_gives_it(self):
        self.assertEqual(C.draft_things("CREATE-VIEW", {"name": "v"}), ("view:v", "view:v", ""))
        self.assertEqual(C.draft_things("OBSERVE-RESOURCE", {"object": "op:MEM-GRANT", "event": "RETIRE-OP"}), ("MEM-GRANT", "MEM-GRANT", ""))          # PART LT-F: spelled by the copy's own rule (this copy holds MEM-GRANT)
        self.assertEqual(C.draft_things("OBSERVE-PROCESS", {"pid": 7, "event": "x"})[0], "proc:7")
        o, t, _ = C.draft_things("GRANT-READ", {"target": "doc-1", "grantee": "bob"})
        self.assertEqual((o, t), ("doc-1", "bob"))          # the target as the reader states it
        o, t, why = C.draft_things("BLOCK", {"target": "x"})
        self.assertEqual((o, t), (None, None))
        self.assertIn("reader states no object", why)          # LISTED, stop (e)
        self.assertEqual(C.draft_basis("CREATE-VIEW"), "reader")
        self.assertEqual(C.draft_basis("MEM-GRANT"), "pack")

    def test_plant_a_reader_that_gives_no_object_turns_the_draft_red(self):
        keep = C.code_reg
        try:
            C.code_reg = lambda op: None          # the plant: PART I's reader not read
            self.assertIn("names no object input", C.draft_things("CREATE-VIEW", {"name": "v"})[2])
        finally:
            C.code_reg = keep
        self.assertEqual(C.draft_things("CREATE-VIEW", {"name": "v"})[2], "")

    # (c) the draft of an act that names no object
    def test_an_act_that_names_no_object_is_drafted_with_the_object_missing_and_asked_so(self):
        for op, params in (("WRITE-ACTIVITY", {"data": {"a": 1}}), ("CREATE-SPACE", {}), ("MEM-GRANT", {}), ("WRITE-ACTIVITY", {"about": ""}), ("WRITE-ACTIVITY", {"about": None})):
            self.assertEqual(C.draft_things(op, params), (None, None, ""), (op, params))
        res = self.ask("WRITE-ACTIVITY", "WRITE-ACTIVITY", None, [], answer="REFUSED", actor="SYSTEM")
        self.assertEqual((res["new_answer"], res["new_cite"], res["asked_object"], res["asked_target"]), ("REFUSE", "form:missing-coordinate", "-", "-"))
        self.assertIn("form:missing-coordinate", res["reason"])          # the decider's own answer, beside the old rule

    def test_plant_a_draft_that_writes_a_name_for_an_act_that_names_no_object_turns_the_check_red(self):
        def names_no_object(draft):
            o, t, why = draft("WRITE-ACTIVITY", {"data": {"a": 1}})
            return o is None and t is None and why == ""
        self.assertTrue(names_no_object(C.draft_things))
        self.assertFalse(names_no_object(lambda op, params: ("sw6e-made-up-record", "sw6e-made-up-record", "")))          # the plant

    # (d) the asked operation of an allowed act
    def test_an_allowed_act_is_asked_by_the_rows_word_where_it_is_a_thing_else_by_the_executed_operation(self):
        self.assertEqual(C.asked_operation(self.bd, "attestation", "ATTEST-ENGINE"), ("attestation", "the row's word"))
        self.assertEqual(C.asked_operation(self.bd, "draft-rule", "CREATE-RULE"), ("CREATE-RULE", "the executed operation"))
        self.assertEqual(C.asked_operation(self.bd, "zz-no-word", "zz-no-op"), ("zz-no-word", "neither: as before"))
        res = self.ask("CREATE-RULE", "draft-rule", "sw6e-test-rule-d", ["sw6e-test-rule-d"])
        self.assertEqual((res["asked_op"], res["asked_op_basis"]), ("CREATE-RULE", "the executed operation"))
        self.assertEqual(self.ask("CREATE-RULE", "draft-rule", "sw6e-test-rule-e", [], answer="REFUSED")["asked_op"], "draft-rule")          # a refused act's draft is asked by the executed operation by its caller: here the word as given

    def test_plant_an_act_asked_by_a_word_that_is_no_thing_while_its_executed_operation_is_one_turns_the_check_red(self):
        def asked_by_a_thing(fn):
            C_keep = C.asked_operation
            try:
                C.asked_operation = fn
                return self.ask("CREATE-RULE", "draft-rule", "sw6e-test-rule-f", ["sw6e-test-rule-f"])["asked_op"] == "CREATE-RULE"
            finally:
                C.asked_operation = C_keep
        self.assertTrue(asked_by_a_thing(C.asked_operation))
        self.assertFalse(asked_by_a_thing(lambda bd, word, executed: (word, "the row's word")))          # the plant: the row's word asked as it is


class TestClasses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        C._load()

    def v(self, verdict, cite, read=()):
        return {"verdict": verdict, "cite": cite, "read": list(read), "axes": [], "detail": ""}

    def test_the_classes_and_same_as_two_counts(self):
        self.assertEqual(C.classify("OK", self.v("ALLOW", "R1"), [])[0:3:2], ("SAME", "BOTH ALLOW"))
        self.assertEqual(C.classify("REFUSED", self.v("REFUSE", "L4"), [])[0:3:2], ("NOT COMPARED", C.NOT_LISTED_PAIR))          # [SW6E-P0B R1, re-cut from ("SAME", "BOTH REFUSE")] a both-REFUSE pair is SAME only where a list names it as one law
        self.assertEqual(C.classify("REFUSED", self.v("REFUSE", "L4"), [], "gate.py:1", "AR-2")[2], C.NOT_LISTED_PAIR)          # [SW6E-P0C re-cut from [], "AR-2": the old site and the old rule are two arguments now]
        keep = C.LISTED_PAIRS
        try:
            C.LISTED_PAIRS = (("gate.py:1", "L4", "-"),)          # [SW6E-P0C re-cut from (("AR-2", "L4"),): a key is (old site, new cite, axis), never the old rule's name] the one edit that returns a listed key to SAME
            self.assertEqual(C.classify("REFUSED", self.v("REFUSE", "L4"), [], "gate.py:1", "AR-2")[0:3:2], ("SAME", "BOTH REFUSE"))
        finally:
            C.LISTED_PAIRS = keep
        self.assertEqual(C.classify("OK", self.v("REFUSE", "form:not-a-thing-of-the-axis"), [])[0], "DEPARTURE")
        self.assertEqual(C.classify("OK", self.v("REFUSE", "L4"), [])[0], "HOLE")
        self.assertEqual(C.classify("REFUSED", self.v("ALLOW", "R1"), [])[0], "DEPARTURE")
        self.assertEqual(C.classify("OK", self.v("ALLOW", "R1"), ["READ"])[0], "DEPARTURE")
        ax = {"actor": True, "operation": True, "object": True, "target": True, "sit.x": False}
        self.assertEqual(C.classify("OK", self.v("REFUSE", "L4", [("R9", ax)]), [])[0], "WAITS FOR THE READER, BY FORM")

    def test_the_two_counts_of_same_ride_with_the_group_count(self):
        rs = [{"class": "SAME", "same_kind": "BOTH ALLOW", "count": 5}, {"class": "SAME", "same_kind": "BOTH REFUSE", "count": 2}, {"class": "HOLE", "same_kind": "", "count": 3}]
        self.assertEqual(dict(C.same_two(rs)), {"BOTH ALLOW": 5, "BOTH REFUSE": 2})
        self.assertEqual(dict(C.counts_of(rs)), {"SAME": 7, "HOLE": 3})

    def test_a_kind_of_gap_is_named_for_each_class_but_same(self):
        self.assertIsNone(C.gap_kind({"class": "SAME"}))
        for r in ({"class": "HOLE", "reason": ""}, {"class": "DEPARTURE", "reason": "new REFUSE by form (not-a-thing-of-the-axis) on the object axis"}, {"class": "NOT COMPARED", "reason": "x", "step": "draft"}):
            self.assertTrue(C.gap_kind(r))


class TestCensus(unittest.TestCase):
    """a recorder's files made by hand: one process block with two worlds, one of them whole from the founding (276 rows) and a second act of a later class"""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="sw6e-test-")
        P, rowj = C.PROD, lambda n: [{"action": "A%d" % i, "actor": "owner", "object": "o%d" % i} for i in range(n)]
        rec = ["P\t1\t0\t\t", "W\tw1\t276\t%s\tGate" % P, "W\tw2\t276\tshort\tGate"]
        pay = [json.dumps({"P": 1, "parent": 0})]
        acts = [("w1", 276, "OP-A", "OK", rowj(2)), ("w1", 278, "OP-B", "REFUSED", rowj(1)), ("w1", 279, "OP-C", "OK", rowj(1)), ("w2", 276, "OP-D", "OK", rowj(1))]
        for w, n, op, ans, rows in acts:
            rec.append("A\t0\tGate\t%s\t%s\t%s\t%s\t%s\t%d" % (op, ans, "RULE" if ans == "REFUSED" else "", "src/g.py:1" if ans == "REFUSED" else "", w, n))
            pay.append(json.dumps({"depth": 0, "world": w, "count": n, "op": op, "actor": "owner", "params": {}, "answer": ans, "rule": "", "rows": rows}))
        write(os.path.join(self.d, "rec-test_x.tsv"), "\n".join(rec) + "\n")
        write(os.path.join(self.d, "pay-test_x.jsonl"), "\n".join(pay) + "\n")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_first_acts_are_the_acts_at_the_founding_row_count_in_a_production_world_only(self):
        got = [(b, a[3]) for b, _m, _bi, a, _pl in C.iter_first_acts(self.d)]
        self.assertEqual(got, [("I", "OP-A")])          # w2 was 'short' at first sight: not the production founding

    def test_groups_carry_the_count_and_a_later_class_takes_the_shortest_whole_world(self):
        G = C.group_first(self.d)
        self.assertEqual([(g["gid"], g["op"], g["count"]) for g in G], [("g000", "OP-A", 1)])
        later, none = C.later_class_worlds(self.d)
        self.assertEqual(sorted((r["op"], r["n_prior"], r["count"]) for r in later), [("OP-B", 1, 278), ("OP-C", 2, 279)])
        self.assertEqual([(k[0], gap) for k, gap in none], [("OP-D", False)])          # OP-D has no world: its only world was not the production founding

    def test_plant_a_world_with_a_gap_in_its_rows_is_not_a_whole_chain(self):
        # OP-C came at 279, but the record held 278 + 1 rows only if OP-B appended one: say it appended two, and the chain has a gap
        pay = read(os.path.join(self.d, "pay-test_x.jsonl")).split("\n")
        d = json.loads(pay[2])
        d["rows"] = d["rows"] + d["rows"]
        pay[2] = json.dumps(d)
        write(os.path.join(self.d, "pay-test_x.jsonl"), "\n".join(pay))
        later, none = C.later_class_worlds(self.d)
        self.assertEqual(sorted(r["op"] for r in later), ["OP-B"])          # OP-C's chain is no longer whole: no world
        self.assertIn("OP-C", [k[0] for k, _g in none])



class TestP0C(unittest.TestCase):
    """AWIG-SW6E PART 0C (archi :13373, :13374): a listed key is (the old gate's site, the new cite, the axis the new refusal names), never the old rule's name; LISTED_PAIRS is the head of archi's file, copied by command; the new refusal's detail stays on a pair-not-listed line; the kind sets that hold a thing are named. The A2 plants: the same old rule and new cite at another site is not SAME; a listed key on another axis is not SAME."""

    @classmethod
    def setUpClass(cls):
        C._load()

    def test_listed_pairs_are_the_fifteen_keys_of_the_head_of_archis_file(self):
        tsv = os.path.join(REPO, "planning", "method", "AWIG-THE-ACTS-THAT-BOTH-DECIDERS-REFUSE-JUDGED-BY-THE-OLD-SITE-AND-THE-NEW-CITE-2026-12-11.tsv")
        rows = [ln[4:].split("\t") for ln in read(tsv).split("\n") if re.match(r"^#   \S+\t\S+\t\S+\t\d+$", ln)]
        self.assertEqual(len(rows), 15)
        self.assertEqual(sum(int(r[3]) for r in rows), 35)
        self.assertEqual([tuple(r[:3]) for r in rows], list(C.LISTED_PAIRS))

    def test_the_key_is_the_old_site_the_new_cite_and_the_axis_never_the_old_rule(self):
        keep = C.LISTED_PAIRS
        try:
            C.LISTED_PAIRS = (("gate.py:1", "form:x-thing", "object"), ("gate.py:1", "L4", "-"))
            ok = {"verdict": "REFUSE", "cite": "form:x-thing", "axes": ["object"], "read": [], "detail": "d"}
            self.assertEqual(C.classify("REFUSED", ok, [], "gate.py:1", "AR-2")[0:3:2], ("SAME", "BOTH REFUSE"))
            self.assertEqual(C.classify("REFUSED", ok, [], "gate.py:1", "ANOTHER-RULE")[0:3:2], ("SAME", "BOTH REFUSE"))          # the old rule's name is not in the key
            self.assertNotEqual(C.classify("REFUSED", ok, [], "gate.py:2", "AR-2")[0], "SAME")          # PLANT a: the same old rule and new cite at another site is not SAME
            self.assertNotEqual(C.classify("REFUSED", dict(ok, axes=["actor"]), [], "gate.py:1", "AR-2")[0], "SAME")          # PLANT b: a listed key on another axis is not SAME
            l4 = {"verdict": "REFUSE", "cite": "L4", "axes": ["actor", "object"], "read": [], "detail": ""}
            self.assertEqual(C.classify("REFUSED", l4, [], "gate.py:1", "AR-2")[0:3:2], ("SAME", "BOTH REFUSE"))          # an L4 refusal names no axis: its key's axis is '-', whatever axes the point carries
        finally:
            C.LISTED_PAIRS = keep

    def test_the_pair_not_listed_keeps_the_new_refusals_detail(self):
        v = {"verdict": "REFUSE", "cite": "form:y-thing", "axes": ["object"], "read": [], "detail": "PLANT-DETAIL-TEXT"}
        cls_, why, kind = C.classify("REFUSED", v, [], "gate.py:9", "AR-2")
        self.assertEqual((cls_, kind), ("NOT COMPARED", C.NOT_LISTED_PAIR))
        self.assertIn("PLANT-DETAIL-TEXT", why)
        self.assertIn("gate.py:9", why)
        self.assertIn("form:y-thing", why)

    def test_the_kind_sets_that_hold_a_thing_are_named_by_their_own_names(self):
        self.assertEqual(C.kind_set_names(["class:rule", "class:x"], "object"), ["OBJ.rule", "OBJ.x"])
        self.assertEqual(C.kind_set_names(["class:rule"], "target"), ["TGT.rule"])


class TestP0B(unittest.TestCase):
    """AWIG-SW6E PART 0B, the A2 plants (variant B): the comparison asks only what it can compare. Each plant turns red on the tool as it stood before the change."""

    @classmethod
    def setUpClass(cls):
        C.CFG.update(copy=COPY, work=tempfile.mkdtemp(prefix="sw6e-test-"))
        C.copy_state(boot=False)
        cls.bd = C.S["BASE"]["I"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(C.CFG["work"], ignore_errors=True)
        C.S.clear()

    def test_plant_an_actor_with_no_birth_is_listed_and_never_given_a_class(self):
        g = {"gid": "t", "op": "ATTEST-ENGINE", "actor": "sw6e-unborn-actor", "answer": "OK", "rule": "", "site": ""}
        res = C.ask_and_classify(C.new_result(g, "I"), g, "I", self.bd, "sw6e-unborn-actor", "attestation", "engine", "engine", ["attestation"], [], "OK")
        self.assertEqual((res["class"], res["step"]), ("NOT COMPARED", "actor"), res["reason"])
        self.assertIn(C.NO_BIRTH_ACTOR, res["reason"])

    def test_plant_a_both_refuse_of_two_different_laws_is_not_same(self):
        v = {"verdict": "REFUSE", "cite": "L4", "axes": [], "read": [], "detail": ""}
        cls_, _why, kind = C.classify("REFUSED", v, [], "gate.py:1", "AR-2")          # [SW6E-P0C re-cut: the old site and the old rule are two arguments now]
        self.assertNotEqual(cls_, "SAME")
        self.assertEqual(kind, C.NOT_LISTED_PAIR)

    def test_plant_the_fresh_account_spelling_never_touches_the_detail_a(self):
        D = C.lf.Detailed
        rows = [{"actor": "SYSTEM", "action": "CREATE-ACCOUNT", "object": "a", "target": "a"},
                {"actor": "owner", "action": "WRITE-ACTIVITY", "object": "x1", "target": D("a", "INPUT")}]
        fresh = C.account_fresh_name("g144", self.bd["table"])
        self.assertNotIn(fresh, self.bd["table"].births)
        self.assertNotEqual(fresh, "a")
        out = C.account_rows("CREATE-ACCOUNT", rows, "a", fresh)
        self.assertEqual((out[0]["object"], out[0]["target"]), (fresh, fresh))
        self.assertEqual(out[1]["target"].value, "a")          # the detail a of the other act stays a

    def test_plant_a_recorded_thing_no_kind_set_holds_is_compared_and_listed_as_read_from_the_generator(self):
        g = {"gid": "t", "op": "ATTEST-ENGINE", "actor": "SYSTEM", "answer": "OK", "rule": "", "site": ""}
        res = C.ask_and_classify(C.new_result(g, "I"), g, "I", self.bd, "SYSTEM", "attestation", "engine", "engine", ["ATTEST-ENGINE", "attestation", "engine", "engine"], [], "OK")
        self.assertNotEqual(res["class"], "NOT COMPARED", res["reason"])
        self.assertIn("object:engine", res.get("kind_read", ""))


if __name__ == "__main__":
    unittest.main()
