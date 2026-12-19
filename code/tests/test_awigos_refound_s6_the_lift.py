# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a tool that lifts the translated scratch output of the rule table to the new written form:
# every interim word to the one detail attached to a field or to the tag at the action, every old position pointer re-mapped, the table of names built last so each id is the position of the row
# that births it). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-S6 - THE LIFT BUILDS THE NAMES TABLE LAST OVER THE WHOLE OUTPUT AND LIFTS EVERY INTERIM WORD TO ITS ONE DETAIL AND RE-MAPS EVERY POSITION POINTER: tools/refound/lift.py
(plan sha256 e5a3e64fdbf3be2290b4c7d84d561842526d177c832ff3f60ae2a191eae6ace7. The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.)

HOST ONLY. The scratch input is the output of the table chain, regenerated here into a folder this module makes and removes by its explicit path: three flag sets of the unedited tool run over COPIES of
the founding pack and the held world (set 24, the chain through G1 with the names part and the five moves; set 28, the held world with KY1's lines; set 26, the held world with H1's lines). Every
expected figure is typed by hand from the unit's A0 census and A2 runs, taken by command before this module was written (rule 16).

  T0  static: the tool carries the provenance header, no working word, no planning path, not the word LX1 retires; it imports only argparse, collections, copy, hashlib, importlib, json, os, re, sys; it opens
      a file in its three reading and writing functions only.
  U   the rules on crafted rows: a membership link is lifted to NS with the member as the object; a link written with a container as the object is swapped; AD for a tunnel's sender, what a tunnel permits and the tunnel's target (SD2) and IN only where a rule gives no word;
      an order word on the target; a blob keeps its text and carries its hash as the one detail; an input's landing; a parameter row folds when the host is free and every name it uses is
      born before the host, else restates the host as a second row where the parameter stood, else is held and listed; only the first value of a host may take the detail; a refusal word joins the action;
      a hash rides the object (the action where the object is empty); the kind of a creating act becomes a class-membership row; a name with a space is respelled; the time field carries no detail.
  P   the positions and the pointers: the trail and the five moves give each final row its origin; an old pointer is re-mapped through the composed map and the check follows it back to the row.
  A2  (i) NAMES  (ii) LIFT  (iii) POINTERS  (iv) ROUND TRIP  (v) SIZE (vi) two runs byte-equal, on the real sets P, K and W.
  SD1 (AWIG-REFOUND-SD1, board :8548 (3), :8563 (6), :8568): the interim word `side` of T4B's and LX1's class-membership rows is lifted to the one detail on the OBJECT field beside the geometry word on the
      target; LX1's range R3474 to R3606 is a part of section P (membership links lift IN to NS, the member the object); section P over the CURRENT chain (the names run + LX1's 133 lines, 3618 rows in) is built
      here as P2; a fifth plant leaves the side word in the payload and reds check (ii) naming the count.
  A2 (vii) PLANTS, each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed: 1 an interim word left in a payload reds (ii),
      2 a pointer not re-mapped reds (iii), 3 a row given two details reds (ii), 4 a name used before it is born reds (i).
"""
import ast
import collections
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

import driver_runs as DR          # NOTE[RR1O] the driver's output figures are read from tests/baselines/DRIVER-OUTPUT-FIGURES.tsv

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "lift.py")
LINE_FORM = os.path.join(TOOLS, "line_form.py")
CODEC = os.path.join(TOOLS, "time_codec.py")
TABLE_GEN = os.path.join(TOOLS, "table_gen.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
OVERRIDES = os.path.join(TOOLS, "papers_overrides.tsv")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVIDENCE, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
RETIRED = "ce" + "ll"

# ---- typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written) ------------------------------------------------------------------------------------
PACK_SHA = DR.pin("PACK_SHA")
HELD_MD5 = DR.pin("HELD_MD5")
_FIG = {}          # the figures of the lift's sections (P over the names run, P2 over the chain with LX1's lines, W), read from the committed baseline: configuration p2-section-lift
for _o, _f, _v in DR.RB.read_baseline(DR.BASELINE)[1]["p2-section-lift"]:
    _FIG.setdefault(_o, {})[_f] = int(_v)


def _by(output, prefix):
    return dict((f[len(prefix):], v) for f, v in _FIG[output].items() if f.startswith(prefix))


P_ROWS_IN, P_ROWS_OUT, P_NAMES = (_FIG["lift-section-p"][k] for k in ("rows_in", "rows_out", "names"))
P_TAGS = _by("lift-section-p", "tag_")
P_PARAMS = dict((k.replace("_", " "), v) for k, v in _by("lift-section-p", "").items() if k.startswith("parameter_rows"))
P_SWAPPED, P_RESPELLED = _FIG["lift-section-p"]["swapped"], _FIG["lift-section-p"]["respelled"]
P_WORDS = _by("lift-section-p", "words_")
P_FORWARD = dict(_FIG["forward-p"])          # the names used before they exist, each with its uses, and the total
P_FORWARD_USES = P_FORWARD.pop("uses_total")
P2_ROWS_IN, P2_ROWS_OUT, P2_NAMES = (_FIG["lift-section-p2"][k] for k in ("rows_in", "rows_out", "names"))
P2_TAGS = _by("lift-section-p2", "tag_")
P2_NS, P2_SIDE_RANGES = _FIG["lift-section-p2"]["ns_details"], _by("lift-section-p2", "side_")
P2_NS_LINKS_LX1, P2_INTERIM_HELD = _FIG["lift-section-p2"]["ns_links_LX1"], _FIG["lift-section-p2"]["interim_held"]
K_ROWS, K_SWAPPED, K_SECOND, K_POINTER = DR.figure_int("ky1-section-lift", "lift-section-k", "rows"), DR.figure_int("ky1-section-lift", "lift-section-k", "swapped"), DR.figure_int("ky1-section-lift", "lift-section-k", "second_rows"), (165, 318)          # NOTE[RR1O] the K section's counts are read from the file (were typed 656, 102, 104); the pointer pair is two input row numbers and stays typed
W_ROWS, W_POINTER = _FIG["lift-section-w"]["rows"], (165, 167)
BOOTSTRAP = ["PC_RUNTIME", "CREATE-OP", "CREATE-VIEW", "CREATE-INFO", "CREATE-ACTOR", "CREATE-TUNNEL", "FOUND-STORE"]

SCRATCH = []
_N = [0]


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def sha(path):
    return hashlib.sha256(read(path)).hexdigest()


def md5_held():
    return hashlib.md5(read(HELD_WORLD)).hexdigest()


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-s6-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)
    del SCRATCH[:]
    STATE.clear()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def evidence_dir(prefix):
    hits = sorted(d for d in os.listdir(EVIDENCE) if d.startswith(prefix))
    assert len(hits) == 1, (prefix, hits)
    return os.path.join(EVIDENCE, hits[0])


L = load(TOOL, "lift_real_s6")
lf = L.lf
STATE = {}


def rows_of(path):
    with open(path, encoding="utf-8") as fh:
        return [r for s in json.load(fh)["steps"] for r in s["records"]]


def run_flags(out, flags, extra_files):
    c1 = evidence_dir("AWIG-REFOUND-C1-")
    c4 = evidence_dir("AWIG-REFOUND-C4-")
    paths = os.path.join(c1, "commands", "q4-paths.tsv")
    cmd = [sys.executable, "-I", TABLE_GEN, "--pack", extra_files["pack"], "--q4", os.path.join(c1, "Q4.txt"), "--paths", paths, "--q3", os.path.join(c1, "commands", "q3-table.tsv"),
           "--overrides", OVERRIDES, "--inventory", paths, "--table2", os.path.join(c4, "TABLE-2-DECIDES-NOTHING.tsv"), "--appendix", APPENDIX, "--apply-check-rulings", "--out", out] + flags + ["--run"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=900)
    return r.returncode, r.stdout[-400:]


def setUpModule():
    assert sha(PACK) == PACK_SHA and md5_held() == HELD_MD5
    d = scratch_dir()
    pack = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, pack)
    held = os.path.join(d, "held-copy.jsonl")
    shutil.copyfile(HELD_WORLD, held)
    stream = os.path.join(d, "stream-copy.txt")
    shutil.copyfile(STREAM, stream)
    files = {"pack": pack}
    rc24, _t = run_flags(os.path.join(d, "e24"), ["--opkeys", "--o1", "--i1", "--b1", "--r1", "--r2", "--g1", "--names"], files)
    rc28, _t = run_flags(os.path.join(d, "e28"), ["--ky1", "--held-world", held], files)
    rc26, _t = run_flags(os.path.join(d, "e26"), ["--h1", "--held-world", held, "--obs-stream", stream], files)
    rc30, _t = run_flags(os.path.join(d, "e30"), ["--lx1"], files)
    STATE.update(dir=d, pack=pack, held=held, rc=(rc24, rc28, rc26), rc30=rc30)
    old = rows_of(pack)
    held_rows = [json.loads(ln) for ln in read(held).decode("utf-8").split("\n") if ln.strip()]
    STATE["old"], STATE["held_rows"] = old, held_rows
    p = os.path.join(d, "e24", "run1")
    STATE["P"] = dict(rows=rows_of(os.path.join(p, "pack-moved.json")), trail=L.read_jsonl(os.path.join(p, "trail.jsonl")), moves=L.read_jsonl(os.path.join(p, "MOVES.jsonl")))
    k = os.path.join(d, "e28", "run1", "ky1-run")
    STATE["K"] = dict(rows=[L.to_six(r) for r in rows_of(os.path.join(k, "pack-out.json"))], trail=L.read_jsonl(os.path.join(k, "trail.jsonl")))
    w = os.path.join(d, "e26", "run1", "sec-W-run")
    STATE["W"] = dict(rows=[L.to_six(r) for r in rows_of(os.path.join(w, "pack-out.json"))], trail=L.read_jsonl(os.path.join(w, "trail.jsonl")))
    STATE["P2"] = build_p2(d, pack)


def build_p2(d, pack):
    """Section P over the CURRENT chain: the names run's combined table and the lines of LX1's part (--lx1, ids from R3474) translated together over the pack copy, then the five moves of the names part
    (the way KR1's section script made it). The table tool is loaded and used, never edited."""
    tg = load(TABLE_GEN, "table_gen_under_s6_test")
    out = os.path.join(d, "p2")
    os.makedirs(out)
    comb = os.path.join(out, "COMBINED.txt")
    with open(os.path.join(d, "e24", "COMBINED-TABLE.txt"), encoding="utf-8") as a, open(os.path.join(d, "e30", "TABLE.txt"), encoding="utf-8") as b, open(comb, "w", encoding="utf-8", newline="\n") as w:
        w.write(a.read() + "\n" + b.read())
    paths = os.path.join(evidence_dir("AWIG-REFOUND-C1-"), "commands", "q4-paths.tsv")
    _t, _tr, doc_out = tg.run_scratch(pack, comb, paths, os.path.join(out, "run"))
    rows_out = tg.all_rows(doc_out)
    moves = tg.n1_moves(rows_out)
    doc_moved = tg.n1_apply_moves(doc_out, moves)
    recs = tg.n1_move_records(rows_out, tg.all_rows(doc_moved), moves)
    return dict(rows=tg.all_rows(doc_moved), trail=L.read_jsonl(os.path.join(out, "run", "trail.jsonl")),
                moves=[json.loads(ln) for ln in tg.move_records_bytes(recs).decode("utf-8").split("\n") if ln.strip()])


def run_P(mod=None):
    mod = mod or L
    s = STATE["P"]
    return mod.run_section("P", s["rows"], s["trail"], s["moves"], STATE["old"], 511746)


def run_P2(mod=None):
    mod = mod or L
    s = STATE["P2"]
    return mod.run_section("P", s["rows"], s["trail"], s["moves"], STATE["old"], 511746)


def run_K(mod=None):
    mod = mod or L
    s = STATE["K"]
    return mod.run_section("K", s["rows"], s["trail"], None, None, 0, what_if=True)


def run_W(mod=None):
    mod = mod or L
    s = STATE["W"]
    return mod.run_section("W", s["rows"], s["trail"], None, None, 0, what_if=True)


def cached(name, fn):
    if name not in STATE:
        STATE[name] = fn()
    return STATE[name]


# ---- crafted rows --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def org(n, lines=None, olds=None):
    """An origin list for n crafted rows: every row a pack row at its own position unless olds says None, a line only where lines says."""
    lines = lines or {}
    return [{"out": i + 1, "old": (olds[i] if olds is not None else i + 1), "line": lines.get(i), "changed": []} for i in range(n)]


def R(actor, action, obj=None, target=None, rule=None, payload=None):
    r = {"actor": actor, "action": action}
    if obj is not None:
        r["object"] = obj
    if target is not None:
        r["target"] = target
    if rule is not None:
        r["rule_cited"] = rule
    if payload is not None:
        r["payload"] = payload
    return r


def small(rows, lines=None, olds=None, old_rows=None, parts=(), mod=None):
    mod = mod or L
    return mod.lift_rows(rows, org(len(rows), lines, olds), parts, old_rows)


def finish(lifted, mod=None):
    """names (the unborn ones given a labelled what-if after the last row), details to text, lines, for the crafted tests."""
    mod = mod or L
    table, unborn = mod.build_names(lifted.rows)
    if unborn:
        table = table.supplemented(mod.whatif_after(lifted.rows, unborn))
    fin = mod.finalize(lifted.rows, table)
    lines, bad = mod.encode_all(fin, table)
    return table, unborn, fin, lines, bad


def piece(line, k):
    return line.split("\t")[0].split(" ")[k]


BASE = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "cls", rule="u"), R("u", "CREATE-OP", "op:x", rule="u")]


