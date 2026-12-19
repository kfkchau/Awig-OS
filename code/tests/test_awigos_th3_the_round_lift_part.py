# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests for the one default-off switch of the lift that writes each held row's own three device times through the time codec in place of the one stand-in, so the rebuild reads every held time back from its line). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-TH3 RE-CUT 1 - THE HELD ROWS' OWN THREE TIMES IN THE THREE TIME PIECES: tools/refound/lift.py, the switch --held-times (default off).

Plan sha256 9e96973ecfd58c8cdf66c18a493d9663501c9859dd3f2aa84c84e243b4c35f5f (mtr's cut :8906, archi's countersign :8907). The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.
HOST ONLY. The scratch input is the driver's own call: the driver (tools/refound/new_founding.py, every switch off) runs over COPIES of the founding pack and the held world, and the arguments of each of its calls to
lift_candidate are captured (the pack twice, the held world once). Every expected figure is typed by hand from the unit's A0 census (A0-census-recut1.txt), taken by command before this module was written (rule 16).

  T0  static: the switch is default OFF in run_section, in encode_all and on the command line; the three envelope keys are the codec-ordered record, submission, occurrence time.
  U   crafted rows: a line made from an old held row carries that row's own three times; a line with no old held row keeps the stand-in; a held row with a time absent, empty or not a text is refused by name
      (held-time-missing); a time the codec refuses or does not give back is refused by name (held-time-not-exact); a held row given without a line, or an old row not given, is refused by name.
  A2  (i) THE TIMES on the real held call: kept line 283 is old held row 1 (rec_1) and carries its own three times; every written held line decodes to the three old texts read FRESH from the held world file;
      384 of the 388 held rows have a written line (the form refuses the other four for an unborn name, so their 12 times sit in no line), 1152 of 1152 pieces, and the codec gives all 1164 back exactly;
      (ii) THE REFUSAL on a copy of the held rows with one time removed; (iii) OFF IS UNCHANGED: the lines and the names of the pack's two calls and the held call equal the bytes typed from the base lift, and with
      the switch on every line differs from its off form in the three time pieces only; (iv) THE PLANT: one line's time pieces set back to the stand-in on a copy reds check (i), the control holds on the real lines;
      (v) two runs byte-equal. The command line writes the same lines as the function.
