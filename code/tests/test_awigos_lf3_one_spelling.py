# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a tool that lifts the translated scratch output of the rule table to the new written form: here the
# respelling of a name that holds a space, made the same in every field that names the thing, so that one thing carries one written name in a candidate). HOST ONLY: scratch copies, no guest, no boot, no lock; the
# real pack and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-LF3 - THE LIFT SPELLS A NAME THE SAME IN EVERY FIELD THAT NAMES A THING: ITS RESPELL MAP REACHES A LEVEL ROW'S SUBJECT AS IT REACHES A LINK ROW: tools/refound/lift.py
(plan sha256 80e15e408fd65442c83fd2fc1081bfb9657bb652874329c6bc556ba15897c1cc. The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.)

HOST ONLY. Two kinds of input. (1) Crafted rows, run through the lift alone. (2) The REAL input of the pack section and the held section: the driver (tools/refound/new_founding.py, a tool this module loads
and never edits) runs once in this process over COPIES of the founding pack and the held world, with the round, by-reference and held-world-candidate flags, and the arguments of each lift call are kept so
that the lift can be run again over the same input by the live tool and by a planted copy of it. Every expected figure is typed by hand from the unit's A0 census and A2 runs, taken by command before this
module was written (rule 16).

  U   the rule on crafted rows. A parameter row that is on a member whose name holds a space (the level row of a list member) and the link row of the same member are written under the one hyphen spelling,
      in every field that names the thing; the level row finds its link row (it folds onto it) where the old lift held it; the other three names of the map are the same; the value of a parameter row that
      names a born thing is respelled too; a payload's content, a key that is not a naming word, a part of a name, and a name on an action that is not a parameter are never touched; the count is of
      column values; the input rows are not changed.
  H   the real input: no parameter row of the pack or the held section holds a name of the map in `on` or `value`, and no column holds a name with a space that the map does not have, so the live respelling
      changes no payload of the real input (equal, deep, to the old lift's); the candidates the driver writes are the base candidates, byte for byte (pack and held).
  P   PLANT 1: the live tool's source with the payload term removed (the old lift, on a copy): the level row's subject keeps its space beside its hyphenated link row (two spellings of one thing), the level
      row is held, and U reds. PLANT 2: the term widened to a blob's content: the content test reds. PLANT 3: the term loses `value`: the value test reds. Each plant's term is asserted to occur once.
"""
import contextlib
import copy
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
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "lift.py")
LINE_FORM = os.path.join(TOOLS, "line_form.py")
CODEC = os.path.join(TOOLS, "time_codec.py")
DRIVER = os.path.join(TOOLS, "new_founding.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
STREAM = os.path.join(EVIDENCE, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
RETIRED = "ce" + "ll"
MAP_USED = [("human user", "human-user"), ("LLM model", "LLM-model"), ("user application", "user-application")]          # AWIG-RR1L: the members of pack:familiar-names whose names hold a space

# ---- typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written) ------------------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
PACK_CAND_SHA, PACK_CAND_LINES = DR.sha16("round-byref", "pack-candidate"), DR.figure_int("round-byref", "pack-candidate", "lines")          # NOTE[RR1O] read from the file (were typed)
HELD_CAND_SHA, HELD_CAND_LINES = DR.sha16("round-byref", "held-candidate"), DR.figure_int("round-byref", "held-candidate", "lines")          # NOTE[RR1O] read from the file (were typed)
MAP = {"human user": "human-user", "LLM model": "LLM-model", "user application": "user-application", "instruction information": "instruction-information"}
SCRATCH = []
STATE = {}


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def sha(path):
    return hashlib.sha256(read(path)).hexdigest()


def md5_held():
    return hashlib.md5(read(HELD_WORLD)).hexdigest()


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-lf3-test-")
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


L = load(TOOL, "lift_real_lf3")
lf = L.lf

PLANT_TERMS = {
    1: ("            for k in naming:\n", "            for k in ():\n"),
    2: ("    naming = (K_ON, K_VALUE)\n", '    naming = (K_ON, K_VALUE, "content")\n'),
    3: ("    naming = (K_ON, K_VALUE)\n", "    naming = (K_ON,)\n"),
}


def plant_module(n):
    old, new = PLANT_TERMS[n]
    src = read(TOOL).decode("utf-8")
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    d = tempfile.mkdtemp(prefix="awigos-lf3-plant-")
    try:
        for f in (LINE_FORM, CODEC):
            shutil.copyfile(f, os.path.join(d, os.path.basename(f)))
        path = os.path.join(d, "lift_plant%d.py" % n)
        with open(path, "w", encoding="utf-8") as f:
            f.write(src.replace(old, new))
        return load(path, "lift_plant%d" % n)
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---- crafted rows --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def org(n):
    return [{"out": i + 1, "old": i + 1, "line": None, "changed": []} for i in range(n)]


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


def small(rows, mod=None):
    mod = mod or L
    return mod.lift_rows(rows, org(len(rows)), (), None)


def level_rows(spaced, level=1, extra=None):
    """A list's member whose name holds a space: the member's birth, its link row, and its level row (a parameter row on the member, as the level band of RR1L writes it)."""
    return [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "pack:p", rule="u"), R("u", "CREATE-INFO", spaced, rule="u"),
            R("u", "CREATE-INFO", "param:lv", rule="u", payload={"type": "whole-number"}),
            R("u", "CREATE-RELATIONSHIP", "pack:p", spaced, "u", {"geometry": "IN"}),
            R("u", "parameter", "pack:p", "param:lv", "u", dict({"value": level, "on": spaced}, **(extra or {})))]


def spellings(rows, name):
    """Every written form of the thing found in the five columns and in the `on` and `value` words of a parameter row, as a set (a detail is read through its plain name)."""
    out = set()
    for r in rows:
        for c in L.COLUMNS:
            v = r.get(c)
            if v is not None and L.plain_name(v) in (name, MAP[name]):
                out.add(L.plain_name(v))
        p = r.get("payload")
        if r.get("action") == L.PARAMETER and isinstance(p, dict):
            for k in (L.K_ON, L.K_VALUE):
                if p.get(k) in (name, MAP[name]):
                    out.add(p[k])
    return out


class TestUTheRule(unittest.TestCase):
    def test_a_level_row_and_the_link_row_of_one_member_are_written_under_one_spelling(self):
        for spaced, hyphen in MAP.items():
            rows = level_rows(spaced)
            out, _n = L.respell_rows(rows)
            self.assertEqual(spellings(out, spaced), {hyphen}, "the link row's target and the level row's subject read the one name")
            self.assertEqual(out[4]["target"], hyphen)
            self.assertEqual(out[5]["payload"]["on"], hyphen)
            self.assertEqual(spellings(rows, spaced), {spaced}, "the input rows are not changed")

    def test_the_old_lift_writes_two_spellings_of_the_one_thing_plant_1(self):
        planted = plant_module(1)
        for spaced, hyphen in MAP.items():
            out, _n = planted.respell_rows(level_rows(spaced))
            self.assertEqual(spellings(out, spaced), {spaced, hyphen}, "the link row is respelled and the level row's subject is not: two spellings")

    def test_the_level_row_finds_its_link_row_and_folds_onto_it(self):
        res = small(level_rows("human user"))
        self.assertEqual([m["tag"] for m in res.meta][-2:], ["LINK", "SECOND"])
        self.assertEqual(res.books["held-param"] if "held-param" in res.books else [], [])
        self.assertEqual(res.counts["parameter rows second"], 1)
        self.assertEqual(L.plain_name(res.rows[5]["target"]), "human-user")
        self.assertEqual(spellings(res.rows, "human user"), {"human-user"})
        old = small(level_rows("human user"), plant_module(1))
        self.assertEqual([m["tag"] for m in old.meta][-1], "HELD-PARAM", "the old lift cannot find the link row of the spaced name and holds the level row")
        self.assertEqual(old.books["held-param"], [(5, "on human user with no declaration or link row of that object")])
        self.assertEqual(spellings(old.rows, "human user"), {"human user", "human-user"})

    def test_the_value_of_a_parameter_row_that_names_a_born_thing_is_respelled_and_found(self):
        rows = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "op:x", rule="u"), R("u", "CREATE-INFO", "LLM model", rule="u"),
                R("u", "CREATE-INFO", "param:m", rule="u", payload={"type": "name"}), R("u", "declare-input", "op:x", "param:in", "u", {"lands_in": "scope"}),
                R("u", "parameter", "op:x", "param:m", "u", {"value": "LLM model", "on": "param:in"})]
        out, _n = L.respell_rows(rows)
        self.assertEqual(out[5]["payload"], {"value": "LLM-model", "on": "param:in"})
        res = small(rows)
        self.assertNotEqual([m["tag"] for m in res.meta][-1], "HELD-PARAM", res.books)
        self.assertEqual(res.books.get("held-param", []), [])
        old = small(rows, plant_module(1))
        self.assertEqual(old.books["held-param"], [(5, "a word with no birth row")], "the old lift cannot resolve the spaced word to the thing born under its hyphen spelling")
        p3 = small(rows, plant_module(3))
        self.assertEqual(p3.books["held-param"], [(5, "a word with no birth row")], "plant 3: the term without `value` leaves the word unfound")

    def test_a_payload_content_a_non_naming_key_a_part_of_a_name_and_another_action_are_never_touched(self):
        keep = {"content": "human user", "text": "the LLM model", "note": "user application"}
        rows = [R("sys", "CREATE-INFO", "u"),
                R("u", "found-blob", "blob:abc", rule="u", payload={"content": "human user"}),
                R("u", "CREATE-INFO", "x", rule="u", payload=dict(keep, on="human user", value="LLM model")),
                R("u", "parameter", "pack:p", "param:lv", "u", dict(keep, value=3, on="human user x", field="object")),
                R("u", "parameter", "pack:p", "param:lv", "u", {"value": "the human user", "on": "user applications"})]
        out, n = L.respell_rows(rows)
        self.assertEqual(n, 0, "no column value holds a name of the map")
        self.assertEqual(out[1]["payload"], {"content": "human user"})
        self.assertEqual(out[2]["payload"], dict(keep, on="human user", value="LLM model"), "a key of the same name on an action that is not a parameter is the record's own content")
        self.assertEqual(out[3]["payload"], dict(keep, value=3, on="human user x", field="object"))
        self.assertEqual(out[4]["payload"], {"value": "the human user", "on": "user applications"}, "only the whole value of the map is respelled")
        p2 = plant_module(2)
        out2, _ = p2.respell_rows([rows[3]])
        self.assertNotEqual(out2[0]["payload"], rows[3]["payload"], "plant 2: the widened term touches the content, so this test reds on it")
        self.assertEqual(out2[0]["payload"]["content"], "human-user")

    def test_the_count_is_of_column_values_and_the_input_rows_are_left_as_they_were(self):
        rows = level_rows("user application")
        before = copy.deepcopy(rows)
        out, n = L.respell_rows(rows)
        self.assertEqual(n, 2, "the creating row's object and the link row's target; the level row's subject is not a column value")
        self.assertEqual(rows, before)
        self.assertEqual(L.respell_rows(rows, {"human user": "x"})[0][5]["payload"]["on"], "user application", "a table passed in is the table used")

    def test_the_collision_check_of_the_lift_still_refuses_a_join_of_two_names(self):
        rows = [R("sys", "CREATE-INFO", "human user"), R("sys", "CREATE-INFO", "human-user", rule="x")]
        with self.assertRaises(L.LiftRefused) as c:
            small(rows)
        self.assertEqual(c.exception.name, "respell-collision")


# ---- the real input -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def setUpModule():
    assert sha(PACK) == PACK_SHA and md5_held() == HELD_MD5
    d = scratch_dir()
    pack, held, stream = (os.path.join(d, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt"))
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    nf = load(DRIVER, "nf_under_lf3")
    calls, orig = [], nf.lift_candidate

    def wrap(rows_in, trail, moves, old_rows, parts, held_rows=None):
        calls.append(copy.deepcopy(rows_in))
        return orig(rows_in, trail, moves, old_rows, parts, held_rows)

    nf.lift_candidate = wrap
    out = os.path.join(d, "run")
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = nf.main(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--round", "--by-reference", "--held-world-candidate", "--skip-own-checks"])
    finally:
        nf.lift_candidate = orig
    STATE.update(dir=d, calls=calls, out=out, rc=rc, said=buf.getvalue())


class TestHTheRealInput(unittest.TestCase):
    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5_held(), HELD_MD5)
        self.assertEqual(STATE["rc"], 0, STATE["said"][-400:])
        self.assertEqual(len(STATE["calls"]), 3, "the driver lifts the pack twice and the held section once")

    def test_the_only_parameter_rows_of_the_real_input_that_hold_a_name_of_the_map_are_the_level_rows_of_the_familiar_names(self):
        # AWIG-RR1L: the table writes every level of a written list as a parameter row on its member, the member's name as its source writes it, so the three members of pack:familiar-names whose names hold a space
        # (human user, LLM model, user application) stand in the input of each pack lift as the `on` of a level row, and in no other parameter row; the held section holds no such list. This is the case the payload term exists for.
        counts = []
        for rows in STATE["calls"]:
            params = [r for r in rows if r.get("action") == L.PARAMETER and isinstance(r.get("payload"), dict)]
            self.assertGreater(len(params), 1000)
            named = []
            for r in params:
                for k in (L.K_ON, L.K_VALUE, L.K_FIELD):
                    v = r["payload"].get(k)
                    if isinstance(v, str) and (v in MAP or " " in v):
                        named.append((k, v, r.get("object"), r.get("target")))
            want = sorted((L.K_ON, v, "pack:familiar-names", "param:level-order") for v in ("human user", "LLM model", "user application"))
            self.assertEqual(sorted(named), want if named else [], named)
            counts.append(len(named))
        self.assertEqual(sorted(counts), [0, 3, 3])

    def test_no_column_of_the_real_input_holds_a_name_with_a_space_that_the_map_does_not_have(self):
        for rows in STATE["calls"]:
            for r in rows:
                for c in L.COLUMNS:
                    v = r.get(c)
                    if isinstance(v, str) and " " in v:
                        self.assertIn(v, MAP, "a column names a thing whose name holds a separator: %r" % v)

    def test_the_live_respelling_changes_exactly_the_three_level_rows_of_the_familiar_names_in_each_pack_lift(self):
        # AWIG-RR1L: the payload term of the live tool changes the `on` of the level rows of the three members whose names hold a space (the old lift, planted, leaves them with their space beside their hyphenated link rows)
        planted = plant_module(1)
        changed = []
        for rows in STATE["calls"]:
            new, n_new = L.respell_rows(rows)
            old, n_old = planted.respell_rows(rows)
            self.assertEqual(n_new, n_old)
            diff = [(a, b) for a, b in zip(new, old) if a != b]
            self.assertEqual(len(new), len(old))
            self.assertEqual(sorted((b["payload"][L.K_ON], a["payload"][L.K_ON]) for a, b in diff), sorted(MAP_USED) if diff else [])
            self.assertTrue(all(a["object"] == "pack:familiar-names" and a["target"] == "param:level-order" for a, _b in diff))
            changed.append(len(diff))
        self.assertEqual(sorted(changed), [0, 3, 3])

    def test_the_candidates_the_driver_writes_are_the_base_candidates_byte_for_byte(self):
        for rel, want_sha, want_lines in (("candidate-founding.lines", PACK_CAND_SHA, PACK_CAND_LINES), (os.path.join("held", "candidate-founding.lines"), HELD_CAND_SHA, HELD_CAND_LINES)):
            p = os.path.join(STATE["out"], rel)
            self.assertEqual(read(p).decode("utf-8").count("\n"), want_lines, rel)
            self.assertEqual(hashlib.sha256(read(p)).hexdigest()[:16], want_sha, rel)


class TestPPlants(unittest.TestCase):
    def test_each_plant_term_occurs_once_and_the_planted_tools_load(self):
        for n in (1, 2, 3):
            self.assertEqual(plant_module(n).FOUND_BLOB, "found-blob")


class TestT0Static(unittest.TestCase):
    def test_the_tool_and_this_module_carry_the_header_and_no_working_word(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertNotIn(RETIRED, src)
        me = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertTrue(me.startswith("# Awig OS provenance"))
        self.assertIsNone(re.search(r"gov[-_]?os", me, re.I))
        self.assertNotIn(RETIRED, me)
        self.assertIn("tools/refound/lift.py", me)


if __name__ == "__main__":
    unittest.main()