class TestT0Static(unittest.TestCase):
    def test_the_tool_and_this_module_carry_the_header_no_working_word_and_the_tool_no_planning_path(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertIsNone(re.search(r"gov[-_]?os", src, re.I))
        self.assertNotIn("planning/", src)
        self.assertNotIn(RETIRED, src)
        tst = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertTrue(tst.startswith("# Awig OS provenance"))
        self.assertIsNone(re.search(r"gov[-_]?os", tst, re.I))
        self.assertNotIn(RETIRED, tst)

    def test_the_tool_imports_only_the_standard_names_and_opens_a_file_in_three_functions_only(self):
        tree = ast.parse(read(TOOL).decode("utf-8"))
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom):
                mods.add((n.module or "").split(".")[0])
        self.assertEqual(mods, {"argparse", "collections", "copy", "hashlib", "importlib", "json", "os", "re", "sys"})
        openers = set()
        for fn in ast.walk(tree):
            if isinstance(fn, ast.FunctionDef):
                for n in ast.walk(fn):
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "open":
                        openers.add(fn.name)
        self.assertEqual(openers, {"read_jsonl", "_read_rows", "main"})

    def test_the_constants_are_the_rulings(self):
        self.assertEqual(L.STAND_IN_TIME, "2026-01-01T00:00:00+00:00")
        self.assertEqual((L.NEST, L.ADJ, L.OVER), ("NS", "AD", "IN"))
        self.assertEqual(L.DETAIL_JOIN, "-")
        self.assertEqual(L.LITERAL_WORD_VALUES, "hold")
        self.assertTrue(L.UNTOLD_FIELD_FOLD)
        self.assertEqual(L.RESPELL["human user"], "human-user")
        self.assertEqual(L.BOOTSTRAP, tuple(BOOTSTRAP))
        self.assertEqual(L.INTERIM_ACTS, ("found-name", "found-blob", "declare-input", "declare-check", "parameter"))

    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5_held(), HELD_MD5)
        self.assertEqual(STATE["rc"], (2, 3, 3), "the three flag sets exit as the unedited chain exits (the names set is N1's known red)")


class TestUMembers(unittest.TestCase):
    def test_a_membership_link_is_nested_with_the_member_as_the_object(self):
        rows = BASE + [R("u", "CREATE-RELATIONSHIP", "op:x", "cls", "u", {"geometry": "IN"})]
        res = small(rows, {3: "R100"})
        link = res.rows[3]
        self.assertEqual((link["object"], link["target"]), ("op:x", lf.Detailed("cls", "NS")))
        self.assertNotIn("payload", link)
        self.assertEqual(res.meta[3]["tag"], "LINK")
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])
        self.assertEqual(piece(lines[3], 3), table.id_of("cls") + ":NS")

    def test_a_link_written_with_the_container_as_the_object_is_swapped_and_named_from_the_trail(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "pack:p", rule="u"), R("u", "CREATE-INFO", "m1", rule="u"),
                R("u", "CREATE-RELATIONSHIP", "pack:p", "m1", "u", {"geometry": "IN"})]
        res = small(rows, {3: "R1500"})
        link = res.rows[3]
        self.assertEqual((link["object"], link["target"]), ("m1", lf.Detailed("pack:p", "NS")))
        self.assertEqual(res.books["swapped"], [(3, "R1500", "I1 a member of a pack (the pack was written as the object: swapped)")])
        ok, lines, fails = L.check_swaps(rows, res)
        self.assertTrue(ok, lines)
        bad = small(rows, {3: "R1500"})
        bad.rows[3]["object"], bad.rows[3]["target"] = "pack:p", lf.Detailed("m1", "NS")           # the container left as the object
        self.assertFalse(L.check_swaps(rows, bad)[0], "the check must be able to fail")

    def test_a_pack_member_that_is_an_operation_born_later_is_not_born_by_the_link(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "pack:p", rule="u"), R("u", "CREATE-RELATIONSHIP", "pack:p", "AMEND", "u", {"geometry": "IN"}), R("u", "CREATE-OP", "op:AMEND", rule="u")]
        res = small(rows, {2: "R1500"})
        self.assertEqual(res.rows[2]["object"], "op:AMEND", "the bare member is written under the name its birth row carries")
        table, unborn = L.build_names(res.rows)
        self.assertEqual(table.births["op:AMEND"], 4, "the nested link births nothing: the operation is born at its own row")
        fwd = L.forward_uses(res.rows, table)
        self.assertEqual([(i, c, n) for i, c, n, _b in fwd], [(3, "object", "op:AMEND")])

    def test_a_tunnels_sender_and_what_a_tunnel_permits_are_adjacent(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-TUNNEL", "t", rule="u"), R("u", "CREATE-ACTOR", "a1", rule="u"), R("u", "CREATE-INFO", "k", rule="u"),
                R("u", "CREATE-RELATIONSHIP", "a1", "t", "u", {"geometry": "IN"}), R("u", "CREATE-RELATIONSHIP", "t", "k", "u", {"geometry": "IN"})]
        res = small(rows, {4: "R023", 5: "R021"})
        self.assertEqual(res.rows[4]["target"], lf.Detailed("t", "AD"))
        self.assertEqual(res.rows[5]["target"], lf.Detailed("k", "AD"))
        self.assertEqual([x[3] for x in res.books["link-words"]], ["AD", "AD"])
        self.assertEqual(res.books["links-no-rule"], [])

    def test_the_tunnels_target_in_I1s_range_is_adjacent_and_a_pack_member_in_the_same_range_still_nests(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-TUNNEL", "t", rule="u"), R("u", "CREATE-INFO", "z", rule="u"), R("u", "CREATE-INFO", "pack:p", rule="u"), R("u", "CREATE-INFO", "m1", rule="u"),
                R("u", "CREATE-RELATIONSHIP", "t", "z", "u", {"geometry": "IN"}), R("u", "CREATE-RELATIONSHIP", "pack:p", "m1", "u", {"geometry": "IN"})]
        res = small(rows, {5: "R1697", 6: "R1500"})
        self.assertEqual((res.rows[5]["object"], res.rows[5]["target"]), ("t", lf.Detailed("z", "AD")))
        self.assertEqual((res.rows[6]["object"], res.rows[6]["target"]), ("m1", lf.Detailed("pack:p", "NS")), "no other link changes its word")
        self.assertEqual([x[3] for x in res.books["link-words"]], ["AD", "NS"])

    def test_an_order_word_rides_the_target_and_nothing_swaps(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "cnd", rule="u"), R("u", "CREATE-INFO", "out", rule="u"), R("u", "CREATE-RELATIONSHIP", "cnd", "out", "u", {"order": "f2s"})]
        res = small(rows, {3: "R3012"})
        self.assertEqual((res.rows[3]["object"], res.rows[3]["target"]), ("cnd", lf.Detailed("out", "f2s")))
        self.assertEqual(res.books["order"], [(3, "R3012", "f2s")])

    def test_a_link_no_rule_knows_keeps_its_word_and_is_listed(self):
        rows = BASE + [R("u", "CREATE-RELATIONSHIP", "op:x", "cls", "u", {"geometry": "IN"})]
        res = small(rows, {3: "R9999"})
        self.assertEqual(res.rows[3]["target"], lf.Detailed("cls", "IN"))
        self.assertEqual(len(res.books["links-no-rule"]), 1)


class TestUBlobsAndInputs(unittest.TestCase):
    def test_a_blob_keeps_its_text_and_carries_its_hash_and_its_name_ends_at_the_position_id(self):
        text = "a clear scopeable thing"
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        rows = BASE + [R("u", "found-blob", "blob:" + digest[:12], rule="u", payload={"content": text})]
        res = small(rows)
        blob = res.rows[3]
        self.assertEqual(blob["action"], "CREATE-INFO")
        self.assertEqual(blob["object"], lf.Detailed("blob:" + digest[:12], "sha256:" + digest))
        self.assertEqual(blob["payload"], {"content": text})
        self.assertTrue(res.books["blob-hash"][0][3], "the name is the 12 hex of the hash")
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(piece(lines[3], 2), "z.4:sha256:" + digest, "the id is the one-based position of the birth row")
        self.assertNotIn("blob:", lines[3].split("\t")[0])

    def test_an_inputs_landing_is_the_detail_on_the_target_and_the_underscore_is_written_with_a_hyphen(self):
        rows = BASE + [R("u", "CREATE-INFO", "param:p", rule="u"), R("u", "declare-input", "op:x", "param:p", "u", {"lands_in": "occurrence_time"})]
        res = small(rows)
        self.assertEqual(res.rows[4]["action"], "CREATE-RELATIONSHIP")
        self.assertEqual(res.rows[4]["target"], lf.Detailed("param:p", "occurrence-time"))
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])

    def test_a_check_declaration_is_a_relationship_and_keeps_its_handle(self):
        rows = BASE + [R("u", "CREATE-INFO", "check:k", rule="u"), R("u", "declare-check", "op:x", "check:k", "u", {"instance": "chk:op:x:0"})]
        res = small(rows)
        self.assertEqual(res.rows[4]["action"], "CREATE-RELATIONSHIP")
        self.assertEqual(res.rows[4]["payload"], {"instance": "chk:op:x:0"})

    def test_the_kind_of_a_creating_act_becomes_a_class_membership_row_with_the_label_born_once(self):
        old = [R("o", "CREATE-INFO", "pack:a", rule="r", payload={"kind": "category_pack"}), R("o", "CREATE-INFO", "pack:b", rule="r", payload={"kind": "category_pack"})]
        rows = [R("u", "CREATE-INFO", "pack:a", rule="r"), R("u", "CREATE-INFO", "pack:b", rule="r")]
        res0 = small(rows, old_rows=old)
        self.assertEqual([m["tag"] for m in res0.meta], ["PACK", "PACK"])          # KR1 (board :8563 (6)): the constant is emptied, the lift writes no kind row
        keep = L.KINDS_FOR_CREATE_INFO
        L.KINDS_FOR_CREATE_INFO = True          # the lift's own rule, set for this test alone (the constant stays in the tool, empty)
        try:
            res = small(rows, old_rows=old)
        finally:
            L.KINDS_FOR_CREATE_INFO = keep
        self.assertEqual([m["tag"] for m in res.meta], ["PACK", "KIND-LABEL", "KIND-LINK", "PACK", "KIND-LINK"])
        self.assertEqual(res.rows[1], {"actor": "u", "action": "CREATE-INFO", "object": "category_pack", "rule_cited": "r"})
        self.assertEqual(res.rows[2]["target"], lf.Detailed("category_pack", "NS"))
        self.assertEqual(res.rows[2]["rule_cited"], "r", "the row's own creating rule is cited")
        self.assertEqual(res.books["kind-labels"], [("category_pack", 0)])

    def test_a_name_with_a_space_is_respelled_in_the_five_columns_and_never_in_a_payload(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "human user", rule="u", payload={"content": "human user"})]
        res = small(rows)
        self.assertEqual(res.rows[1]["object"], "human-user")
        self.assertEqual(res.rows[1]["payload"], {"content": "human user"})
        self.assertEqual(res.counts["column values respelled (a space in a name)"], 1)

    def test_a_respelling_that_would_join_two_names_is_refused_by_name(self):
        rows = [R("sys", "CREATE-INFO", "human user"), R("sys", "CREATE-INFO", "human-user", rule="x")]
        with self.assertRaises(L.LiftRefused) as c:
            small(rows)
        self.assertEqual(c.exception.name, "respell-collision")


