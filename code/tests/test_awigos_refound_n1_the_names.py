# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a test that runs the rule-table tool's names part over a scratch copy of the founding pack and
# pins the bootstrap block of seven rows, the names block, the five moves of a labelled what-if pass, the checker that no name is used before it exists and none is created twice, the declared exceptions,
# and what each plant changes). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-N1 (the second re-mint) - THE NAMES PLAN (plan sha256 dd71c0d64d273630b8d517f80d1ded9e77e4085cda5ebfc32c27557ac109d328, 44 lines, the third re-mint, countersigned at board :8392 on archi's :8388; it supersedes 535c1338 of :8374).
The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py. This module REPLACES the pin module of the first re-mint (23 tests) under the same name and the same entry.

Every fact below was taken by command at the builder's hand (the evidence folder's re-cut2 folder: A0-census.txt, commands/) and is typed here by hand, never read back from the tool (rule 16).

  A0 PREMISES (the output of the earlier parts T2 to T6B, 1487 rows, over a copy of the pack):
  P0  the pack's row 1 is the owner founding the event store; the founder PC_RUNTIME is the object of no row (stop (f) does not fire).
  P1  the raw pack: 276 rows, exactly seven names used and created by no row; three names are created twice by the pack itself.
  P2  the earlier parts' output: 1487 rows, 192 names used and created by no row = 7 + 5 interim acts + 180 (21 bare words + 128 untyped input names + 31 untyped check-key names); T6B's 44 births are created rows.
  P3  four created names are created AFTER their first use (owner, BOOT-INT, CREATE-RULE, CREATE-RELATIONSHIP); P4 the creation graph has ONE cycle (BOOT-INT, CAP-IS-LAW, op:CREATE-RULE); P5 the BOOT-INT row cites ITSELF.
  P6  the translator refuses a cut beside an insert and puts several inserts before a row in line-id order; P7 T3's link row keeps the space of "instruction information".
  THE BUILT UNIT (the tool's --names --run, one run for the module):
  B1  the table: 187 lines R1213 to R1399, each preceded by its comment; the bootstrap, the names, the ids; the table's own check and its plants.
  B2  the output: 1674 rows; the bootstrap at 1 to 7; the 180 names at 8 to 187; the three moved rows at 188 to 190; the pack's row 1 at 191 with its payload; the five moves; MOVES.jsonl.
  B3  the checker: the FIVE declared exceptions (the fifth, on the ruling :8388, the BOOT-INT row citing itself, named and not general) and each use of them; the narrower list that leaves the one residual; variants A, B and C of :8371.
  B4  the plants (each changes the outcome of a live check); the law (the pack byte-equal, no old estate name).
"""
import copy
import hashlib
import importlib.util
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
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")
TRANSLATE = os.path.join(REPO, "tools", "refound", "translate.py")
TIME_CODEC = os.path.join(REPO, "tools", "refound", "time_codec.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md")

# typed by hand from the A0 census and the run
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
# sitting 5-1g: the earlier output's pack hash, row count and created-names count (57d142f6..., 1487, 533) are retired with test_p2_the_earlier_output_counts
RAW_ROWS, RAW_CREATED = 276, 273
RAW_UNBORN = {("action", "FOUND-STORE"): 1, ("action", "CREATE-ACTOR"): 2, ("actor", "PC_RUNTIME"): 275, ("action", "CREATE-INFO"): 31, ("action", "CREATE-TUNNEL"): 1,
              ("action", "CREATE-OP"): 99, ("action", "CREATE-VIEW"): 42}
EARLIER_UNBORN = 192
NATIVES = ("CREATE-OP", "CREATE-VIEW", "CREATE-INFO", "CREATE-ACTOR", "CREATE-TUNNEL", "FOUND-STORE")
FOUNDER = "PC_RUNTIME"
INTERIM_ACTS = ("found-name", "declare-input", "parameter", "declare-check", "found-blob")
BARE_WORDS = ("system", "governed-execution", "human", "root-instruction-authority", "instruction information", "active_rules", "actors", "resources", "permissions", "relationships",
              "op_definitions", "view_definitions", "rule_changing_acts", "acts_under_rules", "rules", "old_rules", "items", "active_items", "static_composite", "old_items", "old_relationships")
NAMES_BLOCK, NEW_ROWS = 180, 187                                                                      # 21 + 128 + 31 ; 7 + 180 (the output rows are the earlier output's + NEW_ROWS: read in the tests, no longer pinned at 1674)
FIRST_LINE = LAST_LINE = None                                                                          # sitting 5-1g: the first id of this part's lines is the one the CLI gave them (read from its TABLE.txt in setUpClass), not the old pin 1213 to 1399
CREATED_AFTER_USE = {"owner": (5, 1), "BOOT-INT": (21, 1), "op:CREATE-RULE": (422, 9), "op:CREATE-RELATIONSHIP": (596, 3)}      # name -> (created at, first used at) in the earlier output
PACK_DOUBLE_CREATIONS = ("pack:actor-classes", "pack:rule-errno", "pack:syscall-ops")
MOVE_ORDER = ("op:CREATE-RULE", "BOOT-INT", "owner", "CAP-IS-LAW", "op:CREATE-RELATIONSHIP")
MOVED_POSITIONS = {"op:CREATE-RULE": 188, "BOOT-INT": 189, "owner": 190, "CAP-IS-LAW": 193, "op:CREATE-RELATIONSHIP": 194}        # in the moved pack
SEAL_POSITION, SEAL_WAS = 191, 188
SELF_CITE_ROW = 189                                                                                    # the BOOT-INT row in the moved pack

SCRATCH = []


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-n1-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def rows_of(path):
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    return [r for s in d["steps"] for r in s["records"]]


def births_of(rows):
    b = {}
    for i, r in enumerate(rows, 1):
        o = r.get("object")
        if isinstance(o, str) and o not in b:
            b[o] = i
    return b


class Unit(unittest.TestCase):
    tg = None
    tr = None
    out = None
    pack_copy = None
    rc = None
    stdout = None
    raw = None
    earlier = None
    emoved = None
    pack_doc = prev_doc = doc_out = doc_moved = trail = plan = moves = move_recs = None
    table_text = comb_text = None

    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(PACK):
            raise unittest.SkipTest("no founding pack")
        d = scratch_dir()
        cls.pack_copy = os.path.join(d, "pack-copy.json")
        shutil.copyfile(PACK, cls.pack_copy)
        assert sha(cls.pack_copy) == PACK_SHA
        load("time_codec", TIME_CODEC)
        cls.tr = load("translate_n1c_test", TRANSLATE)
        cls.tg = load("table_gen_n1c_test", TOOL)
        cls.out = os.path.join(d, "out")
        paths = os.path.join(C1, "commands", "q4-paths.tsv")
        cls.inventory = paths
        cmd = [sys.executable, "-I", TOOL, "--pack", cls.pack_copy, "--q4", os.path.join(C1, "Q4.txt"), "--paths", paths, "--q3", os.path.join(C1, "commands", "q3-table.tsv"),
               "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", paths, "--out", cls.out, "--names", "--run"]
        p = subprocess.run(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        cls.rc = p.returncode
        cls.stdout = p.stdout.decode("utf-8", "replace")
        if cls.rc not in (0, 2):
            raise AssertionError("the names run did not finish (exit %d): %s" % (cls.rc, cls.stdout[-800:]))
        cls.raw = rows_of(cls.pack_copy)
        cls.earlier = rows_of(os.path.join(cls.out, "run-earlier", "pack-out.json"))
        cls.emoved = rows_of(os.path.join(cls.out, "run1", "pack-moved.json"))
        cls.pack_doc = cls.load_doc(cls.pack_copy)
        cls.prev_doc = cls.load_doc(os.path.join(cls.out, "run-earlier", "pack-out.json"))
        cls.doc_out = cls.load_doc(os.path.join(cls.out, "run1", "pack-out.json"))
        cls.doc_moved = cls.load_doc(os.path.join(cls.out, "run1", "pack-moved.json"))
        with open(os.path.join(cls.out, "run1", "trail.jsonl"), encoding="utf-8") as fh:
            cls.trail = [json.loads(x) for x in fh]
        global FIRST_LINE, LAST_LINE
        with open(os.path.join(cls.out, "TABLE.txt"), encoding="utf-8") as fh:
            FIRST_LINE = min(int(ln.split(" ")[0][1:]) for ln in fh.read().splitlines() if ln and not ln.startswith("#"))          # sitting 5-1g: the id the chain gave this part's first line
        LAST_LINE = FIRST_LINE + NEW_ROWS - 1
        cls.plan = cls.tg.n1_plan(cls.tg.all_rows(cls.prev_doc), cls.tg.all_rows(cls.pack_doc), FIRST_LINE)
        cls.moves = cls.tg.n1_moves(cls.tg.all_rows(cls.doc_out))
        cls.move_recs = cls.tg.n1_move_records(cls.tg.all_rows(cls.doc_out), cls.tg.all_rows(cls.doc_moved), cls.moves)
        with open(os.path.join(cls.out, "TABLE.txt"), encoding="utf-8") as fh:
            cls.table_text = fh.read()
        with open(os.path.join(cls.out, "COMBINED-TABLE.txt"), encoding="utf-8") as fh:
            cls.comb_text = fh.read()

    @classmethod
    def load_doc(cls, path):
        with open(path, "rb") as fh:
            return cls.tr.load_pack_bytes(fh.read())

    # ----------------------------------------------------------------------------------------------------------------------------- helpers
    def checks(self, doc_moved=None, doc_out=None, plan=None, moves=None, declared=None, prev_doc=None, trail=None):
        """The live checker over (a copy of) the output, with the five declared exceptions (declared=None) or a narrower tuple of tags."""
        recs = self.tg.n1_move_records(self.tg.all_rows(doc_out or self.doc_out), self.tg.all_rows(doc_moved or self.doc_moved), moves or self.moves) if moves else self.move_recs
        res, ledger = self.tg.verify_names_run(self.pack_doc, prev_doc or self.prev_doc, doc_out or self.doc_out, doc_moved or self.doc_moved, moves or self.moves, recs, trail or self.trail,
                                               plan or self.plan, (True, "eq"), (True, "same"), declared or self.tg.N1_SCAN_TAGS)
        return None, res, ledger

    def red_names(self, res):
        return [n for n, ok, _d in res if not ok]

    def mutated(self, fn):
        d = copy.deepcopy(self.doc_moved)
        rows = self.tg.all_rows(d)
        fn(d, rows)
        return d

    # ----------------------------------------------------------------------------------------------------------------------------- P0 to P7: the premises
    def test_p0_row_one_is_the_owner_founding_the_event_store(self):
        r1 = self.raw[0]
        self.assertEqual((r1["actor"], r1["action"], r1["object"], r1["rule_cited"]), ("owner", "FOUND-STORE", "event-store", "BOOT-INT"))
        self.assertEqual(sorted(r1["payload"]), ["act_shape", "ground", "hash_scheme", "key_binding", "row_order"])
        r2 = self.raw[1]
        self.assertEqual((r2["actor"], r2["action"], r2["object"]), (FOUNDER, "CREATE-ACTOR", "SYSTEM"))

    def test_p0_no_row_has_the_founder_as_its_object_so_stop_f_does_not_fire(self):
        self.assertNotIn(FOUNDER, births_of(self.raw))
        self.assertNotIn(FOUNDER, births_of(self.earlier))

    def test_p1_raw_pack_counts_and_the_seven_unborn_names(self):
        self.assertEqual((len(self.raw), len(births_of(self.raw))), (RAW_ROWS, RAW_CREATED))
        lf = self.tg._n1_lf()
        births = births_of(self.raw)
        found = {}
        for i, r in enumerate(self.raw, 1):
            for col, n in lf.row_names(r):
                if not self.tg.n1_cands(births, n):
                    found[(col, n)] = found.get((col, n), 0) + 1
        self.assertEqual(found, RAW_UNBORN)

    def test_p1_the_pack_creates_three_names_twice(self):
        doubles = self.tg.n1_double_creations(self.tg.all_rows(self.pack_doc))
        self.assertEqual(sorted(doubles), list(PACK_DOUBLE_CREATIONS))
        for n, pos in doubles.items():
            self.assertEqual(len(pos), 2)
            self.assertEqual(set(self.raw[p - 1]["action"] for p in pos), {"CREATE-INFO"})

    # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): test_p2_the_earlier_output_counts held three pins only, the row count (1487), the count of created names (533) and the pack hash (57d142f6...) of the earlier output, figures of an old list. The guards: the premise tests of this class that read the earlier output's properties (p2 unborn names, p3 created names used first, p4 the cycle) and the figures of the whole output at mgr's close run (the comparison on the kept recording).

    def test_p2_the_unborn_names_by_class_and_the_difference_against_the_plan(self):
        found, aside = self.tg.n1_unborn(self.earlier)
        names = [e["name"] for e in found]
        bare = [n for n in names if n in BARE_WORDS]
        param = [n for n in names if n.startswith("param:")]
        ckey = [n for n in names if n.startswith("check-key:")]
        self.assertEqual(sorted(bare), sorted(BARE_WORDS))
        self.assertEqual((len(bare), len(param), len(ckey), len(names)), (21, 128, 31, NAMES_BLOCK))
        self.assertEqual(sorted(n for n, _u, _f in aside["native"]), sorted(NATIVES))
        self.assertEqual([n for n, _u, _f in aside["founder"]], [FOUNDER])
        self.assertEqual(sorted(n for n, _u, _f in aside["interim"]), sorted(INTERIM_ACTS))
        self.assertEqual(EARLIER_UNBORN, NAMES_BLOCK + 7 + 5)
        self.assertEqual(NAMES_BLOCK - (21 + 125), 34)      # the plan's 21 + 125 against the driven 180: the 3 input names of T6 and the 31 check keys of T5
        for e in found:
            self.assertEqual(set(e["cols"]), {"target"}, e["name"])

    def test_p2_the_bare_words_are_the_union_of_t3s_unborn_lists(self):
        union = []
        for s in self.tg.LINK_SPECS:
            union += list(s.unborn)
        self.assertEqual(sorted(union), sorted(BARE_WORDS))

    def test_p2_t6bs_births_are_created_rows_and_not_in_the_block(self):
        births = births_of(self.earlier)
        labels = [n for n in births if n.startswith("label:")]
        self.assertEqual(len(labels), 37)
        names = set(e["name"] for e in self.tg.n1_unborn(self.earlier)[0])
        self.assertFalse(names & set(labels))
        self.assertGreaterEqual(sum(1 for r in self.earlier if r.get("action") == "found-name" and r.get("object", "").startswith(("label:", "param:"))), 44)

    def test_p3_created_names_used_before_their_creating_row(self):
        lf = self.tg._n1_lf()
        births = births_of(self.earlier)
        early = {}
        for i, r in enumerate(self.earlier, 1):
            for col, n in lf.row_names(r):
                for c in self.tg.n1_cands(births, n):
                    if i < births[c]:
                        e = early.setdefault(c, [births[c], i])
                        e[1] = min(e[1], i)
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the positions (created at, first used at) in the earlier output (422 and 596 for the two later names), figures that move with every row an earlier part adds. Kept: the four names, each created after the row that first uses it.
        self.assertEqual(set(early), set(CREATED_AFTER_USE))
        self.assertTrue(all(v[0] > v[1] for v in early.values()), early)
        self.assertLessEqual(len(early), 5)

    def test_p4_the_creation_graph_has_one_cycle_of_three_names(self):
        rows = self.earlier
        births = births_of(rows)
        lf = self.tg._n1_lf()
        skip = set(NATIVES) | set(INTERIM_ACTS) | {FOUNDER}
        graph = {}
        for n, b in births.items():
            deps = set()
            for col, u in lf.row_names(rows[b - 1]):
                if col == "object" or u in skip:
                    continue
                c = self.tg.n1_cands(births, u)
                if len(c) == 1 and c[0] != n:
                    deps.add(c[0])
            graph[n] = deps
        sccs = []
        index, low, stack, on, counter = {}, {}, [], set(), [0]
        sys.setrecursionlimit(10000)

        def visit(v):
            index[v] = low[v] = counter[0]
            counter[0] += 1
            stack.append(v)
            on.add(v)
            for w in graph.get(v, ()):
                if w not in index:
                    visit(w)
                    low[v] = min(low[v], low[w])
                elif w in on:
                    low[v] = min(low[v], index[w])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = stack.pop()
                    on.discard(w)
                    comp.append(w)
                    if w == v:
                        break
                sccs.append(sorted(comp))
        for v in graph:
            if v not in index:
                visit(v)
        self.assertEqual([c for c in sccs if len(c) > 1], [["BOOT-INT", "CAP-IS-LAW", "op:CREATE-RULE"]])

    def test_p5_the_boot_int_row_cites_itself_and_it_is_the_only_row_that_cites_or_acts_on_itself(self):
        selfs = [(i, r["action"], r["object"]) for i, r in enumerate(self.earlier, 1) if r.get("rule_cited") == r.get("object") or r.get("actor") == r.get("object") or r.get("action") == r.get("object")]
        self.assertEqual(selfs, [(21, "CREATE-RULE", "BOOT-INT")])
        self.assertEqual(self.earlier[20]["rule_cited"], "BOOT-INT")

    def test_p6_the_translator_refuses_a_cut_beside_an_insert(self):
        rt = self.tr.rule_table
        doc = {"steps": [{"records": [{"actor": "a", "action": "X", "object": "A"}, {"actor": "a", "action": "X", "object": "B"}]}]}
        lines = rt.parse_table('R1 IF object is A THEN INSERT AFTER row WITH {"actor":"a","action":"Y","object":"A-child"}\nR2 IF object is A THEN CUT row\n')
        with self.assertRaises(self.tr.Refusal) as ctx:
            self.tr.translate(doc, lines)
        self.assertIn("inserts beside a row the other removes", str(ctx.exception))

    def test_p6_the_translator_puts_several_inserts_before_a_row_in_line_id_order(self):
        rt = self.tr.rule_table
        doc = {"steps": [{"records": [{"actor": "a", "action": "X", "object": "A"}, {"actor": "a", "action": "FOUND", "object": "B"}]}]}
        lines = rt.parse_table('R1 IF action is FOUND THEN INSERT BEFORE row WITH {"actor":"a","action":"Y","object":"first"}\nR2 IF action is FOUND THEN INSERT BEFORE row WITH {"actor":"a","action":"Y","object":"second"}\n')
        new, _trail = self.tr.translate(doc, lines)
        self.assertEqual([r["object"] for s in new["steps"] for r in s["records"]], ["A", "first", "second", "B"])

    def test_p7_the_t3_link_row_keeps_the_space_and_the_written_form_refuses_it(self):
        rows = [r for r in self.earlier if r.get("target") == "instruction information"]
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["action"], rows[0]["object"]), ("CREATE-RELATIONSHIP", "owner-tunnel"))
        lf = self.tg._n1_lf()
        self.assertIsNotNone(lf._check_name("instruction information"))
        self.assertIsNone(lf._check_name("instruction-information"))

    # ----------------------------------------------------------------------------------------------------------------------------- B1: the table
    def test_b1_the_run_is_green_all_14_checks_with_the_five_exceptions(self):
        self.assertEqual(self.rc, 0)
        self.assertEqual([ln for ln in self.stdout.splitlines() if ln.startswith("RED ")], [])
        self.assertEqual(sum(1 for ln in self.stdout.splitlines() if ln.startswith("PASS ")), 14)
        self.assertNotIn("REFUSED", self.stdout)
        self.assertIn("E5 the one rule row that cites its own object, BOOT-INT's creation (1)", self.stdout)

    def test_b1_the_table_has_187_lines_each_with_its_comment_and_the_ids_follow_part_five(self):
        lines = [ln for ln in self.table_text.splitlines() if ln and not ln.startswith("#")]
        self.assertEqual(len(lines), NEW_ROWS)
        ids = [ln.split(" ")[0] for ln in lines]
        self.assertEqual(ids, ["R%03d" % k for k in range(FIRST_LINE, LAST_LINE + 1)])
        self.assertEqual(len(ids), LAST_LINE - FIRST_LINE + 1)
        self.assertEqual(self.tg.check_names_table_text(self.table_text, self.plan, {}), [])
        text = self.table_text.splitlines()
        for i, ln in enumerate(text):
            if ln and not ln.startswith("#"):
                self.assertTrue(text[i - 1].startswith("# " + ln.split(" ")[0] + " | ids - | "), ln[:40])
        for ln in lines:
            self.assertIn(' THEN INSERT BEFORE row WITH {"actor":"PC_RUNTIME","action":"', ln)
            self.assertTrue(ln.startswith(ln.split(" ")[0] + ' IF action is FOUND-STORE AND object is "event-store" THEN INSERT BEFORE row'))

    def test_b1_every_comment_names_the_ruling_and_the_class_or_the_first_use(self):
        comments = [ln for ln in self.table_text.splitlines() if ln.startswith("# R")]
        self.assertEqual(len(comments), NEW_ROWS)
        for c in comments[:7]:
            self.assertIn("ruling: :8306 |", c)
        for c in comments[7:]:
            self.assertIn("treatment: FOUND-NAME", c)
            self.assertIn("class: ", c)
            self.assertIn("first at row ", c)
            self.assertIn("NO type detail", c)
            self.assertIn(":8371 (2)", c)

    def test_b1_the_combined_table_ends_with_this_parts_lines(self):
        own = [ln for ln in self.comb_text.splitlines() if ln and not ln.startswith("#") and int(ln.split(" ")[0][1:]) >= FIRST_LINE]
        self.assertEqual(own, [ln for ln in self.table_text.splitlines() if ln and not ln.startswith("#")])

    def test_b1_the_founder_row_and_the_six_natives_are_written_as_ruled(self):
        lines = [ln for ln in self.table_text.splitlines() if ln and not ln.startswith("#")][:7]
        tmpl = [json.loads(ln.split(" WITH ", 1)[1]) for ln in lines]
        self.assertEqual(tmpl[0], {"actor": FOUNDER, "action": "FOUND-STORE", "object": FOUNDER})
        for t, n in zip(tmpl[1:], NATIVES):
            self.assertEqual(t, {"actor": FOUNDER, "action": "CREATE-OP", "object": n})

    def test_b1_the_names_are_those_the_census_finds_in_the_order_of_their_first_use(self):
        lines = [ln for ln in self.table_text.splitlines() if ln and not ln.startswith("#")][7:]
        got = [json.loads(ln.split(" WITH ", 1)[1])["object"] for ln in lines]
        found, _a = self.tg.n1_unborn(self.earlier)
        self.assertEqual(got, [e["name"] if e["name"] != "instruction information" else "instruction-information" for e in found])
        self.assertEqual(len(got), NAMES_BLOCK)
        self.assertEqual(len(set(got)), NAMES_BLOCK)
        self.assertEqual(got[0], "system")
        self.assertEqual(got[4], "instruction-information")
        firsts = [e["first"] for e in found]
        self.assertEqual(firsts, sorted(firsts))

    def test_b1_no_name_row_carries_a_type_a_rule_or_a_payload(self):
        for ln in [x for x in self.table_text.splitlines() if x and not x.startswith("#")]:
            t = json.loads(ln.split(" WITH ", 1)[1])
            self.assertEqual(sorted(t), ["action", "actor", "object"])

    def test_b1_the_respelling_is_one_constant_and_the_space_name_is_not_born(self):
        births = births_of(self.emoved)
        self.assertIn("instruction-information", births)
        self.assertNotIn("instruction information", births)
        self.assertEqual(self.tg.N1_RESPELL, {"instruction information": "instruction-information"})

    # ----------------------------------------------------------------------------------------------------------------------------- B2: the output
    def test_b2_the_output_counts_and_hashes(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the output row count (1674) and of the two pack hashes (pack-out 8ee4428f..., pack-moved dcc6fb0c...), the figures of an old list. Kept: this part adds exactly its NEW_ROWS rows to the earlier output and the moved pack has as many rows as the output; the figures of the whole output are the comparison's at mgr's close run.
        self.assertEqual(len(self.tg.all_rows(self.doc_out)), len(self.tg.all_rows(self.prev_doc)) + NEW_ROWS)
        self.assertEqual(len(self.emoved), len(self.tg.all_rows(self.doc_out)))
        for f in ("pack-out.json", "trail.jsonl", "pack-moved.json", "MOVES.jsonl"):
            self.assertEqual(sha(os.path.join(self.out, "run1", f)), sha(os.path.join(self.out, "run2", f)), f)

    def test_b2_the_bootstrap_rows_and_their_births(self):
        e = self.emoved
        self.assertEqual(e[0], {"actor": FOUNDER, "action": "FOUND-STORE", "object": FOUNDER})
        for i, n in enumerate(NATIVES, 2):
            self.assertEqual(e[i - 1], {"actor": FOUNDER, "action": "CREATE-OP", "object": n})
        b = births_of(e)
        self.assertEqual(b[FOUNDER], 1)
        self.assertEqual([b[n] for n in NATIVES], [2, 3, 4, 5, 6, 7])

    def test_b2_the_names_block_follows_at_once_then_the_three_moved_rows_then_the_sealing_row(self):
        e = self.emoved
        names = [r["object"] for r in e[7:187]]
        self.assertEqual(len(names), NAMES_BLOCK)
        for r in e[7:187]:
            self.assertEqual(r["action"], "found-name")
            self.assertEqual(r["actor"], FOUNDER)
        self.assertEqual([r["object"] for r in e[187:190]], ["op:CREATE-RULE", "BOOT-INT", "owner"])
        seal = e[SEAL_POSITION - 1]
        self.assertEqual((seal["actor"], seal["action"], seal["object"], seal["rule_cited"]), ("owner", "FOUND-STORE", "event-store", "BOOT-INT"))
        self.assertEqual(json.dumps(seal["payload"], sort_keys=True), json.dumps(self.raw[0]["payload"], sort_keys=True))
        self.assertEqual(e[SEAL_POSITION], self.tg.all_rows(self.doc_out)[SEAL_WAS])        # the row after it is the row that followed it in the translator's output

    def test_b2_rows_without_a_rule_cited_are_exactly_the_187_of_this_part(self):
        no_cite = [i for i, r in enumerate(self.emoved, 1) if "rule_cited" not in r]
        self.assertEqual(no_cite, list(range(1, NEW_ROWS + 1)))
        for r in self.emoved[:NEW_ROWS]:
            self.assertNotIn("payload", r)
            self.assertNotIn("target", r)

    def test_b2_the_translators_output_is_the_earlier_output_with_the_187_inserted_before_row_one(self):
        out = self.tg.all_rows(self.doc_out)
        self.assertEqual(out[NEW_ROWS:], self.earlier)
        self.assertEqual(out[:NEW_ROWS], self.emoved[:NEW_ROWS])
        self.assertEqual(self.tg.n1_oracle(self.prev_doc, self.plan), self.doc_out)
        self.assertEqual(self.tg.n1_remove_head(self.doc_out, self.plan), self.prev_doc)

    def test_b2_the_trail_names_each_insert_and_the_other_parts_lines_are_the_same(self):
        summary = self.trail[0]
        self.assertEqual((summary["rows_in"], summary["rows_out"], summary["rows_cut"], summary["rows_folded"], summary["steps_left_empty"]), (276, len(self.tg.all_rows(self.doc_out)), 0, 0, 0))
        self.assertEqual((summary["dead_lines"], summary["inert_lines"]), ([], []))
        mine = [r for r in self.trail[1:] if r.get("kind") == "insert" and int(r["line"][1:]) >= FIRST_LINE]
        self.assertEqual(len(mine), NEW_ROWS)
        self.assertEqual(sorted(r["line"] for r in mine), ["R%03d" % k for k in range(FIRST_LINE, LAST_LINE + 1)])

    # ----------------------------------------------------------------------------------------------------------------------------- the moves
    def test_b2_five_moves_stand_where_variant_c_puts_them(self):
        self.assertEqual([m["name"] for m in self.moves], list(MOVE_ORDER))
        self.assertTrue(all(m["moved"] for m in self.moves))
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the five old positions in the translator's output (609, 208, 192, 204, 783), a figure of an old list that moves with every row an earlier part adds before them. The guards: the moved pack's own positions below (MOVED_POSITIONS, in the early rows) and the inverse test (test_b2_no_other_row_moves_the_inverse_gives_the_earlier_output_back).
        self.assertEqual(dict((r["name"], r["row_now"]) for r in self.move_recs), MOVED_POSITIONS)
        e = self.emoved
        for n, p in MOVED_POSITIONS.items():
            self.assertEqual(e[p - 1]["object"], n)
        # op:CREATE-RULE, BOOT-INT and owner stand just before the sealing row (their first use); CAP-IS-LAW and op:CREATE-RELATIONSHIP just before the first link row
        self.assertEqual([e[p - 1]["object"] for p in range(188, 192)], ["op:CREATE-RULE", "BOOT-INT", "owner", "event-store"])
        self.assertEqual([e[p - 1]["object"] for p in range(192, 196)], ["SYSTEM", "CAP-IS-LAW", "op:CREATE-RELATIONSHIP", "SYSTEM"])
        self.assertEqual((e[194]["action"], e[194]["target"]), ("CREATE-RELATIONSHIP", "system"))

    def test_b2_what_each_moved_row_cites(self):
        cites = dict((r["name"], r["cites"]) for r in self.move_recs)
        self.assertEqual(cites, {"op:CREATE-RULE": "CAP-IS-LAW", "BOOT-INT": "BOOT-INT", "owner": "BOOT-INT", "CAP-IS-LAW": "BOOT-INT", "op:CREATE-RELATIONSHIP": "CAP-IS-LAW"})
        self.assertEqual(dict((r["name"], r["cites_itself"]) for r in self.move_recs), {"op:CREATE-RULE": False, "BOOT-INT": True, "owner": False, "CAP-IS-LAW": False, "op:CREATE-RELATIONSHIP": False})

    def test_b2_moves_jsonl_is_the_records_and_the_table_carries_the_block(self):
        with open(os.path.join(self.out, "MOVES.jsonl"), "rb") as fh:
            raw = fh.read()
        self.assertEqual(raw, self.tg.move_records_bytes(self.move_recs))
        recs = [json.loads(x) for x in raw.decode("utf-8").splitlines()]
        self.assertEqual([r["move"] for r in recs], [1, 2, 3, 4, 5])
        self.assertEqual(self.table_text.count("# MOVE "), 5)
        self.assertIn("ITSELF: the one rule row that cites its own object, the declared exception E5", self.table_text)

    def test_b2_no_other_row_moves_the_inverse_gives_the_earlier_output_back(self):
        self.assertTrue(self.tg._n1_inverse_ok(self.emoved[NEW_ROWS:], self.moves, self.earlier, NEW_ROWS))
        self.assertEqual(sorted(json.dumps(r, sort_keys=True) for r in self.emoved), sorted(json.dumps(r, sort_keys=True) for r in self.tg.all_rows(self.doc_out)))
        keep = [r for i, r in enumerate(self.tg.all_rows(self.doc_out), 1) if i not in set(m["was"] for m in self.moves)]          # sitting 5-1g: the five rows' old positions as the tool found them (they were the pinned 609, 208, 192, 204, 783)
        moved_set = set(MOVED_POSITIONS.values())
        self.assertEqual([r for i, r in enumerate(self.emoved, 1) if i not in moved_set], keep)

    def test_b2_the_moved_rows_changed_step_and_nothing_else_did(self):
        steps_out = [(s["step"], len(s["records"])) for s in self.doc_out["steps"]]
        steps_mov = [(s["step"], len(s["records"])) for s in self.doc_moved["steps"]]
        self.assertEqual([s for s, _n in steps_out], [s for s, _n in steps_mov])
        diff = [(a, b) for a, b in zip(steps_out, steps_mov) if a != b]
        self.assertGreaterEqual(len(diff), 1)
        self.assertEqual(sum(n for _s, n in steps_out), sum(n for _s, n in steps_mov))

    # ----------------------------------------------------------------------------------------------------------------------------- B3: the checker
    def test_b3_the_checker_finds_no_residual_with_the_five_exceptions(self):
        viol, used = self.tg.n1_violations(self.emoved)
        self.assertEqual(viol, [])
        self.assertEqual(sorted(used), ["E1", "E2", "E3", "E5", "INTERIM"])
        self.assertEqual(used["E5"], [(SELF_CITE_ROW, "rule_cited", "BOOT-INT")])

    def test_b3_the_four_exception_list_of_the_second_re_mint_leaves_exactly_the_one_residual(self):
        viol, used = self.tg.n1_violations(self.emoved, ("E1", "E2", "E3"))
        self.assertEqual([(v["name"], v["pos"], v["col"], v["created"]) for v in viol], [("BOOT-INT", SELF_CITE_ROW, "rule_cited", SELF_CITE_ROW)])
        self.assertNotIn("E5", used)

    def test_b3_the_declared_exceptions_are_used_where_declared_and_only_there(self):
        viol, used = self.tg.n1_violations(self.emoved)
        self.assertEqual(used["E1"], [(1, "actor", FOUNDER), (1, "action", "FOUND-STORE")])
        self.assertEqual(used["E2"], [(2, "action", "CREATE-OP")])
        self.assertEqual(used["E3"], [(188, "rule_cited", "CAP-IS-LAW")])
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the count of the interim uses (1244), a figure of an old list. The guard: the two lines below (the acts that use it are the five declared, in the action column only) and the checker's exception check (test_b3_the_real_checker_passes_all_14_checks).
        self.assertEqual(set(n for _p, _c, n in used["INTERIM"]), set(INTERIM_ACTS))
        self.assertEqual(set(c for _p, c, _n in used["INTERIM"]), {"action"})
        self.assertEqual([t for t, _w, _y in self.tg.N1_EXCEPTIONS], ["E1", "E2", "E3", "E4", "E5"])
        self.assertEqual(self.tg.N1_SELF_CITE, ("CREATE-RULE", "BOOT-INT", "rule_cited", "BOOT-INT"))
        self.assertEqual(self.tg.N1_SCAN_TAGS, ("E1", "E2", "E3", "E5"))

    def test_b3_the_pack_doubles_are_listed_and_none_is_this_parts(self):
        doubles = self.tg.n1_double_creations(self.emoved)
        self.assertEqual(sorted(doubles), list(PACK_DOUBLE_CREATIONS))
        for ln in self.plan["lines"]:
            self.assertEqual(len(self.tg.n1_creation_counts(self.emoved, ln["tmpl"]["object"])), 1, ln["name"])

    def test_b3_variants_a_b_and_c_of_the_ruling_under_the_strict_checker(self):
        rows = self.tg.all_rows(self.doc_out)
        births = self.tg.n1_births(rows)
        fu = dict((n, self.tg.n1_first_use(rows, n, births)) for n in MOVE_ORDER)

        def run(order, anchors, declared=("E1", "E2", "E3")):
            mv = [{"name": n, "was": births[n], "anchor": anchors[n], "moved": anchors[n] < births[n]} for n in order]
            v, _u = self.tg.n1_violations(self.tg.all_rows(self.tg.n1_apply_moves(self.doc_out, mv)), declared)
            return sorted(set((x["name"]) for x in v)), len(v)
        a = dict(fu)
        self.assertEqual(run(["BOOT-INT", "owner", "op:CREATE-RULE", "op:CREATE-RELATIONSHIP"], a), (["BOOT-INT", "CAP-IS-LAW", "CREATE-RULE"], 3))
        b = dict(a)
        b["op:CREATE-RULE"] = fu["BOOT-INT"]
        self.assertEqual(run(["op:CREATE-RULE", "BOOT-INT", "owner", "op:CREATE-RELATIONSHIP"], b), (["BOOT-INT", "CAP-IS-LAW"], 2))
        c = dict(b)
        c["CAP-IS-LAW"] = fu["op:CREATE-RELATIONSHIP"]
        self.assertEqual(run(list(MOVE_ORDER), c), (["BOOT-INT"], 1))
        self.assertEqual(run(list(MOVE_ORDER), c, self.tg.N1_SCAN_TAGS), ([], 0))

    def test_b3_the_unmoved_output_reds_the_check_with_the_four_late_creating_rows(self):
        viol, _u = self.tg.n1_violations(self.tg.all_rows(self.doc_out))
        self.assertEqual(sorted(set(v["name"] for v in viol)), ["BOOT-INT", "CREATE-RELATIONSHIP", "CREATE-RULE", "owner"])
        self.assertGreater(len(viol), 100)

    def test_b3_the_real_checker_passes_all_14_checks(self):
        _d, res, _l = self.checks()
        self.assertEqual(self.red_names(res), [])
        self.assertEqual(len(res), 14)

    def test_b3_with_the_four_exception_list_only_the_order_check_is_red(self):
        _d, res, ledger = self.checks(declared=("E1", "E2", "E3"))
        reds = self.red_names(res)
        self.assertEqual(len(reds), 2)
        self.assertTrue(reds[0].startswith("(ii) THE ORDER CHECK"))
        self.assertTrue(reds[1].startswith("THE EXCEPTIONS"))          # E5 is declared by the check but the narrower scan did not use it
        self.assertEqual([(v["name"], v["pos"]) for v in ledger["viol"]], [("BOOT-INT", SELF_CITE_ROW)])

    # ----------------------------------------------------------------------------------------------------------------------------- B4: the plants (each run on the live checker over a copy; the control is green)
    def test_plant_1_a_creating_row_placed_after_its_first_use_reds_the_order_check(self):
        def fn(d, rows):
            owner = [r for r in rows if r.get("object") == "owner" and r.get("action") == "CREATE-ACTOR"][0]
            step = [s for s in d["steps"] if any(r is owner for r in s["records"])][0]
            step["records"].remove(owner)
            seal = [s for s in d["steps"] if any(r.get("action") == "FOUND-STORE" and r.get("object") == "event-store" for r in s["records"])][0]
            j = [k for k, r in enumerate(seal["records"]) if r.get("object") == "event-store"][0]
            seal["records"].insert(j + 1, owner)
        d = self.mutated(fn)
        _x, res, ledger = self.checks(doc_moved=d)
        self.assertIn("(ii)", " ".join(self.red_names(res))[:400])
        self.assertTrue(any(v["name"] == "owner" for v in ledger["viol"]))

    def test_plant_2_a_name_created_twice_reds_the_second_creation_check(self):
        def fn(d, rows):
            human = [r for r in rows if r.get("object") == "human" and r.get("action") == "found-name"][0]
            step = [s for s in d["steps"] if any(r is human for r in s["records"])][0]
            step["records"].insert(step["records"].index(human) + 1, copy.deepcopy(human))
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        reds = self.red_names(res)
        self.assertTrue(any(n.startswith("none of this part's") for n in reds), reds)

    def test_plant_3_a_name_left_out_of_the_table_reds_the_census_check(self):
        lines = self.comb_text.split("\n")
        keep = []
        k = 0
        while k < len(lines):
            if lines[k].startswith("# R") and k + 1 < len(lines) and '"object":"human"' in lines[k + 1] and lines[k + 1].startswith("R") and "found-name" in lines[k + 1]:
                k += 2
                continue
            keep.append(lines[k])
            k += 1
        self.assertEqual(len(keep), len(lines) - 2)
        d = scratch_dir()
        tpath = os.path.join(d, "table.txt")
        with open(tpath, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(keep))
        _t, trail, doc_out = self.tg.run_scratch(self.pack_copy, tpath, self.inventory, os.path.join(d, "o"))
        mv = self.tg.n1_moves(self.tg.all_rows(doc_out))
        doc_mv = self.tg.n1_apply_moves(doc_out, mv)
        recs = self.tg.n1_move_records(self.tg.all_rows(doc_out), self.tg.all_rows(doc_mv), mv)
        res, _l = self.tg.verify_names_run(self.pack_doc, self.prev_doc, doc_out, doc_mv, mv, recs, trail, self.plan, (True, "eq"), (True, "same"))
        reds = self.red_names(res)
        self.assertTrue(any(n.startswith("(i) EVERY NAME") for n in reds), reds)
        self.assertTrue(any(n.startswith("(ii)") for n in reds), reds)

    def test_plant_4_a_line_without_its_comment_reds_the_tables_own_check(self):
        lines = self.table_text.split("\n")
        j = [k for k, ln in enumerate(lines) if ln.startswith("R1220 ")][0]
        self.assertTrue(lines[j - 1].startswith("# R1220 |"))
        text = "\n".join(lines[:j - 1] + lines[j:])
        problems = self.tg.check_names_table_text(text, self.plan, {})
        self.assertTrue(any("R1220 has no reasoning comment" in p for p in problems), problems)
        self.assertEqual(self.tg.check_names_table_text(self.table_text, self.plan, {}), [])

    def test_plant_5_swapped_bootstrap_rows_red_the_position_check(self):
        def fn(d, rows):
            rows_step = d["steps"][0]["records"]
            rows_step[2], rows_step[3] = rows_step[3], rows_step[2]
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        self.assertTrue(any(n.startswith("(iv)") for n in self.red_names(res)), self.red_names(res))

    def test_plant_6_a_changed_sealing_payload_reds_the_position_check(self):
        def fn(d, rows):
            seal = [r for r in rows if r.get("object") == "event-store"][0]
            seal["payload"] = dict(seal["payload"], ground="changed")
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        self.assertTrue(any(n.startswith("(iv)") for n in self.red_names(res)), self.red_names(res))

    def test_plant_7_a_second_self_reference_reds_the_second_creation_check(self):
        def fn(d, rows):
            d["steps"][0]["records"].append({"actor": FOUNDER, "action": "CREATE-OP", "object": "CREATE-OP", "rule_cited": "BOOT-INT"})
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        self.assertTrue(any(n.startswith("none of this part's") for n in self.red_names(res)), self.red_names(res))

    def test_plant_7b_an_exception_that_is_not_used_reds_the_exceptions_check(self):
        """op:CREATE-RULE no longer cites CAP-IS-LAW: the declared exception E3 is used 0 times, not once, and the check names it."""
        def fn(d, rows):
            [r for r in rows if r.get("object") == "op:CREATE-RULE" and r.get("action") == "CREATE-OP"][0]["rule_cited"] = "BOOT-INT"
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        reds = [(n, dt) for n, ok, dt in res if not ok]
        self.assertTrue(any(n.startswith("THE EXCEPTIONS") and "E3 used 0 times" in dt for n, dt in reds), reds)

    def test_plant_8_a_rule_cited_on_a_names_row_reds_the_block_check(self):
        def fn(d, rows):
            rows[40]["rule_cited"] = "BOOT-INT"
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        reds = self.red_names(res)
        self.assertTrue(any(n.startswith("the rows of this part hold only") for n in reds), reds)
        self.assertTrue(any(n.startswith("THE EXCEPTIONS") for n in reds), reds)

    def test_plant_9_a_row_that_is_not_moved_reds_the_order_check(self):
        mv = copy.deepcopy(self.moves)
        for m in mv:
            if m["name"] == "BOOT-INT":
                m["moved"] = False
        d = self.tg.n1_apply_moves(self.doc_out, mv)
        _x, res, ledger = self.checks(doc_moved=d, moves=mv)
        self.assertTrue(any(n.startswith("(ii)") for n in self.red_names(res)))
        self.assertTrue(any(v["name"] == "BOOT-INT" for v in ledger["viol"]))

    def test_plant_10_the_founder_as_the_object_of_a_pack_row_stops_the_plan(self):
        rows = copy.deepcopy(self.tg.all_rows(self.pack_doc))
        rows[5]["object"] = FOUNDER
        with self.assertRaises(self.tg.Refusal) as ctx:
            self.tg.n1_plan(self.earlier, rows, FIRST_LINE)
        self.assertIn("plan stop (f)", str(ctx.exception))

    def test_plant_11_a_sealing_row_that_is_not_the_packs_row_one_stops_the_plan(self):
        rows = copy.deepcopy(self.tg.all_rows(self.pack_doc))
        rows[0], rows[1] = rows[1], rows[0]
        with self.assertRaises(self.tg.Refusal):
            self.tg.n1_plan(self.earlier, rows, FIRST_LINE)

    def test_plant_12_a_missing_native_stops_the_plan(self):
        rows = [r for r in self.earlier if r.get("action") != "CREATE-TUNNEL"]
        with self.assertRaises(self.tg.Refusal):
            self.tg.n1_plan(rows, self.tg.all_rows(self.pack_doc), FIRST_LINE)

    def test_plant_13_a_names_row_made_a_pack_row_creating_the_same_name_reds_the_twice_check(self):
        """A pack-style creating row for a name the block already created (CREATE-INFO of system) is a second creation of this part's name."""
        def fn(d, rows):
            d["steps"][0]["records"].append({"actor": FOUNDER, "action": "CREATE-INFO", "object": "system", "rule_cited": "BOOT-INT", "payload": {}})
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        self.assertTrue(any(n.startswith("none of this part's") for n in self.red_names(res)), self.red_names(res))

    def test_plant_14_a_relationship_row_whose_object_is_a_name_is_not_a_second_creation(self):
        """The control of plant 13: a relationship row (not a creation) with the name as its object leaves the twice check green."""
        def fn(d, rows):
            d["steps"][0]["records"].append({"actor": FOUNDER, "action": "CREATE-RELATIONSHIP", "object": "system", "target": "human", "rule_cited": "BOOT-INT", "payload": {"geometry": "IN"}})
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        self.assertFalse(any(n.startswith("none of this part's") for n in self.red_names(res)), self.red_names(res))

    def test_plant_15_a_general_self_citing_row_still_reds(self):
        """E5 is named, not general: another rule row (CAP-IS-LAW) that cites its own object is a use at its creating row and the order check names it."""
        def fn(d, rows):
            [r for r in rows if r.get("object") == "CAP-IS-LAW" and r.get("action") == "CREATE-RULE"][0]["rule_cited"] = "CAP-IS-LAW"
        d = self.mutated(fn)
        _x, res, ledger = self.checks(doc_moved=d)
        self.assertTrue(any(n.startswith("(ii)") for n in self.red_names(res)), self.red_names(res))
        self.assertEqual([v["name"] for v in ledger["viol"]], ["CAP-IS-LAW"])
        self.assertEqual(self.red_names(self.checks()[1]), [])          # the control: the unchanged output is green

    def test_plant_16_boot_int_row_changed_to_another_act_loses_the_exception(self):
        """The exception names the act too: the BOOT-INT row as a CREATE-INFO row citing itself is not E5."""
        def fn(d, rows):
            [r for r in rows if r.get("object") == "BOOT-INT" and r.get("action") == "CREATE-RULE"][0]["action"] = "CREATE-INFO"
        d = self.mutated(fn)
        _x, res, ledger = self.checks(doc_moved=d)
        self.assertTrue(any(n.startswith("(ii)") for n in self.red_names(res)), self.red_names(res))
        self.assertTrue(any(v["name"] == "BOOT-INT" and v["col"] == "rule_cited" for v in ledger["viol"]))

    def test_plant_17_a_second_row_creating_and_citing_boot_int_reds(self):
        """A second row creating BOOT-INT and citing it is not covered by E5 (the exception is the creating row only): the 'no other row differs' check is red and the pack's doubles list BOOT-INT."""
        def fn(d, rows):
            d["steps"][0]["records"].append({"actor": FOUNDER, "action": "CREATE-RULE", "object": "BOOT-INT", "rule_cited": "BOOT-INT", "payload": {}})
        d = self.mutated(fn)
        _x, res, ledger = self.checks(doc_moved=d)
        reds = self.red_names(res)
        self.assertTrue(any(n.startswith("no other row differs") for n in reds), reds)
        self.assertIn("BOOT-INT", ledger["doubles"])

    def test_plant_18_e5_unused_reds_the_exceptions_check(self):
        """BOOT-INT's creation cites an earlier name instead of itself: E5 is used 0 times, not once, and the check names it."""
        def fn(d, rows):
            [r for r in rows if r.get("object") == "BOOT-INT" and r.get("action") == "CREATE-RULE"][0]["rule_cited"] = "system"
        d = self.mutated(fn)
        _x, res, _l = self.checks(doc_moved=d)
        reds = [(n, dt) for n, ok, dt in res if not ok]
        self.assertTrue(any(n.startswith("THE EXCEPTIONS") and "E5 used 0 times" in dt for n, dt in reds), reds)

    # ----------------------------------------------------------------------------------------------------------------------------- the tool's surface
    def test_the_names_flag_refuses_check_and_another_part(self):
        base = [sys.executable, "-I", TOOL, "--pack", self.pack_copy, "--q4", os.path.join(C1, "Q4.txt"), "--paths", self.inventory, "--q3", os.path.join(C1, "commands", "q3-table.tsv"),
                "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", self.inventory, "--out", os.path.join(scratch_dir(), "o")]
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run(base + ["--names", "--check"], cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        self.assertEqual(p.returncode, 2)
        self.assertIn("does not go with --check", p.stdout.decode("utf-8", "replace"))
        p = subprocess.run(base + ["--names", "--templates"], cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        self.assertEqual(p.returncode, 2)
        self.assertIn("six parts of the table", p.stdout.decode("utf-8", "replace"))

    def test_the_tool_never_wrote_under_src_and_the_pack_is_byte_equal(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(sha(self.pack_copy), PACK_SHA)

    def test_this_module_carries_no_old_estate_name(self):
        with open(os.path.abspath(__file__), encoding="utf-8") as fh:
            text = fh.read()
        old = "gov" + "os"
        old2 = "gov" + "-os"
        self.assertNotIn(old, text.lower())
        self.assertNotIn(old2, text.lower())


class WithOpkeys(unittest.TestCase):
    """The same part run in the chain that has T4B's flag --opkeys in it (the third re-mint's resumption): the combined chain is 152 rows longer, this part's line ids move to R1371 to R1557, the census is unchanged
    at 180 names and the five exceptions are used as before."""
    out = None
    stdout = None
    rc = None

    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(PACK):
            raise unittest.SkipTest("no founding pack")
        d = scratch_dir()
        pack_copy = os.path.join(d, "pack-copy.json")
        shutil.copyfile(PACK, pack_copy)
        cls.out = os.path.join(d, "out")
        paths = os.path.join(C1, "commands", "q4-paths.tsv")
        cmd = [sys.executable, "-I", TOOL, "--pack", pack_copy, "--q4", os.path.join(C1, "Q4.txt"), "--paths", paths, "--q3", os.path.join(C1, "commands", "q3-table.tsv"),
               "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", paths, "--out", cls.out, "--opkeys", "--names", "--run"]
        p = subprocess.run(cmd, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        cls.rc = p.returncode
        cls.stdout = p.stdout.decode("utf-8", "replace")
        cls.pack_copy = pack_copy

    def test_the_chain_with_opkeys_is_green_on_all_14_checks(self):
        self.assertEqual(self.rc, 0, self.stdout[-600:])
        self.assertEqual(sum(1 for ln in self.stdout.splitlines() if ln.startswith("PASS ")), 14)
        self.assertEqual([ln for ln in self.stdout.splitlines() if ln.startswith("RED ")], [])
        self.assertRegex(self.stdout, r"\(earlier output \d+ \+ 187\)")          # sitting 5-1g: the earlier output's row count (1639) of an old list is not pinned; this part's 187 are

    def test_the_line_ids_move_and_the_lines_do_not_change(self):
        with open(os.path.join(self.out, "TABLE.txt"), encoding="utf-8") as fh:
            lines = [ln for ln in fh.read().splitlines() if ln and not ln.startswith("#")]
        first = int(lines[0].split(" ")[0][1:])          # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the old ids R1371 to R1557; the ids the chain gave this part's 187 lines are one run from the first
        self.assertEqual([ln.split(" ")[0] for ln in lines], ["R%03d" % k for k in range(first, first + NEW_ROWS)])
        for ln in lines:
            self.assertTrue(ln.split(" ", 1)[1].startswith('IF action is FOUND-STORE AND object is "event-store" THEN INSERT BEFORE row WITH {"actor":"PC_RUNTIME","action":"'))

    def test_the_names_census_is_unchanged_at_180(self):
        with open(os.path.join(self.out, "NAMES-PLAN.txt"), encoding="utf-8") as fh:
            head = fh.read()
        self.assertIn("the names 180", head)
        self.assertIn("THE NAMES FOUND in the earlier output (no row creates them): 180 = check key name, untyped 31, class 2, fold 16, input or attribute name, untyped 128, kind of information 1, role 2", head)

    def test_the_five_moves_and_the_five_exceptions_as_used(self):
        recs = [json.loads(x) for x in open(os.path.join(self.out, "MOVES.jsonl"), encoding="utf-8").read().splitlines()]
        self.assertEqual([(r["name"], r["row_now"]) for r in recs], [("op:CREATE-RULE", 188), ("BOOT-INT", 189), ("owner", 190), ("CAP-IS-LAW", 193), ("op:CREATE-RELATIONSHIP", 194)])
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the five old positions (656, 208, 192, 204, 851) in the earlier output, figures that move with every row an earlier part adds before them. Kept: each of the five moves to an earlier row than it stood at (the new positions above are pinned).
        self.assertTrue(all(r["row_was"] > r["row_now"] for r in recs), recs)
        self.assertEqual([r["name"] for r in recs if r["cites_itself"]], ["BOOT-INT"])
        # sitting 5-1g: the count of the interim uses (1297) of an old list is not pinned (it moves with every row an earlier part adds that uses an interim act); the four exceptions' counts and the five acts are
        self.assertRegex(self.stdout, re.escape("E1 the founder row's words (2 uses), E2 CREATE-OP's self-reference (1), E3 op:CREATE-RULE's cite of CAP-IS-LAW (1), E4 no rule cited (187 rows, all this part's), "
                                                "E5 the one rule row that cites its own object, BOOT-INT's creation (1); the interim acts found-name/declare-input/parameter/declare-check/found-blob (") + r"\d+ uses\)")

    def test_the_ledger_lists_all_five_exceptions_and_no_residual(self):
        with open(os.path.join(self.out, "ORDER-LEDGER.txt"), encoding="utf-8") as fh:
            led = fh.read()
        for tag in ("E1", "E2", "E3", "E4", "E5"):
            self.assertIn("  %s " % tag, led)
        self.assertIn("RESIDUAL USES BEFORE CREATION OUTSIDE THE DECLARED EXCEPTIONS: 0", led)
        self.assertIn("E5 the one rule row that cites its own object: BOOT-INT's creation: 1 use(s) row 189 rule_cited BOOT-INT", led)


if __name__ == "__main__":
    unittest.main()
