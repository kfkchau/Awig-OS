# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a driver that applies every built table of the refounding chain in order to a scratch copy of the founding pack,
# lifts the result to the new written form and writes a candidate new-form founding file with the names table as a second file beside it; the three default-off switches of table_gen.py that make the names order check
# green: the R-4 order of the vocabulary packs' link rows, the re-pointed exception E5 and the sixth exception E6). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-NF1 - THE NEW FOUNDING IN FULL, STEP ONE: tools/refound/new_founding.py
(plan sha256 993c99e2fe803e4fc60162f07e725abae32e08563e5fc2e7386039ed81ef8a4a; the mechanical deltas of board :8658 ride it. The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.)

HOST ONLY. The scratch input is the pack copy and the held world copy this module makes in a folder it makes and removes by its explicit path. Every expected figure is typed by hand from the unit's A0 census and A2 runs,
taken by command before this module was written (rule 16).

  T0  static: the driver carries the provenance header, imports no src module, spells not the word LX1 retires; the three switches are default OFF and the pinned constants of the names part are as the N1 module pins them.
  E   the sixth exception E6 (board :8658): the triple by NAME, exactly two uses, N1's own constant (its definition line does not read R1), tagged the layer-2 cycle; on crafted rows it covers the two cites when on and
      none when off; a changed object name reds; the real chain's R1 order check finds exactly E6's two cites, and a changed E6 reds the comparison.
  R4  the R-4 order on crafted rows: a member created after the pack row moves the anchor to its creating row with literal object, actor and rule cited; off, nothing moves.
  A2  (i) the chain run whole, the names order check green with E1 E2 E3 E5 E6 matching exactly; (ii) the lift ran; (iii) well formed; (iv) the size; (v) two runs byte-equal; (vi) PLANTS, each the live data with ONE term changed:
      1 a table left out of the chain reds (i) naming it, 2 an interim word left on a line reds (ii), 3 a name a row uses and the names file lacks reds (iii), 4 a link row placed before its later end reds the order check,
      5 IW1's range left at R3427 reds the ranges clause.
  F   the files: the row file holds no names, the names file holds one line per id, the held list carries class HELD with the writing line, no id is merged, the sha256 line names both files.
  RH1 the re-homing flag (AWIG-RH1): on a crafted copy the pass's rules and its five clauses, each with a plant that reds it; on the real pack the 93 decision rows not written, the law rows, NO-THING.tsv, the act kinds' rows
  N   the names flag of table_gen.py (set 24): red with its 17 uses of 16 names while the switches are off (the state the closes reported), green with them on.