class TestUParameters(unittest.TestCase):
    def host_rows(self):
        return [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "param:a", rule="u", payload={"type": "whole-number"}), R("u", "CREATE-INFO", "param:b", rule="u", payload={"type": "whole-number"}),
                R("u", "CREATE-OP", "op:x", rule="u")]

    def test_the_first_value_of_a_host_takes_the_detail_and_the_rest_are_second_rows_in_order(self):
        rows = self.host_rows() + [R("u", "parameter", "op:x", "param:a", "u", {"value": 5}), R("u", "parameter", "op:x", "param:b", "u", {"value": 7})]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta], ["PACK"] * 4 + ["SECOND"])
        self.assertIsInstance(res.rows[3]["object"], L.PD)
        self.assertEqual(res.rows[3]["object"].extra, (L.Ref("param:a"), "-", "5"))
        second = res.rows[4]
        self.assertTrue(second[L.SECOND_MARK])
        self.assertEqual((second["actor"], second["action"], second["rule_cited"]), ("u", "CREATE-OP", "u"))
        self.assertEqual(second["object"].extra, (L.Ref("param:b"), "-", "7"))
        self.assertNotIn("payload", second)
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])
        self.assertEqual(piece(lines[3], 2), "z.4:%s-5" % table.id_of("param:a"))
        self.assertEqual(piece(lines[4], 2), "z.4:%s-7" % table.id_of("param:b"), "the second row restates the act: the same object id, the second detail")
        self.assertEqual(res.pre_to_post[4], 4, "the folded row is gone: its image is its host")
        self.assertEqual(res.pre_to_post[5], 5)
        self.assertEqual(L.check_lift(rows, res)[0], True)

    def test_a_negative_number_is_written_with_a_minus_sign_in_base62(self):
        rows = self.host_rows() + [R("u", "parameter", "op:x", "param:a", "u", {"value": -62})]
        res = small(rows)
        self.assertEqual(res.rows[3]["object"].extra, (L.Ref("param:a"), "-", "-10"))

    def test_a_value_that_names_a_thing_born_after_the_host_is_a_second_row_where_the_parameter_stood(self):
        rows = self.host_rows() + [R("u", "found-blob", "blob:t", rule="u", payload={"content": "t"}), R("u", "parameter", "op:x", "param:a", "u", {"value": "blob:t"})]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][3:], ["PACK", "BLOB", "SECOND"])
        table, unborn, fin, lines, bad = finish(res)
        raw, _u = L.build_names(res.rows)
        self.assertEqual(L.forward_uses(res.rows, raw), [], "no name is used before its birth")
        self.assertEqual(piece(lines[5], 2), "z.4:%s-%s" % (table.id_of("param:a"), table.id_of("blob:t")))

    def test_a_value_born_after_the_parameter_itself_is_held_and_listed(self):
        rows = self.host_rows() + [R("u", "parameter", "op:x", "param:a", "u", {"value": "op:later"}), R("u", "CREATE-OP", "op:later", rule="u")]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][4:], ["HELD-PARAM", "PACK"])
        self.assertIn("born at or after this row", res.books["held-param"][0][1])
        self.assertEqual(res.rows[4]["payload"], {"value": "op:later"}, "a held row stays an interim row with its value")

    def test_a_word_with_no_birth_row_is_held_and_a_time_source_is_held(self):
        rows = self.host_rows() + [R("u", "parameter", "op:x", "param:a", "u", {"value": "improvise"}), R("u", "parameter", "op:x", "param:time_source", "u", {"value": "w"})]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][4:], ["HELD-PARAM", "HELD-PARAM"])
        reasons = [w for _i, w in res.books["held-param"]]
        self.assertEqual(reasons[0], "a word with no birth row")
        self.assertIn("a time field carries no detail", reasons[1])

    def test_a_value_with_no_host_is_held(self):
        rows = self.host_rows() + [R("u", "parameter", "op:none", "param:a", "u", {"value": 1})]
        self.assertEqual(small(rows).meta[4]["tag"], "HELD-PARAM")

    def test_a_row_that_already_carries_a_detail_takes_no_second_one(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "param:a", rule="u"), R("u", "CREATE-INFO", "cls", rule="u"), R("u", "CREATE-OP", "op:x", rule="u"),
                R("u", "declare-input", "op:x", "param:in", "u", {"lands_in": "content"}), R("u", "parameter", "op:x", "param:a", "u", {"value": 2, "on": "param:in"})]
        rows.insert(4, R("u", "CREATE-INFO", "param:in", rule="u"))
        res = small(rows)
        host = res.rows[5]
        self.assertEqual(host["target"], lf.Detailed("param:in", "content"))
        second = res.rows[6]
        self.assertEqual(res.meta[6]["tag"], "SECOND")
        self.assertEqual((second["object"], second["target"].extra if isinstance(second["target"], L.PD) else None), ("op:x", (L.Ref("param:a"), "-", "2")), "the input is in the target: the detail goes there")
        self.assertTrue(all(L.n_details(r) <= 1 for r in res.rows))

    def test_a_value_on_a_member_of_a_swapped_link_goes_to_the_object_field_the_member_now_holds(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "pack:p", rule="u"), R("u", "CREATE-INFO", "m1", rule="u"), R("u", "CREATE-INFO", "param:lv", rule="u", payload={"type": "whole-number"}),
                R("u", "CREATE-RELATIONSHIP", "pack:p", "m1", "u", {"geometry": "IN"}), R("u", "parameter", "pack:p", "param:lv", "u", {"value": 12, "on": "m1"})]
        res = small(rows, {4: "R1500"})
        self.assertEqual(res.meta[5]["tag"], "SECOND")
        second = res.rows[5]
        self.assertEqual((second["action"], plain_of(second["object"]), plain_of(second["target"])), ("CREATE-RELATIONSHIP", "m1", "pack:p"))
        self.assertIsInstance(second["object"], L.PD)
        self.assertNotIsInstance(second["target"], lf.Detailed, "one detail to a row")

    def test_a_told_field_written_before_a_swap_follows_the_member(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "attestation", "engine", rule="u"), R("u", "CREATE-INFO", "f1", rule="u"), R("u", "CREATE-INFO", "param:m", rule="u", payload={"type": "hash"}),
                R("u", "CREATE-RELATIONSHIP", "engine", "f1", "u", {"geometry": "IN"}), R("u", "parameter", "engine", "param:m", "u", {"value": "sha256:ab", "on": "f1", "field": "target"})]
        res = small(rows, {4: "R3205"}, parts=(L.SECTION_PARTS["K"]))
        second = res.rows[5]
        self.assertEqual(res.meta[5]["tag"], "SECOND")
        self.assertIsInstance(second["object"], L.PD)
        self.assertEqual(plain_of(second["object"]), "f1", "the file is the object now and the hash sits on it")

    def test_an_untold_field_is_held_when_the_strict_reading_is_on(self):
        rows = self.host_rows() + [R("u", "parameter", "op:x", "param:a", "u", {"value": 1})]
        keep = L.UNTOLD_FIELD_FOLD
        L.UNTOLD_FIELD_FOLD = False
        try:
            self.assertEqual(small(rows).meta[4]["tag"], "HELD-PARAM")
        finally:
            L.UNTOLD_FIELD_FOLD = keep

    def test_a_word_is_written_as_text_only_when_the_policy_says_write(self):
        rows = self.host_rows() + [R("u", "parameter", "op:x", "param:a", "u", {"value": "improvise"})]
        keep = L.LITERAL_WORD_VALUES
        L.LITERAL_WORD_VALUES = "write"
        try:
            res = small(rows)
            self.assertEqual(res.rows[3]["object"].extra, (L.Ref("param:a"), "-", "improvise"))
        finally:
            L.LITERAL_WORD_VALUES = keep

    def test_the_untold_outcome_row_takes_the_value_in_its_action_and_a_check_in_its_target(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "param:t", rule="u"), R("u", "CREATE-INFO", "verdict:refuse", rule="u"), R("u", "CREATE-INFO", "ROOT", rule="u"),
                R("any", "verdict:refuse", None, None, "r", {"instance": "out:r"}), R("u", "parameter", "out:r", "param:t", "u", {"value": "ROOT"})]
        res = small(rows)
        self.assertEqual(res.rows[4]["action"].__class__, L.PD)
        self.assertEqual(res.rows[4]["action"].extra, (L.Ref("param:t"), "-", L.Ref("ROOT")))
        self.assertEqual(res.rows[4]["payload"], {"instance": "out:r"})


