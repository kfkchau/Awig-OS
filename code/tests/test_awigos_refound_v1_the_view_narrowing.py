# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a script that writes the narrowing a view definition carries as condition rows, its then item as an outcome row joined by link rows, its tier as a class membership, and drops its kind and polarity as proved constants, over a scratch copy of the founding pack, with a checker that every old value comes back).
# NON-GOAL: no offensive capability — these tests build and read. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-V1 - THE TABLE WRITES A VIEW'S NARROWING AS CONDITION AND OUTCOME ROWS AND ITS TIER AS A CLASS, AND A SCRATCH RUN SHOWS NONE IS LOST (tools/refound/table_gen.py, the flag --v1).

Host only; the tool and the data it reads are tree files (tools/refound/table_gen.py, the founding pack, C4's TABLE-2 and the appendix files). Archi's rulings :8400, :8172 (5), :8194 (2), :8426 (2) and :8458, mtr's constant :8454, archi's :8448, and the plan of the same name.

  W0  STATIC: the tool and this module carry the header, open no plans path and name no old estate; the constants are the rulings; the labels hold no separator the written form refuses; the flag refuses a missing TABLE-2, a check run and a second part; no new use of the word LX1 retires.
  W1  THE PREMISES DRIVEN (A0): 42 view rows with their key shapes, the narrowing's five dimensions and their values, Appendix A's twelve uncited lines, what the chain leaves of a view, the names the part needs.
  W2  THE TABLE: every line has its comment, its ruling and its place; every insert holds on exactly its rows; the drops on exactly the rows that carry the path; the ids follow H1's; the plan refuses what it must.
  W3  THE SHAPE: a view stays ONE row; its condition row carries the value in the field the dimension qualifies, or an open pattern with an interim parameter row where the field cannot be told; the tier is a class row; no outcome row and no link row where the then is empty.
  W4  THE CHECKS ON THE REAL RUN: (i) MECE, (ii) RECOVERY, the constants, (iii) ORDER AND NAMES, (iv) the payload paths, the clears pass, the trail, the inverse, two runs byte-equal, the pack unchanged; the designed check on a master view and a tree node.
  W5  PLANTS on the real run, each run once on the live checks over a copy; the control is green: PLANT 1 one condition row dropped, PLANT 2 a tier written on the wrong view, PLANT 3 an outcome row joined to the wrong condition, PLANT 4 a line without its comment; and further plants.
  W6  SYNTHETIC FIXTURES (the pack's views carry no when item and no then item, so those branches exist only here): a when list and a then item with their outcome, value and link rows, held shapes, the stop over five, a kind that is not the constant, a polarity that is not the constant, two tier values, empty lists.
  W7  THE FLAG THROUGH THE COMMAND LINE: alone, with the table equal to the in-process one; its refusals.
"""
import copy
import hashlib
import importlib.util
import itertools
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
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")      # tools/refound/table_gen.py
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVID = os.path.join(REPO, "planning", "evidence")
C1 = os.path.join(EVID, "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
C4 = [os.path.join(EVID, d) for d in os.listdir(EVID) if d.startswith("AWIG-REFOUND-C4-")][0]
TABLE2 = os.path.join(C4, "TABLE-2-DECIDES-NOTHING.tsv")

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
ROWS_IN = 276
EXPECT = {"views": 42, "first_id": 3104, "g1_last": 3023, "h1_last": 3103, "cond": 23, "uparam": 7, "tier": 42, "births_here": 15, "names": 18, "lines": 52, "rows": 87, "drops": 6,
          "dims": {"actor_class": 6, "item_kind": 2, "liveness": 1, "scope_class": 8, "tree_kind": 6}}

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-v1-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def load_tool():
    spec = importlib.util.spec_from_file_location("v1_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


TG = load_tool()
STATE = {}


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    doc = TG.translate.load_pack_bytes(read(copy_path))
    app_rows, app_counts = TG.read_appendix(APPENDIX)
    res = TG.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737, check_rulings=True)
    t2 = TG.make_plan(doc, TG.first_half(res, app_rows, app_counts), master_form=True)
    table2 = TG.b1_read_table2(TABLE2, app_rows)
    c = TG.v1_chain(doc, t2, app_rows, table2, TABLE2, copy_path, PATHS, os.path.join(d, "chain"))
    first = max(c["last_id"], TG.V1_AFTER_H1) + 1
    plan = TG.v1_plan(doc, c["prev"], app_rows, first)
    table = TG.render_v1_table(plan, ["x"])
    comb_path = os.path.join(d, "COMBINED.txt")
    write(comb_path, c["early"] + "\n" + table)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, prev=c["prev"], table=table, early=c["early"], t2=t2, table2=table2, comb=comb_path, last_early=c["last_id"], first=first)
    STATE["r1"] = TG.run_scratch(copy_path, comb_path, PATHS, os.path.join(d, "run1"))
    STATE["r2"] = TG.run_scratch(copy_path, comb_path, PATHS, os.path.join(d, "run2"))
    STATE["out1"], STATE["out2"] = os.path.join(d, "run1"), os.path.join(d, "run2")
    extra = len(TG.all_rows(c["prev"])) - len(TG.all_rows(doc))
    b1 = [read(os.path.join(STATE["out1"], f)) for f in ("pack-out.json", "trail.jsonl")]
    b2 = [read(os.path.join(STATE["out2"], f)) for f in ("pack-out.json", "trail.jsonl")]
    STATE["extra"] = extra
    STATE["verify"] = TG.verify_v1_run(doc, c["prev"], STATE["r1"][2], STATE["r1"][1], plan, (b1 == b2, "equal"), (sha(copy_path) == PACK_SHA, PACK_SHA), extra)


def rows_of(doc):
    return TG.all_rows(doc)


def tr_doc():
    """A copy of the translator's output (the plants and the checks act on this; the checks make the final state by the labelled pass themselves)."""
    return copy.deepcopy(STATE["r1"][2])


def final(doc_tr):
    return TG.v1_clears(doc_tr, STATE["plan"])[0]


def findings(doc_tr):
    return TG.v1_findings(STATE["doc"], STATE["prev"], final(doc_tr), STATE["plan"])


def verify(doc_tr, trail=None):
    return TG.verify_v1_run(STATE["doc"], STATE["prev"], doc_tr, trail or STATE["r1"][1], STATE["plan"], (True, "x"), (True, "x"), STATE["extra"])


def reds(res):
    return [n for n, ok, d in res[0] if not ok]


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--table2", TABLE2, "--apply-check-rulings"]
    if out:
        a += ["--out", out]
    return a + list(extra)


def locate(doc, pred):
    """(the records list of the step, the index) of the first row satisfying pred."""
    for st in doc["steps"]:
        for k, r in enumerate(st["records"]):
            if pred(r):
                return st["records"], k
    raise StopIteration("no such row")


def inst(doc, name):
    return next(r for r in rows_of(doc) if isinstance(r.get("payload"), dict) and r["payload"].get("instance") == name)


def view_row(doc, obj):
    return next(r for r in rows_of(doc) if r.get("action") == "CREATE-VIEW" and r.get("object") == obj)


def block_of(doc, obj):
    rows = rows_of(doc)
    j = next(k for k, r in enumerate(rows) if r.get("action") == "CREATE-VIEW" and r.get("object") == obj)
    e = j + 1
    while e < len(rows) and not TG.r1_is_original(rows[e]):
        e += 1
    return rows, j, e


def rows_after(doc, obj):
    rows, j, e = block_of(doc, obj)
    return rows[j + 1:e]


def fixture(mod=None, untold=None):
    """A COPY of the pack with the view rows changed by mod(payloads by object); the earlier output is the copy itself with T3's effect applied (a derive holds only its narrowing), so the part births every name it uses and the table
    is the part's own lines alone, run over the copy. -> (dir, doc, prev, plan, out, app)."""
    d = scratch_dir()
    doc = copy.deepcopy(STATE["doc"])
    for r in rows_of(doc):
        if r["action"] == "CREATE-VIEW" and "derive" in r["payload"]:
            r["payload"]["derive"].pop("from", None)
    if mod:
        mod(dict((r["object"], r["payload"]) for r in rows_of(doc) if r["action"] == "CREATE-VIEW"))
    prev = copy.deepcopy(doc)
    pack_path = os.path.join(d, "fixture-pack.json")
    write(pack_path, TG.translate.dump_pack(doc))
    keep = TG.V1_UNTOLD
    if untold is not None:
        TG.V1_UNTOLD = untold
    try:
        plan = TG.v1_plan(doc, prev, STATE["app_rows"], 1)
    finally:
        TG.V1_UNTOLD = keep
    table = TG.render_v1_table(plan, ["fixture"])
    tp = os.path.join(d, "table.txt")
    write(tp, table)
    inv = os.path.join(d, "fixture-paths.tsv")       # the translator refuses unless the pack's payload paths ARE the inventory, so a fixture pack carries the inventory of its own paths
    write(inv, TG.translate.INVENTORY_HEAD + "\n" + "".join("%s\t%s\t1/1\n" % (a, p) for a, p in sorted(TG.translate.payload_paths(rows_of(doc)))))
    out = TG.run_scratch(pack_path, tp, inv, os.path.join(d, "run"))
    return d, doc, prev, plan, out, pack_path


def fverify(doc, prev, plan, out):
    return TG.verify_v1_run(doc, prev, out[2], out[1], plan, (True, "x"), (True, "x"), 0)


class TestW0Static(unittest.TestCase):
    def test_source_carries_the_header_opens_no_plans_path_and_no_old_estate_name(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance · FRAME: systems-architecture"))
        self.assertNotIn("planning" + "/", src)
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_this_module_carries_no_old_estate_name(self):
        src = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(len(rows_of(STATE["doc"])), ROWS_IN)

    def test_the_constants_are_the_rulings(self):
        self.assertEqual((TG.VIEW_ACTION, TG.V1_KIND, TG.V1_POLARITY, TG.V1_EXPECT_VIEWS, TG.V1_STOP_HELD), ("CREATE-VIEW", "view_definition", "+", 42, 5))
        self.assertEqual(TG.V1_DIMS, ("actor_class", "item_kind", "liveness", "scope_class", "tree_kind"))
        self.assertEqual(TG.V1_AIDS, {"derive": "A239", "where": "A241", "actor_class": "A242", "item_kind": "A243", "liveness": "A244", "scope_class": "A245", "tree_kind": "A246", "kind": "A247", "polarity": "A249", "then": "A252", "tier": "A253", "when": "A254"})
        self.assertEqual(TG.V1_DIM_FIELD, {"actor_class": "actor", "item_kind": "object", "scope_class": "target"})
        self.assertEqual(TG.V1_UNTOLD, "interim")
        self.assertEqual(TG.V1_DROP_ORDER, ("kind", "polarity", "when", "then", "tier", "derive"))
        self.assertEqual((TG.V1_ANY_ACTION, TG.R1_ANY_ACTOR, TG.G1_ANY_ACTION), ("any-action", "any-actor", "any-action"))
        self.assertEqual((TG.R1_ORDER_WORD, TG.R1_ORDER_KEY, TG.R1_COND_PREFIX, TG.R1_OUT_PREFIX), ("f2s", "order", "cnd:", "out:"))
        for r in (":8400", ":8172", ":8194"):
            self.assertIn(r, TG.V1_SHAPE)
        self.assertEqual(TG.V1_CONST, ":8426 (2) and design/76 7.6 (m)")
        self.assertIn(":8454", TG.V1_FORM)
        self.assertIn(":8408", TG.V1_RULING)
        self.assertEqual(TG.V1_LINK_RULING, ":8458")

    def test_v1_ids_follow_h1_and_h1s_last_id_is_the_one_h1_wrote(self):
        self.assertEqual(TG.V1_AFTER_H1, EXPECT["h1_last"])
        hd = [os.path.join(EVID, d) for d in os.listdir(EVID) if d.startswith("AWIG-REFOUND-H1-")][0]
        top = 0
        for f in ("WORLD-TABLE.txt", "OBS-TABLE.txt"):
            for ln in read(os.path.join(hd, f)).decode("utf-8").split("\n"):
                m = re.match(r"R(\d+) IF ", ln)
                if m:
                    top = max(top, int(m.group(1)))
        self.assertEqual(top, EXPECT["h1_last"])

    def test_the_labels_hold_no_separator_the_written_form_refuses(self):
        lf = TG._load("v1_test_line_form", "line_form.py")
        for n in (TG.v1_label("actor_class", "ai"), TG.v1_label("tree_kind", "actor_tree"), TG.pname(TG.V1_PARAM_ROOT + "liveness"), TG.V1_ANY_ACTION):
            self.assertIsNone(lf._check_name(n), n)
        self.assertIsNotNone(lf._check_name("any action"))

    def test_the_flag_refuses_a_missing_table2_a_check_run_and_a_second_part(self):
        d = scratch_dir()
        a = ["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--out", d, "--apply-check-rulings", "--v1"]
        rc, out = run_cli(*a)
        self.assertEqual(rc, 2)
        self.assertIn("--table2", out)
        rc, out = run_cli(*(cli_args(STATE["copy"], d) + ["--v1", "--check"]))
        self.assertEqual(rc, 2)
        for other in ("--links", "--names", "--g1", "--r2"):
            rc, out = run_cli(*(cli_args(STATE["copy"], d) + ["--v1", other]))
            self.assertEqual(rc, 2, other)
            self.assertIn("goes alone", out)

    def test_the_earlier_functions_are_what_they_were(self):
        for name in ("g1_plan", "g1_command", "h1_plan", "h1_command", "r1_plan", "r2_plan", "b1_plan", "n1_plan", "links_command", "names_command", "tier_template", "r1_cond_template", "r1_link_row_template"):
            self.assertTrue(callable(getattr(TG, name)), name)
        self.assertEqual((TG.G1_RULING, TG.R1_RULING), (":8275 (archi's countersign by the plan's hash) and :8276 (the orbit clear)", ":8272"))

    def test_no_new_use_of_the_word_cell_in_the_part_text_or_its_table(self):
        src = read(TOOL).decode("utf-8")
        a = src.index("PART FIVE-J (AWIG-REFOUND-V1)")
        b = src.index("PART SIX (AWIG-REFOUND-N1)")
        self.assertIsNone(re.search(r"cell", src[a:b], re.I))
        self.assertIsNone(re.search(r"cell", STATE["table"], re.I))

    def test_a_name_that_holds_the_word_the_ledger_retires_is_refused(self):
        with self.assertRaises(TG.Refusal) as cm:
            fixture(lambda v: v["view:1.1.1"].update(derive={"where": {"actor_class": "x-cell-y"}}))
        self.assertIn("LX1", str(cm.exception))


ROW_LINE = re.compile(r"# R(\d+) \| ids ((?:A\d{3}(?: A\d{3})*)|-) \|")      # a table line: '# Rn | ids A... |'


def v1_range():
    """V1's own row range (lo, hi), read from RANGES.txt in the NF1 run folder, the file the whole-chain run prints its per-unit ranges to (a line like '  V1   R3104 to R3155 (52 ids)')."""
    nf1 = [d for d in os.listdir(EVID) if d.startswith("AWIG-REFOUND-NF1-")][0]
    path = os.path.join(EVID, nf1, "run", "RANGES.txt")
    m = re.search(r"^\s*V1\s+R(\d+) to R(\d+)", read(path).decode("utf-8"), re.M)
    return int(m.group(1)), int(m.group(2)), path


def uncited_views(own=None, extra=()):
    """The view lines (CREATE-VIEW rows of the appendix) that no row of any OTHER unit cites. Every TABLE file of every AWIG-REFOUND-* folder is read, whatever its name or folder, plus the files in extra; own=(lo, hi) is V1's row range and a cite counts only when its row id lies outside it, so V1's own rows repeated in a whole-chain table are V1's. own=None counts every row."""
    cited = set()
    files = list(extra)
    for d in os.listdir(EVID):
        if d.startswith("AWIG-REFOUND-"):
            for dp, _dn, fns in os.walk(os.path.join(EVID, d)):
                files.extend(os.path.join(dp, fn) for fn in fns if "TABLE" in fn and fn.endswith(".txt"))
    for f in files:
        for ln in read(f).decode("utf-8").split("\n"):
            m = ROW_LINE.match(ln)
            if m and m.group(2) != "-" and not (own and own[0] <= int(m.group(1)) <= own[1]):
                cited.update(m.group(2).split())
    views_ids = sorted(a for a, c in STATE["app_rows"].items() if c[2] == "CREATE-VIEW")
    return [a for a in views_ids if a not in cited]


UNCITED = ["A239", "A241", "A242", "A243", "A244", "A245", "A246", "A247", "A249", "A252", "A253", "A254"]


class TestW1Premises(unittest.TestCase):
    def views(self):
        return [r for r in rows_of(STATE["doc"]) if r["action"] == "CREATE-VIEW"]

    def test_the_pack_holds_42_views_by_one_actor_and_one_rule(self):
        v = self.views()
        self.assertEqual(len(v), EXPECT["views"])
        self.assertEqual(set((r["actor"], r["rule_cited"]) for r in v), {("PC_RUNTIME", "ROOT-NEG-6")})

    def test_the_key_shapes_are_the_ones_the_census_printed(self):
        v = self.views()
        shapes = {}
        for r in v:
            shapes[tuple(sorted(r["payload"]))] = shapes.get(tuple(sorted(r["payload"])), 0) + 1
        self.assertEqual(shapes, {("bind", "kind", "name", "polarity", "rule_id", "text", "tier"): 7, ("bind", "kind", "name", "polarity", "rule_id", "text", "then", "tier", "when"): 12, ("derive", "kind", "name", "polarity", "rule_id", "text", "then", "tier", "when"): 23})
        self.assertEqual(set(json.dumps(r["payload"]["when"]) for r in v if "when" in r["payload"]), {"{}"})
        self.assertEqual(set(json.dumps(r["payload"]["then"]) for r in v if "then" in r["payload"]), {"{}"})
        self.assertEqual(set(r["payload"]["tier"] for r in v), {"owner"})
        self.assertEqual(set(r["payload"]["kind"] for r in v), {"view_definition"})
        self.assertEqual(set(r["payload"]["polarity"] for r in v), {"+"})

    def test_the_narrowing_has_one_member_a_view_over_the_five_dimensions(self):
        dims = {}
        for r in self.views():
            if "derive" in r["payload"]:
                w = r["payload"]["derive"]["where"]
                self.assertEqual(len(w), 1)
                d = next(iter(w))
                dims[d] = dims.get(d, 0) + 1
        self.assertEqual(dims, EXPECT["dims"])

    def test_appendix_lines_are_the_views_keys_and_twelve_of_them_no_built_table_cites(self):
        for k, a in TG.V1_AIDS.items():
            row = STATE["app_rows"][a]
            self.assertEqual((row[2], row[3]), ("CREATE-VIEW", TG.V1_AID_PATH[k]), a)
        lo, hi, src = v1_range()
        print("V1 range read: R%d to R%d from %s" % (lo, hi, src))
        self.assertEqual((lo, hi), (EXPECT["first_id"], EXPECT["first_id"] + EXPECT["lines"] - 1))
        self.assertEqual(uncited_views((lo, hi)), UNCITED)

    def test_the_row_range_is_what_keeps_the_twelve_lines_uncited(self):
        # PLANT: read with no range, V1's own rows (repeated in the whole-chain tables of the NF1 folder) cite the twelve and the list is empty; with the range the twelve stand
        lo, hi, _src = v1_range()
        self.assertEqual(uncited_views(None), [])
        self.assertEqual(len(uncited_views((lo, hi))), 12)

    def combined_copy(self, plant):
        # a copy of the whole-chain table in the test's own folder, reduced to V1's own rows (lines that are not table lines stay); plant=True adds one row beyond V1's range citing A239
        lo, hi, _src = v1_range()
        nf1 = [d for d in os.listdir(EVID) if d.startswith("AWIG-REFOUND-NF1-")][0]
        lines = []
        for ln in read(os.path.join(EVID, nf1, "run", "COMBINED-TABLE.txt")).decode("utf-8").split("\n"):
            m = ROW_LINE.match(ln)
            if not m or lo <= int(m.group(1)) <= hi:
                lines.append(ln)
        if plant:
            lines.append("# R%d | ids A239 | a plant: one row of another unit citing the view line |" % (hi + 1))
        path = os.path.join(scratch_dir(), "COMBINED-TABLE-COPY.txt")
        write(path, "\n".join(lines).encode("utf-8"))
        return path, (lo, hi)

    def test_plant_a_combined_copy_with_one_row_of_another_unit_citing_a239_loses_a239(self):
        path, own = self.combined_copy(True)
        out = uncited_views(own, extra=[path])
        print("plant (a): uncited with one non-V1 row citing A239 =", out)
        self.assertEqual(out, [a for a in UNCITED if a != "A239"])

    def test_plant_b_the_combined_copy_with_only_v1_rows_stays_the_twelve(self):
        path, own = self.combined_copy(False)
        out = uncited_views(own, extra=[path])
        print("plant (b): uncited with only V1's rows in the copy =", out)
        self.assertEqual(out, UNCITED)

    def test_the_chain_leaves_a_view_its_kind_polarity_when_then_tier_and_a_derive_without_its_parent(self):
        for r in (r for r in rows_of(STATE["prev"]) if r["action"] == "CREATE-VIEW"):
            self.assertLessEqual(set(r["payload"]), {"kind", "polarity", "when", "then", "tier", "derive"}, r["object"])
            if "derive" in r["payload"]:
                self.assertEqual(list(r["payload"]["derive"]), ["where"])

    def test_no_earlier_row_stands_on_a_view_but_t3s_links_and_b1s_text_link(self):
        c = {}
        for r in rows_of(STATE["prev"]):
            o = r.get("object")
            if isinstance(o, str) and o.startswith("view:") and r["action"] != "CREATE-VIEW":
                key = (r["action"], r.get("target") if r["action"] == "parameter" else ("class" if str(r.get("target", "")).startswith("class:") else "link"))
                c[key] = c.get(key, 0) + 1
        self.assertEqual(c, {("CREATE-RELATIONSHIP", "link"): 42, ("parameter", "param:text"): 35})

    def test_the_names_this_part_uses_that_an_earlier_part_births_are_born_before_this_part_first_uses_them(self):
        rows = rows_of(STATE["prev"])
        out = rows_of(STATE["r1"][2])
        for n in ("any-actor", "any-action", "class:owner"):
            births = [k for k, r in enumerate(rows) if r["action"] == "found-name" and r["object"] == n]
            self.assertEqual(len(births), 1, n)
        # any-action is born by G1 at the grant row, which stands AFTER the seven master views and BEFORE the 23 derived ones that use it: the order holds, by the pack's order
        j_any = next(k for k, r in enumerate(out) if r["action"] == "found-name" and r["object"] == "any-action")
        first_use = next(k for k, r in enumerate(out) if r.get("action") == "any-action")
        self.assertLess(j_any, first_use)
        for n in ("any-actor", "class:owner"):
            self.assertLess(next(k for k, r in enumerate(out) if r["action"] == "found-name" and r["object"] == n), next(k for k, r in enumerate(out) if r["action"] == "CREATE-VIEW"))

    def test_the_chain_holds_none_of_the_names_this_part_births(self):
        born = set(r["object"] for r in rows_of(STATE["prev"]) if r["action"] == "found-name")
        for n in STATE["plan"]["names"]:
            if n["status"] == "BORN":
                self.assertNotIn(n["name"], born)

    def test_the_old_values_do_not_appear_as_a_label_anywhere_in_the_chain(self):
        for r in rows_of(STATE["prev"]):
            for f in ("actor", "action", "object"):
                self.assertFalse(str(r.get(f)).startswith(("label:actor_class", "label:scope_class", "label:item_kind", "label:liveness", "label:tree_kind")))


class TestW2Table(unittest.TestCase):
    def test_the_table_checks_clean_and_conserves(self):
        self.assertEqual(TG.check_v1_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])
        self.assertEqual(TG.v1_generation_conservation(STATE["plan"]), [])

    def test_ids_follow_h1_and_are_contiguous(self):
        ids = [int(l["lid"][1:]) for l in STATE["plan"]["lines"]]
        self.assertEqual(ids, list(range(STATE["first"], STATE["first"] + len(ids))))
        self.assertEqual((ids[0], len(ids)), (EXPECT["first_id"], EXPECT["lines"]))
        self.assertGreater(ids[0], STATE["last_early"])
        self.assertGreater(ids[0], EXPECT["h1_last"])

    def test_every_line_has_its_comment_naming_the_appendix_ids_and_the_ruling(self):
        raw = STATE["table"].split("\n")
        n = 0
        for i, l in enumerate(raw):
            if re.match(r"R\d+ IF ", l):
                n += 1
                self.assertTrue(raw[i - 1].startswith("# " + l.split(" ")[0] + " | ids "), l[:40])
                self.assertRegex(raw[i - 1], r"ruling: :8\d{3}")
        self.assertEqual(n, EXPECT["lines"])

    def test_the_counts_equal_the_census(self):
        k = {}
        for l in STATE["plan"]["lines"]:
            k[l["kind"]] = k.get(l["kind"], 0) + 1
        self.assertEqual(k, {"NAMEBIRTH": 15, "COND": 23, "MEMBERPARAM": 7, "TIER": 1, "DROP": 6})
        self.assertEqual(sum(len(l["carry"]) for l in STATE["plan"]["lines"] if l["where"] is not None), EXPECT["rows"])
        self.assertEqual([d["key"] for d in STATE["plan"]["drops"]], ["kind", "polarity", "when", "then", "tier", "derive"])
        self.assertEqual(sum(1 for l in STATE["plan"]["lines"] if l["kind"] in ("OUTCOME", "OUTVALUE", "LINK")), 0)

    def test_the_line_form_parses_for_every_line_and_the_ids_are_distinct(self):
        lines = TG.rule_table.parse_table(STATE["table"])
        self.assertEqual(len(lines), EXPECT["lines"])
        self.assertEqual(len(set(l.id for l in lines)), len(lines))

    def test_each_insert_and_each_drop_holds_on_exactly_its_rows(self):
        for l in STATE["plan"]["lines"]:
            p = TG.rule_table.parse_table(l["text"])[0]
            held = [i for i, r in enumerate(STATE["plan"]["rows"]) if TG.rule_table.condition_holds(p, r)]
            self.assertEqual(held, l["carry"], l["lid"])
        tier = next(l for l in STATE["plan"]["lines"] if l["kind"] == "TIER")
        self.assertEqual(len(tier["carry"]), 42)

    def test_the_drops_hold_on_the_rows_that_carry_the_path_and_the_derive_line_writes_the_member_not_the_container(self):
        by = dict((d["key"], d) for d in STATE["plan"]["drops"])
        self.assertEqual([len(by[k]["carry"]) for k in ("kind", "polarity", "when", "then", "tier", "derive")], [42, 42, 35, 35, 42, 23])
        self.assertTrue(by["derive"]["text"].endswith("THEN DROP payload.derive.where"))
        self.assertIn('payload.derive has "where"', by["derive"]["text"])

    def test_a_pack_with_a_view_too_few_is_refused(self):
        bad = copy.deepcopy(STATE["doc"])
        for st in bad["steps"]:
            for k, r in enumerate(st["records"]):
                if r["action"] == "CREATE-VIEW":
                    st["records"].pop(k)
                    break
            else:
                continue
            break
        with self.assertRaises(TG.Refusal):
            TG.v1_plan(bad, STATE["prev"], STATE["app_rows"], 1)

    def test_a_wrong_appendix_id_is_refused(self):
        app = copy.deepcopy(STATE["app_rows"])
        app["A249"][3] = "enforcement"
        with self.assertRaises(TG.Refusal) as cm:
            TG.v1_plan(STATE["doc"], STATE["prev"], app, 1)
        self.assertIn("A249", str(cm.exception))

    def test_a_value_the_earlier_lines_changed_is_refused(self):
        prev = copy.deepcopy(STATE["prev"])
        view_row(prev, "view:1.1.3")["payload"]["tier"] = "ordinary"
        with self.assertRaises(TG.Refusal) as cm:
            TG.v1_plan(STATE["doc"], prev, STATE["app_rows"], 1)
        self.assertIn("tier", str(cm.exception))
        prev = copy.deepcopy(STATE["prev"])
        view_row(prev, "view:1.1.3")["payload"]["derive"]["where"] = {"actor_class": "human"}
        with self.assertRaises(TG.Refusal):
            TG.v1_plan(STATE["doc"], prev, STATE["app_rows"], 1)

    def test_a_chain_that_already_holds_this_part_s_rows_is_refused(self):
        with self.assertRaises(TG.Refusal) as cm:
            TG.v1_plan(STATE["doc"], copy.deepcopy(STATE["r1"][2]), STATE["app_rows"], 1)
        self.assertTrue("already holds" in str(cm.exception) or "does not hold" in str(cm.exception) or "changed" in str(cm.exception))

    def test_a_name_an_earlier_part_uses_and_does_not_birth_is_listed_shared_and_not_born_here(self):
        prev = copy.deepcopy(STATE["prev"])
        prev["steps"][0]["records"].append({"actor": "x", "action": "parameter", "object": "label:actor_class:ai", "target": "param:z", "rule_cited": "BOOT-INT", "payload": {"value": "1"}})
        plan = TG.v1_plan(STATE["doc"], prev, STATE["app_rows"], 1)
        st = dict((n["name"], n["status"]) for n in plan["names"])
        self.assertEqual(st["label:actor_class:ai"], "SHARED")
        self.assertFalse([l for l in plan["lines"] if l["kind"] == "NAMEBIRTH" and '"object":"label:actor_class:ai"' in l["text"]])

    def test_a_name_an_earlier_part_holds_as_a_thing_is_refused_not_born_twice(self):
        d = copy.deepcopy(STATE["doc"])
        view_row(d, "view:actor-master")["payload"]["then"] = {"move_to": "view:rule-master"}
        prev = copy.deepcopy(STATE["prev"])
        view_row(prev, "view:actor-master")["payload"]["then"] = {"move_to": "view:rule-master"}
        prev["steps"][0]["records"].append({"actor": "x", "action": "parameter", "object": "verdict:move_to", "target": "z", "rule_cited": "BOOT-INT", "payload": {"value": "1"}})
        with self.assertRaises(TG.Refusal) as cm:
            TG.v1_plan(d, prev, STATE["app_rows"], 1)
        self.assertIn("verdict:move_to", str(cm.exception))


class TestW3Shape(unittest.TestCase):
    def test_a_view_stays_one_row_of_its_act_with_an_empty_payload_and_no_drafting_or_decision_row(self):
        fin = final(tr_doc())
        rout = rows_of(fin)
        self.assertEqual(sum(1 for r in rout if r["action"] == "CREATE-VIEW"), 42)
        self.assertTrue(all(r["payload"] == {} for r in rout if r["action"] == "CREATE-VIEW"))
        views = set(r["object"] for r in rout if r["action"] == "CREATE-VIEW")
        self.assertFalse([r for r in rout if r["action"] in ("draft-rule", "approve-rule") and r["object"] in views])

    def test_an_actor_class_value_is_a_label_in_the_actor_field_of_an_open_condition_row(self):
        c = inst(tr_doc(), "cnd:view:1.1.3:0")
        self.assertEqual(c, {"actor": "label:actor_class:ai", "action": "any-action", "rule_cited": "view:1.1.3", "payload": {"instance": "cnd:view:1.1.3:0"}})

    def test_an_item_kind_value_is_a_label_in_the_object_field(self):
        c = inst(tr_doc(), "cnd:view:3.2.1:0")
        self.assertEqual(c, {"actor": "any-actor", "action": "any-action", "object": "label:item_kind:actor", "rule_cited": "view:3.2.1", "payload": {"instance": "cnd:view:3.2.1:0"}})

    def test_a_scope_class_value_is_a_label_in_the_target_field(self):
        n = [r for r in rows_of(tr_doc()) if isinstance(r.get("payload"), dict) and str(r["payload"].get("instance", "")).startswith("cnd:view:") and r.get("target", "").startswith("label:scope_class:")]
        self.assertEqual(len(n), 8)
        self.assertTrue(all(r["actor"] == "any-actor" and r["action"] == "any-action" and "object" not in r for r in n))

    def test_a_dimension_whose_field_cannot_be_told_is_an_open_pattern_with_an_interim_parameter_row_listed(self):
        doc = tr_doc()
        c = inst(doc, "cnd:view:4.1.1:0")
        self.assertEqual({k: v for k, v in c.items() if k != "payload"}, {"actor": "any-actor", "action": "any-action", "rule_cited": "view:4.1.1"})
        ps = [r for r in rows_of(doc) if r["action"] == "parameter" and r.get("object") == "cnd:view:4.1.1:0"]
        self.assertEqual(ps, [{"actor": "PC_RUNTIME", "action": "parameter", "object": "cnd:view:4.1.1:0", "target": "param:derive.where.tree_kind", "rule_cited": "ROOT-NEG-6", "payload": {"value": "label:tree_kind:actor_tree"}}])
        n = [r for r in rows_of(doc) if r["action"] == "parameter" and str(r.get("target", "")).startswith("param:derive.where.")]
        self.assertEqual((len(n), sum(1 for r in n if r["target"].endswith("liveness")), sum(1 for r in n if r["target"].endswith("tree_kind"))), (7, 1, 6))

    def test_the_dimensions_whose_field_is_told_write_no_parameter_row(self):
        n = [r for r in rows_of(tr_doc()) if r["action"] == "parameter" and str(r.get("target", "")).startswith(("param:derive.where.actor_class", "param:derive.where.item_kind", "param:derive.where.scope_class"))]
        self.assertEqual(n, [])

    def test_the_tier_is_a_class_membership_row_of_t4s_form(self):
        rows = rows_after(tr_doc(), "view:1.1.3")
        t = [r for r in rows if r["action"] == "CREATE-RELATIONSHIP" and r.get("target") == "class:owner"]
        self.assertEqual(t, [{"actor": "PC_RUNTIME", "action": "CREATE-RELATIONSHIP", "object": "view:1.1.3", "target": "class:owner", "rule_cited": "ROOT-NEG-6", "payload": {"geometry": "IN"}}])
        self.assertEqual(sum(1 for r in rows_of(tr_doc()) if r["action"] == "CREATE-RELATIONSHIP" and str(r.get("object", "")).startswith("view:") and r.get("target") == "class:owner"), 42)

    def test_a_view_with_no_then_has_no_outcome_row_and_no_link_row(self):
        doc = tr_doc()
        self.assertEqual(sum(1 for r in rows_of(doc) if str((r.get("payload") or {}).get("instance", "")).startswith("out:view:")), 0)
        self.assertEqual(sum(1 for r in rows_of(doc) if r["action"] == "CREATE-RELATIONSHIP" and str(r.get("object", "")).startswith("cnd:view:")), 0)

    def test_the_masters_carry_no_condition_row_and_only_their_class_row(self):
        doc = tr_doc()
        for o in ("view:rule-master", "view:op-registry", "view:view-registry"):
            rows = rows_after(doc, o)
            self.assertFalse([1 for r in rows if str((r.get("payload") or {}).get("instance", "")).startswith(("cnd:", "out:"))], o)
            self.assertEqual([r["target"] for r in rows if r["action"] == "CREATE-RELATIONSHIP" and r.get("object") == o and str(r.get("target", "")).startswith("class:")], ["class:owner"], o)

    def test_each_name_is_born_once_before_its_first_use_and_the_births_are_the_part_s_fifteen(self):
        rout = rows_of(tr_doc())
        mine = [n for n in STATE["plan"]["names"] if n["status"] == "BORN"]
        self.assertEqual(len(mine), EXPECT["births_here"])
        for n in mine:
            b = [k for k, r in enumerate(rout) if r["action"] == "found-name" and r["object"] == n["name"]]
            self.assertEqual(len(b), 1, n["name"])
            u = [k for k, r in enumerate(rout) if k != b[0] and n["name"] in (r.get("actor"), r.get("action"), r.get("object"), r.get("target"), (r.get("payload") or {}).get("value"))]
            self.assertTrue(u and u[0] > b[0], n["name"])
        typed = [n for n in mine if n["typed"]]
        self.assertEqual(sorted(n["name"] for n in typed), ["param:derive.where.liveness", "param:derive.where.tree_kind"])
        for n in typed:
            self.assertEqual(next(r for r in rout if r["action"] == "found-name" and r["object"] == n["name"])["payload"], {"type": "reference"})

    def test_the_clears_pass_removes_exactly_the_empty_derive_containers(self):
        doc = tr_doc()
        n = sum(1 for r in rows_of(doc) if r["action"] == "CREATE-VIEW" and r["payload"].get("derive") == {})
        self.assertEqual(n, 23)
        fin, recs = TG.v1_clears(doc, STATE["plan"])
        self.assertEqual(len(recs), 23)
        self.assertEqual(sum(1 for r in rows_of(fin) if r["action"] == "CREATE-VIEW" and "derive" in r["payload"]), 0)
        self.assertEqual(TG.v1_clears_bytes(recs), TG.v1_clears_bytes(TG.v1_clears(tr_doc(), STATE["plan"])[1]))
        self.assertEqual(TG.v1_clears(fin, STATE["plan"])[1], [])


class TestW4Checks(unittest.TestCase):
    def test_every_check_of_the_real_run_is_green(self):
        res = STATE["verify"][0]
        self.assertGreaterEqual(len(res), 14)
        self.assertEqual([n for n, ok, d in res if not ok], [])
        names = [n for n, ok, d in res]
        for tag in ("(i) MECE", "(ii) RECOVERY", "(ii-b) THE CONSTANTS", "(iii) ORDER AND NAMES", "(iv) the payload paths", "THE CLEARS PASS"):
            self.assertTrue([n for n in names if n.startswith(tag)], tag)

    def test_recovery_gives_every_view_s_values_back_exactly(self):
        counts, problems = findings(tr_doc())
        self.assertEqual(problems, [])
        self.assertEqual(counts["views whose values the output rows give back exactly (none lost, none invented)"], 42)
        self.assertEqual((counts["condition rows"], counts["outcome rows"], counts["link rows"], counts["class-membership rows"]), (23, 0, 0, 42))
        self.assertEqual(counts["interim parameter rows for a dimension whose field cannot be told"], 7)
        self.assertEqual((counts["kind: views that carry it"], counts["polarity: views that carry it"], counts["tier: views that carry it"]), (42, 42, 42))
        self.assertEqual((counts["when: views that carry an empty container"], counts["then: views that carry an empty container"]), (35, 35))
        self.assertEqual(counts["derive.where per dimension"], EXPECT["dims"])

    def test_the_constants_are_proved_from_the_old_rows(self):
        problems, vals = TG.v1_constants_findings(STATE["doc"])
        self.assertEqual(problems, [])
        self.assertEqual(vals["kind"], (42, ['"view_definition"']))
        self.assertEqual(vals["polarity"], (42, ['"+"']))
        self.assertEqual(vals["when"], (35, ["{}"]))
        self.assertEqual(vals["then"], (35, ["{}"]))

    def test_a_kind_or_polarity_that_is_not_one_constant_fails_the_proof(self):
        d = copy.deepcopy(STATE["doc"])
        view_row(d, "view:1.1.3")["payload"]["polarity"] = "-"
        view_row(d, "view:1.2")["payload"]["kind"] = "view_other"
        p, _v = TG.v1_constants_findings(d)
        self.assertEqual(len(p), 2)

    def test_the_designed_check_on_a_master_view_and_a_tree_node(self):
        doc_in = STATE["doc"]
        out = final(tr_doc())
        # a master view: the old narrowing is none, the tier a class row, kind and polarity the constants
        old = view_row(doc_in, "view:rule-master")["payload"]
        self.assertEqual((old["kind"], old["polarity"], old["tier"], "when" in old, "derive" in old), ("view_definition", "+", "owner", False, False))
        rows = rows_after(final(tr_doc()), "view:rule-master")
        self.assertEqual([r.get("target") for r in rows if r["action"] == "CREATE-RELATIONSHIP" and r.get("object") == "view:rule-master" and str(r.get("target", "")).startswith("class:")], ["class:owner"])
        # a tree node: derive.where actor_class ai comes back from its condition row, its tier from its class row
        old = view_row(doc_in, "view:1.1.3")["payload"]
        self.assertEqual(old["derive"]["where"], {"actor_class": "ai"})
        c = inst(out, "cnd:view:1.1.3:0")
        self.assertEqual(TG.v1_label_parse(c["actor"]), ("actor_class", "ai"))
        self.assertEqual(view_row(out, "view:1.1.3")["payload"], {})

    def test_the_inverse_gives_the_earlier_output_back_whole(self):
        inv = TG.restore_before_v1(final(tr_doc()), STATE["plan"])
        self.assertEqual(TG.b1_canon(inv), TG.b1_canon(STATE["prev"]))

    def test_two_runs_are_byte_equal_and_the_input_pack_is_unchanged(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["out1"], f)), read(os.path.join(STATE["out2"], f)))
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        self.assertEqual(sha(PACK), PACK_SHA)

    def test_the_rows_out_equal_the_rows_in_plus_the_earlier_inserts_plus_87(self):
        self.assertEqual(len(rows_of(STATE["r1"][2])), 276 + STATE["extra"] + 87)


    def test_the_report_and_the_ledger_name_the_field_of_every_value_and_list_the_open_ones(self):
        rep = TG.report_v1(STATE["plan"], (STATE["verify"][2],))
        self.assertIn("FIELD NOT TOLD", rep)
        self.assertIn("CONDITIONS WITH NO OUTCOME: 23", rep)
        self.assertIn("when is an empty container on 35 view(s) and absent on 7", rep)
        led = TG.render_v1_ledger(STATE["plan"], (STATE["verify"][2],))
        self.assertIn("view:1.1.3", led)
        self.assertEqual(sum(1 for l in led.split("\n") if l.startswith("VIEW ")), 42)
        self.assertIn("field not told, LISTED", led)


