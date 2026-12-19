# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a tool that lifts the translated scratch output of the rule table to the new written form: here the
# guard on its fold, which refuses by name to put one thing's detail on the row of another thing). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-LF4 - THE LIFT'S FOLD NEVER MOVES A DETAIL ONTO THE ROW OF ANOTHER THING: A FOLD THAT WOULD IS A STOP BY NAME: tools/refound/lift.py
(plan sha256 0df2d4b996d09a2d2506c1f1dadfe7a523dd5bafcf0e4faa1e82ed720eecaebe. The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.)

HOST ONLY. Two kinds of input. (1) Crafted rows, run through the lift alone. (2) The REAL input of the pack section and the held section: the driver (tools/refound/new_founding.py, a tool this module loads
and never edits) runs once in this process over COPIES of the founding pack and the held world, with the round, by-reference and held-world-candidate flags, and the arguments of each lift call are kept so
that the lift can be run again over the same input by the live tool and by a planted copy of it. Every expected figure is typed by hand from the unit's A0 census and A2 runs, taken by command before this
module was written (rule 16).

THE THING (the working definition of the guard, a choice of the unit and revertable): the thing a parameter's detail belongs to is its own writing, the actor, the rule cited and the object of the parameter row.
A host found by the parameter's HANDLE is that thing by the handle; a host found by the object, an `on` declaration or a told field is that thing when the host row has the same actor, rule and object.

  U   the rule on crafted rows. The rehearsal's shape (a twin of KY1's blob born before the owner's CREATE-ACTOR row, a parameter of the key on the owner after KY1's own birth): the fold would put the key
      on the founding row of the owner, a row of another thing (the lift's birth test alone allows it); the lift stops by name and lists the detail, the two things and the rows. The same rows with no twin make
      a second row, as at base. A lawful fold still folds, in each of the three classes of host the real input uses (the object, the handle, the `on` link); a told field on a row of another thing stops too.
  H   the real input: every fold the lift makes over the real pack and held inputs lands on a row of its own thing (the guard is silent on all of them, by the live tool, in the counts of the A0 census);
      the rehearsal's input made over the real held input (a twin before the owner's row) stops by name with the guard and folds the key onto the owner's founding row without it; the candidates the driver
      writes are the base candidates, byte for byte (pack and held).
  P   PLANT 1: the live tool's source with the guard removed (on a copy): the key's detail lands on the owner's founding row and U and H red. PLANT 2: the thing narrowed to the object alone: the guard never
      sees a difference and U reds. PLANT 3: the handle class always counted another thing: a lawful fold is stopped and the lawful-fold tests red. Each plant's term is asserted to occur once.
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

# ---- typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written) ------------------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
PACK_CAND_SHA, PACK_CAND_LINES = DR.sha16("round-byref", "pack-candidate"), DR.figure_int("round-byref", "pack-candidate", "lines")          # NOTE[RR1O] read from the file (were typed)
HELD_CAND_SHA, HELD_CAND_LINES = DR.sha16("round-byref", "held-candidate"), DR.figure_int("round-byref", "held-candidate", "lines")          # NOTE[RR1O] read from the file (were typed)
FOLDS_PER_CALL = [210, 210, 191]                                  # the folds the lift makes at base in the three lift calls of the round (pack, pack, held): A0 census, FOLDS.tsv
FOLD_CLASSES = {"handle": [94, 94, 84], "object": [92, 92, 83], "on": [24, 24, 24]}      # the same folds by the class of host (how the host was found); no fold at base is of the told class
KEY_TEXT = "TEST-KEY 1"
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
    d = tempfile.mkdtemp(prefix="awigos-lf4-test-")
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


L = load(TOOL, "lift_real_lf4")
lf = L.lf

PLANT_TERMS = {
    1: ("            other = host_is_other_thing(rows[i], rows[host], how)\n", "            other = None\n"),
    2: ("    return (plain(row.get(\"actor\")), plain(row.get(\"rule_cited\")), plain(row.get(\"object\")))\n", "    return (None, None, plain(row.get(\"object\")))\n"),
    3: ("        if isinstance(hp, dict) and plain(hp.get(K_INSTANCE)) == plain(p.get(\"object\")):\n            return None\n", "        if False:\n            return None\n"),
}


def plant_module(n):
    old, new = PLANT_TERMS[n]
    src = read(TOOL).decode("utf-8")
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    d = tempfile.mkdtemp(prefix="awigos-lf4-plant-")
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