class TestUClosersLink(unittest.TestCase):
    """AWIG-BL1: the link of a closer's explanation (a parameter row `on` the closer's label) takes the closer's NAME ROW as its host and is written as a SECOND ROW of the declaration: the object carries the
    detail (the explanation's name, the join, the blob), the target is the closer's label. Every other row with an `on` and no host stays held with the reason it had."""
    TEXT_A = "the covering record closes when the declared cap is reached"
    TEXT_B = "the covering record closes when the custody ends"

    def blob(self, text):
        return "blob:" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

    def head(self, labels=("label:closers:a",)):
        rows = [R("u", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "DEV-LAW"), R("u", "CREATE-INFO", "param:closers", rule="u", payload={"type": "reference"}),
                R("u", "CREATE-INFO", "param:closers.explanation", rule="u", payload={"type": "reference"})]
        return rows + [R("u", "CREATE-INFO", x, rule="u") for x in labels]

    def closer(self, intake, label, text):
        """The three rows of one closer in the order the table writes them: the name row, the blob birth, the link row."""
        return [R("u", "parameter", intake, "param:closers", "DEV-LAW", {"value": label, "field": "object"}),
                R("u", "found-blob", self.blob(text), rule="DEV-LAW", payload={"content": text}),
                R("u", "parameter", intake, "param:closers.explanation", "DEV-LAW", {"on": label, "value": self.blob(text)})]

    def intake(self, name):
        return R("u", "DECLARE-INTAKE", name, rule="DEV-LAW")

    def candidate(self, rows, on=True):
        """The lift of the rows, then what the driver does next: the held rows leave, the names table is built over the rows that stand, lines are written. -> (lifted, kept rows with meta, table, lines)."""
        keep, L.NAME_ROW_LINKS = L.NAME_ROW_LINKS, on
        try:
            res = small(rows)
        finally:
            L.NAME_ROW_LINKS = keep
        kept = [(r, m) for r, m in zip(res.rows, res.meta) if m["tag"] != "HELD-PARAM"]
        table, unborn = L.build_names([r for r, _m in kept])
        table = table.supplemented(L.whatif_after([r for r, _m in kept], unborn)) if unborn else table
        lines, bad = L.encode_all(L.finalize([r for r, _m in kept], table), table)
        self.assertEqual(bad, [])
        return res, kept, table, lines

    def test_the_link_of_a_closers_explanation_is_a_second_row_naming_the_closer(self):
        rows = self.head() + [self.intake("intake:x")] + self.closer("intake:x", "label:closers:a", self.TEXT_A)
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta], ["PACK"] * 6 + ["BLOB", "SECOND"])
        self.assertEqual(res.books["held-param"], [])
        host = res.rows[5]
        self.assertEqual(host["object"].extra, (L.Ref("param:closers"), "-", L.Ref("label:closers:a")), "the name row folded onto the declaration")
        link = res.rows[7]
        self.assertTrue(link[L.SECOND_MARK])
        self.assertEqual((link["actor"], link["action"], link["rule_cited"]), ("u", "DECLARE-INTAKE", "DEV-LAW"), "the second row restates the declaration's act")
        self.assertEqual((link["object"].value, link["object"].extra), ("intake:x", (L.Ref("param:closers.explanation"), "-", L.Ref(self.blob(self.TEXT_A)))))
        self.assertEqual(link["target"], "label:closers:a", "the target is the closer's label")
        self.assertNotIn("payload", link)
        self.assertEqual(res.books["second"][0][2], "object")
        self.assertTrue(res.books["second"][0][3].startswith("on a name row"))
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])
        self.assertEqual(piece(lines[7], 2), "z.6:%s-%s" % (table.id_of("param:closers.explanation"), table.id_of(self.blob(self.TEXT_A))))
        self.assertEqual(piece(lines[7], 3), table.id_of("label:closers:a"))
        self.assertEqual(L.check_lift(rows, res)[0], True)
        self.assertTrue(all(L.n_details(r) <= 1 for r in res.rows))
        raw, _u = L.build_names(res.rows)
        self.assertEqual([x for x in L.forward_uses(res.rows, raw) if x[2] == self.blob(self.TEXT_A)], [], "the blob is born before the row that names it")

    def test_the_second_closer_of_an_intake_has_its_own_name_row_and_its_own_link_row_in_order(self):
        rows = self.head(("label:closers:a", "label:closers:b")) + [self.intake("intake:x")] + self.closer("intake:x", "label:closers:a", self.TEXT_A) + self.closer("intake:x", "label:closers:b", self.TEXT_B)
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][6:], ["PACK", "BLOB", "SECOND", "SECOND", "BLOB", "SECOND"])
        self.assertEqual(res.books["held-param"], [])
        link_a, name_b, link_b = res.rows[8], res.rows[9], res.rows[11]
        self.assertEqual(name_b["object"].extra, (L.Ref("param:closers"), "-", L.Ref("label:closers:b")))
        self.assertEqual((link_a["target"], link_b["target"]), ("label:closers:a", "label:closers:b"))
        self.assertEqual(link_b["object"].extra[2], L.Ref(self.blob(self.TEXT_B)))
        self.assertEqual(L.check_lift(rows, res)[0], True)

    def test_two_intakes_that_share_a_closer_label_and_a_sentence_have_two_second_rows_and_one_blob(self):
        rows = (self.head() + [self.intake("intake:x")] + self.closer("intake:x", "label:closers:a", self.TEXT_A)
                + [self.intake("intake:y")] + self.closer("intake:y", "label:closers:a", self.TEXT_A))
        res = small(rows)
        links = [r for r in res.rows if r.get(L.SECOND_MARK) and r.get("target") == "label:closers:a"]
        self.assertEqual([r["object"].value for r in links], ["intake:x", "intake:y"], "the pair (intake, closer) is the carrier: the objects differ")
        self.assertEqual(len(set(r["object"].extra for r in links)), 1, "the same explanation and the same blob in both details")
        self.assertEqual(sum(1 for m in res.meta if m["tag"] == "BLOB"), 1, "one sentence is one blob, born once")
        self.assertEqual(len(res.books["already-there"]), 1)
        self.assertEqual(res.books["held-param"], [])
        self.assertEqual(L.check_lift(rows, res)[0], True)

    def test_a_link_on_a_label_with_no_name_row_of_that_object_stays_held_with_its_reason(self):
        rows = self.head(("label:closers:a", "label:closers:c")) + [self.intake("intake:x")] + self.closer("intake:x", "label:closers:a", self.TEXT_A)
        rows += [R("u", "parameter", "intake:x", "param:closers.explanation", "DEV-LAW", {"on": "label:closers:c", "value": self.blob(self.TEXT_A)})]
        res = small(rows)
        self.assertEqual(res.meta[-1]["tag"], "HELD-PARAM")
        self.assertEqual(res.books["held-param"][-1][1], "on label:closers:c with no declaration or link row of that object")
        self.assertEqual(res.rows[-1]["payload"], {"on": "label:closers:c", "value": self.blob(self.TEXT_A)}, "a held row stays an interim row, byte for byte")

    def test_a_name_row_of_another_intake_is_no_host(self):
        rows = self.head() + [self.intake("intake:x"), self.intake("intake:y")] + self.closer("intake:x", "label:closers:a", self.TEXT_A)
        rows += [R("u", "parameter", "intake:y", "param:closers.explanation", "DEV-LAW", {"on": "label:closers:a", "value": self.blob(self.TEXT_A)})]
        res = small(rows)
        self.assertEqual(res.meta[-1]["tag"], "HELD-PARAM")
        self.assertIn("with no declaration or link row of that object", res.books["held-param"][-1][1])

    def test_a_link_whose_name_row_is_itself_held_stays_held(self):
        rows = self.head(()) + [self.intake("intake:x")] + self.closer("intake:x", "label:closers:unborn", self.TEXT_A)
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][5:], ["HELD-PARAM", "BLOB", "HELD-PARAM"])
        self.assertEqual(res.books["held-param"][0][1], "a word with no birth row", "the name row is held first")
        self.assertEqual(res.books["held-param"][1][1], "on label:closers:unborn with no declaration or link row of that object")

    def test_the_default_family_of_on_rows_is_written_by_the_defaults_class_and_an_on_row_of_another_family_with_no_host_stays_held(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "param:default", rule="u", payload={"type": "reference"}), R("u", "CREATE-INFO", "param:other", rule="u", payload={"type": "reference"}),
                R("u", "CREATE-INFO", "param:holder", rule="u"), R("u", "CREATE-OP", "op:x", rule="u"), R("u", "parameter", "op:x", "param:default", "u", {"on": "param:holder", "value": "u"})]
        res = small(rows)
        self.assertEqual(res.meta[-1]["tag"], "SECOND", "AWIG-BL1 part 2: the default of an input no row declares is a second row of the operation's definition row (AWIG-BL1 part 1 held it)")
        rows[-1] = R("u", "parameter", "op:x", "param:other", "u", {"on": "param:holder", "value": "u"})
        res = small(rows)
        self.assertEqual(res.meta[-1]["tag"], "HELD-PARAM")
        self.assertEqual(res.books["held-param"][0][1], "on param:holder with no declaration or link row of that object")

    def test_with_the_switch_off_the_link_is_held_as_before(self):
        rows = self.head() + [self.intake("intake:x")] + self.closer("intake:x", "label:closers:a", self.TEXT_A)
        res, _kept, _table, _lines = self.candidate(rows, on=False)
        self.assertEqual(res.meta[-1]["tag"], "HELD-PARAM")
        self.assertEqual(res.books["held-param"][0][1], "on label:closers:a with no declaration or link row of that object")
        self.assertEqual(self.candidate(rows)[0].meta[-1]["tag"], "SECOND", "the control: the switch is on")

    def test_the_old_lines_equal_the_new_less_the_second_rows_once_the_ids_are_renumbered(self):
        rows = (self.head(("label:closers:a", "label:closers:b")) + [self.intake("intake:x")] + self.closer("intake:x", "label:closers:a", self.TEXT_A)
                + self.closer("intake:x", "label:closers:b", self.TEXT_B) + [R("u", "CREATE-OP", "op:later", rule="u"), R("u", "CREATE-OP", "op:later2", rule="u")])
        _r0, kept0, table0, old = self.candidate(rows, on=False)
        res, kept1, table1, new = self.candidate(rows)
        inserted = [k for k, (_r, m) in enumerate(kept1) if m["tag"] == "SECOND" and m["how"].startswith("on a name row")]
        self.assertEqual(len(inserted), 2)
        idmap = dict((lf.id_text(table0.births[n]), lf.id_text(table1.births[n])) for n in table0.births if n in table1.births)
        self.assertNotEqual(table0.id_of("op:later"), table1.id_of("op:later"), "the ids are positions: a row born after the inserted rows is renumbered")
        mapped = [re.sub(r"z\.[0-9A-Za-z]+", lambda m: idmap.get(m.group(0), m.group(0)), ln) for ln in old]
        self.assertEqual([ln for k, ln in enumerate(new) if k not in inserted], mapped, "every old line is a new line, in order, once its ids are mapped by the one map")
        self.assertEqual(len(set(idmap.values())), len(idmap), "the map is one to one")


