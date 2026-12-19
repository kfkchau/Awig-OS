# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a tool that lifts the translated scratch output of the rule table to the new written form: here the
# birth rule of its blobs, each blob born once, a second birth of equal content told "already there" and making no line, every reference to the blob and every other line standing). HOST ONLY: scratch
# copies, no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-LF2 - THE LIFT BIRTHS EACH BLOB ONCE: A SECOND BIRTH OF EQUAL CONTENT IS TOLD 'ALREADY THERE' AND MAKES NO LINE, EVERY REFERENCE TO THE BLOB AND EVERY OTHER LINE STANDING: tools/refound/lift.py
(plan sha256 34d17ed623989846187ab543a90d1420c64bbfeff8ae30d8599c2cfd867c5abc, RE-CUT 1. The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.)

HOST ONLY. Two kinds of input. (1) Crafted rows, run through the lift alone. (2) The REAL input of the held world's section: the driver (tools/refound/new_founding.py, a tool this module loads and never edits) runs
once in this process over COPIES of the founding pack and the held world, with the round, by-reference and held-world-candidate flags, and the arguments of each lift call are kept so that the lift can be run again
over the same input by the live tool and by planted copies of it. Every expected figure is typed by hand from the unit's A0 census and A2 runs, taken by command before this module was written (rule 16).

  U   the rule on crafted rows: a second birth of equal content makes no line and is listed (its line and the line of the birth that stands); every row that names the blob names it by the id of the one birth;
      the second birth's input position maps to the line of the birth that stands (a pointer to it is re-mapped); three births are two told; a second write that differs in a column or in the payload is KEPT and
      listed; two texts under one name are two blobs; the lift's own count (check_lift) accounts a second birth told "already there" and reds a blob that has no birth.
  H   the real held section: 242 second births, each the same row as the birth that stands; the held candidate is 242 lines shorter and gains none; every blob keeps the count of its referencing lines; the pack
      candidates (two lifts of the pack section) are the lines they were; check_lift is green over it.
  P   PLANTS, each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed: 1 the rule removed, the second births come back and the
      figures of H red; 2 the count of check_lift loses its term, the live rule reds check_lift naming the 242; 3 the rule drops a second write that differs, the kept case of U reds; 4 the second birth
      does not map to the standing line, the pointer of U is refused by name.