"""
import collections
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

import driver_runs as DR          # NOTE[RR1O] the driver's output figures are read from tests/baselines/DRIVER-OUTPUT-FIGURES.tsv

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "new_founding.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVIDENCE, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
RETIRED = "ce" + "ll"

# ---- typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written) --------------------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
ROWS_IN = 276          # the pack's rows: an input of the unit, no made output. AWIG-SH1 P3f R1 (the test rule of 20 Nov): the rows out and the rows inserted are no typed figure now; test_the_chain_figures reads them as properties (the driver's balance and the table's own count of its insert lines)
# NOTE[IV-A] PART IV-A (the sixteen founding words rows) moved the held rows by ONE COUNTED change: 14 fewer (mtr's ruling, board :12030; the driver's output moved by 15 rows added, 2 removed, 2 changed). The figures below were typed before the part: the held total 226 and its reasons.
# They are kept as the BASE and moved by the counted change, not retyped: a new bare number is only HELD_CHANGE_IV_A, the part's own count (no file holds the pack run's held rows; the figures file has the held section's only).
N_HELD_BEFORE_IV_A = 226
HELD_CHANGE_IV_A = {"a word with no birth row": -14}
CAND_ROWS, N_NAMES, N_HELD, N_BLOB_FILES = DR.figure_int("off-inline", "pack-candidate", "lines"), DR.figure_int("off-inline", "pack-names", "lines"), N_HELD_BEFORE_IV_A + sum(HELD_CHANGE_IV_A.values()), DR.figure_int("off-inline", "pack-candidate", "blob_files")          # sitting 5-1g: N_BLOB_ROWS (the typed 420 of an old list; the real count is 418 after the label-named templates) is retired: the tests read the count of blob rows from the names file and the plan. KL1: N_GROUPS was 29 and is 28 (category_pack no longer falls to one name: the class keeps class:category_pack); NOTE[RR1O] rows, names and blob files read from the file (were typed 3288, 1221, 413); N_HELD was 238, then 234 (the four closers.explanation links lifted by AWIG-BL1), and is 226 (the eight default rows written by AWIG-BL1 part 2); the rest are not figures of an output file
HELD_REASONS_BEFORE_IV_A = {"a word with no birth row": 185, "the value names a thing born at or after the row": 32, "V1's untold dimension (constant 10)": 7}          # NOTE[IV-A] the typed reasons before the part
HELD_REASONS = dict((k, v + HELD_CHANGE_IV_A.get(k, 0)) for k, v in HELD_REASONS_BEFORE_IV_A.items())          # moved by the counted change, each read against the run in test_the_candidate_figures
FORWARD_NAMES = ["BOOT-INT", "CAP-IS-LAW", "CREATE-OP", "FOUND-STORE", "PC_RUNTIME", "ROOT-NEG-6"]
RANGES_UNMOVED = {"V1": (3104, 3155), "IW1": (3436, 3473)}          # AWIG-SH1 P3f R1 (the test rule): the ranges of the plans that stand before the frame, input facts that no part of the frame moves; LX1 starts where IW1 ends and LX1 and N1 end where their lines end, read as properties in test_the_chain_figures (no typed end that three births move)
CAND_SHA = DR.figure("off-inline", "pack-candidate", "sha256")          # NOTE[RR1O] was a hash literal
NAMES_SHA = DR.figure("off-inline", "pack-names", "sha256")          # NOTE[RR1O] was a hash literal

SCRATCH = []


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
    d = tempfile.mkdtemp(prefix="awigos-nf1-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


NF = load("awigos_nf1_driver_under_test", TOOL)
TG = NF.tg


def make_args(out, skip=True):
    d = scratch()
    pack, held, stream = os.path.join(d, "pack-copy.json"), os.path.join(d, "held-copy.jsonl"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    argv = ["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out]
    if skip:
        argv.append("--skip-own-checks")
    return NF.parse_args(argv)


class T0Static(unittest.TestCase):
    def test_header_and_imports(self):
        src = read(TOOL)
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertNotIn(RETIRED, src.lower())
        for ln in src.split("\n"):
            m = re.match(r"^(?:import|from) (\w+)", ln)
            if m:
                self.assertIn(m.group(1), ("argparse", "collections", "contextlib", "copy", "hashlib", "importlib", "io", "json", "os", "re", "shutil", "sys"), ln)
        self.assertNotIn("awigos", src.replace("awigos_refound_nf1", ""))

    def test_switches_default_off_and_pins_as_the_n1_module_has_them(self):
        self.assertIs(TG.R4_ORDER, False)
        self.assertIs(TG.N1_E5_AS_DRAFTED, False)
        self.assertIs(TG.N1_E6_ON, False)
        self.assertEqual([t for t, _w, _y in TG.N1_EXCEPTIONS], ["E1", "E2", "E3", "E4", "E5"])
        self.assertEqual(TG.N1_SELF_CITE, ("CREATE-RULE", "BOOT-INT", "rule_cited", "BOOT-INT"))
        self.assertEqual(TG.N1_SCAN_TAGS, ("E1", "E2", "E3", "E5"))
        self.assertEqual(TG.n1_declared_default(), ("E1", "E2", "E3", "E5"))

    def test_the_driver_restores_the_switches(self):
        with NF.switches(True):
            self.assertTrue(TG.R4_ORDER and TG.N1_E5_AS_DRAFTED and TG.N1_E6_ON)
            self.assertEqual(TG.n1_declared_default(), ("E1", "E2", "E3", "E5", "E6"))
        self.assertFalse(TG.R4_ORDER or TG.N1_E5_AS_DRAFTED or TG.N1_E6_ON)


class E6(unittest.TestCase):
    def test_the_triple_by_name_two_uses_the_layer_two_tag(self):
        self.assertEqual(TG.N1_E6, ("ROOT-NEG-6", "approve-rule", ("REL-LAW-TWO-ENDS", "ROOT-NEG-1")))
        self.assertEqual(TG.N1_E6_USES, 2)
        self.assertEqual(TG.N1_E6_TAG, "E6")
        self.assertIn("layer-2 cycle", TG.N1_E6_TEXT[1])
        self.assertIn("layer 2", TG.N1_E6_TEXT[2])

    def test_e6_is_n1s_own_constant_not_read_from_r1(self):
        src = read(os.path.join(TOOLS, "table_gen.py"))
        line = [ln for ln in src.split("\n") if ln.startswith("N1_E6 = ")]
        self.assertEqual(len(line), 1)
        self.assertNotIn("R1_", line[0].split("#")[0])
        self.assertNotIn("r1_", line[0].split("#")[0])

    def rows(self, cite="ROOT-NEG-6", objects=("REL-LAW-TWO-ENDS", "ROOT-NEG-1")):
        r = [{"actor": "PC_RUNTIME", "action": "FOUND-STORE", "object": "PC_RUNTIME"},
             {"actor": "PC_RUNTIME", "action": "found-name", "object": "approve-rule"},
             {"actor": "PC_RUNTIME", "action": "found-name", "object": "ROOT-NEG-6"}]
        # the rule-making rule is created LAST; the two approvals cite it before
        out = [r[0], r[1]]
        for o in objects:
            out.append({"actor": "PC_RUNTIME", "action": "approve-rule", "object": o, "rule_cited": cite})
        out.append(r[2])
        return out

    def test_off_the_two_cites_are_violations_on_they_are_two_uses_of_e6(self):
        rows = self.rows()
        viol, used = TG.n1_violations(rows)
        self.assertEqual([(v["name"], v["pos"]) for v in viol], [("ROOT-NEG-6", 3), ("ROOT-NEG-6", 4)])
        with NF.switches(True):
            viol, used = TG.n1_violations(rows)
            self.assertEqual(viol, [])
            self.assertEqual(len(used["E6"]), 2)

    def test_plant_a_changed_object_name_is_a_violation(self):
        with NF.switches(True):
            viol, used = TG.n1_violations(self.rows(objects=("REL-LAW-TWO-ENDS", "SOME-OTHER-RULE")))
            self.assertEqual([(v["name"], v["pos"]) for v in viol], [("ROOT-NEG-6", 4)])
            self.assertEqual(len(used["E6"]), 1)

    def test_plant_a_changed_action_is_a_violation(self):
        rows = self.rows()
        rows[2] = dict(rows[2], action="CREATE-RULE")
        with NF.switches(True):
            viol, used = TG.n1_violations(rows)
            self.assertTrue(any(v["name"] == "ROOT-NEG-6" and v["pos"] == 3 for v in viol))
            self.assertEqual(len(used.get("E6", [])), 1)


class R4(unittest.TestCase):
    def crafted(self):
        rows = [{"actor": "PC_RUNTIME", "action": "CREATE-INFO", "object": "pack:p", "rule_cited": "BOOT-INT"},
                {"actor": "PC_RUNTIME", "action": "CREATE-OP", "object": "op:X", "rule_cited": "CAP-IS-LAW"},
                {"actor": "PC_RUNTIME", "action": "CREATE-INFO", "object": "pack:q", "rule_cited": "BOOT-INT"}]
        objects = TG.collections_od()
        for r in rows:
            objects.setdefault(r["object"], True)
        return rows, objects

    def test_off_nothing_moves(self):
        rows, objects = self.crafted()
        t = TG.i1_member_template("X")
        self.assertEqual(TG.i1_r4(rows, objects, 0, "X", t), (0, t))

    def test_on_a_member_created_later_moves_the_anchor_with_literals(self):
        rows, objects = self.crafted()
        t = TG.i1_member_template("X")
        with NF.switches(True):
            idx, t2 = TG.i1_r4(rows, objects, 0, "X", t)
            self.assertEqual(idx, 1)
            self.assertEqual((t2["actor"], t2["object"], t2["rule_cited"], t2["target"]), ("PC_RUNTIME", "pack:p", "BOOT-INT", "X"))
            self.assertEqual(list(t2), list(t))
            self.assertEqual(TG.i1_r4(rows, objects, 2, "X", t), (2, t))              # the member is created BEFORE the pack row: the later end is the pack row
            self.assertEqual(TG.i1_r4(rows, objects, 0, "NO-SUCH-NAME", t), (0, t))   # no row creates it: N1 births it first


class Run(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = scratch()
        cls.args = make_args(os.path.join(cls.out, "o1"))
        cls.res = NF.run(cls.args)
        cls.o1 = cls.args.out
        cls.args2 = make_args(os.path.join(cls.out, "o2"))
        cls.res2 = NF.run(cls.args2)

    def test_real_pack_and_held_world_untouched(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)
        self.assertEqual(sha(self.args.pack), PACK_SHA)
        self.assertEqual(md5(self.args.held_world), HELD_MD5)

    def test_every_check_green(self):
        bad = [(n, ls) for n, ok, ls in self.res["checks"] if not ok]
        self.assertEqual(self.res["red"], 0, bad)

    def test_the_chain_figures(self):
        s = self.res["summary"]
        self.assertEqual((s["rows_in"], s["rows_cut"], s["rows_folded"]), (ROWS_IN, 0, 0))
        self.assertEqual(s["rows_out"], s["rows_in"] + s["rows_inserted"])          # the driver's own balance, read from the summary
        self.assertGreater(s["rows_inserted"], 0)          # the size of the made output is held once, in the committed baseline (tests/baselines/DRIVER-OUTPUT-FIGURES.tsv, moved by tools/refound/rebaseline.py), never typed here
        self.assertEqual(s["dead_lines"], [])
        self.assertEqual(s["inert_lines"], [])
        pl = self.res["build"]["plans"]
        got = {"V1": (pl["V1"]["first_id"], pl["V1"]["last_id"]), "IW1": (pl["IW1"]["first_id"], pl["IW1"]["last_id"]), "LX1": (pl["LX1"]["first_id"], pl["LX1"]["kind_last_id"]),
               "N1": (self.res["n1p"]["first_id"], self.res["n1p"]["last_id"])}
        self.assertEqual(dict((k, got[k]) for k in RANGES_UNMOVED), RANGES_UNMOVED)
        self.assertEqual(got["LX1"][0], got["IW1"][1] + 1)          # LX1 starts where IW1 ends
        lp, n1p = pl["LX1"], self.res["n1p"]
        self.assertEqual(lp["last_id"], lp["first_id"] + len(lp["lines"]) - 1)
        self.assertEqual(lp["kind_last_id"], lp["last_id"] + len(lp["kind_lines"]))          # LX1 ends where its kind lines end (the frame's lines included)
        self.assertEqual(got["N1"][0], got["LX1"][1] + 1)          # N1 starts after LX1
        self.assertEqual(got["N1"][1], got["N1"][0] + len(n1p["lines"]) - 1)

    def test_the_names_order_check_is_green_with_the_declared_exceptions(self):
        with NF.switches(True):
            viol, used = TG.n1_violations(TG.all_rows(self.res["doc_final"]))
        self.assertEqual(viol, [])
        self.assertEqual(dict((k, len(v)) for k, v in used.items() if k != "INTERIM"), {"E1": 2, "E2": 1, "E3": 1, "E5": 1, "E6": 2})

    def test_e6_against_r1s_declared_set(self):
        probs, found = NF.e6_against_r1(self.res["rows_out"])
        self.assertEqual(probs, [])
        self.assertEqual(found, set([("ROOT-NEG-6", "REL-LAW-TWO-ENDS"), ("ROOT-NEG-6", "ROOT-NEG-1")]))
        self.assertIn(TG.N1_E6[0], TG.R1_BOOTSTRAP)

    def test_plant_e6_changed_reds_the_comparison(self):
        saved = TG.N1_E6
        try:
            TG.N1_E6 = ("ROOT-NEG-6", "approve-rule", ("REL-LAW-TWO-ENDS",))
            probs, _f = NF.e6_against_r1(self.res["rows_out"])
            self.assertTrue(probs)
            TG.N1_E6 = ("ROOT-NEG-1", "approve-rule", ("REL-LAW-TWO-ENDS", "ROOT-NEG-1"))
            probs, _f = NF.e6_against_r1(self.res["rows_out"])
            self.assertTrue(probs)
        finally:
            TG.N1_E6 = saved

    def test_the_candidate_figures(self):
        c = self.res["cand"]
        self.assertEqual(len(c["rows"]), CAND_ROWS)
        self.assertLessEqual(len(c["held"]), N_HELD, "held rows only fall (a row lifted leaves the held file): the figure of the made output is no longer typed, it is the file's own count (NOTE[SW6E-P6 re-point]; N_HELD is kept as the ceiling the run may not pass)")
        self.assertEqual(len(c["held"]), len(c["held_why"]), "every held row names its one reason")
        self.assertEqual(len(self.res["names_lines"]), N_NAMES)
        shared = collections.Counter(ln.split("\t", 1)[1].rstrip("\n") for ln in self.res["names_lines"])
        self.assertEqual(len(self.res["groups"]), len([n for n, k in shared.items() if k > 1]), "NOTE[SW6E-P6 re-point] the groups are the names the names file bears under more than one id, counted from that file (the typed 28 is gone)")
        self.assertEqual(c["unborn"], [])
        self.assertEqual(c["failures"], [])
        self.assertEqual(len(os.listdir(os.path.join(self.o1, "blobs"))), N_BLOB_FILES)
        why = collections.Counter()
        for w in c["held_why"].values():
            why["the value names a thing born at or after the row" if w.startswith("the value names") else (w if (w.startswith("a word") or w.startswith("V1") or w.startswith("the host row has no value")) else "other")] += 1
        for k, v in HELD_REASONS.items():
            self.assertLessEqual(why[k], v, k)
        self.assertEqual(sum(why.values()), len(c["held"]), "the four named reasons name every held row, none falls to 'other'")
        self.assertEqual(why["other"], 0)
        fwd = sorted(set(n for _i, _c, n, _b in NF.L.forward_uses(c["rows"], c["table"])))
        self.assertEqual(fwd, FORWARD_NAMES)

    KL1_SEVEN = ["class:class", "class:kind", "class:record", "class:tunnel", "class:category_pack", "class:info_space", "class:operation", "class:standing_item", "class:view", "class:rule", "class:blob"]          # the seven of part 1, the two of part 2, class:rule of part 4b and class:blob of part 2b (the name of the list stays)

    def test_kl1_the_seven_classes_keep_their_prefix_and_each_names_one_thing(self):
        names = [ln.split("\t")[1] for ln in read(os.path.join(self.o1, "candidate-names.tsv")).splitlines()]
        for n in self.KL1_SEVEN:
            self.assertEqual(names.count(n), 1, n)
        self.assertEqual((names.count("category_pack"), names.count("info_space"), names.count("standing_item")), (1, 0, 0))          # the bare name category_pack names the label of the pack's kind word, one thing
        self.assertEqual(sorted(self.res["cand"]["kept"]), sorted(self.KL1_SEVEN))
        self.assertEqual([n for n in names if any(n.startswith(p) for p in NF.STRIP_PREFIXES) and n not in self.KL1_SEVEN], [])          # every other role prefix is stripped as before

    def test_kl1_part2_the_operations_and_the_views_of_the_pack_each_have_one_kind_link_in_the_table_output(self):
        rows = self.res["rows_out"]
        with open(PACK, "rb") as fh:
            old = TG.all_rows(TG.translate.load_pack_bytes(fh.read()))
        for act, cls, n in (("CREATE-OP", "class:operation", 99), ("CREATE-VIEW", "class:view", 42)):
            things = [r["object"] for r in old if r.get("action") == act]
            self.assertEqual((len(things), len(set(things))), (n, n))
            for o in things:
                mine = [r for r in rows if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == o and r.get("target") == cls]
                self.assertEqual(len(mine), 1, o)
            self.assertEqual(sum(1 for r in rows if r.get("action") == "CREATE-RELATIONSHIP" and r.get("target") == cls), n)          # no other thing is told into the class
            self.assertEqual(sum(1 for r in rows if r.get("action") == "found-name" and r.get("object") == cls), 1)
        natives = [r["object"] for r in rows if r.get("action") == "CREATE-OP" and not r["object"].startswith("op:")]
        self.assertEqual(len(natives), 6)          # the six natives of the names part are LISTED with no link in this part
        for o in natives:
            self.assertEqual([r for r in rows if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == o and r.get("target") in ("class:operation", "class:view")], [], o)

    @staticmethod
    def kl1_actor_problems(rows, actors, old_rows):
        """KL1 part 4a (the four read BY NAME at table level, where each name is one thing): each actor class is born ONCE, by the names part N1 (the founder's found-name row), BEFORE its kind link, its member line and every row that names it; it has ONE kind link
        into class:class and ONE member line into class:kind; each pack actor holds exactly one of the kind classes. -> problems."""
        out = []
        root, mark = TG.KL1_ROOT, TG.KL1_MARK
        listed = set(actors) | set(r["object"] for r in rows if r.get("action") == "found-name" and isinstance(r.get("object"), str) and r["object"].startswith("class:"))
        for a in actors:
            born = [i for i, r in enumerate(rows) if r.get("action") == "found-name" and r.get("object") == a and r.get("actor") == TG.N1_FOUNDER]
            kind = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == a and r.get("target") == root]
            member = [i for i, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == a and r.get("target") == mark]
            if len(born) != 1:
                out.append("%s is born %d times by N1, it owes exactly one birth" % (a, len(born)))
            if len(kind) != 1 or len(member) != 1:
                out.append("%s has %d kind link(s) and %d member line(s)" % (a, len(kind), len(member)))
            first = min([i for i, r in enumerate(rows) if r.get("object") == a or r.get("target") == a] or [-1])
            if born and first != born[0]:
                out.append("%s: a row names it at %d before its birth at %d" % (a, first, born[0]))
        for r in old_rows:
            if r.get("action") == "CREATE-ACTOR":
                held = [x["target"] for x in rows if x.get("action") == "CREATE-RELATIONSHIP" and x.get("object") == r["object"] and x.get("target") in listed]
                if held != [r["payload"]["actor_class"]]:
                    out.append("the pack actor %s holds the kind class(es) %s, it owes exactly %s" % (r["object"], held, r["payload"]["actor_class"]))
        return out

    @staticmethod
    def kl1_order_problems(rows, actors):
        """KL1 part 4a (the order the names part N1 keeps): N1 orders its found names by FIRST USE, so none of the four may have its first use, other than its own birth, in one of the eight kind lines of the actor classes; a row of the eight that comes first
        moves the birth of the name. -> problems naming the names."""
        out = []
        for a in actors:
            for k, r in enumerate(rows):
                if r.get("action") == "found-name" and r.get("object") == a:
                    continue
                if a in [r.get(c) for c in ("actor", "action", "object", "target", "rule_cited")]:
                    if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") in actors and r.get("target") in (TG.KL1_ROOT, TG.KL1_MARK):
                        out.append("%s: its first use is a kind line of the actor classes (row %d: %s %s), N1 would bear it there" % (a, k + 1, r.get("object"), r.get("target")))
                    break
        return out

    def test_kl1_part4a_the_eight_lines_stand_after_the_first_use_of_all_four_so_n1_keeps_its_order(self):
        rows = self.res["rows_out"]
        with open(PACK, "rb") as fh:
            old = TG.all_rows(TG.translate.load_pack_bytes(fh.read()))
        actors, at = TG.kl1_actor_classes(old)
        self.assertEqual(self.kl1_order_problems(rows, actors), [])
        eight = [k for k, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") in actors and r.get("target") in (TG.KL1_ROOT, TG.KL1_MARK)]
        self.assertEqual(len(eight), 8)
        self.assertEqual(eight, list(range(eight[0], eight[0] + 8)))          # the eight rows stand together
        live = old[at]
        before = [k for k, r in enumerate(rows) if r.get("action") == live["action"] and r.get("object") == live["object"] and (r.get("payload") or {}).get("text")]
        self.assertEqual(len(before), 1)
        links = [k for k, r in enumerate(rows) if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == live["object"] and r.get("target") in actors]
        self.assertTrue(links and max(links) < eight[0] and before[0] < min(links))          # after the row of pack:actor-classes and after the level links I1 writes for it
        # the second plant: the eight rows moved BEFORE the pack's fourth row, the frame's head, on a copy: ai and program have their first use there, the check names both and no other
        row4 = old[3]
        plant = [r for k, r in enumerate(rows) if k not in set(eight)]
        j = next(k for k, r in enumerate(plant) if r.get("action") == row4["action"] and r.get("object") == row4["object"])
        plant = plant[:j] + [rows[k] for k in eight] + plant[j:]
        red = self.kl1_order_problems(plant, actors)
        self.assertEqual(sorted(x.split(":")[0] for x in red), ["ai", "program"], red)

    @staticmethod
    def kl1_candidate_problems(lines, names, actors):
        """KL1 part 4a, BY ID on the finished copy (a name can be several things there: the 'label:' strip leaves three things named owner and three named human): each actor class is the ONE thing of its name that has a kind link into
        class:class; that thing is born once, has one kind link and one member line into class:kind, and no line names it in the act, object, target or rule columns before its birth, nor its kind link and member line before the first
        other line that uses it; each pack actor (the object of a line of the act CREATE-ACTOR) holds exactly one kind class. -> problems."""
        out = []
        by_name = collections.defaultdict(list)
        for i, n in names.items():
            by_name[n].append(i)
        parsed = [ln.partition("\t")[0].split(" ") for ln in lines]
        rel = ("op:CREATE-RELATIONSHIP", "CREATE-RELATIONSHIP")
        root, mark = by_name.get(TG.KL1_ROOT, []), by_name.get(TG.KL1_MARK, [])
        if len(root) != 1 or len(mark) != 1:
            return ["%s and %s are not exactly one thing each: %s %s" % (TG.KL1_ROOT, TG.KL1_MARK, root, mark)]
        root, mark = root[0], mark[0]
        links = [(k, f[2], f[3].partition(":")[0]) for k, f in enumerate(parsed) if len(f) == 8 and names.get(f[1]) in rel]
        kinds = set(o for _k, o, t in links if t == root)
        for a in actors:
            ids = [i for i in by_name.get(a, []) if i in kinds]
            if len(ids) != 1:
                out.append("%s: %d things of that name have a kind link into %s, it owes exactly one" % (a, len(ids), TG.KL1_ROOT))
                continue
            i = ids[0]
            born = [k for k, f in enumerate(parsed) if len(f) == 8 and f[2] == i and names.get(f[1]) == "CREATE-INFO"]
            kl = [k for k, o, t in links if o == i and t == root]
            ml = [k for k, o, t in links if o == i and t == mark]
            if len(born) != 1 or len(kl) != 1 or len(ml) != 1:
                out.append("%s (%s): %d birth(s), %d kind link(s), %d member line(s)" % (a, i, len(born), len(kl), len(ml)))
                continue
            used = [k for k, f in enumerate(parsed) if len(f) == 8 and k != born[0] and k not in (kl[0], ml[0]) and i in [x.partition(":")[0] for x in f[1:5]]]
            if used and used[0] < born[0]:
                out.append("%s (%s): a line names it at %d before its birth at %d" % (a, i, used[0] + 1, born[0] + 1))
            if used and (kl[0] < used[0] or ml[0] < used[0]):
                out.append("%s (%s): its kind link (%d) or member line (%d) stands before its first use at %d" % (a, i, kl[0] + 1, ml[0] + 1, used[0] + 1))
        creators = [f[2] for f in parsed if len(f) == 8 and names.get(f[1]) == "CREATE-ACTOR"]
        listed = set(o for _k, o, t in links if t == root)
        for aid in creators:
            if names.get(aid) == TG.N1_FOUNDER:
                continue
            held = [t for _k, o, t in links if o == aid and t in listed]
            if len(held) != 1:
                out.append("the pack actor %s (%s) holds %d kind classes, it owes exactly one" % (names.get(aid), aid, len(held)))
        return out

    def test_kl1_part4a_on_the_finished_copy_by_id_each_class_once_its_lines_after_its_first_use_each_actor_one_class(self):
        with open(PACK, "rb") as fh:
            old = TG.all_rows(TG.translate.load_pack_bytes(fh.read()))
        actors, _at = TG.kl1_actor_classes(old)
        names = collections.OrderedDict(tuple(ln.split("\t", 1)) for ln in read(os.path.join(self.o1, "candidate-names.tsv")).split("\n") if ln)
        names = collections.OrderedDict((i, n.rstrip("\n")) for i, n in names.items())
        lines = [ln for ln in read(os.path.join(self.o1, "candidate-founding.lines")).split("\n") if ln]
        self.assertEqual(self.kl1_candidate_problems(lines, names, actors), [])
        self.assertGreater(len([i for i, n in names.items() if n == "owner"]), 1)          # the strip leaves more than one thing of the name: the check reads by id
        # the plant: the member line of ai taken out of the copy, and then the kind link of program put before its first use: the check names each
        by_name = collections.defaultdict(list)
        for i, n in names.items():
            by_name[n].append(i)
        mark = by_name[TG.KL1_MARK][0]
        ai = [i for i in by_name["ai"]]
        cut = [ln for ln in lines if not (ln.partition("\t")[0].split(" ")[3:4] and ln.partition("\t")[0].split(" ")[3] == mark + ":NS" and ln.partition("\t")[0].split(" ")[2] in ai)]
        self.assertEqual(len(cut), len(lines) - 1)
        self.assertTrue(any(x.startswith("ai (") and "0 member line(s)" in x for x in self.kl1_candidate_problems(cut, names, actors)))
        root = by_name[TG.KL1_ROOT][0]
        pi = [i for i in by_name["program"]]
        k = next(k for k, ln in enumerate(lines) if ln.partition("\t")[0].split(" ")[2] in pi and ln.partition("\t")[0].split(" ")[3] == root + ":NS")
        moved = lines[:k] + lines[k + 1:]
        k0 = next(j for j, ln in enumerate(moved) if ln.partition("\t")[0].split(" ")[2] in pi)          # the birth of the program
        moved = moved[:k0 + 1] + [lines[k]] + moved[k0 + 1:]
        red = self.kl1_candidate_problems(moved, names, actors)
        self.assertTrue(any(x.startswith("program (") and "before its first use" in x for x in red), red)

    @staticmethod
    def kl1_rule_candidate_problems(lines, names, pack_rules):
        """KL1 part 4b, BY ID on the finished copy (the lifted copy: the kind links carry NS): class:rule is ONE thing, born once, with ONE kind link into class:class and ONE member line into class:kind; the things with a link into class:rule are the old pack's 96 rules
        (the objects of its CREATE-RULE and GRANT rows, by name; a rule's draft row may be HELD out of the candidate, so the link finds the rule, not the row), each with exactly ONE such link, standing after the rule's first line and after the birth of class:rule,
        and each holding no second kind (no link into another class that class:kind lists). -> problems."""
        out = []
        by_name = collections.defaultdict(list)
        for i, n in names.items():
            by_name[n].append(i)
        parsed = [ln.partition("\t")[0].split(" ") for ln in lines]
        rel = ("op:CREATE-RELATIONSHIP", "CREATE-RELATIONSHIP")
        root, mark, rule = by_name.get(TG.KL1_ROOT, []), by_name.get(TG.KL1_MARK, []), by_name.get(TG.KR1_CLASS + "rule", [])
        if len(root) != 1 or len(mark) != 1 or len(rule) != 1:
            return ["class:class, class:kind and class:rule are not exactly one thing each: %s %s %s" % (root, mark, rule)]
        root, mark, rule = root[0], mark[0], rule[0]
        links = [(k, f[2], f[3].partition(":")[0]) for k, f in enumerate(parsed) if len(f) == 8 and names.get(f[1]) in rel]
        born = [k for k, f in enumerate(parsed) if len(f) == 8 and f[2] == rule and names.get(f[1]) == "CREATE-INFO"]
        kl = [k for k, o, t in links if o == rule and t == root]
        ml = [k for k, o, t in links if o == rule and t == mark]
        if len(born) != 1 or len(kl) != 1 or len(ml) != 1:
            out.append("class:rule (%s): %d birth(s), %d kind link(s), %d member line(s)" % (rule, len(born), len(kl), len(ml)))
        listed = set(o for _k, o, t in links if t == mark)
        held = collections.Counter(o for _k, o, t in links if t == rule and o != rule)
        pool = collections.Counter(pack_rules)
        for o in pack_rules:
            ids = [i for i in by_name.get(o, []) if i in held]
            if len(ids) != 1:
                out.append("the rule %s: %d things of that name have a link into class:rule, it owes exactly one thing with exactly one link" % (o, len(ids)))
                continue
            r = ids[0]
            mine = [k for k, ob, t in links if ob == r and t == rule]
            first = next((k for k, f in enumerate(parsed) if k not in mine and r in [x.partition(":")[0] for x in f[1:5]]), None)
            if len(mine) != 1:
                out.append("the rule %s (%s) has %d kind link(s) into class:rule, it owes exactly one" % (o, r, len(mine)))
            elif first is None or mine[0] < first or (born and mine[0] < born[0]):
                out.append("the rule %s (%s): its kind link (%d) stands before its first line (%s) or before the birth of class:rule" % (o, r, mine[0] + 1, first))
            other = sorted(set(t for _k, ob, t in links if ob == r and t in listed and t != rule))
            if other:
                out.append("the rule %s (%s) holds another kind: %s" % (o, r, [names.get(t) for t in other]))
        extra = [names.get(i) for i in held if names.get(i) not in pool]
        if extra:
            out.append("things that are no rule of the old pack hold a link into class:rule: %s" % sorted(extra)[:5])
        return out

    @staticmethod
    def kl1_two_kinds(lines, names, extra_listed=()):
        """THE THINGS WITH TWO KINDS on a finished (lifted) copy: a thing with links into two DISTINCT classes that class:kind lists (plus extra_listed). No tool counts this. -> [(id, name, [class names])]."""
        by_name = collections.defaultdict(list)
        for i, n in names.items():
            by_name[n].append(i)
        parsed = [ln.partition("\t")[0].split(" ") for ln in lines]
        rel = ("op:CREATE-RELATIONSHIP", "CREATE-RELATIONSHIP")
        mark = by_name[TG.KL1_MARK][0]
        links = [(f[2], f[3].partition(":")[0]) for f in parsed if len(f) == 8 and names.get(f[1]) in rel]
        listed = set(o for o, t in links if t == mark) | set(extra_listed)
        held = collections.defaultdict(set)
        for o, t in links:
            if t in listed and o not in listed:
                held[o].add(t)
        return sorted((o, names.get(o), sorted(names.get(t) for t in ts)) for o, ts in held.items() if len(ts) > 1)

    def test_kl1_part4b_on_the_finished_copy_by_id_class_rule_once_each_of_the_96_rules_one_link_and_no_thing_with_two_kinds(self):
        with open(PACK, "rb") as fh:
            old = TG.all_rows(TG.translate.load_pack_bytes(fh.read()))
        pack_rules = [r["object"] for r in old if r.get("action") in ("CREATE-RULE", "GRANT")]
        self.assertEqual((len(pack_rules), len(set(pack_rules))), (96, 96))
        names = collections.OrderedDict(tuple(ln.split("\t", 1)) for ln in read(os.path.join(self.o1, "candidate-names.tsv")).split("\n") if ln)
        names = collections.OrderedDict((i, n.rstrip("\n")) for i, n in names.items())
        lines = [ln for ln in read(os.path.join(self.o1, "candidate-founding.lines")).split("\n") if ln]
        self.assertEqual(self.kl1_rule_candidate_problems(lines, names, pack_rules), [])
        self.assertEqual(self.kl1_two_kinds(lines, names), [])
        parsed = [ln.partition("\t")[0].split(" ") for ln in lines]
        by_name = collections.defaultdict(list)
        for i, n in names.items():
            by_name[n].append(i)
        rule = by_name["class:rule"][0]
        self.assertEqual(sum(1 for f in parsed if len(f) == 8 and f[3].partition(":")[0] == rule and names.get(f[2]) in pack_rules), 96)
        drafts = sorted(set(f[2] for f in parsed if len(f) == 8 and names.get(f[1]) == "draft-rule" and names.get(f[2]) in pack_rules))
        self.assertEqual(len(drafts), 93)          # three rules (ROOT-NEG-5, P3-CLOSURE, P4-REFUSE) have their draft row held out of the candidate at the base already: their link still stands, after their first line
        # the plant of the rule: one rule's kind link taken out -> named
        victim = drafts[17]
        cut = [ln for ln in lines if not (ln.partition("\t")[0].split(" ")[2] == victim and ln.partition("\t")[0].split(" ")[3].partition(":")[0] == rule)]
        self.assertEqual(len(cut), len(lines) - 1)
        self.assertTrue(any(names[victim] in x and "owes exactly one thing with exactly one link" in x for x in self.kl1_rule_candidate_problems(cut, names, pack_rules)))
        # the grant is a rule: its link taken out is named by its name
        g = by_name["grant:founding-openness"]
        gcut = [ln for ln in lines if not (ln.partition("\t")[0].split(" ")[2] in g and ln.partition("\t")[0].split(" ")[3].partition(":")[0] == rule)]
        self.assertTrue(any("grant:founding-openness" in x and "owes exactly one thing with exactly one link" in x for x in self.kl1_rule_candidate_problems(gcut, names, pack_rules)))
        # THE PLANT OF :10171: one member line of class:ordinary into class:kind added to a copy of the lifted copy: the 5 operations hold two kinds
        mark = by_name[TG.KL1_MARK][0]
        ordinary = by_name["ordinary"]          # on the lifted copy the tier class is the bare name ordinary (the table text says class:ordinary)
        self.assertEqual(len(ordinary), 1)
        tun = by_name["class:tunnel"][0]
        tpl = next(f for f in parsed if len(f) == 8 and f[2] == tun and f[3].partition(":")[0] == mark)
        line = next(ln for ln in lines if ln.partition("\t")[0].split(" ") == tpl)
        head, _t, pay = line.partition("\t")
        f = head.split(" ")
        f[2] = ordinary[0]
        planted = lines + [" ".join(f) + (_t + pay)]
        red = self.kl1_two_kinds(planted, names)
        self.assertEqual(sorted(n.replace("op:", "") for _i, n, _c in red), ["COMPARE", "DICT-ENTRY", "DISPUTE", "RESOLVE-DISPUTE", "USE-TERM"])
        self.assertTrue(all("ordinary" in c for _i, _n, c in red))

    def test_kl1_part2b_on_the_finished_copy_by_id_class_blob_once_each_distinct_blob_one_link_after_its_birth_and_no_thing_with_two_kinds(self):
        names = collections.OrderedDict(tuple(ln.split("\t", 1)) for ln in read(os.path.join(self.o1, "candidate-names.tsv")).split("\n") if ln)
        names = collections.OrderedDict((i, n.rstrip("\n")) for i, n in names.items())
        lines = [ln for ln in read(os.path.join(self.o1, "candidate-founding.lines")).split("\n") if ln]
        parsed = [ln.partition("\t")[0].split(" ") for ln in lines]
        by_name = collections.defaultdict(list)
        for i, n in names.items():
            by_name[n].append(i)
        self.assertEqual((len(by_name["class:blob"]), len(by_name[TG.KL1_ROOT]), len(by_name[TG.KL1_MARK])), (1, 1, 1))
        cb, root, mark = by_name["class:blob"][0], by_name[TG.KL1_ROOT][0], by_name[TG.KL1_MARK][0]
        rel = ("op:CREATE-RELATIONSHIP", "CREATE-RELATIONSHIP")
        blobs = [i for i, n in names.items() if n.startswith("blob:")]
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the blob-row count (420) of an old list; the blobs are the names the names file bears as blob:, and each of them has one birth, one link into class:blob after its birth and one kind (below).
        nb = len(blobs)
        born = [k for k, f in enumerate(parsed) if len(f) == 8 and f[2] == cb and names.get(f[1]) == "CREATE-INFO"]
        self.assertEqual(len(born), 1)          # class:blob is born ONCE
        links = [(k, f[2], f[3].partition(":")[0]) for k, f in enumerate(parsed) if len(f) == 8 and names.get(f[1]) in rel]
        self.assertEqual(len([k for k, o, t in links if o == cb and t == root]), 1)
        self.assertEqual(len([k for k, o, t in links if o == cb and t == mark]), 1)
        self.assertTrue(all(k > born[0] for k, o, t in links if o == cb))
        births = {}
        for k, f in enumerate(parsed):
            if len(f) >= 4 and f[2].partition(":")[0] in blobs and names.get(f[1]) == "CREATE-INFO":
                births.setdefault(f[2].partition(":")[0], k)
        self.assertEqual(len(births), nb)          # every blob of the names file has a birth
        self.assertTrue(all(born[0] < k for k in births.values()))          # class:blob is born before every blob birth
        into = collections.defaultdict(list)
        for k, o, t in links:
            if t == cb and o != cb:
                into[o].append(k)
        self.assertEqual(sorted(into), sorted(blobs))          # every distinct blob, and nothing else
        self.assertEqual([i for i, ks in into.items() if len(ks) != 1], [])          # each exactly one
        self.assertEqual([names[i] for i, ks in into.items() if ks[0] < births[i]], [])          # each after its own birth
        self.assertEqual(self.kl1_two_kinds(lines, names), [])
        listed = set(o for _k, o, t in links if t == mark)
        for i in blobs:
            self.assertEqual(sorted(t for _k, o, t in links if o == i and t in listed), [cb], names[i])          # every blob is in exactly one kind class
        # the held world: no blob link, no class:blob
        # the plan: the blob lines are the last of LX1, after the actor lines, each a FRAME-BLOB-LINK
        lp = self.res["build"]["plans"]["LX1"]
        self.assertEqual(len(lp["blobs"]), nb)
        tail = lp["kind_lines"][-nb:]
        self.assertEqual(set(x["kind"] for x in tail), {TG.KL1_BLOB_LINK_KIND})
        self.assertEqual([x["tmpl"]["object"] for x in tail], [b["name"] for b in lp["blobs"]])
        self.assertEqual([x["kind"] for x in lp["kind_lines"][-nb - 4:-nb]], ["FRAME-BIRTH", "FRAME-KIND-LINK", "FRAME-MEMBER", "FRAME-VALUE-LINK"])          # AWIG-FR1 part 1C R1: the class's value link stands after its member line
        self.assertEqual(int(lp["kind_lines"][-nb - 5]["lid"][1:]) + 1, int(lp["kind_lines"][-nb - 4]["lid"][1:]))          # AWIG-SH1 P3f R1 (the test rule): the line before the class's birth line is its predecessor by one id (no typed id: the frame's births move it)          # the actor lines stand last but the blob part (R3878 before the lines of part 1C R1)
        self.assertEqual(sorted(b["name"] for b in lp["blobs"]), sorted(names[i] for i in blobs))
        held_table = TG.kl1_without_frame(self.res["table_text"])          # the held switch drops every line the frame stands on (:9977): none of the 423 lines stays in the held world's table
        for x in lp["kind_lines"][-nb - 4:]:
            self.assertIsNone(re.search(r"(?m)^%s " % x["lid"], held_table), x["lid"])
        # the check of design point (4) on the real output and trail, and its plants on copies
        with open(PACK, "rb") as fh:
            old = TG.all_rows(TG.translate.load_pack_bytes(fh.read()))
        recs = [json.loads(x) for x in read(os.path.join(self.o1, "trail.jsonl")).split("\n") if x.strip()][1:]
        rout = self.res["rows_out"]
        self.assertEqual(TG.kl1_blob_findings(lp, old, rout, recs), [])
        victim = lp["blobs"][17]["name"]
        cut = [r for r in rout if not (r.get("action") == TG.REL_ACTION and r.get("object") == victim and r.get("target") == "class:blob")]
        self.assertEqual(len(cut), len(rout) - 1)
        self.assertTrue(any(victim in x for x in TG.kl1_blob_findings(lp, old, cut, recs)))          # THE PLANT OF :10174: one blob's link left out
        shared = lp["blobs"][40]["name"]
        mv = [k for k, r in enumerate(rout) if r.get("action") == TG.REL_ACTION and r.get("object") == shared and r.get("target") == "class:blob"][0]
        moved = rout[:mv] + rout[mv + 1:]
        moved.insert(len(moved), rout[mv])          # THE PLANT OF THE FIRST HOST: one link moved to a later place
        self.assertTrue(any(shared in x for x in TG.kl1_blob_findings(lp, old, moved, recs)))

    def test_kl1_part4a_the_four_actor_classes_are_born_once_by_n1_before_their_two_lines_each(self):
        rows = self.res["rows_out"]
        with open(PACK, "rb") as fh:
            old = TG.all_rows(TG.translate.load_pack_bytes(fh.read()))
        actors, _at = TG.kl1_actor_classes(old)
        self.assertEqual(sorted(actors), ["ai", "human", "program", "system"])
        self.assertEqual(self.kl1_actor_problems(rows, actors, old), [])
        # N1 bears them: the born rows stand among N1's lines, before the pack's own first row; the eight lines stand after the pack's row of the levels (pack:actor-classes, the live row)
        self.assertEqual(sum(1 for r in rows if r.get("action") == "found-name" and r.get("object") in actors), 4)
        # the second plant: the four births taken out of the output on a copy, the check names every one of them, red
        cut = [r for r in rows if not (r.get("action") == "found-name" and r.get("object") in actors)]
        red = self.kl1_actor_problems(cut, actors, old)
        for a in actors:
            self.assertTrue(any(x.startswith("%s is born 0 times by N1" % a) for x in red), (a, red))

    def test_kl1_part4a_the_rule_of_n1_births_a_kind_link_into_the_root_or_the_mark_is_no_birth(self):
        def rel(obj, tgt):
            return {"actor": "PC_RUNTIME", "action": "CREATE-RELATIONSHIP", "object": obj, "target": tgt, "rule_cited": "BOOT-INT", "payload": {"geometry": "IN"}}
        rows = [rel("owner", "human"), rel("human", TG.KL1_ROOT), rel("human", TG.KL1_MARK), rel("cnd:x", "out:y")]
        births = TG.n1_births(rows)
        self.assertEqual(sorted(births), ["cnd:x", "owner"])          # human: only a kind link and a member line of the frame; cnd:x: a relationship row into another target still counts as before
        found, _aside = TG.n1_unborn(rows)
        self.assertIn("human", [e["name"] for e in found])
        # the plant: the rule taken out on a copy (the old reading: the first row whose object is the string) and N1 bears none of the four: the name leaves the found list
        def old_births(rs):
            b = {}
            for i, r in enumerate(rs, 1):
                o = r.get("object")
                if isinstance(o, str) and o not in b:
                    b[o] = i
            return b
        keep = TG.n1_births
        TG.n1_births = old_births
        try:
            found2, _a2 = TG.n1_unborn(rows)
        finally:
            TG.n1_births = keep
        self.assertNotIn("human", [e["name"] for e in found2])

    def test_kl1_the_check_on_role_prefixes_admits_exactly_the_kept_classes(self):
        names_lines = ["z.1\tclass:class\n", "z.2\tclass:structured\n", "z.3\tplain\n"]
        ok, ls = NF.check_ii_lift([], names_lines, [], kept={"class:class", "class:structured"})
        self.assertTrue(ok, ls)
        ok, ls = NF.check_ii_lift([], names_lines, [], kept={"class:class"})
        self.assertFalse(ok)
        self.assertIn("class:structured", " ".join(ls))
        ok, ls = NF.check_ii_lift([], names_lines, [])
        self.assertFalse(ok)          # with no class kept the check refuses both, as before

    def test_kl1_a_class_word_of_another_part_is_stripped_as_today(self):
        class T(object):
            births = {"class:category_pack": 1, "class:structured": 2, "label:x:y": 3, "plain": 4}
            id_of = staticmethod(lambda name: NF.lf.id_text(T.births[name]))
        txt, groups = NF.names_file({"table": T, "kept": {"class:category_pack"}})
        self.assertEqual([ln.split("\t")[1] for ln in txt.splitlines()], ["class:category_pack", "structured", "y", "plain"])
        txt0, _g = NF.names_file({"table": T})
        self.assertEqual([ln.split("\t")[1] for ln in txt0.splitlines()], ["category_pack", "structured", "y", "plain"])          # with nothing kept, today's strip

    def test_kl1_a_class_is_told_by_the_part_of_its_birth_line_and_never_by_a_list_of_names(self):
        class T(object):
            births = {"class:a": 1, "class:b": 2, "other": 3, "class:c": 4}
        meta = [{"pre": 0}, {"pre": 1}, {"pre": 2}, {"pre": None}]
        origin = [{"line": "R3573"}, {"line": "R3000"}, {"line": "R3590"}]
        self.assertEqual(NF.kept_names(T, meta, origin, ((3474, 3771, "LX1"),)), {"class:a"})
        self.assertEqual(NF.kept_names(T, meta, origin, ()), set())          # no part passed, no class kept
        src = read(os.path.join(REPO, "tools", "refound", "new_founding.py"))
        fn = src[src.index("def kept_names("):src.index("def lift_candidate(")]
        for nm in ("category_pack", "info_space", "standing_item", "class:class", "class:kind", "class:tunnel", "class:record"):
            self.assertNotIn(nm, fn)

    def test_files(self):
        o = self.o1
        rows = read(os.path.join(o, "candidate-founding.lines")).splitlines()
        self.assertEqual(len(rows), CAND_ROWS)
        self.assertTrue(all(ln.startswith("z.") and ln.split("\t")[0].count(" ") == 7 for ln in rows))
        names = read(os.path.join(o, "candidate-names.tsv")).splitlines()
        self.assertEqual(len(names), N_NAMES)
        ids = [ln.split("\t")[0] for ln in names]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertTrue(all(ln.count("\t") == 1 for ln in names))
        sums = read(os.path.join(o, "CANDIDATE-SHA256.txt"))
        self.assertIn(sha(os.path.join(o, "candidate-founding.lines")) + "  candidate-founding.lines", sums)
        self.assertIn(sha(os.path.join(o, "candidate-names.tsv")) + "  candidate-names.tsv", sums)
        held = read(os.path.join(o, "HELD-INTERIM.tsv")).splitlines()
        self.assertEqual(len(held) - 1, len(self.res["cand"]["held"]), "the file holds one line for each held row of the run (the run's own count; ceiling N_HELD in test_the_candidate_figures)")
        self.assertLessEqual(len(held) - 1, N_HELD)
        self.assertTrue(held[0].startswith("class\ttranslated_position\twriting_line\tpart\tsource_old_row"))
        self.assertTrue(all(ln.startswith("HELD\t") for ln in held[1:]))
        groups = read(os.path.join(o, "NAME-GROUPS.tsv")).splitlines()
        self.assertEqual(len(groups) - 1, len([n for n, k in collections.Counter(ln.split("\t")[1] for ln in names).items() if k > 1]), "the groups are the names under more than one id of the names file (NOTE[SW6E-P6 re-point])")
        for g in groups[1:]:
            gid = g.split("\t")[1].split()
            self.assertGreater(len(gid), 1)
            self.assertTrue(set(gid) <= set(ids))                 # every id of a group stands in the names file, none merged
        self.assertEqual(sha(os.path.join(o, "candidate-founding.lines")), CAND_SHA)
        self.assertEqual(sha(os.path.join(o, "candidate-names.tsv")), NAMES_SHA)

    def test_two_runs_byte_equal(self):
        for f in ("candidate-founding.lines", "candidate-names.tsv", "NAME-GROUPS.tsv", "HELD-INTERIM.tsv", "positions.tsv", "pack-out.json", "trail.jsonl", "MOVES.jsonl", "CLEARS.jsonl", "pack-moved.json",
                  "COMBINED-TABLE.txt", "SIZE-REPORT.txt", "CANDIDATE-SHA256.txt"):
            self.assertEqual(read(os.path.join(self.o1, f)).replace(self.o1, "<O>"), read(os.path.join(self.args2.out, f)).replace(self.args2.out, "<O>"), f)
        a, b = sorted(os.listdir(os.path.join(self.o1, "blobs"))), sorted(os.listdir(os.path.join(self.args2.out, "blobs")))
        self.assertEqual(a, b)

    # ---- the plants of the plan, each the live data with ONE term changed ------------------------------------------------------------------------------------------------------------------------
    def test_plant_1_a_table_left_out_of_the_chain(self):
        ran = dict((l, {"code": 0, "pass": 1, "red": 0, "ids": None}) for l in NF.CHAIN_LABELS)
        ok, lines = NF.chain_whole_check(ran, [])
        self.assertTrue(ok, lines)                                  # the control is green
        for gone in ("KY1", "IW1", "T4B"):
            r2 = dict(ran)
            del r2[gone]
            ok, lines = NF.chain_whole_check(r2, [])
            self.assertFalse(ok)
            self.assertIn(gone, " ".join(lines))

    def test_plant_2_an_interim_word_left_on_one_line(self):
        rl, nl, dec = self.res["row_lines"], self.res["names_lines"], self.res["decoded"]
        ok, _l = NF.check_ii_lift(rl, nl, dec, self.res["cand"]["kept"])          # KL1: the check admits the classes the kind function bears
        self.assertTrue(ok)                                          # the control
        i = next(k for k, ln in enumerate(rl) if "\t" not in ln and dec[k].get("action") == "CREATE-RELATIONSHIP")
        bad = list(rl)
        bad[i] = bad[i].rstrip("\n") + "\t" + json.dumps({"geometry": "IN"}, separators=(",", ":")) + "\n"
        ok, lines = NF.check_ii_lift(bad, nl, dec, self.res["cand"]["kept"])
        self.assertFalse(ok)
        self.assertIn("geometry", " ".join(lines))

    def test_plant_3_a_name_a_row_uses_and_the_names_file_lacks(self):
        c = self.res["cand"]
        rl, nl = self.res["row_lines"], self.res["names_lines"]
        ok, _l, _d = NF.check_iii_wellformed(rl, nl, c["table"], len(c["rows"]))
        self.assertTrue(ok)                                          # the control
        used = re.findall(r"z\.[0-9A-Za-z]+", rl[len(rl) // 2].split("\t")[0].split(" ")[1])[0]
        short = [ln for ln in nl if not ln.startswith(used + "\t")]
        self.assertEqual(len(short), len(nl) - 1)
        ok, lines, _d = NF.check_iii_wellformed(rl, short, c["table"], len(c["rows"]))
        self.assertFalse(ok)
        self.assertIn("not in the names file", " ".join(lines))

    def test_plant_4_a_link_row_placed_before_its_later_end(self):
        rows = list(TG.all_rows(self.res["doc_final"]))
        births = TG.n1_births(rows)
        pick = None
        for i, r in enumerate(rows, 1):
            if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "pack:dual-audit-actions" and isinstance(r.get("target"), str):
                cands = TG.n1_cands(births, r["target"])
                if cands and births[cands[0]] < i:
                    pick = (i, births[cands[0]])
                    break
        self.assertIsNotNone(pick)
        i, b = pick
        with NF.switches(True):
            viol, _u = TG.n1_violations(rows)
            self.assertEqual(viol, [])                               # the control
            moved = rows[:b - 1] + [rows[i - 1]] + rows[b - 1:i - 1] + rows[i:]
            viol, _u = TG.n1_violations(moved)
            self.assertTrue(viol)
            self.assertIn(rows[i - 1]["target"], [v["name"] for v in viol])

    def test_plant_5_iw1_left_at_3427_shares_ids_with_ky1(self):
        base = [("H1", 3022, 3101, 80), ("V1", 3104, 3155, 52), ("KY1", 3156, 3435, 280), ("IW1", 3436, 3473, 38), ("LX1", 3474, 4301, 828)]          # KL1 part 2b: the part ends 423 lines later (class:blob and the 420 blob links). KL1 part 4a: the part ends 8 lines later. KL1 part 2: 147 lines later
        problems, lines = NF.ranges_check(base)
        self.assertEqual(problems, [])
        self.assertTrue(any("GAP after H1" in l for l in lines))     # the gap R3102 to R3103 is printed and is not red
        bad = [(l, lo, hi, n) if l != "IW1" else (l, 3427, 3464, 38) for l, lo, hi, n in base]
        problems, _l = NF.ranges_check(bad)
        self.assertTrue(problems)
        self.assertIn("IW1", problems[0])


class BL1BlobsNamed(unittest.TestCase):
    """AWIG-BL1, check (iv): a blob with a birth row and no written line that names it has no carrier. The check reads the written lines: a blob's id stands in the actor, action, object, target or rule piece of
    some line other than a birth of that blob. On the real round candidate the three explanation blobs of the device-intake closers are each named by a second row of the intake; with the lift's link reverted
    (plant 2) the run is RED and exits 2 listing the three blobs; with one second row deleted (plant 1) the check names that blob."""
    HEX = "a" * 64

    def row(self, name, payload):
        return {"actor": "u", "action": "CREATE-INFO", "object": NF.lf.Detailed(name, "sha256:" + self.HEX), "payload": payload}

    def birth(self, bid):
        return "z.1 z.4 %s:sha256:%s _ z.DM T T T\t{\"content\":\"t\"}\n" % (bid, self.HEX)

    def use(self, obj="z.9", target="_", actor="z.1"):
        return "%s z.hn %s %s z.DM T T T\n" % (actor, obj, target)

    def rows_for(self, n):
        return [self.row("blob:%d" % k, {"content": "t"}) for k in range(n)]

    def test_a_blob_no_line_but_its_birth_names_is_listed(self):
        births = NF.blob_births(self.rows_for(2), [self.birth("z.jj"), self.birth("z.kk")])
        self.assertEqual(births, {"z.jj": [0], "z.kk": [1]})
        lines = [self.birth("z.jj"), self.birth("z.kk"), self.use(obj="z.9:z.jC-z.jj", target="z.jB")]
        self.assertEqual(NF.unnamed_blobs(NF.blob_births(self.rows_for(2), lines[:2]), lines[:2]), [("z.jj", 0), ("z.kk", 1)], "two births and nothing else: both listed")
        births = NF.blob_births(self.rows_for(2), lines)
        self.assertEqual(NF.unnamed_blobs(births, lines), [("z.kk", 1)], "the blob named inside a detail is named; the other is listed")

    def test_a_name_in_the_object_the_target_the_actor_or_the_rule_piece_names_the_blob(self):
        rows = self.rows_for(1)
        for line in (self.use(obj="z.jj"), self.use(target="z.jj"), self.use(actor="z.jj"), self.use(obj="z.9:z.jC-z.jj"), "z.1 z.hn z.9 _ z.jj T T T\n"):
            lines = [self.birth("z.jj"), line]
            self.assertEqual(NF.unnamed_blobs(NF.blob_births(rows, lines), lines), [], line)

    def test_an_id_that_only_starts_like_the_blobs_id_names_nothing(self):
        lines = [self.birth("z.jj"), self.use(obj="z.9:z.jC-z.jjA", target="z.jjB")]
        self.assertEqual(NF.unnamed_blobs(NF.blob_births(self.rows_for(1), lines), lines), [("z.jj", 0)])

    def test_a_second_birth_of_the_same_blob_does_not_name_it(self):
        lines = [self.birth("z.jj"), self.birth("z.jj")]
        births = NF.blob_births(self.rows_for(2), lines)
        self.assertEqual(births, {"z.jj": [0, 1]})
        self.assertEqual(NF.unnamed_blobs(births, lines), [("z.jj", 0)])

    def test_a_row_with_a_hash_detail_that_is_not_a_blob_row_is_no_birth(self):
        rows = [self.row("attest:a", {"content": "t", "extra": 1}), self.row("blob:b", {"content": "t"})]
        lines = [self.birth("z.aa"), self.birth("z.bb")]
        self.assertEqual(NF.blob_births(rows, lines), {"z.bb": [1]})

    def test_the_check_reads_red_with_the_blob_listed_and_green_when_every_blob_is_named(self):
        rows = self.rows_for(2)
        lines = [self.birth("z.jj"), self.birth("z.kk"), self.use(obj="z.9:z.jC-z.jj", target="z.jB")]
        ok, text = NF.check_blobs_named({"rows": rows, "lines": lines})
        self.assertFalse(ok)
        self.assertEqual(len(text), 1)
        self.assertTrue(text[0].startswith("RED  "))
        self.assertIn("blob:1", text[0])
        self.assertIn("z.kk", text[0])
        lines.append(self.use(obj="z.9:z.jC-z.kk", target="z.jB"))
        ok, text = NF.check_blobs_named({"rows": rows, "lines": lines})
        self.assertTrue(ok)
        self.assertTrue(text[0].startswith("PASS  2 blob rows"))

    def real(self):
        """The shared run of the round configuration without the held world: its lines and its names (id -> name, name -> id)."""
        out, small = DR.run("round-inline")
        lines = read(os.path.join(out, "candidate-founding.lines")).splitlines(True)
        names = dict(ln.rstrip("\n").split("\t", 1) for ln in read(os.path.join(out, "candidate-names.tsv")).splitlines(True))
        return small, lines, dict((v, k) for k, v in names.items())

    def stub_rows(self, lines, create_info):
        """One stub row per line: a blob row where the written line is a blob birth (the action is CREATE-INFO, the object carries a sha256 detail, the payload is the one key content), else an empty row."""
        out = []
        for ln in lines:
            head, pay = NF.split_line(ln)
            is_birth = head[1] == create_info and ":sha256:" in head[2] and pay is not None and json.loads(pay).keys() == {"content"}
            out.append({"object": NF.lf.Detailed("x", "sha256:" + self.HEX), "payload": {"content": "t"}} if is_birth else {})
        return out

    def test_on_the_real_round_candidate_check_iv_is_green_and_the_three_blobs_are_each_named_by_a_second_row(self):
        small, lines, ids = self.real()
        mine = [(ok, ls) for n, ok, ls in small["checks"] if n.startswith("(iv) EVERY BLOB BIRTH IS NAMED")]
        self.assertEqual(len(mine), 1, "the driver carries the check once")
        self.assertTrue(mine[0][0], mine[0][1])
        self.assertEqual(small["red"], 0)
        explain, intake_op = ids["closers.explanation"], ids["op:DECLARE-INTAKE"]
        links = [ln.split("\t")[0].split(" ") for ln in lines if re.match(r"z\.[0-9A-Za-z]+ %s z\.[0-9A-Za-z]+:%s-" % (re.escape(intake_op), re.escape(explain)), ln)]
        self.assertEqual(len(links), 4, "four links over three blobs (the table's census): four second rows")
        for head in links:
            self.assertRegex(head[3], r"^z\.[0-9A-Za-z]+$", "the target is the closer's label")
        for name in ("blob:6337af66025e", "blob:4bcc1d72a4a7", "blob:2d869b0bff37"):
            self.assertTrue([h for h in links if h[2].endswith("-" + ids[name])], name)
        self.assertEqual(len(set(h[2].split("-")[1] for h in links)), 3)

    def test_plant_1_one_second_row_deleted_on_a_copy_reds_check_iv_naming_that_blob(self):
        small, lines, ids = self.real()
        rows = self.stub_rows(lines, ids["CREATE-INFO"])
        births = NF.blob_births(rows, lines)
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the blob-row count (420) of an old list; the control below (every blob of the real candidate is named) stays, and the count is the names file's own.
        self.assertEqual(len(births), sum(1 for n in ids if n.startswith("blob:")), "the candidate's blob rows are the blobs of its names file")
        self.assertEqual(NF.unnamed_blobs(births, lines), [], "the control: every blob of the real candidate is named")
        bid = ids["blob:6337af66025e"]
        hit = [k for k, ln in enumerate(lines) if NF.split_line(ln)[0][2].endswith("-" + bid)]
        self.assertEqual(len(hit), 1, "the first closer's explanation has one link")
        blob_link = [k for k, ln in enumerate(lines) if NF.split_line(ln)[0][2] == bid and NF.split_line(ln)[0][3].partition(":")[0] == ids["class:blob"]]          # KL1 part 2b: the kind link into class:blob names every blob as its object, so the plant takes it out with the line it takes out
        self.assertEqual(len(blob_link), 1, "each blob has one kind link into class:blob")
        cut = [ln for k, ln in enumerate(lines) if k != hit[0] and k != blob_link[0]]
        self.assertEqual([b for b, _k in NF.unnamed_blobs(NF.blob_births(self.stub_rows(cut, ids["CREATE-INFO"]), cut), cut)], [bid])

    def test_plant_2_the_lift_link_reverted_reds_check_iv_listing_the_three_blobs_and_the_run_exits_2(self):
        d = scratch()
        args = make_args(os.path.join(d, "o"))
        argv = ["--pack", args.pack, "--held-world", args.held_world, "--obs-stream", args.obs_stream, "--out", os.path.join(d, "o"), "--round", "--skip-own-checks"]
        keep, NF.L.NAME_ROW_LINKS = NF.L.NAME_ROW_LINKS, False
        three = ("blob:6337af66025e", "blob:4bcc1d72a4a7", "blob:2d869b0bff37")
        orig_lx1 = NF.tg.lx1_plan

        def lx1_without_three(doc, prev_doc, app_rows, first_id, blobs=None):          # KL1 part 2b: the kind link into class:blob names every blob, so the plant leaves those three blobs out of the list the driver passes
            return orig_lx1(doc, prev_doc, app_rows, first_id, [b for b in (blobs or []) if b["name"] not in three])
        NF.tg.lx1_plan = lx1_without_three
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = NF.main(argv)
        finally:
            NF.L.NAME_ROW_LINKS = keep
            NF.tg.lx1_plan = orig_lx1
        text = buf.getvalue()
        self.assertEqual(code, 2)
        self.assertIn("RED   (iv) EVERY BLOB BIRTH IS NAMED", text)
        for name in ("blob:6337af66025e", "blob:4bcc1d72a4a7", "blob:2d869b0bff37"):
            self.assertIn(name, text)
        self.assertEqual(text.count("RED  blob:"), 3, "the three blobs and no other")
        self.assertTrue(NF.L.NAME_ROW_LINKS, "the switch is restored")


class RH1Toy(unittest.TestCase):
    """AWIG-RH1 on a small crafted copy (design/79 section 5.0, a rule with no region is a statement, refused at its decision row): the pass over the finished lines of a copy. The copy holds the three acts, the word law-cited,
    a statement R1 (laws LA and LB, both born after its rows), a statement R2 (a law no thing holds), the kept rule SYS-RECORD and the fourteen kinds of act, each with a draft row, a second draft row and a decision row."""
    KINDS = NF.RH_ACT_KINDS
    T = "1A72Ui0000000 1A72Ui0000000 1A72Ui0000000"

    def build(self, extra=()):
        rows = [("PC", "CREATE-OP", "PC", "_", "_"), ("PC", "CREATE-OP", "CREATE-OP", "_", "_"), ("PC", "CREATE-OP", "draft-rule", "_", "_"), ("PC", "CREATE-OP", "approve-rule", "_", "_"),
                ("PC", "CREATE-OP", "law-cited", "_", "_"), ("PC", "CREATE-OP", "CREATE-INFO", "_", "_"), ("PC", "draft-rule", "R1", "_", "R1"), ("PC", "draft-rule", "SYS-RECORD", "_", "SYS-RECORD"), ("PC", "draft-rule", "R2", "_", "R2")]
        rows += [("PC", "draft-rule", k, "_", k) for k in self.KINDS] + [("PC", "draft-rule", k, "_", "R1") for k in self.KINDS]
        rows += [("PC", "approve-rule", x, "_", "R1") for x in ("R1", "SYS-RECORD", "R2") + self.KINDS]
        step1 = len(rows)
        rows += [("PC", "CREATE-INFO", "LA", "_", "_"), ("PC", "CREATE-INFO", "LB", "_", "_"), ("PC", "CREATE-INFO", "Z", "_", "_")] + list(extra)
        born = {}
        for k, r in enumerate(rows, 1):
            born.setdefault(r[2] if isinstance(r[2], str) else r[2][0], k)
        tok = lambda x: "_" if x == "_" else ("%s:%s-%s" % tuple(NF.lf.id_text(born[y]) for y in x) if isinstance(x, tuple) else NF.lf.id_text(born[x]))
        lines = ["%s %s %s %s %s %s\n" % (tok(r[0]), tok(r[1]), tok(r[2]), tok(r[3]), tok(r[4]), self.T) for r in rows]
        names = [(NF.lf.id_text(k), x) for x, k in sorted(born.items(), key=lambda kv: kv[1])]
        return lines, names, step1

    def rows(self, laws=("LA", "LB"), r2=("NOWHERE",), kinds=None):
        kinds = self.KINDS if kinds is None else kinds
        out = [{"name": "R1", "home": "b", "laws": list(laws), "words": "LA; LB"}, {"name": "R2", "home": "b", "laws": list(r2), "words": "nowhere"}]
        return out + [{"name": k, "home": "a", "laws": [], "words": "-"} for k in kinds]

    def red(self, checks):
        return [re.match(r"\(RH1 (\w+)\)", n).group(1) for n, ok, ls in checks if not ok]

    def names_of(self, res):
        return dict(res["names"])

    def test_the_decision_rows_of_the_listed_things_are_not_written_and_nothing_else_of_theirs_moves(self):
        lines, names, step1 = self.build()
        res = NF.rh_pass(lines, names, self.rows(), step1)
        self.assertEqual(len(res["removed"]), 2 + len(self.KINDS), "the decision rows of R1, R2 and the fourteen kinds; SYS-RECORD keeps its own")
        nm = self.names_of(res)
        ap = [k for k, v in res["names"] if v == "approve-rule"][0]
        left = [nm[NF.rh_head(x)[0][2]] for x in res["lines"] if NF.rh_head(x)[0][1] == ap]
        self.assertEqual(left, ["SYS-RECORD"])
        self.assertEqual(len(res["lines"]), len(lines) - len(res["removed"]) + len(res["inserted"]))
        for name in ("R1", "R2"):
            self.assertEqual(sum(1 for x in res["lines"] if nm[NF.rh_head(x)[0][2].split(":")[0]] == name and nm[NF.rh_head(x)[0][1]] == "draft-rule"), 1 + (2 if name == "R1" else 0), "the draft row stays; R1 gains its two law rows")

    def test_a_law_row_stands_directly_after_the_laws_birth_and_has_the_form_of_a_detail_row(self):
        lines, names, step1 = self.build()
        res = NF.rh_pass(lines, names, self.rows(), step1)
        nm = self.names_of(res)
        out = [NF.rh_head(x)[0] for x in res["lines"]]
        for law in ("LA", "LB"):
            born = [k for k, p in enumerate(out) if nm[p[2].split(":")[0]] == law and ":" not in p[2]][0]
            p = out[born + 1]
            self.assertEqual([nm[p[0]], nm[p[1]]], ["PC", "draft-rule"], "the actor and the act of the statement's own draft row")
            self.assertEqual(p[2], "%s:%s-%s" % (NF.lf.id_text(res["pos_map"][7]), [k for k, v in res["names"] if v == "law-cited"][0], p[2].rsplit("-", 1)[1]))
            self.assertEqual(nm[p[2].rsplit("-", 1)[1]], law)
            self.assertEqual(nm[p[4]], "R1", "the cite of the draft row")
            self.assertEqual(p[3], "_")
        self.assertEqual(res["inserted"], sorted(res["inserted"]))

    def test_a_law_that_is_no_thing_of_the_copy_gets_no_row_and_is_listed_with_its_words(self):
        lines, names, step1 = self.build()
        res = NF.rh_pass(lines, names, self.rows(), step1)
        self.assertEqual(len(res["laws"]), 2)
        self.assertEqual([(x["name"], x["why"]) for x in res["no_thing"]], [("R2", "NOWHERE (no thing of the candidate has this name)")])
        self.assertEqual(res["no_thing"][0]["words"], "nowhere")

    def test_a_statement_with_no_law_is_listed_as_ruled_and_a_law_born_before_the_statements_last_row_stands_after_that_row(self):
        lines, names, step1 = self.build()
        rows = self.rows(laws=("approve-rule",))
        rows[0]["laws"] = ["approve-rule", "LA"]
        rows[1]["laws"] = []
        res = NF.rh_pass(lines, names, rows, step1)
        self.assertEqual([x["why"] for x in res["no_thing"]], ["ruled: a statement with no law row"])
        nm = self.names_of(res)
        out = [NF.rh_head(x)[0] for x in res["lines"]]
        first = [k for k, p in enumerate(out) if ":" in p[2] and nm[p[2].rsplit("-", 1)[1]] == "approve-rule"][0]
        last_own = max(k for k, p in enumerate(out[:first]) if p[2].split(":")[0] == out[first][2].split(":")[0] and ":" not in p[2])
        self.assertEqual(first, last_own + 1, "born at line 4, long before: directly after the statement's last own row of step 1")

    def test_each_act_kind_row_with_the_act_draft_rule_takes_create_op_and_nothing_else_moves(self):
        lines, names, step1 = self.build()
        res = NF.rh_pass(lines, names, self.rows(), step1)
        self.assertEqual(len(res["acts"]), 2 * len(self.KINDS))
        nm = self.names_of(res)
        n_op = sum(1 for x in res["lines"] if nm[NF.rh_head(x)[0][1]] == "CREATE-OP" and nm[NF.rh_head(x)[0][2].split(":")[0]] in self.KINDS)
        self.assertEqual(n_op, 2 * len(self.KINDS))
        self.assertFalse([x for x in res["lines"] if nm[NF.rh_head(x)[0][1]] == "draft-rule" and nm[NF.rh_head(x)[0][2].split(":")[0]] in self.KINDS], "the act kinds stand in no draft row")

    def test_every_check_of_the_pass_holds_on_the_crafted_copy(self):
        lines, names, step1 = self.build()
        rows = self.rows()
        res = NF.rh_pass(lines, names, rows, step1)
        checks = NF.rh_checks(res, lines, names, rows)
        self.assertEqual(len(checks), 5)
        self.assertEqual(self.red(checks), [], [ls for n, ok, ls in checks if not ok])

    def test_a_list_row_with_no_home_a_or_b_is_refused_and_so_is_a_name_twice(self):
        d = scratch()
        p = os.path.join(d, "list.tsv")
        for text, word in (("name\thome\tlaws\twords\nR1\tc\t-\t-\n", "no home"), ("name\thome\tlaws\twords\nR1\tb\t-\t-\nR1\ta\t-\t-\n", "two rows")):
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            with self.assertRaises(NF.Refused, msg=word):
                NF.rh_read_list(p)

    def test_a_listed_thing_with_two_decision_rows_or_none_is_refused(self):
        lines, names, step1 = self.build(extra=[("PC", "approve-rule", "R1", "_", "R1")])
        with self.assertRaises(NF.Refused):
            NF.rh_pass(lines, names, self.rows(), step1)
        lines, names, step1 = self.build()
        rows = self.rows()
        rows.append({"name": "SYS-RECORD", "home": "b", "laws": [], "words": "-"})
        res = NF.rh_pass(lines, names, rows, step1)
        self.assertEqual(len(res["removed"]), 3 + len(self.KINDS))

    def test_a_law_row_never_names_a_listed_statement(self):
        lines, names, step1 = self.build()
        rows = self.rows(laws=("LA", "R2"))
        res = NF.rh_pass(lines, names, rows, step1)
        self.assertEqual([x["law"] for x in res["laws"] if x["name"] == "R1"], ["LA"])
        why = [x["why"] for x in res["no_thing"] if x["name"] == "R1"]
        self.assertEqual(why, ["R2 (a listed statement: a law row never names one)"])

    def test_plant_1_a_statement_taken_out_of_the_list_leaves_its_decision_row_and_check_i_names_it(self):
        lines, names, step1 = self.build()
        rows = [r for r in self.rows() if r["name"] != "R2"]
        res = NF.rh_pass(lines, names, rows, step1)
        checks = NF.rh_checks(res, lines, names, rows)
        self.assertEqual(self.red(checks), ["i"])
        self.assertTrue([x for n, ok, ls in checks if not ok for x in ls if "R2" in x])

    def test_plant_2_a_law_row_moved_before_the_laws_birth_reds_check_iii(self):
        lines, names, step1 = self.build()
        rows = self.rows()
        res = NF.rh_pass(lines, names, rows, step1)
        q = res["inserted"][0]
        moved = list(res["lines"])
        row = moved.pop(q - 1)
        moved.insert(10, row)
        bad = dict(res)
        bad["lines"] = moved
        bad["inserted"] = [11] + [x for x in res["inserted"][1:]]
        checks = NF.rh_checks(bad, lines, names, rows)
        self.assertIn("iii", self.red(checks))

    def test_plant_3_an_act_kind_left_out_of_the_list_stays_a_draft_and_check_v_names_it(self):
        lines, names, step1 = self.build()
        rows = self.rows(kinds=self.KINDS[1:])
        res = NF.rh_pass(lines, names, rows, step1)
        checks = NF.rh_checks(res, lines, names, rows)
        self.assertIn("v", self.red(checks))
        self.assertTrue([x for n, ok, ls in checks if not ok and "(RH1 v)" in n for x in ls if "ACT-KIND-01" in x])

    def test_plant_4_a_line_changed_by_the_pass_beyond_its_rows_reds_check_iv(self):
        lines, names, step1 = self.build()
        rows = self.rows()
        res = NF.rh_pass(lines, names, rows, step1)
        bad = dict(res)
        out = list(res["lines"])
        p, rest = NF.rh_head(out[20])
        p[3] = p[2]
        out[20] = " ".join(p) + rest
        bad["lines"] = out
        checks = NF.rh_checks(bad, lines, names, rows)
        self.assertIn("iv", self.red(checks))
    def test_the_switch_is_default_off_and_a_run_without_the_ledger_flag_is_refused_at_once(self):
        d = scratch()
        self.assertIsNone(make_args(os.path.join(d, "o")).rehome_list)
        a = make_args(os.path.join(d, "o"))
        argv = ["--pack", a.pack, "--held-world", a.held_world, "--obs-stream", a.obs_stream, "--out", os.path.join(d, "o"), "--skip-own-checks", "--by-reference", "--rehome-list", os.path.join(TOOLS, "REHOME-LIST.tsv")]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = NF.main(argv)
        self.assertEqual(code, 2)
        self.assertIn("REFUSED: --rehome-list needs --by-reference and --ledger-rows", buf.getvalue())

    def test_the_list_file_holds_93_rows_14_of_home_a_and_79_of_home_b_each_name_once(self):
        rows = NF.rh_read_list(os.path.join(TOOLS, "REHOME-LIST.tsv"))
        self.assertEqual((len(rows), sum(1 for r in rows if r["home"] == "a"), sum(1 for r in rows if r["home"] == "b")), (93, 14, 79))
        self.assertEqual(sorted(r["name"] for r in rows if r["home"] == "a"), sorted(NF.RH_ACT_KINDS))
        self.assertEqual([r["laws"] for r in rows if r["name"] in ("WATCHER-BRAKE", "WAIT-POLICY")], [[], []], "no law row (mtr :9880 (1))")
        self.assertEqual([r["laws"] for r in rows if r["name"] == "BOOT-INT"], [["L23", "L01"]])
        self.assertEqual(sum(1 for r in rows if r["laws"] == ["L04"]), 25, "L4 of the lists is the thing L04 (mtr :9880 (2)); AWIG-FR1 part 2: REGION-UNDECIDABLE and AR-2 name L04 and no clause (archi part 4b sentence 2), 23 and 2")


LAW_ROWS, NO_THING_ROWS, ACT_ROWS = 73, 26, 58          # typed from the unit's A2 run (RH1: 61, 40, 58); AWIG-FR1 part 2 moved the first two by exactly the list made again by archi's sentences: 6 law rows more (COMPARISON-LAW W09, CROSSING-CORRELATION W17, CROSSING-STALE W17, DICT-LAW L04, OP-DECLARATION-RECORDED W23, TICK-POLICY W20), 11 rows less in NO-THING; AWIG-LG1 part 1 moved them by exactly the six pairs of the list that name a ledger row step 1 now bears (SESSION-DECLARED R14, REQUIRED-STAMPS T-B-029, VIEWS-ARE-THE-SYSTEMS T-B-028 and R05, VIEW-SUBMIT-ROUTE T-B-028 and R05): 6 law rows more (67 to 73) and 3 rows less in NO-THING (29 to 26: SESSION-DECLARED, VIEWS-ARE-THE-SYSTEMS and VIEW-SUBMIT-ROUTE leave it; REQUIRED-STAMPS keeps its one other word)


# ---- AWIG-FR1 part 2 (archi part 4b of planning/exec/preflight/AWIG-THE-ARCHITECTS-RULINGS-ON-MTRS-SIX-PARTS-OF-13-NOV.md; mtr :9953) --------------------------------------------------------------------------------------
RULED_NO_ROW = ("WAIT-POLICY", "WATCHER-BRAKE")                      # ruling 2 of archi's RH1 file: stand with no law row
ARCHI_OWES = (("CROSSING-STALE", "a situation axis to write"),)       # sentence 5
NOT_CARRIED = ()          # AWIG-LG1 part 1: the four pairs of the list that named a ledger row no thing carried (sentence 1, declared by mtr :9953 (3)) are WRITTEN now, step 1 bears R14, R05, T-B-028 and T-B-029 (archi's ruling S3, board :9956): none is listed
PAIRS_NOW_WRITTEN = (("SESSION-DECLARED", "R14"), ("REQUIRED-STAMPS", "T-B-029"), ("VIEWS-ARE-THE-SYSTEMS", "T-B-028"), ("VIEWS-ARE-THE-SYSTEMS", "R05"), ("VIEW-SUBMIT-ROUTE", "T-B-028"), ("VIEW-SUBMIT-ROUTE", "R05"))          # six pairs, T-B-028 twice (the list: lines 70, 84, 85)
OLD_SPELLING = re.compile(r"^word \d+$|§|^L\d$|\(the meta row\)|form-first|\bz row\b|^design/79")
SIDE_PATH = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")


def side_spellings():
    """-> the names the side file spells and step 2 bears: a rule, a family or law named by a cite or name row, and each situation axis (archi part 4b sentence 4)."""
    names = set()
    for ln in read(SIDE_PATH).split("\n"):
        c = ln.split("\t")
        if len(c) != 5:
            continue
        if c[0] == "rule":
            names.update((c[1], c[3]))
        elif c[0] == "name":
            names.add(c[1])
        elif c[0] == "cite":
            names.add(c[3])
        if c[0] in ("thing", "class", "scope") and c[2].startswith("sit."):
            names.add(c[2])
    return names


def unexplained_no_thing(no_thing):
    """[(thing, token)] in NO-THING that is none of: the two ruled statements, the axis archi owes, the four declared pairs, a pair owed at step 2 (a name the side file spells). no_thing: [(thing, words, why)]."""
    side, bad = side_spellings(), []
    for name, _words, why in no_thing:
        if why.startswith("ruled"):
            if name not in RULED_NO_ROW:
                bad.append((name, why))
            continue
        for part in why.split("; "):
            tok = part.rsplit(" (", 1)[0]
            if (name, tok) in ARCHI_OWES or (name, tok) in NOT_CARRIED or tok in side:
                continue
            bad.append((name, tok))
    return bad


class RH1Real(unittest.TestCase):
    """AWIG-RH1 on the real pack: the driver with the flags of the chain's ledger, definitions and actor-classes copies and the one new switch (--rehome-list, tools/refound/REHOME-LIST.tsv). The copy it reads is the actor-classes
    copy; the files of DIR/rehome/ are read by name. The figures are typed from the unit's A2 run."""
    LIST = os.path.join(TOOLS, "REHOME-LIST.tsv")

    @classmethod
    def setUpClass(cls):
        cls.d = scratch()
        cls.o = os.path.join(cls.d, "o")
        args = make_args(cls.o)
        argv = ["--pack", args.pack, "--held-world", args.held_world, "--obs-stream", args.obs_stream, "--out", cls.o, "--skip-own-checks", "--by-reference", "--ledger-rows", "--definitions", "--actor-classes", "--rehome-list", cls.LIST]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cls.code = NF.main(argv)
        cls.text = buf.getvalue()
        cls.h = os.path.join(cls.o, "rehome")
        cls.lines = read(os.path.join(cls.h, "candidate-founding.lines")).splitlines()
        cls.names = [x.split("\t", 1) for x in read(os.path.join(cls.h, "candidate-names.tsv")).splitlines() if x]
        cls.nm = dict((i, n) for i, n in cls.names)
        cls.ids = collections.defaultdict(list)
        for i, n in cls.names:
            cls.ids[n].append(i)

    def heads(self):
        return [x.split("\t")[0].split(" ") for x in self.lines]

    def test_the_run_is_green_and_the_five_clauses_of_the_pass_are_in_the_report(self):
        self.assertEqual(self.code, 0, self.text[-600:])
        self.assertEqual(len(re.findall(r"^PASS  \(RH1 [iv]+\)", self.text, re.M)), 5)
        self.assertIn("reds: 0", self.text)

    def test_the_other_files_of_the_run_are_as_without_the_switch(self):
        ac = os.path.join(self.o, "actor-classes")
        self.assertEqual(sha(os.path.join(ac, "candidate-founding.lines")), DR.figure("byref-ledger-definitions-actor-classes", "actor-classes-candidate", "sha256"))
        self.assertEqual(sha(os.path.join(ac, "candidate-names.tsv")), DR.figure("byref-ledger-definitions-actor-classes", "actor-classes-names", "sha256"))

    def test_the_93_things_have_no_decision_row_and_the_three_that_hold_region_rows_keep_theirs(self):
        rows = [x.split("\t") for x in read(os.path.join(self.h, "RETIRED-DECISIONS.tsv")).splitlines()[1:]]
        self.assertEqual(len(rows), 93)
        self.assertEqual(collections.Counter(r[3] for r in rows), {"a": 14, "b": 79})
        ap = self.ids["approve-rule"][0]
        left = [self.nm[h[2].split(":")[0]] for h in self.heads() if h[1] == ap]
        self.assertEqual(sorted(left), ["EXTERNAL-TUNNEL", "OWNER-TUNNEL", "SYS-RECORD"])
        old = read(os.path.join(self.o, "actor-classes", "candidate-founding.lines")).splitlines()
        self.assertEqual(len(old) - 93 + LAW_ROWS, len(self.lines))

    def test_boot_int_keeps_its_draft_row_and_names_its_two_laws_and_the_wait_policy_and_the_watcher_brake_name_none(self):
        dr = self.ids["draft-rule"][0]
        lc = self.ids["law-cited"][0]
        def laws(name):
            t = [i for i in self.ids[name] if self.heads()[int(NF.lf.parse_id(i)) - 1][1] == dr][0]
            own = [h for h in self.heads() if h[1] == dr and h[2].split(":")[0] == t]
            return own, sorted(self.nm[h[2].split("-")[-1]] for h in own if h[2].startswith("%s:%s-" % (t, lc)))
        own, ls = laws("BOOT-INT")
        self.assertEqual(ls, ["L01", "L23"])
        self.assertGreater(len(own), 3, "the draft row and its detail rows stay")
        self.assertEqual(laws("CAP-IS-LAW")[1], ["L04"])
        self.assertEqual(laws("WATCHER-BRAKE")[1], [])
        self.assertEqual(laws("WAIT-POLICY")[1], [])
        self.assertEqual(laws("CLASS-VERIFICATION-PROCEDURE")[1], ["A01", "L07", "L22"])

    def test_a_law_that_is_no_thing_of_the_copy_is_listed_with_its_words(self):
        rows = [x.split("\t") for x in read(os.path.join(self.h, "NO-THING.tsv")).splitlines()[1:]]
        self.assertEqual(len(rows), NO_THING_ROWS)
        by = dict((r[0], r) for r in rows)
        self.assertNotIn("TICK-POLICY", by, "AWIG-FR1 part 2: word 20 is the thing W20, so TICK-POLICY has its law row")
        self.assertEqual(by["WATCHER-BRAKE"][2], "ruled: a statement with no law row")
        self.assertIn("OPENNESS-GRANT", by["founding-openness"][2])

    def test_no_law_row_of_the_real_copy_names_a_listed_statement_and_dict_law_keeps_only_l21(self):
        listed = set(r["name"] for r in NF.rh_read_list(self.LIST))
        rows = [x.split("\t") for x in read(os.path.join(self.h, "LAW-ROWS.tsv")).splitlines()[1:]]
        self.assertEqual(len(rows), LAW_ROWS)
        self.assertEqual([r for r in rows if r[2] in listed], [])
        self.assertEqual([r[2] for r in rows if r[0] == "DICT-LAW"], ["L21", "L04"], "AWIG-FR1 part 2, archi sentence 3: CAP-IS-LAW names L04, so DICT-LAW names L21 and L04")
        nothing = dict((r.split("\t")[0], r.split("\t")[2]) for r in read(os.path.join(self.h, "NO-THING.tsv")).splitlines()[1:])
        self.assertNotIn("DICT-LAW", nothing)
        self.assertIn("a listed statement", nothing["VOCAB-DOOR-LAW"], "PACK-SCOPE is read by sentence 4 (mtr :9953 (4)): the token stays; the pass calls it a listed statement")

    def test_each_act_kind_row_takes_create_op_and_its_blobs_stay_named(self):
        op, dr = self.ids["CREATE-OP"][0], self.ids["draft-rule"][0]
        for k in NF.RH_ACT_KINDS:
            t = self.ids[k][0]
            mine = [h for h in self.heads() if h[2].split(":")[0] == t and h[1] in (op, dr)]
            self.assertTrue(mine and all(h[1] == op for h in mine), k)
        self.assertEqual(len(read(os.path.join(self.h, "ACT-KINDS.tsv")).splitlines()) - 1, ACT_ROWS)
        kind = self.ids["ACT-KIND-01"][0]
        details = [x for x in self.lines if x.split(" ")[2].startswith(kind + ":")]
        self.assertTrue(details, "ACT-KIND-01 keeps its detail rows: its meaning, text and label blobs are still named")
        for x in details:
            self.assertIn(x.split(" ")[2].rsplit("-", 1)[-1], self.nm, "the blob the detail names is a born thing")


    # ---- AWIG-FR1 part 2 on the real run above (one driver run): every pair the five sentences can write is written, or owed at step 2, or declared; the list holds no old spelling; PLANT 2 spells one pair the old way on a copy and the check lists it as no thing and reds.

    def rows(self):
        return NF.rh_read_list(self.LIST)

    def no_thing(self):
        return [tuple(x.split("\t")) for x in read(os.path.join(self.h, "NO-THING.tsv")).splitlines()[1:]]

    def test_the_list_holds_no_old_spelling_and_every_token_is_a_ledger_id_a_name_the_side_file_spells_or_the_axis_archi_owes(self):
        side = side_spellings()
        for r in self.rows():
            for tok in r["laws"]:
                self.assertIsNone(OLD_SPELLING.search(tok), (r["name"], tok))
                self.assertTrue(re.fullmatch(r"[WCLA]\d\d|T-B-\d\d\d|R\d\d", tok) or tok in side or (r["name"], tok) in ARCHI_OWES, (r["name"], tok))

    def test_every_pair_the_sentences_can_write_is_written_and_nothing_else_is_in_no_thing_but_the_ruled_the_declared_and_the_owed(self):
        written = set((r[0], r[2]) for r in (x.split("\t") for x in read(os.path.join(self.h, "LAW-ROWS.tsv")).splitlines()[1:]))
        side = side_spellings()
        listed = set(r["name"] for r in self.rows())
        for r in self.rows():
            for tok in r["laws"]:
                if r["home"] == "b" and tok in self.ids and tok not in listed:
                    self.assertIn((r["name"], tok), written, "a carried law thing has its row")
        self.assertEqual(unexplained_no_thing(self.no_thing()), [])
        nt = self.no_thing()
        for pair in PAIRS_NOW_WRITTEN:          # AWIG-LG1 part 1: step 1 bears the ledger row, so the pass writes the pair and lists none
            self.assertIn(pair, written, pair)
            self.assertEqual(len(self.ids[pair[1]]), 1, "the ledger item is a thing of the candidate, born once: %s" % pair[1])
            self.assertFalse(any(n == pair[0] and ("%s (" % pair[1]) in why for n, _w, why in nt), pair)
        listed_names = set(n for n, _w, _why in nt)
        for gone in ("SESSION-DECLARED", "VIEWS-ARE-THE-SYSTEMS", "VIEW-SUBMIT-ROUTE"):
            self.assertNotIn(gone, listed_names, "its only words were the ledger rows step 1 now bears")
        stamps = [(w, why) for n, w, why in nt if n == "REQUIRED-STAMPS"]
        self.assertEqual(len(stamps), 1)
        self.assertEqual(stamps[0][1], "BODY-DUTY/STAMP-DEPTH-FLOOR (no thing of the candidate has this name)", "the row keeps its one other word, a rule that step 2 bears; the ledger row T-B-029 is a thing now")
        self.assertEqual([n for n, _w, why in nt if why.startswith("ruled")], list(RULED_NO_ROW))

    def test_PLANT_2_one_pair_spelled_the_old_way_is_listed_as_no_thing_and_the_check_reds(self):
        ac = os.path.join(self.o, "actor-classes")
        lines = read(os.path.join(ac, "candidate-founding.lines")).splitlines(True)
        names = [tuple(x.split("\t", 1)) for x in read(os.path.join(ac, "candidate-names.tsv")).split("\n") if x]
        step1 = len(read(os.path.join(self.o, "candidate-founding.lines")).splitlines())
        rows = self.rows()
        control = NF.rh_pass(lines, names, rows, step1)
        self.assertEqual(unexplained_no_thing([(x["name"], x["words"], x["why"]) for x in control["no_thing"]]), [], "the control: the list as written is explained whole")
        planted = [dict(r, laws=["word 9"] if r["name"] == "COMPARISON-LAW" else r["laws"]) for r in rows]
        res = NF.rh_pass(lines, names, planted, step1)
        bad = unexplained_no_thing([(x["name"], x["words"], x["why"]) for x in res["no_thing"]])
        self.assertEqual(bad, [("COMPARISON-LAW", "word 9")], "the old spelling is no thing of the candidate and no declared pair: red")
        self.assertEqual(len(res["laws"]), len(control["laws"]) - 1, "and its law row is gone")


class BL1P2Defaults(unittest.TestCase):
    """AWIG-BL1 part 2, on the real round candidate. Every default of the pack's operations has ONE fate: written (one line of the candidate carries the pair), or listed and not written (a number, a truth
    value, a list or a map), or no default (null). The new rows are second rows of the operation's own definition row: the object carries the input and the value, the target is the field word field-default,
    the actor, the act and the rule are the definition row's. The field word and an input with no birth row are born once, before the first row that uses them. Plant 1 takes a written row's target away on a
    copy of the lines; plant 2 changes a written row's value on a copy: each reds the check by naming the operation and the input."""
    CLASSES = {"ACT-FIELD": 2, "NAME": 10, "LIST": 2, "TRUTH": 1, "NUMBER": 0, "MAP": 0, "NULL": 5}          # typed from the unit's A0 census of the pack (20 pairs of an operation and an input)
    NEW_ROWS, OLD_ROWS = 13, 0          # AWIG-PD1 part 1: every default with a row stands in the one form: the 8 of BL1's part 2 and the 5 the plain path wrote (perm and node_type of FILE-CREATE, perm of FILE-MKDIR, space of FILE-XATTR-LAW, exclusive of CREATE-RULE); none stands in the plain form
    TRUTH_ROWS = 1          # the 13th row is the default of the truth-value pair exclusive: the pack's value is false, the fate classes it as listed, and its row carries the born word no (a listed departure from the architect's principle on truth values)

    @staticmethod
    def classify(v):
        if v is None:
            return "NULL"
        if isinstance(v, bool):
            return "TRUTH"
        if isinstance(v, (int, float)):
            return "NUMBER"
        if isinstance(v, list):
            return "LIST"
        if isinstance(v, dict):
            return "MAP"
        return "ACT-FIELD" if v.startswith("$") and len(v) > 1 else "NAME"

    def pairs(self):
        with open(PACK, encoding="utf-8") as fh:
            pack = json.load(fh)
        out = []
        for step in pack["steps"]:
            for r in step["records"]:
                d = r["payload"].get("definition") if isinstance(r.get("payload"), dict) else None
                if isinstance(d, dict) and isinstance(d.get("param_defaults"), dict):
                    out.extend((r["object"], k, v) for k, v in d["param_defaults"].items())
        return out

    def real(self):
        """The shared run of the round configuration without the held world: its lines (as lists of pieces) and its names (name -> ids in file order)."""
        out, small = DR.run("round-inline")
        lines = read(os.path.join(out, "candidate-founding.lines")).splitlines()
        ids = {}
        for ln in read(os.path.join(out, "candidate-names.tsv")).splitlines():
            i, n = ln.split("\t", 1)
            ids.setdefault(n, []).append(i)
        return small, lines, ids

    @staticmethod
    def head(line):
        return line.split("\t")[0].split(" ")

    def value_ids(self, ids, inp, v):
        if not isinstance(v, str):
            return set()
        if v == "$actor":
            return set(ids["actor"][:1])          # the axis word: the first birth of the name actor
        return set(ids.get("%s:%s" % (inp, v), [])) | set(ids.get(v, []))

    def carriers(self, lines, ids, op, inp, v):
        """The numbers of the lines that carry the pair: a new row (object op:input-value, target the field word) or an old row (object the operation, target input:default-value)."""
        ops, inps, vals, dflt, fd = set(ids[op]), set(ids.get(inp, [])), self.value_ids(ids, inp, v), set(ids["default"]), set(ids.get("field-default", []))
        hit = []
        for n, ln in enumerate(lines, 1):
            h = self.head(ln)
            new = h[3] in fd and any(h[2] == "%s:%s-%s" % (o, i, x) for o in ops for i in inps for x in vals)
            old = h[2] in ops and any(h[3] == "%s:%s-%s" % (i, d, x) for i in inps for d in dflt for x in vals)
            if new or old:
                hit.append(n)
        return hit

    def fates(self, lines, ids):
        """-> (the fate of each pair, the problems): written with its one line, listed (a number, a truth value, a list or a map), or no default (null); a pair written on no line or on two is a problem named by operation and input."""
        fates, problems = {}, []
        for op, inp, v in self.pairs():
            cls = self.classify(v)
            if cls == "NULL":
                fates[(op, inp)] = "no default"
            elif cls in ("NUMBER", "TRUTH", "LIST", "MAP"):
                fates[(op, inp)] = "listed " + cls
                if self.carriers(lines, ids, op, inp, v):
                    problems.append("%s %s is listed and has a line" % (op, inp))
            else:
                hit = self.carriers(lines, ids, op, inp, v)
                fates[(op, inp)] = "written %s" % hit
                if len(hit) != 1:
                    problems.append("%s %s = %s has %d line(s), not one" % (op, inp, json.dumps(v), len(hit)))
        return fates, problems

    def test_the_pack_holds_the_defaults_the_census_counted(self):
        pairs = self.pairs()
        self.assertEqual(len(pairs), 20)
        counts = {}
        for _op, _inp, v in pairs:
            counts[self.classify(v)] = counts.get(self.classify(v), 0) + 1
        self.assertEqual(dict((k, n) for k, n in self.CLASSES.items() if n), counts)

    def test_every_default_of_the_pack_has_one_fate(self):
        _small, lines, ids = self.real()
        fates, problems = self.fates(lines, ids)
        self.assertEqual(problems, [])
        self.assertEqual(len(fates), 20)
        written = [k for k, v in fates.items() if v.startswith("written")]
        self.assertEqual(len(written), self.NEW_ROWS - self.TRUTH_ROWS + self.OLD_ROWS)
        self.assertEqual(sorted(v for v in fates.values() if not v.startswith("written")), sorted(["listed LIST"] * 2 + ["listed TRUTH"] + ["no default"] * 5))

    def new_rows(self, lines, ids):
        fd = set(ids["field-default"])
        return [(n, self.head(ln)) for n, ln in enumerate(lines, 1) if self.head(ln)[3] in fd]

    def test_the_thirteen_rows_are_second_rows_of_their_operations_definition_rows(self):
        _small, lines, ids = self.real()
        rows = self.new_rows(lines, ids)
        self.assertEqual(len(rows), self.NEW_ROWS, "the births of the field word and of mode do not name it as a target")
        create_op = ids["CREATE-OP"][0]
        seen = []
        for n, h in rows:
            op_id, _, detail = h[2].partition(":")
            self.assertRegex(detail, r"^z\.[0-9A-Za-z]+-z\.[0-9A-Za-z]+$", "the object's detail is the input, the join, the value")
            birth = [k for k, ln in enumerate(lines, 1) if self.head(ln)[1] == create_op and self.head(ln)[2].split(":")[0] == op_id and self.head(ln)[3] != ids["field-default"][0]]
            self.assertTrue(birth, "the operation's own definition row: the first CREATE-OP row of the operation")
            b = self.head(lines[birth[0] - 1])
            self.assertEqual((h[0], h[1], h[4]), (b[0], b[1], b[4]), "the actor, the act and the rule of the definition row")
            last = max(k for k, ln in enumerate(lines, 1) if self.head(ln)[2].split(":")[0] == op_id)
            self.assertTrue(birth[0] < n < last, "it stands inside the operation's rows: the definition row at line %d, this row at %d, the operation's last row at %d" % (birth[0], n, last))
            seen.append(h[2])
        self.assertEqual(len(set(seen)), self.NEW_ROWS, "no two rows alike")
        scope = [h for _n, h in rows if h[2].partition(":")[2].split("-")[0] in ids["scope"]]
        self.assertEqual(len(scope), 2, "the input scope has a row for each of the two operations that give it a value")
        self.assertNotEqual(scope[0][2].partition(":")[0], scope[1][2].partition(":")[0])

    def one_form_problems(self, lines, ids):
        """AWIG-PD1 part 1: every default stands in the one form. -> the problems: a row in the plain form (the target <input>:<default>-<value> on the operation) is named by operation and input; a piece whose parameter is the word default
        anywhere in a detail is the same row seen from the counting function's side."""
        names = dict((i, n) for n, v in ids.items() for i in v)
        dflt = set(ids["default"])
        problems = []
        for n, ln in enumerate(lines, 1):
            h = self.head(ln)
            for k in (1, 2, 3):
                inp_part, _c, det = h[k].partition(":")
                m = re.match(r"^(z\.[0-9A-Za-z]+)-", det) if det else None
                if m and m.group(1) in dflt:
                    problems.append("%s %s is in the plain form (line %d)" % (names.get(h[2].split(":")[0], "?"), names.get(inp_part, "?"), n))
        return problems

    def test_every_default_of_the_candidate_stands_in_the_one_form_and_the_word_default_names_no_detail(self):
        _small, lines, ids = self.real()
        self.assertEqual(self.one_form_problems(lines, ids), [])
        self.assertEqual(len(self.new_rows(lines, ids)), self.NEW_ROWS)

    def test_the_default_of_exclusive_is_a_row_of_the_one_form_with_the_born_word_no(self):
        _small, lines, ids = self.real()
        rows = [h for _n, h in self.new_rows(lines, ids) if h[2].split(":")[0] in ids["op:CREATE-RULE"]]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][2].partition(":")[2], "%s-%s" % (ids["exclusive"][0], ids["no"][0]), "the input exclusive, the join, the born word no")
        self.assertEqual(len(ids["no"]), 1, "the word no is born once")

    def test_plant_1_a_default_sent_down_the_older_path_on_a_copy_reds_the_one_form_check_naming_the_operation_and_the_input(self):
        _small, lines, ids = self.real()
        n, h = [x for x in self.new_rows(lines, ids) if x[1][2].partition(":")[2].endswith("-" + ids["prot:rw"][0])][0]
        op_id, _c, det = h[2].partition(":")
        inp, val = det.split("-", 1)
        bad = list(lines)
        pieces = h[:]
        pieces[2], pieces[3] = op_id, "%s:%s-%s" % (inp, ids["default"][0], val)
        rest = bad[n - 1].partition("\t")
        bad[n - 1] = " ".join(pieces) + rest[1] + rest[2]
        problems = self.one_form_problems(bad, ids)
        self.assertEqual(len(problems), 1)
        self.assertRegex(problems[0], r"^op:MEM-GRANT prot is in the plain form \(line %d\)$" % n)

    def test_plant_1_a_written_rows_target_taken_away_on_a_copy_reds_the_fate_check_naming_the_operation_and_the_input(self):
        _small, lines, ids = self.real()
        n, h = self.new_rows(lines, ids)[0]
        cut = list(lines)
        cut[n - 1] = cut[n - 1].replace(" %s " % h[3], " _ ", 1)
        self.assertNotEqual(cut[n - 1], lines[n - 1])
        fates, problems = self.fates(cut, ids)
        self.assertEqual(len(problems), 1)
        self.assertRegex(problems[0], r"^op:MEM-GRANT holder = \"\$actor\" has 0 line\(s\), not one$")

    def test_plant_2_a_written_rows_value_changed_on_a_copy_differs_from_the_packs_and_reds(self):
        _small, lines, ids = self.real()
        rows = self.new_rows(lines, ids)
        n, h = [x for x in rows if x[1][2].partition(":")[2].endswith("-" + ids["prot:rw"][0])][0]
        other = ids["priority:normal"][0]
        bad = list(lines)
        bad[n - 1] = bad[n - 1].replace(h[2], "%s-%s" % (h[2].rpartition("-")[0], other), 1)
        fates, problems = self.fates(bad, ids)
        self.assertEqual(len(problems), 1)
        self.assertRegex(problems[0], r"^op:MEM-GRANT prot = \"rw\" has 0 line\(s\), not one$")

    def test_the_field_word_and_the_input_mode_are_born_once_before_the_first_row_that_uses_them(self):
        _small, lines, ids = self.real()
        for name in ("field-default", "mode"):
            self.assertEqual(len(ids.get(name, [])), 1, "%s is born once" % name)
        for name in ("field-default", "mode"):
            i = ids[name][0]
            births = [n for n, ln in enumerate(lines, 1) if self.head(ln)[2].split(":")[0] == i and self.head(ln)[1] == ids["CREATE-INFO"][0]]
            self.assertEqual(len(births), 1, name)
            uses = [n for n, ln in enumerate(lines, 1) if i in re.findall(r"z\.[0-9A-Za-z]+", " ".join(self.head(ln)[:5])) and n != births[0]]
            self.assertTrue(uses and births[0] < uses[0], "%s: born at line %d, first used at line %d" % (name, births[0], uses[0] if uses else 0))

    def test_the_held_world_candidate_writes_its_twenty_six_rows_and_has_each_name_born_once(self):
        out, _small = DR.run("round-byref")
        ids = {}
        for ln in read(os.path.join(out, "held", "candidate-names.tsv")).splitlines():
            i, n = ln.split("\t", 1)
            ids.setdefault(n, []).append(i)
        lines = read(os.path.join(out, "held", "candidate-founding.lines")).splitlines()
        fd = set(ids["field-default"])
        self.assertEqual((len(ids["field-default"]), len(ids["mode"])), (1, 1), "each name is born once in the held world's candidate")
        self.assertEqual(len([ln for ln in lines if self.head(ln)[3] in fd]), 2 * self.NEW_ROWS, "the pack's thirteen rows and the held world's own thirteen")
        births = [n for n, ln in enumerate(lines, 1) if self.head(ln)[2].split(":")[0] in fd and self.head(ln)[3] not in fd]
        first_use = [n for n, ln in enumerate(lines, 1) if self.head(ln)[3] in fd][0]
        self.assertEqual(len(births), 1)
        self.assertLess(births[0], first_use)

    def test_the_definitions_step_does_not_birth_the_field_word_again_and_the_parameter_default_leaves_its_lists(self):
        out, _small = DR.run("byref-ledger-definitions")
        ids = {}
        for ln in read(os.path.join(out, "definitions", "candidate-names.tsv")).splitlines():
            i, n = ln.split("\t", 1)
            ids.setdefault(n, []).append(i)
        self.assertEqual(len(ids["field-default"]), 1, "born once, by the lift: the definitions step births kind, shape and range only")
        for f in ("field-kind", "field-shape", "field-range"):
            self.assertEqual(len(ids[f]), 1)
        self.assertEqual([ln for ln in read(os.path.join(out, "definitions", "NOT-STATED.tsv")).splitlines() if ln.startswith("param:default\t")], [], "no held row names the parameter default any more")
        self.assertEqual([ln for ln in read(os.path.join(out, "definitions", "FATES.tsv")).splitlines() if "\tparam:default\t" in ln], [])

    def test_fr1_part_1c_r1_the_founders_dimension_members_told_by_is_born_in_the_frame_and_defined_in_the_held_parameters_form_with_exactly_two_choices(self):
        """AWIG-FR1 part 1C R1 (archi :10460, :10468): members-told-by and its two choices set-by-condition and set-by-listing are born ONCE by step 1's frame, before the class of classes; the definitions step writes the dimension's ONE definition in the held parameters' form (kind 'two choices', shape one dot,
        range not stated, the two choices nested with EM, in that order) whatever DF_OBSERVED_CHOICES says (it is off); 'two choices' is born once there; the dimension and its choices take no kind link; every kind class of the frame carries ONE value link on the dimension to set-by-condition."""
        self.assertFalse(NF.DF_OBSERVED_CHOICES)
        out, _small = DR.run("byref-ledger-definitions")
        ids = {}
        for ln in read(os.path.join(out, "definitions", "candidate-names.tsv")).splitlines():
            i, n = ln.split("\t", 1)
            ids.setdefault(n, []).append(i)
        for name in ("members-told-by", "set-by-condition", "set-by-listing", "two choices"):
            self.assertEqual(len(ids.get(name, ())), 1, "%s is born once" % name)
        for name in ("members-told-by", "set-by-condition", "set-by-listing"):
            self.assertLess(NF.lf_parse(ids[name][0]), NF.lf_parse(ids["class:class"][0]), "%s is born before the class of classes" % name)
        name_of = dict((i[0], n) for n, i in ids.items())
        rows = [ln.split("\t")[0].split(" ") for ln in read(os.path.join(out, "definitions", "candidate-founding.lines")).splitlines()]
        def dec(t):
            a, sep, b = t.partition(":")
            return name_of.get(a, a) + ((":" + name_of.get(b, b)) if sep else "")
        mine = [(dec(r[1]), dec(r[3])) for r in rows if r[2] == ids["members-told-by"][0] and r[1] != ids["CREATE-INFO"][0]]
        self.assertEqual(mine, [("op:CREATE-RELATIONSHIP", "two choices:field-kind"), ("op:CREATE-RELATIONSHIP", "one dot:field-shape"), ("op:CREATE-RELATIONSHIP", "not stated:field-range")])
        choices = [(dec(r[2]), dec(r[3])) for r in rows if dec(r[3]) == "members-told-by:EM"]
        self.assertEqual(choices, [("set-by-condition", "members-told-by:EM"), ("set-by-listing", "members-told-by:EM")])          # exactly two, in the order that names the sides 0 and 1
        self.assertEqual([r for r in rows if dec(r[3]).endswith(":members-told-by") and dec(r[3]).split(":")[0] != "set-by-condition"], [])          # no value link but to set-by-condition in step 1
        values = [dec(r[2]) for r in rows if dec(r[3]) == "set-by-condition:members-told-by"]
        self.assertEqual(sorted(values), sorted(["class:class", "class:blob", "class:category_pack", "class:info_space", "class:operation", "class:record", "class:rule", "class:standing_item", "class:tunnel", "class:view"]))
        for name in ("members-told-by", "set-by-condition", "set-by-listing"):
            self.assertEqual([r for r in rows if r[2] == ids[name][0] and dec(r[3]).endswith(":NS")], [], "no kind link: %s is told by its own definition rows" % name)

    def test_sh1_p3f_r1_the_parameter_existence_is_born_in_the_frame_and_defined_in_members_told_bys_form_with_its_own_two_choices(self):
        """AWIG-SH1 P3f R1 (archi :10567): existence and its two choices not-there (the value 0) and there (the value 1) are born ONCE by step 1's frame, before the class of classes (read on step 1's output, the id read from the names file); the definitions step writes
        existence's definition in members-told-by's form (kind 'two choices', shape 'one dot', range 'not stated', its two choices nested with EM in the order of their values); 'two choices', 'no' and 'yes' are not born again; no row of the founder's dimension moved."""
        out, _small = DR.run("byref-ledger-definitions")
        ids = {}
        for ln in read(os.path.join(out, "definitions", "candidate-names.tsv")).splitlines():
            i, n = ln.split("\t", 1)
            ids.setdefault(n, []).append(i)
        for name in ("existence", "not-there", "there", "two choices"):
            self.assertEqual(len(ids.get(name, ())), 1, "%s is born once" % name)
        for name in ("existence", "not-there", "there"):
            self.assertLess(NF.lf_parse(ids[name][0]), NF.lf_parse(ids["class:class"][0]), "%s is born before the class of classes" % name)
        self.assertLess(NF.lf_parse(ids["not-there"][0]), NF.lf_parse(ids["there"][0]))
        self.assertLess(NF.lf_parse(ids["there"][0]), NF.lf_parse(ids["class:class"][0]))
        name_of = dict((i[0], n) for n, i in ids.items())
        rows = [ln.split("\t")[0].split(" ") for ln in read(os.path.join(out, "definitions", "candidate-founding.lines")).splitlines()]
        def dec(t):
            a, sep, b = t.partition(":")
            return name_of.get(a, a) + ((":" + name_of.get(b, b)) if sep else "")
        mine = [(dec(r[1]), dec(r[3])) for r in rows if r[2] == ids["existence"][0] and r[1] != ids["CREATE-INFO"][0]]
        self.assertEqual(mine, [("op:CREATE-RELATIONSHIP", "two choices:field-kind"), ("op:CREATE-RELATIONSHIP", "one dot:field-shape"), ("op:CREATE-RELATIONSHIP", "not stated:field-range")])
        choices = [(dec(r[2]), dec(r[3])) for r in rows if dec(r[3]) == "existence:EM"]
        self.assertEqual(choices, [("not-there", "existence:EM"), ("there", "existence:EM")])          # exactly two, in the order that names the sides 0 and 1
        for name in ("existence", "not-there", "there"):
            self.assertEqual([r for r in rows if r[2] == ids[name][0] and dec(r[3]).endswith(":NS")], [], "no kind link: %s is told by its own definition rows" % name)
        self.assertEqual([r for r in rows if dec(r[3]).endswith(":existence") or dec(r[3]).split(":")[0] in ("not-there", "there")], [], "no value link, no row names the choices as a target: nothing is written about a value of existence")
        for word in ("no", "yes"):
            self.assertLessEqual(len(ids.get(word, ())), 1, "%s is born at most once (the record's own, not a second birth here)" % word)

    def test_the_held_list_holds_no_default_row(self):
        out, _small = DR.run("round-inline")
        held = read(os.path.join(out, "HELD-INTERIM.tsv")).splitlines()[1:]
        self.assertEqual([ln for ln in held if '"target": "param:default"' in ln], [], "the eight default rows left the held list")
        self.assertEqual(len([ln for ln in held if '"target": "param:default"' not in ln]), len(held))