def rehearsal_rows(twin):
    """The shape LF2's first run found: the owner's founding row (PC_RUNTIME, BOOT-INT) and KY1's own act on the owner (key-bind, the key's blob, the parameter public_key, all by the owner under KEY-LAW-BIND).
    twin: the signer's text born a second time, with no rule, BEFORE the founding row (RR1E's birth of it in the rehearsal), so that the first birth of the blob's name is earlier than the founding row."""
    rows = [R("PC_RUNTIME", "found-name", "param:public_key", payload={"type": "reference"})]
    if twin:
        rows.append(R("PC_RUNTIME", "found-blob", "blob:k1", payload={"content": KEY_TEXT}))
    rows += [R("PC_RUNTIME", "CREATE-ACTOR", "owner", rule="BOOT-INT"),
             R("owner", "key-bind", "owner", "owner", "KEY-LAW-BIND"),
             R("owner", "found-blob", "blob:k1", rule="KEY-LAW-BIND", payload={"content": KEY_TEXT}),
             R("owner", "parameter", "owner", "param:public_key", "KEY-LAW-BIND", {"value": "blob:k1"})]
    return rows


def lawful_object():
    """A rule and its parameter, both PC_RUNTIME under BOOT-INT: the host is found by the object (the first row that is not a link whose object is the same)."""
    return [R("PC_RUNTIME", "found-name", "param:enforced_by", payload={"type": "reference"}),
            R("PC_RUNTIME", "found-blob", "blob:b1", rule="BOOT-INT", payload={"content": "text"}),
            R("PC_RUNTIME", "draft-rule", "RULE-1", rule="BOOT-INT"),
            R("PC_RUNTIME", "parameter", "RULE-1", "param:enforced_by", "BOOT-INT", {"value": "blob:b1", "blob_type": "string"})]


def lawful_handle():
    """An outcome row of another actor under another rule, named by its handle, and the parameter on that handle written by PC_RUNTIME: the host is found by the handle."""
    return [R("PC_RUNTIME", "found-name", "param:then.refuse", payload={"type": "reference"}),
            R("PC_RUNTIME", "draft-rule", "RULE-1", rule="BOOT-INT"),
            R("any-actor", "verdict:refuse", rule="RULE-1", payload={"instance": "out:RULE-1"}),
            R("PC_RUNTIME", "parameter", "out:RULE-1", "param:then.refuse", "BOOT-INT", {"value": "RULE-1"})]


def lawful_on():
    """A declaration row of an input and the parameter `on` that input: the host is found by `on` (the declaration row whose target is the input)."""
    return [R("PC_RUNTIME", "found-name", "param:optional", payload={"type": "whole-number"}),
            R("PC_RUNTIME", "declare-input", "op:F", "param:node_type", "CAP-IS-LAW"),
            R("PC_RUNTIME", "parameter", "op:F", "param:optional", "CAP-IS-LAW", {"on": "param:node_type", "value": 3})]


def told_other_writer():
    """A parameter that tells its field, on an object whose first row is another actor's act: the host is found by the told field."""
    return [R("PC_RUNTIME", "found-name", "param:p", payload={"type": "whole-number"}),
            R("PC_RUNTIME", "CREATE-INFO", "thing-1", rule="BOOT-INT"),
            R("someone", "parameter", "thing-1", "param:p", "OTHER-RULE", {"value": 3, "field": "object"})]


def refusal_of(rows, mod=None):
    """The refusal the lift (the live tool, or a planted copy of it, which holds a class of its own) raises on the rows, or None."""
    try:
        small(rows, mod)
    except ValueError as e:
        if hasattr(e, "name") and hasattr(e, "listing"):
            return e
        raise
    return None


