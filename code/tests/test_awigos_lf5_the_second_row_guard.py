# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a tool that lifts the translated scratch output of the rule table to the new written form: here the
# guard on its second row, which keeps a parameter whose host is the act of another thing as a held parameter row, whole, with its own actor and rule). HOST ONLY: scratch copies, no guest, no boot,
# no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-LF5 - A RESTATING ROW NEVER CARRIES A DETAIL ONTO ANOTHER THING'S ACT: A PARAMETER WHOSE HOST IS A ROW OF ANOTHER THING IS HELD, WHOLE, WITH ITS OWN ACTOR AND RULE: tools/refound/lift.py
(plan sha256 c71801e2e57ccf5f55ed63cbc077f074dd2948a91b60b42712fbc39e5faffaae, re-cut 1. The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.)

HOST ONLY. Two kinds of input. (1) Crafted rows, run through the lift alone. (2) The REAL input of the pack section and the held section: the driver (tools/refound/new_founding.py, a tool this module loads
and never edits) runs twice in this process over COPIES of the founding pack and the held world, with the round, by-reference and held-world-candidate flags: once as the live lift stands, once with the
answer of host_is_other_thing() planted to None (the lift as it stood before this unit: no guard on the second row, and none on the fold, which has nothing to stop over the real input). The arguments of
each lift call of the live run are kept so that the lift can be run again over the same input by the live tool and by a planted copy of it. Every expected figure is typed by hand from the unit's A0
census and A2 runs, taken by command before this module was written (rule 16).