class TestW5Plants(unittest.TestCase):
    def test_the_control_is_green(self):
        self.assertEqual(findings(tr_doc())[1], [])
        self.assertEqual(reds(verify(tr_doc())), [])

    def test_plant_1_one_condition_row_dropped_reds_i(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: (r.get("payload") or {}).get("instance") == "cnd:view:1.1.3:0")
        recs.pop(k)
        c, p = findings(out)
        self.assertTrue([x for x in p if x.startswith("MECE|")], p[:3])
        self.assertTrue([n for n in reds(verify(out)) if n.startswith("(i) MECE")])

    def test_plant_2_a_tier_written_on_the_wrong_view_reds_ii(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "view:1.1.3" and r.get("target") == "class:owner")
        recs[k]["object"] = "view:1.1.2"
        c, p = findings(out)
        self.assertTrue([x for x in p if x.startswith(("REC|", "MECE|"))], p[:3])
        self.assertTrue([n for n in reds(verify(out)) if n.startswith(("(i) MECE", "(ii) RECOVERY"))])

    def test_plant_3_an_outcome_row_joined_to_the_wrong_condition_reds_ii(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: (r.get("payload") or {}).get("instance") == "cnd:view:1.1.3:0")
        recs.insert(k + 1, {"actor": "any-actor", "action": "verdict:move_to", "rule_cited": "view:1.1.2", "payload": {"instance": "out:view:1.1.2"}})
        recs.insert(k + 2, {"actor": "PC_RUNTIME", "action": "CREATE-RELATIONSHIP", "object": "cnd:view:1.1.3:0", "target": "out:view:1.1.2", "rule_cited": "view:1.1.3", "payload": {"order": "f2s"}})
        c, p = findings(out)
        self.assertTrue([x for x in p if x.startswith(("REC|", "MECE|"))], p[:3])
        self.assertTrue([n for n in reds(verify(out)) if n.startswith(("(i) MECE", "(ii) RECOVERY"))])

    def test_plant_4_a_line_without_its_comment_reds_i(self):
        raw = STATE["table"].split("\n")
        i = next(k for k, l in enumerate(raw) if re.match(r"R\d+ IF ", l) and '"instance":"cnd:' in l)
        p = TG.check_v1_table_text("\n".join(l for k, l in enumerate(raw) if k != i - 1), STATE["plan"], STATE["app_rows"])
        self.assertTrue([x for x in p if "no reasoning comment" in x], p[:3])

    def test_plant_5_a_label_of_another_value_reds_ii(self):
        out = tr_doc()
        inst(out, "cnd:view:1.1.3:0")["actor"] = "label:actor_class:human"
        self.assertTrue([x for x in findings(out)[1] if x.startswith("REC|")])

    def test_plant_5b_a_payload_key_of_no_old_value_on_a_condition_row_reds_ii(self):
        out = tr_doc()
        inst(out, "cnd:view:1.1.3:0")["payload"]["not"] = True
        self.assertTrue([x for x in findings(out)[1] if x.startswith("REC|") and "payload key of no old value" in x])

    def test_plant_6_the_label_in_a_field_its_dimension_does_not_tell_reds_ii(self):
        out = tr_doc()
        c = inst(out, "cnd:view:1.1.3:0")
        c["target"] = c.pop("actor")
        c["actor"] = "any-actor"
        self.assertTrue([x for x in findings(out)[1] if x.startswith(("REC|", "MECE|"))])

    def test_plant_7_the_interim_parameter_row_dropped_reds_i(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: r.get("action") == "parameter" and r.get("object") == "cnd:view:4.1.1:0")
        recs.pop(k)
        self.assertTrue([x for x in findings(out)[1] if x.startswith(("MECE|", "REC|"))])

    def test_plant_8_the_interim_parameter_row_with_the_wrong_value_reds_ii(self):
        out = tr_doc()
        r = next(r for r in rows_of(out) if r.get("action") == "parameter" and r.get("object") == "cnd:view:4.1.1:0")
        r["payload"]["value"] = "label:tree_kind:item_tree"
        self.assertTrue([x for x in findings(out)[1] if x.startswith("REC|")])

    def test_plant_9_a_dropped_key_kept_in_the_view_row_reds_ii_and_iv(self):
        for key, val in (("kind", "view_definition"), ("polarity", "+"), ("tier", "owner"), ("when", {}), ("then", {})):
            out = tr_doc()
            view_row(out, "view:1.1.3")["payload"][key] = val
            self.assertTrue([x for x in findings(out)[1] if x.startswith("REC|")], key)
            self.assertTrue([n for n in reds(verify(out)) if n.startswith(("(ii) RECOVERY", "(iv)"))], key)

    def test_plant_10_the_derive_container_kept_reds_the_clears_and_the_paths(self):
        out = tr_doc()
        view_row(out, "view:1.1.3")["payload"]["derive"] = {"where": {"actor_class": "ai"}}
        self.assertTrue([n for n in reds(verify(out)) if n.startswith(("THE CLEARS PASS", "(ii) RECOVERY"))])

    def test_plant_11_a_view_re_actioned_as_a_drafting_row_reds(self):
        out = tr_doc()
        view_row(out, "view:1.1.3")["action"] = "draft-rule"
        self.assertTrue(reds(verify(out)))

    def test_plant_12_a_second_class_row_reds_i(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "view:1.1.3" and r.get("target") == "class:owner")
        recs.insert(k, copy.deepcopy(recs[k]))
        self.assertTrue([x for x in findings(out)[1] if x.startswith(("MECE|", "REC|"))])

    def test_plant_13_the_tier_class_changed_reds_ii(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "view:1.1.3" and r.get("target") == "class:owner")
        recs[k]["target"] = "class:ordinary"
        self.assertTrue([x for x in findings(out)[1] if x.startswith("REC|")])

    def test_plant_14_a_birth_moved_after_its_first_use_reds_iii(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: r.get("action") == "found-name" and r.get("object") == "label:actor_class:ai")
        row = recs.pop(k)
        recs2, k2 = locate(out, lambda r: (r.get("payload") or {}).get("instance") == "cnd:view:1.1.3:0")
        recs2.insert(k2 + 1, row)
        self.assertTrue([x for x in findings(out)[1] if x.startswith("ORDER|")])
        self.assertTrue([n for n in reds(verify(out)) if n.startswith("(iii) ORDER")])

    def test_plant_15_a_name_no_part_births_reds_iii(self):
        out = tr_doc()
        inst(out, "cnd:view:1.1.3:0")["actor"] = "label:actor_class:ai"
        recs, k = locate(out, lambda r: r.get("action") == "found-name" and r.get("object") == "label:actor_class:ai")
        recs.pop(k)
        p = findings(out)[1]
        self.assertTrue([x for x in p if x.startswith(("ORDER|", "NAME|"))], p[:3])

    def test_plant_16_the_word_the_ledger_retires_in_a_name_this_part_wrote_reds_iii(self):
        out = tr_doc()
        recs, k = locate(out, lambda r: r.get("action") == "found-name" and r.get("object") == "label:actor_class:ai")
        recs[k]["object"] = "label:actor_class:ai-cell"
        p = findings(out)[1]
        self.assertTrue([x for x in p if x.startswith("NAME|") and "LX1" in x], p[:3])
        self.assertTrue([n for n in reds(verify(out)) if n.startswith("(iii) ORDER")])

    def test_plant_17_the_old_value_changed_reds_ii(self):
        doc = copy.deepcopy(STATE["doc"])
        view_row(doc, "view:1.1.3")["payload"]["derive"]["where"] = {"actor_class": "human"}
        c, p = TG.v1_findings(doc, STATE["prev"], final(tr_doc()), STATE["plan"])
        self.assertTrue([x for x in p if x.startswith("REC|")])

    def test_plant_18_a_condition_line_left_out_of_the_table_and_the_run_made_again_reds(self):
        lines = STATE["table"].split("\n")
        k = next(i for i, l in enumerate(lines) if re.match(r"R\d+ IF ", l) and '"instance":"cnd:view:1.1.3:0"' in l and '"action":"any-action"' in l)
        t = "\n".join(lines[:k - 1] + lines[k + 1:])
        d = scratch_dir()
        tp = os.path.join(d, "table.txt")
        write(tp, STATE["early"] + "\n" + t)
        o = TG.run_scratch(STATE["copy"], tp, PATHS, os.path.join(d, "run"))
        self.assertTrue(reds(TG.verify_v1_run(STATE["doc"], STATE["prev"], o[2], o[1], STATE["plan"], (True, "x"), (True, "x"), STATE["extra"])))

    def test_plant_19_a_drop_line_left_out_of_the_table_and_the_run_made_again_reds(self):
        lines = STATE["table"].split("\n")
        k = next(i for i, l in enumerate(lines) if re.match(r"R\d+ IF ", l) and l.endswith("THEN DROP payload.kind"))
        t = "\n".join(lines[:k - 1] + lines[k + 1:])
        d = scratch_dir()
        tp = os.path.join(d, "table.txt")
        write(tp, STATE["early"] + "\n" + t)
        o = TG.run_scratch(STATE["copy"], tp, PATHS, os.path.join(d, "run"))
        self.assertTrue(reds(TG.verify_v1_run(STATE["doc"], STATE["prev"], o[2], o[1], STATE["plan"], (True, "x"), (True, "x"), STATE["extra"])))

    def test_plant_20_a_row_of_the_wrong_polarity_view_the_constant_changed_in_the_old_pack_fails_the_proof(self):
        doc = copy.deepcopy(STATE["doc"])
        view_row(doc, "view:1.1.3")["payload"]["polarity"] = "-"
        res = TG.verify_v1_run(doc, STATE["prev"], tr_doc(), STATE["r1"][1], STATE["plan"], (True, "x"), (True, "x"), STATE["extra"])
        self.assertTrue([n for n in reds(res) if n.startswith("(ii-b)")])