"""
import collections
import hashlib
import importlib.util
import json
import os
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
DRIVER = os.path.join(TOOLS, "new_founding.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
RETIRED = "ce" + "ll"

# ---- typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written) -------------------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
BASE_PACK_LINES = DR.figure("off-held", "lift-call-pack", "joined_lines_sha256")          # NOTE[RR1O] the lift call's figures, read from the file (were hash literals)
BASE_PACK_NAMES = DR.figure("off-held", "lift-call-pack", "names_text_sha256")
BASE_HELD_LINES = DR.figure("off-held", "lift-call-held", "joined_lines_sha256")
BASE_HELD_NAMES = DR.figure("off-held", "lift-call-held", "names_text_sha256")
HELD_ROWS, HELD_VALUES = 388, 1164
PACK_KEPT, HELD_KEPT, HELD_REFUSED = DR.figure_int("off-held", "lift-call-pack", "kept_lines"), DR.figure_int("off-held", "lift-call-held", "kept_lines"), DR.figure_int("off-held", "lift-call-held", "refused_lines")          # NOTE[RR1O] read from the file (were typed 3288, 5174, 29)
UNWRITTEN_OLD_ROWS = [163, 166, 167, 388]                  # held rows whose kept line the form refuses for an unborn name (attestation, dual-audit-record, dual-audit-b-record)
REC1_LINE = 283
REC1_TIMES = ("2026-09-07T03:17:55.005546+00:00", "2026-09-07T03:17:55.005569+00:00", "2026-09-07T03:17:55.005572+00:00")
REC1_MARKS = ("1A8Xp70y2XfFo", "1A8Xp70y2XlEm", "1A8Xp70y2Xm1A")
STAND_MARKS = "1A72Ui0000000"

SCRATCH = []
STATE = {}


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


L = load(TOOL, "awigos_th3_lift")
lf = L.lf
tc = lf.time_codec


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-th3-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)
    del SCRATCH[:]
    STATE.clear()


def held_file_rows():
    return [json.loads(ln) for ln in read(HELD_WORLD).decode("utf-8").split("\n") if ln.strip()]


def setUpModule():
    assert hashlib.sha256(read(PACK)).hexdigest() == PACK_SHA and hashlib.md5(read(HELD_WORLD)).hexdigest() == HELD_MD5
    d = scratch_dir()
    pack, held, stream = [os.path.join(d, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt")]
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    nf = load(DRIVER, "awigos_th3_driver")
    import copy
    calls = []
    real = nf.lift_candidate

    def spy(rows_in, trail, moves, old_rows, parts):
        calls.append(copy.deepcopy((rows_in, trail, moves, old_rows, parts)))
        return real(rows_in, trail, moves, old_rows, parts)

    nf.lift_candidate = spy
    a = nf.parse_args(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", os.path.join(d, "out"), "--skip-own-checks", "--held-world-candidate"])
    res = nf.run(a)
    assert res.get("red") == 0 and len(calls) == 3, (res.get("red"), len(calls))
    STATE["calls"] = calls
    STATE["dir"] = d


def lift_call(index, with_times=False, world=None, mod=None):
    """The driver's own composition over a captured call: the lift, the rows that stand (the held parameter rows left out), the names table, the details to text, the lines.
    -> dict(lines, bad, meta, origin, table, unborn, row_times)."""
    mod = mod or L
    rows_in, trail, moves, old_rows, parts = STATE["calls"][index]
    origin = mod.origins_from_trail(trail, len(rows_in), moves)
    lifted = mod.lift_rows(rows_in, origin, parts, old_rows, "NF1")
    keep = [k for k, m in enumerate(lifted.meta) if m["tag"] != "HELD-PARAM"]
    rows = [lifted.rows[k] for k in keep]
    meta = [lifted.meta[k] for k in keep]
    table, unborn = mod.build_names(rows)
    fin = mod.finalize(rows, table)
    rt = mod.held_times(meta, origin, world if world is not None else held_file_rows()) if with_times else None
    lines, bad = mod.encode_all(fin, table, row_times=rt)
    return dict(lines=lines, bad=bad, meta=meta, origin=origin, table=table, unborn=unborn, row_times=rt)


def cached(key, fn):
    if key not in STATE:
        STATE[key] = fn()
    return STATE[key]


def joined(lines):
    return hashlib.sha256("".join(x for x in lines if x).encode("utf-8")).hexdigest()


def names_text(res):
    return hashlib.sha256(L.render_names_tsv(res["table"], res["unborn"], None).encode("utf-8")).hexdigest()


def line_pairs(res):
    """(index of a line, old held row number) for each kept line that comes from an old held row and was written."""
    out = []
    for j, m in enumerate(res["meta"]):
        if m["pre"] is None:
            continue
        old = res["origin"][m["pre"]]["old"]
        if old is not None and res["lines"][j] is not None:
            out.append((j, old))
    return out


def check_times(lines, pairs, table, world):
    """CHECK (i), written apart from the lift: every written held line decodes through the form's own reader to the three texts the held world file reports for its row.
    -> (ok, text, fails)."""
    fails = []
    for j, old in pairs:
        _row, times, chain = lf.decode_line(lines[j], table)
        want = tuple(world[old - 1][k] for k in ("record_time", "submission_time", "occurrence_time"))
        if tuple(times) != want or chain is not None:
            fails.append((j + 1, old))
    return (not fails), "%s  %d of %d written held lines decode to their row's three old texts (%d pieces of %d); %d do not %s" % (
        "PASS" if not fails else "RED ", len(pairs) - len(fails), len(pairs), 3 * (len(pairs) - len(fails)), 3 * len(pairs), len(fails), fails[:4]), fails


def line_without_times(ln):
    head, tab, tail = ln.rstrip("\n").partition("\t")
    return " ".join(head.split(" ")[:-3]) + tab + tail


# ---- crafted rows ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def org(olds):
    return [{"out": i + 1, "old": o, "line": None, "changed": []} for i, o in enumerate(olds)]


def crafted_world(n=3):
    return [{"record_id": "rec_%d" % (i + 1), "record_time": "2026-09-07T03:17:5%d.005546+00:00" % i, "submission_time": "2026-09-07T03:17:5%d.005569+00:00" % i,
             "occurrence_time": "2026-09-07T03:17:5%d.005572+00:00" % i} for i in range(n)]


def crafted_rows():
    return [{"actor": "a", "action": "CREATE-INFO", "object": "x"}, {"actor": "a", "action": "CREATE-INFO", "object": "y"}, {"actor": "a", "action": "CREATE-INFO", "object": "z"}]


def crafted(world, olds=(1, None, 2), with_times=True):
    rows = crafted_rows()
    og = org(list(olds))
    lifted = L.lift_rows(rows, og, (), None)
    table, unborn = L.build_names(lifted.rows)
    if unborn:
        table = table.supplemented(L.whatif_after(lifted.rows, unborn))      # a labelled WHAT-IF for the crafted actor and action, as the lift's own command does
    fin = L.finalize(lifted.rows, table)
    rt = L.held_times(lifted.meta, og, world) if with_times else None
    lines, bad = L.encode_all(fin, table, row_times=rt)
    return lines, bad, table, rt, lifted, og


class TestT0Static(unittest.TestCase):
    def test_the_header_the_working_words_and_the_switch_defaults(self):
        tst = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertTrue(tst.startswith("# Awig OS provenance"))
        self.assertNotIn(RETIRED, tst)
        import inspect
        rs = inspect.signature(L.run_section).parameters
        self.assertIs(rs["held_times"].default, False)
        self.assertIsNone(rs["world_rows"].default)
        self.assertIsNone(inspect.signature(L.encode_all).parameters["row_times"].default)
        self.assertEqual(L.HELD_TIME_KEYS, ("record_time", "submission_time", "occurrence_time"))
        self.assertIn("tools/refound/lift.py", tst)

    def test_the_command_line_switch_is_off_without_the_flag_and_refuses_without_the_rows(self):
        d = scratch_dir()
        out = os.path.join(d, "o")
        r = subprocess.run([sys.executable, "-I", "-B", TOOL, "--section", "X", "--rows", os.path.join(d, "none.json"), "--trail", "x", "--held-times", "--out", out], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 2)
        self.assertIn("REFUSED held-rows-not-given", r.stdout)
        self.assertFalse(os.path.exists(out))


class TestUCrafted(unittest.TestCase):
    def test_a_line_from_an_old_held_row_carries_its_own_three_times_and_a_line_with_none_keeps_the_stand_in(self):
        world = crafted_world(2)
        lines, bad, table, rt, _l, _o = crafted(world)
        self.assertEqual(bad, [])
        self.assertEqual(rt, [(world[0]["record_time"], world[0]["submission_time"], world[0]["occurrence_time"]), None,
                              (world[1]["record_time"], world[1]["submission_time"], world[1]["occurrence_time"])])
        self.assertEqual(lf.decode_line(lines[0], table)[1], rt[0])
        self.assertEqual(set(lf.decode_line(lines[1], table)[1]), {L.STAND_IN_TIME})
        self.assertEqual(lf.decode_line(lines[2], table)[1], rt[2])
        self.assertEqual(lines[1].rstrip("\n").split(" ")[-3:], [STAND_MARKS] * 3)
        self.assertNotEqual(lines[0].rstrip("\n").split(" ")[-3:], [STAND_MARKS] * 3)

    def test_the_times_are_kept_as_reported_not_ordered(self):
        world = crafted_world(2)
        world[0]["record_time"], world[0]["occurrence_time"] = world[0]["occurrence_time"], world[0]["record_time"]
        lines, _b, table, rt, _l, _o = crafted(world)
        self.assertEqual(lf.decode_line(lines[0], table)[1], (world[0]["record_time"], world[0]["submission_time"], world[0]["occurrence_time"]))

    def test_off_is_the_lift_without_the_switch(self):
        world = crafted_world(2)
        lines_on, _b, _t, _r, lifted, og = crafted(world)
        lines_off, _b2, table, rt, _l2, _o2 = crafted(world, with_times=False)
        self.assertIsNone(rt)
        self.assertTrue(all(set(lf.decode_line(ln, table)[1]) == {L.STAND_IN_TIME} for ln in lines_off))
        self.assertEqual(lines_off, L.encode_all(L.finalize(lifted.rows, table), table)[0])
        self.assertNotEqual(lines_on, lines_off)

    def test_a_time_absent_empty_or_not_a_text_is_refused_by_name_and_listed(self):
        for bad in (None, "", 5, "absent"):
            world = crafted_world(2)
            if bad == "absent":
                del world[1]["submission_time"]
            else:
                world[1]["submission_time"] = bad
            with self.assertRaises(L.LiftRefused) as cm:
                crafted(world)
            self.assertEqual(cm.exception.name, "held-time-missing")
            self.assertTrue(cm.exception.listing[0].startswith("held row 2 submission_time"))

    def test_a_time_the_codec_refuses_or_does_not_give_back_is_refused_by_name(self):
        for text in ("2026-09-07T03:17:55.005546Z", "2026-09-07T03:17:55.000000+00:00", "2026-09-07 03:17:55", "not a time"):
            world = crafted_world(2)
            world[0]["occurrence_time"] = text
            with self.assertRaises(L.LiftRefused) as cm:
                crafted(world)
            self.assertEqual(cm.exception.name, "held-time-not-exact", text)
            self.assertTrue(cm.exception.listing[0].startswith("held row 1 occurrence_time"))

    def test_a_missing_time_is_named_before_an_inexact_one(self):
        world = crafted_world(2)
        world[0]["occurrence_time"] = "not a time"
        del world[1]["record_time"]
        with self.assertRaises(L.LiftRefused) as cm:
            L.held_times([], [], world)
        self.assertEqual(cm.exception.name, "held-time-missing")

    def test_a_row_without_one_line_an_old_row_not_given_and_a_length_mismatch_are_refused(self):
        world = crafted_world(3)
        lifted = L.lift_rows(crafted_rows(), org([1, None, 2]), (), None)
        og = org([1, None, 2])
        with self.assertRaises(L.LiftRefused) as cm:
            L.held_times(lifted.meta, og, world, require_all=True)
        self.assertEqual(cm.exception.name, "held-row-without-one-line")
        self.assertEqual(cm.exception.listing, ["held row 3 has 0 line(s)"])
        self.assertEqual(len(L.held_times(lifted.meta, og, world)), 3)
        with self.assertRaises(L.LiftRefused) as cm:
            L.held_times(lifted.meta, og, world[:1])
        self.assertEqual(cm.exception.name, "held-row-not-given")
        table, _u = L.build_names(lifted.rows)
        with self.assertRaises(L.LiftRefused) as cm:
            L.encode_all(L.finalize(lifted.rows, table), table, row_times=[None])
        self.assertEqual(cm.exception.name, "row-times-length")

    def test_run_section_with_the_switch_and_no_rows_is_refused_and_with_them_writes_the_times_and_its_checks_pass(self):
        rows = crafted_rows()[:2]
        trail = [{"kind": "summary", "rows_in": 2}]
        with self.assertRaises(L.LiftRefused) as cm:
            L.run_section("X", rows, trail, None, None, 0, what_if=True, held_times=True)
        self.assertEqual(cm.exception.name, "held-rows-not-given")
        world = crafted_world(2)
        res = L.run_section("X", rows, trail, None, None, 0, what_if=True, held_times=True, world_rows=world)
        self.assertEqual(lf.decode_line(res["lines"][1], res["table"])[1], (world[1]["record_time"], world[1]["submission_time"], world[1]["occurrence_time"]))
        out = L.section_checks(res, rows, strict_forward=True)
        self.assertEqual([n for n, ok, _l in out if not ok], [])
        off = L.run_section("X", rows, trail, None, None, 0, what_if=True)
        self.assertIsNone(off["row_times"])
        self.assertTrue(all(set(lf.decode_line(ln, off["table"])[1]) == {L.STAND_IN_TIME} for ln in off["lines"]))

    def test_the_round_trip_check_goes_red_when_a_line_loses_its_own_times(self):
        world = crafted_world(2)
        rows = crafted_rows()[:2]
        res = L.run_section("X", rows, [{"kind": "summary", "rows_in": 2}], None, None, 0, what_if=True, held_times=True, world_rows=world)
        res["lines"][0] = " ".join(res["lines"][0].split(" ")[:-3] + [STAND_MARKS] * 3) + ("\n" if res["lines"][0].endswith("\n") else "")
        ok, _l, fails = L.check_round_trip(res["final"], res["lines"], res["table"], res["row_times"])
        self.assertFalse(ok)
        self.assertEqual(fails, [(1, "differs")])


class TestA2OnTheRealHeldCall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = held_file_rows()
        cls.on = cached("on", lambda: lift_call(2, True))
        cls.off = cached("off", lambda: lift_call(2, False))

    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(hashlib.sha256(read(PACK)).hexdigest(), PACK_SHA)
        self.assertEqual(hashlib.md5(read(HELD_WORLD)).hexdigest(), HELD_MD5)
        self.assertEqual(len(self.world), HELD_ROWS)
        self.assertEqual(len(STATE["calls"]), 3)
        self.assertEqual((len(self.on["lines"]), len(self.on["bad"])), (HELD_KEPT, HELD_REFUSED))

    def test_i_rec_1_is_kept_line_283_and_carries_its_own_three_times(self):
        j = REC1_LINE - 1
        self.assertEqual(self.on["origin"][self.on["meta"][j]["pre"]]["old"], 1)
        self.assertEqual(self.world[0]["record_id"], "rec_1")
        _row, times, chain = lf.decode_line(self.on["lines"][j], self.on["table"])
        self.assertEqual(tuple(times), REC1_TIMES)
        self.assertEqual(tuple(times), tuple(self.world[0][k] for k in ("record_time", "submission_time", "occurrence_time")))
        self.assertIsNone(chain)
        self.assertEqual(tuple(self.on["lines"][j].rstrip("\n").split("\t")[0].split(" ")[-3:]), REC1_MARKS)
        self.assertEqual(self.off["lines"][j].rstrip("\n").split("\t")[0].split(" ")[-3:], [STAND_MARKS] * 3)

    def test_i_every_written_held_line_decodes_to_the_three_old_texts_and_the_codec_gives_all_1164_back(self):
        pairs = line_pairs(self.on)
        self.assertEqual(len(pairs), HELD_ROWS - len(UNWRITTEN_OLD_ROWS))
        self.assertEqual(sorted(set(range(1, HELD_ROWS + 1)) - set(o for _j, o in pairs)), UNWRITTEN_OLD_ROWS)
        ok, text, fails = check_times(self.on["lines"], pairs, self.on["table"], self.world)
        self.assertTrue(ok, text)
        self.assertEqual(3 * len(pairs), 1152)
        back = 0
        for w in self.world:
            for k in ("record_time", "submission_time", "occurrence_time"):
                back += tc.decode_iso(tc.encode_iso(w[k])) == w[k]
        self.assertEqual(back, HELD_VALUES)
        self.assertEqual(len(set((k, w[k]) for w in self.world for k in ("record_time", "submission_time", "occurrence_time"))), HELD_VALUES)
        self.assertEqual(len(L.held_times(self.on["meta"], self.on["origin"], self.world, require_all=True)), HELD_KEPT)

    def test_i_the_four_held_rows_without_a_written_line_are_exactly_the_four_the_form_refuses_for_an_unborn_name(self):
        refused_old = []
        for (i, name, _why) in self.on["bad"]:
            m = self.on["meta"][i - 1]
            old = self.on["origin"][m["pre"]]["old"] if m["pre"] is not None else None
            if old is not None:
                refused_old.append((old, name))
        self.assertEqual(refused_old, [(o, "unborn-name") for o in UNWRITTEN_OLD_ROWS])

    def test_i_the_link_is_the_right_row_by_an_independent_reading_of_the_columns(self):
        same = 0
        for j, old in line_pairs(self.on):
            row = lf.decode_line(self.on["lines"][j], self.on["table"])[0]
            w = self.world[old - 1]
            if row.get("actor") == w["actor"] and (row.get("action") == w["action"] or row.get("action") in ("op:" + w["action"],)):
                same += 1
        self.assertGreaterEqual(same, 250, "the decoded actor and action equal the held row's own for most lines")

    def test_ii_a_held_row_with_one_time_removed_on_a_copy_is_refused_by_name(self):
        copy = json.loads(json.dumps(self.world))
        del copy[199]["occurrence_time"]
        with self.assertRaises(L.LiftRefused) as cm:
            L.held_times(self.on["meta"], self.on["origin"], copy)
        self.assertEqual(cm.exception.name, "held-time-missing")
        self.assertEqual(cm.exception.listing, ["held row 200 occurrence_time: None"])
        copy2 = json.loads(json.dumps(self.world))
        copy2[7]["record_time"] = copy2[7]["record_time"].replace("+00:00", "Z")
        with self.assertRaises(L.LiftRefused) as cm:
            L.held_times(self.on["meta"], self.on["origin"], copy2)
        self.assertEqual(cm.exception.name, "held-time-not-exact")
        self.assertTrue(cm.exception.listing[0].startswith("held row 8 record_time"))

    def test_iii_off_is_unchanged_the_lines_and_the_names_equal_the_base_bytes(self):
        pack = cached("pack-off", lambda: lift_call(0, False))
        self.assertEqual(joined(pack["lines"]), BASE_PACK_LINES)
        self.assertEqual(names_text(pack), BASE_PACK_NAMES)
        self.assertEqual(len(pack["lines"]), PACK_KEPT)
        self.assertEqual(joined(self.off["lines"]), BASE_HELD_LINES)
        self.assertEqual(names_text(self.off), BASE_HELD_NAMES)
        self.assertEqual(joined(lift_call(1, False)["lines"]), BASE_PACK_LINES)

    def test_iii_with_the_switch_on_every_line_differs_from_its_off_form_in_the_three_time_pieces_only(self):
        n_changed = 0
        for a, b in zip(self.on["lines"], self.off["lines"]):
            self.assertEqual(a is None, b is None)
            if a is None:
                continue
            self.assertEqual(line_without_times(a), line_without_times(b))
            n_changed += a != b
        self.assertEqual(n_changed, HELD_ROWS - len(UNWRITTEN_OLD_ROWS))
        self.assertEqual(names_text(self.on), names_text(self.off))
        # the pack call has no held row: given the held rows, its output is the off output
        packrows = lift_call(0, False)
        self.assertEqual(sum(1 for t in L.held_times(packrows["meta"], packrows["origin"], self.world) if t is not None), 276)

    def test_iv_the_plant_one_line_set_back_to_the_stand_in_reds_check_i_and_the_control_holds(self):
        pairs = line_pairs(self.on)
        ok, _t, fails = check_times(self.on["lines"], pairs, self.on["table"], self.world)
        self.assertTrue(ok, "the control on the real lines")
        planted = list(self.on["lines"])
        j = REC1_LINE - 1
        head, tab, tail = planted[j].rstrip("\n").partition("\t")
        planted[j] = " ".join(head.split(" ")[:-3] + [STAND_MARKS] * 3) + tab + tail + "\n"
        ok2, text, fails2 = check_times(planted, pairs, self.on["table"], self.world)
        self.assertFalse(ok2, text)
        self.assertEqual(fails2, [(REC1_LINE, 1)])

    def test_v_two_runs_are_byte_equal(self):
        again = lift_call(2, True)
        self.assertEqual(again["lines"], self.on["lines"])
        self.assertEqual(joined(again["lines"]), joined(self.on["lines"]))
        self.assertEqual(again["row_times"], self.on["row_times"])


class TestCommandLine(unittest.TestCase):
    def test_the_command_line_writes_the_same_times_as_the_function_and_off_writes_the_stand_in(self):
        d = scratch_dir()
        rows = crafted_rows()[:2]
        world = crafted_world(2)
        with open(os.path.join(d, "rows.json"), "w", encoding="utf-8") as fh:
            json.dump({"steps": [{"records": rows}]}, fh)
        with open(os.path.join(d, "trail.jsonl"), "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"kind": "summary", "rows_in": 2}) + "\n")
        with open(os.path.join(d, "held.jsonl"), "w", encoding="utf-8") as fh:
            for w in world:
                fh.write(json.dumps(w) + "\n")
        outs = {}
        for tag, extra in (("on", ["--held-times", "--held-rows", os.path.join(d, "held.jsonl")]), ("off", [])):
            r = subprocess.run([sys.executable, "-I", "-B", TOOL, "--section", "X", "--rows", os.path.join(d, "rows.json"), "--trail", os.path.join(d, "trail.jsonl"), "--what-if", "--out", os.path.join(d, tag)] + extra,
                               capture_output=True, text=True, cwd=REPO)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            outs[tag] = read(os.path.join(d, tag, "lines.txt")).decode("utf-8").splitlines()
        res = L.run_section("X", rows, [{"kind": "summary", "rows_in": 2}], None, None, 0, what_if=True, held_times=True, world_rows=world)
        self.assertEqual(outs["on"], [x.rstrip("\n") for x in res["lines"]])
        self.assertTrue(all(ln.split(" ")[-3:] == [STAND_MARKS] * 3 for ln in outs["off"]))
        self.assertNotEqual(outs["on"], outs["off"])
        self.assertIn("HELD TIMES", read(os.path.join(d, "on", "SIZE-REPORT.txt")).decode("utf-8"))
        self.assertIn("SCRATCH STAND-IN TIME", read(os.path.join(d, "off", "SIZE-REPORT.txt")).decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