class N(unittest.TestCase):
    def names_flag(self, on):
        d = scratch()
        a = make_args(os.path.join(d, "x"))
        ctx = NF.Context(a)
        argv = ctx.common_argv() + ["--out", os.path.join(d, "n")] + list(NF.CHAIN[-1][1]) + ["--run"]
        import io
        import contextlib
        buf = io.StringIO()
        with NF.switches(on), contextlib.redirect_stdout(buf):
            code = TG.main(argv)
        return code, buf.getvalue(), os.path.join(d, "n")

    def test_names_flag_red_with_the_switches_off_green_with_them_on(self):
        code, text, _d = self.names_flag(False)
        self.assertEqual(code, 2)
        self.assertIn("17 use(s) of 16 name(s) before they exist", text)
        self.assertIn("E5 used 0 times, expected 1", text)
        code, text, d = self.names_flag(True)
        self.assertIn(code, (0, 3), text[-800:])
        self.assertNotIn("\nRED ", text)
        ledger = read(os.path.join(d, "ORDER-LEDGER.txt"))
        self.assertIn("E6 the layer-2 cycle", ledger)
        self.assertIn("2 use(s)", [ln for ln in ledger.splitlines() if ln.startswith("  E6")][0])
        self.assertIn("E5 the one rule row that cites its own object: BOOT-INT's creation: 1 use(s)", ledger)