class TestUDefaults(unittest.TestCase):
    """AWIG-BL1 part 2: the default of an operation's input that no row of the operation declares (the old path holds it) is ONE SECOND ROW of the operation's own definition row: the object carries the detail
    (the input's parameter, the join, the value), the target is the field word field-default, the actor, the act and the rule are the definition row's own. The value is a field of the act (the born axis
    word actor, or the parameter of another input) or a name; a number, a truth value, a list, a map or null is not written. The field word and an input with no birth row are born once, before the first row
    that uses them. AWIG-PD1 part 1: this is the ONE form of a default: a default whose input is declared takes it too, and no default is written in the plain form."""

    def head(self, extra=()):
        return [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "actor", rule="u"), R("u", "CREATE-INFO", "param:default", rule="u", payload={"type": "reference"}),
                R("u", "CREATE-INFO", "param:holder", rule="u", payload={"type": "reference"}), R("u", "CREATE-INFO", "param:scope", rule="u", payload={"type": "reference"}),
                R("u", "CREATE-INFO", "label:default:scope:system", rule="u"), R("u", "CREATE-INFO", "param:path", rule="u", payload={"type": "reference"})] + list(extra)

    def op(self, name):
        return R("u", "CREATE-OP", name, rule="u")

    def dflt(self, op, inp, value):
        return R("u", "parameter", op, "param:default", "u", {"on": "param:" + inp, "value": value})

    def candidate(self, rows, on=True):
        """The lift of the rows, then what the driver does next: the held rows leave, the names table is built over the rows that stand, lines are written. -> (lifted, kept rows with meta, table, lines)."""
        keep, L.DEFAULT_ROWS = L.DEFAULT_ROWS, on
        try:
            res = small(rows)
        finally:
            L.DEFAULT_ROWS = keep
        kept = [(r, m) for r, m in zip(res.rows, res.meta) if m["tag"] != "HELD-PARAM"]
        table, unborn = L.build_names([r for r, _m in kept])
        table = table.supplemented(L.whatif_after([r for r, _m in kept], unborn)) if unborn else table
        lines, bad = L.encode_all(L.finalize([r for r, _m in kept], table), table)
        self.assertEqual(bad, [])
        return res, kept, table, lines

    def test_the_default_of_an_input_no_row_declares_is_a_second_row_of_the_definition_row(self):
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "scope", "label:default:scope:system")]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta], ["PACK"] * 7 + ["PACK", "NAME", "SECOND"])
        self.assertEqual(res.books["held-param"], [])
        born, second = res.rows[8], res.rows[9]
        self.assertEqual((born["actor"], born["action"], born["object"], born["rule_cited"]), ("u", "CREATE-INFO", "field-default", "u"), "the field word is born before its first use, by the definition row's actor and rule")
        self.assertNotIn("payload", born)
        self.assertTrue(second[L.SECOND_MARK])
        self.assertEqual((second["actor"], second["action"], second["rule_cited"]), ("u", "CREATE-OP", "u"), "the second row restates the definition row's act")
        self.assertEqual((second["object"].value, second["object"].extra), ("op:x", (L.Ref("param:scope"), "-", L.Ref("label:default:scope:system"))))
        self.assertEqual(second["target"], "field-default")
        self.assertNotIn("payload", second)
        self.assertEqual(res.books["second"][0][2], "object")
        self.assertTrue(res.books["second"][0][3].startswith("default of an input"))
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])
        self.assertEqual(piece(lines[9], 2), "%s:%s-%s" % (table.id_of("op:x"), table.id_of("param:scope"), table.id_of("label:default:scope:system")))
        self.assertEqual(piece(lines[9], 3), table.id_of("field-default"))
        self.assertLess(table.births["field-default"], table.births["op:x"] + 3, "the field word is born before the second row that names it")
        self.assertEqual(L.check_lift(rows, res)[0], True)
        raw, _u = L.build_names(res.rows)
        self.assertEqual(L.forward_uses(res.rows, raw), [], "no name is used before its birth")

    def test_a_default_that_is_a_field_of_the_act_reads_the_born_axis_word_or_the_parameter_of_another_input(self):
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "holder", "$actor"), self.dflt("op:x", "scope", "$path")]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][7:], ["PACK", "NAME", "SECOND", "SECOND"])
        self.assertEqual(res.rows[9]["object"].extra, (L.Ref("param:holder"), "-", L.Ref("actor")), "'$actor' is the act's own actor: the born axis word")
        self.assertEqual(res.rows[10]["object"].extra, (L.Ref("param:scope"), "-", L.Ref("param:path")), "'$path' is the value of the input path: its parameter")
        self.assertEqual([r["target"] for r in res.rows[9:]], ["field-default"] * 2)
        self.assertEqual(sum(1 for r in res.rows if r.get("object") == "field-default"), 1, "the field word is born once for two defaults")
        self.assertEqual(res.books["held-param"], [])

    def test_a_field_of_the_act_that_names_a_word_with_no_birth_row_is_held_with_its_reason(self):
        rows = [r for r in self.head() if r.get("object") not in ("actor", "param:path")] + [self.op("op:x"), self.dflt("op:x", "holder", "$actor"), self.dflt("op:x", "scope", "$path")]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][5:], ["PACK", "HELD-PARAM", "HELD-PARAM"])
        self.assertEqual([w for _i, w in res.books["held-param"]], ["the default reads $actor and that word has no birth row", "the default reads $path and that word has no birth row"])

    def test_two_operations_that_give_one_input_one_value_have_two_rows_one_for_each(self):
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "scope", "label:default:scope:system"), self.op("op:y"), self.dflt("op:y", "scope", "label:default:scope:system")]
        res = small(rows)
        seconds = [r for r in res.rows if r.get(L.SECOND_MARK)]
        self.assertEqual([r["object"].value for r in seconds], ["op:x", "op:y"], "the operation is the carrier: the objects differ")
        self.assertEqual(len(set(r["object"].extra for r in seconds)), 1, "the same input and the same value in both")
        self.assertEqual(sum(1 for r in res.rows if r.get("object") == "field-default"), 1)
        self.assertEqual(res.books["held-param"], [])
        self.assertEqual(L.check_lift(rows, res)[0], True)

    def test_an_input_with_no_birth_row_is_born_once_before_the_first_row_that_uses_it(self):
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "mode", "label:default:scope:system"), self.op("op:y"), self.dflt("op:y", "mode", "label:default:scope:system")]
        res = small(rows)
        births = [(r["object"], r.get("payload")) for r in res.rows if r.get("action") == "CREATE-INFO" and r.get("object") in ("param:mode", "field-default")]
        self.assertEqual(births, [("field-default", None), ("param:mode", {"type": "reference"})], "each is born once, the field word first; the input is a reference name as the table births one")
        self.assertEqual([m["tag"] for m in res.meta][7:], ["PACK", "NAME", "NAME", "SECOND", "PACK", "SECOND"])
        table, unborn, fin, lines, bad = finish(res)
        self.assertNotIn("param:mode", unborn)
        self.assertNotIn("field-default", unborn)
        raw, _u = L.build_names(res.rows)
        self.assertEqual(L.forward_uses(res.rows, raw), [])
        self.assertEqual(L.check_lift(rows, res)[0], True)

    def test_a_field_word_already_born_in_the_rows_is_not_born_again(self):
        rows = self.head((R("u", "CREATE-INFO", "field-default", rule="u"),)) + [self.op("op:x"), self.dflt("op:x", "scope", "label:default:scope:system")]
        res = small(rows)
        self.assertEqual(sum(1 for r in res.rows if r.get("object") == "field-default"), 1)
        self.assertEqual([m["tag"] for m in res.meta][-2:], ["PACK", "SECOND"])

    def test_an_operation_written_twice_has_each_default_row_on_the_definition_row_it_follows(self):
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "scope", "label:default:scope:system"), self.op("op:x"), self.dflt("op:x", "scope", "label:default:scope:system")]
        res = small(rows)
        seconds = [k for k, m in enumerate(res.meta) if m["tag"] == "SECOND"]
        self.assertEqual([res.meta[k]["host"] for k in seconds], [7, 9], "each follows the definition row it stands after: the nearest before it")
        self.assertEqual(sum(1 for r in res.rows if r.get("object") == "field-default"), 1, "the field word is born once for both")
        self.assertEqual(res.books["held-param"], [])

    def test_a_number_a_truth_value_a_list_a_map_or_null_is_not_written(self):
        for v in (5, True, False, [], {}, None, 0):
            rows = self.head() + [self.op("op:x"), self.dflt("op:x", "scope", v)]
            res = small(rows)
            self.assertEqual(res.meta[-1]["tag"], "HELD-PARAM", repr(v))
            self.assertIn("listed and not written", res.books["held-param"][0][1])
            self.assertEqual(sum(1 for r in res.rows if r.get("object") == "field-default"), 0, "no birth for a row that is not written")

    def test_a_default_of_a_word_with_no_birth_row_is_held_and_the_operation_with_no_definition_row_holds_it(self):
        res = small(self.head() + [self.op("op:x"), self.dflt("op:x", "scope", "improvise")])
        self.assertEqual(res.books["held-param"][0][1], "a word with no birth row")
        res = small(self.head() + [self.op("op:x"), self.dflt("op:none", "scope", "label:default:scope:system")])
        self.assertIn("has no definition row of its operation before it", res.books["held-param"][0][1])

    def declared(self, extra=()):
        """A copy whose input param:in is born and declared by the operation op:x: the case the plain path used to take."""
        return self.head((R("u", "CREATE-INFO", "param:in", rule="u"),)) + [self.op("op:x"), R("u", "declare-input", "op:x", "param:in", "u", {"lands_in": "content"})] + list(extra)

    def test_a_default_whose_input_is_declared_and_whose_value_is_a_name_takes_the_one_form(self):
        rows = self.declared([self.dflt("op:x", "in", "label:default:scope:system")])
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][8:], ["PACK", "DECLARE-INPUT", "NAME", "SECOND"])
        decl, second = res.rows[9], res.rows[11]
        self.assertEqual((L.plain_name(decl["target"]), decl["target"].extra), ("param:in", "content"), "the declaration row of the input keeps its landing detail and gains no default piece")
        self.assertEqual((second["action"], second["target"]), ("CREATE-OP", "field-default"), "AWIG-PD1 part 1: the row of the one form: the operation's definition row, the target the field word")
        self.assertEqual(second["object"].extra, (L.Ref("param:in"), "-", L.Ref("label:default:scope:system")))
        self.assertEqual(res.books["second"][0][3].split(" ")[0], "default", "it is the default path that wrote it")
        self.assertEqual(sum(1 for r in res.rows if r.get("object") == "field-default"), 1, "the field word is born once")
        self.assertEqual(L.check_lift(rows, res)[0], True)

    @staticmethod
    def older_form(res):
        """The rows that carry a default in the plain form (a detail whose parameter is param:default on a target): none may stand. -> the list of (object, input) of those rows."""
        out = []
        for r in res.rows:
            t = r.get("target")
            ex = getattr(t, "extra", None)
            if ex and ex[0] == L.Ref("param:default"):
                out.append((L.plain_name(r.get("object")), str(ex[2:])))
        return out

    def test_no_default_takes_the_older_form_whether_its_input_is_declared_or_not(self):
        for declared in (False, True):
            base = self.declared() if declared else self.head() + [self.op("op:x")]
            rows = base + [self.dflt("op:x", "in" if declared else "scope", "label:default:scope:system"), self.dflt("op:x", "holder", "$actor")]
            res = small(rows)
            self.assertEqual(self.older_form(res), [], "declared=%s" % declared)
            self.assertEqual(sum(1 for r in res.rows if r.get("target") == "field-default"), 2, "declared=%s" % declared)
            self.assertEqual(res.books["held-param"], [], "declared=%s" % declared)

    def test_plant_1_one_default_sent_down_the_older_path_on_a_copy_is_named_by_operation_and_input(self):
        rows = self.declared([self.dflt("op:x", "in", "label:default:scope:system")])
        res = small(rows)
        self.assertEqual(self.older_form(res), [])
        planted = small(rows)
        second = planted.rows[11]
        second["object"] = "op:x"
        second["target"] = L.PD("param:in", [L.Ref("param:default"), "-", L.Ref("label:default:scope:system")])
        found = self.older_form(planted)
        self.assertEqual(len(found), 1, "the one-form check reds on the planted row")
        self.assertEqual(found[0][0], "op:x", "it names the operation")
        self.assertIn("label:default:scope:system", found[0][1])

    def test_a_default_the_one_form_cannot_write_is_held_never_written_in_the_older_form(self):
        res = small(self.head((R("u", "CREATE-INFO", "param:in", rule="u"),)) + [R("u", "declare-input", "op:x", "param:in", "u", {"lands_in": "content"}), self.dflt("op:x", "in", "label:default:scope:system")])
        self.assertEqual(res.meta[-1]["tag"], "HELD-PARAM")
        self.assertIn("has no definition row of its operation before it", res.books["held-param"][0][1])
        self.assertEqual(self.older_form(res), [])
        res = small(self.declared([self.dflt("op:x", "in", "improvise")]))
        self.assertEqual(res.books["held-param"][0][1], "a word with no birth row")
        self.assertEqual(self.older_form(res), [])

    def test_the_default_of_a_declared_input_moves_no_other_row_of_the_input(self):
        later = R("u", "parameter", "op:x", "param:in", "u", {"value": "label:default:scope:system", "on": "param:in"})
        before = small(self.declared([later]))
        after = small(self.declared([self.dflt("op:x", "in", "label:default:scope:system"), later]))
        dropped = [(r, m) for r, m in zip(after.rows, after.meta) if not (m["tag"] == "SECOND" and r["target"] == "field-default") and not (m["tag"] == "NAME" and r.get("object") == "field-default")]
        self.assertEqual([r for r, _m in dropped], before.rows, "with the default row's second row and the field word's birth taken out, every row is the row of the copy without the default")

    def test_a_declared_input_whose_default_is_a_field_of_the_act_is_written_as_the_second_row(self):
        rows = self.head((R("u", "CREATE-INFO", "param:in", rule="u"),)) + [self.op("op:x"), R("u", "declare-input", "op:x", "param:in", "u", {"lands_in": "content"}), self.dflt("op:x", "in", "$actor")]
        res = small(rows)
        self.assertEqual([m["tag"] for m in res.meta][8:], ["PACK", "DECLARE-INPUT", "NAME", "SECOND"])
        self.assertEqual(res.rows[-1]["object"].extra, (L.Ref("param:in"), "-", L.Ref("actor")))
        self.assertEqual(res.rows[-1]["target"], "field-default")

    def test_a_second_row_does_not_change_which_later_row_folds_onto_the_definition_row(self):
        later = R("u", "parameter", "op:x", "param:scope", "u", {"value": "label:default:scope:system"})
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "holder", "$actor"), later]
        res = small(rows)
        self.assertIsInstance(res.rows[7]["object"], L.PD, "the next parameter row of the operation still FOLDS onto its definition row")
        self.assertEqual(res.rows[7]["object"].extra, (L.Ref("param:scope"), "-", L.Ref("label:default:scope:system")))
        self.assertEqual([m["tag"] for m in res.meta][7:], ["PACK", "NAME", "SECOND"])

    def test_with_the_switch_off_the_default_is_held_as_before(self):
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "scope", "label:default:scope:system")]
        res, _kept, _table, _lines = self.candidate(rows, on=False)
        self.assertEqual(res.meta[-1]["tag"], "HELD-PARAM")
        self.assertEqual(res.books["held-param"][0][1], "on param:scope with no declaration or link row of that object")
        self.assertEqual(self.candidate(rows)[0].meta[-1]["tag"], "SECOND", "the control: the switch is on")

    def test_the_old_lines_equal_the_new_less_the_inserted_rows_once_the_ids_are_renumbered(self):
        rows = self.head() + [self.op("op:x"), self.dflt("op:x", "holder", "$actor"), self.dflt("op:x", "mode", "label:default:scope:system"), R("u", "CREATE-OP", "op:later", rule="u")]
        _r0, kept0, table0, old = self.candidate(rows, on=False)
        res, kept1, table1, new = self.candidate(rows)
        inserted = [k for k, (_r, m) in enumerate(kept1) if m["tag"] == "SECOND" or (m["tag"] == "NAME" and m.get("born_for") is not None)]
        self.assertEqual(len(inserted), 4, "two second rows and two births (the field word, the input mode)")
        idmap = dict((lf.id_text(table0.births[n]), lf.id_text(table1.births[n])) for n in table0.births if n in table1.births)
        self.assertNotEqual(table0.id_of("op:later"), table1.id_of("op:later"), "the ids are positions: a row born after the inserted rows is renumbered")
        mapped = [re.sub(r"z\.[0-9A-Za-z]+", lambda m: idmap.get(m.group(0), m.group(0)), ln) for ln in old]
        self.assertEqual([ln for k, ln in enumerate(new) if k not in inserted], mapped, "every old line is a new line, in order, once its ids are mapped by the one map")
        self.assertEqual(len(set(idmap.values())), len(idmap), "the map is one to one")


def plain_of(v):
    return L.plain_name(v)


class TestURefusedAndHash(unittest.TestCase):
    def test_the_refusal_word_joins_the_founded_kind_to_the_actions_tag(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "refused", rule="u"), R("u", "CREATE-INFO", "d", "u", "u", {"refused": "refused"})]
        res = small(rows)
        self.assertEqual(res.rows[2]["action"], lf.Kind("refused", "CREATE-INFO"))
        self.assertNotIn("payload", res.rows[2])
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])
        self.assertEqual(piece(lines[2], 1), "%s-%s" % (table.id_of("refused"), table.id_of("CREATE-INFO")))

    def test_a_hash_rides_the_object_and_rides_the_action_where_the_object_is_empty(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "attestation", "engine", rule="u", payload={"hash": "sha256:00ff"}), R("u", "dual-audit-record", None, None, "u", {"hash": "4d8f", "ref_seq": 2})]
        res = small(rows)
        self.assertEqual(res.rows[1]["object"], lf.Detailed("engine", "sha256:00ff"))
        self.assertEqual(res.rows[2]["action"], lf.Detailed("dual-audit-record", "4d8f"))
        self.assertEqual(res.rows[2]["payload"], {"ref_seq": 2})
        self.assertEqual(sorted(x[1] for x in res.books["hash"]), ["action", "object"])