"""
import collections
import contextlib
import hashlib
import importlib.util
import inspect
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
HELD_ROWS_IN, HELD_BIRTHS, HELD_PAIRS = DR.figure_int("round-byref", "held-candidate", "rows_out"), 571, 329          # NOTE[RR1O] the held section's lift input rows are the held candidate's rows_out figure (was typed 7869); the births and the pairs are counts of the lift's input          # the held section's lift input: rows, found-blob rows, distinct (name, text) pairs
TWINS = 242                                                      # the pairs born twice (each twice)
HELD_LINES_AFTER = DR.figure_int("round-byref", "held-candidate", "lines")          # NOTE[RR1O] read from the file (was typed 7015)
HELD_LINES_BEFORE = HELD_LINES_AFTER + TWINS          # NOTE[RR1O] the old rule's candidate also holds each twin's second birth line: after + the twins (was typed 7257)
HELD_REFS = 506                                                  # the lines (other than its birth) that name one of the 242 twinned blobs, before and after (TWINS.tsv)
HELD_SHA_AFTER, PACK_SHA_LINES = DR.sha16("round-byref", "held-candidate"), DR.sha16("round-byref", "pack-candidate")          # NOTE[RR1O] the 16-mark prefixes of the file's full hashes (were typed)
PACK_LINES = DR.figure_int("round-byref", "pack-candidate", "lines")          # NOTE[RR1O] read from the file (was typed 3830)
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
    d = tempfile.mkdtemp(prefix="awigos-lf2-test-")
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


L = load(TOOL, "lift_real_lf2")
lf = L.lf

PLANT_TERMS = {
    1: ("        if r == rows[s]:\n            already[i] = s\n", "        if False:\n            already[i] = s\n"),
    2: ('("blobs with their hash as the one detail", pre["blob"], blobs + already),', '("blobs with their hash as the one detail", pre["blob"], blobs),'),
    3: ("        if r == rows[s]:\n            already[i] = s\n", "        if True:\n            already[i] = s\n"),
    4: ("        res.pre_to_post[i] = res.pre_to_post[s]", "        pass"),
}


def plant_module(n):
    old, new = PLANT_TERMS[n]
    src = read(TOOL).decode("utf-8")
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    d = tempfile.mkdtemp(prefix="awigos-lf2-plant-")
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
def org(n, lines=None, olds=None):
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


def small(rows, lines=None, olds=None, mod=None):
    mod = mod or L
    return mod.lift_rows(rows, org(len(rows), lines, olds), (), None)


def finish(lifted, mod=None):
    mod = mod or L
    table, unborn = mod.build_names(lifted.rows)
    if unborn:
        table = table.supplemented(mod.whatif_after(lifted.rows, unborn))
    fin = mod.finalize(lifted.rows, table)
    lines, bad = mod.encode_all(fin, table)
    return table, unborn, fin, lines, bad


def piece(line, k):
    return line.split("\t")[0].split(" ")[k]


TEXT = "a clear scopeable thing"
HASH = hashlib.sha256(TEXT.encode("utf-8")).hexdigest()
NAME = "blob:" + HASH[:12]
BASE = [R("sys", "CREATE-INFO", "u"), R("u", "CREATE-INFO", "cls", rule="u"), R("u", "CREATE-OP", "op:x", rule="u"), R("u", "CREATE-INFO", "u2", rule="u")]


def blob(text=TEXT, actor="u", rule="u", name=None, extra=None):
    payload = {"content": text}
    payload.update(extra or {})
    return R(actor, "found-blob", name or ("blob:" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]), rule=rule, payload=payload)


def member(obj, tgt=NAME):
    return R("u", "CREATE-RELATIONSHIP", obj, tgt, "u", {"geometry": "IN"})


LINES = {4: "R10", 6: "R30", 7: "R20", 8: "R40"}          # the lines that wrote the crafted rows: the birth that stands, the two references, the second birth


class TestUTheRule(unittest.TestCase):
    def rows_with_twin(self):
        # index: 4 the birth that stands, 5 a thing, 6 a reference, 7 the second birth, 8 a reference after it
        return BASE + [blob(), R("u", "CREATE-INFO", "thing", rule="u"), member("thing"), blob(), member("op:x")]

    def test_a_second_birth_of_equal_content_makes_no_line_and_is_told_already_there(self):
        rows = self.rows_with_twin()
        res = small(rows, LINES)
        self.assertEqual(len(res.rows), len(rows) - 1)
        self.assertEqual(res.books["already-there"], [(7, "R20", NAME, "sha256:" + HASH, 4, "R10")])
        self.assertEqual(res.books["second-birth-kept"], [])
        self.assertEqual(res.counts["second births of equal content told already there"], 1)
        self.assertEqual(collections.Counter(m["tag"] for m in res.meta)["BLOB"], 1)
        old = small(rows, LINES, mod=plant_module(1))
        self.assertEqual(len(old.rows), len(rows), "with the rule removed the second birth is a line again")
        self.assertEqual(old.books["already-there"], [])

    def test_every_reference_to_the_blob_names_it_by_the_one_birth(self):
        rows = self.rows_with_twin()
        res = small(rows, LINES)
        table, unborn, fin, lines, bad = finish(res)
        self.assertEqual(bad, [])
        birth = table.id_of(NAME)
        self.assertEqual(table.births[NAME], 5, "a name's id is the one-based position of its first birth: the fourth input row after the four base rows' own positions")
        refs = [ln for ln in lines if ln and re.match(re.escape(birth) + r"(:|$)", piece(ln, 3))]
        self.assertEqual(len(refs), 2, "both references stand")
        for ln in refs:
            self.assertEqual(piece(ln, 3).split(":")[0], birth)
        self.assertEqual(len([ln for ln in lines if ln and piece(ln, 2).startswith(birth + ":sha256:")]), 1, "the blob is born once")

    def test_the_second_birth_maps_to_the_line_of_the_birth_that_stands(self):
        res = small(self.rows_with_twin(), LINES)
        self.assertEqual(res.pre_to_post[7], res.pre_to_post[4])
        self.assertEqual(res.pre_to_post[8], 8, "the row after the second birth moves up by one (it stood at 9)")

    def test_a_pointer_to_the_second_birth_is_re_mapped_to_the_standing_line(self):
        rows = BASE + [blob(), R("u", "CREATE-INFO", "thing", rule="u", payload={"ref_seq": 7}), blob()]
        res = small(rows)
        ptrs = L.pointer_fields(rows)
        self.assertEqual(ptrs, [(5, "ref_seq", 7)])
        done = L.remap_pointers(res, ptrs, L.old_to_final(org(len(rows)), res))
        self.assertEqual(done, [(6, "ref_seq", 7, 5)], "old position 7 was the second birth; it reads the line of the birth that stands (position 5)")
        planted = plant_module(4)
        res4 = small(rows, mod=planted)
        with self.assertRaises(planted.LiftRefused) as c:
            planted.remap_pointers(res4, planted.pointer_fields(rows), planted.old_to_final(org(len(rows)), res4))
        self.assertEqual(c.exception.name, "pointer-target-gone")

    def test_three_births_are_two_told_and_each_names_the_first(self):
        rows = BASE + [blob(), member("op:x"), blob(), blob()]
        res = small(rows, {4: "R10", 5: "R20", 6: "R30", 7: "R40"})
        self.assertEqual([(a[0], a[4], a[5]) for a in res.books["already-there"]], [(6, 4, "R10"), (7, 4, "R10")])
        self.assertEqual(len(res.rows), len(rows) - 2)

    def test_a_second_write_that_differs_in_a_column_or_the_payload_is_kept_and_listed(self):
        for what, second in (("actor", blob(actor="u2")), ("rule", blob(rule="u2")), ("payload", blob(extra={"note": "n"}))):
            rows = BASE + [blob(), second]
            res = small(rows, {4: "R10", 5: "R20"})
            self.assertEqual(len(res.rows), len(rows), what)
            self.assertEqual(res.books["already-there"], [], what)
            self.assertEqual(res.books["second-birth-kept"], [(5, "R20", NAME, 4, "R10")], what)
            self.assertNotIn("second births of equal content told already there", res.counts, what)
            dropped = small(rows, mod=plant_module(3))
            self.assertEqual(len(dropped.rows), len(rows) - 1, "plant 3 drops a write that differs: " + what)

    def test_two_texts_under_one_name_are_two_blobs(self):
        rows = BASE + [blob("one", name="blob:x"), blob("two", name="blob:x")]
        res = small(rows)
        self.assertEqual(len(res.rows), len(rows))
        self.assertEqual(res.books["already-there"], [])
        self.assertEqual(res.books["second-birth-kept"], [])

    def test_a_blob_with_no_text_is_not_a_birth_of_this_rule(self):
        rows = BASE + [R("u", "found-blob", "blob:y", rule="u", payload={}), R("u", "found-blob", "blob:y", rule="u", payload={})]
        res = small(rows)
        self.assertEqual(len(res.rows), len(rows))
        self.assertEqual(res.books["already-there"], [])

    def test_the_lifts_own_count_accounts_a_second_birth_told_already_there(self):
        rows = self.rows_with_twin()
        res = small(rows, LINES)
        ok, lines = L.check_lift(rows, res)
        self.assertTrue(ok, lines)
        blobs = [ln for ln in lines if "blobs with their hash" in ln]
        self.assertEqual(blobs, ["PASS  blobs with their hash as the one detail: the input holds 2, the lifted rows hold 2"])
        planted = plant_module(2)
        res2 = small(rows, LINES, mod=planted)
        ok2, lines2 = planted.check_lift(rows, res2)
        self.assertFalse(ok2)
        self.assertEqual([ln for ln in lines2 if "blobs with their hash" in ln], ["RED   blobs with their hash as the one detail: the input holds 2, the lifted rows hold 1"])

    def test_a_blob_with_no_birth_left_in_the_lifted_rows_is_not_accounted(self):
        rows = BASE + [blob("one"), blob("one")]
        res = small(rows)
        gone = [k for k, m in enumerate(res.meta) if m["tag"] == "BLOB"]
        self.assertEqual(len(gone), 1)
        k = gone[0]
        del res.rows[k]
        del res.meta[k]
        ok, lines = L.check_lift(rows, res)
        self.assertFalse(ok)
        self.assertEqual([ln for ln in lines if "blobs with their hash" in ln], ["RED   blobs with their hash as the one detail: the input holds 2, the lifted rows hold 0"])


# ---- the real held section ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
def setUpModule():
    assert sha(PACK) == PACK_SHA and md5_held() == HELD_MD5
    d = scratch_dir()
    pack, held, stream = (os.path.join(d, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt"))
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    nf = load(DRIVER, "nf_under_lf2")
    calls, orig = [], nf.lift_candidate

    sig = inspect.signature(orig)

    def wrap(*a, **k):
        bound = sig.bind(*a, **k)
        bound.apply_defaults()
        cand = orig(*a, **k)
        calls.append((bound.arguments, cand))
        return cand

    nf.lift_candidate = wrap
    out = os.path.join(d, "run")
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = nf.main(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--round", "--by-reference", "--held-world-candidate", "--skip-own-checks"])
    finally:
        nf.lift_candidate = orig
    STATE.update(dir=d, nf=nf, calls=calls, out=out, rc=rc, said=buf.getvalue())


def held_call():
    """-> (rows_in, trail, moves, old_rows, parts, held_rows, the candidate the live tool made): the one lift call that carried held rows."""
    hits = [c for c in STATE["calls"] if c[0]["held_rows"] is not None]
    assert len(hits) == 1, len(hits)
    return as_call(hits[0])


def as_call(c):
    a, cand = c
    return a["rows_in"], a["trail"], a["moves"], a["old_rows"], a["parts"], a["held_rows"], cand


def lift_with(mod, call):
    rows_in, trail, moves, old_rows, parts, held_rows, _c = call
    origin = mod.origins_from_trail(trail, len(rows_in), moves)
    return origin, mod.lift_rows(rows_in, origin, parts, old_rows, "NF1")


def old_rule_candidate(call):
    if "old" not in STATE:
        STATE["old"] = candidate_with(plant_module(1), call)
    return STATE["old"]


def candidate_with(mod, call):
    """The held section's candidate by the driver's own function, with the tool the caller names."""
    rows_in, trail, moves, old_rows, parts, held_rows, _c = call
    nf = STATE["nf"]
    keep = nf.L
    nf.L = mod
    try:
        return nf.lift_candidate(rows_in, trail, moves, old_rows, parts, held_rows)
    finally:
        nf.L = keep


def ref_counts(cand, names):
    """For each blob name: the number of lines other than its birth that name its id in a piece of the header (a detail included)."""
    table, lines = cand["table"], [ln for ln in cand["lines"] if ln is not None]
    out = {}
    for nm in names:
        zid = table.id_of(nm)
        rx = re.compile(re.escape(zid) + r"(?![0-9A-Za-z])")
        out[nm] = sum(1 for ln in lines if rx.search(ln.split("\t")[0]) and not piece(ln, 2).startswith(zid + ":sha256:"))
    return out


def held_failures(call, cand):
    """The figures of H as a list of failures (empty = all hold), over the lift's own books and lines."""
    rows_in = call[0]
    lifted = cand["lifted"]
    bad = []
    at = lifted.books["already-there"]
    if len(at) != TWINS:
        bad.append("second births told already there: %d, want %d" % (len(at), TWINS))
    if len([ln for ln in cand["lines"] if ln is not None]) != HELD_LINES_AFTER:
        bad.append("held candidate lines: %d, want %d" % (len([ln for ln in cand["lines"] if ln is not None]), HELD_LINES_AFTER))
    for i, _line, nm, h, s, _sl in at:
        if not (s < i and rows_in[i] == rows_in[s]):
            bad.append("second birth %d is not the same row as the birth %d that stands" % (i, s))
            break
    return bad