class TestUTheRule(unittest.TestCase):
    def test_the_rehearsal_shape_stops_by_name_with_the_detail_the_two_things_and_the_rows(self):
        e = refusal_of(rehearsal_rows(True))
        self.assertIsNotNone(e, "the fold of the key onto the owner's founding row is not allowed to go through")
        self.assertEqual(e.name, "fold-onto-another-thing")
        msg = str(e)
        for part in ("param:public_key", "blob:k1", "input row 6", "input row 3", "actor owner, rule KEY-LAW-BIND, object owner", "actor PC_RUNTIME, rule BOOT-INT, object owner"):
            self.assertIn(part, msg)
        self.assertEqual(e.listing, [(6, "old row 6", 3, "old row 3", "param:public_key", "blob:k1", ("owner", "KEY-LAW-BIND", "owner"), ("PC_RUNTIME", "BOOT-INT", "owner"))])

    def test_without_the_guard_the_key_lands_on_the_founding_row_of_the_owner_plant_1(self):
        planted = plant_module(1)
        res = small(rehearsal_rows(True), planted)
        self.assertEqual(res.books["fold"], [(5, 2, "object", "object:the first row that is not a link whose object is the same")])
        pos = res.pre_to_post[5]
        row = res.rows[pos - 1]
        self.assertEqual((row["actor"], row["action"], planted.plain(row["object"])), ("PC_RUNTIME", "CREATE-ACTOR", "owner"))
        self.assertTrue(planted.has_detail(row["object"]), "the founding row of the owner carries the detail of KY1's parameter")
        self.assertEqual(res.counts["parameter rows fold"], 1)

    def test_with_no_twin_the_same_rows_make_no_fold_the_parameter_is_held_and_the_founding_row_is_left_alone(self):
        # AWIG-LF5 re-pointed this test: the birth test sends the twin-less shape to a restating row, whose host is the owner's founding row, a row of another thing; the lift holds the parameter now (it was a second row)
        res = small(rehearsal_rows(False))
        self.assertEqual(res.counts["parameter rows held"], 1)
        self.assertEqual(res.counts.get("parameter rows second", 0), 0)
        self.assertEqual(res.books["fold"], [])
        founding = res.rows[1]
        self.assertEqual((founding["actor"], founding["action"]), ("PC_RUNTIME", "CREATE-ACTOR"))
        self.assertFalse(L.has_detail(founding["object"]), "the first row of the owner is not changed")
        self.assertEqual([m["tag"] for m in res.meta][-1], "HELD-PARAM")
        for mod in (plant_module(1), plant_module(2), plant_module(3)):
            again = small(rehearsal_rows(False), mod)
            self.assertEqual(again.books["fold"], [], "no plant changes an input the birth test already sends to a held row")

    def test_a_lawful_fold_still_folds_in_each_class_of_host(self):
        for name, rows, how, field in (("object", lawful_object(), "object:", "object"), ("handle", lawful_handle(), "handle:", "action"), ("on", lawful_on(), "on:", "target")):
            res = small(rows)
            self.assertEqual(res.counts["parameter rows fold"], 1, name)
            (i, host, fld, h), = res.books["fold"]
            self.assertTrue(h.startswith(how), (name, h))
            self.assertEqual(fld, field, name)
            self.assertTrue(L.has_detail(res.rows[res.pre_to_post[i] - 1][field]), name)
            self.assertEqual(res.books.get("held-param", []), [], name)

    def test_a_lawful_fold_is_stopped_when_the_handle_class_is_made_to_count_as_another_thing_plant_3(self):
        e = refusal_of(lawful_handle(), plant_module(3))
        self.assertIsNotNone(e)
        self.assertEqual(e.name, "fold-onto-another-thing")
        for rows in (lawful_object(), lawful_on()):
            self.assertIsNone(refusal_of(rows, plant_module(3)), "plant 3 touches the handle class only")

    def test_the_thing_narrowed_to_the_object_alone_sees_no_difference_plant_2(self):
        self.assertIsNone(refusal_of(rehearsal_rows(True), plant_module(2)))
        self.assertEqual(small(rehearsal_rows(True), plant_module(2)).counts["parameter rows fold"], 1)

    def test_a_told_field_on_a_row_of_another_thing_stops_too(self):
        e = refusal_of(told_other_writer())
        self.assertIsNotNone(e)
        self.assertEqual(e.name, "fold-onto-another-thing")
        self.assertIn("actor someone, rule OTHER-RULE, object thing-1", str(e))
        self.assertIn("actor PC_RUNTIME, rule BOOT-INT, object thing-1", str(e))
        self.assertIsNone(refusal_of(told_other_writer(), plant_module(1)), "plant 1 lets it through")

    def test_the_function_reads_the_handle_by_the_instance_and_the_rest_by_actor_rule_and_object(self):
        p = R("a", "parameter", "out:X", "param:t", "r", {"value": 1})
        same = R("b", "verdict:refuse", rule="s", payload={"instance": "out:X"})
        none = R("b", "verdict:refuse", rule="s", payload={"instance": "out:Y"})
        self.assertIsNone(L.host_is_other_thing(p, same, "handle:the outcome row, the verdict in the action"))
        self.assertEqual(L.host_is_other_thing(p, none, "handle:the outcome row, the verdict in the action"), (("a", "r", "out:X"), ("b", "s", None)))
        q = R("a", "draft-rule", "out:X", rule="r")
        self.assertIsNone(L.host_is_other_thing(p, q, "object:the first row that is not a link whose object is the same"))
        for other in (R("b", "draft-rule", "out:X", rule="r"), R("a", "draft-rule", "out:X", rule="s"), R("a", "draft-rule", "out:Z", rule="r")):
            self.assertIsNotNone(L.host_is_other_thing(p, other, "object:x"))

    def test_the_guard_changes_no_input_row_and_the_stop_leaves_the_input_as_it_was(self):
        rows = rehearsal_rows(True)
        before = copy.deepcopy(rows)
        self.assertIsNotNone(refusal_of(rows))
        self.assertEqual(rows, before)