class TestUSide(unittest.TestCase):
    """SD1: the interim word side (T4B's input side, LX1's output side) is the one detail on the object field, the geometry word the one detail on the target; LX1's range is a part."""

    def side_rows(self, side, geometry="IN"):
        return BASE + [R("u", "CREATE-RELATIONSHIP", "op:x", "cls", "u", {"geometry": geometry, "side": side})]

    def test_a_side_word_is_the_detail_on_the_object_beside_the_geometry_word_on_the_target_in_T4Bs_range(self):
        res = small(self.side_rows("input"), {3: "R1250"})
        link = res.rows[3]
        self.assertEqual((link["object"], link["target"]), (lf.Detailed("op:x", "input"), lf.Detailed("cls", "NS")))
        self.assertNotIn("payload", link)
        self.assertEqual(res.meta[3]["tag"], "LINK")
        self.assertEqual(res.books["side"], [(3, "R1250", "input")])
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])
        self.assertEqual((piece(lines[3], 2), piece(lines[3], 3)), (table.id_of("op:x") + ":input", table.id_of("cls") + ":NS"))
        self.assertEqual(L.check_lift(self.side_rows("input"), res)[0], True)
        self.assertTrue(L.side_row(res.rows[3]))

    def test_the_output_side_in_LX1s_range_lifts_to_NS_with_the_member_as_the_object(self):
        res = small(self.side_rows("output"), {3: "R3500"}, parts=L.SECTION_PARTS["P"])
        link = res.rows[3]
        self.assertEqual((link["object"], link["target"]), (lf.Detailed("op:x", "output"), lf.Detailed("cls", "NS")))
        self.assertEqual(res.books["link-words"][0][5], "LX1 membership, scope, tier, role or class (the member is the object)")
        self.assertEqual(L.check_lift(self.side_rows("output"), res)[0], True)

    def test_a_kind_link_in_LX1s_range_has_no_side_and_lifts_to_NS_with_the_member_as_the_object(self):
        rows = BASE + [R("u", "CREATE-RELATIONSHIP", "op:x", "cls", "u", {"geometry": "IN"})]
        res = small(rows, {3: "R3580"}, parts=L.SECTION_PARTS["P"])
        self.assertEqual((res.rows[3]["object"], res.rows[3]["target"]), ("op:x", lf.Detailed("cls", "NS")))
        self.assertEqual(res.books["side"], [])

    def test_without_the_table_entry_the_range_is_no_part_and_the_word_stays_IN(self):
        rows = BASE + [R("u", "CREATE-RELATIONSHIP", "op:x", "cls", "u", {"geometry": "IN"})]
        res = small(rows, {3: "R3580"}, parts=())
        self.assertEqual(res.rows[3]["target"], lf.Detailed("cls", "IN"))
        self.assertEqual(len(res.books["links-no-rule"]), 1)

    def test_the_parts_of_section_P_do_not_overlap_and_N1_ends_before_LX1_begins(self):
        parts = L.SECTION_PARTS["P"]
        self.assertEqual([L.part_of(x, parts) for x in ("R3022", "R3300", "R3473", "R3474", "R3572", "R3573", "R3878", "R4301", "R4302")], ["N1", "N1", "N1", "LX1", "LX1", "LX1", "LX1", "LX1", None])          # KL1 part 2b: LX1 ends 423 lines later (class:blob's three lines and the 420 blob links)
        self.assertEqual([L.part_of(x, parts) for x in ("R1214", "R1371", "R1213", "R1372")], ["T4B", "T4B", "T6B", "O1"])
        self.assertEqual(L.SECTION_PARTS["L"], ((3474, 4301, "LX1"),))
        ends = sorted((a, b) for a, b, _n in L.CHAIN_PARTS + parts)
        self.assertTrue(all(ends[i][1] < ends[i + 1][0] for i in range(len(ends) - 1)))

    def test_a_side_word_that_is_not_input_or_output_stays_in_the_payload_is_listed_and_reds_the_lift_check(self):
        rows = self.side_rows("both")
        res = small(rows, {3: "R1250"})
        self.assertEqual(res.rows[3]["payload"], {"side": "both"})
        self.assertEqual(res.books["side-unknown"], [(3, "R1250", "both")])
        self.assertFalse(L.check_lift(rows, res)[0])

    def test_the_one_row_that_carries_two_details_is_the_side_row_and_only_it(self):
        rows = self.side_rows("input") + [R("u", "CREATE-INFO", "param:a", rule="u"), R("u", "parameter", "op:x", "param:a", "u", {"value": 5, "on": "cls"})]
        res = small(rows, {3: "R1250"})
        self.assertEqual([L.n_details(r) for r in res.rows[3:5]], [2, 0])
        self.assertTrue(all(L.n_details(r) <= 1 for k, r in enumerate(res.rows) if not L.side_row(r)))
        self.assertEqual(L.check_lift(rows, res)[0], True)
        bad = small(rows, {3: "R1250"})
        bad.rows[0]["object"] = lf.Detailed("u", "x")
        bad.rows[0]["target"] = lf.Detailed("u", "y")
        self.assertFalse(L.check_lift(rows, bad)[0], "a second two-detail row that is not a side row reds")

    def test_a_parameter_on_a_side_row_is_a_second_row_restating_the_link(self):
        rows = self.side_rows("input") + [R("u", "CREATE-INFO", "param:a", rule="u"), R("u", "parameter", "op:x", "param:a", "u", {"value": 5, "on": "cls"})]
        res = small(rows, {3: "R1250"})
        second = [r for k, r in enumerate(res.rows) if res.meta[k]["tag"] == "SECOND"]
        self.assertEqual(len(second), 1)
        self.assertEqual(second[0]["object"], "op:x")
        self.assertIsInstance(second[0]["target"], L.PD)

    def test_the_interim_words_left_are_counted_by_the_range_of_the_line_that_wrote_them(self):
        rows = self.side_rows("input") + [R("u", "parameter", "op:none", "param:a", "u", {"value": 1})]
        res = L.run_section("P", rows, [{"kind": "summary", "rows_in": 4}] + [{"kind": "insert", "line": "R3500", "new_row": 4, "old_row": 3}], None, None, 0)
        left, held = L.interim_left_by_range(res)
        self.assertEqual(left, {})
        self.assertEqual(held, {"pack row": 1})
        res["lifted"].rows[3]["payload"] = {"side": "input"}
        left, _h = L.interim_left_by_range(res)
        self.assertEqual(left, {"LX1": collections.Counter({"side": 1})})

    def test_the_written_form_admits_a_colon_inside_a_detail(self):
        ok, ev = L.detail_colon_probe()
        self.assertTrue(ok, ev)

    def test_the_sides_are_listed(self):
        res = L.run_section("P", self.side_rows("output"), [{"kind": "summary", "rows_in": 3}] + [{"kind": "insert", "line": "R3500", "new_row": 4, "old_row": 3}], None, None, 0)
        self.assertEqual(L.render_listings(res)["SIDES.tsv"].split("\n")[1], "4\tR3500\tLX1\toutput")


class TestPPositions(unittest.TestCase):
    def trail(self):
        t = [{"kind": "summary", "rows_in": 4}]
        t.append({"kind": "insert", "line": "R7", "new_row": 1, "old_row": 1})
        t.append({"kind": "change", "line": "R3", "new_row": 3, "old_row": 2})
        t.append({"kind": "change", "line": "R2", "new_row": 3, "old_row": 2})
        t.append({"kind": "insert", "line": "R9", "new_row": 5, "old_row": 3})
        t.append({"kind": "cut", "line": "R4", "new_row": None, "old_row": 3})
        return t

    def test_the_trail_gives_each_final_row_its_origin_and_the_cut_rows_leave_a_gap_in_the_old_positions(self):
        og = L.origins_from_trail(self.trail(), 5)
        self.assertEqual([o["old"] for o in og], [None, 1, 2, 4, None])
        self.assertEqual([o["line"] for o in og], ["R7", None, None, None, "R9"])
        self.assertEqual(og[2]["changed"], ["R2", "R3"])

    def test_the_five_moves_compose_with_the_trail(self):
        moves = [{"row_was": 4, "stands_before_output_row": 2, "moved": True}, {"row_was": 5, "stands_before_output_row": 2, "moved": True}, {"row_was": 1, "stands_before_output_row": 1, "moved": False}]
        og = L.origins_from_trail(self.trail(), 5, moves)
        self.assertEqual([o["out"] for o in og], [1, 4, 5, 2, 3])
        self.assertEqual(L.apply_moves_order(5, moves), [1, 4, 5, 2, 3])
        with self.assertRaises(L.LiftRefused):
            L.apply_moves_order(5, [{"row_was": 4, "stands_before_output_row": 9, "moved": True}])

    def test_a_trail_that_leaves_the_wrong_number_of_kept_rows_is_refused_by_name(self):
        with self.assertRaises(L.LiftRefused) as c:
            L.origins_from_trail(self.trail(), 9)
        self.assertEqual(c.exception.name, "trail-short")
        with self.assertRaises(L.LiftRefused) as c:
            L.origins_from_trail(self.trail(), 3)
        self.assertEqual(c.exception.name, "trail-long")

    def test_a_pointer_is_re_mapped_through_the_inserts_and_the_check_follows_it_to_the_row(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "x", rule="u"), R("u", "CREATE-INFO", "y", rule="u"), R("u", "audit", None, None, "u", {"ref_seq": 3})]
        og = org(5, olds=[1, None, 2, 3, 4])
        rows = [rows[0], R("u", "CREATE-INFO", "ins", rule="u"), rows[1], rows[2], rows[3]]
        res = L.run_section("X", rows, [{"kind": "summary", "rows_in": 4}, {"kind": "insert", "line": "R1", "new_row": 2, "old_row": 1}], None, None, 0)
        self.assertEqual(res["pointers"], [(5, "ref_seq", 3, 4)])
        self.assertEqual(res["lifted"].rows[4]["payload"], {"ref_seq": 4})
        ok, lines = L.check_pointers(res["lifted"], res["origin"], res["pointers_found"])
        self.assertTrue(ok, lines)
        res["lifted"].rows[4]["payload"]["ref_seq"] = 3
        self.assertFalse(L.check_pointers(res["lifted"], res["origin"], res["pointers_found"])[0], "a pointer left at its old value names another row")

    def test_a_pointer_to_a_position_no_row_stands_at_is_refused(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "audit", None, None, "u", {"ref_seq": 9})]
        with self.assertRaises(L.LiftRefused) as c:
            L.run_section("X", rows, [{"kind": "summary", "rows_in": 2}], None, None, 0)
        self.assertEqual(c.exception.name, "pointer-target-gone")

    def test_the_pointer_census_finds_a_pointer_by_name_and_lists_a_value_by_shape(self):
        rows = [R("u", "x", payload={"ref_seq": 3, "limit": 2, "deep": {"count": 1}}), R("u", "x"), R("u", "x")]
        pc = L.pointer_census(rows)
        self.assertEqual(pc["by_name"], {("x", "payload.ref_seq"): [3]})
        self.assertEqual(sorted(pc["by_shape"]), [("x", "payload.deep.count"), ("x", "payload.limit")])


