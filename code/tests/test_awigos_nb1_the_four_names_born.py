# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for one default-off switch of the table tool: four names the old record used and never declared a birth for, born before their first use, so that four held rows and the rows inserted over them are written).
# NON-GOAL: no offensive capability — these tests build and read over scratch copies. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-NB1 - THE FOUR UNBORN NAMES BORN: THE CLASS CATEGORY_PACK AND THREE OPERATIONS, BEFORE FIRST USE (tools/refound/table_gen.py, the switch NB1_BIRTHS).

Plan sha256 fa6edd67e9dbfaac5e29e76a4cf7005663a22e130706fbd9d1c08a89568f6cd5 (mtr's cut, archi's countersign :8973, mgr's dispatch :8987). The binding read for tests/suite_classes.py is the tool's path: tools/refound/table_gen.py.
HOST ONLY. Every expected figure is typed by hand from the unit's A0 census (A0-census.txt, A0-base-hashes.txt) and its A2 runs, taken by command before this module was written (rule 16). The READERS below are written apart
from the tool's templates: they read the candidate files (lines and names) and the combined tables, never the tool's own plan.

  T0   static: the switch is default OFF; the band starts above every id the chain writes with every switch on; the three operations and the one kind are the declared constants
  T1   the plan over the held world's rows alone (no translator): four lines, each holding on exactly one held row; the DEPARTURES; each premise that fails refuses (plants on copies)
  T2   ON (A2 i, ii): the four names are born before their first use; old rows 163, 166, 167 and 388 and the 25 rows inserted over them are written; 0 refused, 0 listed
  T3   NO LINE LOST (A2 iii): the switch-on output is the switch-off output plus the added lines, in the tables (ids and text) and in the candidates (name level); PLANT 2
  T4   OFF IS UNCHANGED (A2 v): the switch off, the tables and the candidates equal the bytes taken before the first edit; PLANT 1 (the class line removed: the rows are refused again)
  T5   TWO RUNS BYTE-EQUAL (A2 vi); the evidence file DEPARTURES.tsv equals the plan's departures; the real pack and the held world are unchanged
"""
import collections
import contextlib
import hashlib
import importlib.util
import io
import os
import re
import shutil
import sys
import tempfile
import unittest

import driver_runs as DR          # NOTE[RR1O] the driver's output figures are read from tests/baselines/DRIVER-OUTPUT-FIGURES.tsv

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")      # tools/refound/table_gen.py
NFTOOL = os.path.join(REPO, "tools", "refound", "new_founding.py")
LIFT = os.path.join(REPO, "tools", "refound", "lift.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVID = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVID, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
DEPARTURES = os.path.join(EVID, "AWIG-NB1-THE-FOUR-UNBORN-NAMES-BORN-THE-CLASS-CATEGORY-PACK-AND-THREE-OPERATIONS-BEFORE-FIRST-USE-SO-THE-FOUR-HELD-ROWS-ARE-WRITTEN", "DEPARTURES.tsv")

# ---- typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written) -------------------------------------------------------------------------------------------
PACK_SHA = DR.pin("PACK_SHA")
HELD_MD5 = DR.pin("HELD_MD5")
BAND_FIRST = 9800                       # NB1_FIRST: above TH1B's 9633 (the highest id with every switch on), G-LIT's 9000 band and every part's range (the highest, N1's, is 3885)
HIGHEST_OTHER_ID = 9633
NAMES_OPS = ("attestation", "dual-audit-record", "dual-audit-b-record")
HELD_OLD_ROWS = {"attestation": [163, 388], "dual-audit-record": [166], "dual-audit-b-record": [167]}
REFUSED_BEFORE = 29                      # the rows the form refused: 4 held rows + 23 LINK rows over old rows 60 to 69, 233 to 244, 350 + 2 SECOND rows over old rows 163 and 388
ADDED_LINES = 33                         # 29 rows now written + the 4 births
BASE_OFF = {"pack_table": DR.figure("off-byref", "pack-table", "sha256"), "held_table": DR.figure("off-byref", "held-table", "sha256"),
    "pack_cs": DR.figure("off-byref", "pack-candidate", "sha256"), "pack_ns": DR.figure("off-byref", "pack-names", "sha256"),
    "held_cs": DR.figure("off-byref", "held-candidate", "sha256"), "held_ns": DR.figure("off-byref", "held-names", "sha256")}          # NOTE[RR1O] the switch-off figures, read from the file (were six hash literals)
FREE_GAP_IN_T4 = (29, 614)               # a part's constant range (tools/refound/lift.py CHAIN_PARTS: T4) inside which PLANT 2 places the births

SCRATCH = []
STATE = {}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def md5(path):
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-nb1-")
    SCRATCH.append(d)
    return d


NF = load("awigos_nb1_driver_under_test", NFTOOL)
TG = NF.tg                                    # the table tool as the driver loaded it: one module instance, so a switch set here is the switch the driver's calls see
LIFT_MOD = load("awigos_nb1_lift_under_read", LIFT)
ALL_SEVEN = tuple(k for k in TG.TH1_SWITCHES if k != "TH1_BY_VALUE")


def setUpModule():
    d = scratch()
    held, pack, stream = os.path.join(d, "held-copy.jsonl"), os.path.join(d, "pack-copy.json"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(PACK, pack)
    shutil.copyfile(STREAM, stream)
    assert sha(pack) == PACK_SHA, "the scratch copy is not the founding pack"
    assert md5(held) == HELD_MD5, "the scratch copy is not the held world"
    STATE.update(dir=d, pack=pack, held=held, stream=stream, held_rows=TG.h1_read_world(held))


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


@contextlib.contextmanager
def switches(nb1, seven=False):
    saved = dict((k, getattr(TG, k)) for k in TG.TH1_SWITCHES)
    saved_nb1 = TG.NB1_BIRTHS
    try:
        TG.NB1_BIRTHS = nb1
        for k in ALL_SEVEN if seven else ():
            setattr(TG, k, True)
        yield
    finally:
        TG.NB1_BIRTHS = saved_nb1
        for k, v in saved.items():
            setattr(TG, k, v)


def seven_build_pack_table(NFm):
    """The driver's build_pack_table with the four line-id floors TH1 owes (the one change RR1's driver owes; as TH1B's commands/nf_all_on.py)."""
    def build_pack_table(ctx, scr):
        with NFm.capture_b1_plan() as box:
            c = TG.v1_chain(ctx.doc, ctx.t2_entries, ctx.app_rows, ctx.table2, ctx.a.table2, ctx.pack, ctx.a.inventory, os.path.join(scr, "g1-prev"))
        early, last_g1, prev = c["early"], c["last_id"], c["prev"]
        fl = TG.th1_floors(last_g1)
        plans, pieces, problems = {}, {}, []
        vp = TG.v1_plan(ctx.doc, prev, ctx.app_rows, max(last_g1, fl["V1"]) + 1)
        pieces["V1"] = TG.render_v1_table(vp, ["part five-j's lines as the combined run takes them (their own header is in V1's TABLE.txt)"])
        problems += TG.check_v1_table_text(pieces["V1"], vp, ctx.app_rows) + TG.v1_generation_conservation(vp)
        plans["V1"] = vp
        ip = TG.iw1_plan(ctx.doc, prev, ctx.app_rows, max(last_g1, fl["IW1"]) + 1)
        pieces["IW1"] = TG.render_iw1_table(ip, ["part five-l's lines as the combined run takes them (their own header is in IW1's TABLE.txt)"])
        problems += TG.check_iw1_table_text(pieces["IW1"], ip, ctx.app_rows) + TG.iw1_generation_conservation(ip)
        plans["IW1"] = ip
        lp = TG.lx1_plan(ctx.doc, prev, ctx.app_rows, max(last_g1, fl["LX1"]) + 1)
        pieces["LX1"] = TG.render_lx1_table(lp, ["part seven's lines (the output sides, then the kind lines of KR1 and the frame of kinds of KL1) as the combined run takes them (their own header is in LX1's TABLE.txt)"])
        problems += TG.check_lx1_table_text(pieces["LX1"], lp, ctx.app_rows) + TG.lx1_generation_conservation(lp)
        plans["LX1"] = lp
        text = early + "\n" + pieces["V1"] + "\n" + pieces["IW1"] + "\n" + pieces["LX1"]
        return {"text": text, "early": early, "pieces": pieces, "plans": plans, "last_g1": last_g1, "prev_g1": prev, "b1_plan": box["plan"], "problems": problems}
    return build_pack_table


def run_driver(tag, nb1, seven=False, plan_patch=None):
    """The whole driver ONCE over scratch copies (the pack, the held world, the filed stream), the held world's candidate on. -> {dir, res, held_table (text), pack_table (text), files}. plan_patch(plan) -> plan alters the NB1 plan
    for a plant. The switches and the driver's functions are put back whatever happens."""
    if tag in STATE:
        return STATE[tag]
    d = os.path.join(STATE["dir"], tag)
    os.makedirs(d)
    a = NF.parse_args(["--pack", STATE["pack"], "--held-world", STATE["held"], "--obs-stream", STATE["stream"], "--out", os.path.join(d, "run"), "--skip-own-checks", "--by-reference", "--held-world-candidate"])
    saved_hwt, saved_bpt, saved_plan = NF.held_world_table, NF.build_pack_table, TG.nb1_plan
    box = {}

    def held_world_table(ctx, a_, out_, ptxt):
        text, counts = saved_hwt(ctx, a_, out_, ptxt)
        box["held_table"] = text
        return text, counts
    try:
        with switches(nb1, seven):
            NF.held_world_table = held_world_table
            if seven:
                NF.build_pack_table = seven_build_pack_table(NF)
            if plan_patch:
                TG.nb1_plan = lambda *x, **k: plan_patch(saved_plan(*x, **k))
            res = NF.run(a)
    finally:
        NF.held_world_table, NF.build_pack_table, TG.nb1_plan = saved_hwt, saved_bpt, saved_plan
    out = os.path.join(d, "run")
    st = {"dir": out, "res": res, "held_table": box["held_table"], "pack_table": read(os.path.join(out, "COMBINED-TABLE.txt"))}
    st["cs"], st["ns"] = sha(os.path.join(out, "candidate-founding.lines")), sha(os.path.join(out, "candidate-names.tsv"))
    st["hcs"], st["hns"] = sha(os.path.join(out, "held", "candidate-founding.lines")), sha(os.path.join(out, "held", "candidate-names.tsv"))
    st["pt"], st["ht"] = hashlib.sha256(st["pack_table"].encode()).hexdigest(), hashlib.sha256(st["held_table"].encode()).hexdigest()
    STATE[tag] = st
    return st


def off_state():
    return run_driver("off", False)


def on_state():
    return run_driver("on", True)


# ---- the readers: written apart from the tool's templates; they read the files the driver wrote ---------------------------------------------------------------------------------------------------
def table_lines(text):
    out = {}
    for ln in text.split("\n"):
        m = re.match(r"R(\d+) ", ln)
        if m:
            assert int(m.group(1)) not in out, "a line id stands twice: R" + m.group(1)
            out[int(m.group(1))] = ln
    return out


def cand_lines(d):
    """The candidate's lines at NAME level: every z.<id> replaced by its name, the three time tokens dropped. -> [text]."""
    names = {}
    for ln in read(os.path.join(d, "candidate-names.tsv")).splitlines():
        a, _s, b = ln.partition("\t")
        names[a] = b
    out = []
    for ln in read(os.path.join(d, "candidate-founding.lines")).splitlines():
        toks = ln.split(" ")
        toks = toks[:-3] if len(toks) > 3 else toks
        out.append(" ".join(re.sub(r"z\.[0-9A-Za-z]+(?:-z\.[0-9A-Za-z]+)?", lambda m: "<" + "|".join(names.get(x, x) for x in m.group(0).split("-")) + ">", t) if "z." in t else t for t in toks))
    return out


def raw_cand(d):
    """-> ([fields of each line], {id: name}): the row lines of the held candidate split on the space, and its names file."""
    names = {}
    for ln in read(os.path.join(d, "candidate-names.tsv")).splitlines():
        a, _s, b = ln.partition("\t")
        names[a] = b
    return [ln.split(" ") for ln in read(os.path.join(d, "candidate-founding.lines")).splitlines()], names


def ids_of(names, want):
    return sorted(i for i, n in names.items() if n == want)


def birth_before_use(d, name, op=False):
    """(birth line number, first use line number, how many births) of `name` in the held candidate at d. A row is `actor action object target rule t1 t2 t3`; a field may carry `id:payload`. The names file cuts the role prefix, so more than
    one id may carry the name category_pack (the kind label too): the CLASS is the id a link row's target (`id:geometry`) points at. An operation's first use is the first line whose ACTION field (before the colon) is its id.
    A birth is a line whose OBJECT field is the id. -> (birth, first_use, births)."""
    rows, names = raw_cand(d)
    ids = ids_of(names, name)
    if op:
        use = dict((i, [k for k, f in enumerate(rows, 1) if f[1].split(":")[0] == i]) for i in ids)
    else:
        use = dict((i, [k for k, f in enumerate(rows, 1) if len(f) > 4 and f[3].split(":")[0] == i]) for i in ids)
    chosen = [i for i in ids if use[i]]
    assert len(chosen) == 1, "the name %s: ids %s, ids used %s" % (name, ids, chosen)
    nid = chosen[0]
    births = [k for k, f in enumerate(rows, 1) if len(f) > 3 and f[2] == nid]
    return (births[0] if births else None), min(use[nid]), len(births)


def check_added_only(off_tables, on_tables, ranges, band_first):
    """Table rule (i) and (ii) of archi :8964: for each table (pack, held) every OFF line stands in ON with the same text; the ids ON less OFF are all in the band (at or above band_first, above the highest OFF id, inside no range).
    -> ([problem], {label: added ids})."""
    problems, added_all = [], {}
    for label in off_tables:
        a, b = table_lines(off_tables[label]), table_lines(on_tables[label])
        gone = sorted(set(a) - set(b))
        changed = sorted(i for i in set(a) & set(b) if a[i] != b[i])
        added = sorted(set(b) - set(a))
        added_all[label] = added
        if gone:
            problems.append("%s: %d line(s) lost, ids %s" % (label, len(gone), gone[:8]))
        if changed:
            problems.append("%s: %d line(s) changed, ids %s" % (label, len(changed), changed[:8]))
        mx = max(i for i in a if i < TG.O1F_FIRST)          # BUILD 3B: the band of part O1 (TG.O1F_FIRST up) stands above this unit's band and is lit by the same seven switches in both runs; the highest id is read below it
        low = [i for i in added if i < band_first or i <= mx]
        if low:
            problems.append("%s: added id(s) %s are below the band %d or not above the highest id %d" % (label, low[:8], band_first, mx))
        inside = [(i, n) for i in added for lo, hi, n in ranges if lo <= i <= hi]
        if inside:
            problems.append("%s: added id(s) inside a part's constant range: %s" % (label, inside[:8]))
    return problems, added_all


def lift_ranges():
    return [(a, b, n) for a, b, n in LIFT_MOD.CHAIN_PARTS] + [(a, b, n) for v in LIFT_MOD.SECTION_PARTS.values() for a, b, n in v]


class T0Static(unittest.TestCase):
    def test_switch_default_off_and_constants(self):
        self.assertIs(TG.NB1_BIRTHS, False)
        self.assertEqual(TG.NB1_FIRST, BAND_FIRST)
        self.assertEqual(tuple(TG.NB1_OPERATIONS), NAMES_OPS)
        self.assertEqual(tuple(TG.NB1_CLASS_KINDS), ("category_pack",))

    def test_band_is_above_every_id_and_every_range(self):
        top = max(hi for _lo, hi, _n in lift_ranges())
        self.assertGreater(BAND_FIRST, top)
        self.assertGreater(BAND_FIRST, HIGHEST_OTHER_ID)
        self.assertGreater(BAND_FIRST, TG.TH1B_LANDING_FIRST + 300)
        self.assertGreater(BAND_FIRST, TG.TH1_LIT_FIRST + 400)

    def test_main_reads_the_flag_and_restores_it(self):
        self.assertEqual(tuple(TG.NB1_FLAGS), (("--nb1-births", "NB1_BIRTHS"),))
        saved = TG.NB1_BIRTHS
        try:
            TG.NB1_BIRTHS = False
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    TG.main(["--nb1-births", "--help"])                   # the flag is read for this one call; the call ends at the help; the switch is put back
            self.assertIs(TG.NB1_BIRTHS, False)
            TG.NB1_BIRTHS = True
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    TG.main(["--help"])
            self.assertIs(TG.NB1_BIRTHS, True)                           # a switch the driver set stays as the driver set it
        finally:
            TG.NB1_BIRTHS = saved
        self.assertIs(TG.NB1_BIRTHS, saved)


class T1Plan(unittest.TestCase):
    def rows(self):
        return STATE["held_rows"]

    def test_four_lines_each_on_one_row(self):
        plan = TG.nb1_plan(self.rows())
        self.assertEqual([ln["lid"] for ln in plan["lines"]], ["R9800", "R9801", "R9802", "R9803"])
        self.assertEqual([ln["kind"] for ln in plan["lines"]], ["NB1-CLASS", "NB1-OPERATION", "NB1-OPERATION", "NB1-OPERATION"])
        self.assertEqual(TG.nb1_generation_conservation(plan), [])
        # the readers: apart from the plan's own anchor_row, parse each line and count the rows it holds on
        rows = self.rows()
        for ln, want in zip(plan["lines"], (1, 163, 166, 167)):
            parsed = TG.rule_table.parse_table(ln["text"])[0]
            held = [i + 1 for i, r in enumerate(rows) if TG.rule_table.condition_holds(parsed, r)]
            self.assertEqual(held, [want], ln["text"][:120])

    def test_class_line_is_the_founders_found_name_with_no_rule_cited(self):
        ln = TG.nb1_plan(self.rows())["lines"][0]
        self.assertEqual(ln["tmpl"], {"actor": "PC_RUNTIME", "action": "found-name", "object": "class:category_pack"})
        self.assertEqual(ln["tier"], "constitutional")
        self.assertEqual(ln["era"], "z")
        self.assertIn("INSERT BEFORE row", ln["text"])
        self.assertIn('payload.founding_version is "1.38.0"', ln["text"])        # the first of the two founding events of the held world, so the class is born once

    def test_operation_lines_record_the_old_rows_own_actor_and_rule(self):
        plan = TG.nb1_plan(self.rows())
        for ln in plan["lines"][1:]:
            self.assertEqual(ln["tmpl"]["action"], "CREATE-OP")
            self.assertEqual(ln["tmpl"]["actor"], "@actor")
            self.assertEqual(ln["tmpl"]["rule_cited"], "@rule_cited")
            self.assertTrue(ln["tmpl"]["object"].startswith("op:"))
            self.assertNotIn("payload", ln["tmpl"])                  # no input is declared: no row states them (plan stop (c))

    def test_departures(self):
        plan = TG.nb1_plan(self.rows())
        got = [(d["old_row"], d["operation"], d["use"]) for d in plan["departures"]]
        self.assertEqual(got, [(163, "op:attestation", "first"), (166, "op:dual-audit-record", "first"), (167, "op:dual-audit-b-record", "first"), (388, "op:attestation", "again")])
        text = TG.nb1_departures_text(plan)
        self.assertEqual(len(text.splitlines()), 5)

    def test_premise_failures_refuse(self):
        rows = [dict(r) for r in self.rows()]
        # an operation already declared in the held world
        declared = rows[:162] + [{"actor": "SYSTEM", "action": "CREATE-OP", "object": "op:attestation", "rule_cited": "BOOT-INT", "payload": {}}] + rows[162:]
        with self.assertRaises(TG.Refusal):
            TG.nb1_plan(declared)
        # the class already born
        born = rows[:59] + [{"actor": "PC_RUNTIME", "action": "found-name", "object": "class:category_pack", "payload": {}}] + rows[59:]
        with self.assertRaises(TG.Refusal):
            TG.nb1_plan(born)
        # no member of the kind
        nomember = [r for r in rows if not (r["action"] == "CREATE-INFO" and (r.get("payload") or {}).get("kind") == "category_pack")]
        with self.assertRaises(TG.Refusal):
            TG.nb1_plan(nomember)
        # an operation in no row
        nouse = [r for r in rows if r["action"] != "dual-audit-record"]
        with self.assertRaises(TG.Refusal):
            TG.nb1_plan(nouse)
        # the first row is not the sealing row
        with self.assertRaises(TG.Refusal):
            TG.nb1_plan(rows[1:])


class T2On(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.off, cls.on = off_state(), on_state()

    def test_driver_green_and_the_hole_closed(self):
        self.assertEqual(self.on["res"]["red"], 0, [x for x in self.on["res"]["checks"] if not x[1]])
        self.assertEqual(self.off["res"]["red"], 0)
        h_off, h_on = self.off["res"]["held"], self.on["res"]["held"]
        self.assertEqual(len(h_off["acc"]["refused"]), REFUSED_BEFORE)
        self.assertEqual(len(h_off["acc"]["listed"]), 4)
        self.assertEqual(sorted(h_off["cand"]["unborn"]), sorted(["class:category_pack"] + list(NAMES_OPS)))
        self.assertEqual(len(h_on["acc"]["refused"]), 0)
        self.assertEqual(len(h_on["acc"]["listed"]), 0)
        self.assertEqual(h_on["cand"]["unborn"], [])
        self.assertEqual(len(h_on["acc"]["translated"]), 388)

    def test_four_held_rows_are_translated(self):
        tr = read(os.path.join(self.on["dir"], "held", "HELD-WORLD-TRANSLATED.tsv")).splitlines()
        got = set(int(x.split("\t")[0]) for x in tr[1:])
        for r in (163, 166, 167, 388):
            self.assertIn(r, got)
        self.assertEqual(len(got), 388)
        listed = read(os.path.join(self.on["dir"], "held", "HELD-WORLD-LISTED.tsv")).splitlines()
        self.assertEqual(len(listed), 1)                           # the header only
        unb = read(os.path.join(self.on["dir"], "held", "HELD-UNBORN.tsv")).splitlines()
        self.assertEqual(len(unb), 1)

    def test_class_born_before_its_first_use_once(self):
        birth, first, n = birth_before_use(os.path.join(self.on["dir"], "held"), "category_pack")
        self.assertEqual(n, 1)
        self.assertIsNotNone(first)
        self.assertLess(birth, first)
        # off: no link row targets the class (the 23 rows are refused), so no id of the name is the class
        rows, names = raw_cand(os.path.join(self.off["dir"], "held"))
        self.assertEqual([i for i in ids_of(names, "category_pack") if any(len(f) > 4 and f[3].split(":")[0] == i for f in rows)], [])
        self.assertEqual(ids_of(names, "op:attestation") + ids_of(names, "op:dual-audit-record") + ids_of(names, "op:dual-audit-b-record"), [])

    def test_each_operation_born_once_immediately_before_its_first_use(self):
        d = os.path.join(self.on["dir"], "held")
        for op in NAMES_OPS:
            birth, first, n = birth_before_use(d, "op:" + op, op=True)
            self.assertEqual(n, 1, op)
            self.assertLess(birth, first, op)
            self.assertEqual(birth + 1, first, op)                  # the declaration row stands just before the old row that used it

    def test_pack_candidate_is_the_same_with_the_switch_on(self):
        self.assertEqual((self.on["cs"], self.on["ns"]), (self.off["cs"], self.off["ns"]))
        self.assertEqual(self.on["pt"], self.off["pt"])           # the pack's combined table is byte-equal: the lines are the held world's


class T3NoLineLost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.off, cls.on = off_state(), on_state()

    def tables(self, st):
        return {"pack": st["pack_table"], "held": st["held_table"]}

    def test_tables_added_only_in_the_band(self):
        problems, added = check_added_only(self.tables(self.off), self.tables(self.on), lift_ranges(), BAND_FIRST)
        self.assertEqual(problems, [])
        self.assertEqual(added["pack"], [])
        self.assertEqual(added["held"], [9800, 9801, 9802, 9803])
        self.assertEqual(len(table_lines(self.on["held_table"])) - len(table_lines(self.off["held_table"])), 4)

    def test_held_candidate_is_off_plus_the_added_lines(self):
        ref, new = cand_lines(os.path.join(self.off["dir"], "held")), cand_lines(os.path.join(self.on["dir"], "held"))
        cr, cn = collections.Counter(ref), collections.Counter(new)
        self.assertEqual(sum((cr - cn).values()), 0)
        self.assertEqual(sum((cn - cr).values()), ADDED_LINES)
        self.assertEqual(len(new) - len(ref), ADDED_LINES)
        # the added lines: 4 births and the rows that were refused
        added = list((cn - cr).elements())
        self.assertEqual(sum(1 for x in added if "<CREATE-OP>" in x and "op:" in x.split(" ")[2] and x.split(" ")[2] in ("<op:attestation>", "<op:dual-audit-record>", "<op:dual-audit-b-record>")), 3)
        self.assertEqual(sum(1 for x in added if x.split(" ")[2] == "<category_pack>" and x.split(" ")[1] == "<CREATE-INFO>"), 1)

    def test_plant_2_a_birth_inside_another_parts_range_is_named_red(self):
        """PLANT 2: the four lines placed inside T4's constant range on a copy of the switch-off held table, the ids from there on moving up by four (the ids are dense: no id is free inside a range, so a line placed there moves the
        later ones, as TH1's landing lines did). The check goes red and names the lines lost and the ids inside the range. The control is the real band, which passes the same check."""
        lo, hi = FREE_GAP_IN_T4
        at = 100
        self.assertTrue(lo <= at <= hi)
        ids_off = table_lines(self.off["held_table"])
        self.assertEqual([i for i in range(lo, hi + 1) if i not in ids_off], [], "the ids inside T4's range are not dense: the plant's premise moved")
        plan = TG.nb1_plan(STATE["held_rows"], first_id=at)
        self.assertEqual([ln["lid"] for ln in plan["lines"]], ["R100", "R101", "R102", "R103"])
        n = len(plan["lines"])
        planted = {}
        for i, ln in ids_off.items():
            j = i + n if i >= at else i
            planted[j] = re.sub(r"^R\d+", "R%03d" % j, ln, count=1)
        for ln in plan["lines"]:
            planted[int(ln["lid"][1:])] = ln["text"]
        text = "\n".join(planted[i] for i in sorted(planted)) + "\n"
        problems, added = check_added_only({"held": self.off["held_table"]}, {"held": text}, lift_ranges(), BAND_FIRST)
        self.assertTrue(problems, "the check did not go red")
        self.assertTrue(any("line(s) lost" in p for p in problems), problems)            # the lines whose ids moved are named by id
        self.assertTrue(any("inside a part's constant range" in p for p in problems), problems)
        self.assertTrue(any("below the band" in p for p in problems), problems)
        self.assertGreater(len(added["held"]), 0)
        ok, _a = check_added_only({"held": self.off["held_table"]}, {"held": self.on["held_table"]}, lift_ranges(), BAND_FIRST)
        self.assertEqual(ok, [])


class T4OffUnchanged(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.off, cls.on = off_state(), on_state()

    def test_off_equals_the_bytes_taken_before_the_first_edit(self):
        o = self.off
        self.assertEqual({"pack_table": o["pt"], "held_table": o["ht"], "pack_cs": o["cs"], "pack_ns": o["ns"], "held_cs": o["hcs"], "held_ns": o["hns"]}, BASE_OFF)

    def test_on_with_the_seven_switches_is_off_plus_the_added_lines(self):
        s_off, s_on = run_driver("off7", False, seven=True), run_driver("on7", True, seven=True)
        self.assertEqual(s_on["res"]["red"], 0)
        problems, added = check_added_only({"pack": s_off["pack_table"], "held": s_off["held_table"]}, {"pack": s_on["pack_table"], "held": s_on["held_table"]}, lift_ranges(), BAND_FIRST)
        self.assertEqual(problems, [])
        # BUILD 3B: the seven switches include TH1_LANDING, which lights part O1's band of object-template facts (TG.O1F_FIRST up) in BOTH runs: the off run already holds it, one run of ids, so the added lines are NB1's four alone
        off_band = [i for i in table_lines(s_off["held_table"]) if i >= TG.O1F_FIRST]
        self.assertTrue(off_band)
        self.assertEqual(off_band, list(range(TG.O1F_FIRST, TG.O1F_FIRST + len(off_band))))
        self.assertEqual(added["held"], [9800, 9801, 9802, 9803])
        self.assertEqual((s_on["cs"], s_on["ns"]), (s_off["cs"], s_off["ns"]))
        ref, new = cand_lines(os.path.join(s_off["dir"], "held")), cand_lines(os.path.join(s_on["dir"], "held"))
        cr, cn = collections.Counter(ref), collections.Counter(new)
        self.assertEqual(sum((cr - cn).values()), 0)
        self.assertEqual(sum((cn - cr).values()), ADDED_LINES)
        self.assertEqual(len(s_on["res"]["held"]["acc"]["refused"]), 0)

    def test_plant_1_the_class_line_removed_the_rows_are_refused_again(self):
        """PLANT 1: the class line taken out of the plan on a copy: the 23 link rows are refused as unborn again (the control is the ON run, 0 refused)."""
        def drop_class(plan):
            plan["lines"] = [ln for ln in plan["lines"] if ln["kind"] != "NB1-CLASS"]
            return plan
        s = run_driver("plant1", True, plan_patch=drop_class)
        h = s["res"]["held"]
        self.assertEqual(h["cand"]["unborn"], ["class:category_pack"])
        self.assertEqual(len(h["acc"]["refused"]), 23)
        self.assertEqual(len(h["acc"]["listed"]), 0)               # the four operations are born, so the four old rows stand
        self.assertEqual(len(on_state()["res"]["held"]["acc"]["refused"]), 0)


class T5Repeat(unittest.TestCase):
    def test_two_runs_byte_equal(self):
        a, b = run_driver("on", True), run_driver("on_again", True)
        self.assertEqual((a["cs"], a["ns"], a["hcs"], a["hns"], a["pt"], a["ht"]), (b["cs"], b["ns"], b["hcs"], b["hns"], b["pt"], b["ht"]))

    def test_departures_file_equals_the_plan(self):
        plan = TG.nb1_plan(STATE["held_rows"])
        self.assertEqual(read(DEPARTURES), TG.nb1_departures_text(plan))

    def test_real_inputs_unchanged(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)


if __name__ == "__main__":
    unittest.main()