class TF1A2TheReadersTakeBothFamilies(unittest.TestCase):
    """AWIG-TF1 part A2: the new founding's readers of an id take the families z. and t. (the written form's one definition); a stranger family is no id."""

    def test_the_anchored_readers_take_a_t_id_and_refuse_a_stranger(self):
        for rx in (NF.BR_ID, NF.LR_ID_PIECE, NF.LR_DETAIL_PIECE):
            self.assertIsNotNone(rx.match("t.5"), rx.pattern)
            self.assertIsNotNone(rx.match("z.5"), rx.pattern)
            self.assertIsNone(rx.match("q.5"), rx.pattern)
        self.assertIsNotNone(NF.LR_DETAIL_PIECE.match("12"))

    def test_the_join_and_the_scan_read_a_t_id(self):
        self.assertEqual(NF.DF_JOIN.match("t.5-value").groups(), ("t.5", "value"))
        self.assertEqual(NF.DF_JOIN.match("z.5-value").groups(), ("z.5", "value"))
        self.assertIsNone(NF.DF_JOIN.match("q.5-value"))
        self.assertEqual(NF.RH_ID.findall("z.5 t.7 q.9"), ["z.5", "t.7"])

    def test_the_lift_check_reads_a_t_id_in_the_names_file_and_refuses_a_stranger(self):
        def bad_ids(first):
            ok, lines = NF.check_ii_lift([], [first + "\tname\n"], [])
            return [x for x in lines if "ids that are not" in x]
        self.assertEqual(bad_ids("t.5"), [])
        self.assertEqual(bad_ids("z.5"), [])
        self.assertEqual(len(bad_ids("q.5")), 1)

    def test_the_blob_naming_scan_reads_a_t_id_and_not_a_stranger(self):
        lines = ["A ACT o1 _ _ 1 2 3", "A ACT %s _ _ 1 2 3"]
        self.assertEqual(NF.unnamed_blobs({"t.5": [0]}, [lines[0], lines[1] % "t.5"]), [])
        self.assertEqual(NF.unnamed_blobs({"q.5": [0]}, [lines[0], lines[1] % "q.5"]), [("q.5", 0)])