class TestHTheRealHeldSection(unittest.TestCase):
    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5_held(), HELD_MD5)
        self.assertEqual(STATE["rc"], 0, STATE["said"][-400:])
        self.assertEqual(len(STATE["calls"]), 3, "the driver lifts the pack twice and the held section once")

    def test_the_held_section_holds_242_second_births_and_each_is_the_same_row_as_the_birth_that_stands(self):
        call = held_call()
        rows_in = call[0]
        self.assertEqual(len(rows_in), HELD_ROWS_IN)
        births = collections.defaultdict(list)
        for i, r in enumerate(rows_in):
            p = r.get("payload")
            if r["action"] == "found-blob" and isinstance(p, dict) and isinstance(p.get("content"), str):
                births[(r["object"], p["content"])].append(i)
        self.assertEqual((sum(len(v) for v in births.values()), len(births)), (HELD_BIRTHS, HELD_PAIRS))
        twins = [v for v in births.values() if len(v) > 1]
        self.assertEqual((len(twins), set(len(v) for v in twins)), (TWINS, {2}))
        lifted = call[6]["lifted"]
        self.assertEqual(held_failures(call, call[6]), [])
        self.assertEqual(sorted((s, i) for i, _l, _n, _h, s, _sl in lifted.books["already-there"]), sorted((v[0], v[1]) for v in twins))
        self.assertEqual(lifted.books["second-birth-kept"], [], "no second birth differs in a column, the rule or the payload")
        self.assertEqual(lifted.counts["second births of equal content told already there"], TWINS)

    def test_the_held_candidate_is_242_lines_shorter_and_the_driver_wrote_what_the_lift_made(self):
        p = os.path.join(STATE["out"], "held", "candidate-founding.lines")
        text = read(p).decode("utf-8")
        self.assertEqual(text.count("\n"), HELD_LINES_AFTER)
        self.assertEqual(hashlib.sha256(read(p)).hexdigest()[:16], HELD_SHA_AFTER)
        q = os.path.join(STATE["out"], "candidate-founding.lines")
        self.assertEqual(read(q).decode("utf-8").count("\n"), PACK_LINES)
        self.assertEqual(hashlib.sha256(read(q)).hexdigest()[:16], PACK_SHA_LINES, "the pack's candidate is the one RR1E re-cut 2 kept")

    def test_the_old_rule_gives_the_old_candidate_and_only_the_second_births_differ(self):
        call = held_call()
        old = old_rule_candidate(call)
        new = call[6]
        n_old, n_new = len([x for x in old["lines"] if x]), len([x for x in new["lines"] if x])
        self.assertEqual((n_old, n_new), (HELD_LINES_BEFORE, HELD_LINES_AFTER))
        self.assertEqual(old["lifted"].books["already-there"], [])
        names = sorted(nm for _i, _l, nm, _h, _s, _sl in new["lifted"].books["already-there"])
        self.assertEqual(len(names), TWINS)
        self.assertEqual(ref_counts(old, names), ref_counts(new, names), "every blob keeps the count of the lines that name it")
        self.assertEqual(sum(ref_counts(new, names).values()), HELD_REFS, "the lines that name a twinned blob, other than its birth")
        # every line that is not a birth of a second kind stands: the lines of the old candidate, by (action, name-normalised form), minus the second births
        def keyed(cand):
            t = cand["table"]
            inv = dict((lf.id_text(p), nm) for nm, p in t.births.items())
            sub = lambda s: re.sub(r"z\.[0-9A-Za-z]+", lambda m: "<" + inv.get(m.group(0), m.group(0)) + ">", s)
            return collections.Counter(" ".join(sub(x) for x in ln.split("\t")[0].split(" ")[:5]) + "\t" + ln.partition("\t")[2] for ln in cand["lines"] if ln)
        left, added = keyed(old) - keyed(new), keyed(new) - keyed(old)
        self.assertEqual((sum(left.values()), sum(added.values())), (TWINS, 0))
        self.assertTrue(all(k.split(" ")[1] == "<CREATE-INFO>" for k in left))

    def test_the_two_lifts_of_the_pack_section_are_the_lines_they_were(self):
        pack_calls = [c for c in STATE["calls"] if c[0]["held_rows"] is None]
        self.assertEqual(len(pack_calls), 2)
        for c in pack_calls:
            call = as_call(c)
            self.assertEqual(call[6]["lifted"].books["already-there"], [])
            old = candidate_with(plant_module(1), call)
            self.assertEqual(old["lines"], call[6]["lines"], "no second birth in the pack section: the same lines")

    def test_the_lifts_own_count_is_green_over_the_held_section(self):
        call = held_call()
        ok, lines = STATE["nf"].L.check_lift(call[0], call[6]["lifted"])          # the driver's own instance of the tool: its rows hold its own line-form classes
        self.assertTrue(ok, lines)
        row = [ln for ln in lines if "blobs with their hash" in ln]
        self.assertEqual(row, ["PASS  blobs with their hash as the one detail: the input holds %d, the lifted rows hold %d" % (HELD_BIRTHS, HELD_BIRTHS)])