class TestW6Fixtures(unittest.TestCase):
    def modify_full(self, v):
        v["view:rule-master"]["when"] = [{"actor": "program", "action": "CREATE-OP"}, {"action": "CREATE-RULE", "object": "op:X", "not": True}]
        v["view:rule-master"]["then"] = {"move_to": "view:actor-master"}

    def test_a_when_list_and_a_then_item_write_two_condition_rows_one_outcome_row_its_value_and_two_link_rows(self):
        d, doc, prev, plan, out, pp = fixture(self.modify_full)
        k = {}
        for l in plan["lines"]:
            k[l["kind"]] = k.get(l["kind"], 0) + 1
        self.assertEqual((k["COND"] - 23, k["OUTCOME"], k["OUTVALUE"], k["LINK"]), (2, 1, 1, 2))
        res = fverify(doc, prev, plan, out)
        self.assertEqual(reds(res), [])
        rout = rows_of(out[2])
        self.assertEqual(inst(out[2], "cnd:view:rule-master:0"), {"actor": "program", "action": "CREATE-OP", "rule_cited": "view:rule-master", "payload": {"instance": "cnd:view:rule-master:0"}})
        self.assertEqual(inst(out[2], "cnd:view:rule-master:1"), {"actor": "any-actor", "action": "CREATE-RULE", "object": "op:X", "rule_cited": "view:rule-master", "payload": {"instance": "cnd:view:rule-master:1", "not": True}})
        self.assertEqual(inst(out[2], "out:view:rule-master"), {"actor": "any-actor", "action": "verdict:move_to", "rule_cited": "view:rule-master", "payload": {"instance": "out:view:rule-master"}})
        lk = [r for r in rout if r["action"] == "CREATE-RELATIONSHIP" and str(r.get("object", "")).startswith("cnd:view:rule-master:")]
        self.assertEqual([(r["object"], r["target"], r["payload"]) for r in lk], [("cnd:view:rule-master:0", "out:view:rule-master", {"order": "f2s"}), ("cnd:view:rule-master:1", "out:view:rule-master", {"order": "f2s"})])
        vals = [r for r in rout if r["action"] == "parameter" and r.get("object") == "out:view:rule-master"]
        self.assertEqual([(r["target"], r["payload"]) for r in vals], [("param:then.move_to", {"value": "view:actor-master"})])

    def test_plant_3_on_the_fixture_a_link_joined_to_the_wrong_condition_reds(self):
        d, doc, prev, plan, out, pp = fixture(self.modify_full)
        o = copy.deepcopy(out[2])
        recs, k = locate(o, lambda r: r["action"] == "CREATE-RELATIONSHIP" and r.get("object") == "cnd:view:rule-master:0")
        recs[k]["object"] = "cnd:view:rule-master:1"
        res = TG.verify_v1_run(doc, prev, o, out[1], plan, (True, "x"), (True, "x"), 0)
        self.assertTrue([n for n in reds(res) if n.startswith(("(i) MECE", "(ii) RECOVERY"))])
        o = copy.deepcopy(out[2])
        r = next(x for x in rows_of(o) if x["action"] == "CREATE-RELATIONSHIP" and x.get("object") == "cnd:view:rule-master:0")
        r["target"] = "out:view:actor-master"
        self.assertTrue(reds(TG.verify_v1_run(doc, prev, o, out[1], plan, (True, "x"), (True, "x"), 0)))
        o = copy.deepcopy(out[2])
        r = next(x for x in rows_of(o) if x["action"] == "CREATE-RELATIONSHIP" and x.get("object") == "cnd:view:rule-master:0")
        r["payload"] = {"order": "s2s"}
        self.assertTrue(reds(TG.verify_v1_run(doc, prev, o, out[1], plan, (True, "x"), (True, "x"), 0)))
        o = copy.deepcopy(out[2])
        r = next(x for x in rows_of(o) if x["action"] == "parameter" and x.get("object") == "out:view:rule-master")
        r["payload"]["value"] = "view:op-registry"
        self.assertTrue(reds(TG.verify_v1_run(doc, prev, o, out[1], plan, (True, "x"), (True, "x"), 0)))

    def test_the_fixture_births_every_name_it_uses_and_the_class_of_the_tier(self):
        d, doc, prev, plan, out, pp = fixture(self.modify_full)
        st = dict((n["name"], n["status"]) for n in plan["names"])
        for n in ("any-actor", "any-action", "class:owner", "verdict:move_to", "param:then.move_to"):
            self.assertEqual(st[n], "BORN", n)
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])

    def test_a_derive_with_two_members_writes_two_condition_rows_in_order(self):
        d, doc, prev, plan, out, pp = fixture(lambda v: v["view:1.1.1"].update(derive={"where": {"actor_class": "ai", "scope_class": "human"}}))
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])
        c0, c1 = inst(out[2], "cnd:view:1.1.1:0"), inst(out[2], "cnd:view:1.1.1:1")
        self.assertEqual((c0["actor"], c1.get("target")), ("label:actor_class:ai", "label:scope_class:human"))

    def test_held_shapes_write_no_line_and_leave_the_row_alone(self):
        def mod(v):
            v["view:rule-master"]["when"] = {"payload_kind": "observed-file"}
            v["view:actor-master"]["then"] = {"a": "x", "b": "y"}
            v["view:1.1.1"]["derive"] = {"where": {"nonesuch": "x"}}
            v["view:1.1.2"]["derive"] = {"where": {}}
            v["view:1.1.3"]["derive"] = {"where": {"actor_class": 7}}
        d, doc, prev, plan, out, pp = fixture(mod)
        self.assertEqual(sorted(plan["rows"][a["i"]]["object"] for a in plan["held"]), ["view:1.1.1", "view:1.1.2", "view:1.1.3", "view:actor-master", "view:rule-master"])
        for o in ("view:rule-master", "view:actor-master", "view:1.1.1", "view:1.1.2", "view:1.1.3"):
            self.assertFalse([l for l in plan["lines"] if l["i"] is not None and plan["rows"][l["i"]]["object"] == o])
            self.assertTrue(view_row(out[2], o)["payload"], o)
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])
        self.assertEqual(len(plan["live"]), 37)

    def test_more_than_five_held_views_is_the_stop(self):
        def mod(v):
            for o in ("view:rule-master", "view:actor-master", "view:resource-master", "view:permission-master", "view:relationship-master", "view:op-registry"):
                v[o]["when"] = {"payload_kind": "observed-file"}
        with self.assertRaises(TG.Refusal) as cm:
            fixture(mod)
        self.assertIn("STOP (a)", str(cm.exception))

    def test_the_hold_constant_holds_the_seven_views_whose_field_cannot_be_told_and_stops(self):
        with self.assertRaises(TG.Refusal) as cm:
            fixture(None, untold="hold")
        self.assertIn("STOP (a)", str(cm.exception))
        self.assertIn("7 views", str(cm.exception))

    def test_with_the_hold_constant_a_single_untold_view_is_held_and_the_rest_written(self):
        def mod(v):
            for o, p in v.items():
                if "derive" in p and next(iter(p["derive"]["where"])) in ("liveness", "tree_kind"):
                    p["derive"]["where"] = {"actor_class": "ai"}
            v["view:4.1.1"]["derive"]["where"] = {"liveness": "active"}
        d, doc, prev, plan, out, pp = fixture(mod, untold="hold")
        self.assertEqual([plan["rows"][a["i"]]["object"] for a in plan["held"]], ["view:4.1.1"])
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])

    def test_a_kind_that_is_not_the_constant_is_kept_as_an_interim_parameter_row_and_a_polarity_that_is_not_stays(self):
        def mod(v):
            v["view:1.1.3"]["kind"] = "view_other"
            v["view:1.2"]["polarity"] = "-"
        d, doc, prev, plan, out, pp = fixture(mod)
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])
        ps = [r for r in rows_of(out[2]) if r["action"] == "parameter" and r.get("target") == "param:view-kind"]
        self.assertEqual([(r["object"], r["payload"]["value"]) for r in ps], [("view:1.1.3", "label:view-kind:view_other")])
        self.assertEqual(view_row(out[2], "view:1.2")["payload"].get("polarity"), "-")
        self.assertNotIn("polarity", view_row(out[2], "view:1.1.3")["payload"])
        self.assertNotIn("kind", view_row(out[2], "view:1.1.3")["payload"])

    def test_two_tier_values_write_two_lines_and_a_view_with_no_tier_none(self):
        def mod(v):
            v["view:1.1.3"]["tier"] = "ordinary"
            del v["view:1.2"]["tier"]
        d, doc, prev, plan, out, pp = fixture(mod)
        tl = [l for l in plan["lines"] if l["kind"] == "TIER"]
        self.assertEqual(sorted(len(l["carry"]) for l in tl), [1, 40])
        self.assertFalse([l for l in tl if 'AND object in' in l["text"]])
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])
        self.assertEqual(sum(1 for r in rows_of(out[2]) if r["action"] == "CREATE-RELATIONSHIP" and r.get("target") == "class:ordinary"), 1)

    def test_a_held_view_that_carries_a_tier_is_left_out_of_the_tier_line(self):
        def mod(v):
            v["view:rule-master"]["when"] = {"payload_kind": "observed-file"}
        d, doc, prev, plan, out, pp = fixture(mod)
        tl = next(l for l in plan["lines"] if l["kind"] == "TIER")
        self.assertEqual(len(tl["carry"]), 41)
        self.assertIn(" AND object in [", tl["text"])
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])
        self.assertEqual(sum(1 for r in rows_of(out[2]) if r["action"] == "CREATE-RELATIONSHIP" and r.get("object") == "view:rule-master" and r.get("target") == "class:owner"), 0)

    def test_empty_lists_are_empty_containers_too(self):
        def mod(v):
            v["view:1.1"]["when"] = []
            v["view:1.2"]["then"] = []
        d, doc, prev, plan, out, pp = fixture(mod)
        self.assertEqual(plan["views"][next(i for i in plan["idx"] if plan["rows"][i]["object"] == "view:1.1")]["empty"], {"when": "[]", "then": "{}"})
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])

    def test_a_view_with_a_then_and_no_when_has_an_outcome_row_and_no_link(self):
        d, doc, prev, plan, out, pp = fixture(lambda v: v["view:actor-master"].update(then={"move_to": "view:rule-master"}))
        self.assertEqual([l["kind"] for l in plan["lines"] if l["i"] is not None and plan["rows"][l["i"]]["object"] == "view:actor-master" and l["kind"] in ("OUTCOME", "OUTVALUE", "LINK")], ["OUTCOME", "OUTVALUE"])
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])

    def test_the_stop_c_a_value_the_rows_do_not_give_back_is_kept_not_stopped(self):
        d, doc, prev, plan, out, pp = fixture(lambda v: v["view:1.1.3"].update(kind="odd"))
        self.assertEqual(plan["views"][next(i for i in plan["idx"] if plan["rows"][i]["object"] == "view:1.1.3")]["kind_dev"], "odd")
        self.assertEqual(reds(fverify(doc, prev, plan, out)), [])



if __name__ == "__main__":
    unittest.main()