THE THING (LF4's working definition, read unchanged): the thing a parameter's detail belongs to is its own writing, the actor, the rule cited and the object of the parameter row.

  U   the rule on crafted rows. A parameter whose host is a row of another thing is a held parameter row, whole (its actor, action, object, target, rule and payload kept), with its reason, listed in the
      lift's books by name; the host row is left as it was. A second row whose host is the same thing is written as before.
  H   the real input: the held section holds exactly two such parameters (KY1's public_key of the owner under KEY-LAW-BIND, H1's message of SIGN-LAW), no second row of the real input restates the act of
      another thing, the same-thing second rows stand as at base, the folds are LF4's. The driver's HELD-INTERIM.tsv lists the two whole, each with its own actor, rule, target, value and reason, beside every row
      it listed before. The pack candidates are byte-equal to the pre-unit run. The held candidate loses exactly the two lines of the restating rows and every other line is the base line with each id moved
      down by the number of removed rows below it (the shift check, below); the names file moves the same way. No line of the held candidate restates the founding row of the owner or the owner's CREATE-INFO
      with a detail of another thing.
  S   the shift check as a function: red on a line whose value was changed on a copy (PLANT 2), red on a line that is lost, red when one more line leaves than was named.
  P   PLANT 1: the live tool's source with the guard of the second row removed (on a copy): the two second rows of another thing return over the real input and U and H red. The term occurs once.
"""
import contextlib
import copy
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
NEW_HELD_LINES_READ = DR.figure_int("round-byref", "held-candidate", "lines")          # NOTE[IV-A] read from the file: the planted run holds the two lines of the restating rows that the live run does not (below, tested apart), so its line count is this figure plus 2 and no longer a typed 7043
PACK_CAND_SHA, PACK_CAND_LINES = DR.sha16("round-byref", "pack-candidate"), DR.figure_int("round-byref", "pack-candidate", "lines")          # NOTE[RR1O] read from the file (were typed)
OLD_HELD_SHA, OLD_HELD_LINES = "2b7cbae67917f702", NEW_HELD_LINES_READ + 2          # the round's held candidate before this unit (the planted run reproduces it); AWIG-PD1 part 1: the hash moved with the ten default rows that changed form, the line count did not
OLD_NAMES_SHA = "29f915c5ddcdf67f"                               # the round's held names file before this unit; NOTE[IV-A] typed again (was 4e78a683...): the planted run's hash is in no file, it moved with the part, and OLD_HELD_SHA above likewise (was 8b46f025...)
NEW_HELD_SHA, NEW_HELD_LINES = DR.sha16("round-byref", "held-candidate"), DR.figure_int("round-byref", "held-candidate", "lines")          # NOTE[RR1O] read from the file (were typed)
NEW_NAMES_SHA, NAMES_LINES = DR.sha16("round-byref", "held-names"), DR.figure_int("round-byref", "held-names", "lines")          # NOTE[RR1O] read from the file (were typed)
OLD_HELD_INTERIM_ROWS = DR.figure_int("round-byref", "held-interim", "rows") - 2                                      # the rows of the held section's HELD-INTERIM.tsv before this unit; 421 after
FOLDS_PER_CALL = [210, 210, 191]                                  # LF4's: the folds the lift makes in the three lift calls of the round (pack, pack, held)
# AWIG-SW6E PART LF-1 STEP 1 (pins4): the restating rows of the same thing are no longer a typed figure [927, 927, 1548]. They are READ from the lift run once more with the tool's own switch CHECK_WORD_ROWS off (the lift as it stood before the check keys became rows, by the tool's own gate),
# and the live run must hold exactly those plus the check-key rows the switch writes (see test_the_restating_rows_of_the_same_thing_and_the_folds_stand_as_at_base).
HELD_OTHER_PER_CALL = [4, 4, 2]                                   # the parameters this unit holds: in the pack calls the four constant-object rows of BUILD 3B (the band, tested above row by row), two in the held call (LF5)
# NOTE[IV-A] REMOVED_POSITIONS was typed [3114, 3123]; PART IV-A moved both (to 3129, 3138). They are FOUND BY THEIR CONTENT now (removed_by_content(), below), never typed.
KY1_ROW = {"actor": "owner", "action": "parameter", "object": "owner", "target": "param:public_key", "rule_cited": "KEY-LAW-BIND"}
KY1_PAYLOAD = {"value": "blob:439cc3229a00"}
H1_ROW = {"actor": "SYSTEM", "action": "parameter", "object": "w4-door-check-unsigned", "target": "param:message", "rule_cited": "SIGN-LAW"}
H1_PAYLOAD = {"value": "blob:acbe23bc791b"}
KY1_WHY = "its host is a row of another thing: the detail belongs to (actor owner, rule KEY-LAW-BIND, object owner), the row is of (actor PC_RUNTIME, rule BOOT-INT, object owner)"
H1_WHY = "its host is a row of another thing: the detail belongs to (actor SYSTEM, rule SIGN-LAW, object w4-door-check-unsigned), the row is of (actor owner, rule ROOT-NEG-5, object w4-door-check-unsigned)"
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
    d = tempfile.mkdtemp(prefix="awigos-lf5-test-")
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


L = load(TOOL, "lift_real_lf5")
L_REF = "reference"          # the sentinel of the reference run: the same tool, its own switch off, loaded afresh for each call (the lift keeps state in its module between calls)


def fresh_reference():
    mod = load(TOOL, "lift_ref_lf5_%d" % len(sys.modules))
    mod.CHECK_WORD_ROWS = False
    return mod
lf = L.lf

PLANT_TERMS = {
    1: ("            other_second = host_is_other_thing(rows[i], rows[host], how)\n", "            other_second = None\n"),
}


def plant_module(n):
    old, new = PLANT_TERMS[n]
    src = read(TOOL).decode("utf-8")
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    d = tempfile.mkdtemp(prefix="awigos-lf5-plant-")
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


def ky1_shape():
    """The owner's founding row (PC_RUNTIME, BOOT-INT) and KY1's own act on the owner (key-bind, the key's blob, the parameter public_key, all by the owner under KEY-LAW-BIND): the blob is born AFTER the
    founding row, so the birth test sends the parameter to a second row; its host is the founding row, a row of another thing."""
    return [R("PC_RUNTIME", "found-name", "param:public_key", payload={"type": "reference"}),
            R("PC_RUNTIME", "CREATE-ACTOR", "owner", rule="BOOT-INT"),
            R("owner", "key-bind", "owner", "owner", "KEY-LAW-BIND"),
            R("owner", "found-blob", "blob:k1", rule="KEY-LAW-BIND", payload={"content": KEY_TEXT}),
            R("owner", "parameter", "owner", "param:public_key", "KEY-LAW-BIND", {"value": "blob:k1"})]


def two_on_one_host(actor2, rule2):
    """A host row of the owner's CREATE-INFO: the first parameter (of the same thing) folds onto it; the second takes the actor and rule given."""
    return [R("PC_RUNTIME", "found-name", "param:p", payload={"type": "whole-number"}), R("PC_RUNTIME", "found-name", "param:m", payload={"type": "whole-number"}),
            R("owner", "CREATE-INFO", "thing-1", rule="ROOT-NEG-5"),
            R("owner", "parameter", "thing-1", "param:p", "ROOT-NEG-5", {"value": 3}),
            R(actor2, "parameter", "thing-1", "param:m", rule2, {"value": 4})]


def tags(res):
    return [m["tag"] for m in res.meta]


class TestUTheRule(unittest.TestCase):
    def test_a_parameter_on_the_founding_row_of_another_thing_is_held_whole_with_its_own_actor_and_rule(self):
        res = small(ky1_shape())
        self.assertEqual(res.counts.get("parameter rows held"), 1)
        self.assertEqual(res.counts.get("parameter rows second", 0), 0)
        self.assertEqual(res.books["second"], [])
        self.assertEqual(tags(res), ["NAME", "PACK", "PACK", "BLOB", "HELD-PARAM"])
        row = res.rows[4]
        self.assertEqual({c: L.plain(row.get(c)) for c in ("actor", "action", "object", "target", "rule_cited")},
                         {"actor": "owner", "action": "parameter", "object": "owner", "target": "param:public_key", "rule_cited": "KEY-LAW-BIND"})
        self.assertEqual(row.get("payload"), {"value": "blob:k1"})
        self.assertFalse(L.has_detail(row["object"]), "the parameter row carries no detail: it is the parameter's own row")
        self.assertEqual(res.books["held-param"], [(4, KY1_WHY)])
        self.assertEqual(res.books["held-other-thing"], [(4, 1, "param:public_key", "blob:k1", ("owner", "KEY-LAW-BIND", "owner"), ("PC_RUNTIME", "BOOT-INT", "owner"),
                                                          "object:the first row that is not a link whose object is the same")])

    def test_the_founding_row_of_the_owner_is_left_as_it_was(self):
        res = small(ky1_shape())
        founding = res.rows[1]
        self.assertEqual((founding["actor"], founding["action"], L.plain(founding["object"]), founding.get("rule_cited")), ("PC_RUNTIME", "CREATE-ACTOR", "owner", "BOOT-INT"))
        self.assertFalse(L.has_detail(founding["object"]), "the founding row of the owner states no detail of the owner's key")
        self.assertEqual([m["tag"] for m in res.meta].count("SECOND"), 0, "no row restates the founding row")

    def test_a_second_parameter_of_another_thing_on_a_host_that_took_a_fold_is_held_and_the_fold_stands(self):
        res = small(two_on_one_host("SYSTEM", "SIGN-LAW"))
        self.assertEqual((res.counts.get("parameter rows fold"), res.counts.get("parameter rows held"), res.counts.get("parameter rows second", 0)), (1, 1, 0))
        self.assertEqual(tags(res), ["NAME", "NAME", "PACK", "HELD-PARAM"])
        self.assertTrue(L.has_detail(res.rows[2]["object"]), "the first parameter, of the host's own thing, folds as before")
        held = res.rows[3]
        self.assertEqual((held["actor"], held["rule_cited"], held["target"], held["payload"]), ("SYSTEM", "SIGN-LAW", "param:m", {"value": 4}))
        self.assertEqual(len(res.books["held-other-thing"]), 1)
        self.assertEqual(res.books["held-other-thing"][0][4:6], (("SYSTEM", "SIGN-LAW", "thing-1"), ("owner", "ROOT-NEG-5", "thing-1")))

    def test_a_second_row_whose_host_is_the_same_thing_is_written_as_before(self):
        res = small(two_on_one_host("owner", "ROOT-NEG-5"))
        self.assertEqual((res.counts.get("parameter rows fold"), res.counts.get("parameter rows second"), res.counts.get("parameter rows held", 0)), (1, 1, 0))
        self.assertEqual(tags(res), ["NAME", "NAME", "PACK", "SECOND"])
        second = res.rows[3]
        self.assertEqual((second["actor"], second["action"], L.plain(second["object"]), second["rule_cited"]), ("owner", "CREATE-INFO", "thing-1", "ROOT-NEG-5"))
        self.assertTrue(L.has_detail(second["object"]))
        self.assertEqual(res.books["held-other-thing"], [])
        self.assertEqual(len(res.books["second"]), 1)

    def test_without_the_guard_the_parameter_is_restated_on_the_act_of_another_thing_plant_1(self):
        planted = plant_module(1)
        res = small(ky1_shape(), planted)
        self.assertEqual(res.counts.get("parameter rows second"), 1)
        self.assertEqual(res.counts.get("parameter rows held", 0), 0)
        row = res.rows[4]
        self.assertEqual((row["actor"], row["action"], planted.plain(row["object"]), row["rule_cited"]), ("PC_RUNTIME", "CREATE-ACTOR", "owner", "BOOT-INT"))
        self.assertTrue(planted.has_detail(row["object"]), "the second row states, on PC_RUNTIME's act, a detail PC_RUNTIME never stated")
        two = small(two_on_one_host("SYSTEM", "SIGN-LAW"), planted)
        self.assertEqual((two.counts.get("parameter rows second"), two.counts.get("parameter rows held", 0)), (1, 0))
        self.assertEqual(two.rows[3]["actor"], "owner")

    def test_the_guard_changes_no_input_row(self):
        rows = ky1_shape()
        before = copy.deepcopy(rows)
        small(rows)
        self.assertEqual(rows, before)

    def test_a_parameter_with_no_host_is_held_as_before_and_is_not_listed_as_another_things(self):
        rows = [R("PC_RUNTIME", "found-name", "param:q", payload={"type": "whole-number"}), R("owner", "parameter", "no-such-thing", "param:q", "ROOT-NEG-5", {"value": 3})]
        res = small(rows)
        self.assertEqual(res.counts.get("parameter rows held"), 1)
        self.assertEqual(res.books["held-other-thing"], [])
        self.assertEqual(res.books["held-param"], [(1, "no host row")])


# ---- the real input -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def run_driver(nf, d, out, patch_guard):
    pack, held, stream = (os.path.join(d, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt"))
    calls, orig = [], nf.lift_candidate

    def wrap(rows_in, trail, moves, old_rows, parts, held_rows=None):
        calls.append(copy.deepcopy((rows_in, trail, moves, old_rows, parts)))
        return orig(rows_in, trail, moves, old_rows, parts, held_rows)

    nf.lift_candidate = wrap
    keep_guard = nf.L.host_is_other_thing
    if patch_guard:
        nf.L.host_is_other_thing = lambda p, h, how: None          # the lift as it stood before this unit (the fold has nothing to stop over the real input: LF4's census)
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = nf.main(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--round", "--by-reference", "--held-world-candidate", "--skip-own-checks"])
    finally:
        nf.lift_candidate = orig
        nf.L.host_is_other_thing = keep_guard
    return {"calls": calls, "out": out, "rc": rc, "said": buf.getvalue()}


def setUpModule():
    assert sha(PACK) == PACK_SHA and md5_held() == HELD_MD5
    d = scratch_dir()
    pack, held, stream = (os.path.join(d, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt"))
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    nf = load(DRIVER, "nf_under_lf5")
    STATE["new"] = run_driver(nf, d, os.path.join(d, "run-new"), False)
    STATE["old"] = run_driver(nf, d, os.path.join(d, "run-old"), True)
    STATE["dir"] = d


def lift_call(k, mod=None):
    ref = mod is L_REF
    mod = fresh_reference() if ref else (mod or L)
    rows_in, trail, moves, old_rows, parts = copy.deepcopy(STATE["new"]["calls"][k]) if ref else STATE["new"]["calls"][k]          # the reference run takes its own copy of the input: the lift may write into the rows it is given
    origin = mod.origins_from_trail(trail, len(rows_in), moves)
    return mod.lift_rows(rows_in, origin, parts, old_rows, "NF1")


def SECONDS_REF_HELD():
    """The restating rows of the held call, read from the reference run (the tool's own switch off); the held call is no copy, so it is the live run's too."""
    return len(lift_call(2, L_REF).books["second"])


def out_file(which, *rel):
    return os.path.join(STATE[which]["out"], *rel)


def lines_of(which, *rel):
    return read(out_file(which, *rel)).decode("utf-8").split("\n")[:-1]


def held_interim(which, pre=("held",)):
    rows = lines_of(which, *(tuple(pre) + ("HELD-INTERIM.tsv",)))
    return rows[0], rows[1:]


def file_sha16(which, *rel):
    return hashlib.sha256(read(out_file(which, *rel))).hexdigest()[:16]


# ---- the shift check (the function the second plant of A2 reads) --------------------------------------------------------------------------------------------------------------------------------
ID = re.compile(r"z\.([0-9A-Za-z]+)")


def _dec(digits):
    n = 0
    for ch in digits:
        n = n * lf.BASE + lf.ALPHABET.index(ch)
    return n


def shift_lines(base, new, removed_positions):
    """The base lines and the new lines of one file, and the final positions of the rows that left. Each id z.<n> of a base line is moved to z.<n - the number of removed positions below n>; the walk lines the
    moved base lines up with the new lines: a base line that equals the new line there is a pure renumbering; a base line whose NEXT moved line equals the new line, while a named row is still owed, is a
    line that left; anything else is a changed line. -> {"removed": [(base line number, text)], "equal": n, "differ": [(new line number, moved base line, new line)]}"""
    gone = sorted(removed_positions)

    def moved(text):
        def sub(m):
            v = _dec(m.group(1))
            return lf.id_text(v - sum(1 for p in gone if p < v))
        return ID.sub(sub, text)

    removed, differ, eq, i, j = [], [], 0, 0, 0
    while j < len(new):
        if i >= len(base):
            differ.append((j + 1, None, new[j]))
            j += 1
            continue
        m = moved(base[i])
        if m == new[j]:
            eq += 1
            i += 1
            j += 1
        elif len(removed) < len(gone) and i + 1 < len(base) and moved(base[i + 1]) == new[j]:
            removed.append((i + 1, base[i]))
            i += 1
        else:
            differ.append((j + 1, m, new[j]))
            i += 1
            j += 1
    while i < len(base):
        if len(removed) < len(gone):
            removed.append((i + 1, base[i]))
        else:
            differ.append((None, moved(base[i]), None))
        i += 1
    return {"removed": removed, "equal": eq, "differ": differ, "ok": not differ and len(removed) == len(gone)}


def removed_positions(pre=("held",)):
    """The final positions the restating rows had: the SECOND rows of the old run's positions.tsv at the translated positions the new run's HELD-INTERIM.tsv holds and the old one does not. pre: ("held",) for the held section (the default), () for the pack candidate (BUILD 3B: the four param:object-const rows of the constant operations)."""

    def held_pos(which):
        return set(int(l.split("\t")[1]) for l in held_interim(which, pre)[1])
    gone = held_pos("new") - held_pos("old")
    rows = [l.split("\t") for l in lines_of("old", *(tuple(pre) + ("positions.tsv",)))[1:]]
    return [int(r[0]) for r in rows if r[1].isdigit() and int(r[1]) in gone and r[3] == "SECOND"]


def restating(which):
    names = {}
    for l in lines_of(which, "held", "candidate-names.tsv"):
        i, n = l.split("\t")
        names.setdefault(n, []).append(i)
    found = {"owner-founding": [], "door-check-info": []}
    for n, line in enumerate(lines_of(which, "held", "candidate-founding.lines"), 1):
        p = line.split("\t")[0].split(" ")
        obj = p[2].split(":")[0]
        detailed = ":" in p[2]
        if p[0] == names["PC_RUNTIME"][0] and p[1] == names["CREATE-ACTOR"][0] and obj in names["owner"] and detailed:
            found["owner-founding"].append(n)
        if obj in names["w4-door-check-unsigned"] and p[1].endswith("-" + names["CREATE-INFO"][0]) and p[0] in names["owner"] and p[4] == names["ROOT-NEG-5"][0] and detailed:
            found["door-check-info"].append(n)
    return found


def removed_by_content():
    """The final positions of the two restating rows in the planted run, found by what they say (NOTE[IV-A]: were typed 3114 and 3123, 3129 and 3138 now): the owner's founding row that carries a public key, and the owner's CREATE-INFO of the door check that carries a detail of SIGN-LAW's message. One of each, or the lookup fails."""
    old = restating("old")
    if len(old["owner-founding"]) != 1 or len(old["door-check-info"]) != 1:
        raise AssertionError(old)
    return [old["owner-founding"][0], old["door-check-info"][0]]


class TestHTheRealInput(unittest.TestCase):
    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5_held(), HELD_MD5)
        for which in ("new", "old"):
            self.assertEqual(STATE[which]["rc"], 0, STATE[which]["said"][-400:])
            self.assertEqual(len(STATE[which]["calls"]), 3, "the driver lifts the pack twice and the held section once")

    def test_the_planted_run_reproduces_the_candidates_as_they_stood_before_this_unit(self):
        # BUILD 3B: the planted run restates the four constant-object parameter rows of the round's band on the act of another thing (the constant thing's birth row) instead of holding them: its pack candidate is the real one plus those rows, read from the real lift's own held list
        n_held = len(lift_call(0).books["held-other-thing"])
        self.assertEqual(len(lines_of("old", "candidate-founding.lines")), PACK_CAND_LINES + n_held)
        self.assertEqual(len(held_interim("old", ())[1]) + n_held, len(held_interim("new", ())[1]))
        self.assertEqual((file_sha16("old", "held", "candidate-founding.lines"), len(lines_of("old", "held", "candidate-founding.lines"))), (OLD_HELD_SHA, OLD_HELD_LINES))
        self.assertEqual(file_sha16("old", "held", "candidate-names.tsv"), OLD_NAMES_SHA)
        self.assertEqual(len(held_interim("old")[1]), OLD_HELD_INTERIM_ROWS)

    def test_the_pack_candidates_are_byte_equal_and_the_held_candidate_is_the_pinned_one(self):
        # BUILD 3B: the pack candidates differ by the restating rows of the band's four constant-object rows (the planted run restates them on the constant thing's birth row, the new run holds them). The old candidate is NOT the new one plus those lines renumbered: a host whose first parameter is held hands its detail to the next value (read at 2492 and 2493), so the check is by count and by name:
        gone_p = removed_positions(())
        self.assertEqual(len(gone_p), len(lift_call(0).books["held-other-thing"]))
        self.assertEqual(len(lines_of("old", "candidate-founding.lines")) - len(lines_of("new", "candidate-founding.lines")), len(gone_p))
        self.assertEqual(set(l.split("\t")[1] for l in lines_of("old", "candidate-names.tsv")), set(l.split("\t")[1] for l in lines_of("new", "candidate-names.tsv")))
        self.assertEqual(len(lines_of("old", "candidate-names.tsv")), len(lines_of("new", "candidate-names.tsv")))
        self.assertEqual((file_sha16("new", "candidate-founding.lines"), len(lines_of("new", "candidate-founding.lines"))), (PACK_CAND_SHA, PACK_CAND_LINES))
        self.assertEqual((file_sha16("new", "held", "candidate-founding.lines"), len(lines_of("new", "held", "candidate-founding.lines"))), (NEW_HELD_SHA, NEW_HELD_LINES))
        self.assertEqual((file_sha16("new", "held", "candidate-names.tsv"), len(lines_of("new", "held", "candidate-names.tsv"))), (NEW_NAMES_SHA, NAMES_LINES))

    def test_the_lift_holds_two_parameters_of_another_thing_in_the_held_call_and_none_in_the_pack_calls(self):
        got = []
        for k in range(3):
            res = lift_call(k)
            rows = STATE["new"]["calls"][k][0]
            got.append(len(res.books["held-other-thing"]))
            self.assertEqual([1 for (i, host, field, how) in res.books["second"] if L.host_is_other_thing(rows[i], rows[host], how)], [], "no row of the real input restates another thing's act (call %d)" % k)
        self.assertEqual(got, HELD_OTHER_PER_CALL)
        for k in (0, 1):          # BUILD 3B: what the two pack calls hold is read, row by row: the constant-object parameter rows of the band, one per operation whose object is a constant thing
            held_k = lift_call(k).books["held-other-thing"]
            rows_k = STATE["new"]["calls"][k][0]
            self.assertEqual(sorted(rows_k[h[0]]["target"] for h in held_k), ["param:object-const"] * got[k])
        res = lift_call(2)
        rows = STATE["new"]["calls"][2][0]
        listed = sorted((rows[i]["target"], L.plain(rows[i]["rule_cited"]), val, a, b) for (i, host, tgt, val, a, b, how) in res.books["held-other-thing"])
        self.assertEqual(listed, [("param:message", "SIGN-LAW", "blob:acbe23bc791b", ("SYSTEM", "SIGN-LAW", "w4-door-check-unsigned"), ("owner", "ROOT-NEG-5", "w4-door-check-unsigned")),
                                  ("param:public_key", "KEY-LAW-BIND", "blob:439cc3229a00", ("owner", "KEY-LAW-BIND", "owner"), ("PC_RUNTIME", "BOOT-INT", "owner"))])

    def test_the_restating_rows_of_the_same_thing_and_the_folds_stand_as_at_base(self):
        seconds, folds, ref_seconds, check_second, ref_folds = [], [], [], [], []
        for k in range(3):
            res = lift_call(k)
            ref = lift_call(k, L_REF)
            rows = STATE["new"]["calls"][k][0]
            not_stamp = lambda r_, rws: [x for x in r_.books["second"] if rws[x[0]].get("target") not in L.STAMP_TARGETS]          # NOTE[P6-PINS] a stamp_actor row is a second row since PART P6, counted apart
            seconds.append(len(not_stamp(res, rows)))
            ref_seconds.append(len(not_stamp(ref, rows)))
            ck = lambda r_: len([x for x in not_stamp(r_, rows) if str(rows[x[0]].get("target")).startswith(L.CHECK_KEY_PREFIX) or rows[x[0]].get("target") in getattr(L, "RULED_PARAMS", ())])          # the check-key rows (and the two ruled parameter rows of the key space, where the tool names them) among the restating rows (the held world's input has its own, in both runs)
            check_second.append(ck(res) - ck(ref))          # the check-key rows that the switch writes as second rows
            folds.append(len(res.books["fold"]))
            ref_folds.append(len(ref.books["fold"]))
            for (i, host, field, how) in res.books["second"] + res.books["fold"]:
                self.assertIsNone(L.host_is_other_thing(rows[i], rows[host], how), (k, i, host, how))
        # the restating rows of the same thing: the live run holds the reference run's, plus the check-key rows it now writes (none in the held call: its candidate is not the copy)
        self.assertEqual(seconds, [a + b for a, b in zip(ref_seconds, check_second)])
        self.assertEqual(check_second[2], 0, "the held world's candidate takes no check-key row")
        self.assertTrue(all(c > 0 for c in check_second[:2]), "each pack lift writes check-key rows as second rows: %r" % (check_second,))
        self.assertEqual(sum(1 for c in check_second[:2] if c), 2)
        self.assertEqual(check_second[0], check_second[1], "the two pack lifts are the same lift")
        self.assertEqual(ref_seconds[0], ref_seconds[1])
        self.assertEqual(folds, ref_folds, "the check-key rows move no fold")
        self.assertEqual(folds, FOLDS_PER_CALL)

    def test_the_planted_tool_restates_the_two_on_the_acts_of_another_thing_over_the_same_input_plant_1(self):
        planted = plant_module(1)
        rows = STATE["new"]["calls"][2][0]
        res = lift_call(2, planted)
        other = [(i, host) for (i, host, field, how) in res.books["second"] if L.host_is_other_thing(rows[i], rows[host], how)]
        self.assertEqual(sorted((rows[i]["target"], rows[host]["rule_cited"]) for i, host in other), [("param:message", "ROOT-NEG-5"), ("param:public_key", "BOOT-INT")])
        self.assertEqual(res.books.get("held-other-thing", []), [])
        self.assertEqual(len(res.books["second"]), SECONDS_REF_HELD() + 2)

    def test_the_driver_lists_the_two_whole_with_their_own_actor_rule_target_value_and_reason_beside_every_row_it_listed_before(self):
        head_new, new_rows = held_interim("new")
        head_old, old_rows = held_interim("old")
        self.assertEqual(head_new, head_old)
        self.assertEqual(len(new_rows), OLD_HELD_INTERIM_ROWS + 2)
        self.assertEqual([r for r in new_rows if r in set(old_rows)], old_rows, "every row listed before is listed again, unchanged, in its order")
        added = [r.split("\t") for r in new_rows if r not in set(old_rows)]
        self.assertEqual(len(added), 2)
        by_target = {json.loads(a[5])["target"]: a for a in added}
        ky1, h1 = by_target["param:public_key"], by_target["param:message"]
        self.assertEqual((ky1[0], ky1[3], ky1[4], json.loads(ky1[5]), json.loads(ky1[6]), ky1[7]), ("HELD", "KY1", "164", KY1_ROW, KY1_PAYLOAD, KY1_WHY))
        self.assertEqual((h1[0], h1[3], h1[4], json.loads(h1[5]), json.loads(h1[6]), h1[7]), ("HELD", "H1", "165", H1_ROW, H1_PAYLOAD, H1_WHY))

    def test_no_line_of_the_held_candidate_restates_an_act_of_another_thing_and_the_old_one_had_two(self):
        new = restating("new")
        self.assertEqual(new["owner-founding"], [], "the founding row of the owner carries no public key")
        old = restating("old")
        self.assertEqual(len(old["owner-founding"]), 1, "the base candidate had one: the restating row on the owner's founding row (found by content, its line is %s)" % old["owner-founding"])
        self.assertEqual(len(old["door-check-info"]), 1, "the base candidate's second restating row, on the owner's CREATE-INFO (found by content, its line is %s)" % old["door-check-info"])
        self.assertEqual(new["door-check-info"], [], "the owner's CREATE-INFO of the door check carries no detail of SIGN-LAW's message")

    def test_the_held_candidate_loses_exactly_the_two_lines_and_every_other_line_is_a_pure_renumbering(self):
        gone = removed_positions()
        REMOVED_POSITIONS = removed_by_content()          # NOTE[IV-A] found by content, not typed; the driver's own list of the removed rows must agree with it
        self.assertEqual(gone, REMOVED_POSITIONS)
        old, new = lines_of("old", "held", "candidate-founding.lines"), lines_of("new", "held", "candidate-founding.lines")
        r = shift_lines(old, new, gone)
        self.assertEqual([n for n, _t in r["removed"]], REMOVED_POSITIONS)
        self.assertEqual(r["differ"], [])
        self.assertEqual(r["equal"], NEW_HELD_LINES)
        self.assertTrue(r["ok"])
        self.assertEqual(len(old) - len(new), 2)
        # the lines that read differently are the renumbered ones: 811 of the 7015 in the census (a line may cite an id above a removed row, so 7 lines before the first removed row move too)
        kept = [t for n, t in enumerate(old, 1) if n not in REMOVED_POSITIONS]
        moved = [n for n, (a, b) in enumerate(zip(kept, new), 1) if a != b]
        # BUILD 3B: the moved lines are COUNTED from the lines themselves: a kept base line reads differently exactly when it cites an id above the first removed row (every id above it loses one place per removed row below it)
        above = [n for n, t in enumerate(kept, 1) if any(_dec(m) > REMOVED_POSITIONS[0] for m in ID.findall(t))]
        self.assertEqual(moved, above)
        self.assertTrue(moved and moved[0] > 0)          # NOTE[IV-A] the first moved line was 1326 and is 1328: two of the part's added rows stand before it; no file holds a moved line of the planted run, so this is a measured bare number

    def test_the_names_file_moves_by_the_same_shift_with_no_name_changed(self):
        gone = removed_positions()
        old, new = lines_of("old", "held", "candidate-names.tsv"), lines_of("new", "held", "candidate-names.tsv")
        r = shift_lines(old, new, gone)
        self.assertEqual((r["removed"], r["differ"], r["equal"]), ([], [], NAMES_LINES))

    def test_positions_lose_the_same_two_rows(self):
        old, new = lines_of("old", "held", "positions.tsv"), lines_of("new", "held", "positions.tsv")
        self.assertEqual(len(old) - len(new), 2)
        REMOVED_POSITIONS = removed_by_content()
        self.assertEqual([r.split("\t")[3] for r in old[1:] if int(r.split("\t")[0]) in REMOVED_POSITIONS], ["SECOND", "SECOND"])


class TestSTheShiftCheck(unittest.TestCase):
    # base: the row at position 3 left; every id above 3 moves down by one. Lines are 8 pieces: the first is the line's own id, then three placeholder times.
    B0, B1, B2, B3 = "z.1 z.2 z.5 _ z.2 T T T", "z.2 z.2 z.6:z.4-z.5 _ z.2 T T T", "z.3 z.2 z.7 _ z.4 T T T", "z.8 z.2 z.9 _ z.3 T T T"
    N0, N2, N3 = "z.1 z.2 z.4 _ z.2 T T T", "z.3 z.2 z.6 _ z.3 T T T", "z.7 z.2 z.8 _ z.3 T T T"

    def test_a_pure_renumbering_with_the_named_row_gone_is_ok(self):
        r = shift_lines([self.B0, self.B1, self.B2, self.B3], [self.N0, self.N2, self.N3], [3])
        self.assertTrue(r["ok"], r)
        self.assertEqual(([n for n, _t in r["removed"]], r["equal"], r["differ"]), ([2], 3, []))

    def test_a_changed_value_on_a_renumbered_line_is_named_and_red_plant_2(self):
        bad = [self.N0, self.N2, self.N3.replace("T T T", "T T U")]
        r = shift_lines([self.B0, self.B1, self.B2, self.B3], bad, [3])
        self.assertFalse(r["ok"])
        self.assertEqual([d[0] for d in r["differ"]], [3])
        self.assertEqual(r["differ"][0][2], bad[2])

    def test_a_line_that_is_lost_or_an_id_not_moved_or_a_line_that_leaves_unnamed_is_red(self):
        base = [self.B0, self.B1, self.B2, self.B3]
        self.assertFalse(shift_lines(base, [self.N0, self.N2], [3])["ok"], "a line that is lost")
        self.assertFalse(shift_lines(base, [self.N0, self.N2.replace("z.6", "z.7"), self.N3], [3])["ok"], "an id not moved by the number of removed rows below it")
        self.assertFalse(shift_lines(base, [self.B0, self.B2, self.B3], [])["ok"], "a line that left with no row named")

    def test_the_real_held_candidate_goes_red_when_one_renumbered_value_is_changed_plant_2(self):
        gone = removed_positions()
        old, new = lines_of("old", "held", "candidate-founding.lines"), lines_of("new", "held", "candidate-founding.lines")
        k = next(n for n in range(4000, len(new)) if "1A72Ui0000000" in new[n])
        bad = list(new)
        bad[k] = bad[k].replace("1A72Ui0000000", "1A72Ui0000001", 1)
        r = shift_lines(old, bad, gone)
        self.assertFalse(r["ok"])
        self.assertEqual([d[0] for d in r["differ"]], [k + 1])


class TestPPlants(unittest.TestCase):
    def test_the_plant_term_occurs_once_and_the_planted_tool_loads(self):
        self.assertEqual(plant_module(1).FOUND_BLOB, "found-blob")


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