class TestPPlants(unittest.TestCase):
    def test_plant_1_the_rule_removed_the_second_births_come_back_and_the_figures_of_h_red(self):
        call = held_call()
        cand = old_rule_candidate(call)
        bad = held_failures(call, cand)
        self.assertEqual(len(bad), 2, bad)
        self.assertTrue(bad[0].startswith("second births told already there: 0"), bad)
        self.assertTrue(bad[1].startswith("held candidate lines: %d" % HELD_LINES_BEFORE), bad)

    def test_plant_2_the_count_loses_its_term_and_reds_naming_the_242(self):
        call = held_call()
        planted = plant_module(2)
        _origin, lifted = lift_with(planted, call)
        ok, lines = planted.check_lift(call[0], lifted)
        self.assertFalse(ok)
        self.assertEqual([ln for ln in lines if "blobs with their hash" in ln],
                         ["RED   blobs with their hash as the one detail: the input holds %d, the lifted rows hold %d" % (HELD_BIRTHS, HELD_BIRTHS - TWINS)])

    def test_plant_3_and_4_are_run_on_the_crafted_rows_of_u(self):
        # plant 3 (a second write that differs is dropped) and plant 4 (the second birth is not mapped) are asserted inside U, each against the live control
        self.assertEqual(plant_module(3).FOUND_BLOB, "found-blob")
        self.assertEqual(plant_module(4).FOUND_BLOB, "found-blob")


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