class TestUNamesAndTime(unittest.TestCase):
    def test_a_restating_row_and_a_membership_link_birth_nothing_and_the_ids_are_positions(self):
        rows = BASE + [R("u", "CREATE-RELATIONSHIP", "op:x", "cls", "u", {"geometry": "IN"})]
        res = small(rows, {3: "R100"})
        second = {"actor": "u", "action": "CREATE-OP", "object": L.PD("op:x", [L.Ref("cls"), "-", "1"]), "rule_cited": "u", L.SECOND_MARK: True}
        self.assertIsNone(L.creating_object(second))
        self.assertIsNone(L.creating_object(res.rows[3]))
        self.assertEqual(L.creating_object(res.rows[2]), "op:x")
        table, unborn = L.build_names(res.rows)
        self.assertEqual([table.births[n] for n in ("u", "cls", "op:x")], [1, 2, 3])
        self.assertEqual(L.check_names(res.rows, table, unborn, False, collections.Counter(), True)[0], True)

    def test_a_use_before_a_birth_is_found_and_a_new_one_reds_the_names_check(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "a", rule="b"), R("u", "CREATE-INFO", "b", rule="u")]
        table, unborn = L.build_names(rows)
        self.assertEqual([(i, c, n) for i, c, n, _b in L.forward_uses(rows, table)], [(2, "rule_cited", "b")])
        ok, lines = L.check_names(rows, table, unborn, False, collections.Counter(), True)
        self.assertFalse(ok, lines)
        ok2, _l = L.check_names(rows, table, unborn, False, collections.Counter({"b": 1}), True)
        self.assertTrue(ok2, "the same use is lawful when the input already had it")

    def test_the_bootstrap_check_reds_when_the_first_seven_rows_are_not_the_bootstrap(self):
        rows = [R("sys", "CREATE-INFO", "u")]
        table, unborn = L.build_names(rows)
        self.assertFalse(L.check_names(rows, table, unborn, True, None)[0])

    def test_a_name_with_a_glyph_the_form_refuses_stops_the_names_table_by_name(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "a;b", rule="u")]
        with self.assertRaises(L.LiftRefused) as c:
            L.build_names(rows)
        self.assertEqual(c.exception.name, "glyph-in-name")

    def test_the_time_field_carries_no_detail_and_the_answer_is_driven(self):
        can, ev = L.time_field_probe()
        self.assertFalse(can)
        self.assertTrue(any("glyph-in-time" in e for e in ev))
        self.assertFalse(any("UNEXPECTED" in e for e in ev))

    def test_every_line_is_written_with_the_declared_stand_in_for_each_of_its_three_times(self):
        rows = BASE
        res = small(rows)
        table, unborn, fin, lines, bad = finish(res)
        marks = lf.time_codec.encode_iso(L.STAND_IN_TIME)
        for ln in lines:
            self.assertEqual(ln.rstrip("\n").split("\t")[0].split(" ")[-3:], [marks] * 3)
        self.assertIn("not a real time", L.STAND_IN_NOTE)

    def test_the_rules_value_order_is_printed_beside_the_old_key_order_and_a_difference_is_listed(self):
        old = [R("o", "CREATE-RULE", "RULE", rule="r", payload={"text": "t", "enforced_by": "e"})]
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "draft-rule", "RULE", rule="r"), R("u", "parameter", "RULE", "param:enforced_by", "r", {"value": 1}), R("u", "parameter", "RULE", "param:text", "r", {"value": 2})]
        out = L.rule_value_orders(rows, org(4, olds=[None, 1, None, None]), old)
        self.assertEqual(out, [("RULE", ["enforced_by", "text"], ["text", "enforced_by"], False)])