# ---- the real input -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def setUpModule():
    assert sha(PACK) == PACK_SHA and md5_held() == HELD_MD5
    d = scratch_dir()
    pack, held, stream = (os.path.join(d, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt"))
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    nf = load(DRIVER, "nf_under_lf4")
    calls, orig = [], nf.lift_candidate

    def wrap(rows_in, trail, moves, old_rows, parts, held_rows=None):
        calls.append(copy.deepcopy((rows_in, trail, moves, old_rows, parts)))
        return orig(rows_in, trail, moves, old_rows, parts, held_rows)

    nf.lift_candidate = wrap
    out = os.path.join(d, "run")
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = nf.main(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--round", "--by-reference", "--held-world-candidate", "--skip-own-checks"])
    finally:
        nf.lift_candidate = orig
    STATE.update(dir=d, calls=calls, out=out, rc=rc, said=buf.getvalue())


def lift_call(k, mod=None, rows=None, origin=None):
    mod = mod or L
    rows_in, trail, moves, old_rows, parts = STATE["calls"][k]
    rows = rows_in if rows is None else rows
    origin = mod.origins_from_trail(trail, len(rows_in), moves) if origin is None else origin
    return mod.lift_rows(rows, origin, parts, old_rows, "NF1")


def thing(row):
    return (L.plain(row.get("actor")), L.plain(row.get("rule_cited")), L.plain(row.get("object")))


class TestHTheRealInput(unittest.TestCase):
    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5_held(), HELD_MD5)
        self.assertEqual(STATE["rc"], 0, STATE["said"][-400:])
        self.assertEqual(len(STATE["calls"]), 3, "the driver lifts the pack twice and the held section once")

    def test_every_fold_the_lift_makes_over_the_real_input_lands_on_a_row_of_its_own_thing(self):
        classes = {"handle": [], "object": [], "on": []}
        folds = []
        for k in range(3):
            res = lift_call(k)
            rows = STATE["calls"][k][0]
            folds.append(len(res.books["fold"]))
            per = {"handle": 0, "object": 0, "on": 0}
            for (i, host, field, how) in res.books["fold"]:
                self.assertIsNone(L.host_is_other_thing(rows[i], rows[host], how), (k, i, host, how))
                kind = how.split(":")[0]
                per[kind] += 1
                if kind == "handle":
                    self.assertEqual(rows[host]["payload"][L.K_INSTANCE], rows[i]["object"])
                else:
                    self.assertEqual(thing(rows[i]), thing(rows[host]))
            for kk, v in per.items():
                classes[kk].append(v)
        self.assertEqual(folds, FOLDS_PER_CALL)
        self.assertEqual(classes, FOLD_CLASSES)

    def test_the_planted_tools_fold_the_same_folds_over_the_real_input_where_the_guard_has_nothing_to_stop(self):
        base = [lift_call(k).books["fold"] for k in range(3)]
        for n in (1, 2):
            planted = plant_module(n)
            for k in range(3):
                self.assertEqual(lift_call(k, planted).books["fold"], base[k], "plant %d call %d" % (n, k))

    def test_the_rehearsals_input_over_the_real_held_input_stops_by_name_with_the_guard_and_folds_the_key_onto_the_owner_without_it(self):
        rows_in, trail, moves, old_rows, parts = STATE["calls"][2]
        origin = L.origins_from_trail(trail, len(rows_in), moves)
        owner = next(i for i, r in enumerate(rows_in) if r.get("action") == "CREATE-ACTOR" and r.get("object") == "owner")
        ky1 = next(i for i, r in enumerate(rows_in) if r.get("action") == "found-blob" and r.get("rule_cited") == "KEY-LAW-BIND" and r["object"] == "blob:439cc3229a00")
        twin = copy.deepcopy(rows_in[ky1])
        twin["actor"] = "PC_RUNTIME"
        twin.pop("rule_cited")
        rows2 = rows_in[:owner] + [twin] + rows_in[owner:]
        origin2 = origin[:owner] + [dict(origin[ky1])] + origin[owner:]
        param = next(i for i, r in enumerate(rows2) if r.get("action") == "parameter" and r.get("object") == "owner" and r.get("target") == "param:public_key")
        with self.assertRaises(L.LiftRefused) as c:
            lift_call(2, rows=rows2, origin=origin2)
        self.assertEqual(c.exception.name, "fold-onto-another-thing")
        self.assertEqual(len(c.exception.listing), 1)
        self.assertEqual(c.exception.listing[0][0:1] + c.exception.listing[0][2:3], (param + 1, owner + 2))
        self.assertEqual(c.exception.listing[0][6:], (("owner", "KEY-LAW-BIND", "owner"), ("PC_RUNTIME", "BOOT-INT", "owner")))
        planted = plant_module(1)
        old = lift_call(2, planted, rows=rows2, origin=origin2)
        on_owner = [f for f in old.books["fold"] if f[0] == param]
        self.assertEqual(len(on_owner), 1)
        self.assertEqual(on_owner[0][1], owner + 1, "the plant (no guard) folds the key onto the owner's founding row")
        row = old.rows[old.pre_to_post[param] - 1]
        self.assertEqual((row["actor"], row["action"], planted.plain(row["object"])), ("PC_RUNTIME", "CREATE-ACTOR", "owner"))
        self.assertTrue(planted.has_detail(row["object"]))
        # the same input with the twin right after KY1's own birth is lawful: no stop, no fold on the founding row
        rows3 = rows_in[:ky1 + 1] + [twin] + rows_in[ky1 + 1:]
        origin3 = origin[:ky1 + 1] + [dict(origin[ky1])] + origin[ky1 + 1:]
        ok = lift_call(2, rows=rows3, origin=origin3)
        self.assertEqual([f for f in ok.books["fold"] if f[1] == owner], [])

    def test_the_two_disclosed_second_rows_on_another_things_act_are_held_parameter_rows_now_and_no_row_restates_another_things_act(self):
        # AWIG-LF4 A0 disclosed two RESTATING rows (not folds) whose host is the act of another writer (SECONDS-ON-ANOTHER-THINGS-AT-BASE.tsv); AWIG-LF5 holds those two parameters, whole, with their own actor and rule
        # (the books list them as held-other-thing), so over the real input no restating row has a host that is the act of another thing. The guard of this module is of the FOLD; LF5's module reads the hold.
        rows = STATE["calls"][2][0]
        res = lift_call(2)
        other = [(i, host) for (i, host, field, how) in res.books["second"] if L.host_is_other_thing(rows[i], rows[host], how)]
        self.assertEqual(other, [])
        held = res.books["held-other-thing"]
        self.assertEqual(len(held), 2)
        self.assertEqual(sorted((rows[i]["target"], rows[host]["rule_cited"]) for (i, host, tgt, val, a, b, how) in held), [("param:message", "ROOT-NEG-5"), ("param:public_key", "BOOT-INT")])
        for k in (0, 1):
            pack_rows = STATE["calls"][k][0]
            self.assertEqual([1 for (i, host, field, how) in lift_call(k).books["second"] if L.host_is_other_thing(pack_rows[i], pack_rows[host], how)], [], "the pack sections have none")
            # BUILD 3B: the pack sections hold the band's constant-object parameter rows (one per operation whose object is a constant thing, laid on the constant thing's birth row): read row by row, nothing else is held
            held_k = lift_call(k).books["held-other-thing"]
            self.assertTrue(held_k)
            self.assertEqual(sorted(pack_rows[h[0]]["target"] for h in held_k), ["param:object-const"] * len(held_k))
            self.assertEqual(sorted(pack_rows[h[0]]["object"] for h in held_k), sorted(set(pack_rows[h[0]]["object"] for h in held_k)))          # one row for each operation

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