class TF1B1TheRemapAndTheCheckKeepTheFamilyOfAnId(unittest.TestCase):
    """AWIG-TF1 part B1: the re-homing pass renumbers each id in the family of the old id (its number the new position of its birth row); the position check reads family plus position."""

    def swapped(self, names_to_t):
        toy = RH1Toy("build")
        lines, names, step1 = toy.build()
        ids = dict((nm, i) for i, nm in names)
        swap = dict((ids[n], "t." + ids[n][2:]) for n in names_to_t)
        pat = re.compile(NF.lf.ID_PATTERN)
        sub = lambda text: pat.sub(lambda m: swap.get(m.group(0), m.group(0)), text)
        return [sub(x) for x in lines], [(swap.get(i, i), n) for i, n in names], step1, toy.rows(), ids

    def test_the_remap_writes_a_t_id_t_at_its_new_position_and_a_z_id_z(self):
        lines, names, step1, rows, ids = self.swapped(("LA", "LB"))
        res = NF.rh_pass(lines, names, rows, step1)
        new_ids = dict((n, i) for i, n in res["names"])
        for nm in ("LA", "LB"):
            old_pos = NF.lf.parse_id(ids[nm])
            self.assertEqual(new_ids[nm], "t." + NF.lf.id_text(res["pos_map"][old_pos])[2:], nm)
            self.assertNotEqual(res["pos_map"][old_pos], old_pos, "the case must move the id: " + nm)
        for nm in ("R1", "SYS-RECORD", "draft-rule"):
            self.assertTrue(new_ids[nm].startswith("z."), nm)
            self.assertEqual(new_ids[nm], NF.lf.id_text(res["pos_map"][NF.lf.parse_id(ids[nm])]), nm)
        self.assertTrue(any(" t." in " " + x for x in res["lines"]))
        self.assertEqual(res["remap"]("t." + ids["LA"][2:]), new_ids["LA"])

    def test_the_names_file_and_the_position_check_read_family_plus_position(self):
        boot = list(NF.L.BOOTSTRAP)
        rows = [{"actor": "sys", "action": "CREATE-INFO", "object": n} for n in boot + ["a"]]
        table, _unborn = NF.L.build_names(rows)

        def cand_with(cls, fam):
            t = cls(table.births, table.spellings, table.unborn, table.ambiguous, fam)
            return {"rows": rows, "table": t}

        class Stranger(NF.lf.NameTable):
            def id_of(self, name):
                return "q." + NF.L.oracle_base62(self.births[name])

        class Wrong(NF.lf.NameTable):
            def id_of(self, name):
                return "t." + NF.L.oracle_base62(self.births[name] + 1)

        for fam in ({}, {"a": "t."}):
            cand = cand_with(NF.lf.NameTable, fam)
            text, _groups = NF.names_file(cand)
            ok, lines = NF.check_ids_by_position(cand, text.splitlines())
            self.assertTrue(ok, (fam, lines))
        t_cand = cand_with(NF.lf.NameTable, {"a": "t."})
        self.assertEqual([x.split("\t")[0] for x in NF.names_file(t_cand)[0].splitlines()], ["z.%d" % k for k in range(1, 8)] + ["t.8"])
        for cls in (Stranger, Wrong):
            cand = cand_with(cls, {})
            ok, lines = NF.check_ids_by_position(cand, ["x"] * 8)
            self.assertFalse(ok, cls.__name__)
            self.assertIn("is not the base62 of", lines[0], cls.__name__)


if __name__ == "__main__":
    unittest.main()