class TestA2OnTheRealSets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = cached("resP", run_P)
        cls.K = cached("resK", run_K)
        cls.W = cached("resW", run_W)

    def reds(self, res, rows_in, **kw):
        out = L.section_checks(res, rows_in, **kw)
        return [name for name, ok, _l in out if not ok]

    def test_P_the_counts_are_the_censuss(self):
        s = STATE["P"]
        self.assertEqual(len(s["rows"]), P_ROWS_IN)
        lifted = self.P["lifted"]
        self.assertEqual(len(lifted.rows), P_ROWS_OUT)
        self.assertEqual(dict(collections.Counter(m["tag"] for m in lifted.meta)), P_TAGS)
        self.assertEqual({k: v for k, v in lifted.counts.items() if k.startswith("parameter rows")}, P_PARAMS)
        self.assertEqual(lifted.counts["column values respelled (a space in a name)"], P_RESPELLED)
        self.assertEqual(len(lifted.books["swapped"]), P_SWAPPED)
        self.assertEqual(len(self.P["table_raw"].births), P_NAMES)
        self.assertEqual(self.P["unborn"], ["parameter"], "the interim act of the held rows is the only name no row births")
        self.assertEqual(self.P["failures"], [])
        words = collections.Counter(x[3] for x in lifted.books["link-words"])
        self.assertEqual(dict(words), P_WORDS)

    def test_P_all_checks_are_green_and_the_known_red_is_exactly_the_inputs(self):
        self.assertEqual(self.reds(self.P, STATE["P"]["rows"], strict_forward=True, bootstrap=True), [])
        base = L.forward_baseline(STATE["P"]["rows"])
        self.assertEqual(dict(base), P_FORWARD)
        self.assertEqual(sum(base.values()), P_FORWARD_USES)

    def test_P_the_names_table_is_built_last_every_id_is_the_position_of_the_first_creating_row_and_the_bootstrap_is_one_to_seven(self):
        t = self.P["table_raw"]
        self.assertEqual([t.names[p] for p in range(1, 8)], BOOTSTRAP)
        self.assertEqual([t.id_of(n) for n in BOOTSTRAP], ["z.%d" % p for p in range(1, 8)])
        first = {}
        for i, r in enumerate(self.P["lifted"].rows, 1):
            o = L.creating_object(r)
            if o is not None:
                first.setdefault(o, i)
        self.assertEqual(first, t.births)

    def test_P_no_interim_word_remains_outside_the_held_rows_and_no_row_has_two_details(self):
        for k, r in enumerate(self.P["lifted"].rows):
            self.assertLessEqual(L.n_details(r), 2 if L.side_row(r) else 1)
            if self.P["lifted"].meta[k]["tag"] != "HELD-PARAM":
                for key in L.LIFTED_KEYS:
                    if isinstance(r.get("payload"), dict):
                        a = r["action"] if isinstance(r["action"], str) else r["action"].value
                        self.assertFalse(key in r["payload"] and L.interim_here(a, key), (k + 1, key))

    def test_P_the_lines_decode_and_the_word_the_chain_retires_is_in_no_name_or_listing(self):
        ok, lines, fails = L.check_round_trip(self.P["final"], self.P["lines"], self.P["table"])
        self.assertTrue(ok, lines)
        tsv = L.render_names_tsv(self.P["table"], self.P["unborn"], self.P["whatif"])
        self.assertNotIn(RETIRED, tsv)
        for text in L.render_listings(self.P).values():
            self.assertNotIn(RETIRED, text)

    def test_K_the_members_are_swapped_the_hashes_ride_and_the_pointers_are_re_mapped(self):
        lifted = self.K["lifted"]
        self.assertEqual(len(lifted.rows), K_ROWS)
        self.assertEqual(len(lifted.books["swapped"]), K_SWAPPED)
        self.assertEqual(collections.Counter(m["tag"] for m in lifted.meta)["SECOND"], K_SECOND)
        self.assertEqual(self.K["pointers"], [(319, "ref_seq", K_POINTER[0], K_POINTER[1]), (320, "ref_seq", K_POINTER[0], K_POINTER[1])])
        self.assertEqual(self.reds(self.K, STATE["K"]["rows"], strict_forward=False, bootstrap=False, held_old=STATE["held_rows"]), [])
        self.assertEqual(sorted(x[1] for x in lifted.books["hash"]), ["action", "action", "object", "object"])
        old = STATE["held_rows"]
        row = lifted.rows[K_POINTER[1] - 1]
        self.assertEqual((row["action"], old[K_POINTER[0] - 1]["action"]), ("op-refused", "op-refused"))

    def test_W_the_refusal_word_joins_the_action_and_the_pointers_follow_the_inserted_rows(self):
        lifted = self.W["lifted"]
        self.assertEqual(len(lifted.rows), W_ROWS)
        kinds = [r["action"] for r in lifted.rows if isinstance(r["action"], lf.Kind) and not r.get(L.SECOND_MARK)]
        self.assertEqual(len(kinds), 1)
        self.assertEqual(kinds[0].extra, "refused")
        self.assertEqual(self.W["pointers"], [(170, "ref_seq", W_POINTER[0], W_POINTER[1]), (171, "ref_seq", W_POINTER[0], W_POINTER[1])])
        self.assertEqual(self.reds(self.W, STATE["W"]["rows"], strict_forward=True, bootstrap=False, held_old=STATE["held_rows"]), [])

    def test_two_runs_over_the_same_input_are_byte_equal(self):
        again = run_P()
        self.assertEqual(L.render_lines(again["lines"]), L.render_lines(self.P["lines"]))
        self.assertEqual(L.render_names_tsv(again["table"], again["unborn"], again["whatif"]), L.render_names_tsv(self.P["table"], self.P["unborn"], self.P["whatif"]))
        self.assertEqual(L.render_positions_tsv(again), L.render_positions_tsv(self.P))

    def test_the_size_report_numbers_equal_a_separate_recount(self):
        lines = [ln for ln in self.P["lines"] if ln is not None]
        tags = [m["tag"] for m in self.P["lifted"].meta]
        rep = L.size_report(STATE["P"]["rows"], self.P["lines"], tags, 511746, STATE["old"])
        total = sum(len(ln.encode("utf-8")) for ln in lines)
        self.assertEqual(rep["lines"], len(lines))
        self.assertEqual(rep["lines_bytes"], total)
        self.assertEqual(rep["lines_bytes_without_times"], total - len(lines) * 42)
        payload = sum(len(ln.split("\t", 1)[1].rstrip("\n").encode("utf-8")) + 1 for ln in lines if "\t" in ln)
        self.assertEqual(rep["payload_bytes"], payload)
        self.assertEqual(sum(v[0] for v in rep["by_tag"].values()), len(lines))
        self.assertEqual(rep["json_compact_bytes"], sum(len(json.dumps(r, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) for r in STATE["P"]["rows"]))
        self.assertEqual(rep["old_pack_rows"], len(STATE["old"]))          # the size report against the pack read once, a second reading
        self.assertIn("the share each kind of row takes", L.render_size_report(rep, "P"))

    def test_the_cli_writes_the_same_lines_as_the_function_and_refuses_a_missing_file_by_name(self):
        out = os.path.join(scratch_dir(), "cli")
        k = os.path.join(STATE["dir"], "e28", "run1", "ky1-run")
        r = subprocess.run([sys.executable, "-I", "-B", TOOL, "--section", "K", "--rows", os.path.join(k, "pack-out.json"), "--trail", os.path.join(k, "trail.jsonl"), "--world", "--what-if", "--out", out],
                           capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(read(os.path.join(out, "lines.txt")).decode("utf-8"), L.render_lines(self.K["lines"]))
        r2 = subprocess.run([sys.executable, "-I", "-B", TOOL, "--section", "K", "--rows", os.path.join(out, "none.json"), "--trail", "x", "--out", out], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r2.returncode, 2)
        self.assertIn("REFUSED", r2.stdout)

    def test_the_inputs_are_byte_equal_after_every_run(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5_held(), HELD_MD5)
        self.assertEqual(sha(STATE["pack"]), PACK_SHA)


class TestSD1OnTheCurrentChain(unittest.TestCase):
    """Section P over the CURRENT chain: the names run + LX1's 133 lines (99 output-side rows, 3 class births, 31 kind rows) translated together, the five moves, then the lift."""

    @classmethod
    def setUpClass(cls):
        cls.P2 = cached("resP2", run_P2)

    def figure_problems(self, fig):
        """The figures of section P2 (as the baseline holds them, or a copy of it) that the run of this module does not equal."""
        got = {"rows_in": len(STATE["P2"]["rows"]), "rows_out": len(self.P2["lifted"].rows), "names": len(self.P2["table_raw"].births)}
        got.update(("tag_" + k, v) for k, v in collections.Counter(m["tag"] for m in self.P2["lifted"].meta).items())
        return sorted(k for k in got if got[k] != fig["lift-section-p2"][k])

    def test_the_inputs_are_the_current_chain(self):
        self.assertEqual(STATE["rc30"] in (0, 3), True)
        self.assertEqual(self.figure_problems(_FIG), [])
        self.assertEqual(len(STATE["P2"]["rows"]), P2_ROWS_IN)
        self.assertEqual(len(self.P2["lifted"].rows), P2_ROWS_OUT)
        self.assertEqual(len(self.P2["table_raw"].births), P2_NAMES)
        self.assertEqual(dict(collections.Counter(m["tag"] for m in self.P2["lifted"].meta)), P2_TAGS)
        self.assertEqual(self.P2["unborn"], ["parameter"])
        self.assertEqual(self.P2["failures"], [])

    def test_plant_one_recorded_figure_of_the_baseline_shifted_by_one_in_a_scratch_copy_is_named_red(self):
        d = scratch_dir()
        planted = os.path.join(d, "BASELINE.tsv")
        lines = read(DR.BASELINE).decode("utf-8").split("\n")
        k = next(i for i, ln in enumerate(lines) if ln.startswith("p2-section-lift\t") and ln.split("\t")[4:6] == ["lift-section-p2", "rows_in"])
        parts = lines[k].split("\t")
        parts[-1] = str(int(parts[-1]) + 1)
        lines[k] = "\t".join(parts)
        with open(planted, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines))
        fig = {}
        for o, f, v in DR.RB.read_baseline(planted)[1]["p2-section-lift"]:
            fig.setdefault(o, {})[f] = int(v)
        self.assertEqual(self.figure_problems(fig), ["rows_in"])          # the module's own comparison names the shifted figure
        self.assertEqual(self.figure_problems(_FIG), [])          # the control: the committed file

    def test_no_interim_side_or_geometry_word_is_left_outside_the_held_rows_by_range(self):
        left, held = L.interim_left_by_range(self.P2)
        self.assertEqual(left, {}, "every part: nothing left")
        self.assertEqual(sum(held.values()), P2_INTERIM_HELD)

    def test_the_side_words_are_lifted_once_each_99_of_T4B_and_99_of_LX1(self):
        sides = self.P2["lifted"].books["side"]
        by = collections.Counter(L.part_of(line, L.SECTION_PARTS["P"]) for _i, line, _s in sides)
        self.assertEqual(dict(by), P2_SIDE_RANGES)
        self.assertEqual(collections.Counter(s for _i, _l, s in sides), collections.Counter({"input": P2_SIDE_RANGES["T4B"], "output": P2_SIDE_RANGES["LX1"]}))          # the input side words are the first part's, the output side words are LX1's
        for pos in (self.P2["lifted"].pre_to_post[i] for i, _l, _s in sides):
            r = self.P2["lifted"].rows[pos - 1]
            self.assertTrue(L.side_row(r))
            self.assertEqual(r["target"].extra, "NS")
            self.assertEqual(self.P2["final"][pos - 1]["object"].extra, r["object"].extra)

    def test_the_NS_details_are_610_plus_99_plus_31_and_the_kind_and_output_side_links_are_NS_with_the_member_as_subject(self):
        ns = sum(1 for r in self.P2["lifted"].rows for f in L.FIELDS if isinstance(r.get(f), lf.Detailed) and not isinstance(r.get(f), L.PD) and r[f].extra == "NS")
        self.assertEqual(ns, P2_NS)
        words = collections.Counter((x[3], L.part_of(x[1], L.SECTION_PARTS["P"])) for x in self.P2["lifted"].books["link-words"])
        self.assertEqual(words[("NS", "LX1")], P2_NS_LINKS_LX1)          # KL1: and the frame's 14 links (6 kind links, 6 member lines, 2 thing links); part 2: 145 more (2 kind links, 2 member lines, 99 operation links, 42 view links)
        self.assertEqual(sum(v for k, v in words.items() if k[1] == "LX1"), P2_NS_LINKS_LX1)
        for i, line, old_w, new_w, swap, why in self.P2["lifted"].books["link-words"]:
            if L.part_of(line, L.SECTION_PARTS["P"]) == "LX1":
                self.assertFalse(swap)
                r = self.P2["lifted"].rows[self.P2["lifted"].pre_to_post[i] - 1]
                self.assertIsInstance(r["target"], lf.Detailed)
                self.assertEqual(r["target"].extra, "NS")

    def test_all_the_checks_are_green_the_round_trip_decodes_every_line_and_two_runs_are_byte_equal(self):
        out = L.section_checks(self.P2, STATE["P2"]["rows"], True, True, None)
        self.assertEqual([n for n, ok, _l in out if not ok], [])
        again = run_P2()
        self.assertEqual(L.render_lines(again["lines"]), L.render_lines(self.P2["lines"]))
        self.assertEqual(L.render_positions_tsv(again), L.render_positions_tsv(self.P2))

    def test_the_lines_of_the_side_rows_carry_the_colon_form_on_the_object(self):
        txt = L.render_lines(self.P2["lines"])
        lines = [ln for ln in txt.split("\n") if ln]
        sidelines = [ln for ln in lines if ln.split("\t")[0].split(" ")[2].endswith(":input") or ln.split("\t")[0].split(" ")[2].endswith(":output")]
        self.assertEqual(len(sidelines), 198)
        self.assertTrue(all(ln.split("\t")[0].split(" ")[3].endswith(":NS") for ln in sidelines))


# ---- A2 (vii) the plants: the live source with ONE term changed, loaded beside its own copies of the form and the codec, each run once on the real check -----------------------------------------------
PLANT_TERMS = {
    1: ("            old_word = p.pop(K_GEOMETRY)\n", "            old_word = p.get(K_GEOMETRY)\n"),
    2: ('        row["payload"][k] = mapping[old]\n', '        row["payload"][k] = old\n'),
    3: ("    taken = set(i for i in range(n) if n_details(work[i]))", "    taken = set()"),
    4: ("        late = [x for x in all_refs if birth.get(x) is None or birth[x] >= i]\n", "        late = []\n"),
    5: ("                p.pop(K_SIDE)\n", "                p.get(K_SIDE)\n"),
    6: [('"R021": (ADJ, ', '"R021": (OVER, '), ('            return ADJ, False, "I1 the tunnel\'s target', '            return OVER, False, "I1 the tunnel\'s target')],
}
PLANT_NAMES = {1: "an interim word left in a payload (the geometry word is read and not taken out)", 2: "a pointer not re-mapped (it keeps its old value)",
               3: "a row given two details (a host that already carries a detail is offered a second)", 4: "a name used before it is born (a value naming a later thing is written as an id)",
               5: "the side word left in the payload (it is read and not taken out)", 6: "the two tunnel rows left IN (what a tunnel permits, the tunnel's target)"}
PLANT_REDS = {1: "(ii) LIFT", 2: "(iii) POINTERS", 3: "(ii) LIFT", 4: "(i) NAMES", 5: "(ii) LIFT", 6: "PIN P_WORDS"}


def plant_module(n):
    pairs = PLANT_TERMS[n] if isinstance(PLANT_TERMS[n], list) else [PLANT_TERMS[n]]
    src = read(TOOL).decode("utf-8")
    for old, _new in pairs:
        assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    d = tempfile.mkdtemp(prefix="awigos-s6-plant-")
    try:
        for f in (LINE_FORM, CODEC):
            shutil.copyfile(f, os.path.join(d, os.path.basename(f)))
        path = os.path.join(d, "lift_plant%d.py" % n)
        with open(path, "w", encoding="utf-8") as f:
            for old, new in pairs:
                src = src.replace(old, new)
            f.write(src)
        return load(path, "lift_plant%d" % n)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def red_checks(mod, res, rows_in, strict, boot, held_old):
    return [name.split(":")[0] for name, ok, _l in mod.section_checks(res, rows_in, strict, boot, held_old) if not ok]


class TestA2Plants(unittest.TestCase):
    def test_the_controls_hold_on_the_real_tool(self):
        P = cached("resP", run_P)
        K = cached("resK", run_K)
        self.assertEqual(red_checks(L, P, STATE["P"]["rows"], True, True, None), [])
        self.assertEqual(red_checks(L, K, STATE["K"]["rows"], False, False, STATE["held_rows"]), [])

    def test_plant_1_an_interim_word_left_in_a_payload_reds_the_lift_check(self):
        m = plant_module(1)
        res = run_P(m)
        reds = red_checks(m, res, STATE["P"]["rows"], True, True, None)
        self.assertIn(PLANT_REDS[1], reds, "the plant must change the outcome: " + PLANT_NAMES[1])

    def test_plant_2_a_pointer_not_re_mapped_reds_the_pointer_check(self):
        m = plant_module(2)
        res = run_K(m)
        reds = red_checks(m, res, STATE["K"]["rows"], False, False, STATE["held_rows"])
        self.assertIn(PLANT_REDS[2], reds, PLANT_NAMES[2])

    def test_plant_3_a_row_given_two_details_reds_the_lift_check(self):
        m = plant_module(3)
        res = run_P(m)
        reds = red_checks(m, res, STATE["P"]["rows"], True, True, None)
        self.assertIn(PLANT_REDS[3], reds, PLANT_NAMES[3])

    def test_plant_4_a_name_used_before_it_is_born_reds_the_names_check(self):
        m = plant_module(4)
        res = run_P(m)
        reds = red_checks(m, res, STATE["P"]["rows"], True, True, None)
        self.assertIn(PLANT_REDS[4], reds, PLANT_NAMES[4])

    def test_plant_5_the_side_word_left_in_the_payload_reds_the_lift_check_naming_the_count(self):
        m = plant_module(5)
        res = run_P2(m)
        out = m.section_checks(res, STATE["P2"]["rows"], True, True, None)
        reds = [(name.split(":")[0], ln) for name, ok, ln in out if not ok]
        self.assertIn(PLANT_REDS[5], [r[0] for r in reds], PLANT_NAMES[5])
        text = " ".join(x for name, ln in reds for x in ln)
        self.assertIn("(('CREATE-RELATIONSHIP', 'side'), 198)", text, "the red names the count: 99 + 99")
        self.assertEqual(red_checks(L, run_P2(), STATE["P2"]["rows"], True, True, None), [], "the control on the real tool")

    def test_plant_6_the_two_tunnel_rows_left_IN_red_the_pin_of_the_words(self):
        m = plant_module(6)
        res = run_P(m)
        words = collections.Counter(x[3] for x in res["lifted"].books["link-words"])
        self.assertNotEqual(dict(words), P_WORDS, PLANT_NAMES[6])
        self.assertEqual(dict(words), {"NS": 610, "IN": 2, "AD": 1}, "the plant is the tool as it stood before SD2: NS 610, IN 2, AD 1")
        self.assertEqual(dict(collections.Counter(x[3] for x in run_P()["lifted"].books["link-words"])), P_WORDS, "the control on the real tool")


class TestTF1B1TheFamilyOfAnIdInTheNamesChecks(unittest.TestCase):
    """AWIG-TF1 part B1: the names table the lift builds carries no family; one that carries t writes it; the position check reads family plus position and refuses a stranger and a wrong number."""

    ROWS = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "a", rule="u"), R("u", "CREATE-INFO", "b", rule="u")]

    def tabled(self, families, cls=None):
        table, unborn = L.build_names(self.ROWS)
        return (cls or lf.NameTable)(table.births, table.spellings, table.unborn, table.ambiguous, families), unborn

    def check(self, table, unborn):
        return L.check_names(self.ROWS, table, unborn, False, collections.Counter(), True)

    def test_a_table_with_no_family_passes_as_before_and_one_that_carries_t_passes_at_its_position(self):
        for fam in ({}, {"a": "t."}, {"a": "t.", "b": "t."}):
            table, unborn = self.tabled(fam)
            ok, lines = self.check(table, unborn)
            self.assertTrue(ok, (fam, lines))
        table, _u = self.tabled({"a": "t."})
        self.assertEqual(table.id_of("a"), "t." + L.oracle_base62(table.births["a"]))
        self.assertEqual(table.id_of("b"), "z." + L.oracle_base62(table.births["b"]))

    def test_a_stranger_family_and_a_wrong_number_are_refused_by_the_position_check(self):
        class Stranger(lf.NameTable):
            def id_of(self, name):
                return "q." + L.oracle_base62(self.births[name])

        class Wrong(lf.NameTable):
            def id_of(self, name):
                return "t." + L.oracle_base62(self.births[name] + 1)

        for cls in (Stranger, Wrong):
            table, unborn = self.tabled({}, cls)
            ok, lines = self.check(table, unborn)
            self.assertFalse(ok, (cls.__name__, lines))
            self.assertIn("RED", lines[0], cls.__name__)

    def test_the_bootstrap_ids_stay_z_and_the_check_reads_them_so(self):
        names = list(L.BOOTSTRAP)
        rows = [R("sys", "CREATE-INFO", names[0])] + [R(names[0], "CREATE-INFO", n, rule=names[0]) for n in names[1:]]
        table, unborn = L.build_names(rows)
        self.assertTrue(L.check_names(rows, table, unborn, True, None)[0])
        t = lf.NameTable(table.births, table.spellings, table.unborn, table.ambiguous, {names[2]: "t."})
        self.assertFalse(L.check_names(rows, t, unborn, True, None)[0])

    def test_the_names_file_and_a_detail_name_are_written_through_the_tables_writer(self):
        table, unborn = self.tabled({"a": "t."})
        tsv = L.render_names_tsv(table, unborn, None).splitlines()[1:]
        by = dict((r.split("\t")[0], r.split("\t")[1]) for r in tsv)
        self.assertEqual(by["a"], "t." + L.oracle_base62(table.births["a"]))
        self.assertEqual(by["u"], "z." + L.oracle_base62(table.births["u"]))
        self.assertEqual(L.ref_id("a", table), by["a"])
        self.assertEqual(L.ref_id("u", table), by["u"])


if __name__ == "__main__":
    unittest.main()
